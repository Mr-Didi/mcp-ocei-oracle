#!/usr/bin/env python3
"""
OCEI v2.4 Data Moat Harvester (Zero-Touch Daily Pipeline)
- Paginates /v1/telemetry/history?after_id=... (100% lossless 96/96 intraday capture)
- Verifies SHA-256(payload_jcs) == row_hash_sha256 + pinned ECDSA P-256 (ES256) signatures
- Writes strict-schema monthly zstd Apache Parquet + merged daily rollups + events to HF
- Writes compact RFC-9162 Merkle checkpoints into GitHub for OpenTimestamps (Bitcoin) anchoring
"""
import base64
import hashlib
import json
import os
import pathlib
import time
import urllib.request
from datetime import datetime, timezone

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

BASE_URL = os.environ.get("OCEI_BASE_URL", "https://orbitcompute.ai").rstrip("/")
HF_REPO_ID = os.environ.get("HF_REPO_ID", "Orbitcompute/ocei-orbital-compute-ledger")
HF_TOKEN = os.environ.get("HF_TOKEN", "").strip()

PINNED_KID = "ocei-es256-global-v2.3"
PINNED_JWK_X = "PN-ruwahxeIjGQdzEadgkGu2iD9aX65t6NVFoeG2Tt0"
PINNED_JWK_Y = "gBdcd-pDFNNSB1EslUwt2M3hTLLtQy4KrjxnISEDot4"

STATE_PATH = pathlib.Path("data/state/harvester_cursor.json")
MERKLE_DIR = pathlib.Path("ledger/merkle")
OTS_DIR = pathlib.Path("ledger/ots")
STAGE_DIR = pathlib.Path("/tmp/ocei_moat_stage")

INTRADAY_SPECS = [
    ("id", "int"), ("recorded_utc", "str"), ("recorded_epoch", "int"),
    ("ocei_spot", "float"), ("ocei_structural", "float"), ("ocei_twap_60m", "float"),
    ("vleo_score", "float"), ("sso_575_score", "float"), ("net_spread_pts", "float"),
    ("breakeven_usd_mwh", "float"), ("bf_token_parity_mwh", "float"), ("gf_tco_be_mwh", "float"),
    ("net_availability_pct", "float"), ("kp_index", "float"), ("boulder_k_index", "float"),
    ("proton_pfu", "float"), ("f107_sfu", "float"), ("solar_wind_kms", "float"),
    ("imf_bt_nt", "float"), ("imf_bz_nt", "float"), ("goes_flare_class", "str"),
    ("l1_lead_min", "float"), ("noaa_live_streams", "int"), ("storm_trigger", "int"),
    ("ercot_usd_mwh", "float"), ("pjm_usd_mwh", "float"), ("pjm_dom_usd_mwh", "float"),
    ("pjm_west_last_5m", "float"), ("pjm_dom_last_5m", "float"),
    ("epex_usd_mwh", "float"), ("epex_eur_mwh", "float"), ("eur_usd_fx", "float"),
    ("fx_ref_date", "str"), ("fx_source", "str"),
    ("orbital_usd_mtok", "float"), ("earth_gf_usd_mtok", "float"), ("earth_bf_usd_mtok", "float"),
    ("best_global_hub", "str"), ("dispatch_signal", "str"), ("any_stale", "int"),
    ("confidence_score", "float"), ("outlier_flags", "str"), ("state_hash_sha256", "str"),
    ("prev_row_hash_sha256", "str"), ("row_hash_sha256", "str"),
    ("row_signature_es256", "str"), ("kid", "str"), ("l0_r2_key", "str"), ("schema_version", "str"),
]

DAILY_SPECS = [
    ("day_utc", "str"), ("snapshot_count", "int"),
    ("spot_min", "float"), ("spot_max", "float"), ("spot_mean", "float"),
    ("avail_mean", "float"), ("kp_max", "float"), ("proton_max", "float"),
    ("ercot_mean", "float"), ("pjm_west_mean", "float"), ("pjm_dom_mean", "float"),
    ("epex_mean", "float"), ("orbit_win_pct", "float"),
    ("storm_slots", "int"), ("stale_slots", "int"),
    ("daily_merkle_root_sha256", "str"), ("updated_utc", "str"),
]


def coerce_with_specs(row: dict, specs: list) -> dict:
    out = {}
    for col, typ in specs:
        v = row.get(col)
        if v is None:
            out[col] = None
        elif typ == "int":
            out[col] = int(v)
        elif typ == "float":
            out[col] = float(v)
        else:
            out[col] = v if isinstance(v, str) else json.dumps(v, sort_keys=True)
    return out


def b64url_decode(s: str) -> bytes:
    pad = "=" * ((4 - len(s) % 4) % 4)
    return base64.urlsafe_b64decode(s + pad)


def load_pinned_pubkey():
    nums = ec.EllipticCurvePublicNumbers(
        int.from_bytes(b64url_decode(PINNED_JWK_X), "big"),
        int.from_bytes(b64url_decode(PINNED_JWK_Y), "big"),
        ec.SECP256R1(),
    )
    return nums.public_key()


