# AGENTS.md — Operating Instructions for Autonomous Coding & Research Agents

This repository (`Mr-Didi/mcp-ocei-oracle`) is the canonical open reference implementation, cryptographic ledger, SDK, and Agent Skills hub for **[OrbitCompute.ai](https://orbitcompute.ai)** (`OCEI™ v2.4.0`).

## Zero-Auth Live Endpoints
- **MCP (`2025-06-18` Streamable HTTP):** `https://orbitcompute.ai/mcp` (4 Tools, 4 Resources, 3 Prompts; zero auth)
- **A2A (`v0.3.0` JSON-RPC):** `https://orbitcompute.ai/a2a` (Card: `https://orbitcompute.ai/.well-known/agent-card.json`)
- **REST OpenAPI `3.1.0`:** `https://orbitcompute.ai/v1/openapi.json` | **API Catalog (RFC 9727):** `https://orbitcompute.ai/.well-known/api-catalog`
- **Prometheus Metrics:** `https://orbitcompute.ai/metrics`
- **Active Pinned JWKS:** `https://orbitcompute.ai/.well-known/jwks.json` (`kid: ocei-es256-global-v2.3`)

## Mandatory Repository Invariants (NEVER VIOLATE)
1. **Immutable Ledger (`ledger/20*.jsonl` & `ledger/latest.json`):** NEVER edit, truncate, or rewrite historical ledger entries (`seq 1..N`). Every entry is SHA-256 hash-chained (`prev_ledger_hash -> ledger_entry_hash`). Only `scripts/append_ledger.py` may append new verified entries.
2. **Strict Cryptographic Key Pinning:** Always pin `ocei-es256-global-v2.3`. NEVER fall back to `jwks.keys[0]` and NEVER accept revoked RFC-7515 test key `ocei-es256-global-v2.2`.
3. **Kernel Synchronization:** Any equation change in `ocei_kernel.py` must remain `1:1` bit-consistent with the production Cloudflare Worker and pass all 8 deterministic Golden-Master & NOAA historical storm vectors.
4. **Terminology Discipline:** In user-facing prose, describe `realism_mode` neutrally as **Cost/Mass Sensitivity Tracks** (`target` = Canonical Reusable-Scale Reference, `conservative` = Legacy Aerospace Sensitivity, `current_2026` = Pre-Starship 2026 Floor). Report spreads in **`pts`** (OCEI index points) and cite Concept DOI **`10.5281/zenodo.24181719`**.

## Local Verification Commands
```bash
pip install cryptography
python3 ocei_kernel.py       # Offline physics & economics Golden-Master test suite (8 vectors)
python3 ocei_rfc8785.py      # Live RFC-8785 + pinned ES256 verification across 5 endpoints
python3 sdk/ocei_router.py   # Python SDK smoke test + pinned verification
node --check index.mjs       # MCP stdio bridge syntax check
```

## Available Agent Skills (`skills/`)
- `skills/ocei-live-arbitrage/SKILL.md` — Real-time 4-hub electricity arbitrage & NOAA SOLAR-1 failover
- `skills/ocei-multi-stack-diligence/SKILL.md` — Multi-vendor 5-year TCO, `$/W` payback & credit underwriting
- `skills/ocei-physics-audit/SKILL.md` — Adversarial Tri-Track sensitivity, FCC DA 26-1273 `<600 km` & cryptographic audit
