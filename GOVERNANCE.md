# OCEI™ v2.4 Benchmark Governance, Neutrality & Fallback Charter

**Administrator:** Spatial Compute Holdings // OrbitCompute Data Consortium  
**Live Charter URI:** `https://orbitcompute.ai/governance`  
**Zenodo Concept DOI (all versions):** `10.5281/zenodo.24181719` (`v2.3.0` archival snapshot: `10.5281/zenodo.24514074`; self-published technical specification, CC BY 4.0)

## 1. Conflict-of-Interest & Vendor Neutrality Invariant
OrbitCompute Index Administration operates as a strictly independent open protocol and benchmark publisher. It is unaffiliated with SpaceX, NVIDIA, Google, Blue Origin, or Starcloud, holds zero proprietary launch vehicles, zero commercial orbital compute clusters, zero sell-side debt underwriting mandates, and accepts zero paid score adjustments from launch, silicon, or hyperscale vendors. All hardware and launch profiles (`rubin_nvl72`, `starmind_ai1`, `trillium_tpu_v6e`, `blackwell_b200`, `terafab_370k`, `starship_v3`, `starship_v4`, `new_glenn_9x4`) are evaluated under identical closed-form physical equations across the Canonical Reusable-Scale Reference (`target`) and opt-in Cost/Mass Sensitivity Tracks (`conservative` legacy aerospace envelope and `current_2026` pre-Starship floor).

## 2. Version Immutability & Methodology Change Notice
Published scoring equations for any major or minor schema (`v2.2.0`, `v2.3.0`, `v2.4.0`) are frozen against silent modification. Material formula changes require:
1. A formal semantic version increment (`v2.x.0`).
2. Published Golden-Master backtest deltas (`ocei_kernel.py` + `CHANGELOG.md`).
3. Permanent archival under Zenodo Concept DOI `10.5281/zenodo.24181719`.

## 3. Deterministic Telemetry Fallback Cascade
- **Tier 1 (Nominal):** Live 6-stream NOAA SOLAR-1 (SWFO-L1) / GOES telemetry—using official NOAA 1-minute Planetary Kp (`noaa/planetary_k_index_1m`) as primary geomagnetic trigger while retaining Boulder local K (`noaa/boulder_k_index_1m`) as a separate secondary field—cached in Cloudflare D1 (`kv_telemetry_cache`) on a 15-minute cron with explicit per-stream `quality` flags (`measured`, `carried_forward`, `fallback`) and carry-forward protection across transient upstream timeouts; paired with empirical `OCEI-TWAP-60m` (`D1_EMPIRICAL_60M`, `4/4` expected samples) and 4 wholesale electricity nodes (`ERCOT Texas` 15m RT, `PJM Western Hub 51288` & `PJM Dominion Hub 35010337` 60m rolling mean of 12×5m RT slots with `price_last_5m` retained, and `EPEX Spot Europe DE-LU` hourly DA converted via daily ECB reference FX `ecb_daily_reference`), aggregated via a strict min-hub arbitrage invariant.
- **Tier 2 (Dual-Clock Staleness & Stagnation Guard):** Dual-clock freshness tracking exposes both market `age_minutes` and cron `ingest_age_minutes`. Feeds are explicitly flagged `stale: true` whenever D1 ingest age exceeds `25 min` OR market slot age exceeds `65 min` (`ERCOT`), `90 min` (`PJM`), or `120 min` (`EPEX`), or when NOAA streams degrade or freeze (`stagnation_warning`), paired with decayed `confidence_score`; fallbacks are never masked as nominal live data.
- **Tier 3 (Extended Outage):** Deterministic fallback to weather-invariant `OCEI-Structural` (5-year baseline) and canonical `115 USD/MWh` Tier-IV tariff, explicitly flagged in `telemetry_status` and `twap_60m_source`.

## 4. Cryptographic Key Policy, Request Binding & Ledger Provenance
- **Active Production Key (Pinned):** All active responses are canonicalized per **IETF RFC 8785 (JCS)** and signed via **ECDSA P-256 (`ES256`)** using Cloudflare Secrets under sole active key **`kid: ocei-es256-global-v2.3`** (`https://orbitcompute.ai/.well-known/jwks.json`). Verifiers strictly pin `ocei-es256-global-v2.3` with zero `keys[0]` fallback.
- **Request Binding & Replay Protection (`S2` / `S3`):** Optional `X-Request-Nonce` / `nonce` inputs are strictly validated against `^[A-Za-z0-9_-]{8,64}$` (`HTTP 422` otherwise) to eliminate arbitrary-text signing; live telemetry endpoints include explicit `signed_utc` and `valid_until_utc` freshness bounds.
- **Security Notice — Legacy `v2.2` Key Revocation (Nov 28, 2026):** Legacy key `ocei-es256-global-v2.2` (used during initial bootstrap ledger entries `seq 1–4`, Nov 19–20, 2026) originated from the public RFC 7515 Appendix A.3 example vector. It has been permanently revoked, removed from `/.well-known/jwks.json` `keys[]`, and documented under `revoked_legacy_keys`.
- **Dual-Anchor Audit Trail & Immutable Ledger Epochs:** Empirical state history is dual-anchored in **Cloudflare D1** (15-minute cadence) and this public **SHA-256 hash-chained GitHub ledger** (`ledger/YYYY-MM.jsonl`, mirrored to Hugging Face). Historical entries are never rewritten; provenance epochs are documented explicitly in [`AUDIT_VERIFICATION.md`](./AUDIT_VERIFICATION.md).
