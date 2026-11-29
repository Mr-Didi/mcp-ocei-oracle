"""
OCEI v2.4.0 — Open Reference Physics, Astrodynamics & Economics Kernel.
Zero external dependencies (Python 3.9+ stdlib only).
Synchronized 1:1 with the production Cloudflare Worker at https://orbitcompute.ai/
Zenodo Concept DOI: 10.5281/zenodo.24181719 | License: CC-BY-4.0 / MIT
"""
from __future__ import annotations

import json
import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Optional

SCHEMA_VERSION = "2.4.0"
CONCEPT_DOI = "10.5281/zenodo.24181719"


def _round(val: float, dec: int = 2) -> float:
    q = Decimal("1") if dec == 0 else Decimal("0." + "0" * (dec - 1) + "1")
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


HARDWARE_PROFILES: Dict[str, Dict[str, Any]] = {
    "rubin_nvl72": {
        "id": "rubin_nvl72",
        "name": "NVIDIA Vera Rubin NVL72 (227 kW Nominal / 250 kW Starmind Class)",
        "node_kw": 250.0, "gpus_per_node": 72, "pflops_fp4_per_node": 3600.0,
        "native_precision": "FP4_SPARSE (50 PFLOPS/GPU; 25 PFLOPS dense)",
        "tokens_sec_per_mw": 420000.0, "capex_usd_per_kw": 24500.0,
        "rad_shield_factor": 1.00, "tj_knee_c": 78.0,
    },
    "starmind_ai1": {
        "id": "starmind_ai1",
        "name": "SpaceX Starmind AI1 Satellite (175 kW Avg / 250 kW Peak, 75 kW/t Raw, 160 m2 Rad)",
        "node_kw": 175.0, "gpus_per_node": 72, "pflops_fp4_per_node": 2800.0,
        "native_precision": "FP4_SPARSE (Vera Rubin / Terafab gen-1)",
        "tokens_sec_per_mw": 420000.0, "capex_usd_per_kw": 23500.0,
        "rad_shield_factor": 0.96, "tj_knee_c": 80.0,
    },
    "trillium_tpu_v6e": {
        "id": "trillium_tpu_v6e",
        "name": "Google Trillium TPU v6e Pod (125 kW Suncatcher Class — 918 TF BF16 / 1,836 TOPS INT8)",
        "node_kw": 125.0, "gpus_per_node": 64, "pflops_fp4_per_node": 117.5,
        "native_precision": "INT8_1836_TOPS / BF16_918_TFLOPS per chip (no native FP4)",
        "tokens_sec_per_mw": 195000.0, "capex_usd_per_kw": 19800.0,
        "rad_shield_factor": 0.88, "tj_knee_c": 78.0,
    },
    "blackwell_b200": {
        "id": "blackwell_b200",
        "name": "NVIDIA Blackwell GB200 NVL72 Module (120 kW Starcloud-2 Class)",
        "node_kw": 120.0, "gpus_per_node": 72, "pflops_fp4_per_node": 1440.0,
        "native_precision": "FP4_SPARSE (20 PFLOPS/GPU; 10 PFLOPS dense)",
        "tokens_sec_per_mw": 350000.0, "capex_usd_per_kw": 22000.0,
        "rad_shield_factor": 1.08, "tj_knee_c": 78.0,
    },
    "terafab_370k": {
        "id": "terafab_370k",
        "name": "Custom High-Tj Vacuum Silicon (250 kW Terafab 370K Class)",
        "node_kw": 250.0, "gpus_per_node": 72, "pflops_fp4_per_node": 4200.0,
        "native_precision": "FP4_SPARSE (High-Tj 95C vacuum-hardened)",
        "tokens_sec_per_mw": 465000.0, "capex_usd_per_kw": 21000.0,
        "rad_shield_factor": 0.78, "tj_knee_c": 95.0,
    },
}

LAUNCH_VEHICLES: Dict[str, Dict[str, float]] = {
    "starship_v3": {"payload_tons": 125.0, "cost_musd": 25.0},
    "starship_v4": {"payload_tons": 200.0, "cost_musd": 10.0},
    "new_glenn_9x4": {"payload_tons": 70.0, "cost_musd": 35.0},
}

