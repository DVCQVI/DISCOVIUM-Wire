"""Validation anchors. These are physics and statistics checks, not unit tests:
if one fails, every downstream number is suspect. Do not loosen one to make a run pass."""
import numpy as np
import pytest

from discovium_wire.bbasis import k_factor, b_basis_normal
from discovium_wire.descriptors import beta_transus_C, al_equivalent, oxygen_equivalent
from discovium_wire.lots import sample_lots
from discovium_wire.meltpool import temperature, pool_geometry, solidification
from discovium_wire.paths import load_json
from discovium_wire.specs import check_compliance
from discovium_wire.thermo import liquidus_solidus

PROPS = load_json("ti64_thermophysical.json")
TI64 = {"Al": 6.0, "V": 4.0, "Fe": 0.15, "O": 0.15, "C": 0.02, "N": 0.01, "H": 0.005}


# 1. B-basis tolerance factors match CMH-17 tabulated values
@pytest.mark.parametrize("n,k", [(5, 3.407), (10, 2.355), (20, 1.926), (30, 1.777)])
def test_k_factor_matches_cmh17(n, k):
    assert k_factor(n) == pytest.approx(k, abs=2e-3)


def test_b_basis_is_conservative_on_normal_population():
    rng = np.random.default_rng(1)
    true_p10 = 900 - 1.2816 * 30
    hits = sum(b_basis_normal(rng.normal(900, 30, 15)) <= true_p10 for _ in range(4000))
    assert 0.93 <= hits / 4000 <= 0.97          # 95% confidence by construction


# 2. Beta transus of nominal Ti-6Al-4V lands in the accepted ~980-1000 C band (+/- correlation error)
def test_beta_transus_ti64():
    assert 960 <= beta_transus_C(TI64) <= 1010


def test_oxygen_raises_beta_transus_and_al_eq():
    lean, rich = dict(TI64, O=0.10), dict(TI64, O=0.20)
    assert beta_transus_C(rich) > beta_transus_C(lean)
    assert al_equivalent(rich) - al_equivalent(lean) == pytest.approx(1.0)
    assert oxygen_equivalent(rich) > oxygen_equivalent(lean)


# 3. Rosenthal: numerical isotherm reproduces the closed-form trailing length,
#    and the closed-form G matches a finite-difference gradient
def test_rosenthal_trailing_length_and_gradient():
    P, v, eta = 2000.0, 0.005, 0.4
    g = pool_geometry(P, v, eta, PROPS)
    k, TL, T0 = PROPS["conductivity_W_mK"], PROPS["T_liquidus_K"], PROPS["T_preheat_K"]
    assert g["trail_m"] == pytest.approx(eta * P / (2 * np.pi * k * (TL - T0)), rel=1e-9)
    assert temperature(-g["trail_m"], 0, 0, P, v, eta, PROPS) == pytest.approx(TL, rel=1e-9)
    h = 1e-7
    fd = (temperature(-g["trail_m"] + h, 0, 0, P, v, eta, PROPS)
          - temperature(-g["trail_m"] - h, 0, 0, P, v, eta, PROPS)) / (2 * h)
    assert solidification(P, v, eta, PROPS)["G_K_per_m"] == pytest.approx(fd, rel=1e-4)


def test_more_heat_input_means_bigger_pool_slower_cooling():
    a = solidification(1500, 0.005, 0.4, PROPS)["cooling_rate_K_per_s"]
    b = solidification(3000, 0.005, 0.4, PROPS)["cooling_rate_K_per_s"]
    assert b < a
    assert pool_geometry(3000, 0.005, 0.4, PROPS)["length_m"] > pool_geometry(1500, 0.005, 0.4, PROPS)["length_m"]


# 4. Virtual lots stay inside the spec they were drawn from
@pytest.mark.parametrize("spec", ["ERTi-5", "ERTi-23"])
def test_lots_are_spec_compliant(spec):
    lots = sample_lots(spec, n=12, seed=3)
    for _, r in lots.iterrows():
        ok, why = check_compliance({e: r[e] for e in ("Al", "V", "Fe", "O", "C", "N", "H")}, spec)
        assert ok, why


def test_compliance_flags_out_of_spec_and_missing():
    ok, why = check_compliance(dict(TI64, O=0.30), "ERTi-5")
    assert not ok and any("O=" in w for w in why)
    ok, why = check_compliance({"Al": 6.0}, "ERTi-5")
    assert not ok and any("not reported" in w for w in why)


# 5. CALPHAD layer fails closed with no database instead of inventing numbers
def test_thermo_fails_closed(monkeypatch):
    monkeypatch.delenv("DISCOVIUM_WIRE_TDB", raising=False)
    assert liquidus_solidus(TI64)["status"] == "not_computed"


# 6. CALPHAD layer reproduces a known binary when given a database (pycalphad's own Al-Mg test TDB)
def test_thermo_on_reference_binary():
    pytest.importorskip("pycalphad")
    import os, pycalphad
    tdb = os.path.join(os.path.dirname(pycalphad.__file__), "tests", "databases", "Al-Mg_Zhong.tdb")
    if not os.path.exists(tdb):
        pytest.skip("pycalphad test databases not installed")
    r = liquidus_solidus({"Al": 5.0}, tdb, elements=["MG", "AL"], T_range=(700, 1000), dT=5)
    assert r["status"] == "ok"
    assert 880 <= r["T_liquidus_K"] <= 910      # Mg-5Al liquidus ~ 893 K
    assert 815 <= r["T_solidus_K"] <= 865       # equilibrium solidus ~ 840 K


# 7. Closed-form GP leave-one-out residuals equal brute-force refits (the calibration rests on this)
def test_gp_loo_closed_form_matches_brute_force():
    from sklearn.preprocessing import StandardScaler
    from discovium_wire.replay import _fit_gp, loo_residuals
    from discovium_wire.synthetic import make_dataset
    df = make_dataset(20, seed=3)
    X = StandardScaler().fit_transform(df[["power_W", "speed_mm_s", "O_eq", "Al_eq"]])
    y = df.yield_MPa.to_numpy()
    gp = _fit_gp(X, y, 0)
    K = gp.kernel_(X)
    ys = (y - gp._y_train_mean) / gp._y_train_std
    brute = []
    for i in range(len(y)):
        m = np.arange(len(y)) != i
        mu = K[m, i] @ np.linalg.solve(K[np.ix_(m, m)], ys[m])
        brute.append((ys[i] - mu) * gp._y_train_std)
    assert np.allclose(loo_residuals(gp, X, y), brute, rtol=1e-6, atol=1e-6)
