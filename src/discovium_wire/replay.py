"""Active-learning qualification replay.

Treat a pool of measured coupons as the population a qualification campaign is
trying to characterise. 'Test' coupons one at a time and, after each, estimate a
B-basis-type lower bound. Compare:

  random_cmh17  random coupon order, CMH-17 normal B-basis (the conventional route)
  random_gp     random order, GP-model estimator          (control: isolates the estimator)
  active_gp     GP picks the most uncertain coupon next,  GP-model estimator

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


def gp_lower_bound(gp, Xpool, n_draws=300, seed=0):
    draws = gp.sample_y(Xpool, n_samples=n_draws, random_state=seed)  # (n_pool, n_draws), includes noise
    p10 = np.percentile(draws, 10, axis=0)
    return float(np.percentile(p10, 5))


def run_replay(df, features, target="yield_MPa", n_init=5, n_max=40, n_repeats=10, seed=0,
               strategies=("random_cmh17", "random_gp", "active_gp")):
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
                if strat == "random_cmh17":
                    est = b_basis_normal(y[tested])
                else:
                    gp = _fit_gp(X[tested], y[tested], seed + r)
                    est = gp_lower_bound(gp, X, seed=seed + r + m)
                out.append({"repeat": r, "strategy": strat, "n_tested": m, "estimate": est,
                            "truth_p10": truth, "error": est - truth})
                if m == n_max:
                    break
                if strat == "active_gp":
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
