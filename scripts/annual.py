"""fares.csv + monthly.csv -> annual.csv: the adult annual pass against twelve monthly passes, by calendar year.
The pass ran January to December, so each year uses the price on offer on January 25 (after that it was pro-rated).
Break-even is rides per month: the year's cost / the sum of that year's twelve monthly single fares."""
import csv
fares = list(csv.DictReader(open("data/fares.csv")))
monthly = list(csv.DictReader(open("data/monthly.csv")))
def on(product, day):
    s = [r for r in fares if r["product"] == product and (r["effective_date"] or r["changed_by"]) <= day]
    return float(s[-1]["price"]) if s and s[-1]["price"] else None
out = []
for y in range(1996, 2027):
    ms = [m for m in monthly if m["month"][:4] == str(y)]
    for kind, annual, mon in (("regular", "pass_annual", "pass"), ("express", "pass_annual_express", "pass_express")):
        a = on(annual, f"{y}-01-25")
        if a is None: continue
        tot = lambda c: sum(float(m[c]) for m in ms) if all(m[c] for m in ms) else None
        twelve, tick, cash = tot(mon), tot("prepaid_single"), tot("cash")
        be = lambda cost, fare: f"{cost / fare:.1f}" if cost and fare and kind == "regular" else ""  # express rides cost more; not in the data
        out.append(dict(year=y, type=kind, annual_price=f"{a:.2f}", per_month=f"{a / 12:.2f}",
                        twelve_monthly_passes=f"{twelve:.2f}" if twelve else "",
                        saving=f"{twelve - a:.2f}" if twelve else "", saving_pct=f"{100 * (1 - a / twelve):.1f}" if twelve else "",
                        breakeven_annual_prepaid=be(a, tick), breakeven_monthly_prepaid=be(twelve, tick),
                        breakeven_annual_cash=be(a, cash), breakeven_monthly_cash=be(twelve, cash)))
with open("data/annual.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out: print(*r.values(), sep="  ")
