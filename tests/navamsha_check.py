"""Walking the Navamsha: the reading's practical guide to the D9 (wyrd/navamsha.py, lib/navamsha.json).

    python tests/navamsha_check.py

Casts real charts with the console's built-in ephemeris (needs node), with and without a birth time,
and builds the whole reading around them."""
import os, random, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from wyrd import engine as E, navamsha as NAV, vargas as VG, reading, reading_more as MORE
from tests.verify_engine import NodeEph

bad = 0
def check(name, ok):
    global bad
    print(("  ok   " if ok else "  FAIL ") + name)
    bad += not ok

W = NAV.W
check("words for every type and authority the bodygraph can give",
      set(W["TYPE"]) == {"Generator", "Manifesting Generator", "Manifestor", "Projector", "Reflector"}
      and set(W["AUTH"]) == {"Emotional", "Sacral", "Splenic", "Ego manifested", "Ego projected", "Self-projected", "Outer", "Lunar"})
check("twelve houses of the fruit, twelve releases", len(W["HOUSE9"]) == len(W["HOUSE9_SHORT"]) == len(W["RELEASE"]) == 12)
check("every way a planet can go from tree to fruit has its words", set(W["MOVE"]) == set(W["MOVE_SHORT"]) == {"rises", "falls", "holds", "level", "node"})
# the pushkara navamshas all fall in the signs of the natural benefics (Venus, the Moon, Mercury, Jupiter), two in each element
push = {s for v in NAV.PUSHKARA.values() for s in v}
check("pushkara navamshas only in Taurus, Cancer, Virgo, Libra, Sagittarius and Pisces", push == {1, 3, 5, 6, 8, 11})
check("Aries 20°-23°20′ is the 7th navamsha (Libra), pushkara; Aries 0° is not",
      NAV.pushkara(21.0) and VG.sign(21.0, 9) == 6 and not NAV.pushkara(0.5))
check("Cancer's first navamsha is Cancer, pushkara", NAV.pushkara(91.0) and VG.sign(91.0, 9) == 3)

eph = NodeEph()
random.seed(11)
for i in range(6):
    y, mo, d, h = random.randint(1950, 2010), random.randint(1, 12), random.randint(1, 28), random.uniform(0, 24)
    C = E.cast(eph, y, mo, d, h, random.uniform(-50, 60), random.uniform(-170, 170))
    unknown = i % 3 == 2
    if unknown:                                               # as app.unknown_time does: solar houses, no angles
        C["unknownTime"] = True; C["ascS"], C["ascT"] = C["sid"]["Sun"], C["trop"]["Sun"]; C["moonSpan"] = []
    dasha = E.dasha_tree(C, C["jd"] + 365.25 * random.randint(20, 60))
    MORE.reset()
    asks = []
    html = NAV.body(C, dasha, asks)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    tag = f"chart {i + 1}{' (time unknown)' if unknown else ''}"
    steps = re.findall(r'<div class="rd-sn">Step (\d+)</div>', html)
    check(f"{tag}: the steps run in order, {8 if unknown else 9} of them", steps == [str(k) for k in range(1, (8 if unknown else 9) + 1)])
    check(f"{tag}: no rising of the fruit without a birth time", ("The fruit's own frame" in html) != unknown)
    check(f"{tag}: nothing left unfilled", not re.search(r"\{\w+\}", txt) and not re.search(r"\bNone\b", txt))
    check(f"{tag}: the Soul-Planet's own karakamsa", f'ripens in <b>{E.SIGNS[VG.sign(C["sid"][C["karaka"]["Atmakaraka"]], 9)]}</b>' in html)
    ages = [int(a) for a in re.findall(r"<td>(\d+)–\d+</td><td>\w+ → ", html)]
    check(f"{tag}: the timeline stops at a long life", ages and max(ages) <= NAV.LONG_LIFE)
    check(f"{tag}: the period running now is read", "Now: " in txt and dasha["cur"]["lord"] in txt.split("Now: ")[1][:40])
    check(f"{tag}: its question joins The Questions", asks == [("Walking the Navamsha", W["ASK"], False)])
    if i == 0:
        full = reading.build(C, dasha, {"name": "Test", "date": f"{y:04d}-{mo:02d}-{d:02d}"})
        heads = re.findall(r"<h2>(.*?)</h2>", full)
        check("the whole reading builds, with every section numbered", "{{N}}" not in full and full.count('<section class="rd-sec"') == len(re.findall(r'class="rd-num">[IVXL]+<', full)))
        check("it stands after the Dharma Weave and before the Dharma Gates",
              heads.index("The Dharma Weave") + 1 == heads.index(W["TITLE"]) and heads.index(W["TITLE"]) + 1 == heads.index("The Dharma Gates"))

print("NAVAMSHA CHECK PASSED" if not bad else f"NAVAMSHA CHECK FAILED ({bad})")
sys.exit(1 if bad else 0)
