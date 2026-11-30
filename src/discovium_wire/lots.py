"""Virtual wire lots sampled inside a specification window.

Lots are Latin-hypercube samples of the spec box, so they span the variation a
supplier could legally ship. Two named anchor lots (lean and rich interstitials)
are always included so the extremes are explicit.
"""
import numpy as np
import pandas as pd
from scipy.stats import qmc
from .specs import load_specs


def sample_lots(spec_name="ERTi-5", n=8, seed=0, specs=None):
    specs = specs or load_specs()
    limits = specs[spec_name]["limits"]
    els = list(limits)
    lo = np.array([limits[e][0] for e in els])
    hi = np.array([limits[e][1] for e in els])
    u = qmc.LatinHypercube(d=len(els), seed=seed).random(n)
    X = lo + u * (hi - lo)
    df = pd.DataFrame(X, columns=els)
    df.insert(0, "lot_id", [f"{spec_name}-L{i+1:02d}" for i in range(n)])
    anchors = []
    for tag, frac in (("LEAN", 0.0), ("RICH", 1.0)):
        row = {e: limits[e][0] + 0.5 * (limits[e][1] - limits[e][0]) for e in els}
        for e in ("O", "N", "C", "H", "Fe"):
            if e in limits:
                row[e] = limits[e][0] + frac * (limits[e][1] - limits[e][0])
        row["lot_id"] = f"{spec_name}-{tag}"
        anchors.append(row)
    df = pd.concat([df, pd.DataFrame(anchors)[df.columns]], ignore_index=True)
    df["spec"] = spec_name
    return df
