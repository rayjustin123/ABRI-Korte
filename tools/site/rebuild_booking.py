"""Rebuild the booking page (index.html and the tab pages in tabs/) from src/template.html, keeping the schedule data
already in index.html.

  python3 tools/site/rebuild_booking.py [--tourney]
Use it after changing the template, rates or rules only, so the page keeps its "updated" time and booked slots.
With --tourney it also swaps in the current src/tourney.json (the tournament block carries its own time stamp)
and moves the tournament's closed days on the schedule to the days in that config.
For a new schedule from the sheet, use src/build.py instead (see the README).
"""
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
import build  # noqa: E402


def main():
    p = os.path.join(ROOT, "index.html")
    src = open(p, encoding="utf-8").read()
    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', src, re.S).group(1))
    if "--tourney" in sys.argv[1:]:
        data["tourney"] = json.load(open(os.path.join(ROOT, "src", "tourney.json"), encoding="utf-8"))
        # the tournament's days on the schedule follow the new config; booked slots (two numbers each) stay as they are
        data["booked"] = sorted([b for b in data["booked"] if len(b) < 3] + build.event_blocks(data["tourney"]),
                                key=lambda b: b[0])
    pages = build.write_site(ROOT, data, "https://abrikorte.com/")  # index.html, tabs/*.html and the sitemap
    t = data.get("tourney") or {}
    print("index.html", len(pages["index.html"]), "bytes, plus", ", ".join(k for k in pages if k != "index.html"),
          "; schedule updated", data.get("updatedLabel"),
          "; tournament updated", t.get("updatedLabel"), "; register by", (t.get("config") or {}).get("regDeadline"))


if __name__ == "__main__":
    main()
