#!/usr/bin/env python3
"""
OCEI v2.4.0 Zero-Dependency Python SDK & M2M Workload Router.
Supports live 4-hub spot electricity arbitrage (ERCOT, PJM Western Hub,
PJM Dominion VA, EPEX Europe + live ECB FX), Cloudflare D1 empirical TWAP
history, Tri-Track sensitivity (target/conservative/current_2026),
NOAA SOLAR-1 L1 lookahead, Turyshev Gamma & van Berkel roofline screening,
MCP 2025-06-18 (Tools, Resources & Prompts), strict IETF RFC-8785 (JCS)
SHA-256 verification, and pinned ECDSA P-256 (ES256) signature verification.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://orbitcompute.ai"
SDK_VERSION = "2.4.0"
CONCEPT_DOI = "10.5281/zenodo.24181719"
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


def _utf16_sort_key(s: str) -> List[int]:
    raw = s.encode("utf-16-be")
    return [int.from_bytes(raw[i : i + 2], "big") for i in range(0, len(raw), 2)]


def canonicalize_rfc8785(obj: Any) -> str:
    """Strict IETF RFC 8785 (JCS) canonical JSON serialization (UTF-16 sort + ES6 numbers)."""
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


def verify_state_hash(
    attested_payload: Dict[str, Any],
    verify_es256: bool = True,
    pinned_jwk: Dict[str, str] = PINNED_PUBLIC_JWK,
) -> Dict[str, Any]:
    """
    Independently recomputes SHA-256 over the strict RFC-8785 canonical payload,
    enforces key pinning to ocei-es256-global-v2.3 (rejecting revoked v2.2 test key),
    and verifies the ECDSA P-256 (ES256) signature when `cryptography` is installed.
    """
    att = attested_payload.get("attestation", {})
    expected_hash = att.get("state_hash_sha256", "")
    got_kid = att.get("key_id")
    expected_kid = pinned_jwk["kid"]
    pinned_key_match = got_kid == expected_kid

    unsigned = {k: v for k, v in attested_payload.items() if k != "attestation"}
    canonical_bytes = canonicalize_rfc8785(unsigned).encode("utf-8")
    computed_hash = hashlib.sha256(canonical_bytes).hexdigest()
    sha_ok = computed_hash == expected_hash

    es256_verified: Optional[bool] = None
    es256_note = "not_requested"
    if verify_es256:
        if not pinned_key_match:
            es256_verified = False
            es256_note = f"key_pinning_mismatch: expected {expected_kid}, got {got_kid}"
        elif att.get("algorithm") != "ES256":
            es256_verified = False
            es256_note = f"unsupported_algorithm: {att.get('algorithm')}"
        else:
            try:
                from cryptography.exceptions import InvalidSignature
                from cryptography.hazmat.primitives import hashes
                from cryptography.hazmat.primitives.asymmetric import ec
                from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

                x_int = int.from_bytes(_b64url_decode(pinned_jwk["x"]), "big")
                y_int = int.from_bytes(_b64url_decode(pinned_jwk["y"]), "big")
                pub_key = ec.EllipticCurvePublicNumbers(x_int, y_int, ec.SECP256R1()).public_key()
                raw_sig = _b64url_decode(att.get("signature", ""))
                if len(raw_sig) != 64:
                    es256_verified = False
                    es256_note = f"invalid_signature_length: {len(raw_sig)}"
                else:
                    der_sig = encode_dss_signature(
                        int.from_bytes(raw_sig[:32], "big"),
                        int.from_bytes(raw_sig[32:], "big"),
                    )
                    pub_key.verify(der_sig, canonical_bytes, ec.ECDSA(hashes.SHA256()))
                    es256_verified = True
                    es256_note = "verified_ecdsa_p256_pinned"
            except ImportError:
                es256_verified = None
                es256_note = "cryptography_not_installed_sha256_only"
            except InvalidSignature:
                es256_verified = False
                es256_note = "invalid_ecdsa_p256_signature"

    return {
        "sha256_match": sha_ok,
        "pinned_key_match": pinned_key_match,
        "es256_verified": es256_verified,
        "es256_status": es256_note,
        "computed_sha256": computed_hash,
        "expected_sha256": expected_hash,
        "key_id": got_kid,
        "pinned_kid": expected_kid,
        "algorithm": att.get("algorithm"),
        "jwks_uri": att.get("jwks_uri"),
    }


class OceiOracleClient:
    """Zero-auth M2M client for OrbitCompute.ai OCEI v2.4.0 Oracle."""

    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: float = 12.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        qs = ""
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                qs = "?" + urllib.parse.urlencode(clean)
        req = urllib.request.Request(
            f"{self.base_url}{path}{qs}",
            headers={"Accept": "application/json", "User-Agent": f"ocei-python-sdk/{SDK_VERSION}"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, body: Dict[str, Any]) -> Dict[str, Any]:
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": f"ocei-python-sdk/{SDK_VERSION}",
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_ocei_index(
        self,
        power_mw: float = 100,
        altitude_km: float = 650,
        beta_deg: float = 75,
        hw: str = "rubin_nvl72",
        launch_vehicle: str = "starship_v3",
        realism_mode: str = "target",
        loop_temp_c: float = 80,
        grid_price_usd_mwh: Optional[float] = None,
        grid_hub: str = "baseline",
        earth_capex_factor: float = 1.0,
        annual_attrition_pct: float = 0.0,
        comm_intensity_bits_per_flop: float = 1e-8,
        storm_mode: str = "live",
        compact: bool = False,
    ) -> Dict[str, Any]:
        return self._get(
            "/v1/index/ocei",
            {
                "power_mw": power_mw,
                "altitude_km": altitude_km,
                "beta_deg": beta_deg,
                "hw": hw,
                "launch_vehicle": launch_vehicle,
                "realism_mode": realism_mode,
                "loop_temp_c": loop_temp_c,
                "grid_price_usd_mwh": grid_price_usd_mwh,
                "grid_hub": grid_hub if grid_price_usd_mwh is None else None,
                "earth_capex_factor": earth_capex_factor,
                "annual_attrition_pct": annual_attrition_pct,
                "comm_intensity_bits_per_flop": comm_intensity_bits_per_flop,
                "storm_mode": storm_mode,
                "format": "compact" if compact else None,
            },
        )

    def get_live_grids(self) -> Dict[str, Any]:
        """Returns live ERCOT, PJM Western Hub, PJM Dominion VA, EPEX Europe + live ECB FX & min-hub routing."""
        return self._get("/v1/telemetry/live-grids")

    def get_history(self, hours: int = 24, limit: int = 48) -> Dict[str, Any]:
        """Returns Cloudflare D1 15-min empirical snapshots, 60m TWAP (4/4 cadence) & observed availability."""
        return self._get("/v1/telemetry/history", {"hours": hours, "limit": limit})

    def get_forecast_window(self) -> Dict[str, Any]:
        """Returns NOAA SOLAR-1 / GOES L1 solar-wind shockwave arrival lead time and stream provenance."""
        return self._get("/v1/telemetry/forecast-window")

    def get_historical_storms(self) -> Dict[str, Any]:
        """Returns direct NOAA event physics replay (Halloween 2003 29.5k pfu, May 2024 Gannon 149 pfu, Dec 2019 Min)."""
        return self._get("/v1/datasets/historical-storms")

    def get_arbitrage_dispatch(
        self,
        grid_price_usd_mwh: Optional[float] = None,
        grid_hub: str = "ercot",
        power_mw: float = 100,
        hw: str = "rubin_nvl72",
        launch_vehicle: str = "starship_v3",
        realism_mode: str = "target",
        storm_mode: str = "live",
    ) -> Dict[str, Any]:
        return self._get(
            "/v1/arbitrage/dispatch-signal",
            {
                "power_mw": power_mw,
                "grid_price_usd_mwh": grid_price_usd_mwh,
                "grid_hub": grid_hub if grid_price_usd_mwh is None else None,
                "hw": hw,
                "launch_vehicle": launch_vehicle,
                "realism_mode": realism_mode,
                "storm_mode": storm_mode,
            },
        )

    def solve_allocation(
        self,
        workload_type: str = "frontier_training",
        max_latency_ms: float = 45,
        grid_price_usd_mwh: Optional[float] = None,
        grid_hub: str = "baseline",
        comm_intensity_bits_per_flop: float = 1e-8,
        realism_mode: str = "target",
        storm_mode: str = "live",
    ) -> Dict[str, Any]:
        return self._get(
            "/v1/solve/workload-allocation",
            {
                "workload_type": workload_type,
                "max_latency_ms": max_latency_ms,
                "grid_price_usd_mwh": grid_price_usd_mwh,
                "grid_hub": grid_hub if grid_price_usd_mwh is None else None,
                "comm_intensity_bits_per_flop": comm_intensity_bits_per_flop,
                "realism_mode": realism_mode,
                "storm_mode": storm_mode,
            },
        )

    def simulate_batch(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Evaluates up to 50 parallel orbital compute scenarios in a single attested request."""
        return self._post("/v1/simulate/batch", {"scenarios": scenarios})

    def call_mcp_tool(self, tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Invokes any of the 4 OCEI v2.4 MCP tools over Streamable HTTP JSON-RPC 2.0."""
        rpc = self._post(
            "/mcp",
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": arguments or {}},
            },
        )
        res = rpc.get("result", {})
        if isinstance(res.get("structuredContent"), dict):
            return res["structuredContent"]
        content = res.get("content", [])
        if content and "text" in content[0]:
            return json.loads(content[0]["text"])
        return rpc

    def read_mcp_resource(self, uri: str = "ocei://spec/v2.4") -> Dict[str, Any]:
        """Reads any native OCEI v2.4 MCP Resource (ocei://spec/v2.4, telemetry/live, grids/live, crypto/jwks)."""
        return self._post("/mcp", {"jsonrpc": "2.0", "id": 2, "method": "resources/read", "params": {"uri": uri}})

    def get_mcp_prompt(self, name: str = "ocei_live_arbitrage", arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Fetches any native OCEI v2.4 MCP Prompt (ocei_live_arbitrage, ocei_multi_stack_diligence, ocei_physics_audit)."""
        return self._post("/mcp", {"jsonrpc": "2.0", "id": 3, "method": "prompts/get", "params": {"name": name, "arguments": arguments or {}}})


if __name__ == "__main__":
    client = OceiOracleClient()
    live = client.get_live_grids()
    check = verify_state_hash(live)
    assert check["sha256_match"] is True, f"SHA-256 mismatch: {check}"
    assert check["pinned_key_match"] is True, f"Key pinning mismatch: {check}"
    if check["es256_verified"] is not None:
        assert check["es256_verified"] is True, f"ES256 verification failed: {check}"
    print(json.dumps({"verification": check, "regional_routing": live.get("live_terrestrial_spot_grids", {}).get("regional_routing_summary")}, indent=2))
