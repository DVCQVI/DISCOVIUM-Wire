#!/bin/bash
# One array task = passports + melt-pool sweep for one lot seed. Light: 1 core, minutes.
# Submit ONLY through scripts/polite_submit.py (never straight to athena).
#SBATCH --job-name=dw-sweep
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x_%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "${DW_ENV:-/storage/users/DQV/wire/env}"
SEED=${SLURM_ARRAY_TASK_ID:-0}
python -m discovium_wire.cli passports --spec ERTi-5 --n 8 --seed "$SEED" --out "outputs/passports/seed_${SEED}"
echo "done seed=${SEED} on $(hostname)"
