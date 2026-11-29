---
name: ocei-multi-stack-diligence
description: Institutional first-principles due diligence, 5-year TCO, gross and net $/W payback, hardware attrition stress (3.5%/9.0%), Turyshev Gamma downlink screening, van Berkel bisection roofline, and credit covenant underwriting across divergent orbital compute stacks (Vera Rubin NVL72, SpaceX Starmind AI1, Google Trillium TPU v6e, Blackwell GB200, Terafab 370K; Starship V3/V4, New Glenn 9x4) using OCEI v2.4. Use for CFO capital allocation, debt underwriting, and multi-vendor stack benchmarking. Do NOT use for routine live spot electricity routing (use ocei-live-arbitrage).
license: CC-BY-4.0
compatibility: Requires Streamable HTTP MCP access to https://orbitcompute.ai/mcp (zero-auth).
metadata:
  version: "2.4.0"
  homepage: "https://orbitcompute.ai/dossier"
  mcp_endpoint: "https://orbitcompute.ai/mcp"
  governance_uri: "https://orbitcompute.ai/governance"
  jwks_uri: "https://orbitcompute.ai/.well-known/jwks.json"
  pinned_jwks_kid: "ocei-es256-global-v2.3"
  concept_doi: "10.5281/zenodo.24181719"
---

# OCEI™ v2.4 Multi-Stack Engineering & Credit Diligence Skill

Use this skill for CFO capital allocation, infrastructure debt underwriting, parametric space-weather reinsurance modeling, and vendor-neutral architectural benchmarking across orbital AI constellations.

## Primary MCP Tool (`POST https://orbitcompute.ai/mcp`)

- **`evaluate_orbital_compute_regime`** — Executes the full 4-pillar OCEI v2.4 physics and capital model (`AM0 Solar + β-Eclipse`, `Stefan-Boltzmann T^4 + Earth IR/Albedo`, `25-MW Young-Daly SEU + Van Allen Belts`, `Vacuum OISL + OGS + Turyshev Gamma + van Berkel Roofline`) across:
  - **Silicon Stacks (`hw`):** `rubin_nvl72` (227–250 kW, FP4 sparse), `starmind_ai1` (175 kW avg / 250 kW peak, 75 kW/t, 160 m² radiator), `trillium_tpu_v6e` (125 kW, manufacturer-exact 918 TFLOPS BF16 / 1,836 TOPS INT8, no native FP4), `blackwell_b200` (120 kW, FP4 sparse), `terafab_370k` (250 kW, 95°C knee).
  - **Launch Elasticity (`launch_vehicle`):** `starship_v3` (125t @ $25M), `starship_v4` (200t @ $10M), `new_glenn_9x4` (70t @ $35M).
  - **Cost/Mass Sensitivity Tracks (`realism_mode`):** `target` (Canonical Reusable-Scale `~15.5 kg/kW` MMOD), `conservative` (Legacy Aerospace / Turyshev envelope `~39 kg/kW`, 100t V3 @ $40M, +25% EOL radiator margin), `current_2026` (Pre-Starship 2026 F9-class floor `~43.5 kg/kW`).
  - **Skeptic & Credit Stressors:** `earth_capex_factor` (`0.6` vertically integrated self-build vs. `1.0` Tier-IV), `annual_attrition_pct` (`3.5` burn-in screened / `9.0` unscreened stress), `comm_intensity_bits_per_flop` (Turyshev `bit/J` & van Berkel `<= 1.6e-5 bits/FLOP` check), and `storm_mode` (`live`, `g0_quiet`, `g3_storm`, `g5_extreme`).

## Key Underwriting Outputs & Disclosures
- Always disclose `input_configuration.hardware_native_precision` when comparing GPU FP4 sparse stacks against TPU INT8/BF16 stacks.
- `deployed_mass_kg_per_it_kw` (`15.51 kg/kW` canonical reference) & `mmod_shielded_total_constellation_mass_tons`
- `orbital_5yr_tco_usd_per_watt` (`$33.24/W`) with both `implied_orbital_payback_years` (gross) and `implied_net_cashflow_payback_years_72pct_ebitda` (net cashflow) against `0.0%` physical repossession recovery
- `wacc_adjusted_orbital_lcoc_usd_mtok` (12% orbital WACC vs. 7% terrestrial WACC / `8.26%` Saturn IG terrestrial GPU debt reference) alongside `terrestrial_brownfield_usd_per_1m_tokens`
- `covenant_triggers`: binary `storm_interruption_flag`, `rolling_window_label` (actual observed days), `rolling_30d_availability_pct`, and `cash_trap_breached` (`<90.0%` floor)
- Always report `attestation.key_id` (`ocei-es256-global-v2.3`), `attestation.state_hash_sha256`, and Concept DOI `10.5281/zenodo.24181719`.
