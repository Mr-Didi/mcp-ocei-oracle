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
- **Expanded Physics, Regulatory & Hardware Coverage:** Adds **FCC Order `DA 26-1273`** (`<600 km` `575 km SSO` solstice-eclipse edge), **`starmind_ai1`** (`175 kW avg / 250 kW peak`, `75 kW/t`, `160 m²` radiator), manufacturer-exact **`trillium_tpu_v6e`** (`918 TFLOPS BF16 / 1,836 TOPS INT8`, no native FP4), **Van Allen radiation belt** altitude multipliers, **van Berkel 2D-torus bisection roofline** (`arXiv:2607.14172`), direct **NOAA historical storm replays** (`29,500 pfu` Halloween 2003 & `207 pfu` May 2024 Gannon), and gross + net (72% EBITDA) `$/W` payback.
- **Pinned ES256 Cryptography (`K1` / `H5` Hardened):** Sole active key `ocei-es256-global-v2.3` strictly pinned across Edge, Browser, Python SDK, Ledger CI, and `ocei_rfc8785.py`. Legacy RFC-7515 example key `ocei-es256-global-v2.2` (bootstrap ledger `seq 1–4`) permanently revoked and removed from `/.well-known/jwks.json` `keys[]`.
- **MCP `2025-06-18` + A2A `v0.3.0` + Machine Discovery:** 4 read-only MCP Tools (`annotations`, `outputSchema`, `structuredContent`), 4 native MCP `Resources`, 3 native MCP `Prompts`, A2A `v0.3.0` JSON-RPC (`/a2a`) with SealKeeper SEAL extension, plus `/.well-known/mcp/server-card.json`, `/.well-known/mcp.json`, `/.well-known/api-catalog`, and `/.well-known/ai-plugin.json`.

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
```

| MCP Tool | Purpose |
| :--- | :--- |
| `evaluate_orbital_compute_regime` | Full 4-pillar physics, 5-yr TCO across sensitivity tracks (`target`/`conservative`/`current_2026`), `$/W` gross & net payback, Turyshev Gamma, van Berkel roofline, attrition stress & credit underwriting |
| `compute_arbitrage_dispatch` | Fast binary/hybrid grid-vs.-orbit dispatch against custom `$/MWh` or live `ercot` / `pjm` / `pjm_dom` / `epex` hubs + min-hub regional routing summary |
| `solve_optimal_workload_allocation` | Multi-shell percentage solver (`SSO 650 km` / `VLEO 320 km` / `Earth Spot`) with latency SLA, Turyshev downlink & van Berkel roofline constraints |
| `get_ocei_history_and_live_grids` | Cloudflare D1 empirical 15-min history, true 60m TWAP (`4/4` cadence), observed covenant availability, live NOAA SOLAR-1 status & all 4 wholesale grids |

Native MCP **Resources** (`ocei://spec/v2.4`, `ocei://telemetry/live`, `ocei://grids/live`, `ocei://crypto/jwks`) and **Prompts** (`ocei_live_arbitrage`, `ocei_multi_stack_diligence`, `ocei_physics_audit`) are exposed directly on `POST https://orbitcompute.ai/mcp`.

## Agent Skills (`agentskills.io` Standard)
- [`skills/ocei-live-arbitrage/SKILL.md`](./skills/ocei-live-arbitrage/SKILL.md) — Real-time 4-hub electricity arbitrage & NOAA SOLAR-1 L1 storm failover
- [`skills/ocei-multi-stack-diligence/SKILL.md`](./skills/ocei-multi-stack-diligence/SKILL.md) — Institutional 5-year TCO, multi-vendor stack comparison & credit underwriting
- [`skills/ocei-physics-audit/SKILL.md`](./skills/ocei-physics-audit/SKILL.md) — Adversarial Tri-Track sensitivity, FCC DA 26-1273 `<600 km`, van Berkel roofline & cryptographic audit

