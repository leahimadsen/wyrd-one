"""
The paid reading, assembled in story order from The Völva's own register.
Every interpretive sentence comes from corpus.json; this file only chooses
which passages a chart calls for and lays them out.

  At a Glance      the reading on one page, and the chart drawn flat and as a torus (lib/reading_guide.json;
                   drawn in the page by static/reading-figs.js)
  Prologue         a silly story of how you got here (wyrd/story.py, lib/story.json)
  I    The Seat            rising sign and mansion: frame, bearing, features
  II   The Engine          the Moon's mansion, worked in full
  III  The Matrix          Saturn as the builder of your reality, and the world seen from the Moon
  IV   The Planets         every planet: sidereal (karma, reality) and tropical (experience)
  V    The Soul-Planet     the Atmakaraka and its cabinet of seven
  VI   The Clock           the periods running now, and the whole life by period
  VII  The Runes           the runes the chart lights, ranked, and the periods that wake them
  VIII The Work            personality and design Suns and Earths, from the register; then Where You Thrive
  IX   The Body            centres, channels, the mansions and padas that feed them, and the Harmonic Body
  X    The Body's Old Map  medical astrology: every map of the body on the ladder's seven stations (wyrd/medical.py)
  XI   The Dharma Weave    the Pentagram Cross, the band, the dharma Suns; then The Dharma Gates: the key
                           gates in full, the rest briefly (wyrd/dharma.py, lib/dharma.json)
  XII  Walking the Navamsha  how the D9 unfolds beside the Rashi, in order (wyrd/navamsha.py)
  XIII The Path of Dharma  Mission, Illuminations, the Diamond; then Fusing the Two Designs (wyrd/fusion.py)
  XIV  The Numbers         life path, birthday, personal year, and the name's numbers, each on two planets
  XV   The Questions       every question the chart asked, gathered
  XVI  For the Record      the reference table: positions, mansions, runes, cards and gates

A section folded into a neighbour (FOLDED) keeps its own heading as a part, and references to it by name
point to the section that holds it. The contents give each section a plain line (lib/reading_guide.json).

Sections refer to each other by name ({{SEC:The Work}}, or {SEC:The Work} once an f-string has halved the braces); the numbers are filled in last.

The order builds: the story first, then the parts it named in the order it named them (Seat, Engine,
Soul-Planet, Clock), so every later section can lean on the periods.

The planets, runes, body and thriving sections draw on lib/register_ext.json too.
"""
import html, json, math, os
from datetime import datetime, timedelta

from . import engine as E
from . import rave as RV
from . import reading_more as MORE
from . import story as STORY
from . import reading_numbers as NUMBERS
from . import medical as MEDICAL
from . import dharma as DHARMA
from . import navamsha as NAV
from . import fusion as FUSION
from . import bodygraph as BG

GUIDE = json.load(open(os.path.join(os.path.dirname(__file__), "..", "lib", "reading_guide.json"), encoding="utf-8"))
CORPUS = json.load(open(os.path.join(os.path.dirname(__file__), "..", "lib", "corpus.json"), encoding="utf-8"))
REG, ENG, NAKS, DEEP = CORPUS["REGISTER"], CORPUS["ENGINE"], CORPUS["NAKSHATRA"], CORPUS["NAK_DEEP"]
FRAME, HOUSES, SPHERES, WALK = CORPUS["SIGN_FRAME"], CORPUS["HOUSES"], CORPUS["SPHERES"], CORPUS["SPHERE_WALK"]
GATE_NAME, KGLOSS, SEQ = CORPUS["GATE_NAME"], CORPUS["KARAKA_GLOSS"], CORPUS["SEQUENCE"]

GLYPH = {"Sun": "☉", "Moon": "☽", "Mercury": "☿", "Venus": "♀", "Mars": "♂", "Jupiter": "♃",
         "Saturn": "♄", "Uranus": "♅", "Neptune": "♆", "Pluto": "♇", "Rahu": "☊", "Ketu": "☋", "Earth": "⊕"}
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII",
         "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV"]

esc = html.escape

FROM_BIRTH = {"Crucible"}      # by decision: the Crucible is open at birth, whatever its lord

def activation(gate, line, chart, dasha, sphere=None):
    """When a step of the path opens, by this person's own Vimshottari.
    The sphere's gate and line sit in a mansion (the register's gate -> mansion link);
    that mansion's Vimshottari lord rules the sphere, and the step opens when that
    lord's mahadasha arrives in this life."""
    if sphere in FROM_BIRTH:
        return {"lord": None, "state": "open", "text": "Open from birth"}
    m = E.gate_mansion(gate, line)
    if not m: return None
    lord = E.DASHA[m["primary"] % 9][0]
    row = next((r for r in dasha["maha"] if r["lord"] == lord), None)
    if not row: return None
    born = row.get("partial") or row["from"] <= chart["jd"]
    age = 0 if born else int((row["from"] - chart["jd"]) / E.YEAR)
    when = "from birth" if born else f"at {age} ({jd_date(row['from'])[-4:]})"
    state = "running now" if row["now"] else ("open" if row["past"] or born else "ahead")
    maha = f"your {lord} mahadasha"
    if state == "ahead":
        text = f"Opens {when} in {maha}"
    elif born:
        text = f"Open from birth, in {maha}" + (f", running now until {jd_date(row['to'])[-4:]}" if row["now"] else "")
    else:
        text = f"Opened {when} in {maha}" + (f", running now until {jd_date(row['to'])[-4:]}" if row["now"] else "")
    return {"lord": lord, "state": state, "text": text}