SENSITIVITY_TRACKS: Dict[str, Dict[str, float]] = {
    "target": {"mass_mult": 1.00, "bus_cost_musd_per_ton": 0.28, "lv_payload_mult": 1.00, "lv_cost_mult": 1.00, "rad_eol_margin": 1.00},
    "conservative": {"mass_mult": 2.45, "bus_cost_musd_per_ton": 1.20, "lv_payload_mult": 0.80, "lv_cost_mult": 1.60, "rad_eol_margin": 1.25},
    "current_2026": {"mass_mult": 2.70, "bus_cost_musd_per_ton": 3.50, "lv_payload_mult": 0.18, "lv_cost_mult": 2.40, "rad_eol_margin": 1.30},
}

STORM_PROFILES: Dict[str, Dict[str, float]] = {
    "g0_quiet": {"kp": 1.00, "proton_pfu": 0.15, "bz_nt": 1.50, "f107": 140.0, "wind_kms": 350.0},
    "g3_storm": {"kp": 7.00, "proton_pfu": 120.0, "bz_nt": -14.0, "f107": 195.0, "wind_kms": 680.0},
    "g5_extreme": {"kp": 9.00, "proton_pfu": 2500.0, "bz_nt": -35.0, "f107": 265.0, "wind_kms": 980.0},
}


