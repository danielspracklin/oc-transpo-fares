"""Fetch only the captures needed to bracket every price change on each page.
Writes data/inputs/observations.csv: one row per fetched capture with parsed fares."""
import csv, json, sys, time
sys.path.insert(0, "scripts")
from wb import cdx, snapshot
from text import to_text
from parse import parse

PAGES = sys.argv[1:] or ["octranspo.com/fares/fares_adult.html", "octranspo.com/fares_contente.htm",
    "octranspo.com/fares/adult/fares_adult.html", "octranspo1.com/tickets-and-passes/tickets_and_cash", "octranspo1.com/tickets-and-passes",
    "octranspo1.com/tickets-and-passes/passes",
    "octranspo.com/en/fares/costs"]
KEYS = ["pass", "pass_express", "cash", "presto", "ticket_unit", "tickets_per_ride", "pass_annual", "pass_annual_express"]
results = {}

def obs(page, c):
    k = (page, c["timestamp"])
    if k not in results:
        try:
            d = parse(to_text(snapshot(c["timestamp"], c["original"])))
        except Exception as e:
            print("  FAIL", c["timestamp"], e, flush=True); d = {}
        results[k] = d
        print(page, c["timestamp"], d, flush=True)
    return results[k]

def sig(d): return tuple(d.get(k) for k in KEYS) if any(k in d for k in KEYS) else None

def informative(page, caps, i, step):
    """Nearest capture from i (moving by step) that parses to something."""
    while 0 <= i < len(caps):
        if sig(obs(page, caps[i])) is not None: return i
        i += step
    return None

def bisect(page, caps, lo, hi):
    if lo is None or hi is None or hi - lo <= 1: return
    if sig(obs(page, caps[lo])) == sig(obs(page, caps[hi])): return
    mid = (lo + hi) // 2
    m = informative(page, caps, mid, -1)
    if m is None or m <= lo: m = informative(page, caps, mid, +1)
    if m is None or m >= hi: return
    bisect(page, caps, lo, m); bisect(page, caps, m, hi)

for page in PAGES:
    caps = cdx(page); time.sleep(2)
    lo = informative(page, caps, 0, +1); hi = informative(page, caps, len(caps) - 1, -1)
    bisect(page, caps, lo, hi)
    # also sample every ~12th capture to catch a change that was later reverted (a short one between samples can still be missed)
    for i in range(0, len(caps), 12): obs(page, caps[i])
    bisect_pts = sorted(i for i in range(len(caps)) if (page, caps[i]["timestamp"]) in results)
    for a, b in zip(bisect_pts, bisect_pts[1:]): bisect(page, caps, a, b)
    orig = {c["timestamp"]: c["original"] for c in caps}
    with open("data/inputs/observations.csv", "a", newline="") as f:
        w = csv.writer(f)
        for (p, ts), d in sorted(results.items()):
            if p == page: w.writerow([p, ts, orig[ts], d.get("effective", "")] + [d.get(k, "") for k in KEYS])
