#!/usr/bin/env python3
"""
OCEI v2.4 Offsite Vault & Daily L0 Packer (Cloudflare R2 + Backblaze B2)
1. Exports full D1 SQLite database -> uploads daily + monthly .sql.gz/.sha256 to R2 AND Backblaze B2
2. Packs yesterday's 96 raw R2 L0 bundles (l0/YYYY/MM/DD/*.json.gz) into one LZMA .tar.xz archive
   (decompresses inner gzip so LZMA deduplicates across 24h windows -> ~86% size reduction, 100% lossless)
   and mirrors the .tar.xz + .sha256 to BOTH R2 (l0pack/) AND Backblaze B2 (l0pack/)
3. Zero destructive operations: never deletes raw files; retention is handled cleanly via Lifecycle Rules
"""
import gzip
import hashlib
import io
import json
import os
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "12e6e01db00526d8a5613245c645f7ce").strip()
DATABASE_ID = os.environ.get("CLOUDFLARE_D1_DATABASE_ID", "a069a54a-ba99-4dac-9d61-a4911d9eb7d5").strip()
BUCKET_NAME = os.environ.get("CLOUDFLARE_R2_BUCKET", "ocei-archive").strip()
API_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()

B2_KEY_ID = os.environ.get("B2_KEY_ID", "").strip()
B2_APP_KEY = os.environ.get("B2_APP_KEY", "").strip()
B2_ENDPOINT_RAW = os.environ.get("B2_ENDPOINT", "").strip()
B2_BUCKET = os.environ.get("B2_BUCKET", "").strip()


def normalize_b2_endpoint(raw: str):
    ep = raw.strip().rstrip("/")
    if not ep:
        return "", "us-east-005"
    if not ep.startswith("http://") and not ep.startswith("https://"):
        ep = "https://" + ep
    host = urllib.parse.urlparse(ep).hostname or ""
    parts = host.split(".")
    region = parts[1] if len(parts) >= 3 and parts[0] == "s3" else "us-east-005"
    return ep, region


def make_b2_client():
    if not (B2_KEY_ID and B2_APP_KEY and B2_ENDPOINT_RAW and B2_BUCKET):
        return None
    import boto3
    from botocore.config import Config

    endpoint_url, region_name = normalize_b2_endpoint(B2_ENDPOINT_RAW)
    try:
        cfg = Config(
            signature_version="s3v4",
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
            retries={"max_attempts": 3, "mode": "standard"},
        )
    except TypeError:
        cfg = Config(signature_version="s3v4", retries={"max_attempts": 3, "mode": "standard"})
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        region_name=region_name,
        aws_access_key_id=B2_KEY_ID,
        aws_secret_access_key=B2_APP_KEY,
        config=cfg,
    )


def b2_key_exists(s3, key: str) -> bool:
    try:
        s3.head_object(Bucket=B2_BUCKET, Key=key)
        return True
    except Exception:
        return False


def b2_put_bytes(s3, key: str, data: bytes, content_type: str) -> None:
    s3.put_object(Bucket=B2_BUCKET, Key=key, Body=data, ContentType=content_type)


def cf_request(method: str, url: str, body=None, content_type: str = "application/json") -> bytes:
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "User-Agent": "OCEI-Offsite-Vault/2.4",
    }
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read()
    except urllib.error.HTTPError as err:
        err_body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Cloudflare API {method} {url} -> HTTP {err.code}: {err_body}") from err


def extract_signed_url(res: dict):
    if not isinstance(res, dict):
        return None
    if res.get("signed_url"):
        return res["signed_url"]
    nested = res.get("result")
    if isinstance(nested, dict) and nested.get("signed_url"):
        return nested["signed_url"]
    return None


