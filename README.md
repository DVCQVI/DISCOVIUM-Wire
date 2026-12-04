# DISCOVIUM-Wire

The wire-feedstock arm of DISCOVIUM, built for Navy STTR topic DON27TZ02-NV013
(AM-tailored wire feedstock for naval directed energy deposition).

**Quantum Ventura Inc. · private repository.** Do not make it public, and do not
add collaborators without checking data rights first.

## What it does

The topic's complaint is that DED wire is made to welding specs, and no
computational chain starts at the wire. This repo is a small working version of
that chain for Ti-6Al-4V:

| Step | Module | Output |
|---|---|---|
| Virtual wire lots across the legal spec window (ERTi-5 / ERTi-23) | `lots.py`, `specs.py` | lot table, compliance check |
| Composition descriptors (Al eq, Mo eq, O eq, beta transus) | `descriptors.py` | per-lot descriptors |
| CALPHAD liquidus / solidus / freezing range (optional, needs a TDB) | `thermo.py` | per-lot thermodynamics, or `not_computed` |
| Melt-pool solidification across laser-wire and wire-arc windows | `meltpool.py` | G, R, cooling rate, G/R, pool size |
| Computational materials passport per lot | `passport.py` | JSON + one-page Markdown |
| Active-learning B-basis replay | `replay.py`, `bbasis.py` | coupons-to-target curves |

## Quick start (on voltar)

See [`docs/CLUSTER.md`](docs/CLUSTER.md) for the full, cluster-safe setup.

```bash
conda env create -p /storage/users/DQV/wire/env -f environment.yml
conda activate /storage/users/DQV/wire/env
python -m ipykernel install --user --name discovium-wire --display-name "DISCOVIUM-Wire"
pytest -q                                          # validation anchors: run these first
python -m discovium_wire.cli passports --n 8       # -> outputs/passports/
python -m discovium_wire.cli replay                # SYNTHETIC until real data exists
```

Notebooks, in order: `00_environment_check`, `01_wire_lot_passports`,
`02_active_learning_replay`. Run them headless with `bash scripts/run_notebooks.sh`
and push results with `bash scripts/publish_results.sh "note"`; see
[`docs/CLUSTER.md`](docs/CLUSTER.md#the-run-publish-pull-loop-use-this-every-time)
and [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Validation anchors

`tests/test_anchors.py` is the gate. If one fails, every downstream number is suspect.

1. B-basis tolerance factors reproduce the CMH-17 table (n = 5, 10, 20, 30), and the
   normal B-basis is conservative 95% of the time on a simulated population.
2. Empirical beta transus of nominal Ti-6Al-4V lands in 960 to 1010 C.
3. The numerical Rosenthal isotherm reproduces the closed-form trailing length,
   and the closed-form gradient matches a finite difference.
4. Every virtual lot is inside the spec it was drawn from.
5. The CALPHAD layer fails closed with no database, and reproduces a reference
   binary (Mg-5Al) when given one.

## Status (1 December 2026)

- **Works:** lots, descriptors, melt-pool maps, passports, calibrated replay, tests, notebooks.
- **GP lower bound calibrated.** The raw GP bound was conservative in only 65 to
  93% of repeats. The calibrated estimator (`active_gp_np`: leave-one-out spread
  inflation plus resampled residual noise) reaches 97 to 100% on normal scatter
  and 86 to 94% on skewed scatter, where the CMH-17 normal method itself reaches
  only 90 to 94%. It matches the accuracy CMH-17 has at 30 coupons with about 20.
  These numbers are from **synthetic data** (200 repeats, two data shapes, see
  `docs/METHODS.md`). They show the method works; they are not evidence about
  real wire.
- **No Ti CALPHAD database.** No open, ready-to-use Ti-Al-V(-O) TDB was found
  (published assessments give partial parameter tables only). The practical route
  is a partner's Thermo-Calc TCTI license; set `DISCOVIUM_WIRE_TDB` once a TDB is
  exported. NIMS CPDDB offers assessed binary TDBs (Al-Ti, Ti-V, Al-V among 500+ systems) free after MatNavi registration (doi:10.48505/NIMS.3060; redistribution not allowed, so keep TDBs out of git). Until then all lots share nominal liquidus/solidus.
- **Real tensile data: seed only.** `data/ti64_ded_tensile_seed.csv` holds 29 rows from 10 sources (13 with yield, power and speed together); it started at 5 rows
  transcribed from three open-access papers, each with its source. Few papers
  report yield strength together with power and travel speed per coupon, so the
  replay cannot run on real data yet. See `docs/DATA_CURATION.md` for the plan.
- ERTi-5 limits checked against a published source; ERTi-23 and the
  thermophysical values in `data/` are still marked VERIFY.

## Layout

```
src/discovium_wire/   package
data/                 spec windows, thermophysical properties, process windows, data template
notebooks/            00 env check, 01 passports, 02 replay
scripts/              polite_submit.py (yields to other users), sweep_array.sbatch,
                      run_notebooks.sh, publish_results.sh, strip_notebooks.py
tests/                validation anchors + smoke tests
docs/                 METHODS, CLUSTER, DATA_CURATION
CONTRIBUTING.md       how work is organized: branches, PRs, results, data
```
