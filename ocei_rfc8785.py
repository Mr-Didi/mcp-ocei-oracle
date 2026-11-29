"""
OCEI v2.4.0 — Strict IETF RFC 8785 (JCS) Canonicalizer & Pinned ES256 Verifier.
Zero-fallback key pinning to active production key: ocei-es256-global-v2.3.
Verified bit-identical against Cloudflare Workers V8 ES6 / WebCrypto ES256.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
from typing import Any, Dict, Tuple

PINNED_KID = "ocei-es256-global-v2.3"
PINNED_PUBLIC_JWK = {
    "kty": "EC",
    "crv": "P-256",
    "x": "PN-ruwahxeIjGQdzEadgkGu2iD9aX65t6NVFoeG2Tt0",
    "y": "gBdcd-pDFNNSB1EslUwt2M3hTLLtQy4KrjxnISEDot4",
    "kid": PINNED_KID,
    "use": "sig",
    "alg": "ES256",
}


def _es6_float_str(f: float) -> str:
    if f == 0.0:
        return "0"
    if f < 0:
        return "-" + _es6_float_str(-f)
    s = repr(f)
    if "e" not in s and "E" not in s:
        return s[:-2] if s.endswith(".0") else s
    mant, exp_str = s.lower().split("e")
    exp = int(exp_str)
    digits = mant.replace(".", "").rstrip("0") or "0"
    n = exp + 1
    k = len(digits)
    if 0 < n <= 21:
        return digits + "0" * (n - k) if k <= n else digits[:n] + "." + digits[n:]
    if -6 < n <= 0:
        return "0." + "0" * (-n) + digits
    sign = "+" if exp >= 0 else "-"
    exp_abs = str(abs(exp))
    return f"{digits}e{sign}{exp_abs}" if k == 1 else f"{digits[0]}.{digits[1:]}e{sign}{exp_abs}"


def _es6_number_str(n: int | float) -> str:
    if isinstance(n, bool):
        return "true" if n else "false"
    if not math.isfinite(n):
        return "null"
    if n == 0:
        return "0"
    if isinstance(n, int):
        return _es6_float_str(float(n)) if abs(n) >= 10**21 else str(n)
    return _es6_float_str(float(n))


def _utf16_sort_key(s: str) -> list[int]:
    raw = s.encode("utf-16-be")
    return [int.from_bytes(raw[i : i + 2], "big") for i in range(0, len(raw), 2)]


def canonicalize_rfc8785(obj: Any) -> str:
    """Exact IETF RFC 8785 JSON Canonicalization Scheme (UTF-16 key sort + ES6 numbers)."""
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        return _es6_number_str(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, list):
        return "[" + ",".join(canonicalize_rfc8785(v) for v in obj) + "]"
    if isinstance(obj, dict):
        items = sorted(obj.items(), key=lambda kv: _utf16_sort_key(kv[0]))
        return "{" + ",".join(
            json.dumps(k, ensure_ascii=False) + ":" + canonicalize_rfc8785(v)
            for k, v in items
        ) + "}"
    raise TypeError(f"Unsupported type for RFC 8785 canonicalization: {type(obj)}")


def _b64url_decode(val: str) -> bytes:
    pad = "=" * ((4 - len(val) % 4) % 4)
    return base64.urlsafe_b64decode(val + pad)


def verify_attested_payload(
    payload: Dict[str, Any],
    pinned_jwk: Dict[str, str] = PINNED_PUBLIC_JWK,
) -> Tuple[bool, Dict[str, Any]]:
    """
    Verifies both RFC-8785 SHA-256 state_hash and pinned ECDSA P-256 (ES256) signature.
    Strictly rejects revoked/unpinned kids (e.g. legacy RFC-7515 ocei-es256-global-v2.2).
    Requires `cryptography` package for ECDSA verification.
    """
    att = payload.get("attestation")
    if not isinstance(att, dict):
        return False, {"error": "Missing attestation block"}

    expected_kid = pinned_jwk["kid"]
    got_kid = att.get("key_id")
    if got_kid != expected_kid:
        return False, {"error": f"Key pinning mismatch: expected {expected_kid}, got {got_kid}"}

    unsigned = {k: v for k, v in payload.items() if k != "attestation"}
    canonical_bytes = canonicalize_rfc8785(unsigned).encode("utf-8")
    computed_hash = hashlib.sha256(canonical_bytes).hexdigest()
    hash_ok = computed_hash == att.get("state_hash_sha256")
    if not hash_ok:
        return False, {
            "error": "RFC-8785 SHA-256 hash mismatch",
            "computed_hash": computed_hash,
            "claimed_hash": att.get("state_hash_sha256"),
        }

    if att.get("algorithm") != "ES256":
        return False, {"error": f"Unsupported algorithm: {att.get('algorithm')}"}

    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
    from cryptography.exceptions import InvalidSignature

    x_int = int.from_bytes(_b64url_decode(pinned_jwk["x"]), "big")
    y_int = int.from_bytes(_b64url_decode(pinned_jwk["y"]), "big")
    pub_key = ec.EllipticCurvePublicNumbers(x_int, y_int, ec.SECP256R1()).public_key()

    raw_sig = _b64url_decode(att["signature"])
    if len(raw_sig) != 64:
        return False, {"error": f"Invalid IEEE P1363 ES256 signature length: {len(raw_sig)}"}
    r = int.from_bytes(raw_sig[:32], "big")
    s = int.from_bytes(raw_sig[32:], "big")
    der_sig = encode_dss_signature(r, s)

    try:
        pub_key.verify(der_sig, canonical_bytes, ec.ECDSA(hashes.SHA256()))
        return True, {
            "verified": True,
            "pinned_kid": expected_kid,
            "state_hash_sha256": computed_hash,
        }
    except InvalidSignature:
        return False, {"error": "Invalid ECDSA P-256 signature", "state_hash_sha256": computed_hash}


if __name__ == "__main__":
    import urllib.request

    for ep in [
        "https://orbitcompute.ai/v1/index/ocei",
        "https://orbitcompute.ai/v1/index/ocei?format=compact",
        "https://orbitcompute.ai/v1/telemetry/forecast-window",
        "https://orbitcompute.ai/v1/telemetry/live-grids",
        "https://orbitcompute.ai/v1/datasets/historical-storms",
    ]:
        req = urllib.request.Request(
            ep,
            headers={
                "Accept": "application/json",
                "User-Agent": "OCEI-CI-Verifier/2.4 (+https://github.com/Mr-Didi/mcp-ocei-oracle)",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        ok, info = verify_attested_payload(data)
        print(f"{'PASS' if ok else 'FAIL'} | {ep} | {info}")
        assert ok, f"Verification failed on {ep}: {info}"
