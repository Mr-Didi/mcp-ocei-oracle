---
name: ocei-live-arbitrage
description: Execute real-time orbital vs. terrestrial AI workload routing using 6 live NOAA SOLAR-1/GOES space-weather streams, empirical Cloudflare D1 60m TWAP history, and 4 live wholesale spot electricity nodes (ERCOT Texas, PJM Western Hub, PJM Dominion VA, EPEX Europe + live ECB FX) via the zero-auth RFC-8785 ES256 attested OrbitCompute.ai OCEI v2.4 MCP oracle. Use when routing AI batch or inference workloads, comparing live spot grids against orbital breakeven, or checking L1 storm checkpoint triggers. Do NOT use for multi-year hardware/launch CapEx underwriting (use ocei-multi-stack-diligence) or adversarial sensitivity audits (use ocei-physics-audit).
license: CC-BY-4.0
compatibility: Requires Streamable HTTP MCP access to https://orbitcompute.ai/mcp (zero-auth).
metadata:
  version: "2.4.0"
  homepage: "https://orbitcompute.ai"
  mcp_endpoint: "https://orbitcompute.ai/mcp"
  a2a_endpoint: "https://orbitcompute.ai/a2a"
  prometheus_endpoint: "https://orbitcompute.ai/metrics"
  jwks_uri: "https://orbitcompute.ai/.well-known/jwks.json"
  pinned_jwks_kid: "ocei-es256-global-v2.3"
  concept_doi: "10.5281/zenodo.24181719"
---

# OCEI™ v2.4 Live Arbitrage & Multi-Shell Routing Skill

Use this skill whenever an autonomous agent, SkyPilot broker, or Kubernetes/KEDA scheduler must decide in real time whether to route AI training, batch reasoning, or low-latency inference to `650 km Dawn-Dusk SSO`, `575 km FCC DA 26-1273 SSO`, `320 km Self-Cleaning VLEO`, or terrestrial spot electricity hubs.

## Primary MCP Tools (`POST https://orbitcompute.ai/mcp`)

1. **`get_ocei_history_and_live_grids`** (`hours=24`, `limit=6`) — Fetches Cloudflare D1 empirical snapshots, true 60m settlement TWAP (`D1_EMPIRICAL_60M`, `4/4` expected 15m cadence), observed availability window, live 6-stream NOAA SOLAR-1 status (`space_weather_live`), and all 4 live wholesale spot grids (`ercot_texas`, `pjm_virginia` Western Hub 51288, `pjm_dominion_va` Dominion Hub 35010337, `epex_europe` + live ECB FX).
2. **`compute_arbitrage_dispatch`** — Fast binary/hybrid dispatch decision comparing a custom `grid_price_usd_mwh` or live hub (`grid_hub`: `ercot`, `pjm`, `pjm_dom`, `epex`) against dynamic Brownfield equal-dollar breakeven (`~$28.43/MWh`) and availability-adjusted `$/MTok` parity (`~$36–$43/MWh`), plus Greenfield TCO parity.
3. **`solve_optimal_workload_allocation`** — Returns exact percentage splits across `sso_650km_dawn_dusk`, `vleo_320km_low_latency`, and `terrestrial_spot_grid` based on `workload_type`, `max_latency_ms` (`<=6 ms` favors VLEO), `comm_intensity_bits_per_flop` (Turyshev Gamma + van Berkel roofline), and space weather.

## Failover, Min-Hub Invariant & Safety Rules
- **Min-Hub Arbitrage Invariant:** Read `regional_routing_summary`. Never average disjoint electricity markets; route globally elastic batch jobs to `global_elastic_best_hub` when below `brownfield_dollar_breakeven_usd_mwh`, and report per-region verdicts (`TERRESTRIAL_SPOT_ARBITRAGE`, `HYBRID_SPLIT`, `ORBIT_PRIMARY`). Always flag any hub where `stale == true` along with `age_minutes` and `ingest_age_minutes`.
- **Dual Cost Basis:** Compare marginal dispatch against `terrestrial_brownfield_usd_per_1m_tokens` (sunk Earth civil CapEx) while reporting `terrestrial_cost_per_1m_tokens_usd` separately for Greenfield comparisons.
- **Predictive L1 Storm Protection:** Check `space_weather_live` (`status`, `live_streams_count`, `l1_lead_min`). Trigger pre-emptive state checkpoints and hybrid failover whenever `pre_emptive_checkpoint_trigger == true` (`Kp >= 5.0`, `Bz <= -8.0 nT`, or GOES `>=10 MeV` protons `>=10 pfu`).
- **Pinned Zero-Trust Verification:** Always output `observation_utc`, `attestation.key_id` (must strictly equal `ocei-es256-global-v2.3`; reject revoked `v2.2`), `attestation.state_hash_sha256`, and `jwks_uri`. Never claim signature verification succeeded unless executed locally with pinned key `ocei-es256-global-v2.3`.
