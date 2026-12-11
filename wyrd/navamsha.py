"""Walking the Navamsha: the paid reading's practical guide to how the D9 unfolds beside the Rashi, in
the order to walk it, and how to walk the Dharma Design that is cast from it. It follows the thread
from Rashi to Dharma (wyrd/vargas.py) and comes before the Dharma Gates (wyrd/dharma.py).

  the root        the rising lord in the Navamsha: how you yourself mature
  the frame       the Navamsha's own rising and its lord
  the soul        the karakamsa, who travels with it in the Navamsha, and the twelfth from it
  the anchors     vargottama planets, and planets in a pushkara (nourishing) navamsha
  pays late       planets that climb the ladder of dignity from birth chart to Navamsha
  asks for work   planets that step down it
  three rooms     the 7th, 9th and 10th houses of the Navamsha
  the design      Birth Design and Dharma Design as two ways of walking: type, authority, centres
  the time        every period read by its lord's Navamsha, and the period running now

Without a birth time the Navamsha's houses are counted from the Sun's Navamsha sign, as the solar houses are.
The words are in lib/navamsha.json (a draft for The Völva to edit)."""
import json, math, os, re

from . import engine as E, vargas as VG, bodygraph as BG, rave as RV, reading_more as MORE

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(HERE, "lib", "navamsha.json"), encoding="utf-8"))
_C = json.load(open(os.path.join(HERE, "lib", "corpus.json"), encoding="utf-8"))
REG = _C["REGISTER"]
DO = json.load(open(os.path.join(HERE, "lib", "dharma.json"), encoding="utf-8"))["GATES"]
SIGNS, LORD, GLYPH, BODIES = E.SIGNS, VG.LORD, VG.GLYPH, VG.BODIES
fill, ordinal = VG.fill, VG.ordinal
S = W["STEPS"]
LONG_LIFE = 90

# the pushkara navamshas: fire signs' 7th and 9th (Libra, Sagittarius), earth's 3rd and 5th (Pisces, Taurus),
# air's 6th and 8th (Pisces, Taurus), water's 1st and 3rd (Cancer, Virgo). Keyed by the Rashi sign's element.
PUSHKARA = {0: {6, 8}, 1: {11, 1}, 2: {11, 1}, 3: {3, 5}}


def pushkara(lon):
    return VG.sign(lon, 9) in PUSHKARA[VG.sign(lon, 1) % 4]


def move(b, C):
    """How a planet goes from birth chart to Navamsha: rises, falls, holds (same sign), level, or node (no dignity)."""
    s1, s9 = VG.sign(C["sid"][b], 1), VG.sign(C["sid"][b], 9)
    if s1 == s9: return "holds"
    if b not in VG.EXALT: return "node"
    r1, r9 = VG.RANK[VG.dignity_in(b, s1, C)], VG.RANK[VG.dignity_in(b, s9, C)]
    return "rises" if r9 > r1 else "falls" if r9 < r1 else "level"


def standing(b, s, C):
    d = VG.dignity_in(b, s, C)
    if not d: return "a shadow planet, read by sign"
    return fill(VG.W["STANDING"].get(d, d), lord=("the " if LORD[s] in ("Sun", "Moon") else "") + LORD[s])


def step(k, n, body, how=None):
    s = S[k]
    how = s["how"] if how is None and isinstance(s["how"], str) else how or ""
    return f"""<div class="rd-step"><div class="rd-sn">Step {n}</div><div><h4>{s["h"]}</h4>
      <p class="rd-kenning">{s["what"]}</p>{body}<p class="rd-how">{how}</p></div></div>"""


