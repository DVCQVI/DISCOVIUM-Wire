"""Smoke tests: the pipeline runs end to end and labels synthetic data."""
import json
from discovium_wire.lots import sample_lots
from discovium_wire.passport import build_passport, write_passport
from discovium_wire.replay import run_replay, summarise
from discovium_wire.synthetic import make_dataset


def test_passport_roundtrip(tmp_path):
    row = sample_lots("ERTi-5", n=2, seed=0).iloc[0]
    p = build_passport(row, n_grid=3)
    assert p["spec_compliant"]
    assert p["strength_prediction"]["status"] == "not_computed"
    write_passport(p, tmp_path)
    assert json.loads((tmp_path / f"{p['lot_id']}.json").read_text())["lot_id"] == p["lot_id"]
    assert "Computational materials passport" in (tmp_path / f"{p['lot_id']}.md").read_text()


def test_synthetic_is_labelled():
    assert make_dataset(n=20).synthetic.all()


def test_replay_runs_small():
    df = make_dataset(n=60, seed=1)
    res = run_replay(df, ["power_W", "speed_mm_s", "O_eq", "Al_eq"], n_init=5, n_max=8, n_repeats=1)
    curve, hit = summarise(res)
    assert set(res.strategy) == {"random_cmh17", "active_gp", "random_gp_np", "active_gp_np"}
    assert len(curve) == 4 * 4
