#!/usr/bin/env python3
"""
OCEI v2.4 Direct Cloudflare REST API Backup (D1 -> R2)
- Pure Python stdlib (0 external dependencies)
- Supports both flat (result.signed_url) and nested (result.result.signed_url) D1 export schemas
- Computes SHA-256 + gzip -9 -> uploads .sql.gz and .sha256 to R2 via REST API
"""
import gzip
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "12e6e01db00526d8a5613245c645f7ce").strip()
DATABASE_ID = os.environ.get("CLOUDFLARE_D1_DATABASE_ID", "a069a54a-ba99-4dac-9d61-a4911d9eb7d5").strip()
BUCKET_NAME = os.environ.get("CLOUDFLARE_R2_BUCKET", "ocei-archive").strip()
API_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()


def cf_request(method: str, url: str, body=None, content_type: str = "application/json") -> bytes:
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "User-Agent": "OCEI-D1-Backup/2.4",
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
        print(f"[poll {attempt}] D1 export status={status} bookmark={bookmark} keys={list(res.keys())}")
        if status == "error":
            raise RuntimeError(f"D1 export returned status=error: {json.dumps(res)}")
        time.sleep(2)
    if not signed_url:
        raise RuntimeError(f"D1 export timed out without signed_url. Last response: {json.dumps(last_res)}")
    req = urllib.request.Request(signed_url, headers={"User-Agent": "OCEI-D1-Backup/2.4"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        sql_bytes = resp.read()
    if len(sql_bytes) < 100:
        raise RuntimeError(f"Exported SQL unexpectedly small: {len(sql_bytes)} bytes")
    return sql_bytes


def upload_r2_object(key: str, data: bytes, content_type: str) -> None:
    encoded_key = urllib.parse.quote(key, safe="/")
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/r2/buckets/{BUCKET_NAME}/objects/{encoded_key}"
    cf_request("PUT", url, body=data, content_type=content_type)


def main():
    if not API_TOKEN:
        print("CLOUDFLARE_API_TOKEN is empty — skipping D1 backup.")
        sys.exit(0)
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    ym = now.strftime("%Y/%m")
    sql_bytes = export_d1_sql()
    sql_sha = hashlib.sha256(sql_bytes).hexdigest()
    gz_bytes = gzip.compress(sql_bytes, compresslevel=9)
    gz_key = f"d1-backups/{ym}/ocei-d1-{day}.sql.gz"
    sha_key = f"d1-backups/{ym}/ocei-d1-{day}.sql.sha256"
    sha_line = f"{sql_sha}  ocei-d1-{day}.sql\n".encode("utf-8")
    upload_r2_object(gz_key, gz_bytes, "application/gzip")
    upload_r2_object(sha_key, sha_line, "text/plain; charset=utf-8")
    print(json.dumps({
        "status": "ok",
        "day_utc": day,
        "sql_bytes": len(sql_bytes),
        "gzip_bytes": len(gz_bytes),
        "sql_sha256": sql_sha,
        "r2_gz_key": gz_key,
        "r2_sha_key": sha_key,
    }, indent=2))


if __name__ == "__main__":
    main()
