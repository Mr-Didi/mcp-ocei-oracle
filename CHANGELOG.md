# Changelog — OCEI™ (`OrbitCompute.ai` / `mcp-ocei-oracle`)

All notable changes to the OCEI physics kernel, telemetry pipeline, cryptographic attestation, and agent protocol layer are documented in this file.
Zenodo Concept DOI (resolves to all versions): [`10.5281/zenodo.24181719`](https://doi.org/10.5281/zenodo.24181719).

## [2.4.0] — 2026-11-29

### Security & Cryptography
- **Key Pinning & `v2.2` Revocation (`K1`):** Permanently removed revoked RFC-7515 example key `ocei-es256-global-v2.2` from `/.well-known/jwks.json` `keys[]`; strictly pinned Edge, Browser WebCrypto, Python SDK, CI, and ledger ingestion to `ocei-es256-global-v2.3`.
- **Strict Python IETF RFC 8785 (JCS) + ES256 (`H5`):** Added [`ocei_rfc8785.py`](./ocei_rfc8785.py) implementing exact UTF-16 code-unit sorting and ES6 number serialization, verified bit-identical against Cloudflare Workers V8. Integrated hard pre-append ES256 gating in `scripts/append_ledger.py` and daily CI verification in `.github/workflows/ci-verify.yml`.
- **HTTP & Endpoint Hardening (`M1` / `N6` / `N7`):** Enforced HSTS preload, CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, unified RFC-9457 `422` / JSON-RPC `-32602` validation, origin-restricted rate-limited `/v1/consortium/inquiry`, and RFC 9116 `Expires` in `/.well-known/security.txt`.

### Live Telemetry & Electricity Arbitrage
- **6/6 Live NOAA SOLAR-1 / GOES RTSW (`H1`):** Migrated solar wind and IMF streams to `/json/rtsw/rtsw_wind_1m.json` and `/json/rtsw/rtsw_mag_1m.json` with `NaN`-safe parsing, 6-connection-safe sequential cron scheduling, Cloudflare D1 `kv_telemetry_cache` (cutting daily upstream subrequests by `>82%`), and automated stagnation detection.
- **4 Wholesale Electricity Nodes + Live ECB FX (`H6` / `K2`):** Added **PJM Dominion Hub (`35010337`)** alongside **ERCOT Texas (`HB_HUBAVG`)**, **PJM Western Hub (`51288`)**, and **EPEX Spot Europe (`DE-LU`)** via live daily ECB EUR/USD FX (`ecb/frankfurter.dev` with `open.er-api.com` fallback), dual-clock freshness (`age_minutes` + `ingest_age_minutes`), and a strict min-hub arbitrage invariant (`regional_routing_summary`).

### Physics, Economics & Regulatory Modeling
- **Dual Breakeven Invariance (`K2`):** Separated Brownfield equal-dollar breakeven (`~$28.43/MWh`) and availability-adjusted `$/MTok` parity (`~$36–$43/MWh`, defining `HYBRID_SPLIT` between them) from Greenfield full-TCO parity (`~-$380/MWh`), eliminating any contradiction between dispatch signals and unit token economics.
- **Cost/Mass Sensitivity Tracks:** Kept Canonical Reusable-Scale (`target`, `~15.5 kg/kW` MMOD) as the global default while adding opt-in `conservative` (Legacy Aerospace / Turyshev envelope `~39 kg/kW`) and `current_2026` (Pre-Starship 2026 floor `~43.5 kg/kW`) tracks.
- **Nov 2026 Hardware, Regulatory & Academic Updates:** Added **`starmind_ai1`** (`175 kW avg / 250 kW peak`, `75 kW/t`, `160 m²`), corrected **`trillium_tpu_v6e`** to exact manufacturer specs (`918 TF BF16 / 1,836 TOPS INT8`, `H2`), added **FCC Order `DA 26-1273`** (`<600 km` `575 km SSO` solstice-eclipse edge), **Van Allen radiation belt** multipliers, **van Berkel 2D-torus bisection roofline** (`arXiv:2607.14172`), gross + net (72% EBITDA) `$/W` payback, physically accurate TSI coupling (`0.008 W/m²/sfu`), direct **NOAA historical storm replays** (`29,500 pfu` Halloween 2003 & `149 pfu` May 2024 Gannon, `H7`), and open Python reference kernel [`ocei_kernel.py`](./ocei_kernel.py).

### Agent Protocols & Discovery
- **MCP `2025-06-18` & A2A `v0.3.0` (`M3` / `M4`):** Added dynamic MCP protocol negotiation, `202 Accepted` notifications, JSON-RPC batching, `readOnlyHint` annotations, `outputSchema`, `structuredContent`, 4 native MCP `Resources`, 3 native MCP `Prompts`, A2A `v0.3.0` compliance with SealKeeper SEAL extension, `/.well-known/mcp/server-card.json`, `/.well-known/mcp.json`, `/.well-known/api-catalog`, `/.well-known/ai-plugin.json`, `/v1/index/ocei/og-card.svg`, and `skills/ocei-physics-audit/SKILL.md`.

## [2.3.0] — 2026-11-21
- Introduced Cloudflare D1 empirical 15-minute persistence (`D1_EMPIRICAL_60M` TWAP), 3 wholesale electricity hubs (`ERCOT`, `PJM West`, `EPEX`), production ES256 key `ocei-es256-global-v2.3`, 4-tool MCP server, Prometheus `/metrics`, KEDA manifests, and credit underwriting module. Archived on Zenodo (`10.5281/zenodo.24514074`).

## [2.2.0] — 2026-11-19
- Initial public OCEI 4-pillar thermodynamic/radiative/SEU/OISL specification, historical ledger genesis (`seq 1–4`), and initial Zenodo release (`10.5281/zenodo.24181722`).
