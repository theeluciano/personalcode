"""Black & Gold Seal generator.

Usage: python3 build_seal.py   (edit CLIENT at the bottom or import build_client)
Needs: pyswisseph, playwright (chromium), fonts in ./fonts (Cormorant Garamond + Inter woff2).
Produces: <out>/Black-Gold-Seal_<Name>.pdf and a private operator sheet.
"""
import asyncio
import calendar
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from app.engine import BirthData, build_chart_context  # noqa: E402
from app.seal_guides import MONTH_FOR_YOU, MONTH_GUIDE, OPENING_GUIDE, SEASON_DONE, SEASON_DONT  # noqa: E402
from app.seal_library import NUMS, SEASON_NOW, THEME, BLACK_LEAN, GOLD_LEAN, compose, join_words, month_label  # noqa: E402
from app.seal_rules import MONEY_PHASE_NAMES, SEASONS, find_banned  # noqa: E402

FONTS = Path(__file__).resolve().parent / "fonts"

CSS = r"""
@font-face{font-family:'Cormorant Garamond';font-weight:400;font-style:normal;src:url('FONTS/cormorant-garamond-latin-400-normal.woff2') format('woff2');}
@font-face{font-family:'Cormorant Garamond';font-weight:500;font-style:normal;src:url('FONTS/cormorant-garamond-latin-500-normal.woff2') format('woff2');}
@font-face{font-family:'Cormorant Garamond';font-weight:600;font-style:normal;src:url('FONTS/cormorant-garamond-latin-600-normal.woff2') format('woff2');}
@font-face{font-family:'Cormorant Garamond';font-weight:400;font-style:italic;src:url('FONTS/cormorant-garamond-latin-400-italic.woff2') format('woff2');}
@font-face{font-family:'Cormorant Garamond';font-weight:500;font-style:italic;src:url('FONTS/cormorant-garamond-latin-500-italic.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:400;src:url('FONTS/inter-latin-400-normal.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:500;src:url('FONTS/inter-latin-500-normal.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:600;src:url('FONTS/inter-latin-600-normal.woff2') format('woff2');}
@page{size:A4;margin:0}
:root{--bg:#0B0A0F;--gold:#C7A25C;--gold-hi:#DDBE75;--ivory:#F4EEE3;--dim:#CFC6B6;--hair:rgba(199,162,92,.35)}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg)}
body{width:210mm;color:var(--ivory);font-family:'Inter',sans-serif;font-variant-numeric:lining-nums;font-feature-settings:'lnum' 1;
 -webkit-print-color-adjust:exact;print-color-adjust:exact;background:radial-gradient(ellipse at 50% 0%,#17121F 0%,var(--bg) 62%)}
.frame{position:absolute;inset:8mm;border:.6pt solid var(--gold)}
.frame2{position:absolute;inset:10.2mm;border:.3pt solid var(--hair)}
.sheet{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always;break-after:page}
.sheet:last-child{page-break-after:auto;break-after:auto}
.pg{position:absolute;inset:15mm 20mm 21mm 20mm;display:flex;flex-direction:column}
.pfoot{position:absolute;left:20mm;right:20mm;bottom:12.2mm;display:flex;justify-content:space-between;font-size:6.2pt;letter-spacing:.16em;color:var(--gold);opacity:.75}
.label{font-size:7.2pt;letter-spacing:.32em;color:var(--gold);font-weight:600}
.for{margin-top:3.2mm;font-size:7.6pt;letter-spacing:.18em;color:var(--dim)}
.rule{height:.5pt;background:linear-gradient(90deg,transparent,var(--gold),transparent)}
.cover{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 24mm}
.cover .emblem{width:52mm;height:52mm;margin-bottom:9mm}
.ctitle{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:58pt;line-height:1;margin:5mm 0 2mm}
.csub{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:17pt;color:var(--gold-hi);margin:0 0 9mm}
.cname{font-family:'Cormorant Garamond',serif;font-size:25pt;letter-spacing:.14em;color:var(--ivory);margin:2mm 0}
.cmeta{font-size:8.4pt;letter-spacing:.2em;color:var(--dim);margin-top:1.5mm}
.sh{display:flex;gap:5mm;align-items:center}
.roman{font-family:'Cormorant Garamond',serif;font-size:42pt;line-height:1;color:var(--gold);min-width:19mm;text-align:center;padding-right:1mm}
.st{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:25pt;line-height:1.05;margin:0}
.ss{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:12.5pt;color:var(--gold-hi);margin-top:1mm}
.stmt{border-left:1.2pt solid var(--gold);padding:1mm 0 1mm 4mm;margin:3mm 0 2mm;font-family:'Cormorant Garamond',serif;font-style:italic;font-size:17pt;line-height:1.3;color:var(--gold-hi)}
.kv{margin-top:3.6mm}
.kv h3{font-size:6.9pt;letter-spacing:.2em;color:var(--gold);font-weight:600;margin:0 0 1mm}
.kv p,.body p{font-size:9.5pt;line-height:1.6;color:var(--dim);margin:0 0 1.6mm}
.dia{list-style:none;margin:1mm 0 0;padding:0}
.dia li{font-size:9.5pt;line-height:1.55;color:var(--dim);padding-left:5mm;position:relative;margin-bottom:1.6mm}
.dia li::before{content:"\25C6";position:absolute;left:0;top:.2mm;color:var(--gold);font-size:6.5pt}
.dia li b{color:var(--ivory);font-weight:600}
.card{border:.6pt solid var(--hair);border-radius:2mm;padding:4.2mm 4.6mm;background:rgba(199,162,92,.045)}
.card.gold{border-color:var(--gold);background:rgba(199,162,92,.10)}
.card .tag{font-size:6.4pt;letter-spacing:.22em;color:var(--gold);margin-bottom:1.6mm;font-weight:600}
.card p{font-size:9.1pt;line-height:1.55;color:var(--dim);margin:0 0 1.3mm}
.card .mh{font-family:'Cormorant Garamond',serif;font-size:15pt;color:var(--ivory);margin:0 0 1.6mm}
.glance{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin:4mm 0}
.glance .card p{font-size:10pt;line-height:1.45;color:var(--ivory)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:3.6mm}
table.t{width:100%;border-collapse:collapse;margin-top:3mm}
table.t th{font-size:6.3pt;letter-spacing:.2em;color:var(--gold);text-align:left;padding:1.4mm 2mm;border-bottom:.6pt solid var(--gold);font-weight:600}
table.t td{font-size:8.7pt;line-height:1.45;color:var(--dim);padding:2mm 2mm;border-bottom:.4pt solid var(--hair);vertical-align:top}
table.t td.k{color:var(--ivory);font-weight:500}
table.t tr.now td{background:rgba(199,162,92,.14);color:var(--ivory)}
.chip2{display:inline-block;font-size:6pt;letter-spacing:.18em;border:.6pt solid var(--gold);padding:.4mm 2mm;border-radius:10mm;color:var(--gold);font-weight:600}
.chip2.black{background:#000;color:var(--ivory);border-color:var(--hair)}
.aff{margin-top:5mm;border:.8pt solid var(--gold);padding:6mm 8mm;text-align:center;background:rgba(199,162,92,.07)}
.aff .al{font-size:7pt;letter-spacing:.34em;color:var(--gold);font-weight:600;margin-bottom:2.4mm}
.aff p{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:15.5pt;line-height:1.38;color:var(--gold-hi);margin:0}
.fine{font-size:7pt;line-height:1.5;color:var(--dim);opacity:.85;margin-top:3mm;text-align:center}
.note{font-size:8.4pt;line-height:1.5;color:var(--dim);font-style:italic;margin-top:2.4mm}
.close{margin-top:auto;text-align:center;padding-top:3mm}
.pg.roomy .kv p,.pg.roomy .body p{font-size:10.6pt;line-height:1.72}
.pg.roomy .dia li{font-size:10.6pt;line-height:1.66;margin-bottom:2.4mm}
.pg.roomy .kv{margin-top:6mm}.pg.roomy .kv h3{font-size:7.4pt;margin-bottom:1.6mm}
.pg.roomy .card p{font-size:10pt;line-height:1.62}.pg.roomy .glance .card p{font-size:11.2pt;line-height:1.5}
.pg.roomy .aff p{font-size:17.5pt}.pg.roomy .note{font-size:9.4pt}
.pol{border-top:.5pt solid var(--hair);padding:3mm 0 2.4mm}
.pol h4{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:14.5pt;margin:0 0 1.2mm;color:var(--ivory)}
.pol .c2{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.pol .k{font-size:6.2pt;letter-spacing:.24em;color:var(--gold);font-weight:600;margin-bottom:.6mm}
.pol .c2 p{font-size:8.7pt;line-height:1.5;color:var(--dim);margin:0}
.pol .wr{font-family:'Cormorant Garamond',serif;font-style:italic;font-size:11pt;color:var(--gold-hi);margin-top:1.4mm}
.mg{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:3.4mm}
.m{border:.6pt solid var(--hair);border-radius:2mm;padding:3mm 3mm 3.2mm;background:rgba(255,255,255,.012)}
.m.PUSH{border-color:var(--gold);background:rgba(199,162,92,.10)}.m.BUILD{border-color:var(--gold);border-style:dashed}
.m.REST{background:rgba(255,255,255,.03)}
.m .md{font-size:5.9pt;letter-spacing:.2em;color:var(--dim)}
.m .mn{font-family:'Cormorant Garamond',serif;font-size:14.5pt;line-height:1.05;margin:.8mm 0 1.6mm;color:var(--ivory)}
.m.PUSH .mn{color:var(--gold-hi)}
.m .ml{font-size:7.4pt;line-height:1.4;color:var(--dim);margin-top:1.6mm}
.legend{display:flex;gap:4mm;flex-wrap:wrap;margin-top:3mm;font-size:7.2pt;color:var(--dim);align-items:center}
.tight table.t td{padding:1.25mm 2mm;font-size:8.2pt;line-height:1.35}.tight table.t th{padding:1mm 2mm}
.mgrid{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:1mm}
.mc{border:.6pt solid var(--hair);border-radius:2mm;padding:3.2mm 3.6mm 3.4mm}
.mc.PUSH{border-color:var(--gold);background:rgba(199,162,92,.10)}.mc.BUILD{border-color:var(--gold);border-style:dashed}
.mc .mh{display:flex;justify-content:space-between;align-items:center}
.mc .mm{font-size:6.2pt;letter-spacing:.2em;color:var(--dim)}
.mc .mt{font-family:'Cormorant Garamond',serif;font-size:15pt;line-height:1.1;margin:.8mm 0 .6mm;color:var(--ivory)}
.mc.PUSH .mt{color:var(--gold-hi)}
.ml2{font-size:6.2pt;letter-spacing:.22em;color:var(--gold);font-weight:600;margin:1.7mm 0 .6mm}
.mc ul,.oc ul{margin:0;padding-left:3.3mm}
.mc li,.oc li{font-size:8.05pt;line-height:1.38;color:var(--dim);margin-bottom:.8mm}
.mc p,.oc p{font-size:8.05pt;line-height:1.4;color:var(--dim);margin:0}
ul.do li::marker{color:var(--gold)}ul.dont li::marker{color:#C9808C}
.oc{border:.6pt solid var(--hair);border-radius:2mm;padding:3.4mm 4mm 3.6mm;margin-top:3.2mm}
.oc.cur{border-color:var(--gold);background:rgba(199,162,92,.10)}
.oc .ow{font-size:6.4pt;letter-spacing:.2em;color:var(--gold);font-weight:600}
.oc .ot{font-family:'Cormorant Garamond',serif;font-size:14.5pt;line-height:1.15;color:var(--ivory);margin:.8mm 0 .4mm}
.cols2{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.wl{border-bottom:.6pt solid var(--hair);height:6.4mm;margin:0 0 1mm;font-size:7pt;color:var(--dim);display:flex;align-items:flex-end}
.rtable td{font-size:8.3pt}
ol.q{margin:1mm 0 0;padding-left:5mm}ol.q li{font-size:9pt;line-height:1.5;color:var(--dim);margin-bottom:1mm}ol.q li b{color:var(--ivory);font-weight:600}
"""
CSS = CSS.replace("FONTS/", f"file://{FONTS}/")


