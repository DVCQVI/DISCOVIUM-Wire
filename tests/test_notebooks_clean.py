"""Tracked notebooks must carry no outputs (results go to outputs/)."""
import json
from pathlib import Path

NB_DIR = Path(__file__).resolve().parents[1] / "notebooks"


def test_notebooks_have_no_outputs():
    bad = []
    for path in sorted(NB_DIR.glob("*.ipynb")):
        nb = json.loads(path.read_text())
        for c in nb["cells"]:
            if c["cell_type"] == "code" and (c.get("outputs") or c.get("execution_count") is not None):
                bad.append(path.name)
                break
    assert not bad, f"strip outputs first: python scripts/strip_notebooks.py ({bad})"
