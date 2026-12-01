"""Composition descriptors for Ti alloys (all inputs wt%).

These are established empirical relations, used as screening descriptors, not as
property predictions. Each function documents its source family; verify the
coefficients against the original reference before quoting them in a proposal.
"""

def al_equivalent(c):
    """Rosenberg aluminium equivalent: Al + Sn/3 + Zr/6 + 10(O + C + 2N).
    Interstitial-weighted alpha-stabiliser content; tracks alpha strengthening
    and ordering (Ti3Al) risk."""
    g = lambda k: c.get(k, 0.0) or 0.0
    return g("Al") + g("Sn") / 3 + g("Zr") / 6 + 10 * (g("O") + g("C") + 2 * g("N"))


def mo_equivalent(c):
    """Molybdenum equivalent (beta-stabiliser strength):
    Mo + 0.67V + 0.44W + 0.28Nb + 0.22Ta + 2.9Fe + 1.6Cr + 1.25Ni + 1.7Mn + 1.7Co."""
    g = lambda k: c.get(k, 0.0) or 0.0
    return (g("Mo") + 0.67 * g("V") + 0.44 * g("W") + 0.28 * g("Nb") + 0.22 * g("Ta")
            + 2.9 * g("Fe") + 1.6 * g("Cr") + 1.25 * g("Ni") + 1.7 * g("Mn") + 1.7 * g("Co"))


def oxygen_equivalent(c):
    """Ogden-Jaffee style oxygen equivalent: O + 2N + 0.67C (wt%).
    The interstitial term that dominates strength and ductility scatter in Ti-6Al-4V."""
    g = lambda k: c.get(k, 0.0) or 0.0
    return g("O") + 2 * g("N") + 0.67 * g("C")


def beta_transus_C(c):
    """Empirical beta-transus estimate (deg C):
    882 + 21.1Al - 9.5Mo + 4.2Sn - 6.9Zr - 11.8V - 12.1Cr - 15.4Fe + 23.3Si + 123.0O.
    Widely quoted multi-linear correlation; expected accuracy about +/-15 C for
    Ti-6Al-4V. Replace with CALPHAD when a Ti database is available (thermo.py)."""
    g = lambda k: c.get(k, 0.0) or 0.0
    return (882 + 21.1 * g("Al") - 9.5 * g("Mo") + 4.2 * g("Sn") - 6.9 * g("Zr")
            - 11.8 * g("V") - 12.1 * g("Cr") - 15.4 * g("Fe") + 23.3 * g("Si") + 123.0 * g("O"))


def all_descriptors(c):
    return {
        "Al_eq": al_equivalent(c),
        "Mo_eq": mo_equivalent(c),
        "O_eq": oxygen_equivalent(c),
        "beta_transus_C": beta_transus_C(c),
    }
