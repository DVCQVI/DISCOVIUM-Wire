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
