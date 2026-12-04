#!/usr/bin/env bash
# Execute the notebooks WITHOUT touching the tracked copies.
# Executed copies (with outputs) go to outputs/executed/; figures and passports
# land in outputs/ as usual. Tracked notebooks stay clean, so `git pull` never
# conflicts.
#
#   bash scripts/run_notebooks.sh            # all notebooks
#   bash scripts/run_notebooks.sh 02         # only notebooks whose name starts with 02
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}" OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-1}"
mkdir -p outputs/executed
prefix="${1:-}"
shopt -s nullglob
nbs=(notebooks/${prefix}*.ipynb)
if [ ${#nbs[@]} -eq 0 ]; then echo "no notebooks match '${prefix}*'" >&2; exit 1; fi
for nb in "${nbs[@]}"; do
  echo "== running $nb"
  jupyter nbconvert --to notebook --execute --output-dir outputs/executed \
    --ExecutePreprocessor.timeout=3600 "$nb"
done
echo "done: executed copies in outputs/executed/, results in outputs/"
