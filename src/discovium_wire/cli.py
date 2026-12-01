"""Command line: python -m discovium_wire.cli {passports,sweep,replay} ..."""
import argparse
import json
from pathlib import Path

from .paths import OUTPUTS, load_json


def main(argv=None):
    ap = argparse.ArgumentParser(prog="discovium_wire")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("passports"); a.add_argument("--spec", default="ERTi-5")
    a.add_argument("--n", type=int, default=8); a.add_argument("--seed", type=int, default=0)
    a.add_argument("--tdb"); a.add_argument("--out", default=str(OUTPUTS / "passports"))
    b = sub.add_parser("sweep"); b.add_argument("--process", default="laser_wire")
    b.add_argument("--n", type=int, default=15); b.add_argument("--out", default=str(OUTPUTS / "sweeps"))
    c = sub.add_parser("replay"); c.add_argument("--data", help="CSV of real tensile data; omit for SYNTHETIC")
    c.add_argument("--repeats", type=int, default=10); c.add_argument("--n-max", type=int, default=40)
    c.add_argument("--out", default=str(OUTPUTS / "replay"))
    args = ap.parse_args(argv)

    if args.cmd == "passports":
        from .lots import sample_lots
        from .passport import build_passport, write_passport
        lots = sample_lots(args.spec, args.n, args.seed)
        for _, row in lots.iterrows():
            write_passport(build_passport(row, args.tdb), args.out)
        print(f"wrote {len(lots)} passports to {args.out}")
    elif args.cmd == "sweep":
        from .meltpool import sweep
        Path(args.out).mkdir(parents=True, exist_ok=True)
        df = sweep(load_json("ti64_thermophysical.json"), load_json("process_windows.json")[args.process], args.n, args.n)
        f = Path(args.out) / f"sweep_{args.process}.csv"; df.to_csv(f, index=False); print(f"wrote {f}")
    elif args.cmd == "replay":
        import pandas as pd
        from .replay import run_replay, summarise
        if args.data:
            df = pd.read_csv(args.data); tag = "real"
        else:
            from .synthetic import make_dataset
            df = make_dataset(); tag = "SYNTHETIC"
        feats = ["power_W", "speed_mm_s", "O_eq", "Al_eq"]
        res = run_replay(df, feats, n_max=args.n_max, n_repeats=args.repeats)
        Path(args.out).mkdir(parents=True, exist_ok=True)
        res.to_csv(Path(args.out) / f"replay_{tag}.csv", index=False)
        curve, hit = summarise(res)
        curve.to_csv(Path(args.out) / f"replay_curve_{tag}.csv", index=False)
        print(json.dumps({"data": tag, "coupons_to_target": hit}, indent=2))


if __name__ == "__main__":
    main()