def fmt_lon(l):
    l = E.norm(l); d = l % 30; m = round((d - math.floor(d)) * 60)
    dd = math.floor(d)
    if m == 60: dd, m = dd + 1, 0
    return f"{E.sign_of(l)} {dd}°{m:02d}′"

def pada(l):
    return math.floor((E.norm(l) % E.NAK_ARC) / (E.NAK_ARC / 4)) + 1

def jd_date(jd):
    return (datetime(2000, 1, 1, 12) + timedelta(days=jd - 2451545.0)).strftime("%b %Y")

def anchor(title):
    import re
    return "s-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", title).lower()).strip("-")

def contents(body):
    """The reading's contents, from its own headings: the story first, then each numbered section.
    A small button at the side of the page brings the list back from anywhere."""
    import re
    items = []
    for sid, num, title in re.findall(r'<section class="rd-sec[^"]*" id="([^"]+)">\s*(?:<div class="rd-num">([^<]*)</div>)?\s*<h2>(.*?)</h2>', body):
        plain = GUIDE["PLAIN"].get(html.unescape(title))
        items.append(f'<li><a href="#{sid}">{f"<span>{num}</span> " if num else ""}{title}</a>'
                     f'{f"<small>{plain}</small>" if plain else ""}</li>')
    return (f'<nav class="rd-toc" id="contents" aria-label="Contents"><h2>Contents</h2><ol>{"".join(items)}</ol></nav>'
            '<a class="rd-totop" href="#contents" aria-label="Back to the contents">Contents ↑</a>')

def section(n, title, sub, body):
    return f"""<section class="rd-sec" id="{anchor(title)}"><div class="rd-num">{{{{N}}}}</div>
      <h2>{title}</h2><div class="rd-sub">{sub}</div>{body}</section>"""

def part(title, sub, body):
    """A former section folded into its neighbour: its own heading and line, under the section's."""
    return f"""<div class="rd-part" id="{anchor(title)}"><h3 class="rd-part-h">{title}</h3><div class="rd-sub">{sub}</div>{body}</div>"""

def pair(k, v):
    return f'<div class="rd-pair"><em>{k}</em><span>{v}</span></div>'

SHORT = json.load(open(os.path.join(os.path.dirname(__file__), "..", "lib", "gate_short.json"), encoding="utf-8"))["GATES"]


def repair(r):
    """What goes wrong and what helps, laid out to read: each labelled part ("Too much:", "Too little:", ...) starts its
    own paragraph with its label in bold, and each "What helps:" stands on its own line."""
    import re
    parts = re.split(r"(?:^|(?<=[.!?]) )(?=[A-Z][\w' ,-]{0,50}: )", r.strip())
    out = []
    for part in filter(None, (x.strip() for x in parts)):
        m = re.match(r"([A-Z][\w' ,-]{0,50}): (.*)", part, re.S)
        if not m:
            out.append(f"<p>{part}</p>")
        elif m.group(1) == "What helps":
            out.append(f'<p class="rd-med"><b>What helps:</b> {m.group(2)}</p>')
        else:
            out.append(f"<p><b>{m.group(1)}:</b> {m.group(2)}</p>")
    return "".join(out)


def register_entry(gate, line, side, label, asks):
    R = REG.get(str(gate))
    if not R:
        return f"<p>Gate {gate}.{line}</p>"
    m = E.gate_mansion(gate, line)
    design = side == "design"
    flags = ""
    if R.get("janus"):
        flags += '<span class="rd-flag">⟡ spans two stars' + (", and this line sits where they meet" if m and m["seam"] else "") + "</span>"
    if R.get("gandanta"):
        flags += '<span class="rd-flag gand">⟁ sits where water meets fire (gandanta), a sensitive point</span>'
    asks.append((f"{label} · gate {gate}.{line}", R["a"], design))
    held = MORE.once(("held",), '<div class="rd-held">This is an unconscious placement: you tend to live it before you notice it. '
                     'Its question is kept for the end of the reading.</div>', '<div class="rd-held">Its question waits at the end.</div>') if design else f'<div class="rd-ask">{R["a"]}</div>'
    return f"""<div class="rd-entry">
      <h3>{esc(label)} · {gate}.{line} · {esc(MORE.gate_name(gate))}{f' <span class="rd-ich">{MORE.gate_ich(gate)}</span>' if MORE.gate_ich(gate) else ''}
        <span class="rd-side {'d' if design else 'p'}">{'design · unconscious' if design else 'personality · conscious'}</span></h3>
      {f'<p class="rd-short"><b>In short:</b> {esc(SHORT[str(gate)]["short"])}</p>' if SHORT.get(str(gate), {}).get("ok") else ""}
      <div class="rd-hdr">{R['h']} {flags}</div>
      <p>{R['e']}</p>
      <div class="rd-gifts"><div class="light"><h5>At its best</h5><p>{R['l']}</p></div>
        <div class="dark"><h5>Its tougher side</h5><p>{R['d']}</p></div></div>
      <div class="rd-repair"><h5>When it goes wrong, and what helps</h5>{repair(R['r'])}</div>
      {held}</div>"""