def evaluate_ocei_kernel(
    power_mw: float = 100.0,
    altitude_km: float = 650.0,
    beta_deg: float = 75.0,
    loop_temp_c: float = 80.0,
    hw: str = "rubin_nvl72",
    launch_vehicle: str = "starship_v3",
    realism_mode: str = "target",
    storm_mode: str = "g0_quiet",
    grid_price_usd_mwh: float = 115.0,
    earth_capex_factor: float = 1.0,
    annual_attrition_pct: float = 0.0,
    comm_intensity_bits_per_flop: float = 1e-8,
    distance_km: float = 10000.0,
    custom_storm: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    hp = HARDWARE_PROFILES[hw]
    lv = LAUNCH_VEHICLES[launch_vehicle]
    rm = SENSITIVITY_TRACKS[realism_mode]
    st = custom_storm if custom_storm is not None else STORM_PROFILES[storm_mode]

    nodes = math.ceil((power_mw * 1000.0) / hp["node_kw"])
    eff_kw = nodes * hp["node_kw"]
    eff_mw = eff_kw / 1000.0
    total_acc = nodes * hp["gpus_per_node"]

    # A. Orbital beta-angle eclipse integral & battery mass
    R_E, MU_E = 6371000.0, 3.986004418e14
    h_m = altitude_km * 1000.0
    beta_rad = math.radians(beta_deg)
    t_orb = 2.0 * math.pi * math.sqrt(((R_E + h_m) ** 3) / MU_E)
    beta_crit = math.asin(R_E / (R_E + h_m))
    t_ecl = 0.0
    if abs(beta_rad) < beta_crit:
        arg = math.sqrt(h_m * h_m + 2.0 * R_E * h_m) / ((R_E + h_m) * math.cos(beta_rad))
        t_ecl = (t_orb / math.pi) * math.acos(min(1.0, max(-1.0, arg)))
    sunlit = max(0.55, 1.0 - t_ecl / t_orb)
    ecl_min = _round(t_ecl / 60.0, 2)
    batt_t = _round((eff_kw * 1000.0 * (t_ecl / 3600.0)) / (0.80 * 0.95 * 280.0 * 1000.0) + eff_mw * 0.45, 2)

    # B. Stefan-Boltzmann radiative cooling & silicon Tj throttling
    SIGMA = 5.670374419e-8
    f_e = (R_E / (R_E + h_m)) ** 2
    i_am0 = 1361.0 + (st["f107"] - 150.0) * 0.008
    q_earth = f_e * (0.92 * 237.0 + 0.15 * 0.30 * i_am0 * max(0.15, math.cos(beta_rad)))
    t_k = loop_temp_c + 273.15
    q_emit = 2.0 * 0.92 * SIGMA * 0.85 * ((t_k ** 4) - (2.725 ** 4))
    q_net = _round(max(180.0, q_emit - q_earth), 1)
    rad_area = round(((eff_kw * 1000.0 * 0.94) / q_net) * rm["rad_eol_margin"])
    tj_knee = hp["tj_knee_c"]
    tj_fac = 1.0 if loop_temp_c <= tj_knee else max(0.75, 1.0 - (((loop_temp_c - tj_knee) / 42.0) ** 1.65) * 0.22)
    orb_pue = _round(1.016 + (0.006 if loop_temp_c < 70 else 0.002), 3)

    # C. AM0 solar array, Van Allen radiation belt & 5-yr TID
    cell_c = _round(92.0 * sunlit - 15.0 * (1.0 - sunlit), 1)
    temp_der = 1.0 - 0.002 * max(0.0, cell_c - 25.0)
    if altitude_km <= 800:
        va = 1.0
    elif altitude_km <= 6000:
        va = 1.0 + 17.0 * math.exp(-(((altitude_km - 3200.0) / 1400.0) ** 2))
    elif altitude_km <= 25000:
        va = 2.5 + 8.0 * math.exp(-(((altitude_km - 18000.0) / 6000.0) ** 2))
    else:
        va = 6.5
    tid_deg = min(0.15, (0.018 + math.log10(max(1.0, st["proton_pfu"])) * 0.003) * (va ** 0.35))
    tid_fac = (1.0 - ((1.0 - tid_deg) ** 5)) / (5.0 * tid_deg)
    eff_pv = _round(0.32 * temp_der * tid_fac, 4)
    sol_yield = _round(i_am0 * eff_pv * sunlit, 1)
    sol_area = round((eff_kw * 1000.0 * orb_pue) / sol_yield)

    # D. 25-MW fault-domain SEU & Young-Daly checkpointing
    dom_gpus = min(total_acc, 7200)
    per_gpu = 1.05e-5 * math.exp(0.32 * st["kp"]) * (1.0 + 0.42 * (max(0.05, st["proton_pfu"]) ** 0.38)) * hp["rad_shield_factor"] * va
    mtbf = _round((1.0 / max(0.001, dom_gpus * per_gpu)) * 60.0, 2)
    tau = _round(math.sqrt(2.0 * 0.42 * mtbf), 2)
    ecc = _round(min(18.0, 1.05 + 0.22 * st["kp"] + 0.55 * math.log10(max(1.0, st["proton_pfu"])) + 1.8 * math.log10(va)), 2)
    ckpt = _round(min(35.0, (0.42 / tau) * 100.0), 2)
    avail = _round(max(42.0, (100.0 - ecc - ckpt * 0.42) * tj_fac), 2)
    l1_lead_min = _round(1500000.0 / (max(250.0, st["wind_kms"]) * 60.0), 1)

    # E. Mass-coupled sizing, delta-V, TCO & dual breakeven invariance
    dry_bus = eff_kw / 135.0
    rad_t = (rad_area * 2.1) / 1000.0
    sol_t = (sol_area * 1.1) / 1000.0
    deorb_t = _round((dry_bus + rad_t + sol_t) * 0.045, 1)
    mmod_t = _round((dry_bus + rad_t + sol_t + batt_t + deorb_t) * 1.18 * rm["mass_mult"], 1)
    dv_fac = 1.0 if altitude_km <= 800 else max(0.22, 1.0 / (1.0 + 0.00018 * (altitude_km - 800.0)))
    eff_pl = _round(lv["payload_tons"] * rm["lv_payload_mult"] * dv_fac, 2)
    eff_cost = _round(lv["cost_musd"] * rm["lv_cost_mult"], 2)
    flights = math.ceil(mmod_t / eff_pl)

    hw_m = (eff_kw * hp["capex_usd_per_kw"]) / 1e6
    launch_m = _round(flights * eff_cost, 2)
    bus_m = _round(mmod_t * rm["bus_cost_musd_per_ton"], 2)
    ops_m = _round(eff_mw * 1.15, 2)
    orb_tco = _round(hw_m + launch_m + bus_m + ops_m, 2)

    earth_civil = _round(eff_mw * 18.2 * earth_capex_factor, 2)
    mwh_5yr = eff_mw * 1.32 * 43800.0
    earth_pwr = _round((mwh_5yr * grid_price_usd_mwh) / 1e6, 2)
    earth_om = _round(eff_mw * 2.65 * 5.0, 2)
    earth_tco = _round(_round(hw_m + earth_civil, 2) + earth_pwr + earth_om, 2)

    surv = 1.0 if annual_attrition_pct <= 0 else (1.0 - ((1.0 - annual_attrition_pct / 100.0) ** 5)) / (5.0 * (annual_attrition_pct / 100.0))
    orb_ratio = (avail / 100.0) * surv
    earth_ratio = 0.991
    peak_ef = _round(((nodes * hp["pflops_fp4_per_node"]) / 1000.0) * tj_fac, 2)
    sust_tok = round(eff_mw * hp["tokens_sec_per_mw"] * orb_ratio)
    orb_mtok = _round((orb_tco * 1e6) / ((sust_tok * 86400.0 * 365.0 * 5.0) / 1e6), 4)
    earth_mtok = _round((earth_tco * 1e6) / ((eff_mw * hp["tokens_sec_per_mw"] * earth_ratio * 86400.0 * 365.0 * 5.0) / 1e6), 4)

    cool_delta = eff_mw * 1.42 * 5.0
    be_usd = _round(((launch_m + bus_m + ops_m - cool_delta) * 1e6) / mwh_5yr, 2)
    avail_scale = earth_ratio / max(0.1, orb_ratio)
    tok_be_usd = _round(((orb_tco * avail_scale - hw_m - cool_delta) * 1e6) / mwh_5yr, 2)
    gf_be_usd = _round(((orb_tco * avail_scale - hw_m - earth_civil - earth_om) * 1e6) / mwh_5yr, 2)
    earth_bf_tco = _round(hw_m + earth_pwr + cool_delta, 2)
    earth_bf_mtok = _round((earth_bf_tco * 1e6) / ((eff_mw * hp["tokens_sec_per_mw"] * earth_ratio * 86400.0 * 365.0 * 5.0) / 1e6), 4)

    # F. Optical OISL, Turyshev Gamma & van Berkel bisection roofline
    c_vac = 299792.458
    ogs_tbps = _round(max(0.8, (eff_mw / 100.0) * 3.2 * 0.994), 2)
    gamma = _round(comm_intensity_bits_per_flop * ((peak_ef * 1e18) / (eff_mw * 1e6)), 1)
    req_dl = _round((gamma * 0.05 * eff_mw * 1e6) / 1e12, 3)
    ogs_util = _round((req_dl / ogs_tbps) * 100.0, 1)
    dl_bound = req_dl > ogs_tbps
    van_berkel_ok = comm_intensity_bits_per_flop <= 1.6e-5

    # G. 4-pillar OCEI score
    f107_b = 0.0 if st["kp"] >= 5.0 else (i_am0 - 1361.0) * 0.35
    p1 = _round(max(140.0, min(250.0, (246.0 + f107_b) * sunlit * (eff_pv / 0.281))), 1)
    p2 = _round(max(160.0, min(250.0, 244.0 * ((q_net / 1055.0) ** 0.16) * tj_fac)), 1)
    bz_p = abs(st["bz_nt"]) * 0.65 if st["bz_nt"] < 0 else 0.0
    va_p = 18.0 * math.log10(va)
    p3 = _round(max(70.0, min(248.0, 240.0 - st["kp"] * 3.4 - math.log10(max(1.0, st["proton_pfu"])) * 21.0 - bz_p - va_p)), 1)
    jit_p = (st["kp"] - 5.0) * 2.8 if st["kp"] >= 6.0 else 0.0
    alt_p = 0.0 if altitude_km <= 800 else min(95.0, ((altitude_km / c_vac) * 1000.0 - 4.0) * 0.72)
    dl_p = min(35.0, (ogs_util - 100.0) * 0.15) if dl_bound else 0.0
    p4 = _round(max(110.0, min(250.0, 247.0 - ckpt * 0.35 - jit_p - alt_p - dl_p)), 1)
    cliff = 1.0 if avail >= 88.0 else max(0.72, 1.0 - (88.0 - avail) * 0.018)
    spot = _round((p1 + p2 + p3 + p4) * cliff, 1)
    structural = _round((246.0 * sunlit) + p2 + max(70.0, 234.5 - va_p) + max(110.0, 246.5 - alt_p), 1)
    earth_p1 = _round(max(55.0, min(210.0, 105.0 + (115.0 - grid_price_usd_mwh) * 0.65)), 1)
    earth_score = _round(earth_p1 + 95.0 + 248.0 + 82.0, 1)

    return {
        "schema_version": SCHEMA_VERSION,
        "concept_doi": CONCEPT_DOI,
        "ocei_spot": spot,
        "ocei_structural": structural,
        "earth_score": earth_score,
        "spread_pts": _round(spot - earth_score, 1),
        "pillars_250": {"p1": p1, "p2": p2, "p3": p3, "p4": p4},
        "eclipse_min": ecl_min,
        "q_net_w_m2": q_net,
        "rad_area_m2": rad_area,
        "solar_area_m2": sol_area,
        "mmod_mass_tons": mmod_t,
        "kg_per_kw": _round((mmod_t * 1000.0) / eff_kw, 2),
        "launches_required": flights,
        "domain_mtbf_min": mtbf,
        "young_daly_tau_min": tau,
        "net_availability_pct": avail,
        "l1_lead_min": l1_lead_min,
        "peak_exa": peak_ef,
        "native_precision": hp["native_precision"],
        "orbital_5yr_tco_musd": orb_tco,
        "earth_5yr_tco_musd": earth_tco,
        "orbital_usd_per_mtok": orb_mtok,
        "wacc_orbital_usd_per_mtok": _round(orb_mtok * 1.14, 4),
        "earth_gf_usd_per_mtok": earth_mtok,
        "earth_bf_usd_per_mtok": earth_bf_mtok,
        "brownfield_be_usd_mwh": be_usd,
        "brownfield_token_parity_usd_mwh": tok_be_usd,
        "greenfield_be_usd_mwh": gf_be_usd,
        "turyshev_gamma_bit_j": gamma,
        "downlink_bound": dl_bound,
        "van_berkel_training_feasible": van_berkel_ok,
    }


def run_golden_master_suite() -> None:
    vectors = [
        ("GM-1 G0 Quiet Target", dict(storm_mode="g0_quiet"), (965.2, 15.51, 13, 97.71, 0.5137, 28.42)),
        ("GM-2 FCC 575 Starmind AI1", dict(altitude_km=575, beta_deg=66.6, hw="starmind_ai1", storm_mode="g0_quiet"), (965.2, 15.53, 13, 97.87, 0.4975, 28.46)),
        ("GM-3 G3 Solar Storm", dict(storm_mode="g3_storm"), (880.9, 15.56, 13, 92.17, 0.5448, 28.65)),
        ("GM-4 G5 Carrington", dict(storm_mode="g5_extreme"), (795.4, 15.59, 13, 86.24, 0.5824, 28.79)),
        ("GM-5 Legacy Aerospace Sens.", dict(realism_mode="conservative", storm_mode="g0_quiet"), (965.2, 39.26, 40, 97.71, 1.3717, 988.67)),
        ("GM-6 Pre-Starship 2026 Floor", dict(realism_mode="current_2026", storm_mode="g0_quiet"), (965.2, 43.54, 194, 97.71, 4.5503, 4546.27)),
        ("Replay: Halloween 2003 (29.5k pfu)", dict(custom_storm={"kp": 9.0, "proton_pfu": 29500.0, "bz_nt": -27.0, "f107": 275.0, "wind_kms": 1850.0}), (697.1, 15.61, 13, 80.93, 0.6208, 28.91)),
        ("Replay: May 2024 Gannon (149 pfu)", dict(custom_storm={"kp": 9.0, "proton_pfu": 149.0, "bz_nt": -32.0, "f107": 225.0, "wind_kms": 950.0}), (853.4, 15.56, 13, 90.00, 0.5580, 28.65)),
    ]
    for label, kw, exp in vectors:
        res = evaluate_ocei_kernel(**kw)
        got = (res["ocei_spot"], res["kg_per_kw"], res["launches_required"], res["net_availability_pct"], res["orbital_usd_per_mtok"], res["brownfield_be_usd_mwh"])
        assert got == exp, f"Mismatch on {label}: got {got}, expected {exp}"
        print(f"PASS | {label:34s} | spot={got[0]} | {got[1]} kg/kW | ${got[4]}/MTok | BE=${got[5]}/MWh")


if __name__ == "__main__":
    run_golden_master_suite()
