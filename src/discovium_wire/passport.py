"""Computational materials passport for one wire lot.

A passport is a JSON record plus a one-page Markdown rendering. It carries the
lot's chemistry and spec compliance, composition descriptors, CALPHAD status,
predicted melt-pool solidification conditions across each DED process window,
and full provenance. Rule: a value that was not computed is recorded as not
computed, with a reason. Nothing is filled in with a plausible default.
"""
import datetime
import json
import subprocess
from pathlib import Path

from . import __version__
from .descriptors import all_descriptors
from .meltpool import sweep
from .paths import load_json, REPO
from .specs import check_compliance, ELEMENTS
from .thermo import liquidus_solidus


def _git_hash():
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=5).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def build_passport(lot_row, tdb_path=None, n_grid=5):
    chem = {e: float(lot_row[e]) for e in ELEMENTS if e in lot_row}
    spec = lot_row["spec"]
    ok, problems = check_compliance(chem, spec)
    props = dict(load_json("ti64_thermophysical.json"))
    th = liquidus_solidus(chem, tdb_path)
    props_source = "nominal Ti-6Al-4V (data/ti64_thermophysical.json)"
    if th.get("status") == "ok":
        props["T_liquidus_K"], props["T_solidus_K"] = th["T_liquidus_K"], th["T_solidus_K"]
        props_source = f"liquidus/solidus from CALPHAD ({th['tdb']})"
    windows = load_json("process_windows.json")
    proc = {}
    for name, w in windows.items():
        s = sweep(props, w, n_grid, n_grid)
        proc[name] = {
            "window": w,
            "G_K_per_m": [float(s.G_K_per_m.min()), float(s.G_K_per_m.max())],
            "cooling_rate_K_per_s": [float(s.cooling_rate_K_per_s.min()), float(s.cooling_rate_K_per_s.max())],
            "G_over_R_Ks_per_m2": [float(s.G_over_R_Ks_per_m2.min()), float(s.G_over_R_Ks_per_m2.max())],
            "pool_length_mm": [float(s.pool_length_mm.min()), float(s.pool_length_mm.max())],
        }
    return {
        "passport_version": "0.1",
        "lot_id": lot_row["lot_id"],
        "spec": spec,
        "chemistry_wt_pct": chem,
        "spec_compliant": ok,
        "spec_issues": problems,
        "descriptors": all_descriptors(chem),
        "calphad": th,
        "melt_pool_property_source": props_source,
        "process_windows": proc,
        "strength_prediction": {"status": "not_computed",
                                "reason": "no surrogate trained on real tensile data yet"},
        "provenance": {"package": f"discovium-wire {__version__}", "git": _git_hash(),
                       "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       "models": ["empirical descriptors (descriptors.py)",
                                  "Rosenthal point-source melt pool (meltpool.py)"]},
    }


def render_markdown(p):
    d, c = p["descriptors"], p["chemistry_wt_pct"]
    lines = [f"# Computational materials passport: {p['lot_id']}", "",
             f"Spec {p['spec']} | compliant: **{'yes' if p['spec_compliant'] else 'NO'}**"
             + ("" if p["spec_compliant"] else f" ({'; '.join(p['spec_issues'])})"), "",
             "## Chemistry (wt%)", "", "| " + " | ".join(c) + " |", "|" + "---|" * len(c),
             "| " + " | ".join(f"{v:.3f}" for v in c.values()) + " |", "",
             "## Descriptors", "",
             f"- Al equivalent: {d['Al_eq']:.2f}", f"- Mo equivalent: {d['Mo_eq']:.2f}",
             f"- O equivalent: {d['O_eq']:.3f} wt%", f"- Beta transus (empirical): {d['beta_transus_C']:.0f} C", "",
             f"## CALPHAD: {p['calphad']['status']}"
             + (f" ({p['calphad'].get('reason')})" if p['calphad']['status'] != 'ok' else ""), "",
             "## Predicted solidification across process windows", "",
             f"Melt-pool properties: {p['melt_pool_property_source']}", "",
             "| Process | G (K/mm) | Cooling rate (K/s) | G/R (K s/mm^2) | Pool length (mm) |",
             "|---|---|---|---|---|"]
    for k, w in p["process_windows"].items():
        f = lambda a, s=1.0, fmt="{:.0f}": f"{fmt.format(a[0]*s)} to {fmt.format(a[1]*s)}"
        lines.append(f"| {k} | {f(w['G_K_per_m'], 1e-3, '{:.1f}')} | {f(w['cooling_rate_K_per_s'])} | "
                     f"{f(w['G_over_R_Ks_per_m2'], 1e-6, '{:.2f}')} | {f(w['pool_length_mm'], 1, '{:.1f}')} |")
    sp = p["strength_prediction"]
    lines += ["", f"## Strength prediction: {sp['status']}" + (f" ({sp.get('reason')})" if sp['status'] != 'ok' else ""),
              "", "## Provenance", "", "```", json.dumps(p["provenance"], indent=2), "```", ""]
    return "\n".join(lines)


def write_passport(p, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"{p['lot_id']}.json").write_text(json.dumps(p, indent=2))
    (outdir / f"{p['lot_id']}.md").write_text(render_markdown(p))
