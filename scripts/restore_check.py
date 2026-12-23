#!/usr/bin/env python3
"""Check that a snapshot can actually be restored.

A backup nobody has read back is a guess. This reads every file in a snapshot,
decompresses it, compares its sha256 with the manifest, and then parses it as
what it claims to be (JSON for the feed and the data files, SQL for the D1
export). Any mismatch or unreadable file fails the run, so the daily workflow
goes red on the day the backup stops being restorable instead of on the day it
is needed.

Usage:
    python scripts/restore_check.py backups/2026-12-18
"""

import gzip
import hashlib
import json
import os
import sys


def check_json(blob):
    data = json.loads(blob.decode("utf-8"))
    if isinstance(data, dict):
        if isinstance(data.get("deals"), list):
            return "%d deals" % len(data["deals"])
        return "%d keys" % len(data)
    if isinstance(data, list):
        return "%d items" % len(data)
    return "parsed"


def check_xml(blob):
    text = blob.decode("utf-8", "replace")
    if "<urlset" not in text and "<rss" not in text and "<sitemapindex" not in text:
        raise ValueError("not a sitemap or feed")
    count = text.count("<loc>")
    if "<sitemapindex" in text:
        # The site sitemap is an index of child sitemaps; its <loc> entries are
        # the children, so say so instead of calling it a broken sitemap.
        return "%d child sitemaps" % count
    return "%d <loc> entries" % count


def check_sql(blob):
    text = blob.decode("utf-8", "replace")
    if "CREATE TABLE" not in text.upper():
        raise ValueError("no CREATE TABLE - not a usable D1 export")
    return "%d statements" % (text.count("INSERT INTO") + text.count("CREATE TABLE"))


def main():
    if len(sys.argv) < 2:
        print("usage: python scripts/restore_check.py <snapshot-dir>")
        return 2
    snap = os.path.abspath(sys.argv[1])
    manifest_path = os.path.join(snap, "manifest.json")
    if not os.path.exists(manifest_path):
        print("FAIL no manifest.json in %s" % snap)
        return 1
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)

    failures = 0
    files = manifest.get("files") or {}
    if not files:
        print("FAIL the snapshot lists no files")
        return 1

    for gz_name, meta in sorted(files.items()):
        path = os.path.join(snap, gz_name)
        if not os.path.exists(path):
            print("FAIL missing %s" % gz_name)
            failures += 1
            continue
        with gzip.open(path, "rb") as fh:
            blob = fh.read()
        digest = hashlib.sha256(blob).hexdigest()
        if digest != meta.get("sha256"):
            print("FAIL %s sha256 mismatch" % gz_name)
            failures += 1
            continue
        source = meta.get("source") or gz_name[:-3]
        try:
            if source.endswith(".json"):
                detail = check_json(blob)
            elif source.endswith(".xml"):
                detail = check_xml(blob)
            elif source.endswith(".sql"):
                detail = check_sql(blob)
            else:
                detail = "%d bytes" % len(blob)
        except Exception as exc:  # noqa: BLE001 - any parse failure is a failed restore
            print("FAIL %s: %s" % (gz_name, exc))
            failures += 1
            continue
        print("ok   %-28s %10d bytes  %s" % (gz_name, len(blob), detail))

    if failures:
        print("\n%d file(s) did not restore" % failures)
        return 1
    print("\nsnapshot %s restores: %d files verified" % (manifest.get("day", "?"), len(files)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
