"""Active-learning qualification replay.

Treat a pool of measured coupons as the population a qualification campaign is
trying to characterise. 'Test' coupons one at a time and, after each, estimate a
B-basis-type lower bound. Compare:

  random_cmh17  random coupon order, CMH-17 normal B-basis (the conventional route)
  random_gp     random order, GP-model estimator          (control: isolates the estimator)
  active_gp     GP picks the most uncertain coupon next,  GP-model estimator
  *_cal         same, with the GP spread inflated by its leave-one-out
                calibration factor (loo_scale)
  *_np          calibrated latent spread AND noise resampled from the
                leave-one-out residuals (non-Gaussian tails): the estimator to quote

Calibration study (synthetic data, 200 repeats, two data shapes; see
docs/METHODS.md): the raw GP bound was conservative in only 65-93% of repeats.
active_gp_np reaches 97-100% (normal scatter) and 86-94% (skewed scatter,
where the CMH-17 normal method itself only reaches 90-94%), and matches the
accuracy CMH-17 has at 30 coupons with about 20.

GP-model estimator: fit a GP (Matern + white noise) to the tested coupons,
draw joint posterior predictive samples over the whole pool, take the 10th
percentile of each draw, and report the 5th percentile across draws: a Bayesian
analogue of "90% content, 95% confidence".

Truth is the pool's empirical 10th percentile. Each strategy is scored on error
and on how often it is conservative (estimate <= truth), because a B-basis value
that is accurate but unconservative is not acceptable for qualification.
"""
import warnings
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler
from .bbasis import b_basis_normal, population_p10


def _fit_gp(X, y, seed):
    kern = ConstantKernel(1.0) * Matern(length_scale=np.ones(X.shape[1]), nu=2.5) + WhiteKernel(0.1)
    warnings.filterwarnings("ignore", category=ConvergenceWarning)
    gp = GaussianProcessRegressor(kern, normalize_y=True, n_restarts_optimizer=2, random_state=seed)
    gp.fit(X, y)
    return gp


def loo_scale(gp, X, y):
    """Calibration factor for the GP's predictive spread, from closed-form
    leave-one-out residuals (Rasmussen & Williams eq. 5.12).

    z_i = (y_i - mu_{-i}) / sigma_{-i}. A well-calibrated GP has E[z^2] = 1; a GP
    fitted to few points is usually over-confident (E[z^2] > 1). The returned
    factor is the 95% upper confidence bound on sqrt(E[z^2]) (chi-square on n
    degrees of freedom), never below 1, so small tested sets are penalised.
    """
    from scipy.stats import chi2
    K = gp.kernel_(X)
    Kinv = np.linalg.inv(K + 1e-10 * np.eye(len(X)))
    ys = (y - gp._y_train_mean) / gp._y_train_std
    alpha = Kinv @ ys
    var_loo = 1.0 / np.diag(Kinv)
    z = alpha * np.sqrt(var_loo)             # (y_i - mu_-i)/sigma_-i, in normalised units
    n = len(z)
    ms = float(np.sum(z**2))
    return max(1.0, np.sqrt(ms / chi2.ppf(0.05, n)))


def loo_residuals(gp, X, y):
    """Leave-one-out residuals y_i - mu_{-i} in original units (closed form)."""
    K = gp.kernel_(X)
    Kinv = np.linalg.inv(K + 1e-10 * np.eye(len(X)))
    ys = (y - gp._y_train_mean) / gp._y_train_std
    return (Kinv @ ys) / np.diag(Kinv) * gp._y_train_std


def gp_lower_bound_np(gp, X, y, Xpool, n_draws=300, seed=0, scale=1.0):
    """Like gp_lower_bound, but the noise is resampled from the leave-one-out
    residuals instead of assumed Gaussian, so skewed scatter (a long weak tail)
    reaches the 10th percentile. The latent-function spread is still Gaussian and
    is inflated by `scale`."""
    rng = np.random.default_rng(seed)
    mu, cov = gp.predict(Xpool, return_cov=True)
    noise = gp.kernel_.k2.noise_level * gp._y_train_std ** 2
    lat = cov - noise * np.eye(len(mu))
    w, V = np.linalg.eigh((lat + lat.T) / 2)
    L = V * np.sqrt(np.clip(w, 0, None))
    f = mu[:, None] + scale * (L @ rng.standard_normal((len(mu), n_draws)))
    res = loo_residuals(gp, X, y)
    res = res - res.mean()
    eps = rng.choice(res, size=f.shape, replace=True) * scale
    p10 = np.percentile(f + eps, 10, axis=0)
    return float(np.percentile(p10, 5))


