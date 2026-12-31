#!/usr/bin/env python3
"""Watchdog: make sure today's build and today's backup actually happened.

GitHub's scheduler in this repo skips whole days. The backup freshness guard
lives inside the Daily product pages build, so a day the build never runs is a
day nothing is checked, and a day the backup workflows never run is a day with
no snapshot. This script runs in its own workflow, checks both, and does the
missing work itself. It reports through a GitHub issue, which notifies the repo
owner by email.

Exit codes: 0 = done (whatever it found), 1 = could not do the job.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com"
BUILD_WORKFLOW = (os.environ.get("TARGET_WORKFLOW") or "").strip() or "daily-pages.yml"
D1_WORKFLOW = "d1-backup.yml"
BACKUP_WORKFLOW = "backup.yml"
LABEL = "watchdog"
ACTIVE = ("queued", "in_progress", "requested", "waiting", "pending")

REPO = os.environ.get("REPO") or os.environ.get("GITHUB_REPOSITORY") or ""
DRY = (os.environ.get("DRY_RUN") or "").strip().lower() in ("1", "true", "yes")
CHECK_DATE = (os.environ.get("CHECK_DATE") or "").strip()

LINES: list = []


def log(msg: str) -> None:
    print(msg, flush=True)
    LINES.append(msg)


def write_summary() -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("### Watchdog\n\n```\n%s\n```\n" % "\n".join(LINES))
    except OSError:
        pass


def token() -> str:
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not t:
        log("no GH_TOKEN in the environment")
        sys.exit(1)
    return t


def call(method: str, path: str, body=None, allow_404: bool = False):
    url = path if path.startswith("http") else API + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + token())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "takhfidaty-build-watchdog")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404 and allow_404:
            return None
        detail = exc.read().decode("utf-8", "replace")[:400]
        raise SystemExit("GitHub API %s %s -> %s %s" % (method, path, exc.code, detail))
    return json.loads(raw) if raw else {}


def day_utc() -> str:
    if CHECK_DATE:
        datetime.strptime(CHECK_DATE, "%Y-%m-%d")
        return CHECK_DATE
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def runs_of(workflow: str, day: str):
    data = call(
        "GET",
        "/repos/%s/actions/workflows/%s/runs?created=%s&per_page=100" % (REPO, workflow, day),
    )
    runs = [r for r in data.get("workflow_runs", []) if (r.get("created_at") or "")[:10] == day]
    runs.sort(key=lambda r: r.get("created_at") or "", reverse=True)
    return runs


def describe(runs) -> None:
    for run in runs[:5]:
        log(
            "  #%s %s %s %s"
            % (
                run.get("run_number"),
                run.get("event"),
                run.get("status"),
                run.get("conclusion") or "-",
            )
        )


def failed_step(run_id: int) -> str:
    jobs = call("GET", "/repos/%s/actions/runs/%d/jobs" % (REPO, run_id)).get("jobs", [])
    for job in jobs:
        for step in job.get("steps", []):
            if step.get("conclusion") == "failure":
                return step.get("name") or ""
    return ""


def newest_new_run(workflow: str, before_ids):
    """Poll the workflow's latest runs for one we have not seen before."""
    for _ in range(12):
        time.sleep(10)
        data = call(
            "GET",
            "/repos/%s/actions/workflows/%s/runs?per_page=20" % (REPO, workflow),
        )
        for run in data.get("workflow_runs", []):
            if run.get("id") not in before_ids:
                return run
    return None


def wait_for_run(run_id: int, tries: int = 30):
    for _ in range(tries):
        time.sleep(10)
        run = call("GET", "/repos/%s/actions/runs/%d" % (REPO, run_id))
        if (run.get("status") or "") == "completed":
            return run
    return None


def run_and_wait(workflow: str):
    """Dispatch a workflow, wait for it. Returns (report_line, succeeded)."""
    before = {r.get("id") for r in runs_of(workflow, day_utc())}
    call(
        "POST",
        "/repos/%s/actions/workflows/%s/dispatches" % (REPO, workflow),
        {"ref": "main"},
    )
    log("dispatched %s on main" % workflow)
    run = newest_new_run(workflow, before)
    if not run:
        log("%s: run not visible yet" % workflow)
        return ("%s: اتشغّل بس مش ظاهر في القائمة لسه" % workflow, False)
    done = wait_for_run(run["id"])
    conclusion = (done or {}).get("conclusion") or "still running"
    log("%s: %s — %s" % (workflow, run.get("html_url"), conclusion))
    return ("%s: %s — %s" % (workflow, run.get("html_url"), conclusion), conclusion == "success")


