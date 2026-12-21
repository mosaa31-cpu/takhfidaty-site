#!/usr/bin/env python3
"""Fail the daily build when the off-site backup stops arriving.

GitHub's scheduler in this repository fires late or skips whole days, and a
missing backup used to be invisible: the run stayed green and nobody looked at
backups/. This guard turns that silence into a red build and a Telegram message
to the bot owner.

Rules:
  * backups/<UTC today>/manifest.json must exist
  * the newest backups/<day>/manifest.json must be younger than MAX_AGE_HOURS

Exit code 1 with a plain reason when either rule is broken.

Usage: python scripts/backup_guard.py [repo-root]
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

MAX_AGE_HOURS = 36
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
UA = "takhfidaty-backup-guard/1"


def telegram(token, chat, text):
    """Tell the owner where he actually reads. Never raises."""
    if not token or not chat:
        print("alert not sent: TELEGRAM_BOT_TOKEN and OWNER_CHAT_ID are not configured")
        return False
    body = urllib.parse.urlencode({
        "chat_id": chat,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode()
    url = "https://api.telegram.org/bot%s/sendMessage" % token
    try:
        req = urllib.request.Request(url, data=body, headers={"user-agent": UA})
        with urllib.request.urlopen(req, timeout=20) as res:
            ok = json.loads(res.read().decode("utf-8", "replace")).get("ok")
        print("alert sent: %s" % bool(ok))
        return bool(ok)
    except Exception as exc:
        print("alert failed: %s" % exc)
        return False


def newest_day(root):
    """The newest backups/<day>/manifest.json, as (day, created_at or None)."""
    base = os.path.join(root, "backups")
    best = (None, None)
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return best
    for name in names:
        if not DAY_RE.match(name):
            continue
        manifest = os.path.join(base, name, "manifest.json")
        if not os.path.exists(manifest):
            continue
        created = None
        try:
            with open(manifest, encoding="utf-8") as fh:
                created = json.load(fh).get("created_at")
        except Exception:
            pass
        best = (name, created)
    return best


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    today = datetime.now(timezone.utc).date().isoformat()
    forced = (os.environ.get("GUARD_TEST") or "").lower() in ("1", "true", "yes")

    latest_day, latest_created = newest_day(root)
    problems = []

    if forced:
        problems.append("تجربة متعمدة: الحارس اتشغّل بأمر إجباري للفشل (guard_test)")
    if not os.path.exists(os.path.join(root, "backups", today, "manifest.json")):
        problems.append("مفيش نسخة احتياطية لتاريخ %s (backups/%s/manifest.json مش موجود)" % (today, today))

    if not latest_day:
        problems.append("مفيش أي نسخة احتياطية في backups/ خالص")
    else:
        age = None
        if latest_created:
            try:
                age = datetime.now(timezone.utc) - datetime.fromisoformat(latest_created).astimezone(timezone.utc)
            except Exception:
                age = None
        if age is None:
            problems.append("آخر نسخة موجودة هي %s بس مش قادر أقرأ وقت إنشائها" % latest_day)
        elif age > timedelta(hours=MAX_AGE_HOURS):
            problems.append("آخر نسخة هي %s وعمرها %d ساعة (الحد %d)" % (latest_day, age.total_seconds() // 3600, MAX_AGE_HOURS))
        else:
            print("ok latest backup %s, age %d minutes" % (latest_day, age.total_seconds() // 60))

    if not problems:
        print("backup guard: today's backup is present and fresh")
        return 0

    text = "تحذير: النسخ الاحتياطي اليومي مش سليم\n" + "\n".join("- " + p for p in problems)
    if latest_day:
        text += "\nآخر نسخة موجودة: " + latest_day
    text += "\nالريبو: mosaa31-cpu/takhfidaty-site"
    print("GUARD FAILED")
    for p in problems:
        print("  - " + p)
    telegram((os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip(),
             (os.environ.get("OWNER_CHAT_ID") or "").strip(), text)
    return 1


if __name__ == "__main__":
    sys.exit(main())
