#!/usr/bin/env python3
"""Write one restorable snapshot of everything the site cannot rebuild itself.

Why: the pages are regenerated every night from the deals feed, so the site can
always rebuild its HTML. What it cannot rebuild is the *state*: the live feed as
it looked that day, the affiliate/archive/page-hash files the generators read,
and the click database. This writes all of it into backups/<UTC day>/, gzipped,
with a manifest that records the size and the sha256 of every file so a restore
can be checked instead of hoped for.

Snapshots older than KEEP_DAYS are deleted in the same run, so the repository
holds a rolling month and nothing else.

Usage:
    python scripts/backup_snapshot.py [repo-root]
"""

import gzip
import hashlib
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

FEED = "https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json"
SITE = "https://takhfidaty.pages.dev"
KEEP_DAYS = 30
UA = "takhfidaty-backup/1.0 (+https://takhfidaty.pages.dev)"

REPO_FILES = [
    "data/affiliate.json",
    "data/archive.json",
    "data/images.json",
    "data/page-hashes.json",
    "site/data/deals-index.json",
]


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={"user-agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    out = os.path.join(root, "backups", day)
    os.makedirs(out, exist_ok=True)

    sources = []

    for name, url in (("deals.json", FEED), ("sitemap.xml", SITE + "/sitemap.xml")):
        try:
            sources.append((name, fetch(url)))
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as exc:
            print("WARN could not fetch %s: %s" % (url, exc))

    for rel in REPO_FILES:
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            print("WARN missing %s" % rel)
            continue
        with open(path, "rb") as fh:
            sources.append((os.path.basename(rel), fh.read()))

    # A D1 export written by the workflow step just before this one.
    for name in os.listdir(out):
        if name.endswith(".sql"):
            with open(os.path.join(out, name), "rb") as fh:
                sources.append((name, fh.read()))
            os.remove(os.path.join(out, name))

    # d1_export.py writes its dump already gzipped. Keep the file as it is, but
    # record it in the manifest: a manifest that skips the one file holding the
    # click database is not a manifest of this day's backup.
    already_gz = []
    for name in sorted(os.listdir(out)):
        if name.endswith(".sql.gz"):
            with open(os.path.join(out, name), "rb") as fh:
                already_gz.append((name, fh.read()))

    if not sources:
        print("nothing to back up - refusing to write an empty snapshot")
        return 1

    manifest = {"created_at": now.isoformat(timespec="seconds"), "day": day, "files": {}}

    for name, blob in sources:
        gz_name = name + ".gz"
        gz_path = os.path.join(out, gz_name)
        with open(gz_path, "wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
                gz.write(blob)
        manifest["files"][gz_name] = {
            "source": name,
            "bytes": len(blob),
            "sha256": sha256(blob),
            "gz_bytes": os.path.getsize(gz_path),
        }
        print("ok %-28s %8d bytes -> %s" % (name, len(blob), gz_name))

    for name, gz_blob in already_gz:
        try:
            raw = gzip.decompress(gz_blob)
        except Exception as exc:
            print("WARN could not read %s: %s" % (name, exc))
            continue
        manifest["files"][name] = {
            "source": name[:-3],
            "bytes": len(raw),
            "sha256": sha256(raw),
            "gz_bytes": len(gz_blob),
        }
        print("ok %-28s %8d bytes (already gzipped)" % (name, len(raw)))

    # 2027-01-02 (main): نسخة الكليكات (D1) مكانها مش في الريبو ده — الريبو عام،
    # وفيه صفوف زوار حقيقية. اللي بيتكتب هنا مدخل بيعرّف الملف ويتحقق منه (الحجم
    # والـsha256 والمكان) من غير ما يحمل صف واحد. الحالة بتيجي من data/d1-backup-state.json
    # اللي بيتكتب من d1-backup.yml بعد ما الـdump يطلع كـartifact خاص.
    d1_state = os.path.join(root, "data", "d1-backup-state.json")
    if os.path.exists(d1_state):
        try:
            with open(d1_state, encoding="utf-8") as fh:
                st = json.load(fh)
            manifest["d1"] = {
                "file": st.get("file") or "d1-takhfidaty-clicks.sql.gz",
                "where": st.get("where") or ("artifact:%s" % (st.get("artifact") or "")),
                "day": st.get("day") or "",
                "bytes": st.get("bytes"),
                "sha256": st.get("sha256"),
                "note": "rows stay out of this public repo; the artifact holds the dump",
            }
            print("ok d1 manifest entry day=%s bytes=%s" % (st.get("day"), st.get("bytes")))
        except (OSError, ValueError) as exc:
            print("WARN could not read d1-backup-state.json: %s" % exc)
    else:
        print("WARN no data/d1-backup-state.json - the manifest has no D1 entry today")

    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2, sort_keys=True)

    cutoff = (now - timedelta(days=KEEP_DAYS)).strftime("%Y-%m-%d")
    base = os.path.join(root, "backups")
    for name in sorted(os.listdir(base)):
        full = os.path.join(base, name)
        if not os.path.isdir(full) or name >= cutoff:
            continue
        shutil.rmtree(full)
        print("pruned %s" % name)

    print("snapshot %s: %d files" % (day, len(manifest["files"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
