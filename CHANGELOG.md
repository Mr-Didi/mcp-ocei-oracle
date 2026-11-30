# Changelog — OCEI™ (`OrbitCompute.ai` / `mcp-ocei-oracle`)

All notable changes to the OCEI physics kernel, telemetry pipeline, cryptographic attestation, and agent protocol layer are documented in this file.
Zenodo Concept DOI (resolves to all versions): [`10.5281/zenodo.24181719`](https://doi.org/10.5281/zenodo.24181719).

## [2.4.0] - 2026-11-30 (Hardened Release — Audit & Data-Quality Reconciliation)

### Astrodynamics, Physics & Economics
- **J2 Dawn-Dusk SSO Annual Solstice Eclipse Envelope (`A1`/`A2`/`NEU-1`):** Replaced legacy year-round zero-eclipse text with exact J2 circular precession geometry (`650 km` SSO: `276` sunlit days/yr + `89` solstice eclipse days/yr up to `19.68 min`, `96.05%` annual mean sunlit; `575 km` FCC DA 26-1273 SSO: `97` days up to `21.12 min`, `95.31%` annual mean; year-round zero-eclipse Dawn-Dusk SSO begins near `1,400 km` in the inner Van Allen proton belt). Added explicit comparison between Seasonal Solstice Power-Gating (`+4.11%` 5-yr token cost, `0 t` extra battery) and full worst-day battery sizing (`+154.1 t` raw / `+181.8 t` MMOD).
- **Coupled Downlink Saturation & Attrition Economics (`NEU-3`):** Coupled `downlink_throughput_cap_factor` and 5-year unrepairable hardware attrition survival integral `S(r)` directly into sustained token throughput, `USD/MTok`, gross/net payback years, and dispatch verdicts (`MIGRATE_TO_TERRESTRIAL_DOWNLINK_BOUND`).
- **Historical Storm Replay Correction (`G6`):** Corrected May 2024 Gannon G5 storm peak proton flux to official NOAA SWPC SPE peak `207.0 pfu` (`2024-05-10T17:45:00Z`, `OCEI-Spot 850.0`, `89.67%` availability).
- **Explicit Assumptions, Boundaries & External-Model Reconciliation (`D11`/`A4`/`M7`/`A14`):** Added Section 08 to `/ocei` documenting the isothermal two-phase radiator model, Brownfield `710M USD` cooling delta, Greenfield token-parity vs. equal-dollar definition, and parameter bridge to `spacedc-mdao` / `orbital-compute`.

### Telemetry & Data Quality
- **NOAA Planetary Kp Primary + Boulder K Secondary (`A17`):** Switched primary `geomagnetic_kp_index` and storm triggers to official NOAA 1-min Planetary Kp (`noaa/planetary_k_index_1m`), while preserving Boulder local station K (`noaa/boulder_k_index_1m`) separately as `geomagnetic_boulder_k_index` and Prometheus metric `ocei_space_weather_boulder_k`.
- **PJM 12-Slot 60-Minute Rolling Mean (`G1`/`G2`):** Upgraded PJM Western Hub and PJM Dominion VA ingestion to 12-slot (60m) RT rolling mean to suppress single 5-min LMP spikes, retaining `price_last_5m`, `n_intervals`, `market_type` (`RT`/`DA`), and `mtu_minutes`.
- **Carry-Forward Guard & Honest FX Labeling (`G3`/`G5`):** Added per-stream `quality` flags (`measured`/`carried_forward`/`fallback`) with `prevNoaa` carry-forward across transient upstream timeouts, and labeled ECB EUR/USD explicitly as `ecb_daily_reference` (`fx_reference_date`) rather than `live`.

### Security, Protocols & Discovery
- **Signing-Gadget Closure (`S2`) & HTTP 301 Hardening (`S1`):** Enforced strict `^[A-Za-z0-9_-]{8,64}$` validation (`HTTP 422`) on `X-Request-Nonce` / `nonce`; enforced canonical `301` HTTP-to-HTTPS redirect at both Cloudflare Rules and Worker layers.
- **CORS, Replay & MCP Metadata (`NEU-5`/`M3`/`S3`/`C1`/`G12`):** Restricted `OPTIONS /v1/consortium/inquiry` CORS to `orbitcompute.ai`; enforced `HTTP 400` on unsupported `MCP-Protocol-Version` headers; added `signed_utc`/`valid_until_utc` to `live-grids`, `history`, and `historical-storms`; added `title`, all `29` parameter descriptions, and `openWorldHint: true` to MCP tools; enriched JSON-LD `Dataset` markup and `sitemap.xml` `<lastmod>`.
### Initial v2.4.0 Architecture (2026-11-29)
### Security & Cryptography
- **Key Pinning & `v2.2` Revocation (`K1`):** Permanently removed revoked RFC-7515 example key `ocei-es256-global-v2.2` from `/.well-known/jwks.json` `keys[]`; strictly pinned Edge, Browser WebCrypto, Python SDK, CI, and ledger ingestion to `ocei-es256-global-v2.3`.
- **Strict Python IETF RFC 8785 (JCS) + ES256 (`H5`):** Added [`ocei_rfc8785.py`](./ocei_rfc8785.py) implementing exact UTF-16 code-unit sorting and ES6 number serialization, verified bit-identical against Cloudflare Workers V8. Integrated hard pre-append ES256 gating in `scripts/append_ledger.py` and daily CI verification in `.github/workflows/ci-verify.yml`.
- **HTTP & Endpoint Hardening (`M1` / `N6` / `N7`):** Enforced HSTS preload, CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, unified RFC-9457 `422` / JSON-RPC `-32602` validation, origin-restricted rate-limited `/v1/consortium/inquiry`, and RFC 9116 `Expires` in `/.well-known/security.txt`.

### Live Telemetry & Electricity Arbitrage
- **6/6 Live NOAA SOLAR-1 / GOES RTSW (`H1`):** Migrated solar wind and IMF streams to `/json/rtsw/rtsw_wind_1m.json` and `/json/rtsw/rtsw_mag_1m.json` with `NaN`-safe parsing, 6-connection-safe sequential cron scheduling, Cloudflare D1 `kv_telemetry_cache` (cutting daily upstream subrequests by `>82%`), and automated stagnation detection.
- **4 Wholesale Electricity Nodes + Daily ECB Reference FX (`H6` / `K2`):** Added **PJM Dominion Hub (`35010337`)** alongside **ERCOT Texas (`HB_HUBAVG`)**, **PJM Western Hub (`51288`)**, and **EPEX Spot Europe (`DE-LU`)** via live daily ECB EUR/USD FX (`ecb/frankfurter.dev` with `open.er-api.com` fallback), dual-clock freshness (`age_minutes` + `ingest_age_minutes`), and a strict min-hub arbitrage invariant (`regional_routing_summary`).

### Physics, Economics & Regulatory Modeling
- **Dual Breakeven Invariance (`K2`):** Separated Brownfield equal-dollar breakeven (`~$28.43/MWh`) and availability-adjusted `$/MTok` parity (`~$36–$43/MWh`, defining `HYBRID_SPLIT` between them) from Greenfield full-TCO parity (`~-$380/MWh`), eliminating any contradiction between dispatch signals and unit token economics.
- **Cost/Mass Sensitivity Tracks:** Kept Canonical Reusable-Scale (`target`, `~15.5 kg/kW` MMOD) as the global default while adding opt-in `conservative` (Legacy Aerospace / Turyshev envelope `~39 kg/kW`) and `current_2026` (Pre-Starship 2026 floor `~43.5 kg/kW`) tracks.
- **Nov 2026 Hardware, Regulatory & Academic Updates:** Added **`starmind_ai1`** (`175 kW avg / 250 kW peak`, `75 kW/t`, `160 m²`), corrected **`trillium_tpu_v6e`** to exact manufacturer specs (`918 TF BF16 / 1,836 TOPS INT8`, `H2`), added **FCC Order `DA 26-1273`** (`<600 km` `575 km SSO` solstice-eclipse edge), **Van Allen radiation belt** multipliers, **van Berkel 2D-torus bisection roofline** (`arXiv:2607.14172`), gross + net (72% EBITDA) `$/W` payback, physically accurate TSI coupling (`0.008 W/m²/sfu`), direct **NOAA historical storm replays** (`29,500 pfu` Halloween 2003 & `207 pfu` May 2024 Gannon, `H7`), and open Python reference kernel [`ocei_kernel.py`](./ocei_kernel.py).

### Agent Protocols & Discovery
- **MCP `2025-06-18` & A2A `v0.3.0` (`M3` / `M4`):** Added dynamic MCP protocol negotiation, `202 Accepted` notifications, JSON-RPC batching, `readOnlyHint` annotations, `outputSchema`, `structuredContent`, 4 native MCP `Resources`, 3 native MCP `Prompts`, A2A `v0.3.0` compliance with SealKeeper SEAL extension, `/.well-known/mcp/server-card.json`, `/.well-known/mcp.json`, `/.well-known/api-catalog`, `/.well-known/ai-plugin.json`, `/v1/index/ocei/og-card.svg`, and `skills/ocei-physics-audit/SKILL.md`.

## [2.3.0] — 2026-11-21
- Introduced Cloudflare D1 empirical 15-minute persistence (`D1_EMPIRICAL_60M` TWAP), 3 wholesale electricity hubs (`ERCOT`, `PJM West`, `EPEX`), production ES256 key `ocei-es256-global-v2.3`, 4-tool MCP server, Prometheus `/metrics`, KEDA manifests, and credit underwriting module. Archived on Zenodo (`10.5281/zenodo.24514074`).

## [2.2.0] — 2026-11-19
- Initial public OCEI 4-pillar thermodynamic/radiative/SEU/OISL specification, historical ledger genesis (`seq 1–4`), and initial Zenodo release (`10.5281/zenodo.24181722`).
