"""Wire specification windows and compliance checks (wt%)."""
from .paths import load_json

ELEMENTS = ("Al", "V", "Fe", "O", "C", "N", "H")


def load_specs():
    return load_json("wire_specs.json")


def check_compliance(chem, spec_name, specs=None):
    """Return (compliant, list_of_violations). Missing elements are reported, not assumed."""
    specs = specs or load_specs()
    limits = specs[spec_name]["limits"]
    problems = []
    for el, (lo, hi) in limits.items():
        if el not in chem or chem[el] is None:
            problems.append(f"{el}: not reported")
            continue
        v = chem[el]
        if v < lo - 1e-12 or v > hi + 1e-12:
            problems.append(f"{el}={v:.4g} outside [{lo}, {hi}]")
    return (len(problems) == 0, problems)
