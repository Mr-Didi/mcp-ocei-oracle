#!/usr/bin/env python3
"""
OCEI v2.5.0 — Orbital Compute Efficiency Index Reference Kernel (Python 3.10+)
1:1 deterministic parity with the live OrbitCompute.ai Cloudflare Worker v2.5.0.
License: CC-BY-4.0 | Concept DOI: 10.5281/zenodo.24181719
"""
from __future__ import annotations

import datetime as dt
import json
import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Optional

SCHEMA_VERSION = "2.5.0"
CONCEPT_DOI = "10.5281/zenodo.24181719"

R_EARTH = 6371000.0
R_EQ = 6378137.0
MU_EARTH = 3.986004418e14
J2_EARTH = 1.08262668e-3
SIGMA = 5.670374419e-8
C_VACUUM_KMS = 299792.458


def rjs(val: float, dec: int = 2) -> float:
    """JavaScript Number(val.toFixed(dec)) parity (round half away from zero)."""
    q = Decimal("1") if dec == 0 else Decimal("1." + ("0" * dec))
    return float(Decimal(str(float(val))).quantize(q, rounding=ROUND_HALF_UP))


def canonicalize_rfc8785(obj: Any) -> str:
    """Minimal IETF RFC 8785 (JCS) deterministic JSON serialization."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


HARDWARE_PROFILES: Dict[str, Dict[str, Any]] = {
    "rubin_nvl72": {
        "id": "rubin_nvl72",
        "name": "NVIDIA Vera Rubin NVL72 (227 kW Nominal / 250 kW Starmind Class)",
        "node_kw": 250.0, "gpus_per_node": 72, "pflops_fp4_per_node": 3600.0,
        "native_precision": "FP4_SPARSE (50 PFLOPS/GPU; 25 PFLOPS dense; 4.8x GB200 CoreWeave)",
        "tokens_sec_per_mw": 420000.0, "capex_usd_per_kw": 24500.0,
        "rad_shield_factor": 1.00, "tj_knee_c": 78.0, "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "OEM_SHIPPING_2026_TERRESTRIAL_REFERENCE",
    },
    "kyber_galaxy": {
        "id": "kyber_galaxy",
        "name": "NVIDIA Kyber Galaxy Orbital Rack (500 kg Core, 72 Rubin + 36 Vera, Cu/Al Coldplates, ~220 kW Est.)",
        "node_kw": 220.0, "gpus_per_node": 72, "pflops_fp4_per_node": 3600.0,
        "native_precision": "FP4_SPARSE (900x H100 eq.; wireless NVLink 6 midplane; native SEU recovery)",
        "tokens_sec_per_mw": 460000.0, "capex_usd_per_kw": 23200.0,
        "rad_shield_factor": 0.84, "tj_knee_c": 82.0, "dry_bus_kw_per_ton": 260.0,
        "spec_provenance": "ANNOUNCED_DEC2026_500KG_UNPUBLISHED_KW_EST_220KW_4M_CHIP",
    },
    "starmind_ai1": {
        "id": "starmind_ai1",
        "name": "SpaceX Starmind AI1 Satellite (175 kW Avg / 250 kW Peak, 4.0t, 30-50/Starship, 160 m2 Rad)",
        "node_kw": 175.0, "gpus_per_node": 72, "pflops_fp4_per_node": 2800.0,
        "native_precision": "FP4_SPARSE (Kyber Galaxy / Terafab gen-1; FCC DA 26-1273 2033-2040 milestones)",
        "tokens_sec_per_mw": 420000.0, "capex_usd_per_kw": 23500.0,
        "rad_shield_factor": 0.96, "tj_knee_c": 80.0, "dry_bus_kw_per_ton": 145.0,
        "spec_provenance": "FCC_DA26_1273_AND_SPACEX_INVESTOR_SPEC_2026",
    },
    "starcloud_3_space1": {
        "id": "starcloud_3_space1",
        "name": "Starcloud-3 / NVIDIA Space-1 Vera Rubin Module (200 kW, 3.0t Bus, 15.0 kg/kW; SC-1 Heritage)",
        "node_kw": 200.0, "gpus_per_node": 72, "pflops_fp4_per_node": 2900.0,
        "native_precision": "FP4_SPARSE (Space-1 Rubin module; Starcloud-1 H100 flight: 1 SEU reboot / 11.5 mo)",
        "tokens_sec_per_mw": 425000.0, "capex_usd_per_kw": 23000.0,
        "rad_shield_factor": 0.90, "tj_knee_c": 80.0, "dry_bus_kw_per_ton": 150.0,
        "spec_provenance": "FCC_88K_FILED_2026_STARCLOUD1_FLIGHT_HERITAGE",
    },
    "k2_giga_100kw": {
        "id": "k2_giga_100kw",
        "name": "K2 Space Giga Class High-Power Bus (100 kW IT / 110 kW Array, 15t Class, LEO-MEO Hall)",
        "node_kw": 100.0, "gpus_per_node": 32, "pflops_fp4_per_node": 1450.0,
        "native_precision": "FP4_FP8_MODULAR_PAYLOAD (Gravitas Mega flight Mar 2026; Giga target H2 2028)",
        "tokens_sec_per_mw": 390000.0, "capex_usd_per_kw": 25500.0,
        "rad_shield_factor": 0.85, "tj_knee_c": 80.0, "dry_bus_kw_per_ton": 120.0,
        "spec_provenance": "CONTRACTED_MEGA_FLIGHT_MAR2026_GIGA_H2_2028",
    },
    "aws_trainium_orbital": {
        "id": "aws_trainium_orbital",
        "name": "Amazon Trainium3/4 Orbital Node / Blue Origin Project Sunrise (150 kW, 51.6k Sat FCC Filing)",
        "node_kw": 150.0, "gpus_per_node": 64, "pflops_fp4_per_node": 1850.0,
        "native_precision": "FP8_BF16_TRAINIUM_ASIC (External Trainium DC announced Dec 2026; Blue Ring / TeraWave)",
        "tokens_sec_per_mw": 380000.0, "capex_usd_per_kw": 20500.0,
        "rad_shield_factor": 0.92, "tj_knee_c": 80.0, "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "FCC_51_6K_SUNRISE_FILING_AND_AWS_DEC2026_TRAINIUM",
    },
    "trillium_tpu_v6e": {
        "id": "trillium_tpu_v6e",
        "name": "Google Trillium TPU v6e Pod (125 kW Suncatcher Class — 918 TF BF16 / 1,836 TOPS INT8)",
        "node_kw": 125.0, "gpus_per_node": 64, "pflops_fp4_per_node": 117.5,
        "native_precision": "INT8_1836_TOPS / BF16_918_TFLOPS per chip (no native FP4; Joule 10 krad tested)",
        "tokens_sec_per_mw": 195000.0, "capex_usd_per_kw": 19800.0,
        "rad_shield_factor": 0.88, "tj_knee_c": 78.0, "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "FLIGHT_PROVEN_OCT2026_NEW_GLENN_Q1_2029_CONTRACTED",
    },
    "blackwell_b200": {
        "id": "blackwell_b200",
        "name": "NVIDIA Blackwell GB200 NVL72 Module (120 kW Rack Reference; Starcloud-2 is 8 kW Smallsat)",
        "node_kw": 120.0, "gpus_per_node": 72, "pflops_fp4_per_node": 1440.0,
        "native_precision": "FP4_SPARSE (20 PFLOPS/GPU; 10 PFLOPS dense)",
        "tokens_sec_per_mw": 350000.0, "capex_usd_per_kw": 22000.0,
        "rad_shield_factor": 1.08, "tj_knee_c": 78.0, "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "OEM_SHIPPING_2026_TERRESTRIAL_REFERENCE",
    },
    "terafab_370k": {
        "id": "terafab_370k",
        "name": "Custom High-Tj Vacuum Silicon (250 kW Terafab 370K Class — Texas Fab Roadmap)",
        "node_kw": 250.0, "gpus_per_node": 72, "pflops_fp4_per_node": 4200.0,
        "native_precision": "FP4_SPARSE (High-Tj 95C vacuum-hardened custom silicon)",
        "tokens_sec_per_mw": 465000.0, "capex_usd_per_kw": 21000.0,
        "rad_shield_factor": 0.78, "tj_knee_c": 95.0, "dry_bus_kw_per_ton": 180.0,
        "spec_provenance": "ROADMAP_TERAFAB_TEXAS_HIGH_TJ_TARGET",
    },
    "ada_xingsuan_edge": {
        "id": "ada_xingsuan_edge",
        "name": "ADA Space / Zhejiang Lab Three-Body Xingsuan Edge Node (10 kW Liquid-Cooled, 22 Sats Launched)",
        "node_kw": 10.0, "gpus_per_node": 8, "pflops_fp4_per_node": 4.5,
        "native_precision": "INT8_FP16_IN_ORBIT_EDGE (Group-01/02 launched May 2025 & Oct 2026)",
        "tokens_sec_per_mw": 165000.0, "capex_usd_per_kw": 28000.0,
        "rad_shield_factor": 0.94, "tj_knee_c": 78.0, "dry_bus_kw_per_ton": 95.0,
        "spec_provenance": "FLIGHT_PROVEN_22_SATS_OCT2026_THREE_BODY_CONSTELLATION",
    },
}

LAUNCH_VEHICLES: Dict[str, Dict[str, Any]] = {
    "starship_v3": {"id": "starship_v3", "payload_tons": 125.0, "cost_musd": 25.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "starship_v4": {"id": "starship_v4", "payload_tons": 200.0, "cost_musd": 10.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "falcon_9": {"id": "falcon_9", "payload_tons": 17.5, "cost_musd": 74.0, "flight_proven": True, "integrated_upper_stage_bus": False},
    "falcon_heavy": {"id": "falcon_heavy", "payload_tons": 50.0, "cost_musd": 97.0, "flight_proven": True, "integrated_upper_stage_bus": False},
    "new_glenn_7x2": {"id": "new_glenn_7x2", "payload_tons": 45.0, "cost_musd": 68.0, "flight_proven": True, "integrated_upper_stage_bus": False},
    "new_glenn_9x4": {"id": "new_glenn_9x4", "payload_tons": 70.0, "cost_musd": 35.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "cowboy_big_iron": {"id": "cowboy_big_iron", "payload_tons": 15.0, "cost_musd": 18.0, "flight_proven": False, "integrated_upper_stage_bus": True},
    "stoke_nova_block2": {"id": "stoke_nova_block2", "payload_tons": 15.0, "cost_musd": 15.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "relativity_terran_r": {"id": "relativity_terran_r", "payload_tons": 23.5, "cost_musd": 55.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "rocket_lab_neutron": {"id": "rocket_lab_neutron", "payload_tons": 13.0, "cost_musd": 70.0, "flight_proven": False, "integrated_upper_stage_bus": False},
    "landspace_zhuque3": {"id": "landspace_zhuque3", "payload_tons": 18.3, "cost_musd": 38.0, "flight_proven": True, "integrated_upper_stage_bus": False},
}

REALISM_MODES: Dict[str, Dict[str, Any]] = {
    "target": {"id": "target", "mass_mult": 1.00, "bus_cost_musd_per_ton": 0.28, "lv_payload_mult": 1.00, "lv_cost_mult": 1.00, "rad_eol_margin": 1.00},
    "conservative": {"id": "conservative", "mass_mult": 2.45, "bus_cost_musd_per_ton": 1.20, "lv_payload_mult": 0.80, "lv_cost_mult": 1.60, "rad_eol_margin": 1.25},
    "current_2026": {"id": "current_2026", "mass_mult": 2.70, "bus_cost_musd_per_ton": 3.50, "lv_payload_mult": 0.18, "lv_cost_mult": 2.40, "rad_eol_margin": 1.30},
}

STORM_PROFILES: Dict[str, Dict[str, Any]] = {
    "g0_quiet": {"id": "g0_quiet", "kp": 1.00, "proton_pfu": 0.15, "proton100_pfu": 0.05, "electron_2mev_flux": 80.0, "wind_density_cm3": 4.5, "dyn_pressure_npa": 0.92, "bz_nt": 1.50, "bt_nt": 4.0, "f107": 140.0, "wind_kms": 350.0, "flare": "B2.0"},
    "g3_storm": {"id": "g3_storm", "kp": 7.00, "proton_pfu": 120.0, "proton100_pfu": 3.5, "electron_2mev_flux": 4500.0, "wind_density_cm3": 22.0, "dyn_pressure_npa": 17.0, "bz_nt": -14.0, "bt_nt": 18.0, "f107": 195.0, "wind_kms": 680.0, "flare": "M5.0"},
    "g5_extreme": {"id": "g5_extreme", "kp": 9.00, "proton_pfu": 2500.0, "proton100_pfu": 95.0, "electron_2mev_flux": 45000.0, "wind_density_cm3": 55.0, "dyn_pressure_npa": 88.3, "bz_nt": -35.0, "bt_nt": 45.0, "f107": 265.0, "wind_kms": 980.0, "flare": "X10.0"},
}


def compute_live_solar_astronomy(altitude_km: float, utc_dt: Optional[dt.datetime] = None) -> Dict[str, Any]:
    now = utc_dt or dt.datetime.now(dt.timezone.utc)
    doy = now.timetuple().tm_yday
    decl_deg = rjs(-23.439 * math.cos((2.0 * math.pi * (doy + 10.0)) / 365.2422), 2)
    h_m = altitude_km * 1000.0
    t_orb_min = (2.0 * math.pi * math.sqrt((R_EARTH + h_m) ** 3 / MU_EARTH)) / 60.0
    beta_crit_deg = rjs(math.degrees(math.asin(R_EARTH / (R_EARTH + h_m))), 2)
    live_beta, live_ecl, live_sun = None, 0.0, 100.0
    if altitude_km <= 1600.0:
        omega_sun = (2.0 * math.pi) / (365.2422 * 86400.0)
        a_sso = R_EQ + h_m
        n_sso = math.sqrt(MU_EARTH / (a_sso ** 3))
        cos_i = -omega_sun / (1.5 * n_sso * J2_EARTH * ((R_EQ / a_sso) ** 2))
        if abs(cos_i) < 1.0:
            i_deg = math.degrees(math.acos(cos_i))
            live_beta = rjs(90.0 - abs(abs(decl_deg) + (i_deg - 90.0)), 2)
            if live_beta < beta_crit_deg:
                arg = math.sqrt(h_m * h_m + 2.0 * R_EARTH * h_m) / ((R_EARTH + h_m) * math.cos(math.radians(live_beta)))
                f_ecl = (1.0 / math.pi) * math.acos(min(1.0, max(-1.0, arg)))
                live_ecl = rjs(f_ecl * t_orb_min, 2)
                live_sun = rjs((1.0 - f_ecl) * 100.0, 2)
    regime = "SOLSTICE_PEAK_ECLIPSE_SEASON" if abs(decl_deg) >= 20.0 else ("EQUINOX_MAX_TERMINATOR_SUN" if abs(decl_deg) <= 8.0 else "TRANSITION_SEASON")
    return {
        "utc_date": now.strftime("%Y-%m-%d"),
        "day_of_year": doy,
        "solar_declination_deg": decl_deg,
        "solstice_proximity_regime": regime,
        "live_dawn_dusk_sso_beta_deg": live_beta,
        "live_dawn_dusk_sso_eclipse_min": live_ecl,
        "live_dawn_dusk_sso_sunlit_pct": live_sun,
    }


def evaluate_ocei_kernel(
    power_mw: float = 100.0,
    altitude_km: float = 650.0,
    beta_deg: float = 75.0,
    loop_temp_c: float = 80.0,
    distance_km: float = 10000.0,
    hw: str = "rubin_nvl72",
    launch_vehicle: str = "starship_v3",
    realism_mode: str = "target",
    satellite_lifespan_years: float = 5.0,
    grid_price_usd_mwh: float = 115.0,
    earth_capex_factor: float = 1.0,
    annual_attrition_pct: float = 0.0,
    comm_intensity_bits_per_flop: float = 1e-8,
    workload_type: str = "frontier_training",
    storm_mode: str = "g0_quiet",
    custom_storm: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    power_mw = rjs(max(1.0, min(100000.0, power_mw)), 2)
    altitude_km = rjs(max(300.0, min(35786.0, altitude_km)), 1)
    beta_deg = rjs(max(0.0, min(90.0, beta_deg)), 1)
    loop_temp_c = rjs(max(40.0, min(120.0, loop_temp_c)), 1)
    distance_km = rjs(max(100.0, min(20000.0, distance_km)), 1)
    lifespan_years = rjs(max(3.0, min(7.0, satellite_lifespan_years)), 1)
    earth_capex_factor = rjs(max(0.4, min(1.5, earth_capex_factor)), 2)
    annual_attrition_pct = rjs(max(0.0, min(20.0, annual_attrition_pct)), 2)
    grid_price_usd_mwh = rjs(max(-200.0, min(5000.0, grid_price_usd_mwh)), 2)
    comm_intensity = max(1e-11, min(1e-3, comm_intensity_bits_per_flop))

    hwp = HARDWARE_PROFILES[hw]
    lv = LAUNCH_VEHICLES[launch_vehicle]
    rm = REALISM_MODES[realism_mode.lower()]
    st = custom_storm if custom_storm is not None else STORM_PROFILES[storm_mode]

    nodes_count = math.ceil((power_mw * 1000.0) / hwp["node_kw"])
    eff_kw = nodes_count * hwp["node_kw"]
    eff_mw = eff_kw / 1000.0
    total_acc = nodes_count * hwp["gpus_per_node"]

    h_m = altitude_km * 1000.0
    beta_rad = math.radians(beta_deg)
    t_orbit_sec = 2.0 * math.pi * math.sqrt((R_EARTH + h_m) ** 3 / MU_EARTH)
    beta_crit_rad = math.asin(R_EARTH / (R_EARTH + h_m))
    beta_crit_deg = rjs(math.degrees(beta_crit_rad), 2)
    t_ecl_sec = 0.0
    if abs(beta_rad) < beta_crit_rad:
        arg = math.sqrt(h_m * h_m + 2.0 * R_EARTH * h_m) / ((R_EARTH + h_m) * math.cos(beta_rad))
        t_ecl_sec = (t_orbit_sec / math.pi) * math.acos(min(1.0, max(-1.0, arg)))
    sunlit_frac = max(0.55, 1.0 - t_ecl_sec / t_orbit_sec)
    batt_cycle_margin = (1.0 / max(0.60, 1.0 - 0.06 * lifespan_years)) if t_ecl_sec > 0.0 else 1.0
    eclipse_batt_t = ((eff_kw * 1000.0 * (t_ecl_sec / 3600.0)) / (0.80 * 0.95 * 280.0 * 1000.0)) * batt_cycle_margin
    total_batt_t = rjs(eclipse_batt_t + eff_mw * 0.45, 2)

    f_earth = (R_EARTH / (R_EARTH + h_m)) ** 2
    i_am0 = 1361.0 + (st["f107"] - 150.0) * 0.008
    q_earth = f_earth * (0.92 * 237.0 + 0.15 * 0.30 * i_am0 * max(0.15, math.cos(beta_rad)))
    t_loop_k = loop_temp_c + 273.15
    q_emit = 2.0 * 0.92 * SIGMA * 0.85 * (t_loop_k ** 4 - 2.725 ** 4)
    q_net = rjs(max(180.0, q_emit - q_earth), 1)
    rad_area_m2 = round(((eff_kw * 1000.0 * 0.94) / q_net) * rm["rad_eol_margin"])
    tj_knee = hwp.get("tj_knee_c", 78.0)
    tj_factor = 1.0 if loop_temp_c <= tj_knee else max(0.75, 1.0 - (((loop_temp_c - tj_knee) / 42.0) ** 1.65) * 0.22)
    orbital_pue = rjs(1.016 + (0.006 if loop_temp_c < 70.0 else 0.002), 3)
    terr_pue = 1.32

    cell_temp_c = rjs(92.0 * sunlit_frac - 15.0 * (1.0 - sunlit_frac), 1)
    temp_derating = 1.0 - 0.002 * max(0.0, cell_temp_c - 25.0)
    if 800.0 < altitude_km <= 6000.0:
        va_mult = 1.0 + 17.0 * math.exp(-(((altitude_km - 3200.0) / 1400.0) ** 2))
    elif 6000.0 < altitude_km <= 25000.0:
        va_mult = 2.5 + 8.0 * math.exp(-(((altitude_km - 18000.0) / 6000.0) ** 2))
    elif altitude_km > 25000.0:
        va_mult = 6.5
    else:
        va_mult = 1.0
    tid_deg = min(0.15, (0.018 + math.log10(max(1.0, st["proton_pfu"])) * 0.003) * (va_mult ** 0.35))
    mean_tid = (1.0 - ((1.0 - tid_deg) ** lifespan_years)) / (lifespan_years * tid_deg)
    eff_pv = rjs(0.32 * temp_derating * mean_tid, 4)
    solar_yield = rjs(i_am0 * eff_pv * sunlit_frac, 1)
    solar_area_m2 = round((eff_kw * 1000.0 * orbital_pue) / solar_yield)

    p100 = float(st.get("proton100_pfu", 0.08))
    e2mev = float(st.get("electron_2mev_flux", 120.0))
    wind_dens = float(st.get("wind_density_cm3", 5.0))
    dyn_press = float(st.get("dyn_pressure_npa", rjs(1.6726e-6 * wind_dens * st["wind_kms"] ** 2, 2)))
    deep_risk = "SEVERE_ESD_ALERT" if e2mev >= 10000.0 else ("ELEVATED_CHARGING" if e2mev >= 1000.0 else "NOMINAL")
    deep_pen = rjs(min(18.0, math.log10(e2mev / 1000.0) * 9.0), 1) if (altitude_km > 900.0 and e2mev > 1000.0) else 0.0

    dom_gpus = min(total_acc, 7200)
    per_gpu_dbe = 1.05e-5 * math.exp(0.32 * st["kp"]) * (1.0 + 0.42 * (max(0.05, st["proton_pfu"]) ** 0.38)) * hwp["rad_shield_factor"] * va_mult
    dom_mtbf = rjs((1.0 / max(0.001, dom_gpus * per_gpu_dbe)) * 60.0, 2)
    tau_opt = rjs(math.sqrt(2.0 * 0.42 * dom_mtbf), 2)
    ecc_ovh = rjs(min(18.0, 1.05 + 0.22 * st["kp"] + 0.55 * math.log10(max(1.0, st["proton_pfu"])) + 1.8 * math.log10(va_mult)), 2)
    ckpt_ovh = rjs(min(35.0, (0.42 / tau_opt) * 100.0), 2)
    net_avail = rjs(max(42.0, (100.0 - ecc_ovh - ckpt_ovh * 0.42) * tj_factor), 2)
    l1_lead = rjs(1500000.0 / (max(250.0, st["wind_kms"]) * 60.0), 1)
    storm_trigger = st["bz_nt"] <= -8.0 or st["kp"] >= 5.0 or st["proton_pfu"] >= 10.0 or p100 >= 1.0

    bus_mult = 0.88 if lv["integrated_upper_stage_bus"] else 1.0
    dry_bus_t = (eff_kw / hwp.get("dry_bus_kw_per_ton", 135.0)) * bus_mult
    rad_t = (rad_area_m2 * 2.1) / 1000.0
    solar_t = (solar_area_m2 * 1.1) / 1000.0
    deorbit_t = rjs((dry_bus_t + rad_t + solar_t) * 0.045, 1)
    mmod_mass_t = rjs((dry_bus_t + rad_t + solar_t + total_batt_t + deorbit_t) * 1.18 * rm["mass_mult"], 1)
    dv_factor = 1.0 if altitude_km <= 800.0 else max(0.22, 1.0 / (1.0 + 0.00018 * (altitude_km - 800.0)))
    eff_payload = rjs(lv["payload_tons"] * (1.0 if lv["flight_proven"] else rm["lv_payload_mult"]) * dv_factor, 2)
    eff_lv_cost = rjs(lv["cost_musd"] * (1.0 if lv["flight_proven"] else rm["lv_cost_mult"]), 2)
    flights = math.ceil(mmod_mass_t / eff_payload)

    hw_capex = (eff_kw * hwp["capex_usd_per_kw"]) / 1e6
    launch_capex = rjs(flights * eff_lv_cost, 2)
    bus_capex = rjs(mmod_mass_t * rm["bus_cost_musd_per_ton"], 2)
    orb_ops = rjs(eff_mw * 0.23 * lifespan_years, 2)
    orb_tco = rjs(hw_capex + launch_capex + bus_capex + orb_ops, 2)
    earth_fac = rjs(eff_mw * 18.2 * earth_capex_factor, 2)
    period_mwh = eff_mw * terr_pue * (lifespan_years * 8760.0)
    earth_energy = rjs((period_mwh * grid_price_usd_mwh) / 1e6, 2)
    earth_ops = rjs(eff_mw * 2.65 * lifespan_years, 2)
    earth_tco = rjs(hw_capex + earth_fac + earth_energy + earth_ops, 2)

    peak_ef = rjs(((nodes_count * hwp["pflops_fp4_per_node"]) / 1000.0) * tj_factor, 2)
    eff_ogs = rjs(max(0.8, (eff_mw / 100.0) * 3.2 * 0.994), 2)
    gamma = rjs(comm_intensity * ((peak_ef * 1e18) / (eff_mw * 1e6)), 1)
    req_dl = rjs((gamma * (0.01 if workload_type == "orbital_eo_edge" else 0.05) * eff_mw * 1e6) / 1e12, 3)
    ogs_util = rjs((req_dl / eff_ogs) * 100.0, 1)
    dl_bound = req_dl > eff_ogs
    dl_factor = max(0.005, eff_ogs / max(0.001, req_dl)) if dl_bound else 1.0

    def surv(r_pct: float) -> float:
        r = r_pct / 100.0
        return 1.0 if r <= 0.0 else (1.0 - ((1.0 - r) ** lifespan_years)) / (lifespan_years * r)

    orb_avail = (net_avail / 100.0) * surv(annual_attrition_pct) * dl_factor
    earth_avail = 0.991
    sust_tok_s = max(1, round(eff_mw * hwp["tokens_sec_per_mw"] * orb_avail))
    orb_mtok_tot = (sust_tok_s * 86400.0 * 365.0 * lifespan_years) / 1e6
    orb_usd_mtok = rjs((orb_tco * 1e6) / orb_mtok_tot, 4)
    earth_mtok_tot = (eff_mw * hwp["tokens_sec_per_mw"] * earth_avail * 86400.0 * 365.0 * lifespan_years) / 1e6
    earth_usd_mtok = rjs((earth_tco * 1e6) / earth_mtok_tot, 4)
    cool_delta = eff_mw * 1.42 * lifespan_years
    be_mwh = rjs((((launch_capex + bus_capex + orb_ops) - cool_delta) * 1e6) / period_mwh, 2)
    avail_scale = earth_avail / max(0.005, orb_avail)
    tok_be_mwh = rjs(((orb_tco * avail_scale - hw_capex - cool_delta) * 1e6) / period_mwh, 2)
    gf_be_mwh = rjs(((orb_tco * avail_scale - hw_capex - earth_fac - earth_ops) * 1e6) / period_mwh, 2)
    earth_bf_tco = rjs(hw_capex + earth_energy + cool_delta, 2)
    earth_bf_mtok = rjs((earth_bf_tco * 1e6) / earth_mtok_tot, 4)

    f107_bonus = 0.0 if st["kp"] >= 5.0 else (i_am0 - 1361.0) * 0.35
    p1 = rjs(max(140.0, min(250.0, (246.0 + f107_bonus) * sunlit_frac * (eff_pv / 0.281))), 1)
    p2 = rjs(max(160.0, min(250.0, 244.0 * ((q_net / 1055.0) ** 0.16) * tj_factor)), 1)
    bz_pen = abs(st["bz_nt"]) * 0.65 if st["bz_nt"] < 0.0 else 0.0
    va_pen = 18.0 * math.log10(va_mult)
    p3 = rjs(max(70.0, min(248.0, 240.0 - st["kp"] * 3.4 - math.log10(max(1.0, st["proton_pfu"])) * 21.0 - bz_pen - va_pen - deep_pen)), 1)
    jit_pen = (st["kp"] - 5.0) * 2.8 if st["kp"] >= 6.0 else 0.0
    lat_pen = 0.0 if altitude_km <= 800.0 else min(95.0, ((altitude_km / C_VACUUM_KMS) * 1000.0 - 4.0) * 0.72)
    dl_pen = min(35.0, (ogs_util - 100.0) * 0.15) if dl_bound else 0.0
    p4 = rjs(max(110.0, min(250.0, 247.0 - ckpt_ovh * 0.35 - jit_pen - lat_pen - dl_pen)), 1)
    cliff = 1.0 if net_avail >= 88.0 else max(0.72, 1.0 - (88.0 - net_avail) * 0.018)
    ocei_spot = rjs((p1 + p2 + p3 + p4) * cliff, 1)
    ocei_struct = rjs((246.0 * sunlit_frac) + p2 + max(70.0, 234.5 - va_pen) + max(110.0, 246.5 - lat_pen), 1)
    earth_p1 = rjs(max(55.0, min(210.0, 105.0 + (115.0 - grid_price_usd_mwh) * 0.65)), 1)
    earth_score = rjs(earth_p1 + 95.0 + 248.0 + 82.0, 1)

    return {
        "schema_version": SCHEMA_VERSION,
        "ocei_spot": ocei_spot,
        "ocei_structural": ocei_struct,
        "earth_score": earth_score,
        "spread_pts": rjs(ocei_spot - earth_score, 1),
        "pillars_250": {"p1": p1, "p2": p2, "p3": p3, "p4": p4},
        "hw": hw, "launch_vehicle": launch_vehicle, "flight_proven": lv["flight_proven"],
        "realism_mode": realism_mode, "lifespan_years": lifespan_years,
        "deployed_kg_per_kw": rjs((mmod_mass_t * 1000.0) / eff_kw, 2),
        "mmod_mass_tons": mmod_mass_t, "effective_payload_tons": eff_payload, "launches_required": flights,
        "net_availability_pct": net_avail, "domain_mtbf_min": dom_mtbf, "young_daly_tau_min": tau_opt,
        "l1_lead_min": l1_lead, "storm_trigger": storm_trigger, "deep_charging_risk": deep_risk,
        "dyn_pressure_npa": dyn_press, "proton100_pfu": p100, "electron_2mev_flux": e2mev,
        "orbital_usd_mtok": orb_usd_mtok, "wacc_lcoc_usd_mtok": rjs(orb_usd_mtok * 1.14, 4),
        "earth_gf_usd_mtok": earth_usd_mtok, "earth_bf_usd_mtok": earth_bf_mtok,
        "orbital_tco_musd": orb_tco, "earth_tco_musd": earth_tco,
        "breakeven_usd_mwh": be_mwh, "brownfield_token_parity_usd_mwh": tok_be_mwh, "greenfield_parity_usd_mwh": gf_be_mwh,
        "downlink_bound": dl_bound, "ogs_utilization_pct": ogs_util,
        "live_solar_astronomy": compute_live_solar_astronomy(altitude_km),
    }


if __name__ == "__main__":
    gm1 = evaluate_ocei_kernel(hw="rubin_nvl72", launch_vehicle="starship_v3", storm_mode="g0_quiet")
    gm_kyb3 = evaluate_ocei_kernel(hw="kyber_galaxy", launch_vehicle="starship_v3", satellite_lifespan_years=3, storm_mode="g0_quiet")
    gm_f9 = evaluate_ocei_kernel(hw="starcloud_3_space1", launch_vehicle="falcon_9", realism_mode="current_2026", storm_mode="g0_quiet")
    gm_g5 = evaluate_ocei_kernel(hw="rubin_nvl72", launch_vehicle="starship_v3", storm_mode="g5_extreme")
    assert gm1["ocei_spot"] == 965.2 and gm1["launches_required"] == 13, gm1
    assert gm_kyb3["launches_required"] == 9 and gm_kyb3["breakeven_usd_mwh"] == 51.09, gm_kyb3
    assert gm_f9["effective_payload_tons"] == 17.5 and gm_f9["launches_required"] == 235, gm_f9
    assert gm_g5["ocei_spot"] == 795.4 and gm_g5["storm_trigger"] is True, gm_g5
    print(f"OCEI v{SCHEMA_VERSION} Golden-Master Parity: 4/4 PASSED")
    print(canonicalize_rfc8785({"gm1": gm1["ocei_spot"], "kyber_3yr_be": gm_kyb3["breakeven_usd_mwh"], "f9_payload": gm_f9["effective_payload_tons"], "g5": gm_g5["ocei_spot"]}))
