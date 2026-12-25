"""fares.csv -> monthly.csv: price in force on the 1st of each month, plus break-even trips.
A spell starts on its effective_date, or (if only bracketed) on its changed_by date."""
import csv
from datetime import date
rows = list(csv.DictReader(open("data/fares.csv")))
gaps = list(csv.DictReader(open("data/gaps.csv")))
def start(r): return r["effective_date"] or r["changed_by"]
months = [f"{y}-{m:02d}-01" for y in range(1996, 2027) for m in range(1, 13)]
out = []
for d in months:
    rec = {"month": d[:7]}
    for p in ["cash", "tickets", "presto", "pass", "pass_express"]:
        spells = [r for r in rows if r["product"] == p]
        rec[p] = ""
        for i, r in enumerate(spells):
            nxt = spells[i + 1] if i + 1 < len(spells) else None
            # in force from its start until: next spell's effective date if known, else its own last sighting
            end = r["last_seen"] or start(r)
            if nxt and nxt["effective_date"] and (date.fromisoformat(nxt["effective_date"]) - date.fromisoformat(end)).days <= 400:
                end = nxt["effective_date"]  # short unobserved gap: assume no change until the next known change
            if start(r) <= d and (d < end or d <= r["last_seen"]):
                rec[p] = r["price"]
        if any(g["product"] == p and g["seen"] < d < g["next_seen"] for g in gaps):
            rec[p] = ""  # too long unseen to assume the price held
    prepaid = rec["presto"] or rec["tickets"]
    rec["prepaid_single"] = prepaid
    rec["breakeven_trips_prepaid"] = f"{float(rec['pass'])/float(prepaid):.1f}" if rec["pass"] and prepaid else ""
    rec["breakeven_trips_cash"] = f"{float(rec['pass'])/float(rec['cash']):.1f}" if rec["pass"] and rec["cash"] else ""
    out.append(rec)
with open("data/monthly.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    if r["month"].endswith("-07"): print(r["month"], r["pass"].rjust(7), r["cash"].rjust(5), r["prepaid_single"].rjust(5), r["breakeven_trips_cash"].rjust(5), r["breakeven_trips_prepaid"].rjust(5))