def build_state(day: str) -> str:
    """Return 'ok', 'active', 'failed' or 'missing' for the daily build."""
    runs = runs_of(BUILD_WORKFLOW, day)
    log("%s: %d run(s) for %s" % (BUILD_WORKFLOW, len(runs), day))
    describe(runs)
    if any((r.get("status") or "") in ACTIVE for r in runs):
        return "active"
    if any(r.get("conclusion") == "success" for r in runs):
        return "ok"
    if runs:
        return "failed"
    return "missing"


BACKUP_MAX_AGE_DAYS = 1
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def backup_days():
    """أسماء مجلدات النسخ (YYYY-MM-DD) في الريبو، الأحدث الأول."""
    entries = call("GET", "/repos/%s/contents/backups" % REPO, allow_404=True) or []
    names = [e.get("name") or "" for e in entries]
    return sorted([n for n in names if DATE_RE.match(n)], reverse=True)


def backup_age(day: str):
    """(أحدث نسخة عند أو قبل اليوم، عمرها بالأيام). (None, None) لو مفيش نسخ."""
    days = [d for d in backup_days() if d <= day]
    if not days:
        return None, None
    newest = days[0]
    age = (datetime.strptime(day, "%Y-%m-%d") - datetime.strptime(newest, "%Y-%m-%d")).days
    return newest, age


def d1_present(day: str) -> bool:
    """True لو فيه ملف D1 فعلي في مجلد اليوم — مش بس المجلد نفسه.

    ٣٠/١٢/٢٠٢٦: مجلد backups/<day>/ كان موجود (من snapshot) وملف d1-*.sql.gz
    ناقص، والواتش دوج كان بيعتبر المجلد كفاية فما شغّلش التصدير خالص.
    """
    entries = call("GET", "/repos/%s/contents/backups/%s" % (REPO, day), allow_404=True) or []
    for entry in entries:
        name = entry.get("name") or ""
        if name.startswith("d1-") and name.endswith(".sql.gz") and (entry.get("size") or 0) > 0:
            return True
    return False


D1_REPO = os.environ.get("D1_BACKUPS_REPO") or "mosaa31-cpu/takhfidaty-d1-backups"
D1_TOKEN = os.environ.get("D1_BACKUPS_TOKEN") or ""

# 2026-12-31 (main): النسخ اليومية بقت في قاعدة D1 منفصلة (takhfidaty-backups) بيكتبها الوركر،
# مش في ريبو خاص. الفحص بقى من /health العام للوركر — مفيش توكن ومفيش سر، والحقول أرقام مش أسرار.
# النسخة اللي عمرها أكبر من ٢٤ ساعة، أو اللي مش قادر أتأكد منها، بتفشل التشغيل.
BACKUP_HEALTH_URL = (os.environ.get("BACKUP_HEALTH_URL") or "https://amazon-eg-price-tracker.mosaa31.workers.dev/health").strip()
BACKUP_MAX_AGE_HOURS = 24
BACKUP_DBS = ("deals", "clicks")


def backup_db_rows():
    """صفوف النسخ من /health، أو None لو مش قادر أقرا."""
    sep = "&" if "?" in BACKUP_HEALTH_URL else "?"
    req = urllib.request.Request(
        "%s%snc=%d" % (BACKUP_HEALTH_URL, sep, int(time.time())), method="GET"
    )
    req.add_header("User-Agent", "takhfidaty-build-watchdog")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = json.loads(resp.read() or b"{}")
    except Exception as exc:
        log("::warning::مش قادر أقرا /health (%s)" % exc)
        return None
    rows = data.get("backup")
    if not isinstance(rows, list):
        return None
    return rows