def register_brief(gate, line, side, label, where):
    """A gate the reading has already read in full: its name, its side, and where to find it. Its question is asked once, there."""
    R = REG.get(str(gate), {})
    design = side == "design"
    return f"""<div class="rd-entry rd-brief"><h3>{esc(label)} · {gate}.{line} · {esc(MORE.gate_name(gate))}{f' <span class="rd-ich">{MORE.gate_ich(gate)}</span>' if MORE.gate_ich(gate) else ''}
        <span class="rd-side {'d' if design else 'p'}">{'design · unconscious' if design else 'personality · conscious'}</span></h3>
      {f'<p class="rd-short"><b>In short:</b> {esc(SHORT[str(gate)]["short"])}</p>' if SHORT.get(str(gate), {}).get("ok") else ""}
      <p class="rd-note">The same gate as your {where[1]}, read in full in section {{SEC:{where[0]}}}. In the Dharma it is not a new gift
      but the same one asked to mature: what you carry at birth is what your dharma is made of.</p></div>"""

def dharma_defines(N, Dh):
    """What the dharma rave completes, beside the birth rave: channels and centres, named from the register."""
    live_d, cen_d = RV.defines(Dh)
    live_n, cen_n = RV.defines(N)
    title = MORE.gate_name
    rows = "".join(f"<tr{' class=hi' if c in live_n else ''}><td>{c[0]}–{c[1]} {esc(MORE.channel_name(*c))}</td><td>{title(c[0])} · {title(c[1])}</td>"
                   f"<td>{'also at birth' if c in live_n else 'dharma only'}</td></tr>" for c in live_d)
    return f"""<h3 class="rd-tier">What the dharma defines</h3>
      {pair("Dharma centres", ", ".join(cen_d) or "none — every centre open")}
      <p class="rd-note">How these sit beside your birth centres, centre by centre, is read in section {{SEC:Fusing the Two Designs}}.</p>
      {f'<div class="rd-tw"><table><tr><th>Channel</th><th>Its two gates</th><th></th></tr>{rows}</table></div>' if rows else
       '<p>The Dharma Design completes no channel: it works through single gates, each one open-ended.</p>'}"""

def dharma_table(N, Dh):
    """Every body, birth beside dharma, with the register's name for each dharma gate."""
    order = ["Sun", "Earth", "Moon", "Rahu", "Ketu", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]
    title = MORE.gate_name
    rows = []
    for b in order:
        for side, lab in (("personality", ""), ("design", "design ")):
            a, d = N[side].get(b), Dh[side].get(b)
            if not (a and d): continue
            same = a["gate"] == d["gate"]
            rows.append(f"<tr{' class=hi' if same else ''}><td>{GLYPH.get(b, '')} {lab}{b}</td><td>{a['gate']}.{a['line']}</td>"
                        f"<td>{d['gate']}.{d['line']} {title(d['gate'])}</td><td>{'repeats' if same else ''}</td></tr>")
    return f"""<h3 class="rd-tier">The whole weave</h3>
      <p>Every body at birth and in the dharma. Where a gate repeats, it matters most: it is a thread your life keeps coming back to.</p>
      <div class="rd-tw"><table><tr><th>Body</th><th>Birth</th><th>Dharma</th><th></th></tr>{''.join(rows)}</table></div>"""

def chart_data(C):
    """The chart as the page's drawings read it (static/reading-figs.js): the same fields the console's
    wheel, torus and Harmonic Body read from a cast, with the body map's weights for the stations' glow."""
    keep = {k: C[k] for k in ("sid", "trop", "ascS", "ay", "mcS", "tropDes", "natal", "dharma", "karaka", "unknownTime") if k in C}
    bm = MEDICAL.free(C); keep["bodyMap"] = {"weights": bm["weights"], "heavy": bm["heavy"], "line": bm["line"]}
    keep["crosses"] = FUSION.brief(C)
    data = json.dumps(keep, ensure_ascii=False, separators=(",", ":"), default=lambda v: v.item()).replace("</", "<\\/")
    return f'<script type="application/json" id="rd-chart">{data}</script>'


def chart_drawn(C):
    """The chart itself, before the reading takes it apart: flat, and as a torus."""
    unknown = bool(C.get("unknownTime"))
    return f"""
      <p>Before the reading takes your chart apart, here it is whole. The flat wheel reads from the outside in: the tropical
      signs, the sidereal signs, the twenty-four runes, two to a house, the sixty-four gates with yours lit, the twenty-seven
      mansions, the twelve houses in their colours, and your planets, with the aspects between them at the centre. Tap a
      planet to follow it through every ring.</p>
      {'<p class="rd-note">Your birth time is unknown, so the houses are counted from your Sun’s sign, as everywhere in this reading.</p>' if unknown else ''}
      <div class="rd-plate rd-wheel"><div data-fig="wheel"></div></div>
      <p class="wh-key rd-key"><span><i style="background:#a21caf"></i>gate at birth</span><span><i style="background:#0e7490"></i>design gate</span><span><i style="background:#4c1d95;border-color:#7ff6ff"></i>rune a planet stands in</span></p>
      <h3 class="rd-tier">The chart as a torus</h3>
      <p>The same chart, turned into a shape. The zodiac runs around the ring, from your first house, and the layers wrap
      around the tube: the houses on the outer equator, the signs over the top, the runes and gates toward the hole, the
      mansions underneath. Your planets ride the outer equator at their degrees. Drag it to turn it, tap it to see what is
      there, and read it in either zodiac.</p>
      <div class="rd-plate rd-torus"><div class="tz-layers" data-tz-zodiac></div><div class="rd-tz" data-fig="torus"></div>
        <div class="tz-layers" data-tz-layers></div><p class="tz-cap" data-tz-cap></p></div>"""


