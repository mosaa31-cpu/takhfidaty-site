#!/usr/bin/env python3
"""Security invariants for https://takhfidaty.com.

One read-only pass over the live site, run hourly by .github/workflows/health.yml.
It exits 1 when a control the OWASP Top 10 (2025) review relies on has
regressed, so the run turns red and GitHub notifies the repository owner.
That red run is the alerting path: nothing here writes, authenticates, or
calls a third party.

Covered:
  A01  /go/ stays on amazon.eg and ignores a supplied query string
  A02  dotfiles, VCS paths and backup artefacts are not served
  A04  http:// redirects to https:// and HSTS is present for a year
  A05  a malformed product id is rejected and nothing is reflected back
  A07  the retired admin surface answers 404/410 (no login exists)
  A09  this check itself is the record-and-alert path; the request tally the
       Worker keeps answers, and a day of login attempts over the threshold
       turns the run red
  A10  error pages carry no stack trace, path or host detail

Usage: python3 scripts/security_check.py [base-url]
"""

import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

# 2026-12-31 (main): the default was the old pages.dev host. That host answers 301 to
# takhfidaty.com and this fetcher does not follow redirects, so every run read an empty body and
# failed for five runs while the site itself was fine. The default is the live domain.
BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://takhfidaty.com").rstrip("/")
GATE = "https://takhfidaty-site-rate-limit.mosaa31.workers.dev"
LOGIN_ALERT_PER_DAY = 200
TIMEOUT = 25
UA = "takhfidaty-security-check/1"

REQUIRED_HEADERS = {
    "strict-transport-security": "max-age=31536000",
    "x-content-type-options": "nosniff",
    "x-frame-options": "deny",
    "referrer-policy": "strict-origin-when-cross-origin",
    "permissions-policy": "camera=()",
}
CSP_TOKENS = [
    "default-src 'self'",
    "object-src 'none'",
    "frame-ancestors 'none'",
    "upgrade-insecure-requests",
]
LEAK_MARKERS = ["traceback", "internal server error", "/home/runner", "node_modules", "at async "]

# Anything matching these must never reach a browser. The value is never
# printed, only the pattern's name.
SECRET_PATTERNS = {
    "openai-style key": r"sk-[A-Za-z0-9]{20,}",
    "google api key": r"AIza[0-9A-Za-z_\-]{30,}",
    "github token": r"gh[pousr]_[A-Za-z0-9]{30,}",
    "github fine-grained token": r"github_pat_[A-Za-z0-9_]{40,}",
    "slack token": r"xox[abprs]-[A-Za-z0-9\-]{10,}",
    "aws access key": r"AKIA[0-9A-Z]{16}",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "jwt": r"eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}",
}

failures = []
checks = 0


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=TIMEOUT) as res:
            body = res.read(40000) if method == "GET" else b""
            return res.status, {k.lower(): v for k, v in res.headers.items()}, body.decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        body = err.read(40000) if method == "GET" else b""
        return err.code, {k.lower(): v for k, v in err.headers.items()}, body.decode("utf-8", "replace")
    except Exception as err:  # a transport failure is a failed check, not a crash
        return 0, {}, "transport error: %s" % err


def check(name, ok, detail=""):
    global checks
    checks += 1
    line = ("PASS  " if ok else "FAIL  ") + name + (("  -- " + detail) if detail else "")
    print(line)
    if not ok:
        failures.append(line)


# --- A04 / A09 / A02: the home page and its headers -------------------------
status, headers, home_body = fetch(BASE + "/")
check("home page answers 200", status == 200, "status %s" % status)
for header, needle in REQUIRED_HEADERS.items():
    value = headers.get(header, "")
    check("header %s" % header, needle in value.lower(), value[:90] or "missing")
csp = headers.get("content-security-policy", "")
for token in CSP_TOKENS:
    check("csp has %s" % token, token in csp, csp[:120] if csp else "missing")
check(
    "html is not readable cross-origin",
    not headers.get("access-control-allow-origin"),
    headers.get("access-control-allow-origin", "absent"),
)
check(
    "no session cookie is issued",
    not headers.get("set-cookie"),
    headers.get("set-cookie", "absent"),
)

