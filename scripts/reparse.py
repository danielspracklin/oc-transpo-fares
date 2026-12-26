"""Re-run parse.py over already-fetched snapshots (no network)."""
import csv, sys
sys.path.insert(0, "scripts")
from wb import snapshot
from text import to_text
from parse import parse
KEYS = ["pass", "pass_express", "cash", "presto", "ticket_unit", "tickets_per_ride", "pass_annual", "pass_annual_express"]
rows = list(csv.DictReader(open("data/inputs/observations.csv")))
for r in rows:
    d = parse(to_text(snapshot(r["timestamp"], r["original"])))
    r["effective_text"] = d.get("effective", "")
    for k in KEYS: r[k] = d.get(k, "")
with open("data/inputs/observations.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["page", "timestamp", "original", "effective_text"] + KEYS); w.writeheader(); w.writerows(rows)
