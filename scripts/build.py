"""observations.csv + manual.csv -> fares.csv: one row per product per price spell.
"build.py reduced" does the same for the *_reduced.csv files (student, senior, Community, EquiPass, U-Pass).

A spell is a run of consecutive observations at the same price. Its effective date is
taken from the page's own "effective <date>" text only when that date falls after the
last sighting of the previous price and on/before the first sighting of this one;
(see the rule in the loop); otherwise the change is bracketed by (changed_after, changed_by)."""
import csv, sys
from datetime import date, datetime, timedelta
WB = "https://web.archive.org/web/{}/{}"
MAX_GAP = 3 * 365  # same price on both sides, but unseen this many days: not assumed to hold in between
PRODUCTS = ["cash", "tickets", "presto", "pass", "pass_express", "pass_annual", "pass_annual_express"]
SET = ""
if sys.argv[1:] == ["reduced"]:
    sys.path.insert(0, "scripts"); from parse_reduced import KEYS
    SET, PRODUCTS = "_reduced", KEYS + ["upass"]
excluded = {r["timestamp"] for r in csv.DictReader(open("data/inputs/excluded.csv"))}

def iso(ts): return f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
def parse_eff(s):
    s = " ".join(s.replace(",", " ").replace(".", " ").split())
    for fmt in ("%B %d %Y", "%b %d %Y", "%b %d %Y"):
        if s[:4] == "Sept": s = "Sep" + s[4:]
        try: return datetime.strptime(s, fmt).date().isoformat()
        except ValueError: pass
    return ""

def value(r, p):
    if p == "tickets":
        return round(float(r["ticket_unit"]) * int(r["tickets_per_ride"]), 2) if r["ticket_unit"] and r["tickets_per_ride"] else None
    return round(float(r[p]), 2) if r.get(p) else None

# 1. sightings: (date, product, price, source_url, source_type, stated_effective, note)
sight = []
for r in csv.DictReader(open(f"data/inputs/observations{SET}.csv")):
    if r["timestamp"] in excluded: continue
    eff = parse_eff(r["effective_text"])
    if eff and eff > iso(r["timestamp"]): continue  # page previewing future fares
    for p in PRODUCTS:
        v = value(r, p)
        if v is not None:
            sight.append(dict(d=iso(r["timestamp"]), p=p, v=v, url=WB.format(r["timestamp"], r["original"]),
                              src="wayback_page", eff=eff, note=""))
for m in csv.DictReader(open(f"data/inputs/manual{SET}.csv")):
    sight.append(dict(d=m["effective_date"] or m["observed"], p=m["product"], v=round(float(m["price"]), 2) if m["price"] else None,
                      url=m["source_url"], src=m["source_type"], eff=m["effective_date"], note=m["note"], manual=True,
                      seen=m["observed"]))  # page still showed the price on this day

# 2. spells per product
out, gaps = [], []
for p in PRODUCTS:
    ss = sorted((s for s in sight if s["p"] == p), key=lambda s: (s["d"], not s.get("manual")))
    spells = []
    for s in ss:
        if spells and spells[-1]["v"] == s["v"]:
            sp = spells[-1]
            if (date.fromisoformat(s["d"]) - date.fromisoformat(sp["last"])).days > MAX_GAP: sp["gaps"].append((p, sp["last"], s["d"]))
            sp["last"] = max(sp["last"], s["d"]); sp["n"] += 1
            if s.get("manual") and s["eff"] and not sp["eff_manual"]:
                sp["eff_manual"] = s["eff"]
            if s.get("manual"): sp["sources"].append(s)
        else:
            spells.append(dict(v=s["v"], first=s["d"], last=s["d"], n=1, eff_manual=s["eff"] if s.get("manual") else "",
                               cands=[], obs=[], gaps=[], sources=[s]))
        spells[-1]["last"] = max(spells[-1]["last"], s.get("seen", ""))
        spells[-1]["cands"].append(s["eff"])
        spells[-1]["obs"].append(s.get("seen") or s["d"])  # when a source showed it, not when it took effect
    prev = None
    for sp in spells:
        lo = prev["last"] if prev else ""
        # a stated date counts if the previous spell didn't already claim it (headings lag
        # behind prices) and it falls no more than 45 days after the first sighting
        # (pass prices are posted ahead of the month they cover)
        taken = set(prev["cands"]) if prev else set()
        horizon = (date.fromisoformat(sp["first"]) + timedelta(days=45)).isoformat()
        stated = sorted({e for e in sp["cands"] if e and e not in taken and (not prev or e > prev["first"]) and e <= horizon}, reverse=True)
        eff = sp["eff_manual"] or (stated[0] if stated else "")
        src = sp["sources"][0]
        out.append(dict(product=p, price="" if sp["v"] is None else f"{sp['v']:.2f}",
                        status="discontinued" if sp["v"] is None else "active", effective_date=eff,
                        changed_after="" if eff else lo, changed_by="" if eff else sp["first"],
                        first_seen=min(sp["obs"]), last_seen=max(sp["obs"]), n_sightings=sp["n"],
                        source_url=src["url"], source_type=src["src"],
                        note="; ".join(s["note"] for s in sp["sources"] if s["note"])))
        gaps += sp["gaps"]
        prev = sp
for n in csv.DictReader(open(f"data/inputs/notes{SET}.csv")):
    for r in out:
        if r["product"] == n["product"] and r["price"] == f"{float(n['price']):.2f}":
            r["note"] = "; ".join(x for x in [r["note"], n["note"]] if x)
            if n["source_url"]: r["source_url"] = n["source_url"]  # clearer than the first page to show the price
            if n["set_effective"]:  # date stated on another page of the same site
                r["effective_date"], r["changed_after"], r["changed_by"] = n["set_effective"], "", ""
            if n.get("set_changed_by"): r["changed_by"] = n["set_changed_by"]  # no date stated, but on sale by then
            if n["clear_effective"] and r["effective_date"]:
                prev = [x for x in out if x["product"] == r["product"] and x["first_seen"] < r["first_seen"]]
                r["changed_after"], r["changed_by"], r["effective_date"] = prev[-1]["last_seen"] if prev else "", r["first_seen"], ""
# a City document that gives the same price, matched on product, price and date
city = {(r["product"], r["price"], r["date"]): r for r in csv.DictReader(open("data/inputs/city_sources.csv"))}
for r in out:
    c = city.pop((r["product"], r["price"], r["effective_date"] or r["changed_by"]), {})
    r.update({k: c.get(k, "") for k in ("city_source_url", "city_source_type", "city_approval_url", "city_source_note")})
if left := [k for k in city if k[0] in PRODUCTS]:
    sys.exit(f"city_sources.csv rows that match no price: {left}")
with open(f"data/fares{SET}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    when = r["effective_date"] or f"{r['changed_after'] or '?'} .. {r['changed_by']}"
    print(r["product"].ljust(20), r["price"].rjust(7), when.ljust(25), r["last_seen"], r["source_type"], r["n_sightings"])
# same price on both sides, but too long unseen to assume it held: panel.py leaves these months blank
with open(f"data/gaps{SET}.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["product", "seen", "next_seen"]); w.writerows(gaps)