def backup_db_state():
    """("ok"/"missing"/"stale"/"partial"/"unknown", تفاصيل) من قاعدة النسخ نفسها."""
    rows = backup_db_rows()
    if not rows:
        return "unknown", {}
    newest = max(rows, key=lambda r: str(r.get("at") or ""))
    at = str(newest.get("at") or "")
    ts = None
    for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            ts = datetime.strptime(at, fmt).replace(tzinfo=timezone.utc)
            break
        except ValueError:
            continue
    if ts is None:
        return "unknown", {"at": at}
    age_h = (datetime.now(timezone.utc) - ts).total_seconds() / 3600.0
    day = str(newest.get("day") or "")
    today = [r for r in rows if str(r.get("day") or "") == day and int(r.get("bytes") or 0) > 0]
    dbs = sorted({str(r.get("db") or "") for r in today})
    size = sum(int(r.get("bytes") or 0) for r in today)
    info = {"day": day, "at": at, "age_h": age_h, "dbs": dbs, "bytes": size}
    log("backup: أحدث نسخة %s (%s) — عمرها %.1f ساعة — %d بايت — قواعد: %s"
        % (day, at, age_h, size, ",".join(dbs) or "مفيش"))
    if age_h > BACKUP_MAX_AGE_HOURS:
        return "stale", info
    missing = [d for d in BACKUP_DBS if d not in dbs]
    if missing:
        info["missing"] = missing
        return "partial", info
    return "ok", info


def d1_present(day: str):
    """True / False / None: فيه ملف D1 لليوم في الريبو الخاص؟ None = مش قادر أتأكد.

    من ٣٠/١٢/٢٠٢٦ النسخ بقت في ريبو خاص (takhfidaty-d1-backups) بأسماء
    takhfidaty-d1-snapshot-<YYYY-MM-DDTHHMMZ>.sql.gz، والريبو العام مبقاش فيه
    dumps. GITHUB_TOKEN بتاع الـworkflow مش شايف الريبو الخاص، فمحتاجين secret
    اسمه D1_BACKUPS_TOKEN؛ من غيره الفحص بيرجع None (تحذير، مش فشل).
    """
    tok = D1_TOKEN or token()
    req = urllib.request.Request("%s/repos/%s/contents/" % (API, D1_REPO), method="GET")
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "takhfidaty-build-watchdog")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            entries = json.loads(resp.read() or b"[]")
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 404):
            log("::warning::مش قادر أقرا %s (HTTP %s) — محتاج secret D1_BACKUPS_TOKEN" % (D1_REPO, exc.code))
            return None
        raise SystemExit("D1 repo read failed: HTTP %s" % exc.code)
    found = None
    clicks = None
    for entry in entries or []:
        name = entry.get("name") or ""
        if name.endswith(".sql.gz") and day in name and (entry.get("size") or 0) > 0:
            found = found or name
            if name.startswith("takhfidaty-clicks-"):
                clicks = clicks or name
    if found:
        log("D1: %s موجود في %s" % (found, D1_REPO))
    # 2026-12-30: the repo holds two families. takhfidaty-d1-snapshot-* is the deals dump
    # from deals-d1-backup.yml; takhfidaty-clicks-* is the click database from
    # d1-backup.yml. A day can have the snapshot and still be missing the clicks backup,
    # which is the one that only exists inside Cloudflare.
    if found and not clicks:
        log("::warning::نسخة الكليكات (takhfidaty-clicks-*) ناقصة لليوم %s في %s" % (day, D1_REPO))
    return bool(found)


def d1_ok(day: str) -> str:
    """"ok" / "missing" / "unknown" لحالة النسخة اليومية — من قاعدة النسخ نفسها."""
    state, _ = backup_db_state()
    if state == "ok":
        return "ok"
    if state == "unknown":
        return "unknown"
    return "missing"


def ensure_backup(day: str):
    """Returns (present, report_lines) — من قاعدة النسخ، من غير أي تشغيل workflows.

    الوركر هو اللي بيكتب النسخة كل يوم من استدعاء الصيانة، فالواتش دوج مالوش حاجة يشغّلها:
    وظيفته يقرا أحدث صف ويقول موجود ولا لأ، ويفشل لو مش موجود أو مش متحقق.
    """
    state, info = backup_db_state()
    if state == "ok":
        return True, []
    if state == "stale":
        return False, ["آخر نسخة عمرها %.1f ساعة (> %d) — الوركر مبيعملش نسخة" % (info.get("age_h", 0), BACKUP_MAX_AGE_HOURS)]
    if state == "partial":
        return False, ["نسخة %s ناقصة قواعد: %s" % (info.get("day"), ",".join(info.get("missing") or []))]
    if state == "unknown":
        return False, ["مش قادر أتأكد من النسخة — /health مردّش صفوف نسخ"]
    return False, ["مفيش نسخة متحققة ل%s" % day]


