"""Fusing the Two Designs: the Birth Design and the Dharma Design read as one bodygraph, and how to live
them together. Placed after the Path of Dharma, as the dharma sections' last word.

  three bodygraphs     birth, dharma and fused (every gate of both), side by side: type, strategy,
                       authority, definition, centres, channels, profile, cross angle
  what fusion changes  type, authority and definition, and why (the channels that make the difference)
  centres              each centre across both designs: constant, lent, growing, fused-only, open
  crosses()            the birth cross's Human Design angle, and the Dharma cross (this system's own: Dharma Right
                       Angle, Dharma Left Angle, Dharma Juxtaposition), for the Dharma Weave
  the bridges          channels with one gate in each design: carriers, when they open, how to wake them
  profile              the role you play and the role you grow into
  the practice         seven steps, in order

The words are in lib/fusion.json (a draft for The Völva to edit). Gate practices come from lib/dharma.json."""
import json, os

from . import engine as E, rave as RV, bodygraph as BG, vargas as VG, reading_more as MORE, dharma as DHARMA

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(HERE, "lib", "fusion.json"), encoding="utf-8"))
XC = json.load(open(os.path.join(HERE, "lib", "dharma_crosses.json"), encoding="utf-8"))
HDX = json.load(open(os.path.join(HERE, "lib", "hd_crosses.json"), encoding="utf-8"))["CROSSES"]
REG = json.load(open(os.path.join(HERE, "lib", "corpus.json"), encoding="utf-8"))["REGISTER"]
fill, GLYPH = VG.fill, VG.GLYPH
LONG_LIFE = 90
MOTORS = {"heart", "solar", "sacral", "root"}

title = MORE.gate_name
cname = lambda k: RV.CENTRES[k][0]
chname = lambda a, b: DHARMA.T["CHANNELS"].get(DHARMA.key(a, b), {}).get("name", "")


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def angle(profile):
    """The incarnation cross angle from a profile. The twelve birth profiles give the standard angles (1/3, 1/4, 2/4,
    2/5, 3/5, 3/6, 4/6 Right; 4/1 Juxtaposition; 5/1, 5/2, 6/2, 6/3 Left). A dharma profile no birth can have is read
    by the same geometry: personality line 1-3 Right, 5-6 Left, 4 Right if its design line is above it, else Juxtaposition."""
    p, d = (int(x) for x in profile.split("/"))
    if p <= 3: return "Right Angle"
    if p >= 5: return "Left Angle"
    return "Right Angle" if d > 4 else "Juxtaposition"


STANDARD = {"1/3", "1/4", "2/4", "2/5", "3/5", "3/6", "4/6", "4/1", "5/1", "5/2", "6/2", "6/3"}


def quartet(R):
    """A cross's four gates: personality Sun, personality Earth, design Sun, design Earth."""
    return [R.get(side, {}).get(b, {}).get("gate") for side in ("personality", "design") for b in ("Sun", "Earth")]


def birth_cross(C):
    """The Human Design incarnation cross by its full name, from the personality Sun's gate and the profile's angle."""
    N = C["natal"]; a = angle(N["profile"]); g = N["personality"]["Sun"]["gate"]
    own = HDX[str(g)][{"Right Angle": 0, "Juxtaposition": 1, "Left Angle": 2}[a]]
    own = "the " + own[4:] if own.startswith("The ") else own
    return {"angle": a, "own": own, "name": f"{a} Cross of {own}", "gates": quartet(N)}


def dharma_cross(C):
    """This system's own crosses for the Dharma Design: the dharma Sun's gate against the birth Sun's on the gate wheel.
    1-31 gates ahead (the way the Sun travels): Dharma Right Angle; 1-31 behind: Dharma Left Angle; the same gate or the
    birth Earth's gate (0 or 32): Dharma Juxtaposition. Each of the 192 (gate x angle) has its own name, in lib/dharma_crosses.json."""
    g0, g1 = C["natal"]["personality"]["Sun"]["gate"], C["dharma"]["personality"]["Sun"]["gate"]
    n = (E.GATE_ORDER.index(g1) - E.GATE_ORDER.index(g0)) % 64
    kind = "Dharma Juxtaposition" if n in (0, 32) else "Dharma Right Angle" if n < 32 else "Dharma Left Angle"
    own = XC[str(g1)][kind]
    return {"angle": kind, "n": n if n < 32 else 64 - n, "steps": n, "gate": g1, "own": own["name"], "text": own["text"],
            "name": f"{kind} Cross of {own['name']}", "gates": quartet(C["dharma"])}


