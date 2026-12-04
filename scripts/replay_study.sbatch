#!/bin/bash
# 200-repeat synthetic replay study. 4 cores, about 15 to 20 minutes.
# Submit ONLY through polite_submit.py:
#   POLITE_PARTITION=short python scripts/polite_submit.py -- scripts/replay_study.sbatch
#SBATCH --job-name=dw-replay
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "${DW_ENV:-/storage/users/DQV/wire/env}"
python scripts/replay_study.py --repeats "${REPEATS:-200}" --workers "${SLURM_CPUS_PER_TASK:-4}"
echo "done on $(hostname)"
