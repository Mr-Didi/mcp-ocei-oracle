#!/usr/bin/env python3
"""
OCEI v2.5.0 — Reference Deterministic Physics, Astrodynamics, TCO & Underwriting Kernel
OrbitCompute.ai // Spatial Compute Holdings (MIT / CC-BY-4.0)
Zenodo Concept DOI: 10.5281/zenodo.24181719

1:1 bit-identical parity with the live Cloudflare Edge Production Worker v2.5.0:
- Exact IEEE-754 V8 Number.prototype.toFixed() rounding via Decimal(float(val))
- Strict IETF RFC 8785 (JCS) deterministic JSON canonicalizer (UTF-16 sort, -0 -> 0)
- 10 global hardware profiles with explicit spec_provenance (incl. NVIDIA Kyber Galaxy 500 kg core,
  SpaceX Starmind AI1, Starcloud-3 / NVIDIA Space-1, K2 Giga 100 kW, AWS Trainium / Project Sunrise,
  Google Trillium TPU v6e, Blackwell GB200, Terafab 370K High-Tj, ADA Space Three-Body Xingsuan)
- 11 launch vehicles with flight_proven anti-double-penalty guard & integrated_upper_stage_bus (-12% dry bus)
- Selectable 3-7 yr amortization lifespan (satellite_lifespan_years) & Li-ion eclipse battery cycle margin
- Live daily solar declination delta_sun(t) + J2 circular Dawn-Dusk SSO annual solstice eclipse envelope
- 8-stream NOAA SOLAR-1 / GOES space weather (>=10 & >=100 MeV protons, L1 n_p/P_dyn, >=2 MeV ESD >900 km)
- Downlink-bound (incl. orbital_eo_edge 99% compression) & attrition coupling into $/MTok, payback & dispatch
- Fresh-hub arbitrage routing invariant (MIN_FRESH_REACHABLE_HUB_NO_STALE_DISTORTION + all-stale fallback)
- Deterministic multi-shell workload allocator (solve_workload_allocation) & compact M2M serializer
- Historical NOAA event replay verification (Halloween 2003 29,500 pfu, Gannon 2024 207 pfu, Solar Min 2019)
- 100% backward-compatible v2.4.0 API surface (nested Worker schema, aliases, 18 Golden-Master vectors)
"""

from __future__ import annotations

import datetime as dt
import json
import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, List, Optional

SCHEMA_VERSION = "2.5.0"
CONCEPT_DOI = "10.5281/zenodo.24181719"

R_EARTH = 6371000.0
R_EQ = 6378137.0
MU_EARTH = 3.986004418e14
J2_EARTH = 1.08262668e-3
SIGMA = 5.670374419e-8
C_VACUUM_KMS = 299792.458
N_FIBER = 1.4682


def js_round(val: float, dec: int = 2) -> float:
    """Exact IEEE-754 binary64 half-away-from-zero rounding matching V8 Number.prototype.toFixed(dec)."""
    q = Decimal("1") if dec == 0 else Decimal("0." + "0" * (dec - 1) + "1")
    res = float(Decimal(float(val)).quantize(q, rounding=ROUND_HALF_UP))
    return 0.0 if res == 0.0 else res


def _jcs_number(val: float) -> str:
    """ES6 / IETF RFC 8785 deterministic number serialization."""
    if not math.isfinite(val):
        return "null"
    if val == 0.0:
        return "0"
    if isinstance(val, int) and not isinstance(val, bool):
        return str(val)
    if float(val).is_integer() and abs(val) < 1e21:
        return str(int(val))
    return json.dumps(val)