def export_d1_sql() -> bytes:
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/d1/database/{DATABASE_ID}/export"
    bookmark = None
    signed_url = None
    last_res = None
    for attempt in range(1, 31):
        payload = {"output_format": "polling"}
        if bookmark:
            payload["current_bookmark"] = bookmark
        raw = cf_request("POST", url, json.dumps(payload).encode("utf-8"))
        data = json.loads(raw.decode("utf-8"))
        if not data.get("success"):
            raise RuntimeError(f"D1 export failed: {json.dumps(data)}")
        res = data.get("result") or {}
        last_res = res
        if res.get("at_bookmark"):
            bookmark = res["at_bookmark"]
        signed_url = extract_signed_url(res)
        if signed_url:
            break
        status = res.get("status", "unknown")
        print(f"[poll {attempt}] D1 export status={status} bookmark={bookmark}")
        if status == "error":
            raise RuntimeError(f"D1 export returned status=error: {json.dumps(res)}")
        time.sleep(2)
    if not signed_url:
        raise RuntimeError(f"D1 export timed out without signed_url. Last response: {json.dumps(last_res)}")
    req = urllib.request.Request(signed_url, headers={"User-Agent": "OCEI-Offsite-Vault/2.4"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        sql_bytes = resp.read()
    if len(sql_bytes) < 100:
        raise RuntimeError(f"Exported SQL unexpectedly small: {len(sql_bytes)} bytes")
    return sql_bytes


def r2_put_object(key: str, data: bytes, content_type: str) -> None:
    encoded_key = urllib.parse.quote(key, safe="/")
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/r2/buckets/{BUCKET_NAME}/objects/{encoded_key}"
    cf_request("PUT", url, body=data, content_type=content_type)


def r2_get_object(key: str) -> bytes:
    encoded_key = urllib.parse.quote(key, safe="/")
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/r2/buckets/{BUCKET_NAME}/objects/{encoded_key}"
    return cf_request("GET", url, body=None, content_type="")


def extract_r2_keys(data: dict) -> list:
    res = data.get("result")
    items = []
    if isinstance(res, list):
        items = res
    elif isinstance(res, dict):
        items = res.get("objects") or res.get("keys") or []
    return [str(o.get("key")) for o in items if isinstance(o, dict) and o.get("key")]


def r2_list_prefix(prefix: str) -> list:
    keys = []
    cursor = None
    for _ in range(20):
        qs = {"prefix": prefix, "per_page": "1000"}
        if cursor:
            qs["cursor"] = cursor
        url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/r2/buckets/{BUCKET_NAME}/objects?{urllib.parse.urlencode(qs)}"
        raw = cf_request("GET", url, body=None, content_type="")
        data = json.loads(raw.decode("utf-8"))
        if not data.get("success"):
            raise RuntimeError(f"R2 list failed for {prefix}: {json.dumps(data)}")
        keys.extend(extract_r2_keys(data))
        rinfo = data.get("result_info") or {}
        if not rinfo.get("is_truncated") or not rinfo.get("cursor"):
            break
        cursor = rinfo["cursor"]
    return sorted(set(keys))


def build_tar_xz_from_l0_items(items: list) -> bytes:
    out_buf = io.BytesIO()
    with tarfile.open(fileobj=out_buf, mode="w:xz", preset=6) as tf:
        for arcname, raw_bytes in items:
            ti = tarfile.TarInfo(name=arcname)
            ti.size = len(raw_bytes)
            ti.mtime = 0
            tf.addfile(ti, io.BytesIO(raw_bytes))
    return out_buf.getvalue()


def pack_yesterday_l0(now_utc: datetime, s3) -> dict:
    yday = now_utc - timedelta(days=1)
    y_str = yday.strftime("%Y-%m-%d")
    y_ym = yday.strftime("%Y/%m")
    l0_prefix = f"l0/{yday.strftime('%Y/%m/%d')}/"
    pack_key = f"l0pack/{y_ym}/ocei-l0-{y_str}.tar.xz"
    pack_sha_key = f"l0pack/{y_ym}/ocei-l0-{y_str}.tar.xz.sha256"

    if s3 and b2_key_exists(s3, pack_key):
        return {"day_utc": y_str, "status": "already_packed_on_b2", "pack_key": pack_key}

    r2_keys = [k for k in r2_list_prefix(l0_prefix) if k.endswith(".json.gz")]
    if not r2_keys:
        return {"day_utc": y_str, "status": "no_l0_objects_found", "prefix": l0_prefix}

    raw_items = []
    source_gz_bytes = 0
    for k in r2_keys:
        gz_data = r2_get_object(k)
        source_gz_bytes += len(gz_data)
        json_bytes = gzip.decompress(gz_data)
        base_name = k.rsplit("/", 1)[-1]
        inner_name = base_name[:-3] if base_name.endswith(".gz") else base_name
        raw_items.append((inner_name, json_bytes))

    tar_xz_bytes = build_tar_xz_from_l0_items(raw_items)
    pack_sha = hashlib.sha256(tar_xz_bytes).hexdigest()
    sha_line = f"{pack_sha}  ocei-l0-{y_str}.tar.xz\n".encode("utf-8")

    r2_put_object(pack_key, tar_xz_bytes, "application/x-xz")
    r2_put_object(pack_sha_key, sha_line, "text/plain; charset=utf-8")
    b2_mirrored = False
    if s3:
        b2_put_bytes(s3, pack_key, tar_xz_bytes, "application/x-xz")
        b2_put_bytes(s3, pack_sha_key, sha_line, "text/plain; charset=utf-8")
        b2_mirrored = True

    ratio = round((1.0 - len(tar_xz_bytes) / max(1, source_gz_bytes)) * 100.0, 1)
    return {
        "day_utc": y_str,
        "status": "packed_and_mirrored",
        "files_packed": len(raw_items),
        "source_gzip_bytes": source_gz_bytes,
        "tar_xz_bytes": len(tar_xz_bytes),
        "extra_savings_vs_gzip_pct": ratio,
        "pack_sha256": pack_sha,
        "pack_key": pack_key,
        "b2_mirrored": b2_mirrored,
    }


def main():
    if not API_TOKEN:
        print("CLOUDFLARE_API_TOKEN is empty — skipping backup.")
        sys.exit(0)
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    ym_slash = now.strftime("%Y/%m")
    ym_dash = now.strftime("%Y-%m")
    s3 = make_b2_client()

    # 1. Full D1 SQLite Export -> R2 + Backblaze B2 (daily + monthly immutable milestone)
    sql_bytes = export_d1_sql()
    sql_sha = hashlib.sha256(sql_bytes).hexdigest()
    gz_bytes = gzip.compress(sql_bytes, compresslevel=9)
    sha_line = f"{sql_sha}  ocei-d1-{day}.sql\n".encode("utf-8")

    daily_gz_key = f"d1-backups/daily/{ym_slash}/ocei-d1-{day}.sql.gz"
    daily_sha_key = f"d1-backups/daily/{ym_slash}/ocei-d1-{day}.sql.sha256"
    r2_put_object(daily_gz_key, gz_bytes, "application/gzip")
    r2_put_object(daily_sha_key, sha_line, "text/plain; charset=utf-8")

    b2_d1_keys = []
    if s3:
        b2_put_bytes(s3, daily_gz_key, gz_bytes, "application/gzip")
        b2_put_bytes(s3, daily_sha_key, sha_line, "text/plain; charset=utf-8")
        b2_d1_keys.append(daily_gz_key)

    monthly_gz_key = f"d1-backups/monthly/ocei-d1-{ym_dash}.sql.gz"
    monthly_sha_key = f"d1-backups/monthly/ocei-d1-{ym_dash}.sql.sha256"
    write_monthly = (now.day == 1) or (s3 is not None and not b2_key_exists(s3, monthly_gz_key))
    if write_monthly:
        r2_put_object(monthly_gz_key, gz_bytes, "application/gzip")
        r2_put_object(monthly_sha_key, sha_line, "text/plain; charset=utf-8")
        if s3:
            b2_put_bytes(s3, monthly_gz_key, gz_bytes, "application/gzip")
            b2_put_bytes(s3, monthly_sha_key, sha_line, "text/plain; charset=utf-8")
            b2_d1_keys.append(monthly_gz_key)

    # 2. Pack yesterday's L0 raw archive into .tar.xz -> R2 l0pack/ + Backblaze B2 l0pack/
    l0_result = pack_yesterday_l0(now, s3)

    print(json.dumps({
        "status": "ok",
        "day_utc": day,
        "d1_sql_bytes": len(sql_bytes),
        "d1_gzip_bytes": len(gz_bytes),
        "d1_sql_sha256": sql_sha,
        "r2_daily_key": daily_gz_key,
        "monthly_snapshot_written": write_monthly,
        "b2_enabled": bool(s3),
        "b2_d1_keys": b2_d1_keys,
        "l0_daily_pack": l0_result,
    }, indent=2))


if __name__ == "__main__":
    main()
