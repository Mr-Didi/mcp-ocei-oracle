# Independent Cryptographic, Physics & Ledger Audit Verification (`OCEI™ v2.4`)

Any external auditor, credit committee, or autonomous agent can independently verify live `orbitcompute.ai` oracle responses, offline physics reproduction (`ocei_kernel.py`), and the immutable SHA-256 hash chain in `ledger/`.

## 1. Verify Live RFC-8785 + Pinned ECDSA P-256 (`ES256`) Signature (Browser / Node.js)

Strict key pinning to `ocei-es256-global-v2.3` (zero `keys[0]` fallback; rejects revoked legacy key `v2.2`):

```javascript
const PINNED_KID = "ocei-es256-global-v2.3";

function canonicalizeRFC8785(obj) {
  if (obj === null) return "null";
  if (typeof obj === "number") {
    if (!Number.isFinite(obj)) return "null";
    return Object.is(obj, -0) ? "0" : JSON.stringify(obj);
  }
  if (typeof obj !== "object") return JSON.stringify(obj);
  if (Array.isArray(obj)) {
    return "[" + obj.map((v) => (v === undefined ? "null" : canonicalizeRFC8785(v))).join(",") + "]";
  }
  const keys = Object.keys(obj).filter((k) => obj[k] !== undefined).sort();
  return "{" + keys.map((k) => JSON.stringify(k) + ":" + canonicalizeRFC8785(obj[k])).join(",") + "}";
}

async function auditLiveOracle() {
  const [payload, jwks] = await Promise.all([
    fetch("[https://orbitcompute.ai/v1/index/ocei?format=compact](https://orbitcompute.ai/v1/index/ocei?format=compact)").then((r) => r.json()),
    fetch("[https://orbitcompute.ai/.well-known/jwks.json](https://orbitcompute.ai/.well-known/jwks.json)").then((r) => r.json()),
  ]);
  const att = payload.attestation;
  if (!att || att.key_id !== PINNED_KID) {
    throw new Error(`Key pinning mismatch: expected ${PINNED_KID}, received ${att ? att.key_id : "none"}`);
  }
  const jwk = (jwks.keys || []).find((k) => k.kid === PINNED_KID);
  if (!jwk) throw new Error(`Pinned key ${PINNED_KID} not present in JWKS keys[]`);

  const unsigned = { ...payload };
  delete unsigned.attestation;
  const bytes = new TextEncoder().encode(canonicalizeRFC8785(unsigned));
  const pubKey = await crypto.subtle.importKey("jwk", jwk, { name: "ECDSA", namedCurve: "P-256" }, false, ["verify"]);

  const b64 = att.signature.replace(/-/g, "+").replace(/_/g, "/");
  const sig = Uint8Array.from(atob(b64 + "=".repeat((4 - (b64.length % 4)) % 4)), (c) => c.charCodeAt(0));
  const valid = await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, pubKey, sig, bytes);
  console.log({ valid, pinned_kid: PINNED_KID, state_hash_sha256: att.state_hash_sha256 });
}
auditLiveOracle();
```

## 2. Automated Python Verification (Live ES256 + Offline Physics Golden Masters)

Executed automatically on every push and daily via [`.github/workflows/ci-verify.yml`](./.github/workflows/ci-verify.yml):

```bash
pip install cryptography
python3 ocei_kernel.py       # Verifies 8 deterministic Golden-Master & NOAA historical storm vectors offline
python3 ocei_rfc8785.py      # Verifies strict RFC-8785 SHA-256 + pinned ES256 across 5 live endpoints
python3 sdk/ocei_router.py   # Smoke-tests the Python SDK + pinned verification
```

## 3. Verify Immutable GitHub Ledger Hash Chain (`ledger/20*.jsonl`)

Run locally with Python 3 (zero external packages):

```bash
python3 -c '
import glob, hashlib, json
prev = "GENESIS_OCEI_V2_2_DOI_10_5281_ZENODO_24181722"
count = 0
for path in sorted(glob.glob("ledger/20*.jsonl")):
    with open(path, encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)
            assert entry["prev_ledger_hash"] == prev, f"Chain break at seq {entry[\"sequence\"]}"
            core = {k: v for k, v in entry.items() if k != "ledger_entry_hash"}
            calc = hashlib.sha256(
                json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            ).hexdigest()
            assert calc == entry["ledger_entry_hash"], f"Hash mismatch at seq {entry[\"sequence\"]}"
            prev = entry["ledger_entry_hash"]
            count += 1
print(f"VERIFIED {count} IMMUTABLE LEDGER BLOCKS. HEAD={prev[:16]}...")
'
```

## 4. Ledger Provenance Epochs (Immutable — Never Retroactively Altered)

| Sequence Range | UTC Window | Schema / Key ID | Provenance Note |
| :--- | :--- | :--- | :--- |
| `seq 1 – 4` | `2026-11-19` to `2026-11-20` | `v2.2.0` / `ocei-es256-global-v2.2` | Bootstrap test epoch; signed with revoked RFC-7515 example key (unverified test bootstrap). |
| `seq 5 – 25` | `2026-11-21` to `2026-11-27` | `v2.3.0` / `ocei-es256-global-v2.3` | Production ES256 key active; 3 electricity hubs (`ERCOT`, `PJM West`, `EPEX`); pre-RTSW NOAA solar-wind migration. |
| `seq 26+` | `2026-11-28` onwards | `v2.4.0` / `ocei-es256-global-v2.3` | Full `v2.4.0` production standard: 6/6 live NOAA SOLAR-1 RTSW streams, 4 live electricity nodes (incl. `PJM Dominion Hub 35010337`), live ECB FX, min-hub routing, and pre-append ES256 gating. |

## 5. Key Rotation & Revocation Registry (`/.well-known/jwks.json`)

| Key ID (`kid`) | Status | Algorithm | Scope |
| :--- | :--- | :--- | :--- |
| `ocei-es256-global-v2.3` | **ACTIVE (Pinned)** | ECDSA P-256 (`ES256`) | Sole active verification key in `jwks.json` `keys[]` for all `v2.3.0+` / `v2.4.0` payloads |
| `ocei-es256-global-v2.2` | **REVOKED (Removed from `keys[]`)** | ECDSA P-256 (`ES256`) | Public RFC-7515 Appendix A.3 example vector; permanently excluded from `keys[]` on `2026-11-28` |
