from pathlib import Path
import json

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data"
OUTPUTS = REPO / "outputs"


def load_json(name):
    with open(DATA / name) as f:
        d = json.load(f)
    d.pop("_note", None)
    return d
