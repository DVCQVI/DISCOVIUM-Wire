"""B-basis statistics (CMH-17 / MMPDS normal-distribution method).

B-basis = a value that at least 90% of the population exceeds, with 95%
confidence. For a normal sample of size n: B = mean - k_B(n) * s, where
k_B(n) = t'_{0.95}(n-1, delta = z_{0.90} sqrt(n)) / sqrt(n)  (non-central t).
The tests check k_B against the CMH-17 tabulated values.
"""
import numpy as np
from scipy.stats import nct, norm


def k_factor(n, content=0.90, confidence=0.95):
    if n < 2:
        raise ValueError("need at least 2 observations")
    return nct.ppf(confidence, n - 1, norm.ppf(content) * np.sqrt(n)) / np.sqrt(n)


def b_basis_normal(x):
    x = np.asarray(x, float)
    return float(x.mean() - k_factor(len(x)) * x.std(ddof=1))


def population_p10(x):
    """The quantity a B-basis value is a conservative estimate of."""
    return float(np.percentile(np.asarray(x, float), 10))