def gp_lower_bound(gp, Xpool, n_draws=300, seed=0, scale=1.0):
    """Bayesian analogue of a B-basis value: 5th percentile over posterior
    draws of the pool's 10th percentile. `scale` inflates the predictive spread
    about the mean (1.0 = raw GP; use loo_scale for the calibrated estimator)."""
    draws = gp.sample_y(Xpool, n_samples=n_draws, random_state=seed)  # (n_pool, n_draws), includes noise
    if scale != 1.0:
        mu = gp.predict(Xpool)[:, None]
        draws = mu + scale * (draws - mu)
    p10 = np.percentile(draws, 10, axis=0)
    return float(np.percentile(p10, 5))


def run_replay(df, features, target="yield_MPa", n_init=5, n_max=40, n_repeats=10, seed=0, eval_at=None,
               strategies=("random_cmh17", "active_gp", "random_gp_np", "active_gp_np")):
    X = StandardScaler().fit_transform(df[features].to_numpy(float))
    y = df[target].to_numpy(float)
    truth = population_p10(y)
    out = []
    for r in range(n_repeats):
        rng = np.random.default_rng(seed + r)
        order = rng.permutation(len(y))
        for strat in strategies:
            tested = list(order[:n_init])
            for m in range(n_init, n_max + 1):
                evaluate = eval_at is None or m in eval_at or m == n_max
                need_gp = strat.startswith("active_gp") or (evaluate and strat != "random_cmh17")
                if not evaluate and not need_gp:
                    tested.append(int(order[m])); continue
                if not evaluate:
                    gp = _fit_gp(X[tested], y[tested], seed + r)
                elif strat == "random_cmh17":
                    est = b_basis_normal(y[tested])
                else:
                    gp = _fit_gp(X[tested], y[tested], seed + r)
                    sc = loo_scale(gp, X[tested], y[tested]) if strat.endswith("_cal") else 1.0
                    if strat.endswith("_np"):
                        sc = loo_scale(gp, X[tested], y[tested])
                        est = gp_lower_bound_np(gp, X[tested], y[tested], X, seed=seed + r + m, scale=sc)
                    else:
                        est = gp_lower_bound(gp, X, seed=seed + r + m, scale=sc)
                if evaluate:
                    out.append({"repeat": r, "strategy": strat, "n_tested": m, "estimate": est,
                                "truth_p10": truth, "error": est - truth})
                if m == n_max:
                    break
                if strat.startswith("active_gp"):
                    untested = np.setdiff1d(np.arange(len(y)), tested)
                    _, sd = gp.predict(X[untested], return_std=True)
                    tested.append(int(untested[np.argmax(sd)]))
                else:
                    tested.append(int(order[m]))
    return pd.DataFrame(out)


def summarise(res, tol_frac=0.03, min_conservative=0.9):
    """Median |error|, fraction conservative, and per-strategy coupons-to-target.

    Target: median |error| within tol_frac of truth AND conservative in at least
    min_conservative of repeats. The 0.9 default is the most a 10-repeat run can
    resolve below the nominal 0.95; use more repeats before quoting a number.
    """
    g = res.assign(abs_err=res.error.abs(), conservative=res.error <= 0)
    curve = g.groupby(["strategy", "n_tested"]).agg(
        median_abs_err=("abs_err", "median"), frac_conservative=("conservative", "mean"),
        median_estimate=("estimate", "median")).reset_index()
    truth = res.truth_p10.iloc[0]
    hit = {}
    for s, c in curve.groupby("strategy"):
        ok = c[(c.median_abs_err <= tol_frac * abs(truth)) & (c.frac_conservative >= min_conservative)]
        hit[s] = int(ok.n_tested.min()) if len(ok) else None
    return curve, hit
