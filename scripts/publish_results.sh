#!/usr/bin/env bash
# Push the contents of outputs/ to a new results branch, then return to the
# branch you were on. Code branches never carry results; results branches never
# carry code changes.
#
#   bash scripts/publish_results.sh "short note on what was run"
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
note="${1:-results}"
if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "refusing: tracked files have local changes (run: git status)." >&2
  echo "notebook outputs? run: python scripts/strip_notebooks.py" >&2
  exit 1
fi
src_branch="$(git rev-parse --abbrev-ref HEAD)"
src_commit="$(git rev-parse --short HEAD)"
branch="results-$(date +%Y%m%d-%H%M)-${src_commit}"
if [ -z "$(ls -A outputs | grep -v '^.gitkeep$')" ]; then
  echo "refusing: outputs/ is empty, nothing to publish." >&2; exit 1
fi
git switch -c "$branch"
git add -f outputs/
git commit -m "Results: ${note}" -m "Produced on $(hostname -s) from ${src_branch} @ ${src_commit}."
git push -u origin "$branch"
git switch "$src_branch"
echo "published $branch"
