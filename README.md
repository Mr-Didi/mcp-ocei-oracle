# OCEI™ v2.4 — Orbital Compute Efficiency Index & Live Arbitrage Oracle (MCP / A2A / Prometheus)

[![OCEI v2.4 Live Oracle](https://orbitcompute.ai/v1/index/ocei/badge.svg)](https://orbitcompute.ai/ocei)
[![CI Verification](https://github.com/Mr-Didi/mcp-ocei-oracle/actions/workflows/ci-verify.yml/badge.svg)](https://github.com/Mr-Didi/mcp-ocei-oracle/actions/workflows/ci-verify.yml)
[![Zenodo Concept DOI](https://img.shields.io/badge/Zenodo%20Concept%20DOI-10.5281%2Fzenodo.24181719-38bdf8.svg)](https://doi.org/10.5281/zenodo.24181719)
[![Protocol](https://img.shields.io/badge/MCP%202025--06--18%20%7C%20A2A%200.3.0%20%7C%20Prometheus-Zero--Auth-10b981.svg)](https://orbitcompute.ai/v1/openapi.json)
[![mcp-ocei-oracle MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/Mr-Didi/mcp-ocei-oracle/badges/score.svg)](https://glama.ai/mcp/servers/Mr-Didi/mcp-ocei-oracle)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Mr-Didi/mcp-ocei-oracle/blob/main/notebooks/ocei_underwriting_audit.ipynb)
[![1-Click Agent Connect](https://img.shields.io/badge/1--Click%20Connect-Grok%20%7C%20Claude%20%7C%20Codex%20%7C%20OpenClaw%20%7C%20Pi%20%7C%20Hermes-f59e0b.svg)](https://orbitcompute.ai/connect)

Official reference repository, zero-dependency open physics kernel (`ocei_kernel.py`), strict IETF RFC-8785 / pinned ES256 verifier (`ocei_rfc8785.py`), cryptographic audit ledger, Kubernetes/KEDA manifests, Agent Skills, and Python SDK for **[OrbitCompute.ai](https://orbitcompute.ai)** — the vendor-neutral, cryptographically attested (**RFC 8785 + ECDSA P-256**) control plane comparing orbital AI compute shells (`650 km Dawn-Dusk SSO`, `575 km FCC DA 26-1273 SSO`, `320 km Self-Cleaning VLEO`, `550 km LEO`, `1,500 km High-LEO`) against terrestrial utility grids with live `$/MTok` arbitrage.

> **Independence Notice:** Published by Spatial Compute Holdings // OrbitCompute Data Consortium under CC-BY-4.0 / MIT. Strictly independent and unaffiliated with SpaceX, NVIDIA, Google, Blue Origin, or Starcloud.

## What Is New in `v2.4.0`
- **6/6 Live NOAA SOLAR-1 (SWFO-L1) & GOES RTSW Telemetry:** Migrated to real-time `/json/rtsw/` streams (`rtsw_wind_1m.json`, `rtsw_mag_1m.json`) backed by Cloudflare D1 `kv_telemetry_cache` and an automated upstream stagnation detector (`NOMINAL_LIVE_NOAA_SWPC`).
- **4 Live Wholesale Spot Electricity Nodes + Live ECB EUR/USD FX:** Real-time arbitrage across **ERCOT Texas** (`HB_HUBAVG`), **PJM Western Hub** (`51288`), **PJM Dominion Hub** (`35010337` — Northern Virginia / Ashburn), and **EPEX Spot Europe** (`DE-LU` via daily ECB FX) with a strict **min-hub arbitrage invariant** (`regional_routing_summary`) and dual-clock freshness monitoring (`age_minutes` + `ingest_age_minutes`).
- **Zero-Contradiction Dual Breakeven & Cost/Mass Sensitivity Tracks:** Separates Brownfield equal-dollar breakeven (`~$28.43/MWh`) and availability-adjusted `$/MTok` parity (`~$36–$43/MWh`) from Greenfield full-TCO parity (`~-$380/MWh`), while supporting the Canonical Reusable-Scale Reference (`target`, `~15.5 kg/kW` MMOD) alongside opt-in sensitivity bounds (`conservative` legacy aerospace `~39 kg/kW` and `current_2026` pre-Starship floor `~43.5 kg/kW`).
- **Expanded Physics, Regulatory & Hardware Coverage:** Adds **FCC Order `DA 26-1273`** (`<600 km` `575 km SSO` solstice-eclipse edge), **`starmind_ai1`** (`175 kW avg / 250 kW peak`, `75 kW/t`, `160 m²` radiator), manufacturer-exact **`trillium_tpu_v6e`** (`918 TFLOPS BF16 / 1,836 TOPS INT8`, no native FP4), **Van Allen radiation belt** altitude multipliers, **van Berkel 2D-torus bisection roofline** (`arXiv:2607.14172`), direct **NOAA historical storm replays** (`29,500 pfu` Halloween 2003 & `149 pfu` May 2024 Gannon), and gross + net (72% EBITDA) `$/W` payback.
- **Pinned ES256 Cryptography (`K1` / `H5` Hardened):** Sole active key `ocei-es256-global-v2.3` strictly pinned across Edge, Browser, Python SDK, and CI (`ocei_rfc8785.py`). Legacy RFC-7515 example key `ocei-es256-global-v2.2` (bootstrap ledger `seq 1–4`) permanently revoked and removed from `/.well-known/jwks.json` `keys[]`.
- **MCP `2025-06-18` + A2A `v0.3.0` + Agent Discovery:** 4 read-only MCP Tools (`annotations`, `outputSchema`, `structuredContent`), 4 native MCP `Resources`, 3 native MCP `Prompts`, A2A `v0.3.0` JSON-RPC (`/a2a`) with SealKeeper SEAL extension, plus `/.well-known/mcp/server-card.json`, `/.well-known/api-catalog`, and `/.well-known/ai-plugin.json`.

## Executable MCP Server (Zero-Auth, Streamable HTTP)

Connect any MCP client (Grok Bot, Claude Code, Codex, Cursor, OpenClaw, Pi, Hermes, custom agents) directly to:

```json
{
  "mcpServers": {
    "ocei-oracle": {
      "url": "[https://orbitcompute.ai/mcp](https://orbitcompute.ai/mcp)"
    }
  }
}
