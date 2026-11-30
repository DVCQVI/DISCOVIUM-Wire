#!/usr/bin/env python3
"""Submit a Slurm job only when the partition is clear. Adapted from DISCOVIUM's
scripts/polite_runner.py, which exists because the HEA campaign was shut down in
August 2026 for overloading a shared node.

Rules (see docs/CLUSTER.md):
  * never submit while another user has anything queued or running on the partition
  * fail closed: an unanswerable squeue/sinfo means BUSY, never free
  * --dry-run first, then a canary, then the batch
  * every decision is logged with a timestamp

Usage:
  python scripts/polite_submit.py --check-only
  python scripts/polite_submit.py --dry-run -- scripts/sweep_array.sbatch
  python scripts/polite_submit.py -- --array=0-0 scripts/sweep_array.sbatch     # canary
  python scripts/polite_submit.py -- --array=0-9%4 scripts/sweep_array.sbatch   # batch, max 4 at once
"""
import argparse, datetime, getpass, os, subprocess, sys

ME = getpass.getuser()
PARTITION = os.environ.get("POLITE_PARTITION", "short")
LOG = os.environ.get("POLITE_LOG", os.path.expanduser("~/discovium_wire_submissions.log"))


def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def others_on_partition():
    try:
        r = subprocess.run(["squeue", "-p", PARTITION, "-h", "-o", "%u"], capture_output=True, text=True, timeout=20)
        if r.returncode != 0:
            log(f"squeue returned {r.returncode}: assuming BUSY (fail closed)")
            return None
        return sorted({u for u in r.stdout.split() if u and u != ME})
    except Exception as e:
        log(f"squeue failed ({type(e).__name__}): assuming BUSY (fail closed)")
        return None


def partition_up():
    try:
        r = subprocess.run(["sinfo", "-p", PARTITION, "-h", "-o", "%T"], capture_output=True, text=True, timeout=20)
        states = set(r.stdout.split())
        return r.returncode == 0 and bool(states) and not states <= {"down", "drained", "draining", "down*"}
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("sbatch_args", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    args = [x for x in a.sbatch_args if x != "--"]
    others = others_on_partition()
    up = partition_up()
    clear = others == [] and up
    log(f"partition={PARTITION} up={up} other_users={others} clear={clear}")
    if a.check_only:
        sys.exit(0 if clear else 1)
    if not clear:
        log("NOT submitting: partition busy, down, or unanswerable. Try later.")
        sys.exit(1)
    cmd = ["sbatch", "-p", PARTITION] + args
    if a.dry_run:
        log("DRY RUN would run: " + " ".join(cmd))
        return
    r = subprocess.run(cmd, capture_output=True, text=True)
    log(f"submitted: {' '.join(cmd)} -> {r.stdout.strip() or r.stderr.strip()}")
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