def fiso(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {calendar.month_name[d.month]} {d.year}"


def myiso(iso):
    d = date.fromisoformat(iso)
    return f"{calendar.month_name[d.month]} {d.year}"


def abbr(iso):
    d = date.fromisoformat(iso)
    return f"{calendar.month_abbr[d.month]} {d.year}"


def low(s):
    return s[0].lower() + s[1:]


def emblem(letters):
    return f"""<svg class="emblem" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
<defs><path id="ring" d="M60,60 m-44,0 a44,44 0 1,1 88,0 a44,44 0 1,1 -88,0"/></defs>
<circle cx="60" cy="60" r="57" fill="none" stroke="#C7A25C" stroke-width="1.4"/><circle cx="60" cy="60" r="53" fill="none" stroke="#C7A25C" stroke-width=".5"/>
<circle cx="60" cy="60" r="33" fill="#0B0A0F" stroke="#C7A25C" stroke-width="1"/>
<text font-family="Inter" font-size="6.1" font-weight="600" fill="#DDBE75" letter-spacing="1.4"><textPath href="#ring" textLength="272" lengthAdjust="spacing">THE BLACK &amp; GOLD SEAL ✦ PERSONAL CODE ✦ </textPath></text>
<text x="60" y="68" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="26" letter-spacing="1" fill="#DDBE75">{letters}</text></svg>"""


def head(roman, title, sub):
    r = f'<div class="roman">{roman}</div>' if roman else '<div style="min-width:19mm"></div>'
    return (f'<div class="sh">{r}<div><h2 class="st">{title}</h2><div class="ss">{sub}</div></div></div>'
            f'<div class="rule" style="margin:3.4mm 0 2mm"></div>')


def kv(label, text):
    return f'<div class="kv"><h3>{label}</h3><p>{text}</p></div>' if text else f'<div class="kv"><h3>{label}</h3></div>'


def dia(items):
    return '<ul class="dia">' + "".join(f"<li><b>{h}</b> {t}</li>" for h, t in items) + "</ul>"


def build_client(cl):
    name, birth, place = cl["name"], cl["birth"], cl["place"]
    first = name.split()[0]
    NAME = name.upper()
    prepared = cl["prepared"]
    c = compose(name, birth, cl["start_year"], cl["start_month"])
    v, uniq, loud, lean, rhythm = c["v"], c["uniq"], c["loud"], c["lean"], c["rhythm"]
    su, bd = v["soul_urge"], v["birthday"]
    N = NUMS
    ctx = build_chart_context(
        BirthData(birth.isoformat(), cl.get("time"), cl["lat"], cl["lon"], cl["tz"], "exact" if cl.get("time") else "sunrise", place),
        as_of=datetime(prepared.year, prepared.month, prepared.day, tzinfo=timezone.utc),
        adult_from=date(birth.year + 18, birth.month, min(birth.day, 28)).isoformat())
    sat, tl = ctx["saturn"], ctx["saturn"]["timeline"]
    cur, summit = tl[0], [r for r in tl if r["is_summit"]][0]
    cname, cask = SEASONS[cur["house"]][0], SEASONS[cur["house"]][2]
    sunrise = ctx["meta"]["time_certainty"] == "sunrise"
    R = dict(seasons="VII", money="VIII", openings="IX", rules="X", twelve="XI", monthly="XII", checklist="XIII")
    P = dict(seasons=9, detail=10, money=11, openings=12, rules=14, twelve=15, monthly=16, checklist=19)

    def li(items):
        return "".join(f"<li>{x.replace('page X', 'page ' + str(P['rules']))}</li>" for x in items)

    def sheet(inner, n, roomy=False):
        return (f'<div class="sheet"><div class="frame"></div><div class="frame2"></div><div class="pg{" roomy" if roomy else ""}">{inner}</div>'
                f'<div class="pfoot"><span>PERSONAL CODE · THE SEAL · {NAME}</span><span>{n}</span></div></div>')

    pages = []
    # 1 cover
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    when = f"BORN {birth.day} {calendar.month_name[birth.month].upper()} {birth.year}" + (f" · {place.upper()}" if place else "")
    pages.append(f"""<div class="sheet"><div class="frame"></div><div class="frame2"></div><div class="cover">{emblem(initials)}
<div class="label">THE BLACK &amp; GOLD SEAL</div><div class="ctitle">The Seal</div>
<p class="csub">Your Power · Your Desires · Your Blueprint</p><div class="rule" style="width:60mm;margin:0 0 8mm"></div>
<div class="for">PREPARED FOR</div><div class="cname">{NAME}</div><div class="cmeta">{when}</div>
<div class="cmeta" style="margin-top:1mm">PREPARED {prepared.day} {calendar.month_name[prepared.month].upper()} {prepared.year}</div></div></div>""")

    # 2 glance
    r0 = rhythm[0]
    push = c["next_push"]
    this_month = (f"{month_label(r0)} is a {r0['mode'].lower()} month." +
                  (f" Your next push is {month_label(push)}." if r0["mode"] != "PUSH" and push else ""))
    power_short = N[v["expression"]]["cap_stmt"].replace("Your power is ", "")
    power_short = power_short[0].upper() + power_short[1:]
    fine = ("This Seal is written from your name, birth date and birth place. Because your birth time was not known, your life-season timeline uses sunrise at your birthplace as a stand-in."
            if sunrise else "This Seal is written from your name, birth date, birth time and birth place.")
    pages.append(sheet(f"""{head("", "Your Seal at a glance", "Read this page first")}
<div class="body"><p style="font-family:'Cormorant Garamond',serif;font-size:13pt;line-height:1.45;color:var(--ivory)">Dear {first}, this Seal is written from your name and the day you were born. It reads them as patterns, not verdicts. Take what is useful, test it against your own life, and set the rest down.</p></div>
<div class="glance">
<div class="card gold"><div class="tag">YOUR POWER</div><p>{power_short}</p></div>
<div class="card gold"><div class="tag">WHAT YOU ARE REACHING FOR</div><p>{N[su]["desire_short"]}</p></div>
<div class="card gold"><div class="tag">THIS MONTH</div><p>{this_month}</p></div>
<div class="card gold"><div class="tag">YOUR SEASON NOW</div><p>The {cname}, until {fiso(cur["window_end"])}. {cask}</p></div></div>
<div style="text-align:center;margin:1mm 0 0"><div style="font-family:'Cormorant Garamond',serif;font-size:25pt;letter-spacing:.08em;color:var(--gold-hi)">{" · ".join(c["verbs"])}</div>
<div class="fine" style="margin-top:1mm">The three verbs your Seal keeps returning to.</div></div>
{kv("HOW TO USE THIS SEAL", "")}
{dia([("Two modes.", "Black is for building, protecting and resting. Gold is for stepping out, claiming and being seen. Part II shows you which one a moment calls for."),
      ("Seasons, not lines.", f"Part {R['seasons']} maps your life seasons. Treat the dates as windows, not appointments."),
      ("Daily rules.", f"Part {R['rules']} defines exactly what “your people” and “your one project” mean. Read it first."),
      ("Month by month.", f"Part {R['monthly']} gives you a DO list, a DON’T list and a finish line for every month from {calendar.month_name[cl['start_month']]} {cl['start_year']} to {calendar.month_name[rhythm[-1]['month']]} {rhythm[-1]['year']}."),
      ("Experiments, not rules.", "Every suggestion is something to try. Notice whether it helps, then keep it, adapt it or drop it.")])}
<div class="close"><div class="fine">{fine}</div></div>""", 2, roomy=True))

    # 3 power
    traits = [N[t]["trait"] for t in uniq[:3]]
    shadows = join_words([N[t]["shadow"] for t in uniq[:3]])
    pages.append(sheet(f"""{head("I", "Your Power", "What you bring, and what can cost you")}
<div class="stmt">{N[v["expression"]]["cap_stmt"]}</div>
{kv("WHAT YOU BRING", N[v["expression"]]["cap_long"])}
{kv("YOUR DIRECTION", N[v["life_path"]]["direction"])}
{kv("HOW YOUR POWER SHOWS FIRST", N[v["personality"]]["signal"])}
{kv("YOUR KEY TRAITS", "")}{dia(traits)}
{kv("YOUR MASTERY OVER SHADOW", f"Your mastery is to catch yourself {shadows}. The qualities that make you capable can quietly become the habits that cost you most.")}
{kv("THE DAY YOU WERE BORN", N[bd]["birthday"])}""", 3))

    # 4 modes
    pattern = {"black": "You tend to stay in Black longer than you need to, because private work feels safe, and then step into Gold in a rush when something forces it. Choosing your Gold moments on purpose is one of the most valuable habits you can build.",
               "gold": "You tend to live in Gold: visible, moving and available, and to put off the quiet Black work that would make the Gold last. Choosing your Black moments on purpose, and protecting them, is one of the most valuable habits you can build.",
               "balanced": "You move between the modes easily, which is a strength. The risk is switching by mood instead of by choice. Decide which mode a week or a project is in, and say so to yourself."}[lean]
    pages.append(sheet(f"""{head("II", "Your Two Modes", "Black and Gold")}
<div class="body"><p>Your life moves between two modes. Neither is better. The skill is knowing which one the moment calls for, and not staying in one when it is time for the other.</p></div>
<div class="two"><div class="card"><div class="tag">BLACK MODE</div><div class="mh">Build, protect, rest</div>
<p>Black is where your power is made. It is quiet, private and protected: deep work, restructuring, recovery, and the decisions that should be made without an audience.</p><p>In Black mode you say no more often, keep your calendar thin and let the work speak later.</p></div>
<div class="card gold"><div class="tag">GOLD MODE</div><div class="mh">Step out, claim, harvest</div>
<p>Gold is where your power is seen. It is public and decisive: launching, pricing at full value, asking for the deal and being visible.</p><p>In Gold mode you say yes to the right rooms and you finish things so they can be shown.</p></div></div>
<table class="t"><tr><th></th><th>BLACK</th><th>GOLD</th></tr>
<tr><td class="k">It is for</td><td>Building, protecting and recovering</td><td>Launching, claiming value and being seen</td></tr>
<tr><td class="k">It looks like</td><td>Quiet days, closed doors, finishing groundwork, thin calendars</td><td>Announcements, negotiations, public work, full-price offers</td></tr>
<tr><td class="k">Overused, it becomes</td><td>Isolation, over-preparing, work no one ever sees</td><td>Burnout, performing, promising more than you can hold</td></tr>
<tr><td class="k">You need it when</td><td>You feel scattered or depleted, or are about to make a large commitment</td><td>The work is finished and you are still keeping it to yourself</td></tr></table>
{kv("A SIMPLE TEST", "Before a big decision, ask which mode you are in. If you are tired, crowded or unsure, you are probably in Black and the decision can wait. If the work is ready and the only thing missing is your nerve, you are probably in Gold and waiting is the mistake.")}
{kv("YOUR PATTERN", pattern)}""", 4))

    # 5 desires
    prone = [N[t]["prone"] for t in uniq[:3]]
    order_ns = [su] + [t for t in uniq if t != su]
    notsettle = [N[t]["notsettle"] for t in order_ns[:3]]
    ds = N[su]["desire_short"]
    pages.append(sheet(f"""{head("III", "Your Desires", "What you want, and what you fall prone to")}
<div class="stmt">You want {low(ds)}</div>
{kv("WHAT YOU WANT MOST", N[su]["desire"])}
{kv("IN LOVE AND PARTNERSHIP", N[su]["love"])}
{kv("IN WORK AND WEALTH", N[su]["work"])}
{kv("IN LIFE AND VISION", N[su]["vision"])}
{kv("WHAT YOU FALL PRONE TO", "")}{dia(prone)}
{kv("WHAT YOU WILL NOT SETTLE FOR", "")}{dia(notsettle)}
<div class="note">None of this is a flaw to fix. These are the shadows of real strengths, and naming them early is cheaper than meeting them late.</div>""", 5))

    # 6 welcome / avoid
    pages.append(sheet(f"""{head("IV", "Who to Welcome, Who to Avoid", "In partnership, in work and in your circle")}
<div class="body"><p>Your patterns make some people an easy fit and others an expensive one. These are archetypes, not verdicts on people. Use them as a question: what does this relationship ask me to carry?</p></div>
{kv("WELCOME", "")}{dia(N[su]["welcome"])}
{kv("AVOID", "")}{dia(N[su]["avoid"])}
{kv("ENVIRONMENTS TO AVOID", "Rooms that reward performance over substance. Plans with no end date and no owner. Financial commitments made with people you have not checked out. Any setting where you are the only one doing the carrying.")}
{kv("A WORKING RULE", "Before you say yes to someone’s problem, ask three things: is it mine, is it urgent, and will they still need me to solve it next month? If the answer to the last question is yes, you are being recruited, not asked.")}""", 6))

    # 7 polarities
    pols = ""
    for i, t in enumerate(c["pol_themes"], 1):
        title, drive, anchor, rule_ = N[t]["polarity"]
        pols += (f'<div class="pol"><h4>{i}. {title}</h4><div class="c2"><div><div class="k">DRIVE</div><p>{drive}</p></div>'
                 f'<div><div class="k">ANCHOR</div><p>{anchor}</p></div></div><div class="wr">Working rule: {rule_}</div></div>')
    pages.append(sheet(f"""{head("V", "Your Five Polarities", "Two truths you can hold at once")}
<div class="body"><p>A polarity is a pair of opposite tendencies that both serve you. The Drive is the side you reach for naturally. The Anchor is the side that keeps the Drive from costing you. Neither is wrong. Problems start when one side runs everything.</p></div>{pols}""", 7))

    # 8 blueprint
    def lean_of(x):
        return "black" if x in BLACK_LEAN else "gold" if x in GOLD_LEAN else "neutral"
    others = loud[1:]
    opp = next((x for x in others if lean_of(x) not in ("neutral", lean_of(loud[0])) and lean_of(loud[0]) != "neutral"), None)
    if opp is None:
        opp = next((x for x in others if lean_of(x) == "neutral"), others[0] if others else loud[0])
    s1 = f"The loudest theme in your pattern is {THEME[loud[0]]}" + (f", with {THEME[loud[1]]} close behind." if len(loud) > 1 else ".")
    rest = loud[2:]
    s2 = (f" Beneath {'them' if len(loud) > 2 else 'it'}, {join_words([THEME[x] for x in rest])} act{'s' if len(rest) == 1 else ''} as {'a counterweight' if len(rest) == 1 else 'counterweights'}." if rest else "")
    s3 = f" One possible reading is that your blueprint pairs the pull of {THEME[loud[0]]} with the balancing pull of {THEME[opp]}: you may do best in work and company that allow both."
    tries = "".join(f"<li>{N[t]['experiment']}</li>" for t in loud[:3])
    build_on = join_words([N[t]["trait"][0].rstrip(".").lower() for t in uniq[:3]])
    watch = join_words([N[t]["prone"][0].rstrip(".").lower() for t in uniq[:3]])
    pages.append(sheet(f"""{head("VI", "Your Blueprint", "The pattern your Seal makes")}
<div class="body"><p>A blueprint is a starting plan, not a ruling. This page puts the pieces of your Seal side by side and reads the pattern they make.</p></div>
{kv("THE SHAPE OF YOUR PATTERN", s1 + s2 + s3)}
{kv("BUILD ON", f"Build on {build_on}.")}
{kv("WATCH FOR", f"Watch for {watch}.")}
{kv("THREE THINGS TO TRY", "")}<ul class="dia">{tries}</ul><div class="body"><p>Keep what helps. Adapt or drop what does not.</p></div>
{kv("A QUESTION TO SIT WITH", N[uniq[0]]["question"])}""", 8))

    # 9 seasons
    rows = ""
    for i, r in enumerate(tl):
        sname, smode, sask = SEASONS[r["house"]]
        chip = f'<span class="chip2 {"black" if smode == "BLACK" else ""}">{smode}</span>'
        a = abbr(r["window_start"]) if r["window_start"] else "Earlier"
        b = abbr(r["window_end"]) if r["window_end"] else "Later"
        tag = "YOU ARE HERE" if i == 0 else ("YOUR SUMMIT SEASON" if r["is_summit"] else "AHEAD")
        rows += (f'<tr class="{"now" if i == 0 else ""}"><td class="k">{sname}<br><span style="font-size:6.6pt;letter-spacing:.14em;color:var(--gold)">{tag}</span></td>'
                 f'<td style="white-space:nowrap">{a} to<br>{b}</td><td>{chip}</td><td>{sask}</td></tr>')
    nname = SEASONS[tl[1]["house"]][0] if len(tl) > 1 else None
    phase = {12: "early, preparing", 1: "early, preparing", 2: "early, preparing", 3: "early, preparing", 4: "private-building", 5: "private-building", 6: "private-building",
             7: "public", 8: "public", 9: "public"}.get(cur["house"])
    phase_s = {"early, preparing": "You are in the early, preparing part of a long cycle.", "private-building": "You are in the private-building part of your cycle.", "public": "You are in the public part of your cycle."}.get(phase, "")
    if cur["house"] == 10:
        stand = f"You are in your Summit Season now. It runs until roughly {myiso(cur['window_end'])}."
    elif cur["house"] == 11:
        stand = (f"You are in the closing part of a long cycle, where the focus is on your people and your network. Your {cname} runs until {fiso(cur['window_end'])}, and the {nname} follows it. "
                 f"Your next Summit Season begins around {myiso(summit['window_start'])}, about {sat['years_to_summit_start']:g} years from now.")
    else:
        stand = (f"{phase_s} Your {cname} runs until {fiso(cur['window_end'])}, and the {nname} follows it. Each season after that builds toward your Summit Season, which begins around "
                 f"{myiso(summit['window_start'])}, about {sat['years_to_summit_start']:g} years from now, and lasts until roughly {myiso(summit['window_end'])}.")
    caveat = ((f"Because your birth time was not known, these dates use sunrise at {place} as a stand-in. If you learn your real birth time, tell us: the dates can shift, sometimes by a year or more, and we will refine them.")
              if sunrise else "These dates are calculated from your confirmed birth time and birthplace. They are a reflective planning aid, not a promise.")
    pages.append(sheet(f"""{head("VII", "Your Seasons", "How your life moves in two-to-three-year chapters")}
<div class="body"><p>Your life moves in seasons, each lasting roughly two to three years. Each asks for something different and none lasts. The dates are estimates. Treat the edges as windows rather than lines, and expect a few months of overlap as one season hands over to the next.</p></div>
<div class="tight"><table class="t"><tr><th>SEASON</th><th>WINDOW</th><th>MODE</th><th>WHAT IT ASKS</th></tr>{rows}</table></div>
{kv("WHERE YOU STAND", stand)}<div class="note">{caveat}</div>""", P["seasons"]))

    # 10 season detail
    a0 = abbr(cur["window_start"]) if cur["window_start"] else "Earlier"
    b0 = abbr(cur["window_end"]) if cur["window_end"] else "Later"
    prep = ""
    if len(tl) > 1:
        fi = SEASON_NOW[tl[1]["house"]][0]
        prep = kv("PREPARE FOR WHAT COMES NEXT", f"In the last six months of this season, take the first step of the {nname}: {low(fi[0].rstrip('.'))}. {fi[1]}")
    done = SEASON_DONE[cur["house"]]
    pages.append(sheet(f"""{head("VII", f"Your {cname} in Detail", f"{a0} to {b0}")}
{kv("WHAT THIS SEASON IS FOR", cask)}{kv("DO", "")}{dia(SEASON_NOW[cur["house"]])}
{kv("DON’T", "")}<ul class="dia dont">{"".join(f"<li>{x}</li>" for x in SEASON_DONT[cur["house"]])}</ul>
{kv("YOU WILL KNOW THIS SEASON IS DONE WHEN", done[0].upper() + done[1:])}{prep}""", P["detail"], roomy=True))

    # 11 money seasons
    asks = {1: "Invest in your workspace, tools and private base.", 2: "First earnings from your creative work and products.",
            3: "Build recurring income and systems that run without you.",
            4: "Grow net worth through partnerships, shared ventures and carefully chosen assets.",
            5: "Collect the rewards: legacy income, network gains and compounding reach."}
    fin = ctx["financial_phases"]
    fin_rows = ""
    for p in sorted(fin, key=lambda p: (p["window_start"] is None, p["window_start"] or "")):
        cls = {"completed": "done", "active": "now", "upcoming": ""}[p["status"]]
        tag = {"completed": "COMPLETED", "active": "YOU ARE HERE", "upcoming": "AHEAD"}[p["status"]]
        fin_rows += (f'<tr class="{cls}"><td class="k">{p["phase"]}. {MONEY_PHASE_NAMES[p["phase"]]}<br><span style="font-size:6.6pt;letter-spacing:.14em;color:var(--gold)">{tag}</span></td>'
                     f'<td style="white-space:nowrap">{abbr(p["window_start"])} to<br>{abbr(p["window_end"])}</td><td>{asks[p["phase"]]}</td></tr>')
    p4, p5 = fin[3], fin[4]
    all_ahead = all(p["status"] == "upcoming" for p in fin)
    intro = "Money moves through five seasons in your life. They match the seasons in Part VII but answer a narrower question: what kind of financial move suits this stretch of time." + (" All five of yours still lie ahead, which is why the openings that follow matter more for the next few years." if all_ahead else "")
    bridge = (f'<div class="note">The stretch between {myiso(p4["window_end"])} and {myiso(p5["window_start"])} is a bridge. Widen your reach first, and expect the harvest after it.</div>'
              if p4["window_end"] and p5["window_start"] and p4["window_end"] < p5["window_start"] else "")
    pages.append(sheet(f"""{head("VIII", "Your Money Seasons", "Where effort tends to pay, and when")}
<div class="body"><p>{intro}</p></div>
<table class="t"><tr><th>MONEY SEASON</th><th>WINDOW</th><th>WHAT IT SUITS</th></tr>{fin_rows}</table>{bridge}
<div class="note">This is planning information for reflection, not financial advice. Check major decisions with a qualified professional. {"These windows also rest on the stand-in birth time." if sunrise else "These windows are calculated from your confirmed birth time."}</div>
<div class="note">Your openings, window by window, with exactly what to do in each, start on the next page.</div>""", P["money"]))

    # 12-13 openings
    jup = ctx["jupiter_cycle"]
    ch = jup["next_house_changes"][:5]
    bounds = [("Now", ch[0]["date"], jup["current_house"])] + [(ch[i]["date"], ch[i + 1]["date"], ch[i]["house"]) for i in range(len(ch) - 1)]

    def oc(i, a, b, h):
        g = OPENING_GUIDE[h]
        st = "Now" if a == "Now" else myiso(a)
        return (f'<div class="oc{" cur" if i == 0 else ""}"><div class="ow">{st.upper()} TO {myiso(b).upper()}</div><div class="ot">Opportunity gathers around {g["area"]}</div>'
                f'<div class="cols2"><div><div class="ml2">HOW YOU WILL RECOGNISE IT</div><p>{g["signal"]}</p><div class="ml2">YOUR FIRST MOVE, WITHIN 30 DAYS</div><p>{g["first"]}</p></div>'
                f'<div><div class="ml2">DO</div><ul class="do">{li(g["do"])}</ul><div class="ml2">DON’T</div><ul class="dont">{li(g["dont"])}</ul></div></div></div>')
    ocs = [oc(i, a, b, h) for i, (a, b, h) in enumerate(bounds)]
    pages.append(sheet(f"""{head("IX", "Your Openings", "When opportunity gathers, and exactly what to do with it")}
<div class="body"><p>Roughly once a year, opportunity tends to gather around a different part of your life. These are the stretches when effort finds more support. They are not guarantees, and they reward people who are already prepared. Each window tells you how you will recognise it, what to do, what not to do and your first move.</p></div>{"".join(ocs[:3])}""", P["openings"]))
    pages.append(sheet(f"""{head("IX", "Your Openings", "Continued")}{"".join(ocs[3:])}
<div class="note">Opportunity windows are timing estimates for reflection, not promises. {"They rest on the stand-in birth time, so they can shift if your real birth time is different." if sunrise else "They are calculated from your confirmed birth time and place."}</div>""", P["openings"] + 1))

    # 14 daily rules
    pages.append(sheet(f"""{head("X", "Your Daily Rules", "Exact definitions, so nothing is left to guess")}
<div class="body"><p>Every instruction in this Seal uses the words below in exactly this sense. Read this page once, fill in the blanks, and keep it where you will see it.</p></div>
<table class="t rtable"><tr><th>KIND OF MONTH</th><th>IT IS FOR</th><th>THE ONE RULE</th></tr>
<tr><td class="k">PUSH</td><td>Output and asking</td><td>Make something visible and ask for something specific.</td></tr>
<tr><td class="k">BUILD</td><td>Groundwork</td><td>Work on your one project in protected blocks. Announce nothing.</td></tr>
<tr><td class="k">STEADY</td><td>Upkeep and people</td><td>Keep what you have. Say yes only to your first-priority people.</td></tr>
<tr><td class="k">REST</td><td>Recovery and release</td><td>Sleep, review and close loose ends. Start nothing new.</td></tr></table>
{kv("WHO “YOUR PEOPLE” MEANS", "")}
<ul class="dia"><li><b>First-priority people.</b> Anyone who depends on you (a child, a parent, someone you support) and your closest partner, if you have one.</li>
<li><b>Your three.</b> The three people you would call first in an emergency. Write their names here:</li></ul>
<div class="cols2" style="margin:0 0 1mm"><div class="wl"><span>1</span></div><div class="wl"><span>2</span></div></div><div class="cols2"><div class="wl"><span>3</span></div><div></div></div>
<ul class="dia" style="margin-top:1.5mm"><li><b>Everyone else.</b> They get a reply, not extra time.</li></ul>
<div class="body"><p style="margin-top:1mm">When a month says people come first, it means your first-priority people and your three. Nobody else.</p></div>
{kv("HOW TO CHOOSE YOUR ONE PROJECT", "")}
<div class="body"><p>List everything you have started and not finished. Then ask three questions, in this order:</p></div>
<ol class="q"><li><b>Which of these has a person waiting on it, or a hard deadline?</b></li><li><b>Of those, which is closest to finished?</b></li><li><b>If it is still a tie, which earns or builds the most for you?</b></li></ol>
<div class="body"><p style="margin-top:1.4mm">The winner is your one project. Everything else goes on your Parked list, each with a date when you will look at it again. You may keep a second project active only if it takes less than a quarter of your working time.</p></div>
<div class="cols2" style="margin-top:1.4mm"><div><div class="ml2">YOUR ONE PROJECT</div><div class="wl"></div></div><div><div class="ml2">PARKED, AND WHEN TO LOOK AGAIN</div><div class="wl"></div><div class="wl"></div></div></div>
{kv("YOUR 60-SECOND DAILY CHECK", "")}
<ol class="q"><li><b>What kind of month is it?</b></li><li><b>What is the one action today from this month’s DO list?</b></li><li><b>Is there anything on this month’s DON’T list that I am about to do?</b></li></ol>
{kv("YOUR 5-MINUTE WEEKLY CHECK, EVERY SUNDAY", "Which DO items did I do? Which DON’T items did I break? What is next week’s single priority?")}""", P["rules"]))

    # 15 twelve months overview
    FOCUS = {1: "Start one thing. First step within 3 days.", 2: "Ask your key person what they need. Reply to everyone you owe.", 3: "Publish one finished piece. Send it to five people.",
             4: "Two protected work blocks a week on your one project.", 5: "Plan seven days at a time. No new long commitments.", 6: "Contact your first-priority people. Close two small things.",
             7: "Fixed sleep times. Write your three-month review.", 8: "Make one direct ask with a figure. Charge full price.", 9: "End three things. Send one closing message."}
    cells = ""
    for r in rhythm:
        chip = f'<span class="chip2 {"black" if r["mode"] in ("REST", "STEADY") else ""}">{r["mode"]}</span>'
        cells += f'<div class="m {r["mode"]}"><div class="md">{calendar.month_name[r["month"]].upper()} {r["year"]}</div><div class="mn">{r["label"]}</div>{chip}<div class="ml">{FOCUS[r["value"]]}</div></div>'
    cnt = {m: sum(1 for r in rhythm if r["mode"] == m) for m in ("PUSH", "REST", "BUILD", "STEADY")}
    W = {0: "no", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
    shape = f"{W[cnt['PUSH']].capitalize()} push {'month' if cnt['PUSH'] == 1 else 'months'}, {W[cnt['REST']]} rest {'month' if cnt['REST'] == 1 else 'months'}, {W[cnt['BUILD']]} build {'month' if cnt['BUILD'] == 1 else 'months'} and {W[cnt['STEADY']]} steady {'month' if cnt['STEADY'] == 1 else 'months'}."
    pages.append(sheet(f"""{head("XI", "Your Next Twelve Months", "When to push, when to build, when to rest")}
<div class="body"><p>Each month has its own pull. A push month rewards boldness. A build month rewards focus. A steady month rewards patience. A rest month rewards stepping back, and pays you for it later. The exact DO and DON’T lists for every month start on page {P["monthly"]}.</p></div>
<div class="mg">{cells}</div>
<div class="legend"><span class="chip2">PUSH</span> claim, launch, ask <span class="chip2">BUILD</span> deep work <span class="chip2 black">STEADY</span> cooperate, adapt, tend <span class="chip2 black">REST</span> recover, review, release</div>
{kv("THE SHAPE OF YOUR YEAR", shape)}
{kv("A RHYTHM RULE", "Protect the rest month that follows every push month. The people who burn out are rarely the ones who push too hard. They are the ones who skip the rest that makes the next push possible.")}
{kv("HOW TO TEST THIS", "Pick one push month and one rest month and follow them honestly. Notice what you get done, how you feel and what you regret. If the pattern fits, plan around it. If it does not, tell us and the guidance can be adjusted.")}""", P["twelve"]))

    # 16-18 month by month
    def month_card(r):
        g = MONTH_GUIDE[r["value"]]
        mode = r["mode"]
        chip = f'<span class="chip2 {"black" if mode in ("REST", "STEADY") else ""}">{mode}</span>'
        done_ = g["done"].replace("page X", "page " + str(P["rules"]))
        return (f'<div class="mc {mode}"><div class="mh"><span class="mm">{calendar.month_name[r["month"]].upper()} {r["year"]}</span>{chip}</div><div class="mt">{g["label"]}</div>'
                f'<div class="ml2">DO</div><ul class="do">{li(g["do"])}</ul><div class="ml2">DON’T</div><ul class="dont">{li(g["dont"])}</ul>'
                f'<div class="ml2">DONE WHEN</div><p>{done_}</p><div class="ml2">FOR YOU</div><p>{MONTH_FOR_YOU[mode][lean]}</p></div>')
    cards = [month_card(r) for r in rhythm]
    for k in range(3):
        a_, b_ = rhythm[k * 4], rhythm[k * 4 + 3]
        sub = f"{calendar.month_name[a_['month']]} {a_['year']} to {calendar.month_name[b_['month']]} {b_['year']}"
        pages.append(sheet(f"""{head("XII", "Month by Month", sub)}<div class="mgrid">{"".join(cards[k * 4:(k + 1) * 4])}</div>""", P["monthly"] + k))

    # 19 checklist
    aff = f"{N[su]['aff_core'].rstrip('. ')}. Rooted in the quiet of Black and crowned in the clarity of Gold, {N[uniq[0]]['aff_move'].rstrip('. ')}."
    aff = aff[0].upper() + aff[1:]
    pages.append(sheet(f"""{head("XIII", "Your Master Checklist", "And the line to carry")}
<div class="two"><div class="card"><div class="tag">WHEN YOU CHOOSE BLACK</div><p>Lock in your focus. Close the doors you do not need open. Protect your capital. Say no without explaining. Rest without guilt. Finish the groundwork before you announce anything.</p></div>
<div class="card gold"><div class="tag">WHEN YOU CHOOSE GOLD</div><p>Step into the room. Name your price. Show the finished work. Ask for the deal. Collect what you have earned, and let people see it.</p></div></div>
{kv("BEFORE ANY BIG DECISION, ASK", "")}
{dia([("Which mode am I in?", "Black decisions can wait. Gold decisions should not."), ("Is this mine or shared?", "Decide alone about what is yours and consult on what is shared."),
      ("What does “enough” look like?", "Define it before you begin, not after you are tired."), ("Who am I carrying?", "If the answer is “everyone”, something needs to be handed back.")])}
<div class="aff"><div class="al">THE SOUL AFFIRMATION</div><p>{aff}</p></div>
<div class="fine">A reflective sentence, built from what you want most beneath the surface. It is not a prediction.</div>
<div class="close" style="margin-top:auto"><div class="fine">Personal Code · personalcode.org<br>This Seal is a reflective document drawn from your name, birth date{", birth time" if not sunrise else ""} and birth place. It is not a prediction, a diagnosis, or financial, legal or medical advice.</div></div>""", P["checklist"], roomy=True))
    return pages, ctx, c


async def render(pages, out_pdf, name):
    from playwright.async_api import async_playwright
    html = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>' + "".join(pages) + "</body></html>"
    f = HERE / "_seal.html"
    f.write_text(html, encoding="utf-8")
    visible = re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>|<svg.*?</svg>", " ", html, flags=re.S))
    found = find_banned(visible, tuple(name.split()))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto(f"file://{f}")
        await pg.evaluate("document.fonts.ready")
        over = await pg.evaluate("[...document.querySelectorAll('.pg')].map((e,i)=>[i+1,e.scrollHeight-e.clientHeight]).filter(x=>x[1]>0)")
        await pg.pdf(path=str(out_pdf), format="A4", print_background=True, prefer_css_page_size=True)
        await b.close()
    return found, over


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/outputs/seals")
    out.mkdir(parents=True, exist_ok=True)
    CLIENT = dict(name="Winnie Mbithe", birth=date(1997, 9, 23), place="Buruburu, Nairobi", lat=-1.285, lon=36.88, tz="Africa/Nairobi",
                  time=None, prepared=date(2026, 12, 11), start_year=2026, start_month=12)
    pages, ctx, comp = build_client(CLIENT)
    pdf = out / f"Black-Gold-Seal_{CLIENT['name'].replace(' ', '-')}.pdf"
    found, over = asyncio.run(render(pages, pdf, CLIENT["name"]))
    json.dump(ctx, open(HERE / "_ctx.json", "w"))
    print("banned terms:", found or "none", "| overflow:", over or "none", "| pages:", len(pages), "|", pdf)
