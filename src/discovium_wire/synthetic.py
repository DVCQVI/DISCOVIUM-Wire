"""SYNTHETIC tensile data, for exercising the replay machinery only.

Everything produced here is labelled synthetic=True. It is NOT preliminary data
and must never be plotted or quoted as such. The coefficients are illustrative
(chosen so yield strength lands in the range typical of as-deposited DED
Ti-6Al-4V) and exist so the code can be tested end to end before the real,
literature-compiled dataset (data/tensile_template.csv) is ready.
"""
import numpy as np
import pandas as pd
from .lots import sample_lots
from .descriptors import oxygen_equivalent, al_equivalent
from .meltpool import solidification
from .paths import load_json


def make_dataset(n=300, seed=0, form="linear"):
    """form='linear': additive model with normal noise.
    form='alt': control with a different shape (O x cooling-rate interaction,
    saturation, skewed lower-tail noise), so a calibration tuned on one form can
    be checked on another."""
    rng = np.random.default_rng(seed)
    props = load_json("ti64_thermophysical.json")
    windows = load_json("process_windows.json")
    lots = sample_lots("ERTi-5", n=24, seed=seed)
    rows = []
    for i in range(n):
        proc = "laser_wire" if rng.random() < 0.5 else "wire_arc"
        w = windows[proc]
        P = rng.uniform(*w["power_W"])
        vmm = rng.uniform(*w["speed_mm_s"])
        lot = lots.iloc[rng.integers(len(lots))]
        chem = {e: float(lot[e]) for e in ("Al", "V", "Fe", "O", "C", "N", "H")}
        cr = solidification(P, vmm / 1000, w["eta"], props)["cooling_rate_K_per_s"]
        oeq = oxygen_equivalent(chem)
        sd = 22.0 if proc == "laser_wire" else 32.0
        if form == "linear":
            ys = 640 + 900 * oeq + 30 * np.log10(cr) + rng.normal(0, sd)
        elif form == "alt":
            lc = np.log10(cr)
            ys = (700 + 1400 * oeq * (1 - np.exp(-lc / 2.5)) + 15 * lc
                  - rng.gamma(2.0, sd / 1.4) + sd * 1.4)  # skewed: long lower tail
        else:
            raise ValueError(form)
        rows.append({"process": proc, "power_W": P, "speed_mm_s": vmm, "lot_id": lot["lot_id"],
                     **chem, "O_eq": oeq, "Al_eq": al_equivalent(chem),
                     "log10_cooling_rate": np.log10(cr), "yield_MPa": ys, "synthetic": True})
    return pd.DataFrame(rows)
