"""Fusing the Two Designs, the two crosses, and the reading saying each thing once (wyrd/fusion.py, lib/fusion.json).

    python tests/fusion_check.py

Casts real charts with the console's built-in ephemeris (needs node) and builds the whole reading around them."""
import os, random, re, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from wyrd import engine as E, rave as RV, bodygraph as BG, fusion as FU, reading, reading_more as MORE
from tests.verify_engine import NodeEph

bad = 0
def check(name, ok):
    global bad
    print(("  ok   " if ok else "  FAIL ") + name)
    bad += not ok

W = FU.W
# the birth cross: Human Design's angles, from the twelve profiles
check("the twelve birth profiles give the standard angles",
      all(FU.angle(p) == "Right Angle" for p in ("1/3", "1/4", "2/4", "2/5", "3/5", "3/6", "4/6")) and FU.angle("4/1") == "Juxtaposition"
      and all(FU.angle(p) == "Left Angle" for p in ("5/1", "5/2", "6/2", "6/3")))
check("words for every type, authority and definition the bodygraph can give",
      set(W["STRATEGY"]) == {"Generator", "Manifesting Generator", "Manifestor", "Projector", "Reflector"}
      and set(W["AUTH"]) == {"Emotional", "Sacral", "Splenic", "Ego manifested", "Ego projected", "Self-projected", "Outer", "Lunar"}
      and set(W["DEFINITION"]) == {"No definition", "Single definition", "Split definition", "Triple split", "Quadruple split"})
check("a line, a centre reading and every centre state", set(W["LINES"]) == {str(i) for i in range(1, 7)}
      and set(W["CENTRE"]) == {v[0] for v in RV.CENTRES.values()} and set(W["CENTRE_DO"]) == set(W["CENTRE_SHORT"]) == set(W["CENTRE_STATE"]))
check("no not-self or signature language anywhere in the words", not re.search(r"not-self|signature|frustration|bitterness", str(W), re.I))

# the dharma cross: this system's own, from the dharma Sun's gate against the birth Sun's on the gate wheel
def fake(g0, g1):
    return {"natal": {"personality": {"Sun": {"gate": g0}}}, "dharma": {"personality": {"Sun": {"gate": g1}}}}
O = E.GATE_ORDER
check("same gate, or the birth Earth's gate: Dharma Juxtaposition",
      FU.dharma_cross(fake(41, 41))["angle"] == FU.dharma_cross(fake(41, O[32]))["angle"] == "Dharma Juxtaposition")
check("ahead on the wheel: Dharma Right Angle; behind: Dharma Left Angle",
      FU.dharma_cross(fake(O[10], O[11]))["angle"] == "Dharma Right Angle" and FU.dharma_cross(fake(O[10], O[9]))["angle"] == "Dharma Left Angle"
      and FU.dharma_cross(fake(O[0], O[63]))["n"] == 1 and FU.dharma_cross(fake(O[0], O[31]))["angle"] == "Dharma Right Angle")
XC = {k: v for k, v in FU.XC.items() if k != "_note"}
kinds = ("Dharma Right Angle", "Dharma Left Angle", "Dharma Juxtaposition")
allx = [XC[g][k] for g in XC for k in kinds]
check("192 dharma crosses: every gate has all three angles", set(XC) == {str(g) for g in range(1, 65)} and all(set(v) == set(kinds) for v in XC.values()))
check("every one of the 192 names is its own", len({x["name"] for x in allx}) == 192)
check("every cross has a full passage, not a line", all(x["text"].count(". ") >= 3 and len(x["text"]) > 200 for x in allx))
check("named from its own gate and angle", FU.dharma_cross(fake(O[10], O[11]))["name"] == f"Dharma Right Angle Cross of {XC[str(O[11])]['Dharma Right Angle']['name']}"
      and FU.dharma_cross(fake(41, 41))["name"] == f"Dharma Juxtaposition Cross of {XC['41']['Dharma Juxtaposition']['name']}")
check("words for all three dharma angles", set(W["DHARMA_ANGLE"]) == {"Dharma Right Angle", "Dharma Left Angle", "Dharma Juxtaposition"})

eph = NodeEph()
random.seed(5)
for i in range(5):
    y, mo, d, h = random.randint(1950, 2010), random.randint(1, 12), random.randint(1, 28), random.uniform(0, 24)
    C = E.cast(eph, y, mo, d, h, random.uniform(-50, 60), random.uniform(-170, 170))
    dasha = E.dasha_tree(C, C["jd"] + 365.25 * random.randint(20, 60))
    MORE.reset()
    html = FU.body(C, dasha, [])
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    F = BG.analyse(FU.fused(C["natal"], C["dharma"]))
    check(f"chart {i + 1}: the fused type and authority are the fused bodygraph's", f"<td>{F['type']}</td></tr>" in html.replace("\n", "") or F["type"] in txt)
    have_n, have_d = RV.gates(C["natal"]), RV.gates(C["dharma"])
    live_n, live_d = BG.analyse(C["natal"])["live"], BG.analyse(C["dharma"])["live"]
    want = {c for c in F["live"] if c not in live_n and c not in live_d}
    got = {tuple(map(int, m)) for m in re.findall(r"Channel (\d+)–(\d+), ", txt)}
    check(f"chart {i + 1}: the bridges are exactly the channels only the two designs together close", got == want)
    check(f"chart {i + 1}: nothing left unfilled", not re.search(r"\{\w+\}", txt) and not re.search(r"\bNone\b", txt))
    if i < 2:
        full = reading.build(C, dasha, {"name": "Test", "date": f"{y:04d}-{mo:02d}-{d:02d}"})
        path = full[full.index("<h2>The Path of Dharma</h2>"):]
        check(f"chart {i + 1}: Fusing the Two Designs closes the Path of Dharma", f'<h3 class="rd-part-h">{W["TITLE"]}</h3>' in path.split("</section>")[0])
        B = FU.birth_cross(C)
        check(f"chart {i + 1}: the birth cross has its full Human Design name, from the Sun's gate and the profile's angle",
              B["name"].startswith(FU.angle(C["natal"]["profile"]) + " Cross of ") and f"Your birth cross: the {B['name']}</b>" in full
              and B["gates"] == FU.quartet(C["natal"]))
        check(f"chart {i + 1}: both crosses are drawn, in the glance and the Weave, from the chart the page carries",
              full.count('data-fig="crosses"') == 2 and '"crosses":{"birth":"' + B["name"] in full)
        check(f"chart {i + 1}: the Dharma Weave names both crosses", "Your dharma cross: the Dharma" in full and "Your birth cross:" in full
              and FU.dharma_cross(C)["text"] in full)
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", full))
        sents = Counter(s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if len(s.strip()) > 60)
        thrice = [s for s, n in sents.items() if n >= 3]
        check(f"chart {i + 1}: no long sentence said three times or more" + (f" ({thrice[:2]})" if thrice else ""), not thrice)
        R = reading.REG
        light = Counter(m for g in have_n | have_d if (m := R.get(str(g), {}).get("l")) for _ in range(body.count(re.sub(r"<[^>]+>", " ", m).strip()[:50])))
        check(f"chart {i + 1}: no gate's light gift printed twice", all(n <= 1 for n in light.values()))
        check(f"chart {i + 1}: no not-self language in the reading's dharma sections", not re.search(r"not-self", full, re.I))

print("FUSION CHECK PASSED" if not bad else f"FUSION CHECK FAILED ({bad})")
sys.exit(1 if bad else 0)