## Repository Structure
| Path | Role |
| :--- | :--- |
| `ocei_kernel.py` | Zero-dependency Python reference physics & economics kernel (`1:1` synchronized with live Worker `v2.4.0` + 8 Golden-Master assertions) |
| `ocei_rfc8785.py` | Strict IETF RFC 8785 (JCS) canonicalizer & pinned ECDSA P-256 (`ocei-es256-global-v2.3`) verifier |
| `sdk/ocei_router.py` | Zero-auth Python SDK, MCP/REST client, batch simulator & pinned signature verifier |
| `index.mjs` | Node.js stdio-to-Streamable-HTTP MCP `2025-06-18` bridge (`Dockerfile` & Glama/Registry target) |
| `ledger/` | Immutable SHA-256 hash-chained hourly cryptographic audit trail (`2026-11.jsonl`, `latest.json`) |
| `k8s/keda-orbital-scaler.yaml` | Kubernetes / KEDA / Prometheus autoscaler manifest using min-hub US arbitrage & L1 storm failover |
| `notebooks/ocei_underwriting_audit.ipynb` | 4-tab institutional Excel (`.xlsx`) underwriting & sensitivity matrix generator (Google Colab) |
| `skills/` | 3 `agentskills.io`-compliant `SKILL.md` agent instruction sets |

## Core Protocol Endpoints
- **Control Room & Simulator:** `https://orbitcompute.ai/` | **1-Click Agent Connect:** `https://orbitcompute.ai/connect`
- **Formal Mathematical Specification:** `https://orbitcompute.ai/ocei` (`https://orbitcompute.ai/ocei.md`)
- **Institutional Reference Dossier:** `https://orbitcompute.ai/dossier`
- **Benchmark Governance Charter:** `https://orbitcompute.ai/governance` ([GOVERNANCE.md](./GOVERNANCE.md))
- **Live Attested Index & Batch Simulation:** `GET /v1/index/ocei` | `GET /v1/index/ocei?format=compact` | `POST /v1/simulate/batch`
- **D1 Time-Series, Live 4-Hub Grids & Historical Storms:** `GET /v1/telemetry/history` | `GET /v1/telemetry/live-grids` | `GET /v1/telemetry/forecast-window` | `GET /v1/datasets/historical-storms`
- **A2A `v0.3.0` & Machine Discovery:** `POST /a2a` | `/.well-known/agent-card.json` | `/.well-known/mcp/server-card.json` | `/.well-known/mcp.json` | `/.well-known/api-catalog` | `/.well-known/ai-plugin.json` | `/.well-known/agents.json` | `/.well-known/jwks.json` | `/v1/openapi.json`
- **Prometheus / KEDA Metrics:** `GET /metrics` (see [`k8s/keda-orbital-scaler.yaml`](./k8s/keda-orbital-scaler.yaml))

## Quickstart: Python SDK, Pinned ES256 & Offline Reference Kernel

```python
from sdk.ocei_router import OceiOracleClient, verify_state_hash
from ocei_kernel import evaluate_ocei_kernel

client = OceiOracleClient()
grids = client.get_live_grids()
check = verify_state_hash(grids)  # Strict RFC-8785 SHA-256 + pinned ES256 (ocei-es256-global-v2.3)
assert check["sha256_match"] is True and check["pinned_key_match"] is True
print(grids["live_terrestrial_spot_grids"]["regional_routing_summary"])

# Offline 1:1 physics reproduction (zero network calls):
print(evaluate_ocei_kernel(power_mw=100, altitude_km=575, beta_deg=66.6, hw="starmind_ai1"))
```

Full cryptographic, key-pinning, and hash-chain verification instructions: [`AUDIT_VERIFICATION.md`](./AUDIT_VERIFICATION.md) | Security Policy: [`SECURITY.md`](./SECURITY.md) | Changelog: [`CHANGELOG.md`](./CHANGELOG.md).

## Citation

```bibtex
@techreport{spatialcomputeholdings2026ocei,
  author      = {{Spatial Compute Holdings // OrbitCompute Data Consortium}},
  title       = {{OCEI v2.4: Orbital Compute Efficiency Index — Deterministic Thermodynamic, Radiative, Optical, Credit-Underwriting, and Token-Economic Reference Model}},
  institution = {OrbitCompute.ai},
  year        = {2026},
  doi         = {10.5281/zenodo.24181719},
  url         = {[https://orbitcompute.ai/ocei](https://orbitcompute.ai/ocei)}
}
```
