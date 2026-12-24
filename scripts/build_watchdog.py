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

# The click/pageview counter lives in its own D1 database, written by the
# takhfidaty-go worker. It is only read here, and a failed read never fails the
# run: the point is to notice a silently dead counter, not to break the watchdog.
CLICKS_DB = "bcce0238-3a31-4c5d-92c5-3e37b96e30f5"
CLICKS_MIN_VIEWS = 20


def d1_rows(sql: str):
    """One read-only query on the clicks database. None when it cannot run."""
    acct = os.environ.get("CLOUDFLARE_ACCOUNT_ID") or ""
    tok = os.environ.get("CLOUDFLARE_API_TOKEN") or ""
    if not acct or not tok:
        log("clicks check skipped: no CLOUDFLARE_ACCOUNT_ID / CLOUDFLARE_API_TOKEN")
        return None
    url = "https://api.cloudflare.com/client/v4/accounts/%s/d1/database/%s/query" % (acct, CLICKS_DB)
    body = json.dumps({"sql": sql}).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "takhfidaty-build-watchdog")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = json.loads(resp.read() or b"{}")
    except Exception as exc:  # a failed check must never fail the run
        log("clicks check failed: %s" % exc)
        return None
    first = (data.get("result") or [{}])[0]
    return first.get("results") or []


def click_health(day: str) -> str:
    """ok, silent when there were views but no clicks, or unknown."""
    rows = d1_rows(
        "SELECT (SELECT count(*) FROM pv WHERE day='%s' AND bot=0) AS views,"
        " (SELECT count(*) FROM clicks WHERE day='%s' AND bot=0) AS clicks" % (day, day)
    )
    if not rows:
        return "unknown"
    views = int(rows[0].get("views") or 0)
    clicks = int(rows[0].get("clicks") or 0)
    log("clicks: %d view(s), %d click(s) on %s" % (views, clicks, day))
    if views >= CLICKS_MIN_VIEWS and clicks == 0:
        log("::warning::%d views and zero clicks on %s — the counter may be blocked" % (views, day))
        return "silent"
    return "ok"


def telegram(text: str) -> None:
    """Send one message to the owner. No-op until both secrets exist."""
    tok = os.environ.get("TELEGRAM_BOT_TOKEN") or ""
    chat = os.environ.get("OWNER_CHAT_ID") or ""
    if not tok or not chat:
        log("telegram skipped: no TELEGRAM_BOT_TOKEN / OWNER_CHAT_ID")
        return
    body = json.dumps({"chat_id": chat, "text": text, "disable_web_page_preview": True}).encode()
    req = urllib.request.Request(
        "https://api.telegram.org/bot%s/sendMessage" % tok, data=body, method="POST"
    )
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            log("telegram: %s" % resp.status)
    except Exception as exc:
        log("telegram failed: %s" % exc)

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


def backup_present(day: str) -> bool:
    manifest = call(
        "GET", "/repos/%s/contents/backups/%s/manifest.json" % (REPO, day), allow_404=True
    )
    if manifest:
        return True
    folder = call("GET", "/repos/%s/contents/backups/%s" % (REPO, day), allow_404=True)
    return bool(folder)


def ensure_backup(day: str):
    """Make sure backups/<day>/ exists. Returns (present, report_lines)."""
    if backup_present(day):
        log("backup for %s is present, nothing to do" % day)
        return True, []
    log("backup for %s is missing" % day)
    for workflow in (D1_WORKFLOW, BACKUP_WORKFLOW):
        if any((r.get("status") or "") in ACTIVE for r in runs_of(workflow, day)):
            log("%s is already running today, leaving it alone" % workflow)
            return True, []
    if DRY:
        log("DRY RUN, would dispatch %s then %s" % (D1_WORKFLOW, BACKUP_WORKFLOW))
        return False, ["%s ثم %s (تجربة، مفيش تشغيل)" % (D1_WORKFLOW, BACKUP_WORKFLOW)]

    lines = []
    line, ok = run_and_wait(D1_WORKFLOW)
    lines.append(line)
    if not ok:
        log("the D1 export did not succeed, so the backup was not started")
        return backup_present(day), lines
    line, _ = run_and_wait(BACKUP_WORKFLOW)
    lines.append(line)
    present = backup_present(day)
    log("backup for %s after the run: %s" % (day, "present" if present else "still missing"))
    return present, lines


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
    telegram(("تخفيضاتي — الواتش دوج %s\n\n" % day) + body[:600])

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
            "**النسخة الاحتياطية:** مجلد `backups/%s` كان ناقص.\n%s\n- بعد التشغيل: %s"
            % (day, "\n".join("- " + l for l in backup_lines), "موجود" if present else "لسه ناقص")
        )

    clicks = click_health(day)
    if clicks == "silent":
        notes.append(
            "**عدّاد الكليكات:** %s فيها مشاهدات بشرية وصفر صف في جدول `clicks`. "
            "الكتابة بتحصل من المتصفح (sendBeacon) وأي خطأ بيتبلع، فده يا حجب من "
            "إضافة أو متصفح، يا عطل في المسار. مش عطل مؤكد — يستاهل نظرة." % day
        )


    existing = find_issue(day)
            "الواتش دوج شاف مشكلة في %s وتصرف.\n\n%s\n\n"
            "السبب المعتاد: جدولة GitHub في الريبو ده بتسقط أيام كاملة.\n"
            % (day, "\n\n".join(notes))
        )
        report(day, body)
    else:
        log("everything is in place, nothing reported")
    return 0


if __name__ == "__main__":
    try:
        code = main()
    finally:
        write_summary()
    sys.exit(code)