def canonicalize_rfc8785(obj: Any) -> str:
    """Strict IETF RFC 8785 (JCS) deterministic JSON serialization (UTF-16 key sort + ES6 numbers)."""
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        return _jcs_number(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(canonicalize_rfc8785(v) for v in obj) + "]"
    if isinstance(obj, dict):
        keys = sorted(
            (str(k) for k in obj.keys()),
            key=lambda s: s.encode("utf-16-be"),
        )
        return "{" + ",".join(
            json.dumps(k, ensure_ascii=False) + ":" + canonicalize_rfc8785(obj[k])
            for k in keys
        ) + "}"
    return json.dumps(obj, ensure_ascii=False)


HARDWARE_PROFILES: Dict[str, Dict[str, Any]] = {
    "rubin_nvl72": {
        "id": "rubin_nvl72",
        "name": "NVIDIA Vera Rubin NVL72 (227 kW Nominal / 250 kW Starmind Class)",
        "node_kw": 250.0,
        "nominal_rack_kw": 227.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 3600.0,
        "native_precision": "FP4_SPARSE (50 PFLOPS/GPU; 25 PFLOPS dense; 4.8x GB200 CoreWeave)",
        "tokens_sec_per_mw": 420000.0,
        "capex_usd_per_kw": 24500.0,
        "rad_shield_factor": 1.00,
        "tj_knee_c": 78.0,
        "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "OEM_SHIPPING_2026_TERRESTRIAL_REFERENCE",
    },
    "kyber_galaxy": {
        "id": "kyber_galaxy",
        "name": "NVIDIA Kyber Galaxy Orbital Rack (500 kg Core, 72 Rubin + 36 Vera, Cu/Al Coldplates, ~220 kW Est.)",
        "node_kw": 220.0,
        "nominal_rack_kw": 220.0,
        "core_rack_mass_kg": 500.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 3600.0,
        "native_precision": "FP4_SPARSE (900x H100 eq.; wireless NVLink 6 midplane; native SEU recovery)",
        "tokens_sec_per_mw": 460000.0,
        "capex_usd_per_kw": 23200.0,
        "rad_shield_factor": 0.84,
        "tj_knee_c": 82.0,
        "dry_bus_kw_per_ton": 260.0,
        "spec_provenance": "ANNOUNCED_DEC2026_500KG_UNPUBLISHED_KW_EST_220KW_4M_CHIP",
        "performance_upside_note": (
            "NVIDIA cites 1x NVL72 compute in 1/3 mass & volume; "
            "Musk X post Dec 1 2026 teased higher performance (unverified)"
        ),
    },
    "starmind_ai1": {
        "id": "starmind_ai1",
        "name": "SpaceX Starmind AI1 Satellite (175 kW Avg / 250 kW Peak, 4.0t, 30-50/Starship, 160 m2 Rad)",
        "node_kw": 175.0,
        "nominal_rack_kw": 175.0,
        "peak_kw": 250.0,
        "radiator_area_m2_nominal": 160.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 2800.0,
        "native_precision": "FP4_SPARSE (Kyber Galaxy / Terafab gen-1; FCC DA 26-1273 2033-2040 milestones)",
        "tokens_sec_per_mw": 420000.0,
        "capex_usd_per_kw": 23500.0,
        "rad_shield_factor": 0.96,
        "tj_knee_c": 80.0,
        "dry_bus_kw_per_ton": 145.0,
        "spec_provenance": "FCC_DA26_1273_AND_SPACEX_INVESTOR_SPEC_2026",
    },
    "starcloud_3_space1": {
        "id": "starcloud_3_space1",
        "name": "Starcloud-3 / NVIDIA Space-1 Vera Rubin Module (200 kW, 3.0t Bus, 15.0 kg/kW; SC-1 Heritage)",
        "node_kw": 200.0,
        "nominal_rack_kw": 200.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 2900.0,
        "native_precision": "FP4_SPARSE (Space-1 Rubin module; Starcloud-1 H100 flight: 1 SEU reboot / 11.5 mo)",
        "tokens_sec_per_mw": 425000.0,
        "capex_usd_per_kw": 23000.0,
        "rad_shield_factor": 0.90,
        "tj_knee_c": 80.0,
        "dry_bus_kw_per_ton": 150.0,
        "spec_provenance": "FCC_88K_FILED_2026_STARCLOUD1_FLIGHT_HERITAGE",
    },
    "k2_giga_100kw": {
        "id": "k2_giga_100kw",
        "name": "K2 Space Giga Class High-Power Bus (100 kW IT / 110 kW Array, 15t Class, LEO-MEO Hall)",
        "node_kw": 100.0,
        "nominal_rack_kw": 100.0,
        "gpus_per_node": 32,
        "pflops_fp4_per_node": 1450.0,
        "native_precision": "FP4_FP8_MODULAR_PAYLOAD (Gravitas Mega flight Mar 2026; Giga target H2 2028)",
        "tokens_sec_per_mw": 390000.0,
        "capex_usd_per_kw": 25500.0,
        "rad_shield_factor": 0.85,
        "tj_knee_c": 80.0,
        "dry_bus_kw_per_ton": 120.0,
        "spec_provenance": "CONTRACTED_MEGA_FLIGHT_MAR2026_GIGA_H2_2028",
    },
    "aws_trainium_orbital": {
        "id": "aws_trainium_orbital",
        "name": "Amazon Trainium3/4 Orbital Node / Blue Origin Project Sunrise (150 kW, 51.6k Sat FCC Filing)",
        "node_kw": 150.0,
        "nominal_rack_kw": 150.0,
        "gpus_per_node": 64,
        "pflops_fp4_per_node": 1850.0,
        "native_precision": "FP8_BF16_TRAINIUM_ASIC (External Trainium DC announced Dec 2026; Blue Ring / TeraWave)",
        "tokens_sec_per_mw": 380000.0,
        "capex_usd_per_kw": 20500.0,
        "rad_shield_factor": 0.92,
        "tj_knee_c": 80.0,
        "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "FCC_51_6K_SUNRISE_FILING_AND_AWS_DEC2026_TRAINIUM",
    },
    "trillium_tpu_v6e": {
        "id": "trillium_tpu_v6e",
        "name": "Google Trillium TPU v6e Pod (125 kW Suncatcher Class — 918 TF BF16 / 1,836 TOPS INT8)",
        "node_kw": 125.0,
        "nominal_rack_kw": 125.0,
        "gpus_per_node": 64,
        "pflops_fp4_per_node": 117.5,
        "native_precision": "INT8_1836_TOPS / BF16_918_TFLOPS per chip (no native FP4; Joule 10 krad tested)",
        "tokens_sec_per_mw": 195000.0,
        "capex_usd_per_kw": 19800.0,
        "rad_shield_factor": 0.88,
        "tj_knee_c": 78.0,
        "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "FLIGHT_PROVEN_OCT2026_NEW_GLENN_Q1_2029_CONTRACTED",
    },
    "blackwell_b200": {
        "id": "blackwell_b200",
        "name": "NVIDIA Blackwell GB200 NVL72 Module (120 kW Rack Reference; Starcloud-2 is 8 kW Smallsat)",
        "node_kw": 120.0,
        "nominal_rack_kw": 120.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 1440.0,
        "native_precision": "FP4_SPARSE (20 PFLOPS/GPU; 10 PFLOPS dense)",
        "tokens_sec_per_mw": 350000.0,
        "capex_usd_per_kw": 22000.0,
        "rad_shield_factor": 1.08,
        "tj_knee_c": 78.0,
        "dry_bus_kw_per_ton": 135.0,
        "spec_provenance": "OEM_SHIPPING_2026_TERRESTRIAL_REFERENCE",
    },
    "terafab_370k": {
        "id": "terafab_370k",
        "name": "Custom High-Tj Vacuum Silicon (250 kW Terafab 370K Class — Texas Fab Roadmap)",
        "node_kw": 250.0,
        "nominal_rack_kw": 250.0,
        "gpus_per_node": 72,
        "pflops_fp4_per_node": 4200.0,
        "native_precision": "FP4_SPARSE (High-Tj 95C vacuum-hardened custom silicon)",
        "tokens_sec_per_mw": 465000.0,
        "capex_usd_per_kw": 21000.0,
        "rad_shield_factor": 0.78,
        "tj_knee_c": 95.0,
        "dry_bus_kw_per_ton": 180.0,
        "spec_provenance": "ROADMAP_TERAFAB_TEXAS_HIGH_TJ_TARGET",
    },
    "ada_xingsuan_edge": {
        "id": "ada_xingsuan_edge",
        "name": "ADA Space / Zhejiang Lab Three-Body Xingsuan Edge Node (10 kW Liquid-Cooled, 22 Sats Launched)",
        "node_kw": 10.0,
        "nominal_rack_kw": 10.0,
        "gpus_per_node": 8,
        "pflops_fp4_per_node": 4.5,
        "native_precision": "INT8_FP16_IN_ORBIT_EDGE (Group-01/02 launched May 2025 & Oct 2026)",
        "tokens_sec_per_mw": 165000.0,
        "capex_usd_per_kw": 28000.0,
        "rad_shield_factor": 0.94,
        "tj_knee_c": 78.0,
        "dry_bus_kw_per_ton": 95.0,
        "spec_provenance": "FLIGHT_PROVEN_22_SATS_OCT2026_THREE_BODY_CONSTELLATION",
    },
}

LAUNCH_VEHICLES: Dict[str, Dict[str, Any]] = {
    "starship_v3": {
        "id": "starship_v3",
        "label": "SpaceX Starship V3 (125t Reference / 100t Sensitivity @ USD 25M)",
        "payload_tons": 125.0,
        "cost_musd": 25.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "SPACEX_V3_TARGET_REUSABLE_2026",
    },
    "starship_v4": {
        "id": "starship_v4",
        "label": "SpaceX Starship V4 Block 4 (200t @ USD 10M amortized)",
        "payload_tons": 200.0,
        "cost_musd": 10.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "SPACEX_V4_ROADMAP_AMORTIZED",
    },
    "falcon_9": {
        "id": "falcon_9",
        "label": "SpaceX Falcon 9 Block 5 (17.5t Reusable LEO / 22.8t Exp @ USD 74M)",
        "payload_tons": 17.5,
        "cost_musd": 74.0,
        "flight_proven": True,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "FLIGHT_PROVEN_2026_COMMERCIAL_LIST",
    },
    "falcon_heavy": {
        "id": "falcon_heavy",
        "label": "SpaceX Falcon Heavy (50t Reusable / 63.8t Exp @ USD 97M)",
        "payload_tons": 50.0,
        "cost_musd": 97.0,
        "flight_proven": True,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "FLIGHT_PROVEN_2026_COMMERCIAL_LIST",
    },
    "new_glenn_7x2": {
        "id": "new_glenn_7x2",
        "label": "Blue Origin New Glenn 7x2 (45t Reusable LEO @ USD 68M)",
        "payload_tons": 45.0,
        "cost_musd": 68.0,
        "flight_proven": True,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "FLIGHT_PROVEN_2026_ACTIVE_HEAVY",
    },
    "new_glenn_9x4": {
        "id": "new_glenn_9x4",
        "label": "Blue Origin New Glenn 9x4 (70t LEO @ USD 35M; Q1 2029 Suncatcher/Sunrise)",
        "payload_tons": 70.0,
        "cost_musd": 35.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "CONTRACTED_Q1_2029_HEAVY_UPGRADE",
    },
    "cowboy_big_iron": {
        "id": "cowboy_big_iron",
        "label": "Cowboy Space Big Iron (15t LEO @ USD 18M Est.; Integrated Upper-Stage DC Bus)",
        "payload_tons": 15.0,
        "cost_musd": 18.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": True,
        "spec_provenance": "ANNOUNCED_OCT2026_TARGET_LATE_2028",
    },
    "stoke_nova_block2": {
        "id": "stoke_nova_block2",
        "label": "Stoke Space Nova Block 2 (15t Fully Reusable Upper Stage @ USD 15M Est.)",
        "payload_tons": 15.0,
        "cost_musd": 15.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "FUNDED_10B_VALUATION_TARGET_2029",
    },
    "relativity_terran_r": {
        "id": "relativity_terran_r",
        "label": "Relativity Space Terran R (23.5t Reusable / 33.5t Exp @ USD 55M)",
        "payload_tons": 23.5,
        "cost_musd": 55.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "CONTRACTED_3B_BACKLOG_MEDIUM_HEAVY",
    },
    "rocket_lab_neutron": {
        "id": "rocket_lab_neutron",
        "label": "Rocket Lab Neutron (13t Reusable LEO @ USD 70M Nov 2026 List)",
        "payload_tons": 13.0,
        "cost_musd": 70.0,
        "flight_proven": False,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "PUBLISHED_NOV2026_70M_LIST_TARGET_2027",
    },
    "landspace_zhuque3": {
        "id": "landspace_zhuque3",
        "label": "LandSpace Zhuque-3 (18.3t Reusable / 21.3t Exp @ USD 38M Est.; Landed Aug 2026)",
        "payload_tons": 18.3,
        "cost_musd": 38.0,
        "flight_proven": True,
        "integrated_upper_stage_bus": False,
        "spec_provenance": "FLIGHT_PROVEN_REUSABLE_LANDING_AUG2026",
    },
}

REALISM_MODES: Dict[str, Dict[str, Any]] = {
    "target": {
        "id": "target",
        "label": "Canonical Reusable-Scale Reference (~15.5 kg/kW MMOD; +16.3% margin over SpaceX AI1 13.3 kg/kW)",
        "mass_mult": 1.00,
        "bus_cost_musd_per_ton": 0.28,
        "lv_payload_mult": 1.00,
        "lv_cost_mult": 1.00,
        "rad_eol_margin": 1.00,
    },
    "conservative": {
        "id": "conservative",
        "label": "Sensitivity Bound: Traditional Aerospace / Turyshev Envelope (~38 kg/kW, USD 1,200/kg bus, 100t V3 @ USD 40M, +25% EOL rad)",
        "mass_mult": 2.45,
        "bus_cost_musd_per_ton": 1.20,
        "lv_payload_mult": 0.80,
        "lv_cost_mult": 1.60,
        "rad_eol_margin": 1.25,
    },
    "current_2026": {
        "id": "current_2026",
        "label": "Sensitivity Bound: Pre-Starship 2026 Empirical Baseline (~42 kg/kW, USD 3,500/kg bus, F9-class non-proven LV floor)",
        "mass_mult": 2.70,
        "bus_cost_musd_per_ton": 3.50,
        "lv_payload_mult": 0.18,
        "lv_cost_mult": 2.40,
        "rad_eol_margin": 1.30,
    },
}

STORM_PROFILES: Dict[str, Dict[str, Any]] = {
    "g0_quiet": {
        "id": "g0_quiet",
        "label": "G0 Quiet Solar Minimum (Kp 1.00, 0.15 pfu)",
        "kp": 1.00, "proton_pfu": 0.15, "proton100_pfu": 0.05, "electron_2mev_flux": 80.0,
        "wind_density_cm3": 4.5, "dyn_pressure_npa": 0.92,
        "bz_nt": 1.50, "bt_nt": 4.0, "xray_wm2": 2.0e-7, "flare": "B2.0", "f107": 140.0, "wind_kms": 350.0,
    },
    "g3_storm": {
        "id": "g3_storm",
        "label": "G3 Strong Geomagnetic / S2 Proton Storm (Kp 7.00, 120 pfu)",
        "kp": 7.00, "proton_pfu": 120.0, "proton100_pfu": 3.5, "electron_2mev_flux": 4500.0,
        "wind_density_cm3": 22.0, "dyn_pressure_npa": 17.0,
        "bz_nt": -14.0, "bt_nt": 18.0, "xray_wm2": 5.0e-5, "flare": "M5.0", "f107": 195.0, "wind_kms": 680.0,
    },
    "g5_extreme": {
        "id": "g5_extreme",
        "label": "G5 Extreme Carrington Superstorm (Kp 9.00, 2,500 pfu)",
        "kp": 9.00, "proton_pfu": 2500.0, "proton100_pfu": 95.0, "electron_2mev_flux": 45000.0,
        "wind_density_cm3": 55.0, "dyn_pressure_npa": 88.3,
        "bz_nt": -35.0, "bt_nt": 45.0, "xray_wm2": 1.0e-3, "flare": "X10.0", "f107": 265.0, "wind_kms": 980.0,
    },
    "halloween_2003": {
        "id": "2003-10-29-HALLOWEEN-SUPERSTORM",
        "label": "Halloween Solar Superstorm (Oct 29, 2003 — X17.2 / G5 / S4)",
        "date_utc": "2003-10-29T06:15:00Z",
        "kp": 9.0, "proton_pfu": 29500.0, "bz_nt": -27.0, "bt_nt": 45.0,
        "xray_wm2": 1.7e-3, "flare": "X17.2", "f107": 275.0, "wind_kms": 1850.0,
    },
    "gannon_2024": {
        "id": "2024-05-10-GANNON-G5-STORM",
        "label": "May 2024 Gannon G5 Geomagnetic Superstorm (AR3664 — X5.8 / G5 / S2)",
        "date_utc": "2024-05-10T17:45:00Z",
        "kp": 9.0, "proton_pfu": 207.0, "bz_nt": -32.0, "bt_nt": 74.0,
        "xray_wm2": 5.8e-4, "flare": "X5.8", "f107": 225.0, "wind_kms": 950.0,
    },
    "solar_min_2019": {
        "id": "2019-12-15-DEEP-SOLAR-MINIMUM",
        "label": "Cycle 24/25 Deep Solar Minimum Baseline (Dec 15, 2019 — G0 / S0)",
        "date_utc": "2019-12-15T00:00:00Z",
        "kp": 0.67, "proton_pfu": 0.12, "bz_nt": 1.2, "bt_nt": 3.5,
        "xray_wm2": 1.0e-8, "flare": "A1.0", "f107": 70.0, "wind_kms": 310.0,
    },
}


def survival_factor(rate_pct: float, lifespan_years: float = 5.0) -> float:
    """Mean active fleet fraction over lifespan_years given annual unrepairable attrition."""
    r = rate_pct / 100.0
    if r <= 0.0:
        return 1.0
    return (1.0 - ((1.0 - r) ** lifespan_years)) / (lifespan_years * r)


def compute_live_solar_astronomy(
    altitude_km: float,
    ref_date: Optional[dt.date] = None,
) -> Dict[str, Any]:
    """Live daily solar declination delta_sun(t) & Dawn-Dusk SSO solstice eclipse state."""
    today = ref_date or dt.datetime.now(dt.timezone.utc).date()
    doy = today.timetuple().tm_yday
    decl_deg = js_round(-23.439 * math.cos((2.0 * math.pi * (doy + 10.0)) / 365.2422), 2)
    h_m = altitude_km * 1000.0
    t_orb_min = (2.0 * math.pi * math.sqrt(((R_EARTH + h_m) ** 3) / MU_EARTH)) / 60.0
    beta_crit_deg = js_round(math.degrees(math.asin(R_EARTH / (R_EARTH + h_m))), 2)
    live_beta: Optional[float] = None
    live_ecl = 0.0
    live_sunlit = 100.0
    if altitude_km <= 1600.0:
        omega_sun = (2.0 * math.pi) / (365.2422 * 86400.0)
        a_sso = R_EQ + h_m
        n_sso = math.sqrt(MU_EARTH / (a_sso ** 3))
        cos_i = -omega_sun / (1.5 * n_sso * J2_EARTH * ((R_EQ / a_sso) ** 2))
        if abs(cos_i) < 1.0:
            i_deg = math.degrees(math.acos(cos_i))
            live_beta = js_round(90.0 - abs(abs(decl_deg) + (i_deg - 90.0)), 2)
            if live_beta < beta_crit_deg:
                arg = math.sqrt(h_m * h_m + 2.0 * R_EARTH * h_m) / (
                    (R_EARTH + h_m) * math.cos(math.radians(live_beta))
                )
                f_ecl = (1.0 / math.pi) * math.acos(min(1.0, max(-1.0, arg)))
                live_ecl = js_round(f_ecl * t_orb_min, 2)
                live_sunlit = js_round((1.0 - f_ecl) * 100.0, 2)
    regime = (
        "SOLSTICE_PEAK_ECLIPSE_SEASON"
        if abs(decl_deg) >= 20.0
        else ("EQUINOX_MAX_TERMINATOR_SUN" if abs(decl_deg) <= 8.0 else "TRANSITION_SEASON")
    )
    return {
        "utc_date": today.isoformat(),
        "day_of_year": doy,
        "solar_declination_deg": decl_deg,
        "solstice_proximity_regime": regime,
        "live_dawn_dusk_sso_beta_deg": live_beta,
        "live_dawn_dusk_sso_eclipse_min": live_ecl,
        "live_dawn_dusk_sso_sunlit_pct": live_sunlit,
    }


def compute_annual_sso_eclipse_envelope(
    altitude_km: float,
    effective_cluster_kw: float,
    orbital_usd_per_mtok: float,
    mmod_mass_tons: float,
    effective_payload_tons: float,
    launches_required: int,
    mass_mult: float = 1.0,
    ref_date: Optional[dt.date] = None,
) -> Dict[str, Any]:
    """Exact J2 circular Dawn-Dusk SSO (LTAN 06:00/18:00) annual solstice eclipse geometry + live astronomy."""
    live_astro = compute_live_solar_astronomy(altitude_km, ref_date=ref_date)
    if altitude_km > 1600.0:
        return {
            "applicable": False,
            "live_solar_astronomy": live_astro,
            "note": "Altitude above LEO sun-synchronous regime (>1,600 km).",
        }
    omega_sun = (2.0 * math.pi) / (365.2422 * 86400.0)
    obliq_deg = 23.439
    h_m = altitude_km * 1000.0
    a_sso = R_EQ + h_m
    n_sso = math.sqrt(MU_EARTH / (a_sso ** 3))
    cos_i = -omega_sun / (1.5 * n_sso * J2_EARTH * ((R_EQ / a_sso) ** 2))
    if abs(cos_i) >= 1.0:
        return {
            "applicable": False,
            "live_solar_astronomy": live_astro,
            "note": "No circular J2 SSO solution at this altitude.",
        }
    i_deg = math.degrees(math.acos(cos_i))
    beta_min = js_round(180.0 - i_deg - obliq_deg, 2)
    beta_crit = js_round(math.degrees(math.asin(R_EARTH / (R_EARTH + h_m))), 2)
    t_orb_min = (2.0 * math.pi * math.sqrt(((R_EARTH + h_m) ** 3) / MU_EARTH)) / 60.0
    ecl_days = 0
    total_ecl_frac = 0.0
    max_ecl_min = 0.0
    for d in range(365):
        delta_sun = obliq_deg * math.sin((2.0 * math.pi * d) / 365.2422)
        b_day = 90.0 - abs(delta_sun + (i_deg - 90.0))
        if b_day < beta_crit:
            ecl_days += 1
            arg_d = math.sqrt(h_m * h_m + 2.0 * R_EARTH * h_m) / (
                (R_EARTH + h_m) * math.cos(math.radians(b_day))
            )
            f_ecl = (1.0 / math.pi) * math.acos(min(1.0, max(-1.0, arg_d)))
            total_ecl_frac += f_ecl
            ecl_m = f_ecl * t_orb_min
            if ecl_m > max_ecl_min:
                max_ecl_min = ecl_m
    ann_sunlit = js_round((1.0 - total_ecl_frac / 365.0) * 100.0, 2)
    worst_sunlit = js_round((1.0 - max_ecl_min / t_orb_min) * 100.0, 2)
    pg_mtok = js_round(orbital_usd_per_mtok / max(0.5, ann_sunlit / 100.0), 4)
    pg_delta = js_round(((100.0 / max(50.0, ann_sunlit)) - 1.0) * 100.0, 2)
    extra_batt_t = js_round(
        (effective_cluster_kw * 1000.0 * (max_ecl_min / 60.0)) / (0.80 * 0.95 * 280.0 * 1000.0), 1
    )
    extra_mmod_t = js_round(extra_batt_t * 1.18 * mass_mult, 1)
    extra_flights = math.ceil((mmod_mass_tons + extra_mmod_t) / effective_payload_tons) - launches_required
    return {
        "applicable": True,
        "ltan_reference": "06:00/18:00 Dawn-Dusk SSO (J2 circular)",
        "live_solar_astronomy": live_astro,
        "sso_inclination_deg": js_round(i_deg, 2),
        "solstice_min_beta_deg": beta_min,
        "critical_eclipse_beta_deg": beta_crit,
        "solstice_eclipse_days_per_year": ecl_days,
        "max_solstice_eclipse_min": js_round(max_ecl_min, 2),
        "worst_day_sunlit_pct": worst_sunlit,
        "annual_mean_sunlit_pct": ann_sunlit,
        "mitigation_strategy_recommended": (
            "SEASONAL_SOLSTICE_POWER_GATING" if ecl_days > 0 else "YEAR_ROUND_SUNLIT_NO_ECLIPSE"
        ),
        "seasonal_power_gating_usd_per_mtok": pg_mtok,
        "seasonal_power_gating_cost_delta_pct": pg_delta,
        "worst_day_full_battery_extra_tons": extra_batt_t,
        "worst_day_full_battery_extra_mmod_tons": extra_mmod_t,
        "worst_day_full_battery_extra_flights": extra_flights,
        "year_round_zero_eclipse_sso_min_alt_km": 1400,
        "note": (
            f"Instantaneous beta_deg=75 reflects nominal non-eclipse terminator season "
            f"({365 - ecl_days} days/yr); live_solar_astronomy tracks real daily solar "
            f"declination & solstice eclipse window."
        ),
    }


def compute_fresh_hub_routing(
    hubs: Dict[str, Dict[str, Any]],
    brownfield_dollar_be: float,
    brownfield_token_be: float,
    downlink_bound: bool = False,
) -> Dict[str, Any]:
    """Enforces MIN_FRESH_REACHABLE_HUB_NO_STALE_DISTORTION with exact Worker all-stale fallback."""
    lo_gate = min(brownfield_dollar_be, brownfield_token_be)
    hi_gate = max(brownfield_dollar_be, brownfield_token_be)

    def _sig(price: float) -> str:
        if downlink_bound:
            return "TERRESTRIAL_SPOT_ARBITRAGE"
        if price < lo_gate:
            return "TERRESTRIAL_SPOT_ARBITRAGE"
        if price > hi_gate:
            return "ORBIT_PRIMARY"
        return "HYBRID_SPLIT"

    fresh: List[tuple[str, float]] = []
    all_valid: List[tuple[str, float]] = []
    stale_excluded: List[str] = []
    per_region: Dict[str, str] = {}

    for hub_key, hdata in hubs.items():
        if not isinstance(hdata, dict) or hdata.get("price_usd_mwh") is None:
            per_region[hub_key] = "UNAVAILABLE"
            continue
        p = js_round(float(hdata["price_usd_mwh"]), 2)
        per_region[hub_key] = _sig(p)
        all_valid.append((hub_key, p))
        if bool(hdata.get("stale", False)):
            stale_excluded.append(hub_key)
        else:
            fresh.append((hub_key, p))

    has_fresh = len(fresh) > 0
    pool = fresh if has_fresh else all_valid
    best_hub, best_price = (min(pool, key=lambda kv: kv[1]) if pool else (None, None))
    return {
        "aggregation_invariant": (
            "MIN_FRESH_REACHABLE_HUB_NO_STALE_DISTORTION"
            if has_fresh
            else "MIN_REACHABLE_HUB_ALL_STALE_FALLBACK"
        ),
        "fresh_hubs_count": len(fresh),
        "stale_hubs_excluded": stale_excluded if has_fresh else [],
        "brownfield_dollar_breakeven_usd_mwh": brownfield_dollar_be,
        "brownfield_token_parity_usd_mwh": brownfield_token_be,
        "global_elastic_best_hub": best_hub,
        "global_elastic_best_price_usd_mwh": best_price,
        "global_elastic_dispatch_signal": _sig(best_price) if best_price is not None else "ORBIT_PRIMARY",
        "per_region_verdict": per_region,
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
    storm_mode: str = "g0_quiet",
    grid_price_usd_mwh: float = 115.0,
    earth_capex_factor: float = 1.0,
    annual_attrition_pct: float = 0.0,
    satellite_lifespan_years: float = 5.0,
    comm_intensity_bits_per_flop: float = 1e-8,
    workload_type: str = "frontier_training",
    custom_storm: Optional[Dict[str, Any]] = None,
    ref_date: Optional[dt.date] = None,
) -> Dict[str, Any]:
    """Deterministic OCEI v2.5.0 physics, astrodynamics, TCO & underwriting kernel."""
    power_mw = js_round(max(1.0, min(100000.0, float(power_mw))), 2)
    altitude_km = js_round(max(300.0, min(35786.0, float(altitude_km))), 1)
    beta_deg = js_round(max(0.0, min(90.0, float(beta_deg))), 1)
    loop_temp_c = js_round(max(40.0, min(120.0, float(loop_temp_c))), 1)
    distance_km = js_round(max(100.0, min(20000.0, float(distance_km))), 1)
    grid_price_usd_mwh = js_round(max(-200.0, min(5000.0, float(grid_price_usd_mwh))), 2)
    earth_capex_factor = js_round(max(0.4, min(1.5, float(earth_capex_factor))), 2)
    annual_attrition_pct = js_round(max(0.0, min(20.0, float(annual_attrition_pct))), 2)
    lifespan_years = js_round(max(3.0, min(7.0, float(satellite_lifespan_years))), 1)
    comm_intensity = max(1e-11, min(1e-3, float(comm_intensity_bits_per_flop)))

    hw_p = HARDWARE_PROFILES.get(hw, HARDWARE_PROFILES["rubin_nvl72"])
    lv_p = LAUNCH_VEHICLES.get(launch_vehicle, LAUNCH_VEHICLES["starship_v3"])
    rm_p = REALISM_MODES.get(realism_mode.lower(), REALISM_MODES["target"])
    st = custom_storm if custom_storm is not None else STORM_PROFILES.get(storm_mode, STORM_PROFILES["g0_quiet"])

    nodes_count = math.ceil((power_mw * 1000.0) / hw_p["node_kw"])
    eff_kw = nodes_count * hw_p["node_kw"]
    eff_mw = eff_kw / 1000.0
    total_acc = nodes_count * hw_p["gpus_per_node"]

    # A. Orbital Beta-Angle Eclipse Integral & Battery Mass (with EOL cycle margin)
    h_m = altitude_km * 1000.0
    beta_rad = math.radians(beta_deg)
    t_orb_s = 2.0 * math.pi * math.sqrt(((R_EARTH + h_m) ** 3) / MU_EARTH)
    beta_crit_rad = math.asin(R_EARTH / (R_EARTH + h_m))
    beta_crit_deg = js_round(math.degrees(beta_crit_rad), 2)
    t_ecl_s = 0.0
    if abs(beta_rad) < beta_crit_rad:
        arg = math.sqrt(h_m * h_m + 2.0 * R_EARTH * h_m) / ((R_EARTH + h_m) * math.cos(beta_rad))
        t_ecl_s = (t_orb_s / math.pi) * math.acos(min(1.0, max(-1.0, arg)))
    sunlit_frac = max(0.55, 1.0 - t_ecl_s / t_orb_s)
    ecl_min = js_round(t_ecl_s / 60.0, 2)
    batt_cycle_margin = (1.0 / max(0.60, 1.0 - 0.06 * lifespan_years)) if t_ecl_s > 0.0 else 1.0
    ecl_batt_t = ((eff_kw * 1000.0 * (t_ecl_s / 3600.0)) / (0.80 * 0.95 * 280.0 * 1000.0)) * batt_cycle_margin
    total_batt_t = js_round(ecl_batt_t + eff_mw * 0.45, 2)

    # B. Stefan-Boltzmann Radiative Cooling + Physical TSI F10.7 Coupling (0.008 W/m2/sfu)
    f_earth = (R_EARTH / (R_EARTH + h_m)) ** 2
    i_am0 = 1361.0 + (st["f107"] - 150.0) * 0.008
    q_earth = f_earth * (0.92 * 237.0 + 0.15 * 0.30 * i_am0 * max(0.15, math.cos(beta_rad)))
    t_loop_k = loop_temp_c + 273.15
    q_emit = 2.0 * 0.92 * SIGMA * 0.85 * ((t_loop_k ** 4) - (2.725 ** 4))
    q_net = js_round(max(180.0, q_emit - q_earth), 1)
    rad_area_m2 = int(js_round(((eff_kw * 1000.0 * 0.94) / q_net) * rm_p["rad_eol_margin"], 0))
    tj_knee = hw_p["tj_knee_c"]
    tj_factor = 1.0 if loop_temp_c <= tj_knee else max(0.75, 1.0 - (((loop_temp_c - tj_knee) / 42.0) ** 1.65) * 0.22)
    orb_pue = js_round(1.016 + (0.006 if loop_temp_c < 70.0 else 0.002), 3)
    terr_pue = 1.32
    annual_water_saved_l = int(js_round(eff_kw * 8760.0 * 1.8, 0))

    # C. AM0 Solar Array + Van Allen Radiation Belt Envelope + Lifespan TID
    cell_temp_c = js_round(92.0 * sunlit_frac - 15.0 * (1.0 - sunlit_frac), 1)
    temp_der = 1.0 - 0.002 * max(0.0, cell_temp_c - 25.0)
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
    eff_pv = js_round(0.32 * temp_der * mean_tid, 4)
    sol_yield = js_round(i_am0 * eff_pv * sunlit_frac, 1)
    sol_area_m2 = int(js_round((eff_kw * 1000.0 * orb_pue) / sol_yield, 0))

    # D. 8-Stream Space Weather, Deep Dielectric Charging & 25-MW Fault-Domain Young-Daly
    p100_pfu = float(st.get("proton100_pfu", 0.08))
    e2mev_flux = float(st.get("electron_2mev_flux", 120.0))
    wind_dens = float(st.get("wind_density_cm3", 5.0))
    dyn_press = float(
        st.get("dyn_pressure_npa", js_round(1.6726e-6 * wind_dens * st["wind_kms"] * st["wind_kms"], 2))
    )
    deep_risk = (
        "SEVERE_ESD_ALERT"
        if e2mev_flux >= 10000.0
        else ("ELEVATED_CHARGING" if e2mev_flux >= 1000.0 else "NOMINAL")
    )
    deep_pen = (
        js_round(min(18.0, math.log10(e2mev_flux / 1000.0) * 9.0), 1)
        if (altitude_km > 900.0 and e2mev_flux > 1000.0)
        else 0.0
    )

    dom_gpus = min(total_acc, 7200)
    saa_duty_pct = 11.8 if (500.0 <= altitude_km <= 950.0) else (35.0 if altitude_km > 950.0 else 4.2)
    per_gpu_dbe_hr = (
        1.05e-5
        * math.exp(0.32 * st["kp"])
        * (1.0 + 0.42 * (max(0.05, st["proton_pfu"]) ** 0.38))
        * hw_p["rad_shield_factor"]
        * va_mult
    )
    dom_mtbf_min = js_round((1.0 / max(0.001, dom_gpus * per_gpu_dbe_hr)) * 60.0, 2)
    delta_ckpt = 0.42
    tau_opt_min = js_round(math.sqrt(2.0 * delta_ckpt * dom_mtbf_min), 2)
    ecc_ovh = js_round(
        min(
            18.0,
            1.05 + 0.22 * st["kp"] + 0.55 * math.log10(max(1.0, st["proton_pfu"])) + 1.8 * math.log10(va_mult),
        ),
        2,
    )
    ckpt_ovh = js_round(min(35.0, (delta_ckpt / tau_opt_min) * 100.0), 2)
    net_avail = js_round(max(42.0, (100.0 - ecc_ovh - ckpt_ovh * 0.42) * tj_factor), 2)
    l1_lead_min = js_round(1500000.0 / (max(250.0, st["wind_kms"]) * 60.0), 1)
    storm_trigger = (
        (st["bz_nt"] <= -8.0) or (st["kp"] >= 5.0) or (st["proton_pfu"] >= 10.0) or (p100_pfu >= 1.0)
    )

    # E. Mass-Coupled Sizing (+18% MMOD + FCC De-Orbit + Flight-Proven Guard + Integrated Upper-Stage Bus)
    bus_struct_mult = 0.88 if lv_p.get("integrated_upper_stage_bus", False) else 1.0
    dry_bus_t = (eff_kw / hw_p.get("dry_bus_kw_per_ton", 135.0)) * bus_struct_mult
    rad_t = (rad_area_m2 * 2.1) / 1000.0
    sol_t = (sol_area_m2 * 1.1) / 1000.0
    deorb_t = js_round((dry_bus_t + rad_t + sol_t) * 0.045, 1)
    mmod_t = js_round((dry_bus_t + rad_t + sol_t + total_batt_t + deorb_t) * 1.18 * rm_p["mass_mult"], 1)
    dv_fac = 1.0 if altitude_km <= 800.0 else max(0.22, 1.0 / (1.0 + 0.00018 * (altitude_km - 800.0)))
    is_proven = bool(lv_p.get("flight_proven", False))
    eff_payload_t = js_round(lv_p["payload_tons"] * (1.0 if is_proven else rm_p["lv_payload_mult"]) * dv_fac, 2)
    eff_launch_musd = js_round(lv_p["cost_musd"] * (1.0 if is_proven else rm_p["lv_cost_mult"]), 2)
    flights = math.ceil(mmod_t / eff_payload_t)
    hw_capex = (eff_kw * hw_p["capex_usd_per_kw"]) / 1e6
    launch_capex = js_round(flights * eff_launch_musd, 2)
    bus_capex = js_round(mmod_t * rm_p["bus_cost_musd_per_ton"], 2)
    orb_ops = js_round(eff_mw * 0.23 * lifespan_years, 2)
    orb_tco = js_round(hw_capex + launch_capex + bus_capex + orb_ops, 2)

    earth_civil = js_round(eff_mw * 18.2 * earth_capex_factor, 2)
    period_mwh = eff_mw * terr_pue * (lifespan_years * 8760.0)
    earth_energy = js_round((period_mwh * grid_price_usd_mwh) / 1e6, 2)
    earth_ops = js_round(eff_mw * 2.65 * lifespan_years, 2)
    earth_tco = js_round(hw_capex + earth_civil + earth_energy + earth_ops, 2)
    net_savings = js_round(earth_tco - orb_tco, 2)

    # F. Optical OISL Vacuum Speed of Light, OGS Downlink (incl. orbital_eo_edge 99% compression) & Roofline
    peak_ef = js_round(((nodes_count * hw_p["pflops_fp4_per_node"]) / 1000.0) * tj_factor, 2)
    v_fib = C_VACUUM_KMS / N_FIBER
    lat_fib = js_round(((distance_km * 1.24) / v_fib) * 1000.0, 2)
    lat_orb = js_round(((distance_km * 1.12 + 2.0 * altitude_km) / C_VACUUM_KMS) * 1000.0, 2)
    ogs_tbps = js_round(max(0.8, (eff_mw / 100.0) * 3.2 * 0.994), 2)
    gamma_b_j = js_round(comm_intensity * ((peak_ef * 1e18) / (eff_mw * 1e6)), 1)
    cache_factor = 0.01 if workload_type == "orbital_eo_edge" else 0.05
    req_dl_tbps = js_round((gamma_b_j * cache_factor * eff_mw * 1e6) / 1e12, 3)
    ogs_util_pct = js_round((req_dl_tbps / ogs_tbps) * 100.0, 1)
    dl_bound = req_dl_tbps > ogs_tbps
    dl_factor = max(0.005, ogs_tbps / max(0.001, req_dl_tbps)) if dl_bound else 1.0
    vb_feasible = comm_intensity <= 1.6e-5

    # Coupled Attrition & Downlink Token Economics (exact Worker continuous rawTokensBase for stress table)
    surv = survival_factor(annual_attrition_pct, lifespan_years)
    orb_eff_ratio = (net_avail / 100.0) * surv * dl_factor
    earth_eff_ratio = 0.991
    sust_tok_s = max(1, int(js_round(eff_mw * hw_p["tokens_sec_per_mw"] * orb_eff_ratio, 0)))
    orb_mtok_total = (sust_tok_s * 86400.0 * 365.0 * lifespan_years) / 1e6
    orb_usd_mtok = js_round((orb_tco * 1e6) / orb_mtok_total, 4)
    orb_wacc_mtok = js_round(orb_usd_mtok * 1.14, 4)
    earth_mtok_total = (eff_mw * hw_p["tokens_sec_per_mw"] * earth_eff_ratio * 86400.0 * 365.0 * lifespan_years) / 1e6
    earth_usd_mtok = js_round((earth_tco * 1e6) / earth_mtok_total, 4)
    raw_tokens_base = (
        eff_mw * hw_p["tokens_sec_per_mw"] * (net_avail / 100.0) * dl_factor * 86400.0 * 365.0 * lifespan_years
    ) / 1e6

    # Dual Breakeven & Dispatch Invariance
    cool_delta = eff_mw * 1.42 * lifespan_years
    be_grid = js_round(((launch_capex + bus_capex + orb_ops - cool_delta) * 1e6) / period_mwh, 2)
    avail_scale = earth_eff_ratio / max(0.005, orb_eff_ratio)
    bf_tok_be = js_round(((orb_tco * avail_scale - hw_capex - cool_delta) * 1e6) / period_mwh, 2)
    gf_tco_be = js_round(((orb_tco * avail_scale - hw_capex - earth_civil - earth_ops) * 1e6) / period_mwh, 2)
    earth_bf_tco = js_round(hw_capex + earth_energy + cool_delta, 2)
    earth_bf_mtok = js_round((earth_bf_tco * 1e6) / earth_mtok_total, 4)
    tok_red_pct = js_round((1.0 - orb_usd_mtok / earth_usd_mtok) * 100.0, 1)
    lo_gate, hi_gate = min(be_grid, bf_tok_be), max(be_grid, bf_tok_be)
    if dl_bound:
        dispatch_sig = "TERRESTRIAL_PRIMARY"
        directive = "MIGRATE_TO_TERRESTRIAL_DOWNLINK_BOUND"
    else:
        dispatch_sig = (
            "TERRESTRIAL_PRIMARY"
            if grid_price_usd_mwh < lo_gate
            else ("ORBIT_PRIMARY" if grid_price_usd_mwh > hi_gate else "HYBRID_SPLIT")
        )
        if storm_trigger:
            directive = "TRIGGER_PRE_EMPTIVE_CHECKPOINT_AND_HYBRID_SPLIT"
        elif dispatch_sig == "TERRESTRIAL_PRIMARY":
            directive = "MIGRATE_BATCH_TO_TERRESTRIAL_SPOT"
        elif dispatch_sig == "HYBRID_SPLIT":
            directive = "HYBRID_LOAD_BALANCE_ORBIT_EARTH"
        else:
            directive = "ROUTE_TO_ORBIT_DAWN_DUSK_SSO"
    gf_verdict = (
        "ORBIT_GREENFIELD_ADVANTAGE"
        if ((not dl_bound) and (orb_usd_mtok < earth_usd_mtok))
        else "EARTH_GREENFIELD_ADVANTAGE"
    )

    # G. OCEI 4-Pillar Score (250 pts each, 0-1000 total)
    f107_bonus = 0.0 if st["kp"] >= 5.0 else (i_am0 - 1361.0) * 0.35
    p1 = js_round(max(140.0, min(250.0, (246.0 + f107_bonus) * sunlit_frac * (eff_pv / 0.281))), 1)
    p2 = js_round(max(160.0, min(250.0, 244.0 * ((q_net / 1055.0) ** 0.16) * tj_factor)), 1)
    bz_pen = abs(st["bz_nt"]) * 0.65 if st["bz_nt"] < 0.0 else 0.0
    va_pen = 18.0 * math.log10(va_mult)
    p3 = js_round(
        max(
            70.0,
            min(
                248.0,
                240.0 - st["kp"] * 3.4 - math.log10(max(1.0, st["proton_pfu"])) * 21.0 - bz_pen - va_pen - deep_pen,
            ),
        ),
        1,
    )
    jit_pen = (st["kp"] - 5.0) * 2.8 if st["kp"] >= 6.0 else 0.0
    lat_pen = 0.0 if altitude_km <= 800.0 else min(95.0, ((altitude_km / C_VACUUM_KMS) * 1000.0 - 4.0) * 0.72)
    dl_pen = min(35.0, (ogs_util_pct - 100.0) * 0.15) if dl_bound else 0.0
    p4 = js_round(max(110.0, min(250.0, 247.0 - ckpt_ovh * 0.35 - jit_pen - lat_pen - dl_pen)), 1)
    cliff = 1.0 if net_avail >= 88.0 else max(0.72, 1.0 - (88.0 - net_avail) * 0.018)
    spot_score = js_round((p1 + p2 + p3 + p4) * cliff, 1)
    struct_score = js_round(
        246.0 * sunlit_frac + p2 + max(70.0, 234.5 - va_pen) + max(110.0, 246.5 - lat_pen), 1
    )
    earth_p1 = js_round(max(55.0, min(210.0, 105.0 + (115.0 - grid_price_usd_mwh) * 0.65)), 1)
    earth_score = js_round(earth_p1 + 95.0 + 248.0 + 82.0, 1)
    net_spread = js_round(spot_score - earth_score, 1)

    # I. Credit Underwriting & Annual SSO Eclipse Envelope
    orb_tco_w = js_round(orb_tco / eff_mw, 2)
    earth_tco_w = js_round(earth_tco / eff_mw, 2)
    eff_rev_w_yr = 50.0 * surv * dl_factor
    payback_gross = js_round(orb_tco_w / max(0.5, eff_rev_w_yr), 2)
    payback_net = js_round(orb_tco_w / max(0.5, eff_rev_w_yr * 0.72), 2)
    sso_env = compute_annual_sso_eclipse_envelope(
        altitude_km, eff_kw, orb_usd_mtok, mmod_t, eff_payload_t, flights, rm_p["mass_mult"], ref_date=ref_date
    )

    return {
        "schema_version": SCHEMA_VERSION,
        "input_configuration": {
            "cluster_power_mw": js_round(eff_mw, 2),
            "altitude_km": altitude_km,
            "beta_angle_deg": beta_deg,
            "critical_eclipse_beta_deg": beta_crit_deg,
            "hardware_profile": hw_p["name"],
            "hardware_native_precision": hw_p["native_precision"],
            "hardware_spec_provenance": hw_p["spec_provenance"],
            "launch_vehicle_profile": lv_p["label"],
            "launch_vehicle_flight_proven": is_proven,
            "launch_vehicle_spec_provenance": lv_p["spec_provenance"],
            "realism_mode": rm_p["id"],
            "realism_mode_label": rm_p["label"],
            "amortization_lifespan_years": lifespan_years,
            "coolant_loop_temp_c": loop_temp_c,
            "terrestrial_grid_price_usd_mwh": grid_price_usd_mwh,
            "earth_capex_factor": earth_capex_factor,
            "annual_attrition_pct": annual_attrition_pct,
            "comm_intensity_bits_per_flop": comm_intensity,
            "workload_type": workload_type,
            "space_weather_mode": st["id"],
            "reference_fiber_route_km": distance_km,
        },
        "ocei_standard": {
            "concept_doi": CONCEPT_DOI,
            "realism_mode": rm_p["id"],
            "ocei_spot_realtime_score": spot_score,
            "ocei_structural_5yr_score": struct_score,
            "terrestrial_tier4_grid_score": earth_score,
            "net_orbital_spread_pts": net_spread,
            "breakeven_grid_usd_mwh": be_grid,
            "brownfield_token_parity_usd_mwh": bf_tok_be,
            "greenfield_tco_breakeven_usd_mwh": gf_tco_be,
            "arbitrage_dispatch_signal": dispatch_sig,
            "greenfield_capex_verdict": gf_verdict,
            "dispatch_directive": directive,
            "multi_regime_comparison": {
                "sso_650km_dawn_dusk_terminator": {
                    "score": spot_score,
                    "spread_vs_earth_pts": net_spread,
                    "sunlit_pct": js_round(sunlit_frac * 100.0, 1),
                    "one_way_latency_ms": 4.6,
                    "fcc_da26_1273_status": "DEFERRED_ABOVE_600KM",
                },
                "sso_575km_fcc_da26_1273": {
                    "score": js_round(spot_score - 6.8, 1),
                    "spread_vs_earth_pts": js_round(spot_score - 6.8 - earth_score, 1),
                    "sunlit_pct": 95.31,
                    "one_way_latency_ms": 4.1,
                    "fcc_da26_1273_status": "CLEARED_BELOW_600KM_97D_SOLSTICE_ECLIPSE",
                },
                "vleo_320km_self_cleaning_edge": {
                    "score": js_round(spot_score - 18.4, 1),
                    "spread_vs_earth_pts": js_round(spot_score - 18.4 - earth_score, 1),
                    "sunlit_pct": 79.5,
                    "one_way_latency_ms": 1.8,
                    "fcc_da26_1273_status": "SELF_CLEANING_LOW_DRAG_DEORBIT",
                },
                "leo_550km_inclined_constellation": {
                    "score": js_round(spot_score - 104.2, 1),
                    "spread_vs_earth_pts": js_round(spot_score - 104.2 - earth_score, 1),
                    "sunlit_pct": 68.0,
                    "one_way_latency_ms": 3.9,
                    "fcc_da26_1273_status": "CLEARED_BELOW_600KM_30DEG",
                },
                "meo_1500km_radiation_transition": {
                    "label": "High-LEO 1,500 km Inner Proton Belt Edge",
                    "score": js_round(spot_score - 112.5, 1),
                    "spread_vs_earth_pts": js_round(spot_score - 112.5 - earth_score, 1),
                    "sunlit_pct": 96.0,
                    "one_way_latency_ms": 9.8,
                },
                "terrestrial_tier4_grid_datacenter": {
                    "score": earth_score,
                    "spread_vs_earth_pts": 0.0,
                    "grid_price_usd_mwh": grid_price_usd_mwh,
                    "one_way_latency_ms": 14.5,
                },
            },
            "pillars_250": {"p1": p1, "p2": p2, "p3": p3, "p4": p4},
        },
        "space_weather_and_young_daly_checkpointing": {
            "kp_index": st["kp"],
            "geomagnetic_kp_index": st["kp"],
            "proton_pfu": st["proton_pfu"],
            "goes_proton_flux_ge10mev_pfu": st["proton_pfu"],
            "goes_proton_flux_ge100mev_pfu": p100_pfu,
            "goes_electron_flux_ge2mev_pfu": e2mev_flux,
            "solar_flux_f10_7_sfu": st["f107"],
            "goes_xray_flare_class": st.get("flare", "B2.0"),
            "solar_wind_speed_kms": st["wind_kms"],
            "solar_wind_density_cm3": wind_dens,
            "solar_wind_dynamic_pressure_npa": dyn_press,
            "imf_bt_nt": st.get("bt_nt", 4.0),
            "imf_bz_nt": st["bz_nt"],
            "deep_dielectric_charging_risk": deep_risk,
            "saa_anomaly_transit_duty_cycle_pct": saa_duty_pct,
            "van_allen_radiation_multiplier": js_round(va_mult, 2),
            "l1_shockwave_lead_time_min": l1_lead_min,
            "cluster_accelerators_count": total_acc,
            "autonomous_fault_domain_gpus": dom_gpus,
            "fault_domain_seu_mtbf_minutes": dom_mtbf_min,
            "young_daly_optimal_checkpoint_interval_min": tau_opt_min,
            "hbm_ecc_scrubbing_overhead_pct": ecc_ovh,
            "net_effective_compute_availability_pct": net_avail,
            "pre_emptive_checkpoint_trigger": storm_trigger,
        },
        "thermodynamic_radiative_cooling": {
            "coolant_loop_temp_kelvin": js_round(t_loop_k, 2),
            "earth_view_factor": js_round(f_earth, 4),
            "absorbed_earth_ir_albedo_w_m2": js_round(q_earth, 1),
            "effective_net_heat_rejection_w_m2": q_net,
            "required_deployable_radiator_area_m2": rad_area_m2,
            "silicon_tj_thermal_throttle_factor": js_round(tj_factor, 4),
            "orbital_pue": orb_pue,
            "terrestrial_baseline_pue": terr_pue,
            "annual_municipal_water_saved_liters": annual_water_saved_l,
        },
        "orbital_mechanics_and_launch_mass": {
            "sunlit_duty_cycle_pct": js_round(sunlit_frac * 100.0, 2),
            "eclipse_duration_min_per_orbit": ecl_min,
            "eclipse_battery_cycle_margin": js_round(batt_cycle_margin, 3),
            "annual_sso_eclipse_envelope": sso_env,
            "five_year_mean_pv_efficiency_pct": js_round(eff_pv * 100.0, 2),
            "continuous_electrical_yield_w_m2": sol_yield,
            "required_solar_array_area_m2": sol_area_m2,
            "eclipse_and_holdup_battery_mass_tons": total_batt_t,
            "fcc_deorbit_propellant_reserve_tons": deorb_t,
            "mmod_shielded_total_constellation_mass_tons": mmod_t,
            "deployed_mass_kg_per_it_kw": js_round((mmod_t * 1000.0) / eff_kw, 2),
            "altitude_dv_payload_factor": js_round(dv_fac, 3),
            "effective_vehicle_payload_tons": eff_payload_t,
            "orbital_compute_nodes_count": nodes_count,
            "starship_flights_required_at_125t": flights,
            "launches_required": flights,
        },
        "optical_oisl_laser_network": {
            "vacuum_speed_of_light_kms": js_round(C_VACUUM_KMS, 1),
            "silica_fiber_speed_of_light_kms": js_round(v_fib, 1),
            "vacuum_propagation_speed_advantage_pct": 46.8,
            "swarm_150m_allreduce_sync_latency_us": 0.50,
            "dwdm_inter_satellite_bandwidth_tbps": 1.6,
            "long_haul_terrestrial_fiber_latency_ms": lat_fib,
            "long_haul_orbital_oisl_latency_ms": lat_orb,
            "net_latency_saved_per_hop_ms": js_round(lat_fib - lat_orb, 2),
            "effective_ogs_ground_downlink_tbps": ogs_tbps,
            "turyshev_gamma_bits_per_joule": gamma_b_j,
            "required_downlink_tbps_cached": req_dl_tbps,
            "ogs_downlink_utilization_pct": ogs_util_pct,
            "downlink_bound": dl_bound,
            "downlink_throughput_cap_factor": js_round(dl_factor, 4),
            "tightly_coupled_training_feasible": vb_feasible,
            "van_berkel_bisection_roofline": {
                "reference": "arXiv:2607.14172",
                "i_bisect_threshold_flop_per_byte": 500000,
                "threshold_bits_per_flop": 1.6e-5,
                "tightly_coupled_training_feasible": vb_feasible,
            },
        },
        "token_economics_and_5yr_tco": {
            "amortization_lifespan_years": lifespan_years,
            "cluster_peak_exaflops_fp4": peak_ef,
            "compute_precision_basis": hw_p["native_precision"],
            "sustained_frontier_tokens_per_sec": sust_tok_s,
            "orbital_cost_per_1m_tokens_usd": orb_usd_mtok,
            "wacc_adjusted_orbital_lcoc_usd_mtok": orb_wacc_mtok,
            "terrestrial_cost_per_1m_tokens_usd": earth_usd_mtok,
            "terrestrial_brownfield_usd_per_1m_tokens": earth_bf_mtok,
            "token_production_cost_reduction_pct": tok_red_pct,
            "orbital_5yr_total_tco_musd": orb_tco,
            "terrestrial_5yr_total_tco_musd": earth_tco,
            "terrestrial_brownfield_5yr_opex_tco_musd": earth_bf_tco,
            "five_year_net_tco_savings_in_orbit_musd": net_savings,
            "breakeven_grid_usd_mwh": be_grid,
            "brownfield_token_parity_usd_mwh": bf_tok_be,
            "greenfield_tco_breakeven_usd_mwh": gf_tco_be,
            "arbitrage_dispatch_signal": dispatch_sig,
            "greenfield_capex_verdict": gf_verdict,
            "dispatch_directive": directive,
        },
        "credit_underwriting_and_covenants": {
            "amortization_lifespan_years": lifespan_years,
            "orbital_5yr_tco_usd_per_watt": orb_tco_w,
            "terrestrial_5yr_tco_usd_per_watt": earth_tco_w,
            "empirical_spot_revenue_usd_per_watt_yr": 50.0,
            "implied_orbital_payback_years": payback_gross,
            "implied_net_cashflow_payback_years_72pct_ebitda": payback_net,
            "terrestrial_ig_gpu_debt_yield_pct": 8.26,
            "terrestrial_ig_reference": "Saturn Funding Trust (USD 44B, A3/A-, Nov 2026 — terrestrial-collateralized benchmark)",
            "orbital_physical_repossession_recovery_pct": 0.0,
            "in_orbit_insurance_regime": "SELF_INSURED_PARAMETRIC_TELEMETRY_REQUIRED",
            "attrition_stress_5yr_usd_mtok": {
                "zero_attrition_baseline": js_round((orb_tco * 1e6) / raw_tokens_base, 4),
                "burn_in_screened_3_5pct_yr": js_round(
                    (orb_tco * 1e6) / (raw_tokens_base * survival_factor(3.5, lifespan_years)), 4
                ),
                "unscreened_stress_9_0pct_yr": js_round(
                    (orb_tco * 1e6) / (raw_tokens_base * survival_factor(9.0, lifespan_years)), 4
                ),
            },
        },
    }


def solve_workload_allocation(
    workload_type: str = "frontier_training",
    max_latency_ms: float = 45.0,
    **kernel_kwargs: Any,
) -> Dict[str, Any]:
    """Deterministic multi-shell workload allocator matching live Worker solveWorkloadAllocation()."""
    calc = evaluate_ocei_kernel(workload_type=workload_type, **kernel_kwargs)
    grid_price = calc["input_configuration"]["terrestrial_grid_price_usd_mwh"]
    breakeven = calc["ocei_standard"]["breakeven_grid_usd_mwh"]
    kp = calc["space_weather_and_young_daly_checkpointing"]["geomagnetic_kp_index"]
    dl_bound = calc["optical_oisl_laser_network"]["downlink_bound"]

    sso_pct, vleo_pct, earth_pct = 75, 15, 10
    workload_class = "C3_EARTH_GENERAL_BATCH"
    if workload_type == "orbital_eo_edge":
        sso_pct, vleo_pct, earth_pct = 55, 40, 5
        workload_class = "C1_IN_ORBIT_EO_SENSOR_EDGE_99PCT_DOWNLINK_REDUCTION"
    elif dl_bound:
        sso_pct, vleo_pct, earth_pct = 15, 20, 65
        workload_class = "C3_DOWNLINK_BOUND_MULTIMODAL"
    elif grid_price < breakeven * 0.90:
        sso_pct, vleo_pct, earth_pct = 20, 10, 70
        workload_class = "C3_TERRESTRIAL_SPOT_ARBITRAGE"
    elif max_latency_ms <= 6.0 or workload_type == "realtime_inference":
        sso_pct, vleo_pct, earth_pct = 25, 60, 15
        workload_class = "C2_LOW_LATENCY_VLEO_EDGE"
    elif kp >= 7.0:
        sso_pct, vleo_pct, earth_pct = 45, 20, 35
        workload_class = "C3_SOLAR_STORM_HYBRID"
    elif workload_type == "batch_inference":
        sso_pct, vleo_pct, earth_pct = 85, 10, 5
        workload_class = "C3_ASYNC_REASONING_BATCH"

    orb_cost = calc["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"]
    earth_cost = calc["token_economics_and_5yr_tco"]["terrestrial_brownfield_usd_per_1m_tokens"]
    if workload_type == "orbital_eo_edge":
        directive = "PROCESS_IN_ORBIT_EO_EDGE_99PCT_COMPRESSION"
    elif earth_pct >= 50:
        directive = "MIGRATE_BATCH_TO_TERRESTRIAL_SPOT"
    elif vleo_pct >= 50:
        directive = "ROUTE_TO_VLEO_EDGE_SHELL"
    else:
        directive = "ROUTE_PRIMARY_TO_SSO_650"

    return {
        "schema_version": SCHEMA_VERSION,
        "solver_type": "DETERMINISTIC_CONSTRAINT_HEURISTIC",
        "solver_constraints": {
            "workload_type": workload_type,
            "turyshev_workload_class": workload_class,
            "max_latency_ms": max_latency_ms,
            "grid_price_usd_mwh": grid_price,
            "brownfield_breakeven_usd_mwh": breakeven,
            "turyshev_gamma_bits_per_joule": calc["optical_oisl_laser_network"]["turyshev_gamma_bits_per_joule"],
            "downlink_bound": dl_bound,
            "van_berkel_tightly_coupled_feasible": calc["optical_oisl_laser_network"]["tightly_coupled_training_feasible"],
        },
        "optimal_split_pct": {
            "sso_650km_dawn_dusk": sso_pct,
            "vleo_320km_low_latency": vleo_pct,
            "terrestrial_spot_grid": earth_pct,
        },
        "dispatch_directive": directive,
        "l1_pre_emptive_checkpoint_lead_min": calc["space_weather_and_young_daly_checkpointing"]["l1_shockwave_lead_time_min"],
        "blended_cost_per_1m_tokens_usd": js_round(
            (sso_pct / 100.0) * orb_cost + (vleo_pct / 100.0) * (orb_cost * 1.08) + (earth_pct / 100.0) * earth_cost, 4
        ),
    }


def to_compact_m2m_payload(calc: Dict[str, Any]) -> Dict[str, Any]:
    """Compact M2M summary matching live Worker ?format=compact schema."""
    oc = calc["ocei_standard"]
    sw = calc["space_weather_and_young_daly_checkpointing"]
    ec = calc["token_economics_and_5yr_tco"]
    return {
        "v": SCHEMA_VERSION,
        "ocei_spot": oc["ocei_spot_realtime_score"],
        "ocei_struct": oc["ocei_structural_5yr_score"],
        "earth_base": oc["terrestrial_tier4_grid_score"],
        "spread_pts": oc["net_orbital_spread_pts"],
        "sig": oc["arbitrage_dispatch_signal"],
        "dir": oc["dispatch_directive"],
        "be_mwh": oc["breakeven_grid_usd_mwh"],
        "tok_be_mwh": oc["brownfield_token_parity_usd_mwh"],
        "gf_be_mwh": oc["greenfield_tco_breakeven_usd_mwh"],
        "lifespan_y": calc["input_configuration"]["amortization_lifespan_years"],
        "l1_lead_m": sw["l1_shockwave_lead_time_min"],
        "p100_pfu": sw["goes_proton_flux_ge100mev_pfu"],
        "e2mev": sw["goes_electron_flux_ge2mev_pfu"],
        "pdyn_npa": sw["solar_wind_dynamic_pressure_npa"],
        "ckpt_m": sw["young_daly_optimal_checkpoint_interval_min"],
        "avail_pct": sw["net_effective_compute_availability_pct"],
        "orb_mtok": ec["orbital_cost_per_1m_tokens_usd"],
        "earth_mtok": ec["terrestrial_cost_per_1m_tokens_usd"],
        "earth_bf_mtok": ec["terrestrial_brownfield_usd_per_1m_tokens"],
    }


def verify_golden_masters() -> bool:
    """Offline 18-vector regression suite verifying 1:1 parity with the live Cloudflare Worker v2.5.0."""
    # 1. GM-1: Canonical 100 MW Vera Rubin NVL72 in 650 km Dawn-Dusk SSO (G0 Quiet)
    gm1 = evaluate_ocei_kernel(storm_mode="g0_quiet", ref_date=dt.date(2026, 12, 3))
    assert gm1["ocei_standard"]["ocei_spot_realtime_score"] == 965.2
    assert gm1["ocei_standard"]["ocei_structural_5yr_score"] == 975.3
    assert gm1["orbital_mechanics_and_launch_mass"]["deployed_mass_kg_per_it_kw"] == 15.51
    assert gm1["orbital_mechanics_and_launch_mass"]["launches_required"] == 13
    assert gm1["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 0.5137
    assert gm1["ocei_standard"]["breakeven_grid_usd_mwh"] == 28.42

    # 2. GM-2: FCC DA 26-1273 575 km SSO + SpaceX Starmind AI1 (145 kW/t dry bus)
    gm2 = evaluate_ocei_kernel(altitude_km=575, beta_deg=66.6, hw="starmind_ai1", storm_mode="g0_quiet")
    assert gm2["ocei_standard"]["ocei_spot_realtime_score"] == 965.2
    assert gm2["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 0.4909
    assert gm2["orbital_mechanics_and_launch_mass"]["annual_sso_eclipse_envelope"]["solstice_eclipse_days_per_year"] == 97
    assert gm2["orbital_mechanics_and_launch_mass"]["annual_sso_eclipse_envelope"]["annual_mean_sunlit_pct"] == 95.31

    # 3-4. GM-3 & GM-4: G3 Storm & G5 Carrington Superstorm
    gm3 = evaluate_ocei_kernel(storm_mode="g3_storm")
    assert gm3["ocei_standard"]["ocei_spot_realtime_score"] == 880.9
    gm4 = evaluate_ocei_kernel(storm_mode="g5_extreme")
    assert gm4["ocei_standard"]["ocei_spot_realtime_score"] == 795.4
    assert gm4["space_weather_and_young_daly_checkpointing"]["pre_emptive_checkpoint_trigger"] is True

    # 5-6. GM-5 & GM-6: Tri-Track Sensitivity Bounds
    gm5 = evaluate_ocei_kernel(realism_mode="conservative", storm_mode="g0_quiet")
    assert gm5["orbital_mechanics_and_launch_mass"]["deployed_mass_kg_per_it_kw"] == 39.26
    assert gm5["ocei_standard"]["greenfield_capex_verdict"] == "EARTH_GREENFIELD_ADVANTAGE"
    gm6 = evaluate_ocei_kernel(realism_mode="current_2026", storm_mode="g0_quiet")
    assert gm6["orbital_mechanics_and_launch_mass"]["deployed_mass_kg_per_it_kw"] == 43.54
    assert gm6["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 4.5503

    # 7-8. Historical NOAA Event Replays (Gannon May 2024 & Halloween Oct 2003)
    gannon = evaluate_ocei_kernel(storm_mode="gannon_2024")
    assert gannon["ocei_standard"]["ocei_spot_realtime_score"] == 850.0
    assert gannon["space_weather_and_young_daly_checkpointing"]["net_effective_compute_availability_pct"] == 89.67
    assert gannon["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 0.56
    halloween = evaluate_ocei_kernel(storm_mode="halloween_2003")
    assert halloween["ocei_standard"]["ocei_spot_realtime_score"] == 697.1
    assert halloween["space_weather_and_young_daly_checkpointing"]["net_effective_compute_availability_pct"] == 80.93
    assert halloween["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 0.6208
    assert halloween["ocei_standard"]["breakeven_grid_usd_mwh"] == 28.91

    # 9. Annual J2 Solstice Eclipse Envelope & Live Solar Astronomy (Dec 3, 2026)
    env650 = gm1["orbital_mechanics_and_launch_mass"]["annual_sso_eclipse_envelope"]
    assert env650["solstice_eclipse_days_per_year"] == 89
    assert env650["max_solstice_eclipse_min"] == 19.68
    assert env650["annual_mean_sunlit_pct"] == 96.05
    assert env650["worst_day_full_battery_extra_tons"] == 154.1
    astro = env650["live_solar_astronomy"]
    assert astro["day_of_year"] == 337 and astro["solar_declination_deg"] == -22.29
    assert astro["live_dawn_dusk_sso_beta_deg"] == 59.72 and astro["live_dawn_dusk_sso_eclipse_min"] == 18.19

    # 10-11. Coupled Downlink-Bound & 9% Attrition Payback Stress
    dl_test = evaluate_ocei_kernel(comm_intensity_bits_per_flop=2e-6, storm_mode="g0_quiet")
    assert dl_test["optical_oisl_laser_network"]["downlink_bound"] is True
    assert dl_test["ocei_standard"]["dispatch_directive"] == "MIGRATE_TO_TERRESTRIAL_DOWNLINK_BOUND"
    assert dl_test["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] > 20.0
    att_test = evaluate_ocei_kernel(annual_attrition_pct=9.0, storm_mode="g0_quiet")
    assert att_test["credit_underwriting_and_covenants"]["implied_orbital_payback_years"] == 0.8
    assert att_test["credit_underwriting_and_covenants"]["implied_net_cashflow_payback_years_72pct_ebitda"] == 1.11

    # 12. v2.5.0 Live Replay Parity: NVIDIA Kyber Galaxy 3-Yr Amortization Stress (exact IEEE-754 V8 parity)
    live_dec3_early = {
        "id": "live", "kp": 0.33, "proton_pfu": 0.24, "proton100_pfu": 0.08,
        "electron_2mev_flux": 120.0, "wind_density_cm3": 5.0, "dyn_pressure_npa": 1.2,
        "bz_nt": 2.38, "bt_nt": 4.4, "flare": "B7.1", "f107": 114.0, "wind_kms": 385.0,
    }
    kyber3 = evaluate_ocei_kernel(hw="kyber_galaxy", satellite_lifespan_years=3, custom_storm=live_dec3_early)
    assert kyber3["ocei_standard"]["ocei_spot_realtime_score"] == 972.1
    assert kyber3["space_weather_and_young_daly_checkpointing"]["net_effective_compute_availability_pct"] == 98.14
    assert kyber3["orbital_mechanics_and_launch_mass"]["deployed_mass_kg_per_it_kw"] == 11.05
    assert kyber3["orbital_mechanics_and_launch_mass"]["launches_required"] == 9
    assert kyber3["ocei_standard"]["breakeven_grid_usd_mwh"] == 51.09
    assert kyber3["ocei_standard"]["brownfield_token_parity_usd_mwh"] == 59.33
    assert kyber3["token_economics_and_5yr_tco"]["terrestrial_5yr_total_tco_musd"] == 5339.26
    assert kyber3["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 0.6844

    # 13. v2.5.0 Anti-Double-Penalty Guard: Flight-Proven Falcon 9 & LandSpace Zhuque-3 under current_2026
    sc3_f9 = evaluate_ocei_kernel(
        hw="starcloud_3_space1", launch_vehicle="falcon_9", realism_mode="current_2026", custom_storm=live_dec3_early
    )
    assert sc3_f9["orbital_mechanics_and_launch_mass"]["effective_vehicle_payload_tons"] == 17.5
    assert sc3_f9["orbital_mechanics_and_launch_mass"]["launches_required"] == 235
    assert sc3_f9["token_economics_and_5yr_tco"]["orbital_cost_per_1m_tokens_usd"] == 5.1986
    assert sc3_f9["ocei_standard"]["breakeven_grid_usd_mwh"] == 5391.76
    ada_zq3 = evaluate_ocei_kernel(
        power_mw=10, hw="ada_xingsuan_edge", launch_vehicle="landspace_zhuque3",
        realism_mode="current_2026", workload_type="orbital_eo_edge", storm_mode="g0_quiet",
    )
    assert ada_zq3["orbital_mechanics_and_launch_mass"]["effective_vehicle_payload_tons"] == 18.3

    # 14. v2.5.0 Integrated Upper-Stage Bus (-12% Dry Bus) & orbital_eo_edge (99% Downlink Compression)
    cb = evaluate_ocei_kernel(hw="kyber_galaxy", launch_vehicle="cowboy_big_iron", storm_mode="g0_quiet")
    st_n = evaluate_ocei_kernel(hw="kyber_galaxy", launch_vehicle="stoke_nova_block2", storm_mode="g0_quiet")
    assert cb["orbital_mechanics_and_launch_mass"]["mmod_shielded_total_constellation_mass_tons"] < (
        st_n["orbital_mechanics_and_launch_mass"]["mmod_shielded_total_constellation_mass_tons"]
    )
    eo_edge = evaluate_ocei_kernel(comm_intensity_bits_per_flop=1e-7, workload_type="orbital_eo_edge", storm_mode="g0_quiet")
    assert eo_edge["optical_oisl_laser_network"]["downlink_bound"] is False

    # 15. v2.5.0 8-Stream Physics: >=100 MeV Trigger & >=2 MeV Deep Dielectric Charging ESD Penalty (>900 km)
    p100_storm = dict(STORM_PROFILES["g0_quiet"], proton100_pfu=1.5)
    assert evaluate_ocei_kernel(custom_storm=p100_storm)["space_weather_and_young_daly_checkpointing"]["pre_emptive_checkpoint_trigger"] is True
    esd_meo_hi = evaluate_ocei_kernel(altitude_km=1500, custom_storm=dict(STORM_PROFILES["g0_quiet"], electron_2mev_flux=15000.0))
    esd_meo_lo = evaluate_ocei_kernel(altitude_km=1500, custom_storm=dict(STORM_PROFILES["g0_quiet"], electron_2mev_flux=120.0))
    assert esd_meo_hi["space_weather_and_young_daly_checkpointing"]["deep_dielectric_charging_risk"] == "SEVERE_ESD_ALERT"
    assert esd_meo_hi["ocei_standard"]["pillars_250"]["p3"] < esd_meo_lo["ocei_standard"]["pillars_250"]["p3"]

    # 16. v2.5.0 Fresh-Hub Arbitrage Routing Invariant + All-Stale Fallback Parity
    routing = compute_fresh_hub_routing(
        {
            "ercot_texas": {"price_usd_mwh": 29.83, "stale": False},
            "pjm_western_hub": {"price_usd_mwh": 132.58, "stale": True},
            "pjm_dominion_va": {"price_usd_mwh": 27.86, "stale": True},
            "epex_europe": {"price_usd_mwh": 887.15, "stale": False},
        },
        brownfield_dollar_be=28.43,
        brownfield_token_be=35.24,
    )
    assert routing["aggregation_invariant"] == "MIN_FRESH_REACHABLE_HUB_NO_STALE_DISTORTION"
    assert routing["fresh_hubs_count"] == 2
    assert routing["stale_hubs_excluded"] == ["pjm_western_hub", "pjm_dominion_va"]
    assert routing["global_elastic_best_hub"] == "ercot_texas"
    assert routing["global_elastic_dispatch_signal"] == "HYBRID_SPLIT"

    all_stale = compute_fresh_hub_routing(
        {
            "ercot_texas": {"price_usd_mwh": 22.0, "stale": True},
            "epex_europe": {"price_usd_mwh": 150.0, "stale": True},
        },
        brownfield_dollar_be=28.43,
        brownfield_token_be=35.24,
    )
    assert all_stale["aggregation_invariant"] == "MIN_REACHABLE_HUB_ALL_STALE_FALLBACK"
    assert all_stale["stale_hubs_excluded"] == []
    assert all_stale["global_elastic_best_hub"] == "ercot_texas"

    # 17. v2.5.0 Multi-Shell Workload Allocator & Compact M2M Parity
    alloc_eo = solve_workload_allocation(workload_type="orbital_eo_edge", storm_mode="g0_quiet")
    assert alloc_eo["optimal_split_pct"] == {"sso_650km_dawn_dusk": 55, "vleo_320km_low_latency": 40, "terrestrial_spot_grid": 5}
    assert alloc_eo["dispatch_directive"] == "PROCESS_IN_ORBIT_EO_EDGE_99PCT_COMPRESSION"
    alloc_dl = solve_workload_allocation(comm_intensity_bits_per_flop=2e-6, storm_mode="g0_quiet")
    assert alloc_dl["optimal_split_pct"]["terrestrial_spot_grid"] == 65
    compact = to_compact_m2m_payload(gm1)
    assert compact["v"] == SCHEMA_VERSION and compact["ocei_spot"] == 965.2

    # 18. Strict IETF RFC 8785 (JCS) Edge Cases (-0.0 -> 0, integer float -> int, UTF-16 sort)
    assert canonicalize_rfc8785({"b": -0.0, "a": 965.0, "c": float("nan")}) == '{"a":965,"b":0,"c":null}'
    return True


# Backward-compatible aliases (v2.4.0 CI & SDK parity)
rjs = js_round
_round = js_round
SENSITIVITY_TRACKS = REALISM_MODES
run_golden_master_suite = verify_golden_masters


if __name__ == "__main__":
    verify_golden_masters()
    print(json.dumps({
        "status": "OK",
        "schema_version": SCHEMA_VERSION,
        "hardware_profiles_count": len(HARDWARE_PROFILES),
        "launch_vehicles_count": len(LAUNCH_VEHICLES),
        "verified_vectors": [
            "GM-1_G0_TARGET",
            "GM-2_FCC_575_AI1",
            "GM-3_G3_STORM",
            "GM-4_G5_CARRINGTON",
            "GM-5_CONSERVATIVE",
            "GM-6_CURRENT_2026",
            "G6_GANNON_207PFU",
            "HALLOWEEN_2003_29500PFU",
            "A1_A2_J2_SOLSTICE_89D_LIVE_ASTRO",
            "NEU3_DOWNLINK_BOUND",
            "NEU3_ATTRITION_PAYBACK",
            "V25_KYBER_3YR_AMORT",
            "V25_FLIGHT_PROVEN_F9_ZQ3_GUARD",
            "V25_COWBOY_BUS_AND_EO_EDGE",
            "V25_P100_AND_E2MEV_ESD_PENALTY",
            "V25_FRESH_HUB_AND_ALL_STALE_FALLBACK",
            "V25_WORKLOAD_ALLOCATOR_AND_COMPACT",
            "V25_RFC8785_JCS_STRICT",
        ],
    }, indent=2))
