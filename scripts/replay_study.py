#!/usr/bin/env python3
"""Multi-repeat B-basis replay study on SYNTHETIC data (both data shapes).

Splits the repeats across worker processes. Chunk k runs repeats
k*chunk .. (k+1)*chunk-1 with the same seeds a single serial run would use,
so the result does not depend on the number of workers.

Light enough for one node: about 10 s per repeat per shape on one core.
On voltar, run through scripts/replay_study.sbatch (polite_submit.py).

    python scripts/replay_study.py --repeats 200 --workers 4
"""
import argparse, json, os, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")

FEATS = ["power_W", "speed_mm_s", "O_eq", "Al_eq"]
STRATS = ["random_cmh17", "active_gp_np", "random_gp_np", "active_gp"]
LABELS = {"random_cmh17": "CMH-17 normal, random order (conventional)",
          "active_gp_np": "calibrated GP, active order (proposed)",
          "random_gp_np": "calibrated GP, random order",
          "active_gp": "raw GP, active order (not calibrated)"}


def _chunk(form, start, n, n_max):
    from discovium_wire.replay import run_replay
    from discovium_wire.synthetic import make_dataset
    df = make_dataset(n=300, form=form)
    res = run_replay(df, FEATS, n_max=n_max, n_repeats=n, seed=start)
    res["repeat"] += start
    res["form"] = form
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=200)
    ap.add_argument("--n-max", type=int, default=40)
    ap.add_argument("--forms", nargs="+", default=["linear", "alt"])
    ap.add_argument("--workers", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", 4)))
    ap.add_argument("--chunk", type=int, default=10)
    ap.add_argument("--out", default="outputs/replay_study")
    a = ap.parse_args()

    import pandas as pd
    from discovium_wire.replay import summarise
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    jobs = [(f, s, min(a.chunk, a.repeats - s)) for f in a.forms for s in range(0, a.repeats, a.chunk)]
    with ProcessPoolExecutor(a.workers) as ex:
        res = pd.concat(ex.map(_chunk, *zip(*jobs), [a.n_max] * len(jobs)), ignore_index=True)
    res.to_csv(out / "replay_runs_SYNTHETIC.csv", index=False)

    curves, summary = [], {"data": "SYNTHETIC", "repeats": a.repeats, "n_max": a.n_max,
                           "minutes": round((time.time() - t0) / 60, 1), "forms": {}}
    for f, r in res.groupby("form"):
        c, hit = summarise(r, min_conservative=0.95)
        c["form"] = f; curves.append(c)
        tab = c[c.n_tested.isin([10, 20, 30, 40])].pivot(index="n_tested", columns="strategy",
                                                          values=["median_abs_err", "frac_conservative"])
        summary["forms"][f] = {"coupons_to_target_3pct_95cov": hit, "truth_p10_MPa": float(r.truth_p10.iloc[0]),
                               "at": json.loads(tab.round(3).to_json(orient="index"))}
    curve = pd.concat(curves); curve.to_csv(out / "replay_curve_SYNTHETIC.csv", index=False)
    (out / "summary_SYNTHETIC.json").write_text(json.dumps(summary, indent=2))
    plot(curve, a.repeats, out / "replay_study_SYNTHETIC.png")
    print(json.dumps(summary, indent=2))


def plot(curve, repeats, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    style = {"random_cmh17": dict(c="#2a7f62", lw=2), "active_gp_np": dict(c="#d95f02", lw=2.5),
             "random_gp_np": dict(c="#7570b3", lw=1.2, ls="--"), "active_gp": dict(c="#999999", lw=1, ls=":")}
    forms = [f for f in ("linear", "alt") if f in set(curve.form)] + sorted(set(curve.form) - {"linear", "alt"})
    fig, ax = plt.subplots(len(forms), 2, figsize=(11, 3.6 * len(forms)), squeeze=False)
    names = {"linear": "normal scatter", "alt": "skewed scatter (control shape)"}
    for i, f in enumerate(forms):
        cf = curve[curve.form == f]
        for s in STRATS:
            c = cf[cf.strategy == s]
            ax[i, 0].plot(c.n_tested, c.median_abs_err, label=LABELS[s], **style[s])
            ax[i, 1].plot(c.n_tested, c.frac_conservative, label=LABELS[s], **style[s])
        ax[i, 0].set_ylabel("median |B estimate - true P10| (MPa)")
        ax[i, 1].set_ylabel("fraction of repeats conservative")
        ax[i, 1].axhline(0.95, ls=":", c="k", lw=1); ax[i, 1].set_ylim(0.5, 1.01)
        ax[i, 0].set_title(names.get(f, f), loc="left", fontsize=10)
        for a_ in ax[i]: a_.set_xlabel("coupons tested"); a_.grid(alpha=0.3)
    ax[0, 1].legend(fontsize=8, loc="lower right")
    fig.suptitle(f"B-basis replay, SYNTHETIC data, {repeats} repeats per shape")
    fig.tight_layout(); fig.savefig(path, dpi=200)


if __name__ == "__main__":
    main()