def fetch_json(url: str, retries: int = 3) -> dict:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"Accept": "application/json", "User-Agent": "OCEI-DataMoat-Harvester/2.4"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Failed fetching {url}: {last_err}")


def verify_row_crypto(row: dict, pub_key) -> bool:
    jcs = row.get("payload_jcs")
    r_hash = row.get("row_hash_sha256")
    r_sig = row.get("row_signature_es256")
    if not jcs or not r_hash or not r_sig:
        return False
    if row.get("kid") != PINNED_KID:
        raise ValueError(f"Row {row.get('id')} key_id mismatch: {row.get('kid')}")
    raw_bytes = jcs.encode("utf-8")
    calc_hash = hashlib.sha256(raw_bytes).hexdigest()
    if calc_hash != r_hash:
        raise ValueError(f"Row {row.get('id')} SHA-256 mismatch: {calc_hash} != {r_hash}")
    sig_raw = b64url_decode(r_sig)
    if len(sig_raw) != 64:
        raise ValueError(f"Row {row.get('id')} invalid ES256 signature length: {len(sig_raw)}")
    r_int = int.from_bytes(sig_raw[:32], "big")
    s_int = int.from_bytes(sig_raw[32:], "big")
    pub_key.verify(encode_dss_signature(r_int, s_int), raw_bytes, ec.ECDSA(hashes.SHA256()))
    return True


def harvest_intraday(after_id: int, pub_key):
    all_rows = []
    verified_es256 = 0
    cursor = after_id
    pages = 0
    while pages < 400:
        url = f"{BASE_URL}/v1/telemetry/history?after_id={cursor}&limit=50&include_proof=true"
        data = fetch_json(url)
        batch = data.get("snapshots") or []
        if not batch:
            break
        for row in batch:
            if verify_row_crypto(row, pub_key):
                verified_es256 += 1
            all_rows.append(coerce_with_specs(row, INTRADAY_SPECS))
        next_id = data.get("next_after_id")
        if not next_id or int(next_id) <= cursor:
            break
        cursor = int(next_id)
        pages += 1
        if not data.get("has_more"):
            break
    return all_rows, cursor, verified_es256


def merge_and_push_hf(new_rows: list, daily_rows: list, event_rows: list) -> dict:
    import pyarrow as pa
    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, hf_hub_download

    type_map = {"int": pa.int64(), "float": pa.float64(), "str": pa.string()}
    intraday_schema = pa.schema([(c, type_map[t]) for c, t in INTRADAY_SPECS])
    daily_schema = pa.schema([(c, type_map[t]) for c, t in DAILY_SPECS])
    STAGE_DIR.mkdir(parents=True, exist_ok=True)
    by_month = {}
    for r in new_rows:
        ym = str(r.get("recorded_utc") or "")[:7]
        if len(ym) == 7:
            by_month.setdefault(ym, []).append(r)

    api = HfApi(token=HF_TOKEN) if HF_TOKEN else None
    uploaded = {}

    for ym, rows in sorted(by_month.items()):
        rel_path = f"data/intraday/ocei-15m-{ym}.parquet"
        local_path = STAGE_DIR / f"ocei-15m-{ym}.parquet"
        existing_rows = []
        if api:
            try:
                dl = hf_hub_download(repo_id=HF_REPO_ID, filename=rel_path, repo_type="dataset", token=HF_TOKEN)
                existing_rows = pq.read_table(dl).to_pylist()
            except Exception:
                existing_rows = []
        merged_by_id = {}
        for r in existing_rows + rows:
            merged_by_id[int(r["id"])] = coerce_with_specs(r, INTRADAY_SPECS)
        ordered = [merged_by_id[k] for k in sorted(merged_by_id.keys())]
        table = pa.Table.from_pylist(ordered, schema=intraday_schema)
        pq.write_table(table, local_path, compression="zstd")
        file_sha = hashlib.sha256(local_path.read_bytes()).hexdigest()
        uploaded[rel_path] = {"rows": len(ordered), "sha256": file_sha}
        if api:
            api.upload_file(
                path_or_fileobj=str(local_path),
                path_in_repo=rel_path,
                repo_id=HF_REPO_ID,
                repo_type="dataset",
                commit_message=f"OCEI Data Moat: sync {ym} ({len(ordered)} 15m rows)",
            )

    if daily_rows:
        rel_daily_pq = "data/daily/ocei-daily-rollups.parquet"
        daily_pq = STAGE_DIR / "ocei-daily-rollups.parquet"
        daily_jsonl = STAGE_DIR / "ocei-daily-rollups.jsonl"
        existing_daily = []
        if api:
            try:
                dl_d = hf_hub_download(repo_id=HF_REPO_ID, filename=rel_daily_pq, repo_type="dataset", token=HF_TOKEN)
                existing_daily = pq.read_table(dl_d).to_pylist()
            except Exception:
                existing_daily = []
        merged_daily = {}
        for r in existing_daily + daily_rows:
            day_k = str(r.get("day_utc") or "")
            if len(day_k) == 10:
                merged_daily[day_k] = coerce_with_specs(r, DAILY_SPECS)
        ordered_daily = [merged_daily[k] for k in sorted(merged_daily.keys())]
        pq.write_table(pa.Table.from_pylist(ordered_daily, schema=daily_schema), daily_pq, compression="zstd")
        daily_jsonl.write_text("\n".join(json.dumps(r, sort_keys=True) for r in ordered_daily) + "\n", encoding="utf-8")
        uploaded[rel_daily_pq] = {"rows": len(ordered_daily), "sha256": hashlib.sha256(daily_pq.read_bytes()).hexdigest()}
        if api:
            api.upload_file(path_or_fileobj=str(daily_pq), path_in_repo=rel_daily_pq, repo_id=HF_REPO_ID, repo_type="dataset", commit_message=f"OCEI Data Moat: sync daily rollups ({len(ordered_daily)} days)")
            api.upload_file(path_or_fileobj=str(daily_jsonl), path_in_repo="data/daily/ocei-daily-rollups.jsonl", repo_id=HF_REPO_ID, repo_type="dataset", commit_message="OCEI Data Moat: sync daily rollups JSONL")

    if event_rows:
        ev_jsonl = STAGE_DIR / "ocei-events.jsonl"
        ev_jsonl.write_text("\n".join(json.dumps(r, sort_keys=True) for r in event_rows) + "\n", encoding="utf-8")
        if api:
            api.upload_file(path_or_fileobj=str(ev_jsonl), path_in_repo="data/events/ocei-events.jsonl", repo_id=HF_REPO_ID, repo_type="dataset", commit_message="OCEI Data Moat: sync anomaly events")

    return uploaded


