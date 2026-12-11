"""The divisional charts (vargas), the same arithmetic as static/vargas.js (tests/vargas_check.py
proves it), dignity in the vargas, and the shared words (lib/vargas.json). The reading reads the D9 in
wyrd/navamsha.py."""
import json, math, os, re
from . import engine as E, bodygraph as BG, rave as RV

SIGNS = E.SIGNS
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
ELEMENT = ["Fire", "Earth", "Air", "Water"]
BODIES = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu"]
GLYPH = {"Sun": "☉", "Moon": "☽", "Mercury": "☿", "Venus": "♀", "Mars": "♂", "Jupiter": "♃", "Saturn": "♄", "Rahu": "☊", "Ketu": "☋", "Uranus": "♅", "Neptune": "♆", "Pluto": "♇", "Earth": "⊕"}
NUMBERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 24, 27, 30, 40, 45, 60]


def sign(lon, n):
    L = E.norm(lon); s = math.floor(L / 30); d = L - s * 30; odd = s % 2 == 0; mode = s % 3; el = s % 4
    part = math.floor(d / (30 / n))
    frm = lambda start: (start + part) % 12
    if n == 1: return s
    if n == 2: return (4 if d < 15 else 3) if odd else (3 if d < 15 else 4)
    if n == 3: return (s + 4 * part) % 12
    if n == 4: return (s + 3 * part) % 12
    if n == 7: return frm(s if odd else s + 6)
    if n == 9: return frm([0, 9, 6, 3][el])
    if n == 10: return frm(s if odd else s + 8)
    if n in (12, 60): return frm(s)
    if n in (16, 45): return frm([0, 4, 8][mode])
    if n == 20: return frm([0, 8, 4][mode])
    if n == 24: return frm(4 if odd else 3)
    if n == 27: return frm([0, 3, 6, 9][el])
    if n == 30:
        if odd: return 0 if d < 5 else 10 if d < 10 else 8 if d < 18 else 2 if d < 25 else 6
        return 1 if d < 5 else 5 if d < 12 else 11 if d < 20 else 9 if d < 25 else 7
    if n == 40: return frm(0 if odd else 6)
    return math.floor(E.norm(L * n) / 30)          # cyclical: D5, D6, D8, D11


EXALT = {"Sun": 0, "Moon": 1, "Mercury": 5, "Venus": 11, "Mars": 9, "Jupiter": 3, "Saturn": 6}
OWN = {"Sun": {4}, "Moon": {3}, "Mercury": {2, 5}, "Venus": {1, 6}, "Mars": {0, 7}, "Jupiter": {8, 11}, "Saturn": {9, 10}}
# dignity is a ladder: exalted, own sign, a great friend's, a friend's, a neutral's, an enemy's, a great enemy's,
# debilitated. Given the chart, friendship is Parashara's compound one (panchadha maitri, BPHS ch. 3): the
# natural friendship joined with the temporary one counted in the Rashi (2nd, 3rd, 4th, 10th, 11th, 12th
# sign from a planet: temporary friends; the rest: temporary enemies). static/vargas.js keeps the same ladder.
KIN = {"Sun": ({"Moon", "Mars", "Jupiter"}, {"Venus", "Saturn"}), "Moon": ({"Sun", "Mercury"}, set()),
       "Mars": ({"Sun", "Moon", "Jupiter"}, {"Mercury"}), "Mercury": ({"Sun", "Venus"}, {"Moon"}),
       "Jupiter": ({"Sun", "Moon", "Mars"}, {"Mercury", "Venus"}), "Venus": ({"Mercury", "Saturn"}, {"Sun", "Moon"}),
       "Saturn": ({"Mercury", "Venus"}, {"Sun", "Moon", "Mars"})}
RANK = {"exalted": 7, "own sign": 6, "great friend's sign": 5, "friend's sign": 4, "neutral sign": 3, "enemy's sign": 2,
        "great enemy's sign": 1, "debilitated": 0, "": 3}
COMPOUND = {("friend", "friend"): "great friend", ("friend", "enemy"): "neutral", ("neutral", "friend"): "friend",
            ("neutral", "enemy"): "enemy", ("enemy", "friend"): "neutral", ("enemy", "enemy"): "great enemy"}


def kin_of(b, l, C=None):
    friends, enemies = KIN[b]
    nat = "friend" if l in friends else "enemy" if l in enemies else "neutral"
    if not C or C.get("sid", {}).get(l) is None: return nat
    n = (math.floor(E.norm(C["sid"][l]) / 30) - math.floor(E.norm(C["sid"][b]) / 30)) % 12 + 1
    return COMPOUND[(nat, "friend" if n in (2, 3, 4, 10, 11, 12) else "enemy")]


def dignity_in(b, s, C=None):
    if b not in EXALT: return ""
    if EXALT[b] == s: return "exalted"
    if (EXALT[b] + 6) % 12 == s: return "debilitated"
    if s in OWN[b]: return "own sign"
    k = kin_of(b, LORD[s], C)
    return "neutral sign" if k == "neutral" else k + "'s sign"


def standing_of(d):
    """A dignity as a phrase that follows "rises to": "a great friend's sign", "its own sign", "exaltation"."""
    return {"exalted": "exaltation", "own sign": "its own sign", "debilitated": "debilitation", "": "neutral ground"}.get(d, "a " + d if d != "neutral sign" else "a neutral sign")


def ordinal(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(HERE, "lib", "vargas.json"), encoding="utf-8"))           # the words, shared with static/vargas.js
KA = json.load(open(os.path.join(HERE, "lib", "karakas.json"), encoding="utf-8"))
HOUSE_LIFE = json.load(open(os.path.join(HERE, "lib", "register_ext.json"), encoding="utf-8"))["HOUSE_LIFE"]


def fill(t, **o):
    return re.sub(r"\{(\w+)\}", lambda m: str(o.get(m.group(1), "")), t or "")
