'use strict';
/* ============================================================
   THE TWO CROSSES, DRAWN
   The birth cross (Human Design's incarnation cross) and the dharma cross
   (this system's own), each on the wheel of 64 gates: its four gates lit,
   the conscious Sun–Earth axis solid and the unconscious (design) axis
   dashed, so the two axes make the cross. Each gate is labelled with its
   planet, number and name, and the cross's full name heads the figure.

     WyrdCross.svg(C, "birth" | "dharma")   one cross
     WyrdCross.pair(C)                      both, side by side (HTML)

   Reads C.crosses (from the server: wyrd/fusion.py brief()) and, for the
   gates, C.natal / C.dharma if C.crosses is older and has none.
   Depends on viz.js (GATE_ORDER, Wyrd.helpers.GATE_NAME).
   ============================================================ */
(() => {
const NAME = () => (window.Wyrd && Wyrd.helpers && Wyrd.helpers.GATE_NAME) || {};
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const f = x => +x.toFixed(1);
const CX = 200, CY = 200, R0 = 112, R1 = 134;
/* the wheel's own zodiac: Aries 0° at the left, counter-clockwise, as on a chart */
const at = (r, lon) => { const a = (180 - lon) * Math.PI / 180; return [f(CX + r * Math.cos(a)), f(CY - r * Math.sin(a))]; };
/* a gate's name on at most two short lines, so a label never runs off the figure */
const wrap = (s, n = 17) => { const w = String(s).split(" "), out = [""];
  for (const x of w) { const l = out[out.length - 1]; if (l && (l + " " + x).length > n && out.length < 2) out.push(x); else out[out.length - 1] = l ? l + " " + x : x; }
  return out; };
const mid = g => norm(302 + GATE_ORDER.indexOf(g) * 5.625 + 2.8125);

function gatesOf(C, which){
  const X = C.crosses || {};
  if (X[which + "Gates"]) return X[which + "Gates"];
  const R = which === "birth" ? C.natal : C.dharma;
  return R ? [R.personality.Sun.gate, R.personality.Earth.gate, R.design.Sun.gate, R.design.Earth.gate] : null;
}

function svg(C, which){
  const G = gatesOf(C, which); if (!G) return "";
  const X = C.crosses || {}, names = NAME();
  const title = X[which] || "", angle = X[which + "Angle"] || "";
  const ROLE = [["☉", "Sun", "conscious"], ["⊕", "Earth", "conscious"], ["☉", "Sun", "unconscious"], ["⊕", "Earth", "unconscious"]];
  /* the 64 cells, the cross's four lit */
  let ring = "";
  GATE_ORDER.forEach((g, i) => {
    const a0 = 302 + i * 5.625, a1 = a0 + 5.625, k = G.indexOf(g);
    const [x0, y0] = at(R1, a0), [x1, y1] = at(R1, a1), [x2, y2] = at(R0, a1), [x3, y3] = at(R0, a0);
    ring += `<path class="xc-cell${k >= 0 ? (k < 2 ? " on p" : " on d") : ""}" d="M${x0} ${y0}A${R1} ${R1} 0 0 0 ${x1} ${y1}L${x2} ${y2}A${R0} ${R0} 0 0 1 ${x3} ${y3}Z"/>`;
  });
  /* the two axes: Sun to Earth, conscious solid and unconscious dashed */
  const axis = (a, b, cls) => { const [x0, y0] = at(R0 - 4, mid(a)), [x1, y1] = at(R0 - 4, mid(b)); return `<line class="xc-axis ${cls}" x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}"/>`; };
  /* each gate: its number in the ring, and a label outside with planet, side and name */
  const labels = G.map((g, k) => {
    const lon = mid(g), [nx, ny] = at((R0 + R1) / 2, lon), [lx, ly] = at(R1 + 14, lon), [tx, ty] = at(R1 + 22, lon);
    const right = tx >= CX, anchor = Math.abs(tx - CX) < 30 ? "middle" : right ? "start" : "end";
    const nm = wrap(names[g] || "", 18), lines = 1 + nm.length;
    const dy = ty < CY - 60 ? -8 - 17 * (lines - 1) : ty > CY + 60 ? 12 : -6;
    return `<text class="xc-n" x="${nx}" y="${f(ny + 4)}">${g}</text>
      <line class="xc-lead" x1="${at(R1, lon)[0]}" y1="${at(R1, lon)[1]}" x2="${lx}" y2="${ly}"/>
      <text class="xc-l" x="${tx}" y="${f(ty + dy)}" text-anchor="${anchor}"><tspan class="xc-pl">${ROLE[k][0]} ${k < 2 ? "" : "design "}${ROLE[k][1]} · ${g}</tspan>
        ${nm.map(l => `<tspan x="${tx}" dy="17" class="xc-gn">${esc(l)}</tspan>`).join("")}</text>`;
  }).join("");
  return `<figure class="xc xc-${which}" aria-label="${esc(title)}: gates ${G[0]}/${G[1]} | ${G[2]}/${G[3]}">
    <figcaption><span class="xc-kind">${which === "birth" ? "Birth cross · Human Design" : "Dharma cross · this system's own"}</span>
      <b>${esc(title)}</b><span class="xc-q">${G[0]}/${G[1]} | ${G[2]}/${G[3]}${angle ? ` · ${esc(angle)}` : ""}</span></figcaption>
    <svg viewBox="-95 -10 590 420" role="img" aria-hidden="true">${ring}<circle class="xc-hub" cx="${CX}" cy="${CY}" r="${R0 - 4}"/>
      ${axis(G[0], G[1], "p")}${axis(G[2], G[3], "d")}<circle class="xc-dot" cx="${CX}" cy="${CY}" r="4"/>${labels}</svg></figure>`;
}

function pair(C){
  if (!gatesOf(C, "birth")) return "";
  return `<div class="xc-pair">${svg(C, "birth")}${C.dharma ? svg(C, "dharma") : ""}</div>
    <p class="xc-key"><span><i class="p"></i>conscious Sun and Earth</span><span><i class="d"></i>unconscious (design) Sun and Earth</span></p>`;
}

window.WyrdCross = { svg, pair };
})();