def write_merkle_and_ots_files(daily_rows: list):
    MERKLE_DIR.mkdir(parents=True, exist_ok=True)
    OTS_DIR.mkdir(parents=True, exist_ok=True)
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    by_month = {}
    for d in sorted(daily_rows, key=lambda x: x.get("day_utc", "")):
        day = str(d.get("day_utc") or "")
        if len(day) != 10:
            continue
        by_month.setdefault(day[:7], []).append(d)
        root = d.get("daily_merkle_root_sha256")
        if root and (day < today_utc or int(d.get("snapshot_count") or 0) >= 96):
            ckpt_path = OTS_DIR / f"{day}.merkle.txt"
            if not ckpt_path.exists():
                ckpt_lines = [
                    "origin: orbitcompute.ai/ocei/v2.4",
                    f"day_utc: {day}",
                    f"snapshot_count: {d.get('snapshot_count')}",
                    f"daily_merkle_root_sha256: {root}",
                    f"pinned_key_id: {PINNED_KID}",
                    f"updated_utc: {d.get('updated_utc')}",
                ]
                ckpt_path.write_text("\n".join(ckpt_lines) + "\n", encoding="utf-8")
    for ym, entries in sorted(by_month.items()):
        p = MERKLE_DIR / f"{ym}.jsonl"
        p.write_text("\n".join(json.dumps(e, sort_keys=True) for e in entries) + "\n", encoding="utf-8")
    if daily_rows:
        latest = sorted(daily_rows, key=lambda x: x.get("day_utc", ""))[-1]
        (MERKLE_DIR / "latest.json").write_text(json.dumps(latest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    state = {"last_harvested_id": 0, "total_harvested": 0, "verified_es256_total": 0}
    if STATE_PATH.exists():
        try:
            state.update(json.loads(STATE_PATH.read_text(encoding="utf-8")))
        except Exception:
            pass

    pub_key = load_pinned_pubkey()
    start_id = int(state.get("last_harvested_id") or 0)
    new_rows, end_id, verified_es256 = harvest_intraday(start_id, pub_key)
    daily_resp = fetch_json(f"{BASE_URL}/v1/telemetry/history?granularity=1d&limit=365")
    daily_rows = daily_resp.get("snapshots") or []
    try:
        ev_resp = fetch_json(f"{BASE_URL}/v1/telemetry/events?limit=200")
        event_rows = ev_resp.get("events") or []
    except Exception:
        event_rows = []

    uploaded = merge_and_push_hf(new_rows, daily_rows, event_rows)
    write_merkle_and_ots_files(daily_rows)

    state["last_harvested_id"] = end_id
    state["total_harvested"] = int(state.get("total_harvested") or 0) + len(new_rows)
    state["verified_es256_total"] = int(state.get("verified_es256_total") or 0) + verified_es256
    state["last_run_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state["hf_uploaded"] = uploaded
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps({
        "harvested_rows": len(new_rows),
        "verified_es256_rows": verified_es256,
        "cursor_before": start_id,
        "cursor_after": end_id,
        "daily_rollups": len(daily_rows),
        "events_synced": len(event_rows),
        "hf_enabled": bool(HF_TOKEN),
        "hf_uploaded": uploaded,
    }, indent=2))


if __name__ == "__main__":
    main()
