# Changelog — OCEI™ (`OrbitCompute.ai` / `mcp-ocei-oracle`)

All notable changes to the OCEI physics kernel, telemetry pipeline, cryptographic attestation, and agent protocol layer are documented in this file.
Zenodo Concept DOI (resolves to all versions): [`10.5281/zenodo.24181719`](https://doi.org/10.5281/zenodo.24181719).

## [2.5.0] - 2026-12-03 (Global Multi-Stack Frontier, 8-Stream Space Weather, 3–7 Yr Amortization & Dual-Era MCP/A2A)

### Global Hardware & Launch Fleet (`spec_provenance` & `flight_proven` Invariants)
- **10 Global Hardware Profiles:** Added **`kyber_galaxy`** (NVIDIA Kyber Galaxy `500 kg` core rack, `72` Rubin GPUs + `36` Vera CPUs, wireless NVLink 6 midplane, Cu/Al coldplates, `~220 kW` est., `$4M` chip est., native SEU recovery, explicit `performance_upside_note`), **`starcloud_3_space1`** (Starcloud-3 / NVIDIA Space-1 Vera Rubin `200 kW / 3.0 t` = `15.0 kg/kW`, `88,000`-sat FCC filing, `Starcloud-1` flight heritage of `1` SEU reboot / `11.5 mo`; corrected `blackwell_b200` label to note `Starcloud-2` is `8 kW` smallsat), **`k2_giga_100kw`** (`100 kW` IT / `110 kW` array, LEO–MEO Hall transfer), **`aws_trainium_orbital`** (Amazon Trainium3/4 / Blue Origin Project Sunrise `150 kW`, `51,600`-sat FCC filing), and **`ada_xingsuan_edge`** (ADA Space / Zhejiang Lab Three-Body Xingsuan `10 kW` liquid-cooled in-orbit edge, `22` sats launched) alongside `rubin_nvl72`, `starmind_ai1`, `trillium_tpu_v6e`, `blackwell_b200`, and `terafab_370k`.
- **11 Launch Vehicles & Anti-Double-Penalty Guard:** Added `falcon_9`, `falcon_heavy`, `new_glenn_7x2`, `cowboy_big_iron` (`-12%` integrated upper-stage bus mass factor), `stoke_nova_block2`, `relativity_terran_r`, `rocket_lab_neutron`, and `landspace_zhuque3` (controlled methalox landing Aug 18, 2026) alongside `starship_v3`, `starship_v4`, and `new_glenn_9x4`. Flight-proven 2026 vehicles (`flight_proven: true`) retain real payload and cost parameters under `realism_mode=current_2026` without double-penalization.

### Astrodynamics, Space Weather & Wall-Street Underwriting
- **Selectable Amortization (`satellite_lifespan_years=3..7`, default `5`) & Eclipse Battery Cycling:** Models 3-yr chip obsolescence vs. 5-yr canonical depreciation and 7-yr bus refresh, coupled with EOL Li-ion eclipse battery cycle degradation (`batt_cycle_margin`) and `workload_type=orbital_eo_edge` (`99%` in-orbit downlink compression).
- **8-Stream NOAA SOLAR-1 / GOES Telemetry:** Extended 6-stream ingestion with `>=100 MeV` penetrating protons (triggering pre-emptive checkpoints at `>=1.0 pfu`), L1 proton density `n_p`, solar-wind dynamic pressure `P_dyn`, and GOES `>=2 MeV` relativistic electrons (`deep_dielectric_charging_risk` ESD penalty above `900 km`).
- **Live Daily Solar Declination `δ_⊙(t)` (`live_solar_astronomy`):** Added deterministic daily solar declination and live J2 Dawn-Dusk SSO solstice eclipse tracking across all LEO/SSO shells.
- **Scope-Normalized External-Model Reconciliation (`/ocei` Section 08 & `/dossier` Section 10C):** Unified comparison mapping Google Suncatcher / McCalip, BCG / SemiAnalysis / Wood Mackenzie, and `spacedc-mdao` / `orbital-compute` into OCEI's dual-scope model alongside the global multi-stack constellation matrix (USA, China, Canada, India, Europe).

### Live Arbitrage Hardening & Cryptographic Data Moat
- **Fresh-Hub Arbitrage Invariant (`MIN_FRESH_REACHABLE_HUB_NO_STALE_DISTORTION`):** Strictly excluded `stale: true` wholesale electricity hubs from `global_elastic_best_hub` routing (with clean `MIN_REACHABLE_HUB_ALL_STALE_FALLBACK` guard) and added stale-triggered direct feed fallbacks (`ercot.com/cdr` >65m, `gridstatus.io` PJM >75m/90m).
- **Empirical D1 Track Record & RFC-9162 Daily Merkle Rollups (`GET /v1/telemetry/performance`):** Added machine-readable SLA/performance summary and daily RFC-9162 Merkle rollups (`granularity=1d`) anchored to Bitcoin OpenTimestamps (OTS), Cloudflare R2 L0 archives, Backblaze B2 Object-Lock, and automated Hugging Face Parquet mirrors.

### Dual-Era Protocols, Reference Kernel & Institutional Audit Workbook
- **Dual-Era MCP `2026-07-28` & A2A `v1.0.1` + Zero-404 Agent Discovery:** Implemented stateless `server/discover` RPC and `_meta` support with 100% backward compatibility (`2025-11-25` / `2025-06-18` / `2025-03-26`), `A2A v1.0.1` + `0.3.0` multi-interface cards (`SendMessage` / `GetTask` / `CancelTask`), `GET /a2a/health`, and `200 OK` coverage across all 7 agent-card discovery paths.
- **Bit-Identical Python Kernel (`ocei_kernel.py` v2.5.0):** Switched to exact IEEE-754 V8 rounding via `Decimal(float(val))` (`0.0000` drift vs. live Cloudflare Worker), added strict IETF RFC 8785 (JCS) canonicalization, `compute_fresh_hub_routing()`, `solve_workload_allocation()`, `to_compact_m2m_payload()`, full `v2.4.0` API backward compatibility, and **18/18 verified Golden-Master vectors**.
- **6-Tab Institutional Excel Generator (`notebooks/ocei_underwriting_audit.ipynb` v2.5.0):** Zero-feature-deletion international/US OOXML `.xlsx` generator with hard-pinned ES256 verification, 1:1 Edge-vs-Offline parity proof, 31 scenarios, `7 × 12` 2D grid-price sensitivity matrix, 10 HW × 11 LV × 3–7 yr amortization cliff, live 4-hub arbitrage, and chronological 24h D1 snapshots + daily Merkle rollups.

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
Initial public OCEI 4-pillar thermodynamic/radiative/SEU/OISL specification, historical ledger genesis (`seq 1–4`), and initial Zenodo release (`10.5281/zenodo.24181722`).