def harmonic_body():
    """The Harmonic Body, as on the console, with the reading's own introduction."""
    return f"""<h3 class="rd-tier">The Harmonic Body</h3>
      <p>The same body seen another way: an old anatomy engraving with the seven stations of the Planetary Ladder from
      crown to root. Each station is fed by one of your planets, which stands beside it on its own thread; the label under
      the planet is the house it stands in, and gives the station its colour. The glow round each station is how much of
      your chart lands there, read in full in section {{{{SEC:{MEDICAL.T["TITLE"]}}}}}. Around the figure are its torus field
      and the two zodiacs, tropical outside and sidereal inside, offset by the ayanamsa, with the twenty-seven mansions on
      the inner ring. The seven stations and the nine centres are different maps: the Heart station is not the Heart centre.</p>
      <p>Tap a station, or the planet beside it, to wake it, and drag to turn the figure. The buttons lay your Birth Design
      and your Dharma Design over the body, and the Descent scan wakes the stations one by one from the crown.</p>
      <div class="rd-plate rd-hb"><div data-fig="harmonic"></div></div>"""


# sections folded into a neighbour: a reference to the old name points to the section that now holds it
FOLDED = {"Fusing the Two Designs": "The Path of Dharma", "The Dharma Gates": "The Dharma Weave", "Where You Thrive": "The Work"}


def steps_now(C, dasha, N, seq):
    """The first step of the incarnate path whose period is running now, if any: (sphere, gate)."""
    for names in seq.values():
        for n in names:
            _, col, body, _ = next(s for s in SPHERES if s[0] == n)
            g = N[col].get(body)
            act = g and activation(g["gate"], g["line"], C, dasha, n)
            if act and act["state"] == "running now":
                return n, g["gate"]
    return None


def glance(C, dasha, N, Dh, e, step):
    """The whole reading on one page: who, how to work, when, the two crosses, three things to start with, and the chart."""
    G = GUIDE
    def f(k, **kw):                                 # fill the named slots; {SEC:...} is left for the numbering
        t = G[k]
        for n, v in kw.items(): t = t.replace("{" + n + "}", str(v))
        return t
    A = BG.analyse(N)
    unknown = bool(C.get("unknownTime"))
    sign = lambda b: E.SIGNS[math.floor(E.norm(C["sid"][b]) / 30)]
    moon_nak = NAKS[E.nak_index(C["sid"]["Moon"])][0]
    signs = (f"{sign('Sun')} Sun · {sign('Moon')} Moon ({moon_nak})" +
             ("" if unknown else f" · {E.SIGNS[math.floor(E.norm(C['ascS']) / 30)]} rising"))
    cur, a = dasha["cur"], dasha["curA"]
    X = FUSION.dharma_cross(C)
    P = N["personality"]; Dd = N["design"]
    cross_g = f"{P['Sun']['gate']}, {P['Earth']['gate']}, {Dd['Sun']['gate']}, {Dd['Earth']['gate']}"
    sun = P["Sun"]["gate"]
    short = lambda g: SHORT.get(str(g), {}).get("short", "") if SHORT.get(str(g), {}).get("ok") else ""
    three = [(f("THREE_MIND", nak=e[0]), e[7], "The Engine"),
             (f("THREE_SUN", gate=sun, name=MORE.gate_name(sun)), short(sun), "The Work")]
    if step and step[1] != sun:
        three.append((f("THREE_STEP", sphere=step[0], gate=step[1], name=MORE.gate_name(step[1])), short(step[1]), "The Path of Dharma"))
    else:
        ds = Dh["personality"]["Sun"]["gate"]
        three.append((f("THREE_DHARMA", gate=ds, name=MORE.gate_name(ds)), short(ds), "The Dharma Weave"))
    lis = "".join(f"<li><b>{lab}</b> {txt} <span class=\"rd-note\">Section {{SEC:{sec}}}.</span></li>" for lab, txt, sec in three if txt)
    return f"""<section class="rd-sec rd-glance" id="{anchor(G['GLANCE_TITLE'])}">
      <h2>{G['GLANCE_TITLE']}</h2><div class="rd-sub">{G['GLANCE_SUB']}</div>
      <p>{G['GLANCE_INTRO']}</p>
      {pair(G['ROW_SIGNS_UNKNOWN' if unknown else 'ROW_SIGNS'], signs)}
      {pair(G['ROW_TYPE'], f"<b>{A['type']}</b>, with {A['authority']} authority. {G['STRATEGY'].get(A['type'], '')} {f('TYPE_MORE')}")}
      {pair(G['ROW_PROFILE'], f"{N['profile']}")}
      {pair(G['ROW_NOW'], f("NOW_TEXT_SAME" if a['lord'] == cur['lord'] else "NOW_TEXT", maha=cur['lord'], antar=a['lord'], **{'from': jd_date(cur['from'])[-4:], 'to': jd_date(cur['to'])[-4:], 'antar_to': jd_date(a['to'])}))}
      {pair(G['ROW_CROSSES'], f("CROSSES_TEXT", birth=FUSION.birth_cross(C)['name'], gates=cross_g, dharma=X['name']))}
      <div class="rd-crosses" data-fig="crosses"></div>
      <h3 class="rd-tier">{G['THREE_TITLE']}</h3><ol class="rd-three">{lis}</ol>
      <p class="rd-note">{f("QUESTIONS")}</p>
      <h3 class="rd-tier">{G['HOW_TITLE']}</h3><p>{f("HOW")}</p>
      <h3 class="rd-tier">{G['DRAWN_TITLE']}</h3>{chart_drawn(C)}</section>"""


