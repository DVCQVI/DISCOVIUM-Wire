"""Analytical melt-pool thermal model (Rosenthal moving point source).

Steady-state temperature around a point heat source moving at speed v over a
semi-infinite body with constant properties:

    T - T0 = (eta P) / (2 pi k R) * exp(-v (xi + R) / (2 alpha)),   R = sqrt(xi^2 + y^2 + z^2)

with xi the coordinate along travel (positive ahead of the source). On the
trailing centreline (xi < 0, y = z = 0) the exponential is exactly 1, which gives
closed forms used here and checked in the tests:

    trailing length       L  = eta P / (2 pi k (T_L - T0))
    thermal gradient      G  = 2 pi k (T_L - T0)^2 / (eta P)
    solidification rate   R  = v                       (tail of the pool)
    cooling rate          dT/dt = G v

Rosenthal ignores convection, latent heat, wire feed and temperature-dependent
properties, so absolute numbers are order-of-magnitude. What it is good for in a
screen is RANKING: how a lot's liquidus/solidus and a process setting move G,
R, G/R (morphology) and G*R (scale) relative to one another.
"""
import numpy as np
from scipy.optimize import brentq


def _diffusivity(props):
    return props["conductivity_W_mK"] / (props["density_kg_m3"] * props["heat_capacity_J_kgK"])


def temperature(xi, y, z, P, v, eta, props):
    """Temperature (K) at moving-frame point (m)."""
    k = props["conductivity_W_mK"]
    a = _diffusivity(props)
    T0 = props["T_preheat_K"]
    R = np.sqrt(xi**2 + y**2 + z**2)
    return T0 + eta * P / (2 * np.pi * k * R) * np.exp(-v * (xi + R) / (2 * a))


def pool_geometry(P, v, eta, props, T_iso=None):
    """Length (trailing + leading), half-width and depth (m) of the T_iso isotherm."""
    T_iso = T_iso or props["T_liquidus_K"]
    k, T0 = props["conductivity_W_mK"], props["T_preheat_K"]
    L_trail = eta * P / (2 * np.pi * k * (T_iso - T0))
    f = lambda xi: temperature(xi, 0, 0, P, v, eta, props) - T_iso
    L_lead = brentq(f, 1e-9, L_trail)
    xs = np.linspace(-L_trail * 0.999, L_lead * 0.999, 400)
    half_w = 0.0
    for xi in xs:
        g = lambda y: temperature(xi, y, 0, P, v, eta, props) - T_iso
        if g(1e-12) > 0:
            half_w = max(half_w, brentq(g, 1e-12, L_trail))
    return {"length_m": L_trail + L_lead, "trail_m": L_trail, "lead_m": L_lead,
            "half_width_m": half_w, "depth_m": half_w}  # point source: depth = half-width


def solidification(P, v, eta, props, T_iso=None):
    """G (K/m), R (m/s), cooling rate (K/s), G/R and G*R at the trailing edge."""
    T_iso = T_iso or props["T_liquidus_K"]
    k, T0 = props["conductivity_W_mK"], props["T_preheat_K"]
    G = 2 * np.pi * k * (T_iso - T0) ** 2 / (eta * P)
    R = v
    return {"G_K_per_m": G, "R_m_per_s": R, "cooling_rate_K_per_s": G * R,
            "G_over_R_Ks_per_m2": G / R, "GR_K_per_s": G * R}


def sweep(props, window, n_power=7, n_speed=7):
    """Grid over a process window. window: dict(power_W=[lo,hi], speed_mm_s=[lo,hi], eta=..)."""
    rows = []
    for P in np.linspace(*window["power_W"], n_power):
        for vmm in np.linspace(*window["speed_mm_s"], n_speed):
            v = vmm / 1000.0
            s = solidification(P, v, window["eta"], props)
            g = pool_geometry(P, v, window["eta"], props)
            rows.append({"power_W": P, "speed_mm_s": vmm,
                         "heat_input_J_per_mm": P / vmm, **s,
                         "pool_length_mm": g["length_m"] * 1e3,
                         "pool_width_mm": 2 * g["half_width_m"] * 1e3})
    import pandas as pd
    return pd.DataFrame(rows)