def crosses(C):
    """The birth cross (Human Design's angle, from the profile) and the dharma cross (this system's own), for the Dharma Weave."""
    N, Dh = C["natal"], C["dharma"]
    a1, X = angle(N["profile"]), dharma_cross(C)
    g = lambda R: dict(pS=R["personality"]["Sun"]["gate"], pE=R["personality"]["Earth"]["gate"], dS=R["design"]["Sun"]["gate"],
                       dE=R["design"]["Earth"]["gate"], tS=title(R["personality"]["Sun"]["gate"]))
    A, D = W["ANGLE"][a1], W["DHARMA_ANGLE"][X["angle"]]
    rule = fill(D["rule"], n=X["n"], where=W["DHARMA_WHERE"].get(str(X["steps"]), ""))
    out = [W["CROSS_INTRO"],
           fill(W["CROSS_BIRTH"], name=birth_cross(C)["name"], p1=N["profile"], a1=a1, w1=A["what"], t1=A["text"], **g(N)),
           fill(W["CROSS_DHARMA2"], name=X["name"], rule=rule, w2=D["what"], t2=D["text"], **{k: v for k, v in g(Dh).items() if k != "tS"}),
           fill(W["CROSS_OWN"], name=X["name"], text=X["text"]),
           fill(W["CROSS_TOGETHER"], w1=A["what"], w2=D["what"])]
    return (f'<h3 class="rd-tier">{W["CROSS_H"]}</h3><div class="rd-crosses" data-fig="crosses"></div>'
            + "".join(f"<p>{x}</p>" for x in out))


def brief(C):
    """Both crosses by name and gates, for the drawings (static/crosses.js) on the chart page and in the reading.
    What the dharma cross means stays in the reading's text."""
    B, X = birth_cross(C), dharma_cross(C)
    return {"birth": B["name"], "birthAngle": B["angle"], "birthGates": B["gates"],
            "dharma": X["name"], "dharmaAngle": X["angle"], "dharmaGate": X["gate"], "dharmaGates": X["gates"]}


def fused(N, Dh):
    """One rave holding every gate of both designs."""
    return {side: {**{f"b{k}": v for k, v in N[side].items() if isinstance(v, dict)},
                   **{f"d{k}": v for k, v in Dh[side].items() if isinstance(v, dict)}} for side in ("personality", "design")}


def _who(cs):
    return ", ".join(f'{GLYPH.get(b, "⊕")} {"design " if s == "design" else ""}{b}' for s, b, _ in cs)


