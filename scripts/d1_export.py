#!/usr/bin/env python3
"""Export the click database (D1 `takhfidaty-clicks`) into backups/<UTC day>/.

Why: every page on the site can be rebuilt, and backup_snapshot.py keeps the
JSON state, but the click/visit database lives only inside Cloudflare. This
writes one gzipped SQL dump a day, next to the rest of the state, and proves the
dump before keeping it: the export API has to answer, the download has to carry
a CREATE TABLE, and the gzip has to read back byte for byte with the sha256 that
is printed.

The dump holds no personal data (no address, no cookie, no user id: see
workers/takhfidaty-go/src/index.js), so it is safe in a private repository.

Credentials come from the environment, never from this file:
  CLOUDFLARE_API_TOKEN   a token with D1:Read
  CLOUDFLARE_ACCOUNT_ID

Usage: python scripts/d1_export.py [repo-root]
"""

import gzip
import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

DB_ID = "bcce0238-3a31-4c5d-92c5-3e37b96e30f5"
DB_NAME = "takhfidaty-clicks"
KEEP_DAYS = 14
UA = "takhfidaty-d1-export/1"


def fail(message):
    print("FAIL  " + message)
    sys.exit(1)


def api(url, token, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=data,
        method="GET" if data is None else "POST",
        headers={
            "authorization": "Bearer " + token,
            "content-type": "application/json",
            "user-agent": UA,
        },
    )
    with urllib.request.urlopen(req, timeout=120) as res:
        return json.loads(res.read())


def main():
    token = (os.environ.get("CLOUDFLARE_API_TOKEN") or "").strip()
    account = (os.environ.get("CLOUDFLARE_ACCOUNT_ID") or "").strip()
    if not token or not account:
        fail("CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID must be set")
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    today = datetime.now(timezone.utc).date()
    day = today.isoformat()
    out_dir = os.path.join(root, "backups", day)
    os.makedirs(out_dir, exist_ok=True)

    url = (
        "https://api.cloudflare.com/client/v4/accounts/%s/d1/database/%s/export"
        % (account, DB_ID)
    )
    try:
        body = api(url, token, {"output_format": "file"})
    except Exception as err:
        fail("export request failed: %s" % err)
    if not body.get("success"):
        fail("export refused: %s" % (body.get("errors") or body)[:200])
    signed = (body.get("result") or {}).get("signed_url")
    if not signed:
        fail("export returned no download link")

    try:
        req = urllib.request.Request(signed, headers={"user-agent": UA})
        with urllib.request.urlopen(req, timeout=180) as res:
            raw = res.read()
    except Exception as err:
        fail("download failed: %s" % err)
    if b"CREATE TABLE" not in raw:
        fail("dump has no CREATE TABLE: %d bytes" % len(raw))

    path = os.path.join(out_dir, "d1-%s.sql.gz" % DB_NAME)
    with open(path, "wb") as fh:
        fh.write(gzip.compress(raw, 9))
    with gzip.open(path, "rb") as fh:
        back = fh.read()
    if back != raw:
        os.remove(path)
        fail("gzip did not read back byte for byte")

    # Keep a rolling window of dumps. Only the D1 files are pruned here; the
    # snapshot directories belong to backup_snapshot.py.
    cutoff = today - timedelta(days=KEEP_DAYS)
    pruned = 0
    for name in sorted(os.listdir(os.path.join(root, "backups"))):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", name):
            continue
        try:
            when = datetime.strptime(name, "%Y-%m-%d").date()
        except ValueError:
            continue
        if when >= cutoff:
            continue
        folder = os.path.join(root, "backups", name)
        for f in os.listdir(folder):
            if f.startswith("d1-") and f.endswith(".sql.gz"):
                os.remove(os.path.join(folder, f))
                pruned += 1

    print(
        "d1 export: db=%s day=%s bytes=%d gz_bytes=%d tables=%d statements=%d sha256=%s pruned=%d"
        % (
            DB_NAME,
            day,
            len(raw),
            os.path.getsize(path),
            raw.count(b"CREATE TABLE"),
            raw.count(b"INSERT INTO"),
            hashlib.sha256(raw).hexdigest()[:16],
            pruned,
        )
    )


if __name__ == "__main__":
    main()
