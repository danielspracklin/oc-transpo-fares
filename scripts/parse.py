"""Pull adult regular-route fares out of one snapshot's text.
Returns dict with any of: cash, ticket_unit, tickets_per_ride, presto, pass, pass_express, effective."""
import re
M = r"\$ ?(\d{1,3}\.\d\d)"
PAIR = r"Adult(?: & Youth)?(?: Ages [\d+\-–]+)?\s*(?:-->)?\s*\$(\d\.\d\d) \$(\d\.\d\d)"

ANNUAL = r" ?\*? ?\$ ?(\d[\d,]*[.,]\d\d)"  # "$1,090.80", and once "$939,60"
def money(s): return int(re.sub(r"\D", "", s)) / 100

def first(pats, t, cast=float):
    for p in pats:
        m = re.search(p, t)
        if m: return cast(m.group(1))
    return None

def parse(t):
    if "Page not found" in t or "Error 404" in t: return {}
    d = {}
    m = re.search(r"(?i)effective(?: as of)? ([A-Z][a-z]+\.?) ?(\d{1,2})(?:st|nd|rd|th)?,? (\d{4})", t)  # "July1, 2008"
    d["effective"] = f"{m.group(1)} {m.group(2)}, {m.group(3)}" if m else None
    _ = first([r"(?i)effective(?: as of)? (\w+ \d{1,2})(?:st|nd|rd|th)?,? (\d{4})"], t, str)
    d["pass"] = first([r"Adult, Regular " + M,r"(?:Regular Adult|Adult Regular)(?: Monthly)?(?: Pass)? " + M,
                       r"(?i)Per Month .{0,80}?Adults? (?:Regular Routes |Ages 20\+ |\(?ages? 20\+?\)? )?" + M,
                       r"Adults? Ages 20\+ " + M,
                       r"Adult Regular Routes \$(\d{2,3}\.\d\d)",   # 2015-16
                       r"Adult Monthly Pass Regular " + M,       # 2010-12 passes page
                       r"(?:Adult Regular|Transpass)\.+ " + M + r" / month"], t)  # 2001-03 dot leaders
    d["pass_express"] = first([r"Adult, Express " + M,r"(?:Express Adult|Adult Express)(?: Monthly| Routes| and Regular Routes)? " + M,
                               r"Adult Monthly Pass Regular \$\d+\.\d\d Express " + M,
                               r"(?:Adult Express|Unipass)\.+ " + M + r" / month"], t)
    d["pass_annual"] = first([r"(?:Regular Adult Annual|Adult ?,? Regular Annual|Annual Regular)" + ANNUAL], t, money)
    d["pass_annual_express"] = first([r"(?:Express Adult Annual|Adult ?,? Express Annual|Annual Express)" + ANNUAL], t, money)
    m = re.search(PAIR, t)
    if m: d["presto"], d["cash"] = float(m.group(1)), float(m.group(2))
    d["cash"] = d.get("cash") or first([r"Adult, Regular \(ages 12 & up\) " + M + r" or",r"Regular Adult (?:\(ages 12 & up\) )?" + M + r" or",
                       r"Children aged? 6 to 11 " + M + r" or \d tickets",
                       r"Child \(age 6-11\)\* [^$]{0,90}\$\d\.\d\d or " + M,  # 2002-04 column layouts
                       r"Regular \(ages 12 and up\) " + M,
                       r"Cash \$?(\d\.\d\d) O-Payment",
                       r"Adult[^$]{0,40}Regular Routes " + r"\$\d\.\d\d " + M + r" \d ",
                       r"Adult & Youth Ages 13\+ \$\d\.\d\d " + M,
                       r"Ages 13(?:-19|\+)?\s*(?:-->)? \$\d\.\d\d " + M], t)
    d["presto"] = d.get("presto") or first([r"Adult[^$]{0,40}Regular Routes " + M + r" \$\d\.\d\d \d ",
                         r"Adult & Youth Ages 13\+ " + M,
                         r"Ages 13(?:-19|\+)?\s*(?:-->)? " + M,
                         r"Presto fares Adult " + M], t)
    d["tickets_per_ride"] = first([r"Adult, Regular \(ages 12 & up\) \$\d\.\d\d or (\d) tickets",r"Regular Adult (?:\(ages 12 & up\) )?\$\d\.\d\d or \.* ?(\d)",
                                   r"Children aged? 6 to 11 \$\d\.\d\d or (\d) tickets",
                                   r"Child \(age 6-11\)\* [^$]{0,90}(?:\$\d\.\d\d or ){2,4}\d (\d)",
                                   r"Regular \(ages 12 and up\) \$\d\.\d\d or (\d) bus tickets",
                                   r"Regular Routes \$\d\.\d\d \$\d\.\d\d (\d) "], t, int)
    tu = first([r"Tickets are (\d\d\.\d)\s*\S?\s*each",  # 92.5 cents, 2005
                r"Bus tickets \$(\d\.\d\d) each",r"Tickets? (?:are |cost )?\$ ?(\d\.\d\d) each", r"Tickets?\s*(?:are|\.+)?\s*(\d\d)\s*\S?\s*each",
                r"(?:Each ticket is|Bus tickets) (\d\d)\s*\S? each", r"[Tt]ickets (?:\(\w+\) )?cost " + M,
                r"2015 Bus Ticket 6 Pack " + M], t)
    if tu is not None: d["ticket_unit"] = tu / 100 if tu >= 10 else tu
    return {k: v for k, v in d.items() if v is not None}
