# Methods, and why each choice exists

## Rules carried over from DISCOVIUM

- **Missing means not computed, never invented.** A value that could not be
  computed is recorded with a status and a reason (`thermo.py`, passports). The
  HEA audit found 19 fabricated defaults; none are allowed here.
- **Synthetic data is labelled at the source** (`synthetic=True`) and the replay
  notebook prints the label on every figure.
- **Compare like with like.** The replay compares three strategies so that the
  effect of the test order is separated from the effect of the estimator.

## Wire lots

Latin-hypercube samples of the spec box for Al, V, Fe, O, C, N, H, plus LEAN
and RICH anchors where every interstitial and Fe sits at its lower or upper
limit. The spread across lots is the variation a supplier can legally ship,
which is exactly what a wire-lot passport has to resolve.

## Descriptors

Established empirical relations (Rosenberg Al equivalent, Mo equivalent,
oxygen equivalent, multi-linear beta transus). They are screening descriptors,
not property predictions. Verify each coefficient set against its original
reference before quoting it.

## Melt pool

Rosenthal moving point source with constant properties. Closed forms on the
trailing centreline give G, R = v and the cooling rate. It ignores convection,
latent heat, wire feed and temperature-dependent properties, so use it to rank
lots and settings against one another, not for absolute values. A
finite-element or calibrated semi-analytical model belongs to Phase I.

## B-basis and the replay

CMH-17 normal method: B = mean - k(n) s with the non-central-t tolerance
factor. The GP estimator draws joint posterior predictive samples over the
pool, takes each draw's 10th percentile, and reports the 5th percentile across
draws. Truth is the pool's empirical 10th percentile. Scoring uses both error
and the fraction of repeats in which the estimate is conservative, because an
accurate but unconservative allowable is not acceptable.

## Calibrating the GP lower bound (1 December 2026)

Problem: the raw GP bound was accurate but under-covered (conservative in
65 to 93% of repeats against a 95% target). Two causes: hyperparameters fitted
to few points make the GP over-confident, and Gaussian noise cannot represent a
long weak tail.

Fix (`active_gp_np`, `random_gp_np`):

1. **Spread inflation.** Closed-form leave-one-out z-scores of the tested
   coupons give an empirical calibration ratio; the factor used is its 95% upper
   confidence bound (chi-square, n degrees of freedom), never below 1.
2. **Non-parametric noise.** Latent-function draws are Gaussian (inflated by the
   factor); the noise added to them is resampled from the leave-one-out
   residuals, so skew reaches the 10th percentile.

Study: 200 repeats, 300-coupon pools, two synthetic shapes ("linear": additive,
normal scatter; "alt": interaction, saturation, skewed lower tail, used as a
control so the fix was not tuned to one shape). Fraction of repeats conservative:

| coupons | CMH-17 (lin / alt) | raw GP, active (lin / alt) | calibrated, active (lin / alt) |
|---|---|---|---|
| 10 | 0.96 / 0.93 | 0.74 / 0.67 | 0.98 / 0.86 |
| 20 | 0.98 / 0.90 | 0.80 / 0.75 | 0.97 / 0.90 |
| 30 | 0.98 / 0.92 | 0.87 / 0.76 | 0.98 / 0.93 |
| 40 | 0.98 / 0.94 | 0.93 / 0.72 | 1.00 / 0.94 |

Median absolute error (MPa) at 20 coupons: calibrated active 20.6 / 21.5;
CMH-17 needs 30 coupons for 24.2 / 20.1. Calibration costs accuracy relative to
the raw GP (which was wrong too often to use). On real data, coverage must be
re-measured; with skewed scatter both methods sit slightly under 95%.

## Rerun with the merged code (4 December 2026)

`scripts/replay_study.py --repeats 200` on the code merged in PR #2 (both
shapes, 200 repeats each, 4 workers, 14 minutes). This rerun supersedes the
1 December table for quoting. Results branch: `results-dec4-replay200`.

| coupons | CMH-17 conservative (normal / skewed) | calibrated active conservative (normal / skewed) | CMH-17 median error, MPa | calibrated active median error, MPa |
|---|---|---|---|---|
| 10 | 0.98 / 0.96 | 0.96 / 0.92 | 46.9 / 50.6 | 36.3 / 37.9 |
| 20 | 0.99 / 0.96 | 0.98 / 0.97 | 30.5 / 33.1 | 23.1 / 29.7 |
| 30 | 0.99 / 0.96 | 0.99 / 0.99 | 23.4 / 25.0 | 19.5 / 26.3 |
| 40 | 0.98 / 0.98 | 1.00 / 1.00 | 20.2 / 21.9 | 17.6 / 23.2 |

Coupons to reach a conservative estimate within 3% of the true 10th
percentile, conservative in at least 95% of repeats: normal scatter,
calibrated active 18 vs CMH-17 25; skewed scatter, 26 vs 26.

Reading: on normal scatter the calibrated active method matches CMH-17's
30-coupon accuracy with about 20 coupons. On the skewed control shape it is
more accurate only below about 20 coupons and under-covers (0.89 to 0.93)
below 15 coupons; beyond 25 coupons the two methods are equivalent. Claims
of coupon savings should therefore be tied to the scatter shape, which the
Phase I baseline will measure.