def body(C, dasha, asks=None):
    sid = C["sid"]
    unknown = bool(C.get("unknownTime"))
    a1 = VG.sign(C["ascS"], 1)
    a9 = VG.sign(C["ascS"], 9)                       # with no birth time ascS is the Sun, so this is the Sun's navamsha
    s9 = {b: VG.sign(sid[b], 9) for b in BODIES}
    s1 = {b: VG.sign(sid[b], 1) for b in BODIES}
    h9 = lambda s: (s - a9) % 12 + 1                  # a Navamsha house, from the Navamsha's rising
    h1 = lambda s: (s - a1) % 12 + 1
    life9 = lambda h: W["HOUSE9"][h - 1]
    lab = lambda bs: ", ".join(f"{GLYPH[b]} {b}" for b in bs)
    out = [f"<p>{p}</p>" for p in W["INTRO"]]
    if unknown: out.append(f'<p class="rd-note">{W["UNKNOWN"]}</p>')
    out.append(pattern_map(C, dasha))
    out.append(ripening(C))
    out.append(dashavarga(C))
    out.append(f'<h3 class="rd-tier">{W["WALK_H"]}</h3><p>{W["WALK_INTRO"]}</p>')
    n = 0

    # 1 · the root: the rising lord
    lord = LORD[a1]; mv = move(lord, C); hh = h9(s9[lord])
    n += 1
    seat = fill(S["root"]["seat_unknown" if unknown else "seat"], asc=SIGNS[a1])
    out.append(step("root", n, "<p>" + fill(S["root"]["text"], seat=seat, glyph=GLYPH[lord], lord=lord, s1=SIGNS[s1[lord]],
                                            p1=standing(lord, s1[lord], C), s9=SIGNS[s9[lord]], p9=standing(lord, s9[lord], C),
                                            h9=ordinal(hh), life9=life9(hh), move=W["MOVE"][mv]) + "</p>",
                    fill(S["root"]["how"], h9=ordinal(hh), life9short=W["HOUSE9_SHORT"][hh - 1])))

    # 2 · the frame: the Navamsha's own rising (not knowable without a birth time)
    if not unknown:
        l9 = LORD[a9]
        txt = fill(S["frame"]["text"], sign=SIGNS[a9], frame="Everything in you grows toward " + re.sub(r"^it grows into ", "", VG.W["FRUIT"][a9]),
                   glyph=GLYPH[l9], lord=l9, h9=ordinal(h9(s9[l9])), life9=life9(h9(s9[l9])), h1=ordinal(h1(s1[l9])),
                   life1=VG.HOUSE_LIFE[h1(s1[l9]) - 1])
        n += 1
        out.append(step("frame", n, f"<p>{txt}</p>" + (f'<p>{S["frame"]["same"]}</p>' if a1 == a9 else ""),
                        fill(S["frame"]["how"], sign=SIGNS[a9])))

    # 3 · the soul's direction
    ak = C["karaka"]["Atmakaraka"]; ks = VG.sign(sid[ak], 9); k12 = (ks + 11) % 12
    withk = [b for b in BODIES if b != ak and s9[b] == ks]
    in12 = [b for b in BODIES if s9[b] == k12]
    n += 1
    out.append(step("soul", n, "<p>" + fill(S["soul"]["text"], glyph=GLYPH.get(ak, ""), planet=ak, sign=SIGNS[ks],
                                            **{"with": fill(S["soul"]["with"], list=lab(withk)) if withk else S["soul"]["alone"]},
                                            sign12=SIGNS[k12], release=W["RELEASE"][k12])
               + (" " + fill(S["soul"]["with12"], list=lab(in12)) if in12 else "") + "</p>",
                    fill(S["soul"]["how"], sign=SIGNS[ks], sign12=SIGNS[k12])))

    # 4 · the anchors: vargottama and pushkara
    vargo = [b for b in BODIES if s1[b] == s9[b]]
    push = [b for b in BODIES if pushkara(sid[b])]
    parts = ([f'<p>{fill(S["anchors"]["vargo"], list=", ".join(f"{GLYPH[b]} {b} in {SIGNS[s1[b]]}" for b in vargo))}</p>'] if vargo else []) + \
            ([f'<p>{fill(S["anchors"]["pushkara"], list=", ".join(f"{GLYPH[b]} {b} ({SIGNS[s1[b]]} → {SIGNS[s9[b]]})" for b in push))}</p>'] if push else [])
    n += 1
    out.append(step("anchors", n, "".join(parts) or f'<p>{S["anchors"]["none"]}</p>'))

    # 5 and 6 · what pays late, what asks for work
    years = {}
    for m in dasha["maha"]: years.setdefault(m["lord"], f'{MORE.E_year(m["from"])}–{MORE.E_year(m["to"])}')
    def ladder(b):
        return (f'{GLYPH[b]} {b}, {SIGNS[s1[b]]} → {SIGNS[s9[b]]} ({standing(b, s1[b], C)} → {standing(b, s9[b], C)})'
                + (f'; its period runs {years[b]}' if b in years else ""))
    for key, kind in (("late", "rises"), ("work", "falls")):
        bs = [b for b in BODIES if move(b, C) == kind]
        n += 1
        out.append(step(key, n, f'<p>{"; ".join(ladder(b) for b in bs)}.</p>' if bs else f'<p>{S[key]["none"]}</p>'))

    # 7 · three areas of life
    rooms = []
    for h in (7, 9, 10):
        sg = (a9 + h - 1) % 12; lo = LORD[sg]; occ = [b for b in BODIES if s9[b] == sg]
        rooms.append("<p>" + fill(S["rooms"]["text"], h=ordinal(h), theme=S["rooms"]["theme"][str(h)], sign=SIGNS[sg], glyph=GLYPH[lo], lord=lo,
                                  hh=ordinal(h9(s9[lo])), lifehh=life9(h9(s9[lo])),
                                  occ=fill(S["rooms"]["occ"], list=lab(occ)) if occ else S["rooms"]["empty"])
                     + f' <span class="rd-how">{fill(S["rooms"]["how"][str(h)], sign=SIGNS[sg])}</span></p>')
    n += 1
    out.append(step("rooms", n, "".join(rooms)))

    # 8 · when it unfolds: every period, then the one running now
    DP = (C.get("dharma") or {}).get("personality", {})
    gname = lambda g: REG.get(str(g), {}).get("t", "")
    born = C["jd"]
    def h9text(b): return f", in the {ordinal(h9(s9[b]))} Navamsha house ({life9(h9(s9[b]))})"
    gate_of = lambda b: f'{DP[b]["gate"]}.{DP[b]["line"]} {gname(DP[b]["gate"])}' if b in DP else ""
    rows = []
    for m in dasha["maha"]:
        if (m["from"] - born) / E.YEAR > LONG_LIFE: continue        # a period that opens past a long life is left out
        b = m["lord"]; mv = move(b, C)
        rows.append(f'<tr{" class=hi" if m.get("now") else ""}><td>{GLYPH[b]} {b}</td><td>{MORE.E_year(m["from"])}–{MORE.E_year(m["to"])}</td>'
                    f'<td>{max(0, int((m["from"] - born) / E.YEAR))}–{int((m["to"] - born) / E.YEAR)}</td>'
                    f'<td>{SIGNS[s1[b]]} → {SIGNS[s9[b]]}</td><td>{W["MOVE_SHORT"][mv]}</td>'
                    f'<td>{ordinal(h9(s9[b]))}: {W["HOUSE9_SHORT"][h9(s9[b]) - 1]}</td>'
                    f'<td>{gate_of(b)}</td></tr>')
    t = S["time"]
    now = []
    cur, ca = dasha.get("cur"), dasha.get("curA")
    if cur:
        b = cur["lord"]; g = DP.get(b) or {}
        now.append("<p>" + fill(t["now"], glyph=GLYPH[b], lord=b, **{"from": MORE.E_year(cur["from"]), "to": MORE.E_year(cur["to"])},
                                matter=VG.W["PLANET"][b], s1=SIGNS[s1[b]], s9=SIGNS[s9[b]], h9text=h9text(b), move=W["MOVE"][move(b, C)],
                                gate=f'{g.get("gate", "")}.{g.get("line", "")}', gname=gname(g.get("gate")) or "its gate",
                                do=(DO.get(str(g.get("gate")), {}).get("do") or "").rstrip(".") + ".") + "</p>")
    if ca and cur and ca["lord"] != cur["lord"]:
        b = ca["lord"]
        now.append("<p>" + fill(t["sub"], glyph=GLYPH[b], lord=b, **{"from": MORE.E_year(ca["from"]), "to": MORE.E_year(ca["to"])},
                                s9=SIGNS[s9[b]], h9text=h9text(b), move=W["MOVE"][move(b, C)]) + "</p>")
    n += 1
    out.append(step("time", n, f'<div class="rd-tw"><table><tr>{"".join(f"<th>{x}</th>" for x in W["TABLE"])}</tr>{"".join(rows)}</table></div>' + "".join(now)))

    if asks is not None: asks.append(("Walking the Navamsha", W["ASK"], False))
    return "".join(out)


