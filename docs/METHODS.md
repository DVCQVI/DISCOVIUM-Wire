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
