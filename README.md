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
`02_active_learning_replay`.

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

## Status (30 November 2026)

- **Works:** lots, descriptors, melt-pool maps, passports, replay machinery, tests, notebooks.
- **No Ti CALPHAD database yet.** Until `DISCOVIUM_WIRE_TDB` points at one, all
  lots share nominal liquidus/solidus, so lot-to-lot differences show up only in
  the descriptors. Passports say so. Getting a Ti-Al-V-O(-Fe) database
  (partner's Thermo-Calc, or a published TDB) is the first decision.
- **No real tensile data yet.** The replay runs on clearly labelled SYNTHETIC data.
  Compiling published DED Ti-6Al-4V tensile results into
  `data/tensile_template.csv` format is the main data task (see `docs/DATA_CURATION.md`).
- **Known issue, GP lower bound under-covers.** On synthetic data the GP estimator
  is much more accurate than the CMH-17 route but is conservative in only about
  60 to 90% of repeats, below the nominal 95%, and worst when the GP picks the
  coupons. Calibrating it (hyperparameter uncertainty, conformal or
  jackknife correction) must be done before any "fewer coupons" claim is made.
- Physical property values in `data/` are representative and marked VERIFY.

## Layout

```
src/discovium_wire/   package
data/                 spec windows, thermophysical properties, process windows, data template
notebooks/            00 env check, 01 passports, 02 replay
scripts/              polite_submit.py (yields to other users), sweep_array.sbatch
tests/                validation anchors + smoke tests
docs/                 METHODS, CLUSTER, DATA_CURATION
```
