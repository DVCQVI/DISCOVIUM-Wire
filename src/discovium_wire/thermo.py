"""Optional CALPHAD layer (pycalphad).

Computes liquidus, solidus and equilibrium freezing range for a lot from a TDB
file. There is no open, redistributable Ti-Al-V-O database bundled here, so this
FAILS CLOSED: with no database, it returns status 'not_computed' and the passport
records that, rather than inventing numbers. Point DISCOVIUM_WIRE_TDB at a
database (e.g. a licensed Thermo-Calc export or a published Ti-Al-V TDB) to enable it.
"""
import os
import numpy as np


def _wt_to_molefrac(wt, masses):
    mol = {e: wt[e] / masses[e] for e in wt}
    s = sum(mol.values())
    return {e: v / s for e, v in mol.items()}


def liquidus_solidus(chem_wt, tdb_path=None, elements=None, T_range=(1500.0, 2100.0), dT=5.0):
    """Return dict with T_liquidus_K, T_solidus_K, freezing_range_K and status.

    chem_wt: wt% of solutes; balance element is the first in `elements` (default Ti).
    Only elements present in the database are used; dropped ones are listed.
    """
    tdb_path = tdb_path or os.environ.get("DISCOVIUM_WIRE_TDB")
    if not tdb_path or not os.path.exists(tdb_path):
        return {"status": "not_computed", "reason": "no TDB database configured"}
    from pycalphad import Database, equilibrium, variables as v
    from pycalphad.core.utils import extract_parameters  # noqa: F401  (import check)

    db = Database(tdb_path)
    elements = elements or ["TI"] + [e.upper() for e in chem_wt if e.upper() in db.elements]
    bal = elements[0]
    solutes = [e for e in elements[1:] if e.capitalize() in chem_wt or e in chem_wt]
    dropped = [e for e in chem_wt if e.upper() not in elements]
    masses = {"TI": 47.867, "AL": 26.982, "V": 50.942, "FE": 55.845, "O": 15.999,
              "N": 14.007, "C": 12.011, "H": 1.008, "ZN": 65.38, "MG": 24.305,
              "CU": 63.546, "NI": 58.693, "CR": 51.996, "SI": 28.086}
    wt = {e: float(chem_wt.get(e.capitalize(), chem_wt.get(e, 0.0))) for e in solutes}
    wt[bal] = 100.0 - sum(wt.values())
    x = _wt_to_molefrac(wt, masses)
    comps = elements + (["VA"] if "VA" in db.elements else [])
    phases = list(db.phases.keys())
    conds = {v.T: (T_range[0], T_range[1] + dT, dT), v.P: 101325, v.N: 1}
    for e in solutes:
        conds[v.X(e)] = x[e]
    eq = equilibrium(db, comps, phases, conds)
    T = np.asarray(eq.T.values)
    names = eq.Phase.values.squeeze()
    frac = eq.NP.values.squeeze()
    f_liq = np.array([np.nansum(np.where(names[i] == "LIQUID", frac[i], 0.0)) for i in range(len(T))])
    liq_full = np.where(f_liq > 0.999)[0]
    any_liq = np.where(f_liq > 1e-3)[0]
    if len(liq_full) == 0 or len(any_liq) == 0:
        return {"status": "failed", "reason": "liquid not bracketed in T range", "dropped_elements": dropped}
    TL, TS = float(T[liq_full[0]]), float(T[any_liq[0]])
    return {"status": "ok", "T_liquidus_K": TL, "T_solidus_K": TS,
            "freezing_range_K": TL - TS, "dropped_elements": dropped, "tdb": os.path.basename(tdb_path)}
