"""Clear outputs and execution counts from the tracked notebooks.

Run this if you ran a notebook interactively in JupyterLab and want to commit
an edit to its code, or before `git pull` if the pull complains that a notebook
would be overwritten. Results belong in outputs/, never in the notebook file.

    python scripts/strip_notebooks.py            # strip in place
    python scripts/strip_notebooks.py --check    # exit 1 if any notebook has outputs
"""
import json
import sys
from pathlib import Path

NB_DIR = Path(__file__).resolve().parents[1] / "notebooks"


def dirty_cells(nb):
    return [i for i, c in enumerate(nb["cells"])
            if c["cell_type"] == "code" and (c.get("outputs") or c.get("execution_count") is not None)]


def strip(nb):
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []
            c["execution_count"] = None
        c.get("metadata", {}).pop("execution", None)
    nb.get("metadata", {}).pop("language_info", None)  # differs per machine
    return nb


def main(argv):
    check = "--check" in argv
    bad = []
    for path in sorted(NB_DIR.glob("*.ipynb")):
        nb = json.loads(path.read_text())
        if dirty_cells(nb) or "language_info" in nb.get("metadata", {}):
            bad.append(path.name)
            if not check:
                path.write_text(json.dumps(strip(nb), indent=1, ensure_ascii=False) + "\n")
    if check:
        if bad:
            print("notebooks with outputs:", ", ".join(bad))
            return 1
        print("all notebooks clean")
        return 0
    print("stripped:", ", ".join(bad) if bad else "nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
