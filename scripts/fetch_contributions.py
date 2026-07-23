#!/usr/bin/env python3
"""Fetch a public GitHub contribution calendar -- no token, no GraphQL.

GitHub serves the calendar as public HTML at
  https://github.com/users/<username>/contributions
(the same fragment the profile page uses). We scrape the day cells and write
data/contributions.json with raw days plus derived stats.

Usage:
  python scripts/fetch_contributions.py           # real fetch
  python scripts/fetch_contributions.py --demo     # synthetic data (offline)
"""
import json
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from scripts.config import USERNAME
except Exception:  # noqa: BLE001
    from config import USERNAME

OUT = os.path.join("data", "contributions.json")


def fetch_days(username):
    import requests
    from bs4 import BeautifulSoup

    url = "https://github.com/users/" + username + "/contributions"
    r = requests.get(url, headers={"User-Agent": "profile-art/1.0"}, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    days = []
    for cell in soup.select("td.ContributionCalendar-day"):
        d = cell.get("data-date")
        if not d:
            continue
        level = int(cell.get("data-level", 0) or 0)
        # the count is in the cell's tooltip text, e.g. "5 contributions on ..."
        txt = cell.get_text(" ", strip=True)
        count = 0
        head = txt.split(" ", 1)[0].replace(",", "") if txt else ""
        if head.isdigit():
            count = int(head)
        elif level:
            count = level  # fall back to level as a proxy
        days.append({"date": d, "count": count, "level": level})
    days.sort(key=lambda x: x["date"])
    return days


def demo_days():
    import random

    random.seed(7)
    today = date.today()
    # start 52 full weeks back, aligned to the start of that week (Sunday)
    start = today - timedelta(days=52 * 7 + ((today.weekday() + 1) % 7))
    days = []
    d = start
    while d <= today:
        base = random.random()
        weekend = d.weekday() >= 5
        count = 0
        thresh = 0.55 if weekend else 0.32
        if base > thresh:
            count = random.randint(1, 16 if not weekend else 8)
        level = 0 if count == 0 else min(5, 1 + count // 4)
        days.append({"date": d.isoformat(), "count": count, "level": level})
        d += timedelta(days=1)
    return days


def derive_stats(days):
    total = sum(d["count"] for d in days)
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        else:
            break
    best = max(days, key=lambda x: x["count"], default={"date": None, "count": 0})
    monthly = {}
    for d in days:
        m = d["date"][:7]
        monthly[m] = monthly.get(m, 0) + d["count"]
    return {
        "total": total,
        "current_streak": current,
        "longest_streak": longest,
        "best_day": {"date": best["date"], "count": best["count"]},
        "monthly": monthly,
    }


def main():
    demo = "--demo" in sys.argv
    if not demo and USERNAME == "YOUR_GITHUB_USERNAME":
        print("[warn] USERNAME not set in scripts/config.py; using demo data")
        demo = True
    if demo:
        days = demo_days()
    else:
        try:
            days = fetch_days(USERNAME)
            if not days:
                raise RuntimeError("no day cells parsed")
        except Exception as e:  # noqa: BLE001
            print(f"[error] fetch failed ({e}); falling back to demo data")
            days = demo_days()
    stats = derive_stats(days)
    os.makedirs("data", exist_ok=True)
    with open(OUT, "w") as f:
        json.dump({"days": days, "stats": stats}, f, indent=2)
    print(f"wrote {OUT}: {len(days)} days, {stats['total']} contributions")


if __name__ == "__main__":
    main()
