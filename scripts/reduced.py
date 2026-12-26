"""Re-parse the saved pages for reduced fares -> observations_reduced.csv.
Pages: every capture in observations.csv, plus the student and senior pages in captures_reduced.csv.
Uses cache/, and fetches from the archive only what is missing."""
import csv, sys
sys.path.insert(0, "scripts")
from wb import snapshot
from text import to_text
from parse import parse
from parse_reduced import parse_reduced, KEYS

caps = [(r["page"], r["timestamp"], r["original"]) for f in ("observations", "captures_reduced")
        for r in csv.DictReader(open(f"data/inputs/{f}.csv"))]
with open("data/inputs/observations_reduced.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["page", "timestamp", "original", "effective_text"] + KEYS)
    for page, ts, orig in sorted(set(caps), key=lambda c: (c[1], c[0])):
        t = to_text(snapshot(ts, orig)); d = parse_reduced(t)
        if d: w.writerow([page, ts, orig, parse(t).get("effective", "")] + [f"{d[k]:.2f}" if k in d else "" for k in KEYS])