# ---------------- the map: Rashi → Navamsha → dharma gate → centre, drawn as a flowchart ----------------
def _x(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _cut(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def pattern_map(C, dasha):
    if not C.get("dharma"): return ""
    sid, DP = C["sid"], C["dharma"]["personality"]
    unknown = bool(C.get("unknownTime"))
    a1, a9 = VG.sign(C["ascS"], 1), VG.sign(C["ascS"], 9)
    s1 = {b: VG.sign(sid[b], 1) for b in BODIES}; s9 = {b: VG.sign(sid[b], 9) for b in BODIES}
    DB = BG.analyse(C["dharma"])
    ak = C["karaka"]["Atmakaraka"]; now = (dasha.get("cur") or {}).get("lord")
    cen = lambda b: RV.CENTRE_OF[DP[b]["gate"]]
    # rows grouped by Navamsha sign (in order of first appearance), so the lines that meet sit together
    groups = []
    for b in BODIES:
        if s9[b] not in groups: groups.append(s9[b])
    rows = sorted(BODIES, key=lambda b: (groups.index(s9[b]), BODIES.index(b)))
    cents = []
    for b in rows:
        if cen(b) not in cents: cents.append(cen(b))
    RH, TOP, NW, NH = 50, 44, 150, 38
    H = TOP + RH * len(rows) + 8
    X = [6, 206, 406, 604]
    y_of = {b: TOP + RH * i for i, b in enumerate(rows)}
    gy = {g: sum(y_of[b] for b in rows if s9[b] == g) / sum(1 for b in rows if s9[b] == g) for g in groups}
    span = RH * len(rows) / max(1, len(cents))
    cy = {k: TOP + span * i + (span - RH) / 2 for i, k in enumerate(cents)}
    o = [f'<text x="{X[i] + NW / 2}" y="18" class="pm-col">{_x(t)}</text>' for i, t in enumerate(W["MAP_COLS"])]
    edge = lambda x0, y0, x1, y1, cls: (f'<path d="M{x0},{y0} C{(x0 + x1) / 2},{y0} {(x0 + x1) / 2},{y1} {x1},{y1}" class="pm-e {cls}"/>')
    def node(x, y, l1, l2, cls=""):
        return (f'<g class="pm-n {cls}"><rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="8"/>'
                f'<text x="{x + NW / 2}" y="{y + 16}" class="pm-t1">{_x(l1)}</text><text x="{x + NW / 2}" y="{y + 30}" class="pm-t2">{_x(l2)}</text></g>')
    E_, N_ = [], []
    for b in rows:
        y, mv, g = y_of[b], move(b, C), DP[b]
        mid = NH / 2
        E_.append(edge(X[0] + NW, y + mid, X[1], gy[s9[b]] + mid, mv))
        E_.append(edge(X[1] + NW, gy[s9[b]] + mid, X[2], y + mid, mv))
        E_.append(edge(X[2] + NW, y + mid, X[3], cy[cen(b)] + mid, mv))
        house = "" if unknown else f" · {ordinal((s1[b] - a1) % 12 + 1)} house"
        cls = " ".join(c for c in ("soul" if b == ak else "", "now" if b == now else "") if c)
        N_.append(node(X[0], y, f"{GLYPH[b]} {b} · {SIGNS[s1[b]]}", _cut((VG.dignity_in(b, s1[b], C) or "shadow planet").replace("'s sign", "'s") + house, 28), cls))
        N_.append(node(X[2], y, f"Gate {g['gate']}.{g['line']}", _cut(REG.get(str(g["gate"]), {}).get("t", ""), 24), cls))
    for s in groups:
        who = [b for b in rows if s9[b] == s]
        sub = (f"{ordinal((s - a9) % 12 + 1)} Navamsha house · " if not unknown else "") + " ".join(GLYPH[b] for b in who)
        N_.append(node(X[1], gy[s], SIGNS[s], sub, "multi" if len(who) > 1 else ""))
    for k in cents:
        d = k in DB["defined"]
        N_.append(node(X[3], cy[k], RV.CENTRES[k][0], "defined in the dharma" if d else "open in the dharma", "def" if d else "open"))
    key = "".join(f'<span><i class="pm-k {k}"></i>{_x(v)}</span>' for k, v in W["MAP_KEY"].items())
    svg = (f'<svg class="pm" viewBox="0 0 760 {H:.0f}" role="img" aria-label="Map: each planet from Rashi sign to Navamsha sign to dharma gate to centre">'
           + "".join(o) + "".join(E_) + "".join(N_) + "</svg>")

    # the patterns, said in words
    pats = []
    for s in groups:
        who = [b for b in rows if s9[b] == s]
        if len(who) > 1: pats.append(fill(W["PAT_CLUSTER"], sign=SIGNS[s], list=", ".join(f"{GLYPH[b]} {b}" for b in who),
                                       how=MORE.once(("nav-cluster",), W["PAT_CLUSTER_HOW"], W["PAT_CLUSTER_AGAIN"])))
    if not pats: pats.append(W["PAT_NONE"])
    for k in cents:
        who = [b for b in rows if cen(b) == k]
        if len(who) > 1:
            pats.append(fill(W["PAT_CENTRE"], centre=RV.CENTRES[k][0], list=", ".join(f"{GLYPH[b]} {b}" for b in who),
                             state=W["PAT_CENTRE_DEF"] if k in DB["defined"] else W["PAT_CENTRE_OPEN"]))
    by_gate = {}
    for b in rows: by_gate.setdefault(DP[b]["gate"], []).append(b)
    for g, who in by_gate.items():
        if len(who) > 1: pats.append(fill(W["PAT_GATE"], list=" and ".join(f"{GLYPH[b]} {b}" for b in who), gate=g))
    line = lambda key, b: fill(W[key], glyph=GLYPH[b], planet=b, lord=b, s1=SIGNS[s1[b]], s9=SIGNS[s9[b]], gate=f'{DP[b]["gate"]}.{DP[b]["line"]}', centre=RV.CENTRES[cen(b)][0])
    if ak in BODIES: pats.insert(0, line("PAT_SOUL", ak))
    if now in BODIES: pats.insert(1, line("PAT_NOW", now))
    return (f'<h3 class="rd-tier">{W["MAP_H"]}</h3><p>{W["MAP_INTRO"]}</p><div class="pm-wrap">{svg}</div><p class="pm-key">{key}</p>'
            f'<h4>{W["PATTERNS_H"]}</h4><ul class="pm-pats">' + "".join(f"<li>{p}</li>" for p in pats) + "</ul>")


# ---------------- strength across the ten divisions (dashavarga) ----------------
DASHA_VARGA = [1, 2, 3, 7, 9, 10, 12, 16, 30, 60]


def dashavarga(C):
    sid = C["sid"]
    head = "".join(f"<th>D{n}</th>" for n in DASHA_VARGA)
    rows, keys = [], []
    for b in BODIES:
        s1 = VG.sign(sid[b], 1); good = 0; cells = []
        for n in DASHA_VARGA:
            s = VG.sign(sid[b], n); d = VG.dignity_in(b, s, C)
            mark = "★" if d in ("exalted", "own sign") else "▽" if d == "debilitated" else "·" if n > 1 and s == s1 else ""
            good += d in ("exalted", "own sign")
            cells.append(f'<td class="dv{" good" if mark == "★" else " low" if mark == "▽" else ""}" title="{SIGNS[s]}{", " + d if d else ""}">{E.SIGNS[s][:3]} {mark}</td>')
        name = W["VARGA_NAMES"].get(str(good), "")
        if good >= 2: keys.append((good, b, name))
        rows.append(f'<tr><td>{GLYPH[b]} {b}</td>{"".join(cells)}<td>{good if b in VG.EXALT else "–"}{" · " + name if name else ""}</td></tr>')
    keys.sort(key=lambda k: -k[0])
    say = fill(W["VARGA_KEY"], list=", ".join(f"{GLYPH[b]} {b} ({name}, {g} of ten)" for g, b, name in keys)) if keys else W["VARGA_NONE"]
    return (f'<h3 class="rd-tier">{W["VARGA_H"]}</h3><p>{W["VARGA_INTRO"]}</p>'
            f'<div class="rd-tw"><table class="dv-t"><tr><th></th>{head}<th>Count</th></tr>{"".join(rows)}</table></div>'
            f'<p>{say}</p><p class="rd-note">{W["VARGA_NOTE"]}</p>')


# ---------------- how each planet ripens, and the ladder of dignity (the words are vargas.json's) ----------------
def ripening(C):
    sid, V = C["sid"], VG.W
    rows = []
    for b in BODIES:
        s1, s9 = VG.sign(sid[b], 1), VG.sign(sid[b], 9)
        fruit = (f"stays in {SIGNS[s9]} and deepens into " if s1 == s9 else f"matures in {SIGNS[s9]}, into ") + re.sub(r"^it grows into ", "", V["FRUIT"][s9])
        rows.append("<li>" + fill(V["RIPEN"], glyph=GLYPH[b], planet=b, matter=V["PLANET"][b], s1=SIGNS[s1], fruit=fruit) + "</li>")
    eg = next((b for b in BODIES if move(b, C) == "falls" and VG.dignity_in(b, VG.sign(sid[b], 9), C) != "debilitated"), None)
    ladder = f'<p>{V["LADDER"]}</p>'
    if eg:
        s1, s9 = VG.sign(sid[eg], 1), VG.sign(sid[eg], 9)
        d1, d9 = VG.dignity_in(eg, s1, C), VG.dignity_in(eg, s9, C)
        ladder += "<p>" + fill(V["LADDER_EG"], glyph=GLYPH[eg], planet=eg, s1=SIGNS[s1], s9=SIGNS[s9], p1=standing(eg, s1, C), p9=standing(eg, s9, C),
                               steps=V["STEPS"][VG.RANK[d1] - VG.RANK[d9]]) + "</p>"
    e1, e9 = [0] * 4, [0] * 4
    for b in BODIES: e1[VG.sign(sid[b], 1) % 4] += 1; e9[VG.sign(sid[b], 9) % 4] += 1
    t1, t9 = VG.ELEMENT[e1.index(max(e1))], VG.ELEMENT[e9.index(max(e9))]
    counts = ", ".join(f"{x} {e1[i]}→{e9[i]}" for i, x in enumerate(VG.ELEMENT))
    el = fill(V["ELEMENT_HOLD"], el=t1, counts=counts) if t1 == t9 else fill(V["ELEMENT_SHIFT"], e1=t1, e9=t9, counts=counts)
    return (f'<h3 class="rd-tier">{W["RIPEN_H"]}</h3><ul class="vg-read">{"".join(rows)}</ul><p>{el}</p>'
            f'<h4>{V["LADDER_H"]}</h4>{ladder}')
