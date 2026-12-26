"""fares.csv -> monthly.csv: price in force on the 1st of each month, plus break-even trips.
A spell starts on its effective_date, or (if only bracketed) on its changed_by date.
Also fares_reduced.csv -> monthly_reduced.csv, with each pass's discount from the adult monthly pass."""
import csv
from datetime import date
def start(r): return r["effective_date"] or r["changed_by"]
months = [f"{y}-{m:02d}-01" for y in range(1996, 2027) for m in range(1, 13)]
def load(name): return list(csv.DictReader(open(f"data/{name}.csv")))
def in_force(d, products, rows, gaps):
    rec = {"month": d[:7]}
    for p in products:
        spells = [r for r in rows if r["product"] == p]
        rec[p] = ""
        for i, r in enumerate(spells):
            nxt = spells[i + 1] if i + 1 < len(spells) else None
            # in force from its start until: next spell's effective date if known, else its own last sighting
            end = held = max(r["last_seen"], start(r))  # a fare announced ahead may be last seen before it starts
            if nxt and nxt["effective_date"] and (date.fromisoformat(nxt["effective_date"]) - date.fromisoformat(end)).days <= 400:
                end = nxt["effective_date"]  # short unobserved gap: assume no change until the next known change
            if start(r) <= d and (d < end or d <= held):
                rec[p] = r["price"]
        if any(g["product"] == p and g["seen"] < d < g["next_seen"] for g in gaps):
            rec[p] = ""  # too long unseen to assume the price held
    return rec
def write(path, out):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)

rows, gaps, out = load("fares"), load("gaps"), []
for d in months:
    rec = in_force(d, ["cash", "tickets", "presto", "pass", "pass_express"], rows, gaps)
    prepaid = rec["presto"] or rec["tickets"]
    rec["prepaid_single"] = prepaid
    rec["breakeven_trips_prepaid"] = f"{float(rec['pass'])/float(prepaid):.1f}" if rec["pass"] and prepaid else ""
    rec["breakeven_trips_cash"] = f"{float(rec['pass'])/float(rec['cash']):.1f}" if rec["pass"] and rec["cash"] else ""
    out.append(rec)
write("data/monthly.csv", out)
for r in out:
    if r["month"].endswith("-07"): print(r["month"], r["pass"].rjust(7), r["cash"].rjust(5), r["prepaid_single"].rjust(5), r["breakeven_trips_cash"].rjust(5), r["breakeven_trips_prepaid"].rjust(5))

# discount = 1 - price / adult regular monthly pass; the U-Pass is sold per four-month semester
rows, gaps, red = load("fares_reduced"), load("gaps_reduced"), []
for d, adult in zip(months, out):
    rec = in_force(d, ["student_pass", "youth_pass", "senior_pass", "community_pass", "equipass", "upass",
                       "senior_presto", "senior_cash", "community_single", "equipass_single"], rows, gaps)
    if d[5:7] in ("05", "06", "07", "08") and (d[:4] < "2016" or d[:4] == "2020"):
        rec["upass"] = ""  # no summer U-Pass before 2016; suspended in summer 2020
    rec["adult_pass"] = adult["pass"]
    for p in ["student_pass", "youth_pass", "senior_pass", "community_pass", "equipass", "upass"]:
        month = float(rec[p]) / (4 if p == "upass" else 1) if rec[p] else None
        rec[p + "_discount"] = f"{1 - month / float(adult['pass']):.3f}" if month and adult["pass"] else ""
    red.append(rec)
write("data/monthly_reduced.csv", red)
