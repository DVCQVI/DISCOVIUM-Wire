# Working on DISCOVIUM-Wire

Everything about this project lives in this repository: code, data, methods,
results, and the reasoning behind them. Someone who joins later (a partner, an
intern, a Phase II hire) should be able to clone it, read `README.md` and
`docs/`, reproduce every figure, and keep going without asking anyone.

## Rules

1. **Code changes go through pull requests.** Branch from `main`, open a PR,
   let CI (`pytest -q`) pass, then merge. Never push straight to `main`.
2. **Results go on results branches, never on `main`.** Run with
   `scripts/run_notebooks.sh`, publish with `scripts/publish_results.sh`.
   Each results branch records the host and the source commit, and every
   passport carries the git hash in its provenance block.
3. **Notebooks stay clean.** No outputs in tracked notebooks; CI checks this.
   `python scripts/strip_notebooks.py` cleans them.
4. **Logic lives in the package, not in notebooks.** Notebooks call
   `src/discovium_wire/`; anything worth reusing gets a function and a test.
5. **Data carries its source.** Every row in `data/` cites where it came from
   (see `docs/DATA_CURATION.md`). Values not yet checked are marked `VERIFY`.
   Synthetic data is labeled SYNTHETIC in file names and figures.
6. **Fail closed.** A value that was not computed is recorded as
   `not_computed`, never guessed.
7. **Licensed data stays out of git.** CALPHAD databases (`*.tdb`) and any
   partner or ITAR-controlled data are git-ignored; point to them with
   environment variables (`DISCOVIUM_WIRE_TDB`).
8. **Be polite on shared clusters.** Follow `docs/CLUSTER.md`: no `athena`,
   submit through `scripts/polite_submit.py`, dry run, then canary, then batch.

## Before you open a PR

```bash
pytest -q
python scripts/strip_notebooks.py --check
```

Update `docs/` and the README status section when behavior or results change.