# --- A04: https only --------------------------------------------------------
plain = BASE.replace("https://", "http://", 1)
status, headers, _ = fetch(plain + "/")
location = headers.get("location", "")
check(
    "http redirects to https",
    status in (301, 302, 307, 308) and location.startswith("https://"),
    "%s %s" % (status, location[:60]),
)

# --- A02: nothing that belongs to the build is served -----------------------
for path in ("/.env", "/.env.local", "/.git/config", "/.git/HEAD", "/backup.sql", "/site.zip"):
    status, _, _ = fetch(BASE + path)
    check("%s is not served" % path, status == 404, "status %s" % status)

# --- A07: the retired admin surface stays retired ---------------------------
for path in ("/admin", "/admin.html", "/dashboard", "/dashboard.html", "/wp-login.php", "/api/login"):
    status, _, _ = fetch(BASE + path)
    check("%s is retired" % path, status in (404, 410), "status %s" % status)

# --- A10: error pages say nothing about the inside --------------------------
status, _, body = fetch(BASE + "/p/B000000000")
check("unknown product id renders the ended page", status == 200 and "tk-ended" in body, "status %s" % status)
leaked = [m for m in LEAK_MARKERS if m in body.lower()]
check("404 page leaks no internals", not leaked, ", ".join(leaked))

# --- A05: malformed input is rejected and never echoed ----------------------
status, _, body = fetch(BASE + "/p/%3Cscript%3Ealert(1)%3C/script%3E")
check("malformed product id rejected", status in (400, 404), "status %s" % status)
check("payload is not reflected", "<script>alert(1)</script>" not in body.lower())

# --- A02 / A03: no credential reaches the browser --------------------------
sources = {"home page": home_body}
for src in sorted(set(re.findall(r'<script[^>]+src="(/[^"]+)"', home_body))):
    status, _, body = fetch(BASE + src)
    sources["script " + src.split("?")[0]] = body if status == 200 else ""
for label, text in sources.items():
    found = [name for name, pattern in SECRET_PATTERNS.items() if re.search(pattern, text)]
    check("no credential in %s" % label, not found, ", ".join(found))

# --- A01: the affiliate redirect is fixed, not an open redirect -------------
status, headers, _ = fetch(BASE + "/go/earbuds")
location = headers.get("location", "")
check(
    "/go/ points at amazon.eg",
    status == 302 and location.startswith("https://www.amazon.eg/dp/"),
    "%s %s" % (status, location[:70]),
)
status, headers, _ = fetch(BASE + "/go/earbuds?u=https://evil.example/x")
check(
    "/go/ ignores a supplied target",
    headers.get("location", "") == location,
    headers.get("location", "absent")[:70],
)

# --- A09: the shared gate and its tally are live ---------------------------
# Read-only: one GET, no writes, so a run never inflates the counters it checks.
# The tally is aggregate only (day, kind, count), so a failure here means the
# record-and-alert path itself broke, not that anything was attacked.
status, _, body = fetch(GATE + "/r")
check("request tally answers", status == 200, "status %s" % status)
tally = None
try:
    tally = json.loads(body)
except Exception:
    tally = None
check(
    "tally is aggregate only",
    bool(tally) and isinstance(tally.get("events"), list) and "generated" in tally,
)
events = tally.get("events") if isinstance(tally, dict) else None
if isinstance(events, list):
    today = datetime.now(timezone.utc).date().isoformat()
    logins = sum(
        int(e.get("n") or 0)
        for e in events
        if e.get("day") == today and e.get("kind") == "login"
    )
    check(
        "login attempts under %d today" % LOGIN_ALERT_PER_DAY,
        logins < LOGIN_ALERT_PER_DAY,
        "%d today" % logins,
    )

# --- summary ----------------------------------------------------------------
print("\n%d checks, %d failed" % (checks, len(failures)))
if failures:
    print("\nRegressions:")
    for line in failures:
        print("  " + line)
    sys.exit(1)
print("All security invariants hold.")
