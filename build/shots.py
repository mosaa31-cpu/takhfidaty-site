#!/usr/bin/env python3
"""Screenshot the preview: desktop 1280 and mobile 390, full page, trimmed.

Chrome's --screenshot captures the window viewport, so we open a tall window,
then crop the uniform background that is left below the footer. Pages are
captured twice: once with the consent bar suppressed (clean full page) and once
at a real viewport height so the bar is visible the way a visitor sees it.
"""
import os
import subprocess
import sys
import time

from PIL import Image

OUT = "/downloads/compliance/"
CLEAN = "http://localhost:8099/"
BAR = "http://localhost:8098/"
PAGES = ["privacy", "cookies", "terms", "refund", "accessibility", "contact"]

CHROME = ["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
          "--no-sandbox", "--disable-dev-shm-usage", "--force-device-scale-factor=1",
          "--virtual-time-budget=4000"]


def shot(url, path, w, h):
    subprocess.run(CHROME + ["--window-size=%d,%d" % (w, h), "--screenshot=" + path, url],
                   check=True, capture_output=True, timeout=120)


def trim(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    bg = px[w - 1, h - 1]
    last = 0
    for y in range(h - 1, -1, -1):
        row_diff = False
        for x in range(0, w, 7):
            c = px[x, y]
            if abs(c[0] - bg[0]) + abs(c[1] - bg[1]) + abs(c[2] - bg[2]) > 12:
                row_diff = True
                break
        if row_diff:
            last = y
            break
    if last < h - 1:
        im.crop((0, 0, w, min(h, last + 24))).save(path)
    return Image.open(path).size


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for p in PAGES:
        for label, w, h in (("desktop", 1280, 5200), ("mobile", 390, 5200)):
            f = OUT + "%s-%s.png" % (p, label)
            shot(CLEAN + p + ".html", f, w, h)
            size = trim(f)
            made.append((f, size))
            print("clean", f, size)
    for label, w, h in (("desktop", 1280, 860), ("mobile", 390, 844)):
        f = OUT + "banner-home-%s.png" % label
        shot(BAR + "index.html", f, w, h)
        made.append((f, Image.open(f).size))
        print("bar", f, Image.open(f).size)
    print("done", len(made))


if __name__ == "__main__":
    main()
