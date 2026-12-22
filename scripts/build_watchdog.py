#!/usr/bin/env python3
"""Build watchdog: make sure today's Daily product pages build actually ran.

GitHub's scheduler in this repo skips whole days. The backup freshness guard
lives inside the build, so a day the build never runs is a day nothing is
checked. This script runs in its own workflow, looks for today's build, and
dispatches one when it is missing. It reports through a GitHub issue, which
notifies the repo owner by email.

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
WORKFLOW = (os.environ.get("TARGET_WORKFLOW") or "").strip() or "daily-pages.yml"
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
            fh.write("### Build watchdog\n\n```\n%s\n```\n" % "\n".join(LINES))
    except OSError:
        pass


def token() -> str:
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not t:
        log("no GH_TOKEN in the environment")
        sys.exit(1)
    return t


def call(method: str, path: str, body=None):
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
        detail = exc.read().decode("utf-8", "replace")[:400]
        raise SystemExit("GitHub API %s %s -> %s %s" % (method, path, exc.code, detail))
    return json.loads(raw) if raw else {}


def today_utc() -> str:
    if CHECK_DATE:
        datetime.strptime(CHECK_DATE, "%Y-%m-%d")
        return CHECK_DATE
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def runs_today(day: str):
    data = call(
        "GET",
        "/repos/%s/actions/workflows/%s/runs?created=%s&per_page=100" % (REPO, WORKFLOW, day),
    )
    runs = []
    for run in data.get("workflow_runs", []):
        if (run.get("created_at") or "")[:10] == day:
            runs.append(run)
    runs.sort(key=lambda r: r.get("created_at") or "", reverse=True)
    return runs


def failed_step(run_id: int) -> str:
    try:
        jobs = call("GET", "/repos/%s/actions/runs/%d/jobs" % (REPO, run_id)).get("jobs", [])
    except SystemExit:
        return ""
    for job in jobs:
        for step in job.get("steps", []):
            if step.get("conclusion") == "failure":
                return step.get("name") or ""
    return ""


def find_issue(day: str):
    issues = call("GET", "/repos/%s/issues?state=open&labels=%s&per_page=50" % (REPO, LABEL))
    for issue in issues:
        if issue.get("title") == "Watchdog: build %s" % day:
            return issue
    return None


def report(day: str, body: str) -> None:
    if DRY:
        log("DRY RUN, would report on issue 'Watchdog: build %s':" % day)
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
        {"title": "Watchdog: build %s" % day, "body": body, "labels": [LABEL]},
    )
    log("opened issue #%s" % issue.get("number"))


def dispatch() -> None:
    if DRY:
        log("DRY RUN, would dispatch %s on main" % WORKFLOW)
        return
    call(
        "POST",
        "/repos/%s/actions/workflows/%s/dispatches" % (REPO, WORKFLOW),
        {"ref": "main"},
    )
    log("dispatched %s on main" % WORKFLOW)


def newest_new_run(before_ids):
    """Poll the workflow's latest runs for one we have not seen before."""
    for _ in range(12):
        time.sleep(10)
        data = call(
            "GET",
            "/repos/%s/actions/workflows/%s/runs?per_page=20" % (REPO, WORKFLOW),
        )
        for run in data.get("workflow_runs", []):
            if run.get("id") not in before_ids:
                return run
    return None


def main() -> int:
    if not REPO:
        log("REPO is not set")
        return 1

    day = today_utc()
    log("checking %s builds for %s (UTC)" % (WORKFLOW, day))

    runs = runs_today(day)
    log("found %d run(s) for %s" % (len(runs), day))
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

    active = [r for r in runs if (r.get("status") or "") in ACTIVE]
    if active:
        log("a build is already running or queued today, nothing to do")
        return 0

    good = [r for r in runs if r.get("conclusion") == "success"]
    if good:
        log("today's build succeeded (#%s), nothing to do" % good[0].get("run_number"))
        return 0

    if runs:
        run = runs[0]
        step = failed_step(run["id"])
        link = run.get("html_url") or ""
        log("today's build failed at step: %s" % (step or "unknown"))
        body = (
            "بناء النهارده (%s) اتنفذ وفشل، فمفيش تشغيل تاني اتطلب.\n\n"
            "- التشغيل: %s\n"
            "- الخطوة اللي فشلت: %s\n\n"
            "لو السبب الحارس (نسخة احتياطية ناقصة): شغّل Daily D1 export ثم "
            "Daily backup، وبعدهم البيلد.\n"
            % (day, link, step or "مش معروف")
        )
        report(day, body)
        return 0

    log("no build today, dispatching one")
    before = {r.get("id") for r in runs}
    dispatch()
    new_run = None if DRY else newest_new_run(before)
    link = (new_run or {}).get("html_url") or ""
    log("dispatched run: %s" % (link or "not visible yet"))
    body = (
        "مفيش أي تشغيل لـDaily product pages يوم %s. الحارس جوه البيلد، فلو "
        "البيلد ما اشتغلش الحارس ما اشتغلش. الواتش دوج شغّل البيلد دلوقتي.\n\n"
        "- التشغيل: %s\n"
        "- الوقت: %s UTC\n\n"
        "السبب المعتاد: جدولة GitHub في الريبو ده بتسقط أيام كاملة.\n"
        % (day, link or "(لسه مش ظاهر في القائمة)", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"))
    )
    report(day, body)
    return 0


if __name__ == "__main__":
    try:
        code = main()
    finally:
        write_summary()
    sys.exit(code)