def build(chart, dasha, who):
    MORE.reset()                                    # each stock line once per reading
    C = chart
    asks = []
    out = []

    # ---------- I · the Seat ----------
    asc = C["ascS"]; si = math.floor(E.norm(asc) / 30); nk = E.nak_index(asc); D = DEEP[nk]
    h1 = HOUSES[0]; half = "ingress" if E.deg_in(asc) < 15 else "egress"; rune = h1[half]
    d9 = math.floor(E.norm(9 * asc) / 30)
    unknown = bool(C.get("unknownTime"))
    out.append(section(0, "The Seat", f"{fmt_lon(asc)} {'Sun, read as the Seat' if unknown else 'rising'} · {D[0]} pada {pada(asc)}", f"""
      {'<p class="rd-note">Your birth time is unknown, so the rising sign can’t be known. As on your free chart, the houses are counted from your Sun’s sign (solar houses), and the Seat is read from your Sun. Your Moon may have stood in a neighbouring mansion: ' + ' or '.join(C.get("moonSpan") or []) + '.</p>' if unknown else ''}
      <p><b>{FRAME[si][0]}</b> {'as your Seat' if unknown else 'rising'} gives {FRAME[si][1]}</p>
      {MORE.rising(C)}
      <div class="rd-body"><h5>Bearing</h5><p>{D[10]}</p></div>
      <div class="rd-body"><h5>Features</h5><p>{D[11]}</p></div>
      {pair("The house of arrival", f'<span class="sw" style="background:{h1["hex"]}"></span>{h1["color"]} · {h1["phase"]}')}
      {pair("The rune at the gate", f'{rune[0]} {rune[1]} — {rune[2]}')}
      {pair("Matures toward", f"{E.SIGNS[d9]} — {FRAME[d9][1]}")}
      <p class="rd-note">Read this as tendencies the chart leans on. Genetics, health, work and era all outweigh it.</p>"""))

    # ---------- II · the Engine of the mind ----------
    mi = E.nak_index(C["sid"]["Moon"]); e = ENG[mi]; nkm = NAKS[mi]; Dm = DEEP[mi]
    asks.append((f"The Moon in {e[0]}", e[10], False))
    out.append(section(1, "The Engine", f"☽ Moon in {e[0]} · {fmt_lon(C['sid']['Moon'])} · pada {pada(C['sid']['Moon'])}", f"""
      <p class="rd-kenning">Your Moon's star (nakshatra) describes how your mind works: what it is for, what it
      needs, and where it tends to go wrong.</p>
      {pair("Its power (shakti)", f"{e[1]}: {e[2]}")}
      <p>In the old texts its two working parts are {e[3]} and {e[4]}, and together they bring about {e[5]}.</p>
      <p>{e[6]}</p>
      <div class="rd-gifts"><div class="light"><h5>At its best</h5><p>{e[7]}</p></div>
        <div class="dark"><h5>Its tougher side</h5><p>{e[8]}</p></div></div>
      <div class="rd-repair"><h5>When it goes wrong</h5><p>{e[9]}</p></div>
      {pair("Lord · deity · symbol", f"{nkm[1]} · {nkm[2]} · {nkm[3]}")}
      {pair("Does well", Dm[12])}{pair("Goes wrong", Dm[13])}
      {MORE.engine_more(C, dasha)}
      <div class="rd-ask">{e[10]}</div>"""))

    # ---------- the Matrix ----------
    out.append(section(0, "The Matrix", f"♄ Saturn in {E.SIGNS[math.floor(E.norm(C['sid']['Saturn']) / 30)]} · the world you live within", MORE.matrix(C, dasha)))

    # ---------- the planets, both zodiacs ----------
    out.append(section(0, "The Planets", "every planet, among the stars and in the seasons", MORE.planets(C)))

    # ---------- III · the soul-planet ----------
    K = C["karaka"]; ak = K["Atmakaraka"]; l = C["sid"][ak]
    stations = [(1, "the body"), (9, "the dharma"), (10, "the public"), (12, "the ancestral"), (60, "the sum of karmas")]
    naks = [NAKS[E.nak_index(E.norm(n * l))][0] for n, _ in stations]
    rep = sorted({x for i, x in enumerate(naks) if naks.index(x) != i})
    KT = C.get("karakaT") or E.karakas(C["trop"])
    rows = "".join(f"<tr{' class=hi' if k == 'Atmakaraka' else ''}><td>{k.replace('karaka', '')}</td>"
                   f"<td>{GLYPH[b]} {b}</td><td>{E.deg_in(C['sid'][b]):.2f}°</td>"
                   f"<td>{GLYPH[KT[k]]} {KT[k]} <small>{E.deg_in(C['trop'][KT[k]]):.2f}°</small></td><td>{'The soul itself, as above.' if k == 'Atmakaraka' else KGLOSS[k]}</td></tr>"
                   for k, b in K.items())
    akT, moved, th = KT["Atmakaraka"], sum(K[k] != KT[k] for k in K), MORE.the
    tropical = (f"If you rank the planets in the tropical zodiac instead, which follows the seasons rather than the stars, the same planet comes out on top. "
                f"{th(ak)[0].upper() + th(ak)[1:]} is your soul-planet either way, so what you came here to do and how it feels to you line up." if akT == ak else
                f"If you rank the planets in the tropical zodiac instead, which follows the seasons rather than the stars, the order changes and <b>{th(akT)}</b> comes out on top. "
                f"This reading uses the sidereal order, where {th(ak)} is your soul-planet. {th(akT)[0].upper() + th(akT)[1:]} shows how that purpose feels to you from the inside, "
                f"the planet your life experiences as most its own.")
    tropical += ("" if not moved else " Every one of the seven places is different between the two zodiacs." if moved == 7 else
                 f" {['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six'][moved]} of the seven places {'is' if moved == 1 else 'are'} different between the two zodiacs.")
    out.append(section(2, "The Soul-Planet", f"Atmakaraka {GLYPH[ak]} {ak} · {fmt_lon(l)} · {E.nak_of(l)}", f"""
      <p>{KGLOSS['Atmakaraka']}</p>
      <p class="rd-kenning">{CORPUS['KARAKA_METHOD']}</p>
      <div class="rd-tw"><table><tr><th>Karaka</th><th>Sidereal</th><th>Degree</th><th>Tropical</th><th>Reads</th></tr>{rows}</table></div>
      <p class="rd-kenning">{tropical}</p>
      {pair(f"{ak} across the divisions", " · ".join(f"D{n} {naks[i]}" for i, (n, _) in enumerate(stations)))}
      {f'<p class="rd-kenning"><b>{", ".join(rep)}</b> repeats across divisions. A soul-planet that repeats a star, a house, or a rune is repeating the life\'s keynote.</p>' if rep else ''}      {MORE.karakas_more(C, dasha, asks)}"""))

    # ---------- the clock: right after the Soul-Planet, as in the story; the sections after it lean on the periods ----------
    cur, a, p = dasha["cur"], dasha["curA"], dasha["curP"]
    role = {b: k for k, b in K.items()}
    def lord(b): return f"{GLYPH.get(b, '')} {b}" + (f" · your {role[b].replace('karaka', '')}karaka" if b in role else "")
    out.append(section(6, "The Clock", "Vimshottari, from the Moon's mansion", f"""
      <p>These are the houseguests from your story. The mansion your Moon was in when you were born sets a clock of
      planetary periods, and each planet runs a stretch of your life in turn: a long period of years, with shorter
      sub-periods inside it. Whose period it is decides which parts of your chart come forward, so the sections after
      this one keep coming back to it: when your runes wake, when the steps of your path open, what your body asks for,
      and when your numbers' planets are strongest.</p>
      {pair("Mahadasha", f"{lord(cur['lord'])} · {jd_date(cur['from'])} – {jd_date(cur['to'])}")}
      {pair("Antardasha", f"{lord(a['lord'])} · {jd_date(a['from'])} – {jd_date(a['to'])}")}
      {pair("Pratyantar", f"{lord(p['lord'])} · {jd_date(p['from'])} – {jd_date(p['to'])}")}
      <div class="rd-tw"><table><tr><th>Period</th><th>From</th><th>To</th></tr>{''.join(
        f"<tr{' class=hi' if m['now'] else ''}><td>{GLYPH.get(m['lord'], '')} {m['lord']}</td><td>{jd_date(m['from'])}</td><td>{jd_date(m['to'])}</td></tr>"
        for m in dasha['maha'])}</table></div>
      <h3 class="rd-tier">Your life by period</h3>{MORE.periods(C, dasha)}"""))

    # ---------- the runes ----------
    out.append(section(0, "The Runes", "which runes your chart lights, and when they wake", MORE.runes(C, dasha)))

    # ---------- IV · the work ----------
    N = C["natal"]
    work = "".join([
        register_entry(N["personality"]["Sun"]["gate"], N["personality"]["Sun"]["line"], "personality", "Personality Sun", asks),
        register_entry(N["personality"]["Earth"]["gate"], N["personality"]["Earth"]["line"], "personality", "Personality Earth", asks),
        register_entry(N["design"]["Sun"]["gate"], N["design"]["Sun"]["line"], "design", "Design Sun", asks),
        register_entry(N["design"]["Earth"]["gate"], N["design"]["Earth"]["line"], "design", "Design Earth", asks)])
    out.append(section(3, "The Work", f"profile {N['profile']} · what you were born with", f"""
      <p class="rd-kenning">Personality placements are the ones you know you have. Design placements work underneath,
      out of view, and tend to show up in their difficult form until you recognise them. So the design entries give the
      full description and keep their question for the end.</p>{work}
      {part("Where You Thrive", "culture, places and work", MORE.thrive(C))}"""))

    # ---------- the body ----------
    out.append(section(0, "The Body", "your centres and channels, the mansions that feed them, and the Harmonic Body", MORE.body(C) + harmonic_body()))
    out.append(section(0, MEDICAL.T["TITLE"], MEDICAL.T["SUB"], MEDICAL.body(C, dasha, asks)))

    # ---------- V · the dharma weave ----------
    Dh = C["dharma"]
    band = ("6/1 — the magenta point, the Mauve Zone's exact centre" if Dh["mauve"] else
            "inside the Mauve Zone — a pairing impossible at birth" if Dh["band"] == "Seam" else
            "an echo — a shape others are born holding, earned here")
    dps, dds = Dh["personality"]["Sun"], Dh["design"]["Sun"]
    repeats = [lab for lab, a, b in [("the Sun", dps, N["personality"]["Sun"]), ("the design Sun", dds, N["design"]["Sun"])]
               if a["gate"] == b["gate"]]
    # the four cross gates: a gate already read in The Work is pointed to, not read twice
    work_gates = {}
    for side, lab in (("personality", "Personality"), ("design", "Design")):
        for b in ("Sun", "Earth"): work_gates.setdefault(N[side][b]["gate"], ("The Work", f"{lab.lower()} {b}"))
    def cross_entry(v, side, label):
        if v["gate"] in work_gates: return register_brief(v["gate"], v["line"], side, label, work_gates[v["gate"]])
        work_gates[v["gate"]] = ("The Dharma Weave", label.lower())
        return register_entry(v["gate"], v["line"], side, label, asks)
    cross = "".join([cross_entry(dps, "personality", "Dharma Sun"), cross_entry(Dh["personality"]["Earth"], "personality", "Dharma Earth"),
                     cross_entry(dds, "design", "Dharma design Sun"), cross_entry(Dh["design"]["Earth"], "design", "Dharma design Earth")])
    out.append(section(4, "The Dharma Weave", f"dharma profile {Dh['profile']} · {Dh['band']}", f"""
      <p class="rd-note">{NAV.W["ORIENT"]}</p>
      <p class="rd-kenning">Both Suns pass through the multiply-by-nine of the navamsa, so the 88° between them
      multiplies too: 792, less two full circles, leaves exactly 72. Every dharma chart ever cast carries its two
      Suns one fifth of the wheel apart. That is the Pentagram Cross.</p>
      {pair("Dharma profile", f"{Dh['profile']} · {Dh['band']}")}{pair("Band", band)}
      {pair("Birth Design profile", f"{N['profile']} · what you were born with")}
      {pair("The law", f"{Dh['suns']['gap']:.6f}° {'✓' if Dh['suns']['holds'] else '✗'}")}
      <p class="rd-kenning">The body is written under the messenger's number, the dharma under the lover's.</p>
      {f'<p class="rd-kenning">The dharma repeats {" and ".join(repeats)} of the birth chart. Where a gate repeats, it matters most: it is a thread your life will not outgrow.</p>' if repeats else ''}
      <h3 class="rd-tier">The dharma cross</h3>
      <p>The four positions that carry the Dharma Design, as the four Suns and Earths carry the Birth Design: the dharma Sun and its Earth,
      and the dharma design Sun and its Earth. Read them as you read section {{SEC:The Work}}, conscious side first.</p>
      {cross}
      {FUSION.crosses(C)}
      {dharma_defines(N, Dh)}
      {dharma_table(N, Dh)}
      {part(DHARMA.T["TITLE"], DHARMA.T["SUB"], DHARMA.body(C, dasha, activation, repair, {g: w[0] for g, w in work_gates.items()}))}"""))
    out.append(section(0, NAV.W["TITLE"], NAV.W["SUB"], NAV.body(C, dasha, asks)))

    # ---------- VI · the Path of Dharma ----------
    def steps(rave):
        """The incarnate path as a walk: one step per sphere, in order."""
        out, k = [], 0
        for seq, names in SEQ.items():
            out.append(f'<div class="rd-seq"><h3>{seq[0].upper() + seq[1:]}</h3>')
            for n in names:
                _, col, body, gloss = next(s for s in SPHERES if s[0] == n)
                g = rave[col].get(body)
                if not g: continue
                k += 1
                w = WALK.get(n, {}); R = REG.get(str(g["gate"]), {})
                t = MORE.gate_name(g["gate"])
                act = activation(g["gate"], g["line"], C, dasha, n)
                if col == "design":
                    q = MORE.once(("step-held",), '<p class="rd-step-q held">This is design-side. Read the gate\'s engine in section {{SEC:The Work}} or {{SEC:The Dharma Weave}} first; its question waits in section {{SEC:The Questions}}.</p>', '<p class="rd-step-q held">Design-side: its question waits at the end.</p>')
                elif g["gate"] in work_gates:       # asked already, with the gate's full reading
                    q = f'<p class="rd-step-q">Its question was asked with gate {g["gate"]} in section {{{{SEC:{work_gates[g["gate"]][0]}}}}}.</p>'
                else:
                    q = f'<p class="rd-step-q">The question to carry: <em>{R.get("a", "")}</em></p>' if R.get("a") else ""
                out.append(f"""<div class="rd-step"><div class="rd-sn">Step {k}</div>
                  <div><h4>{n} <small>{col} {body}</small></h4>
                  <div class="rd-gate">gate {g['gate']}.{g['line']}, {t}</div>
                  {f'<div class="rd-opens {act["state"].split()[0]}">{GLYPH.get(act["lord"], "⊕")} {act["text"]}</div>' if act else ''}
                  <p>{w.get('what', gloss)}</p><p class="rd-how">{w.get('how', '')}</p>{q}</div></div>""")
            out.append("</div>")
        return "".join(out)
    def mature(rave_n, rave_d):
        rows = []
        for s_ in SPHERES:
            n, col, body = s_[0], s_[1], s_[2]
            a, b = rave_n[col].get(body), rave_d[col].get(body)
            if not (a and b): continue
            same = a["gate"] == b["gate"]
            t = MORE.gate_name(b["gate"])
            rows.append(f"<tr{' class=hi' if same else ''}><td>{n}</td><td>{a['gate']}.{a['line']}</td>"
                        f"<td>{b['gate']}.{b['line']} {t}</td><td>{'holds' if same else 'matures'}</td></tr>")
        return f'<div class="rd-tw"><table><tr><th>Sphere</th><th>Incarnate</th><th>Mature</th><th></th></tr>{"".join(rows)}</table></div>'
    shared = [s[0] for s in SPHERES if N[s[1]].get(s[2]) and Dh[s[1]].get(s[2])
              and N[s[1]][s[2]]["gate"] == Dh[s[1]][s[2]]["gate"]]
    out.append(section(5, "The Path of Dharma", "Mission · Illuminations · the Diamond", f"""
      <p>Eleven spheres, in order, and the order is the instruction. The first two are a pair and so are the third
      and fourth — each is drawn from a Sun or Earth, and Earth is always the exact opposite of its Sun, so you are
      reading a thing and its ground together.</p>
      <p>Work down the list in order. The Diamond Self comes last because it is a by-product; read first, it turns the
      whole path into a fortune. Design-side spheres are marked: they work out of view until you recognise
      them, so read the gate's description before you ask its question.</p>
      <h3 class="rd-tier">Walking the path</h3>
      <p>Each step names when it opens in your life. A sphere's gate sits in one of the twenty-seven mansions, and
      that mansion's lord rules the sphere; the step opens when that lord's mahadasha arrives. Work the steps in
      order whatever their ages. A step that opened before you started is still waiting to be walked.</p>{steps(N)}
      <h3 class="rd-tier">The Path of Dharma · mature</h3>
      <p>The same eleven positions read on the Dharma Design. Where a sphere repeats a gate across both paths the
      repetition matters most. Where they differ, that part of your life grows: the same theme, taken further.</p>{mature(N, Dh)}
      {pair("Repeats in both", " · ".join(shared) + " keep the same gate on both paths" if shared else "no sphere repeats: every one matures")}
      {part(FUSION.W["TITLE"], FUSION.W["SUB"], FUSION.body(C, dasha, asks))}"""))

    # ---------- the numbers ----------
    out.append(section(0, NUMBERS.T["TITLE"], NUMBERS.T["SUB"], NUMBERS.body(C, dasha, who, asks)))

    # ---------- VIII · the questions ----------
    qs = "".join(f'<li><div class="rd-ql">{esc(lab)}{" · held, design-side" if d else ""}</div><div>{q}</div></li>'
                 for lab, q, d in asks)
    out.append(section(7, "The Questions", "every question your chart asked, in the order it asked them",
                       f'<ol class="rd-qs">{qs}</ol>'))

    # ---------- for the record: the look-it-up details, kept out of the story's way ----------
    out.append(section(0, "For the Record", "every planet's position, mansion, rune, cards and gates", MORE.record(C)))

    # ---------- at a glance, with the chart drawn: first, before the prologue ----------
    head = glance(C, dasha, N, Dh, e, steps_now(C, dasha, N, SEQ))

    import re
    for i in range(len(out)):                       # number the sections in the order they stand
        out[i] = out[i].replace("{{N}}", ROMAN[i], 1)
    num = {re.search(r"<h2>(.*?)</h2>", s).group(1): ROMAN[i] for i, s in enumerate(out)}
    num.update({k: num[v] for k, v in FOLDED.items()})
    body = [head, STORY.tell(C, dasha, (who or {}).get("name"), ENG)] + out
    body = [re.sub(r"\{\{?SEC:(.*?)\}\}?", lambda m: num[m.group(1)], s) for s in body]
    return "".join(body) + chart_data(C)     # the glance and the prologue open it, unnumbered