def find_issue(day: str):
    issues = call("GET", "/repos/%s/issues?state=open&labels=%s&per_page=50" % (REPO, LABEL))
    for issue in issues:
        if issue.get("title") == "Watchdog: %s" % day:
            return issue
    return None


def report(day: str, body: str) -> None:
    if DRY:
        log("DRY RUN, would report on issue 'Watchdog: %s':" % day)
        log(body)
        return
    existing = find_issue(day)
    if existing:
        call("POST", "/repos/%s/issues/%d/comments" % (REPO, existing["number"]), {"body": body})
        log("commented on issue #%d" % existing["number"])
        return
    issue = call(
        "POST",
        "/repos/%s/issues" % REPO,
        {"title": "Watchdog: %s" % day, "body": body, "labels": [LABEL]},
    )
    log("opened issue #%s" % issue.get("number"))


def main() -> int:
    if not REPO:
        log("REPO is not set")
        return 1

    day = day_utc()
    log("watchdog for %s (UTC)" % day)
    notes = []

    state = build_state(day)
    if state == "ok":
        log("build: today's build succeeded, nothing to do")
    elif state == "active":
        log("build: already running or queued, nothing to do")
    elif state == "failed":
        run = runs_of(BUILD_WORKFLOW, day)[0]
        step = failed_step(run["id"])
        log("build: failed at step %s" % (step or "unknown"))
        notes.append(
            "**البيلد:** اتنفذ وفشل، ومفيش تشغيل تاني اتطلب.\n- التشغيل: %s\n- الخطوة اللي فشلت: %s"
            % (run.get("html_url") or "", step or "مش معروف")
        )
    else:
        log("build: no run today, dispatching one")
        if DRY:
            log("DRY RUN, would dispatch %s" % BUILD_WORKFLOW)
            notes.append("**البيلد:** مفيش أي تشغيل النهارده (تجربة، مفيش تشغيل).")
        else:
            line, _ = run_and_wait(BUILD_WORKFLOW)
            notes.append("**البيلد:** مفيش أي تشغيل النهارده، فشغّلته.\n- " + line)

    present, backup_lines = ensure_backup(day)
    if backup_lines:
        notes.append(
            "**النسخة الاحتياطية:** `backups/%s` كان ناقص (snapshot أو ملف D1).\n%s\n- بعد التشغيل: %s"
            % (day, "\n".join("- " + l for l in backup_lines), "موجود" if present else "لسه ناقص")
        )

    # 2026-12-31 (main): "I could not check" is not "fine". The D1 check needs a token that can
    # read the private backups repo; without it d1_ok() says "unknown" and this script used to
    # log a warning and exit 0, so six backups went missing while every run stayed green.
    # A backup that cannot be confirmed is now a failure, with the reason spelled out.
    d1_state, d1_info = backup_db_state()
    if d1_state != "ok":
        notes.append(
            "**نسخة D1:** %s.\n- أحدث صف: %s (%s)\n- عمره: %.1f ساعة\n- الحجم: %s بايت\n- القواعد: %s\n"
            "- الفحص من `/health` بتاع الوركر، والقاعدة `takhfidaty-backups`."
            % (
                {"missing": "مش موجودة", "stale": "قديمة", "partial": "ناقصة", "unknown": "مش قادر أتأكد منها"}.get(d1_state, d1_state),
                d1_info.get("day") or "مفيش",
                d1_info.get("at") or "؟",
                float(d1_info.get("age_h") or 0),
                d1_info.get("bytes") or 0,
                ",".join(d1_info.get("dbs") or []) or "مفيش",
            )
        )

    if notes:
        body = (
            "الواتش دوج شاف مشكلة في %s وتصرف.\n\n%s\n\n"
            "السبب المعتاد: جدولة GitHub في الريبو ده بتسقط أيام كاملة.\n"
            % (day, "\n\n".join(notes))
        )
        report(day, body)
    else:
        log("everything is in place, nothing reported")
    if d1_state != "ok":
        log("::error::D1 backup is %s - failing instead of warning" % d1_state)
        return 1
    return 0


if __name__ == "__main__":
    try:
        code = main()
    finally:
        write_summary()
    sys.exit(code)
