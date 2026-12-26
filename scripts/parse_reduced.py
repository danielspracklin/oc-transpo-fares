"""Pull student, senior, Community and EquiPass prices out of one snapshot's text.
Same pages as parse.py. Rural express passes and child fares are left out."""
import re
from parse import money

P = r"\$ ?(\d[\d,]*\.\d\d)"
GAP = r"[^$]{0,60}?"  # footnote text between a label and its price
KEYS = ["student_pass", "student_pass_express", "student_semester", "student_semester_express",
        "student_annual", "student_annual_express", "youth_pass", "senior_pass", "senior_annual", "senior_presto", "senior_cash",
        "community_pass", "community_single", "equipass", "equipass_single"]

def first(pats, t):
    for p in pats:
        m = re.search(p, t)
        if m: return money(m.group(1))
    return None

def between(t, start, end):
    m = re.search("(?:" + start + r")(.*?)(?:" + end + r"|$)", t)
    return m.group(1) if m else ""

def parse_reduced(t):
    if "Page not found" in t or "Error 404" in t: return {}
    d = {}
    if re.search(r"Per month Rider Presto", t):  # 2019-
        ride, month = between(t, r"Per ride ", r"Per 1, 3, 5, 7 days"), between(t, r"Per month Rider ", r"Para Transpo rural zone|Don't have|Para Transpo Rural Zone")
        d["senior_presto"] = first([r"Seniors? Ages 65\+ " + P], ride)
        d["senior_cash"] = first([r"Seniors? Ages 65\+ \$\d\.\d\d " + P], ride)
        d["equipass_single"] = first([r"EquiPass Eligibility(?: for the Equi[Pp]ass)? " + P], ride)
        d["community_single"] = first([r"Community Eligibility(?: for the Community discount)? " + P], ride)
        d["youth_pass"] = first([r"Youth Ages [\d–-]+(?: & under)? " + P], month)
        d["senior_pass"] = first([r"Seniors? Ages 65\+ " + P], month)
        d["equipass"] = first([r"EquiPass Eligibility(?: for the Equi[Pp]ass)? " + P], month)
        d["community_pass"] = first([r"Community Eligibility(?: for the Community discount)? " + P], month)
    elif re.search(r"PER MONTH", t):  # July 2012-2016
        month, ride = between(t, r"PER MONTH", r"PER RIDE"), between(t, r"PER RIDE PER DAY|PER RIDE Per Day", r"O-TRAIN FARES|PRESTO card|PARA TRANSPO")
        reg, exp = between(month, r"Regular Routes", r"Adult Express"), between(month, r"Adult Express", r"$")
        d["student_pass"] = first([r"Student (?:\()?13 ?- ?19\)? " + P], reg)
        d["student_pass_express"] = first([r"Student (?:\()?13 ?- ?19\)? " + P], exp)
        d["senior_pass"] = first([r"Senior(?: 65\+)? " + P], month)
        d["community_pass"] = first([r"Community Pass " + P], month)
        d["senior_presto"] = first([r"Senior 65\+ " + P], ride)
        d["senior_cash"] = first([r"Senior 65\+ \$\d\.\d\d " + P], ride)
    elif re.search(r"Student Monthly Pass Regular", t):  # 2010-12 passes page
        d["student_pass"] = first([r"Student Monthly Pass Regular " + P], t)
        d["student_pass_express"] = first([r"Student Monthly Pass Regular \$[\d.]+ Express " + P], t)
        sem = between(t, r"Student Semester Pass \(post", r"Student Annual Pass")
        d["student_semester"] = first([r"Regular " + P], sem)
        d["student_semester_express"] = first([r"Regular \$[\d.]+ Express " + P], sem)
        ann = between(t, r"Student Annual Pass (?=Regular|The Student)", r"Senior Transit Pass|Seniors? passes are")
        d["student_annual"] = first([r"Regular " + P], ann)
        d["student_annual_express"] = first([r"Regular \$[\d.]+ Express " + P], ann)
        d["senior_pass"] = first([r"Senior Monthly Pass " + P], t)
        d["senior_annual"] = first([r"Senior Annual Pass " + P], t)
        d["community_pass"] = first([r"Community Monthly Pass " + P], t)
    else:  # 2001-09 main fares page and the student and senior pages
        d["student_pass"] = first([r"(?<!Annual )(?:Regular Student|Student,? Regular) " + P, r"Student Passes are available: TransPass " + P], t)
        d["student_pass_express"] = first([r"(?<!Annual )(?:Express Student|Student,? Express) " + P,
                                           r"Student Passes are available: TransPass \$[\d.]+ Unipass " + P], t)
        d["student_semester"] = first([r"(?:Regular Student|Student, Regular) Semester\b" + GAP + r"\$[\d.]+ for pass protection\)? " + P,
                                       r"(?:Regular Student|Student, Regular) Semester ?\*? ?" + P], t)
        d["student_semester_express"] = first([r"(?:Express Student|Student, Express) Semester\b" + GAP + r"\$[\d.]+ for pass protection\)? " + P,
                                               r"(?:Express Student|Student, Express) Semester ?\*? ?" + P], t)
        d["student_annual"] = first([r"(?:Regular Student|Student, Regular) Annual ?\*? ?" + P, r"Annual (?:Student Regular|Transpass) " + P], t)
        d["student_annual_express"] = first([r"(?:Express Student|Student, Express) Annual ?\*? ?" + P, r"Annual (?:Student Express|Unipass) " + P], t)
        d["senior_pass"] = first([r"Senior 65 ?\+(?: \+\+ \(all passes\))? " + P, r"Senior Pass(?: - 65\+)? " + P], t)
        d["senior_annual"] = first([r"Senior 65\+ Annual " + P], t)
        d["community_pass"] = first([r"Community Pass " + P], t)
    return {k: v for k, v in d.items() if v is not None}
