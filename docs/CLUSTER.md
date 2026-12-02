# Running on the UO cluster (orthus -> voltar)

Read DISCOVIUM's `docs/CLUSTER_OPERATIONS_GUIDE.md` first. The short version:

## Access

```bash
ssh DQV@orthus.nic.uoregon.edu     # gateway only: run nothing here
ssh voltar
```

`ssh -J` is flaky on this network; the two-hop always works.

## One-time setup

```bash
export TMPDIR=/storage/users/DQV/tmp && mkdir -p "$TMPDIR"
mkdir -p /storage/users/DQV/wire && cd /storage/users/DQV/wire
git clone https://github.com/DVCQVI/DISCOVIUM-Wire.git
cd DISCOVIUM-Wire
conda env create -p /storage/users/DQV/wire/env -f environment.yml
conda activate /storage/users/DQV/wire/env
python -m ipykernel install --user --name discovium-wire --display-name "DISCOVIUM-Wire"
pytest -q
```

voltar reaches github.com over HTTPS (checked 30 November 2026). For pushing,
use a fine-grained personal access token scoped to this repository only
(GitHub, Settings, Developer settings, Fine-grained tokens, Contents read/write),
and let git cache it: `git config credential.helper store`.

## Notebooks

Do NOT use VS Code or Cursor Remote-SSH (its background server drew an
administrator complaint). Instead:

```bash
# on voltar, inside tmux so it survives disconnects
tmux new -s jl
conda activate /storage/users/DQV/wire/env
jupyter lab --no-browser --port 8890 --notebook-dir /storage/users/DQV/wire/DISCOVIUM-Wire
```

```bash
# on the laptop: chain two tunnels (orthus side uses 18890 to avoid clashes)
ssh -L 8890:localhost:18890 DQV@orthus.nic.uoregon.edu -t ssh -L 18890:localhost:8890 voltar
```

Open the `http://localhost:8890/lab?token=...` URL that Jupyter printed. Shut
JupyterLab down (`tmux kill-session -t jl`) when you finish for the day.
Lost the link? `jupyter server list` on voltar prints it again.

## The run, publish, pull loop (use this every time)

Results never live inside notebook files. Run notebooks headless, push
`outputs/` to a results branch, and keep `main` clean so `git pull` always works.

```bash
cd /storage/users/DQV/wire/DISCOVIUM-Wire
conda activate /storage/users/DQV/wire/env
git checkout main && git pull                    # 1. latest code
bash scripts/run_notebooks.sh                    # 2. all notebooks (or: ... run_notebooks.sh 02)
bash scripts/publish_results.sh "what you ran"   # 3. outputs/ -> new results-<date>-<commit> branch
```

`run_notebooks.sh` writes executed copies to `outputs/executed/` and leaves the
tracked notebooks untouched. `publish_results.sh` refuses to run if tracked
files have local changes, records the host and source commit in the commit
message, pushes, and switches back to your branch.

If you ran a notebook interactively in JupyterLab and `git pull` complains that
a notebook "would be overwritten", strip the outputs and pull again:

```bash
python scripts/strip_notebooks.py && git pull
```

CI fails if a notebook with outputs is committed (`tests/test_notebooks_clean.py`).

## Batch runs

Everything here is light (single-core, minutes). Rules:

- Stay off `athena`. Use `short` (default in `polite_submit.py`) or `axis`.
- Submit only through `scripts/polite_submit.py`. It refuses to submit while
  anyone else has jobs on the partition and treats an unanswerable `squeue`
  as busy.
- Dry run, then canary, then batch, and cap concurrency with `%N`:

```bash
python scripts/polite_submit.py --dry-run -- --array=0-0 scripts/sweep_array.sbatch
python scripts/polite_submit.py -- --array=0-0 scripts/sweep_array.sbatch      # canary: check it by hand
python scripts/polite_submit.py -- --array=1-9%4 scripts/sweep_array.sbatch    # batch, 4 at a time
```

- Never leave a batch unattended. `squeue -u $USER` before you log out.
