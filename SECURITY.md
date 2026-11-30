# Security Policy (`OrbitCompute.ai` / `OCEI™ v2.4`)

## Supported Versions
| Version | Status | Signing Key (`kid`) |
| :--- | :--- | :--- |
| `v2.4.x` | **Supported (Active Production)** | `ocei-es256-global-v2.3` (strictly pinned) |
| `v2.3.x` | Maintenance / Superseded by `v2.4.0` | `ocei-es256-global-v2.3` |
| `v2.2.x` | **Unsupported / Key Revoked** | `ocei-es256-global-v2.2` (**REVOKED** — removed from `jwks.json` `keys[]`) |

## Cryptographic Key Pinning & `v2.2` Revocation Advisory
- **Active Production Key:** All live responses from `orbitcompute.ai` are canonically serialized per **IETF RFC 8785 (JCS)** and signed via **ECDSA P-256 (`ES256`)** under **`kid: ocei-es256-global-v2.3`** stored in Cloudflare Secrets (`https://orbitcompute.ai/.well-known/jwks.json`).
- **Mandatory Client Pinning:** Verifiers MUST strictly pin `ocei-es256-global-v2.3` and reject unknown or revoked key IDs without falling back to `keys[0]`. Reference implementations: [`ocei_rfc8785.py`](./ocei_rfc8785.py) and [`sdk/ocei_router.py`](./sdk/ocei_router.py).
- **Revoked Key Advisory (`2026-11-28`):** Legacy bootstrap key `ocei-es256-global-v2.2` (used solely in initial ledger entries `seq 1–4`, Nov 19–20, 2026) originated from the public RFC 7515 Appendix A.3 example vector. It was permanently revoked and removed from `/.well-known/jwks.json` `keys[]`.

## Reporting a Vulnerability
- **Security Contact (RFC 9116):** `contact@orbitcompute.ai` (`https://orbitcompute.ai/.well-known/security.txt`)
- **Scope:** Signature verification flaws, RFC-8785 canonicalization mismatches, MCP/A2A protocol injection, parameter validation bypasses, or upstream telemetry poisoning.
- **Zero-Auth Read-Only Architecture:** All core oracle endpoints (`GET /v1/*`, `POST /mcp`, `POST /a2a`, `GET /metrics`) are stateless, read-only, and require zero user credentials or API keys.

## Request Binding, CORS & Read-Only MCP Security Policy (v2.4.0)

- **Strict Nonce Binding (`S2`):** Optional `X-Request-Nonce` headers and `nonce` query parameters are strictly validated against `^[A-Za-z0-9_-]{8,64}$` before signing; malformed or oversized strings are rejected with `HTTP 422` (RFC 9457) to prevent arbitrary-text signing or prompt-injection smuggling.
- **Origin Enforcement (`NEU-5` / `S10`):** State-changing `POST` and preflight `OPTIONS` requests on `/v1/consortium/inquiry` are origin-restricted to `https://orbitcompute.ai` and `https://api.orbitcompute.ai` and rate-limited. Read-only, zero-authentication public telemetry endpoints (`/v1/*`, `/mcp`, `/a2a`, `/metrics`) intentionally serve `Access-Control-Allow-Origin: *` to support browser-based verifiers, WebCrypto signature checks, and autonomous MCP clients without cookies or ambient credentials.
- **Legacy v2.2 Key Revocation (`K1`):** Key `ocei-es256-global-v2.2` (RFC 7515 Appendix A.3 example vector used on bootstrap ledger entries seq 1-4, Nov 19-20, 2026) is permanently revoked and excluded from `/.well-known/jwks.json` `keys[]`. Verifiers must strictly pin `kid: ocei-es256-global-v2.3`.