def body(C, dasha, asks=None):
    N, Dh = C["natal"], C["dharma"]
    F = fused(N, Dh)
    A = [BG.analyse(N), BG.analyse(Dh), BG.analyse(F)]
    t = [a["type"] for a in A]; au = [a["authority"] for a in A]; df = [a["definition"] for a in A]
    have_n, have_d = RV.gates(N), RV.gates(Dh)
    born = C["jd"]
    periods = {}
    for m in dasha["maha"]:
        if (m["from"] - born) / E.YEAR < LONG_LIFE:
            periods.setdefault(m["lord"], []).append(f'{GLYPH[m["lord"]]} {m["lord"]}\'s period ({MORE.E_year(m["from"])}–{MORE.E_year(m["to"])})')
    out = [f"<p>{p}</p>" for p in W["INTRO"]]

    # ---- three bodygraphs side by side ----
    cents = lambda a: ", ".join(cname(k) for k in RV.CENTRES if k in a["defined"]) or "none"
    chans = lambda a: "; ".join(MORE.channel_label(x, y) for x, y in a["live"]) or "none"
    X = dharma_cross(C)
    an = [birth_cross(C)["name"], X["name"]]
    rows = [t, [W["STRATEGY_SHORT"][x] for x in t], au, df, [cents(a) for a in A], [chans(a) for a in A],
            [N["profile"], Dh["profile"], fill(W["PROFILE_FUSED"], birth=N["profile"], dharma=Dh["profile"])],
            [an[0], an[1], fill(W["CROSS_FUSED"], a1=birth_cross(C)["name"], name=X["name"])]]
    table = "".join(f"<tr><td>{W['ROWS'][i]}</td>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for i, r in enumerate(rows))
    out.append(f'<h3 class="rd-tier">{W["TABLE_H"]}</h3><p>{W["TABLE_INTRO"]}</p>'
               f'<div class="rd-tw"><table class="fu-t"><tr>{"".join(f"<th>{c}</th>" for c in W["COLS"])}</tr>{table}</table></div>')

    # ---- what fusion changes: type, authority, definition ----
    ch = [f'<h3 class="rd-tier">{W["CHANGE_H"]}</h3>']
    if t[0] == t[2]:
        ch.append(fill(W["TYPE_SAME"], type=t[0], how=W["STRATEGY"][t[0]]))
    else:
        new = [c for c in A[2]["live"] if c not in A[0]["live"]]
        if "sacral" in A[2]["defined"] and "sacral" not in A[0]["defined"]:
            reason, rel = "sacral", [c for c in new if "sacral" in (RV.CENTRE_OF[c[0]], RV.CENTRE_OF[c[1]])]
        elif A[2]["defined"]:
            reason = "motor"
            ends = lambda c: {RV.CENTRE_OF[c[0]], RV.CENTRE_OF[c[1]]}
            rel = ([c for c in new if "throat" in ends(c) and ends(c) & MOTORS]          # a motor straight to the Throat
                   or [c for c in new if "throat" in ends(c)] or [c for c in new if ends(c) & MOTORS])
        else:
            reason, rel = "none", []
        why = (fill(W["TYPE_WHY"], list=join(f"channel {a}–{b} ({chname(a, b)})" for a, b in (rel or new)[:3]), reason=W["TYPE_REASON"][reason])
               if (rel or new) else W["TYPE_REASON"][reason])
        ch.append(fill(W["TYPE_SHIFT"], t1=t[0], t3=t[2], why=why) + " " + W["STRATEGY"][t[2]])
    ch.append(fill(W["AUTH_SAME"], a=au[0], how=MORE.once(("fu-auth", au[0]), W["AUTH"][au[0]])) if au[0] == au[2] else
              fill(W["AUTH_SHIFT"], a1=au[0], a3=au[2]) + " " + MORE.once(("fu-auth", au[0]), W["AUTH"][au[0]]) + " " + MORE.once(("fu-auth", au[2]), W["AUTH"][au[2]]))
    if df[0] == df[2]:
        ch.append(fill(W["DEF_SAME"], d=df[0], how=W["DEFINITION"][df[0]]))
    else:
        n0, n2 = list(W["DEFINITION"]).index(df[0]), list(W["DEFINITION"]).index(df[2])
        ch.append(fill(W["DEF_SHIFT"], d1=df[0], d3=df[2], how=W["DEFINITION"][df[2]] + " " + (W["DEF_JOIN"] if n2 < n0 else W["DEF_MORE"])))
    out.append(ch[0] + "".join(f"<p>{x}</p>" for x in ch[1:]))

    # ---- centres, one by one ----
    lines = []
    for k in RV.CENTRES:
        nb, nd, nf = k in A[0]["defined"], k in A[1]["defined"], k in A[2]["defined"]
        state = "both" if nb and nd else "birth" if nb else "dharma" if nd else "fused" if nf else "open"
        mine = sorted(g for g in have_n | have_d if RV.CENTRE_OF[g] == k)
        gl = ", ".join(f'{g} {title(g)} ({"both" if g in have_n and g in have_d else "birth" if g in have_n else "dharma"})' for g in mine)
        cw = W["CENTRE"][cname(k)]
        lines.append("<li>" + fill(W["CENTRE_LINE"], centre=cname(k), what=cw["what"], state=W["CENTRE_STATE"][state],
                                   do=MORE.once(("fu-centre", state), W["CENTRE_DO"][state], W["CENTRE_SHORT"][state]), gates=fill(W["CENTRE_GATES"], list=gl) if gl else "") + "</li>")
    out.append(f'<h3 class="rd-tier">{W["CENTRES_H"]}</h3><p>{W["CENTRES_INTRO"]}</p><ul class="fu-c">{"".join(lines)}</ul>')

    # ---- the bridges ----
    bridges = [c for c in A[2]["live"] if c not in A[0]["live"] and c not in A[1]["live"]]
    now_jd = (dasha.get("cur") or {}).get("from", born)
    first = {}
    for m in dasha["maha"]:
        if m["to"] > now_jd and (m["from"] - born) / E.YEAR < LONG_LIFE: first.setdefault(m["lord"], m["from"])
    def opens(c):
        gb, gd = (c[0], c[1]) if c[0] in have_n and c[1] in have_d else (c[1], c[0])
        ls = [x for _, x, _ in cn.get(gb, []) + cd.get(gd, [])]
        return min([first[l] for l in ls if l in first] or [9e9])
    cn, cd = DHARMA.carriers(N), DHARMA.carriers(Dh)
    bridges.sort(key=opens)
    br, practice = [], []
    for a, b in bridges:
        gb, gd = (a, b) if a in have_n and (b in have_d) else (b, a)
        lords = [x for _, x, _ in cn.get(gb, []) + cd.get(gd, [])]
        when = [p for l in dict.fromkeys(lords) for p in periods.get(l, [])]
        G = DHARMA.T["GATES"].get(str(gd), {})
        do = G["do"] if G.get("ok") else "practise the dharma gate on purpose, often, for a season."
        br.append("<li>" + fill(W["BRIDGE"], a=a, b=b, name=chname(a, b), c1=cname(RV.CENTRE_OF[a]), c2=cname(RV.CENTRE_OF[b]),
                                gb=gb, tb=title(gb), wb=_who(cn.get(gb, [])), gd=gd, td=title(gd), wd=_who(cd.get(gd, [])),
                                when=fill(W["BRIDGE_WHEN"], list="; ".join(when)) if when else W["BRIDGE_WHEN_NONE"], do=do) + "</li>")
        practice.append(f"gate {gd} for the channel {a}–{b} ({chname(a, b)})")
    out.append(f'<h3 class="rd-tier">{W["BRIDGES_H"]}</h3>' + (f'<p>{W["BRIDGES_INTRO"]}</p><ul class="fu-b">{"".join(br)}</ul>' if br else f'<p>{W["BRIDGES_NONE"]}</p>'))

    # ---- profile ----
    p1, p2 = N["profile"], Dh["profile"]
    role = lambda p: " and ".join(f"line {x}, {W['LINES'][x]}" for x in p.split("/"))
    out.append(f'<h3 class="rd-tier">{W["PROFILE_H"]}</h3><p>' + fill(W["PROFILE"], p1=p1, r1=role(p1), p2=p2, r2=role(p2),
               join=W["PROFILE_SAME"] if p1 == p2 else W["PROFILE_SHIFT"]) + "</p>")

    # ---- the practice, in order ----
    grow = [cname(k) for k in RV.CENTRES if k in A[1]["defined"] and k not in A[0]["defined"]]
    loosen = [cname(k) for k in RV.CENTRES if k in A[0]["defined"] and k not in A[1]["defined"]]
    cur = dasha.get("cur") or {}
    lord = cur.get("lord")
    tm = ""
    if lord and lord in N["personality"] and lord in Dh["personality"]:
        g1, g2 = N["personality"][lord]["gate"], Dh["personality"][lord]["gate"]
        tm = fill(W["P_TIME"], lord=lord, **{"from": MORE.E_year(cur["from"]), "to": MORE.E_year(cur["to"])}, gb=g1, gd=g2, tb=title(g1), td=title(g2),
                  bridge=W["P_TIME_BRIDGE"] if any({g1, g2} == set(c) for c in bridges) else "")
    fills = {"strategy": W["STRATEGY"][t[0]], "auth": MORE.once(("fu-auth", au[0]), W["AUTH"][au[0]], f"Decide by your {au[0]} authority, as above."),
             "bridges": fill(W["P_BRIDGES"], list="; ".join(practice)) if practice else W["P_BRIDGES_NONE"],
             "grow": fill(W["P_GROW"], list=join(grow)) if grow else W["P_GROW_NONE"],
             "loosen": fill(W["P_LOOSEN"], list=join(loosen), them="it" if len(loosen) == 1 else "them") if loosen else W["P_LOOSEN_NONE"],
             "decide": fill(W["P_DECIDE_SAME"], a=au[0]) if au[0] == au[1] == au[2] else fill(W["P_DECIDE_SHIFT"], a1=au[0], a3=au[2] if au[2] != au[0] else au[1]),
             "time": tm, "decide_short": f"by {au[0]} authority" if au[0] == au[2] else f"by {au[0]} and checked {au[2]}"}
    steps = [(h, fill(x, **fills)) for h, x in W["PRACTICE"]]
    out.append(f'<h3 class="rd-tier">{W["PRACTICE_H"]}</h3><p>{W["PRACTICE_INTRO"]}</p>' + "".join(
        f'<div class="rd-step"><div class="rd-sn">Step {i}</div><div><h4>{h}</h4><p>{x}</p></div></div>'
        for i, (h, x) in enumerate((s for s in steps if s[1].strip()), 1)))
    if asks is not None: asks.append((W["TITLE"], W["ASK"], False))
    return "".join(out)
