'use strict';
/*
 * EasyEDA Pro grid router: Web Worker half (router_worker.js). Written 2026-12-06 for the Silverado Gateway Rev A.
 * router_main.js reads the board through the eda.* API, starts this worker from the uploaded file, and writes the result.
 *
 * Model (all lengths in mm):
 *  - A uniform grid of pitch P over the board on L routing layers. A state is (layer, node) = l * N + j * NX + i.
 *  - Fixed copper (pads, existing tracks and vias, board edge) is rasterised once into per-layer two-label distance
 *    fields: F1 = distance to the nearest fixed copper, FL = that copper's net, F2 = distance to the nearest copper of
 *    any OTHER net. Values are floored to Q and already reduced by (object clearance - CLR0). So a track of radius r of
 *    net b may use a node when (FL == b ? F2 : F1) * Q >= r + CLR0 + delta, for any r.
 *  - delta covers the copper between two legal nodes: the distance to one convex obstacle along a step can dip below
 *    both end values by at most L^2 / 8R (L = step length). DELTA_O / DELTA_D are for orthogonal / diagonal steps.
 *    Vias sit exactly on nodes and need no delta.
 *  - Routed copper is soft. Every routed capsule (track segment or via) adds to per-state conflict counts:
 *      OT, a halo for a signal-width track; OW, a halo for the widest track; OV, a halo for a signal via on any layer.
 *    Wide nets also run exact queries against a spatial hash of routed capsules.
 *  - Negotiated congestion (PathFinder). Each net routes with cost (base + history) * (1 + pf * conflicts). After
 *    each pass, the nets that still overlap are ripped up and rerouted with a larger pf and more history, until none
 *    overlap.
 */

const SQ2 = Math.SQRT2, OCT = SQ2 - 1;
const Q = 0.0025, FCAP = 255, RMAXF = FCAP * Q, CLR0 = 0.127;
const DXI = [1, 1, 0, -1, -1, -1, 0, 1], DYI = [0, 1, 1, 1, 0, -1, -1, -1];

let C = null, EDGE = null, LIDX = {}, ALLM = 0;
let P = 0, NX = 0, NY = 0, N = 0, L = 0, LN = 0, X0 = 0, Y0 = 0;
let F1, F2, FL, HF, NV, OT, OW, OV, HIST, HISTV, G, PAR, GEN, DIR, LEV, TGT;
const DOFF = new Int32Array(8), STEP = new Float64Array(8);
let genStamp = 0, qStamp = 0;
let OBJ = [], NET = [], NETIX = new Map(), CAPS = [], FREECAP = [];
let FH = null, RH = null;
let STOP = false, STATS = {};
let HK = new Float64Array(1 << 20), HV = new Int32Array(1 << 20), HN = 0;
let LASTRUN = null;

const post = (type, data) => postMessage(Object.assign({type}, data || {}));
const log = (msg) => post('log', {msg});
const nxy = (n) => { const i = n % NX; return [X0 + i * P, Y0 + ((n - i) / NX) * P]; };
const yieldNow = () => new Promise((r) => setTimeout(r, 0));

// ------------------------------------------------------------------ geometry
function dPtSeg(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1, vy = y2 - y1, l2 = vx * vx + vy * vy;
  let t = l2 > 0 ? ((px - x1) * vx + (py - y1) * vy) / l2 : 0;
  if (t < 0) t = 0; else if (t > 1) t = 1;
  const ex = x1 + t * vx - px, ey = y1 + t * vy - py;
  return Math.sqrt(ex * ex + ey * ey);
}
function dPtBox(lx, ly, hw, hh) {
  const qx = Math.abs(lx) - hw, qy = Math.abs(ly) - hh;
  if (qx <= 0 && qy <= 0) return qx > qy ? qx : qy;
  const ax = qx > 0 ? qx : 0, ay = qy > 0 ? qy : 0;
  return Math.sqrt(ax * ax + ay * ay);
}
// signed distance from a point to an object's copper (negative or 0 inside)
function dPtObj(px, py, o) {
  if (o.k === 0) return dPtSeg(px, py, o.x1, o.y1, o.x2, o.y2) - o.r;
  const dx = px - o.cx, dy = py - o.cy;
  return dPtBox(dx * o.c + dy * o.s, dy * o.c - dx * o.s, o.hw, o.hh);
}
function orient(ax, ay, bx, by, cx, cy) {
  const v = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
  return v > 1e-12 ? 1 : v < -1e-12 ? -1 : 0;
}
function dSegSeg(ax, ay, bx, by, cx, cy, dx, dy) {
  const o1 = orient(ax, ay, bx, by, cx, cy), o2 = orient(ax, ay, bx, by, dx, dy);
  const o3 = orient(cx, cy, dx, dy, ax, ay), o4 = orient(cx, cy, dx, dy, bx, by);
  if (o1 * o2 < 0 && o3 * o4 < 0) return 0;
  return Math.min(dPtSeg(ax, ay, cx, cy, dx, dy), dPtSeg(bx, by, cx, cy, dx, dy),
    dPtSeg(cx, cy, ax, ay, bx, by), dPtSeg(dx, dy, ax, ay, bx, by));
}
function clipBox(ax, ay, bx, by, hw, hh) {   // does segment a-b touch the box [-hw,hw]x[-hh,hh]?
  let t0 = 0, t1 = 1;
  const dx = bx - ax, dy = by - ay;
  const pp = [-dx, dx, -dy, dy], qq = [ax + hw, hw - ax, ay + hh, hh - ay];
  for (let k = 0; k < 4; k++) {
    const p = pp[k], q = qq[k];
    if (p === 0) { if (q < 0) return false; continue; }
    const r = q / p;
    if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; } else { if (r < t0) return false; if (r < t1) t1 = r; }
  }
  return true;
}
// distance from a segment (centre line) to an object's copper (0 if they touch)
function dSegObj(x1, y1, x2, y2, o) {
  if (o.k === 0) return Math.max(0, dSegSeg(x1, y1, x2, y2, o.x1, o.y1, o.x2, o.y2) - o.r);
  const ax = (x1 - o.cx) * o.c + (y1 - o.cy) * o.s, ay = (y1 - o.cy) * o.c - (x1 - o.cx) * o.s;
  const bx = (x2 - o.cx) * o.c + (y2 - o.cy) * o.s, by = (y2 - o.cy) * o.c - (x2 - o.cx) * o.s;
  if (clipBox(ax, ay, bx, by, o.hw, o.hh)) return 0;
  let d = Math.min(dPtBox(ax, ay, o.hw, o.hh), dPtBox(bx, by, o.hw, o.hh));
  for (let sx = -1; sx <= 1; sx += 2) for (let sy = -1; sy <= 1; sy += 2) {
    const v = dPtSeg(sx * o.hw, sy * o.hh, ax, ay, bx, by);
    if (v < d) d = v;
  }
  return d;
}
function edgeDist(x, y) {   // distance to the board edge (rounded rectangle), positive inside
  const E = EDGE, cx = (E.x0 + E.x1) / 2, cy = (E.y0 + E.y1) / 2;
  const qx = Math.abs(x - cx) - ((E.x1 - E.x0) / 2 - E.r), qy = Math.abs(y - cy) - ((E.y1 - E.y0) / 2 - E.r);
  const ax = qx > 0 ? qx : 0, ay = qy > 0 ? qy : 0;
  return -(Math.sqrt(ax * ax + ay * ay) + Math.min(Math.max(qx, qy), 0) - E.r);
}
function capShape(x1, y1, x2, y2, r) {
  return {k: 0, x1, y1, x2, y2, r, cx: (x1 + x2) / 2, cy: (y1 + y2) / 2,
    bb: [Math.min(x1, x2) - r, Math.min(y1, y2) - r, Math.max(x1, x2) + r, Math.max(y1, y2) + r]};
}
function rectShape(cx, cy, w, h, rot) {
  const a = rot * Math.PI / 180;
  let c = Math.cos(a), s = Math.sin(a);
  if (Math.abs(c) < 1e-12) c = 0; if (Math.abs(s) < 1e-12) s = 0;
  const hw = w / 2, hh = h / 2, ex = Math.abs(c) * hw + Math.abs(s) * hh, ey = Math.abs(s) * hw + Math.abs(c) * hh;
  return {k: 1, cx, cy, hw, hh, c, s, bb: [cx - ex, cy - ey, cx + ex, cy + ey]};
}
function rectEdges(o) {
  const pts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([sx, sy]) =>
    [o.cx + sx * o.hw * o.c - sy * o.hh * o.s, o.cy + sx * o.hw * o.s + sy * o.hh * o.c]);
  return [0, 1, 2, 3].map((k) => [pts[k][0], pts[k][1], pts[(k + 1) % 4][0], pts[(k + 1) % 4][1]]);
}
function touches(A, B) {   // do two objects' copper touch on a shared layer?
  if (!(A.lm & B.lm)) return false;
  if (A.bb[0] > B.bb[2] + 1e-3 || B.bb[0] > A.bb[2] + 1e-3 || A.bb[1] > B.bb[3] + 1e-3 || B.bb[1] > A.bb[3] + 1e-3) return false;
  if (A.k === 0) return dSegObj(A.x1, A.y1, A.x2, A.y2, B) - A.r <= 1e-3;
  if (B.k === 0) return dSegObj(B.x1, B.y1, B.x2, B.y2, A) - B.r <= 1e-3;
  if (dPtObj(A.cx, A.cy, B) <= 0 || dPtObj(B.cx, B.cy, A) <= 0) return true;
  for (const e of rectEdges(A)) if (dSegObj(e[0], e[1], e[2], e[3], B) <= 1e-3) return true;
  return false;
}

// ------------------------------------------------------------------ spatial hash
function mkHash(cell) {
  const hx = Math.ceil((EDGE.x1 - X0) / cell) + 2, hy = Math.ceil((EDGE.y1 - Y0) / cell) + 2;
  return {cell, hx, hy, b: new Array(hx * hy)};
}
function hRange(H, x0, y0, x1, y1) {
  const c = H.cell;
  return [Math.max(0, Math.floor((x0 - X0) / c)), Math.max(0, Math.floor((y0 - Y0) / c)),
    Math.min(H.hx - 1, Math.floor((x1 - X0) / c)), Math.min(H.hy - 1, Math.floor((y1 - Y0) / c))];
}
function hIns(H, id, bb) {
  const r = hRange(H, bb[0], bb[1], bb[2], bb[3]);
  for (let y = r[1]; y <= r[3]; y++) for (let x = r[0]; x <= r[2]; x++) { const k = y * H.hx + x; (H.b[k] || (H.b[k] = [])).push(id); }
}
function hDel(H, id, bb) {
  const r = hRange(H, bb[0], bb[1], bb[2], bb[3]);
  for (let y = r[1]; y <= r[3]; y++) for (let x = r[0]; x <= r[2]; x++) {
    const a = H.b[y * H.hx + x]; if (!a) continue;
    const q = a.indexOf(id); if (q >= 0) { a[q] = a[a.length - 1]; a.pop(); }
  }
}
function hEach(H, x0, y0, x1, y1, fn) {   // fn(id) returning true stops the walk
  const r = hRange(H, x0, y0, x1, y1);
  for (let y = r[1]; y <= r[3]; y++) for (let x = r[0]; x <= r[2]; x++) {
    const a = H.b[y * H.hx + x]; if (!a) continue;
    for (let q = 0; q < a.length; q++) if (fn(a[q])) return true;
  }
  return false;
}

// ------------------------------------------------------------------ heap
function hpush(k, v) {
  if (HN >= HK.length) {
    const k2 = new Float64Array(HK.length * 2); k2.set(HK); HK = k2;
    const v2 = new Int32Array(HV.length * 2); v2.set(HV); HV = v2;
  }
  let i = HN++;
  while (i > 0) { const p = (i - 1) >> 1; if (HK[p] <= k) break; HK[i] = HK[p]; HV[i] = HV[p]; i = p; }
  HK[i] = k; HV[i] = v;
}
function hpop() {
  const v = HV[0], k = HK[--HN], x = HV[HN];
  let i = 0;
  for (;;) {
    let c = 2 * i + 1; if (c >= HN) break;
    if (c + 1 < HN && HK[c + 1] < HK[c]) c++;
    if (HK[c] >= k) break;
    HK[i] = HK[c]; HV[i] = HV[c]; i = c;
  }
  HK[i] = k; HV[i] = x;
  return v;
}

// ------------------------------------------------------------------ init: objects, fields, islands
function netIndex(name) { return name && NETIX.has(name) ? NETIX.get(name) : -1; }
function addPad(p) {
  const lm = p.layer === 12 ? ALLM : (LIDX[p.layer] !== undefined ? 1 << LIDX[p.layer] : 0);
  if (!lm) return;
  let o;
  if (p.shape === 'RECT' || p.shape === 'POLYGON') o = rectShape(p.x, p.y, p.w, p.h, p.rot);
  else {   // ELLIPSE (circle, or a capsule enclosing the ellipse) and OVAL
    const a = p.rot * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    if (Math.abs(p.w - p.h) < 1e-6) o = capShape(p.x, p.y, p.x, p.y, p.w / 2);
    else if (p.w > p.h) { const t = (p.w - p.h) / 2; o = capShape(p.x - c * t, p.y - s * t, p.x + c * t, p.y + s * t, p.h / 2); }
    else { const t = (p.h - p.w) / 2; o = capShape(p.x + s * t, p.y - c * t, p.x - s * t, p.y + c * t, p.w / 2); }
  }
  Object.assign(o, {net: netIndex(p.net), lm, clr: CLR0, kind: 'pad', smd: p.layer !== 12, hole: p.hole ? p.hole / 2 : 0,
    hx: p.x, hy: p.y, cx: p.x, cy: p.y, minDim: Math.min(p.w, p.h), name: p.des + '.' + p.num});
  OBJ.push(o);
}
function addTrack(t) {
  if (LIDX[t.layer] === undefined) return;
  const o = capShape(t.x1, t.y1, t.x2, t.y2, t.w / 2);
  Object.assign(o, {net: netIndex(t.net), lm: 1 << LIDX[t.layer], clr: CLR0, kind: 'trk', hole: 0, minDim: t.w, name: 'trk'});
  OBJ.push(o);
}
function addVia(v) {
  const o = capShape(v.x, v.y, v.x, v.y, v.dia / 2);
  Object.assign(o, {net: netIndex(v.net), lm: ALLM, clr: CLR0, kind: 'via', hole: v.drill / 2, hx: v.x, hy: v.y, minDim: v.dia, name: 'via'});
  OBJ.push(o);
}
function fupd(s, dq, lab) {
  if (FL[s] === lab) { if (dq < F1[s]) F1[s] = dq; }
  else if (dq < F1[s]) { F2[s] = F1[s]; F1[s] = dq; FL[s] = lab; }
  else if (dq < F2[s]) F2[s] = dq;
}
function nodeRange(x0, y0, x1, y1) {
  return [Math.max(0, Math.floor((x0 - X0) / P)), Math.max(0, Math.floor((y0 - Y0) / P)),
    Math.min(NX - 1, Math.ceil((x1 - X0) / P)), Math.min(NY - 1, Math.ceil((y1 - Y0) / P))];
}
function rasterObj(o) {
  const lab = o.net >= 0 ? o.net : -2, extra = o.clr - CLR0, ext = RMAXF + extra;
  const r = nodeRange(o.bb[0] - ext, o.bb[1] - ext, o.bb[2] + ext, o.bb[3] + ext);
  for (let j = r[1]; j <= r[3]; j++) {
    const y = Y0 + j * P;
    for (let i = r[0]; i <= r[2]; i++) {
      const d = dPtObj(X0 + i * P, y, o) - extra;
      if (d >= RMAXF) continue;
      const dq = d <= 0 ? 0 : Math.floor(d / Q), n = j * NX + i;
      for (let l = 0; l < L; l++) if (o.lm & (1 << l)) fupd(l * N + n, dq, lab);
    }
  }
}
function buildFields() {
  F1 = new Uint8Array(LN).fill(FCAP); F2 = new Uint8Array(LN).fill(FCAP); FL = new Int16Array(LN).fill(-32768);
  HF = new Uint8Array(N).fill(FCAP); NV = new Uint8Array(N);
  const eExtra = C.edgeClr - CLR0;
  for (let j = 0; j < NY; j++) {
    const y = Y0 + j * P;
    for (let i = 0; i < NX; i++) {
      const d = edgeDist(X0 + i * P, y) - eExtra;
      if (d >= RMAXF) continue;
      const dq = d <= 0 ? 0 : Math.floor(d / Q), n = j * NX + i;
      for (let l = 0; l < L; l++) fupd(l * N + n, dq, -1);
    }
  }
  for (const o of OBJ) rasterObj(o);
  for (const o of OBJ) {
    if (o.hole > 0) {
      const R = o.hole + RMAXF, r = nodeRange(o.hx - R, o.hy - R, o.hx + R, o.hy + R);
      for (let j = r[1]; j <= r[3]; j++) for (let i = r[0]; i <= r[2]; i++) {
        const d = Math.hypot(X0 + i * P - o.hx, Y0 + j * P - o.hy) - o.hole;
        if (d >= RMAXF) continue;
        const dq = d <= 0 ? 0 : Math.floor(d / Q), n = j * NX + i;
        if (dq < HF[n]) HF[n] = dq;
      }
    }
    if (o.kind === 'pad' && o.smd) {   // no via in or touching an SMD pad (of any net)
      const R = C.nvR, r = nodeRange(o.bb[0] - R, o.bb[1] - R, o.bb[2] + R, o.bb[3] + R);
      for (let j = r[1]; j <= r[3]; j++) for (let i = r[0]; i <= r[2]; i++) if (dPtObj(X0 + i * P, Y0 + j * P, o) < R) NV[j * NX + i] = 1;
    }
  }
}
function buildIslands(rats) {
  for (let k = 0; k < OBJ.length; k++) { const o = OBJ[k]; if (o.net >= 0) NET[o.net].objs.push(k); }
  const mism = [];
  let need = 0;
  for (const nt of NET) {
    const ob = nt.objs, m = ob.length, par = new Int32Array(m);
    for (let a = 0; a < m; a++) par[a] = a;
    const find = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; };
    for (let a = 0; a < m; a++) for (let c = a + 1; c < m; c++) {
      if (find(a) === find(c)) continue;
      if (touches(OBJ[ob[a]], OBJ[ob[c]])) par[find(a)] = find(c);
    }
    const grp = new Map();
    for (let a = 0; a < m; a++) { const r = find(a); if (!grp.has(r)) grp.set(r, []); grp.get(r).push(ob[a]); }
    let groups = [...grp.values()];
    if (nt.plane) {   // everything with a via or a through-hole pad reaches the plane: one island; the rest are separate
      const sup = [], rest = [];
      for (const g of groups) {
        if (g.some((k) => OBJ[k].kind === 'via' || (OBJ[k].kind === 'pad' && !OBJ[k].smd))) sup.push(...g); else rest.push(g);
      }
      groups = (sup.length ? [sup] : []).concat(rest);
    }
    nt.islands = groups.map((objs) => ({objs, states: null, objOf: null, box: null}));
    const want = rats[nt.name] || 0;
    if (nt.islands.length - 1 !== want) mism.push(nt.name + ' ' + (nt.islands.length - 1) + '/' + want);
    need += nt.islands.length - 1;
  }
  STATS.connections = need;
  STATS.mismatch = mism;
}
function padOverlaps() {   // sanity check of pad shapes: copper of different nets must not touch
  const bad = [];
  OBJ.forEach((A, a) => {
    if (A.kind !== 'pad') return;
    hEach(FH, A.bb[0], A.bb[1], A.bb[2], A.bb[3], (b) => {
      if (b <= a) return false;
      const B = OBJ[b];
      if (B.kind !== 'pad' || (A.net === B.net && A.net >= 0)) return false;
      if (touches(A, B)) bad.push(A.name + '~' + B.name);
      return false;
    });
  });
  return bad;
}
function setupNet(nt) {
  const lev = nt.lev, nl = lev.length;
  nt.wide = nl > 1 || lev[0] > C.r0 * 2 + 1e-9;
  nt.thrO = lev.map((w) => Math.ceil((w / 2 + CLR0 + C.deltaO) / Q));
  nt.thrD = lev.map((w) => Math.ceil((w / 2 + CLR0 + C.deltaD) / Q));
  nt.levMult = lev.map((w) => Math.pow(lev[0] / w, C.levPow));
  nt.thrV = Math.ceil((nt.via.dia / 2 + CLR0) / Q);
  nt.thrH = Math.ceil((nt.via.drill / 2 + C.holeGap) / Q);
}
function ensureStates(nt) {
  const thr = nt.thrO[nt.lev.length - 1], b = nt.idx;
  for (const isl of nt.islands) {
    if (isl.states) continue;
    const objOf = new Map(), box = [1e9, 1e9, -1e9, -1e9];
    for (const k of isl.objs) {
      const o = OBJ[k];
      box[0] = Math.min(box[0], o.bb[0]); box[1] = Math.min(box[1], o.bb[1]); box[2] = Math.max(box[2], o.bb[2]); box[3] = Math.max(box[3], o.bb[3]);
      const r = nodeRange(o.bb[0], o.bb[1], o.bb[2], o.bb[3]);
      for (let j = r[1]; j <= r[3]; j++) for (let i = r[0]; i <= r[2]; i++) {
        if (dPtObj(X0 + i * P, Y0 + j * P, o) > 1e-9) continue;
        const n = j * NX + i;
        for (let l = 0; l < L; l++) {
          if (!(o.lm & (1 << l))) continue;
          const s = l * N + n;
          if ((FL[s] === b ? F2[s] : F1[s]) < thr) continue;
          if (!objOf.has(s) || OBJ[objOf.get(s)].kind === 'trk') objOf.set(s, k);
        }
      }
    }
    isl.objOf = objOf; isl.states = Int32Array.from(objOf.keys()); isl.box = box;
  }
}
function init(board, cfg) {
  C = cfg; EDGE = board.edge;
  P = C.pitch; L = C.layers.length; ALLM = (1 << L) - 1;
  LIDX = {}; C.layers.forEach((id, k) => { LIDX[id] = k; });
  X0 = board.ox; Y0 = board.oy;
  NX = Math.floor((EDGE.x1 - X0) / P + 1e-6) + 1; NY = Math.floor((EDGE.y1 - Y0) / P + 1e-6) + 1;
  N = NX * NY; LN = N * L;
  for (let d = 0; d < 8; d++) { DOFF[d] = DXI[d] + DYI[d] * NX; STEP[d] = (d & 1) ? P * SQ2 : P; }
  C.ldfS = Float64Array.from(C.ldfSig.flat()); C.ldfW = Float64Array.from(C.ldfWide.flat()); C.turnA = Float64Array.from(C.turn);
  NET = []; NETIX = new Map();
  for (const name of board.nets) {
    const cls = C.netClass[name] || 'sig', k = NET.length;
    const nt = {name, idx: k, cls, lev: C.levels[cls], via: C.vias[cls], objs: [], islands: [], plane: C.planeNets.includes(name),
      paths: [], route: null, failed: 0, limit: false};
    setupNet(nt);
    NET.push(nt); NETIX.set(name, k);
  }
  OBJ = [];
  for (const p of board.pads) addPad(p);
  for (const t of board.tracks) addTrack(t);
  for (const v of board.vias) addVia(v);
  FH = mkHash(1.0); OBJ.forEach((o, k) => hIns(FH, k, o.bb));
  RH = mkHash(1.0); CAPS = []; FREECAP = [];
  const t0 = Date.now();
  OT = new Uint16Array(LN); OW = new Uint16Array(LN); OV = new Uint16Array(N);
  HIST = new Float32Array(LN); HISTV = new Float32Array(N);
  G = new Float32Array(LN); PAR = new Int32Array(LN); GEN = new Uint16Array(LN); DIR = new Uint8Array(LN);
  LEV = new Uint8Array(LN); TGT = new Uint8Array(LN);
  buildFields();
  STATS = {grid: NX + 'x' + NY + 'x' + L, objs: OBJ.length, fieldMs: Date.now() - t0};
  buildIslands(board.rats || {});
  STATS.padOverlaps = padOverlaps().slice(0, 20);
  STATS.nets = NET.filter((nt) => nt.islands.length > 1).length;
}

// ------------------------------------------------------------------ routed copper
function haloCap(c, sg) {
  const rT = c.r + C.r0 + (c.via ? CLR0 : C.clrTT) + C.deltaH;
  const rW = c.r + C.rWmax + CLR0 + C.deltaH;
  const rV = c.r + C.rVsig + CLR0;
  const R = rW > rV ? rW : rV;
  const r = nodeRange(Math.min(c.x1, c.x2) - R, Math.min(c.y1, c.y2) - R, Math.max(c.x1, c.x2) + R, Math.max(c.y1, c.y2) + R);
  for (let j = r[1]; j <= r[3]; j++) {
    const y = Y0 + j * P;
    for (let i = r[0]; i <= r[2]; i++) {
      const d = dPtSeg(X0 + i * P, y, c.x1, c.y1, c.x2, c.y2);
      if (d >= R) continue;
      const n = j * NX + i;
      if (d < rV) OV[n] += sg;
      if (d < rW) for (let l = 0; l < L; l++) if (c.lm & (1 << l)) { const s = l * N + n; OW[s] += sg; if (d < rT) OT[s] += sg; }
    }
  }
}
function newCap(net, lm, x1, y1, x2, y2, r, via, hole) {
  const id = FREECAP.length ? FREECAP.pop() : CAPS.length;
  const c = {net, lm, x1, y1, x2, y2, r, via, hole, alive: true, qs: 0,
    bb: [Math.min(x1, x2) - r, Math.min(y1, y2) - r, Math.max(x1, x2) + r, Math.max(y1, y2) + r]};
  CAPS[id] = c; hIns(RH, id, c.bb); haloCap(c, 1);
  return id;
}
function delCap(id) { const c = CAPS[id]; haloCap(c, -1); hDel(RH, id, c.bb); c.alive = false; FREECAP.push(id); }
// routed capsules of other nets on layers lm closer than the clearance to a point copper of radius r
function countRouted(x, y, lm, r, b, isVia) {
  const H = RH, cell = H.cell, R = r + C.rWmax + CLR0 + 0.05;
  const a0 = Math.max(0, Math.floor((x - R - X0) / cell)), a1 = Math.min(H.hx - 1, Math.floor((x + R - X0) / cell));
  const b0 = Math.max(0, Math.floor((y - R - Y0) / cell)), b1 = Math.min(H.hy - 1, Math.floor((y + R - Y0) / cell));
  qStamp++;
  let cnt = 0;
  for (let yy = b0; yy <= b1; yy++) for (let xx = a0; xx <= a1; xx++) {
    const arr = H.b[yy * H.hx + xx]; if (!arr) continue;
    for (let q = 0; q < arr.length; q++) {
      const c = CAPS[arr[q]];
      if (c.qs === qStamp) continue; c.qs = qStamp;
      if (c.net === b || !(c.lm & lm)) continue;
      const lim = r + c.r + ((c.via || isVia) ? CLR0 : C.clrTT) + (isVia ? 0 : C.deltaD);
      if (dPtSeg(x, y, c.x1, c.y1, c.x2, c.y2) < lim) cnt++;
    }
  }
  return cnt;
}
// exact check of one segment of net b against fixed copper and routed copper of other nets
function segClear(b, lm, x1, y1, x2, y2, w, skipRouted) {
  const r = w / 2, R = r + 0.6;
  const x0 = Math.min(x1, x2) - R, y0 = Math.min(y1, y2) - R, xa = Math.max(x1, x2) + R, ya = Math.max(y1, y2) + R;
  if (hEach(FH, x0, y0, xa, ya, (id) => {
    const o = OBJ[id];
    if ((o.net === b && b >= 0) || !(o.lm & lm)) return false;
    return dSegObj(x1, y1, x2, y2, o) < r + o.clr - 1e-9;
  })) return false;
  if (skipRouted) return true;
  return !hEach(RH, x0, y0, xa, ya, (id) => {
    const c = CAPS[id];
    if (!c.alive || c.net === b || !(c.lm & lm)) return false;
    return dSegSeg(x1, y1, x2, y2, c.x1, c.y1, c.x2, c.y2) < r + c.r + (c.via ? CLR0 : C.clrTT) - 1e-9;
  });
}

// ------------------------------------------------------------------ search
function fixLevel(nt, s) {
  const fv = FL[s] === nt.idx ? F2[s] : F1[s], t = nt.thrO;
  for (let k = 0; k < t.length; k++) if (fv >= t[k]) return k;
  return t.length - 1;
}
function astar(nt, srcs, tgts, boxes, pf) {
  if (++genStamp > 32767) { GEN.fill(0); genStamp = 1; }
  const gs = genStamp, cl = gs | 32768, b = nt.idx, wide = nt.wide, nl = nt.lev.length;
  const thrO = nt.thrO, thrD = nt.thrD, lmul = nt.levMult, thrO0 = thrO[0], thrD0 = thrD[0];
  const ldf = wide ? C.ldfW : C.ldfS, turn = C.turnA, hw = C.hWeight;
  const viaOK = nt.via.cost > 0, viaC = nt.via.cost, thrV = nt.thrV, thrH = nt.thrH, viaR = nt.via.dia / 2;
  const nb = boxes.length, BX = new Float64Array(nb * 4);
  for (let q = 0; q < nb; q++) { const bb = boxes[q]; BX[q * 4] = bb[0]; BX[q * 4 + 1] = bb[1]; BX[q * 4 + 2] = bb[2]; BX[q * 4 + 3] = bb[3]; }
  const heur = (n) => {
    const i = n % NX, x = X0 + i * P, y = Y0 + ((n - i) / NX) * P;
    let best = 1e18;
    for (let q = 0; q < nb; q++) {
      const o = q * 4;
      let dx = BX[o] - x; if (dx < 0) { dx = x - BX[o + 2]; if (dx < 0) dx = 0; }
      let dy = BX[o + 1] - y; if (dy < 0) { dy = y - BX[o + 3]; if (dy < 0) dy = 0; }
      const h = dx > dy ? dx + OCT * dy : dy + OCT * dx;
      if (h < best) best = h;
    }
    return best * hw;
  };
  for (const arr of tgts) for (let k = 0; k < arr.length; k++) TGT[arr[k]] = 1;
  HN = 0;
  for (let k = 0; k < srcs.length; k++) {
    const s = srcs[k];
    if (GEN[s] === gs) continue;
    G[s] = 0; PAR[s] = -1; DIR[s] = 8; GEN[s] = gs;
    if (wide) LEV[s] = fixLevel(nt, s);
    hpush(heur(s % N), s);
  }
  let found = -1, exp = 0;
  const maxExp = C.maxExp;
  nt.limitHit = false;
  while (HN > 0) {
    const s = hpop();
    if (GEN[s] === cl) continue;
    GEN[s] = cl;
    if (TGT[s]) { found = s; break; }
    if (++exp > maxExp) { nt.limitHit = true; break; }
    const l = (s / N) | 0, n = s - l * N, i = n % NX, j = (n - i) / NX;
    const gS = G[s], d0 = DIR[s], fS = FL[s] === b ? F2[s] : F1[s];
    for (let d = 0; d < 8; d++) {
      const ii = i + DXI[d], jj = j + DYI[d];
      if (ii < 0 || ii >= NX || jj < 0 || jj >= NY) continue;
      const t = s + DOFF[d];
      if (GEN[t] === cl) continue;
      const fT = FL[t] === b ? F2[t] : F1[t];
      let c, k = 0;
      if (!wide) {
        if (d & 1) { if (fT < thrD0 || fS < thrD0) continue; } else if (fT < thrO0) continue;
        c = (STEP[d] * ldf[l * 8 + d] + HIST[t]) * (1 + pf * OT[t]);
      } else {
        k = -1;
        const th = (d & 1) ? thrD : thrO;
        for (let q = 0; q < nl; q++) if (fT >= th[q] && fS >= th[q]) { k = q; break; }
        if (k < 0) continue;
        let cnt = 0;
        if (OW[t]) {
          const x = X0 + ii * P, y = Y0 + jj * P, m = 1 << l;
          cnt = countRouted(x, y, m, nt.lev[k] / 2, b, false);
          if (cnt && k < nl - 1) { const c2 = countRouted(x, y, m, nt.lev[nl - 1] / 2, b, false); if (c2 < cnt) { cnt = c2; k = nl - 1; } }
        }
        c = (STEP[d] * ldf[l * 8 + d] * lmul[k] + HIST[t]) * (1 + pf * cnt);
      }
      if (d0 < 8) c += turn[(d - d0) & 7];
      const ng = gS + c;
      if (GEN[t] !== gs || ng < G[t]) {
        G[t] = ng; PAR[t] = s; DIR[t] = d; GEN[t] = gs;
        if (wide) LEV[t] = k;
        hpush(ng + heur(n + DOFF[d]), t);
      }
    }
    if (viaOK && !NV[n] && HF[n] >= thrH) {
      let ok = true;
      for (let q = 0; q < L; q++) { const u = q * N + n; if ((FL[u] === b ? F2[u] : F1[u]) < thrV) { ok = false; break; } }
      if (ok) {
        let cnt;
        if (!wide) cnt = OV[n];
        else {
          cnt = 0;
          for (let q = 0; q < L; q++) if (OW[q * N + n]) { cnt = countRouted(X0 + i * P, Y0 + j * P, ALLM, viaR, b, true); break; }
        }
        const ng = gS + (viaC + HISTV[n]) * (1 + pf * cnt);
        const hS = heur(n);
        for (let q = 0; q < L; q++) {
          if (q === l) continue;
          const t = q * N + n;
          if (GEN[t] === cl) continue;
          if (GEN[t] !== gs || ng < G[t]) {
            G[t] = ng; PAR[t] = s; DIR[t] = 8; GEN[t] = gs;
            if (wide) LEV[t] = fixLevel(nt, t);
            hpush(ng + hS, t);
          }
        }
      }
    }
  }
  for (const arr of tgts) for (let k = 0; k < arr.length; k++) TGT[arr[k]] = 0;
  nt.lastExp = exp;
  return found;
}
function backtrack(e) {
  const out = [];
  for (let s = e; s >= 0; s = PAR[s]) out.push(s);
  return out.reverse();
}
function routeNet(nt, pf) {
  const isl = nt.islands, m = isl.length;
  let root = 0;
  for (let k = 1; k < m; k++) if (isl[k].states.length > isl[root].states.length) root = k;
  const tree = Array.from(isl[root].states), treeObj = new Map(isl[root].objOf), rem = new Set(), sIsl = new Map();
  let failed = 0;
  for (let k = 0; k < m; k++) { if (k === root) continue; if (!isl[k].states.length) { failed++; continue; } rem.add(k); }
  for (const k of rem) for (const s of isl[k].states) sIsl.set(s, k);
  const paths = [], saved = [], hr = nt.via.drill / 2;
  nt.limit = false;
  while (rem.size) {
    const ks = [...rem];
    const end = astar(nt, tree, ks.map((k) => isl[k].states), ks.map((k) => isl[k].box), pf);
    if (end < 0) { failed += rem.size; nt.limit = nt.limitHit; break; }
    const k = sIsl.get(end), states = backtrack(end);
    const lev = nt.wide ? Uint8Array.from(states, (s) => LEV[s]) : null;
    paths.push({states, lev, o0: treeObj.has(states[0]) ? treeObj.get(states[0]) : -1, o1: isl[k].objOf.get(end)});
    for (const s of states) tree.push(s);
    // A new via is copper on every layer, so later branches may start from it on any layer. Its hole goes into the
    // hole field until this net is finished, so the net's next vias keep the hole-to-hole gap from it.
    for (let q = 1; q < states.length; q++) {
      const a = states[q - 1], la = (a / N) | 0;
      if (la === ((states[q] / N) | 0)) continue;
      const n = a - la * N;
      for (let l = 0; l < L; l++) tree.push(l * N + n);
      const [vx, vy] = nxy(n), R = hr + RMAXF, r = nodeRange(vx - R, vy - R, vx + R, vy + R);
      for (let j = r[1]; j <= r[3]; j++) for (let i = r[0]; i <= r[2]; i++) {
        const d = Math.hypot(X0 + i * P - vx, Y0 + j * P - vy) - hr;
        if (d >= RMAXF) continue;
        const dq = d <= 0 ? 0 : Math.floor(d / Q), nn = j * NX + i;
        if (dq < HF[nn]) { saved.push(nn, HF[nn]); HF[nn] = dq; }
      }
    }
    for (const [s, o] of isl[k].objOf) { tree.push(s); treeObj.set(s, o); sIsl.delete(s); }
    rem.delete(k);
  }
  for (let q = saved.length - 2; q >= 0; q -= 2) HF[saved[q]] = saved[q + 1];
  nt.paths = paths; nt.failed = failed;
}
function dirOf(na, nb) {
  const ia = na % NX, ib = nb % NX, dx = ib - ia, dy = (nb - ib) / NX - (na - ia) / NX;
  for (let d = 0; d < 8; d++) if (DXI[d] === dx && DYI[d] === dy) return d;
  return -1;
}
function pathGeom(nt, p) {
  const S = p.states, segs = [], vias = [];
  let cur = null;
  for (let k = 1; k < S.length; k++) {
    const a = S[k - 1], bb = S[k], la = (a / N) | 0, lb = (bb / N) | 0, na = a - la * N, nb = bb - lb * N;
    if (la !== lb) {
      if (cur) { segs.push(cur); cur = null; }
      const [x, y] = nxy(na); vias.push({x, y, n: na});
      continue;
    }
    const d = dirOf(na, nb), w = nt.wide ? nt.lev[p.lev[k]] : nt.lev[0];
    const [x2, y2] = nxy(nb);
    if (cur && cur.l === la && cur.d === d && cur.w === w) { cur.x2 = x2; cur.y2 = y2; }
    else { if (cur) segs.push(cur); const [x1, y1] = nxy(na); cur = {l: la, d, w, x1, y1, x2, y2}; }
  }
  if (cur) segs.push(cur);
  return {segs, vias};
}
function stubFor(nt, s, o, w) {
  if (o.kind === 'trk') return null;
  const l = (s / N) | 0, [x, y] = nxy(s - l * N);
  if (Math.hypot(o.cx - x, o.cy - y) < 0.01) return null;
  for (const ww of [Math.min(w, Math.max(o.minDim, nt.lev[nt.lev.length - 1])), nt.lev[nt.lev.length - 1]]) {
    if (segClear(nt.idx, 1 << l, x, y, o.cx, o.cy, ww, false)) return {l, d: -1, w: ww, x1: x, y1: y, x2: o.cx, y2: o.cy, stub: true};
  }
  return null;
}
function commit(nt) {
  const caps = [], segs = [], vias = [], b = nt.idx;
  for (const p of nt.paths) {
    const g = pathGeom(nt, p);
    for (const sg of g.segs) { caps.push(newCap(b, 1 << sg.l, sg.x1, sg.y1, sg.x2, sg.y2, sg.w / 2, false, 0)); segs.push(sg); }
    for (const v of g.vias) { caps.push(newCap(b, ALLM, v.x, v.y, v.x, v.y, nt.via.dia / 2, true, nt.via.drill / 2)); vias.push(v); }
  }
  for (const p of nt.paths) {
    const S = p.states, last = S.length - 1;
    const wAt = (k) => nt.wide ? nt.lev[p.lev[Math.max(1, Math.min(k, last))]] : nt.lev[0];
    for (const [s, oi, w] of [[S[0], p.o0, wAt(1)], [S[last], p.o1, wAt(last)]]) {
      if (oi === undefined || oi < 0) continue;
      const sg = stubFor(nt, s, OBJ[oi], w);
      if (sg) { caps.push(newCap(b, 1 << sg.l, sg.x1, sg.y1, sg.x2, sg.y2, sg.w / 2, false, 0)); segs.push(sg); }
    }
  }
  nt.route = {caps, segs, vias};
}
function ripup(nt) {
  if (!nt.route) return;
  for (const id of nt.route.caps) delCap(id);
  nt.route = null;
}
// states of net nt that overlap routed copper of other nets (via nodes returned as -1 - node)
function conflicts(nt) {
  const out = [];
  if (!nt.route) return out;
  for (const id of nt.route.caps) haloCap(CAPS[id], -1);
  const b = nt.idx;
  for (const p of nt.paths) {
    const S = p.states, last = S.length - 1;
    for (let k = 0; k <= last; k++) {
      const s = S[k];
      if (!nt.wide) { if (OT[s] > 0) out.push(s); continue; }
      if (!OW[s]) continue;
      const li = k === 0 ? p.lev[Math.min(1, last)] : k === last ? p.lev[k] : Math.min(p.lev[k], p.lev[k + 1]);
      const l = (s / N) | 0, [x, y] = nxy(s - l * N);
      if (countRouted(x, y, 1 << l, nt.lev[li] / 2, b, false) > 0) out.push(s);
    }
  }
  for (const v of nt.route.vias) {
    if (!nt.wide) { if (OV[v.n] > 0) out.push(-1 - v.n); continue; }
    let any = false;
    for (let l = 0; l < L; l++) if (OW[l * N + v.n]) any = true;
    if (any && countRouted(v.x, v.y, ALLM, nt.via.dia / 2, b, true) > 0) out.push(-1 - v.n);
  }
  for (const sg of nt.route.segs) {
    if (!sg.stub) continue;
    if (!segClear(b, 1 << sg.l, sg.x1, sg.y1, sg.x2, sg.y2, sg.w, false)) {
      const i = Math.round((sg.x1 - X0) / P), j = Math.round((sg.y1 - Y0) / P);
      out.push(sg.l * N + j * NX + i);
    }
  }
  for (const id of nt.route.caps) haloCap(CAPS[id], 1);
  return out;
}

// ------------------------------------------------------------------ driver
function hpwl(nt) {
  const bx = [1e9, 1e9, -1e9, -1e9];
  for (const isl of nt.islands) for (const k of isl.objs) { const o = OBJ[k]; bx[0] = Math.min(bx[0], o.cx); bx[1] = Math.min(bx[1], o.cy); bx[2] = Math.max(bx[2], o.cx); bx[3] = Math.max(bx[3], o.cy); }
  return (bx[2] - bx[0]) + (bx[3] - bx[1]);
}
async function route(opts) {
  const t0 = Date.now();
  const only = opts.only ? new Set(opts.only) : null;
  const list = NET.filter((nt) => nt.islands.length > 1 && (!only || only.has(nt.name)));
  for (const nt of list) { ensureStates(nt); nt.hp = hpwl(nt); }
  const clsRank = {w080: 0, w060: 1, w040: 2, w030: 3, sig: 4};
  list.sort((a, b) => (clsRank[a.cls] - clsRank[b.cls]) || (a.hp - b.hp));
  let pf = opts.pf0 !== undefined ? opts.pf0 : C.pf0;
  const maxIt = opts.maxIt || C.maxIt, hinc = opts.hinc || C.hinc, pfMul = opts.pfMul || C.pfMul;
  let todo = opts.resume ? list.filter((nt) => !nt.route) : list.slice();
  let lastPost = 0, it = 0, conf = [];
  const hist = [];
  for (it = 1; it <= maxIt; it++) {
    let k = 0;
    for (const nt of todo) {
      ripup(nt);
      routeNet(nt, pf);
      commit(nt);
      k++;
      if (Date.now() - lastPost > 1000) {
        lastPost = Date.now();
        post('progress', {it, k, of: todo.length, net: nt.name, pf, ms: Date.now() - t0});
        await yieldNow();
        if (STOP) break;
      }
    }
    if (STOP) break;
    conf = [];
    let nStates = 0;
    for (const nt of list) {
      const cs = conflicts(nt);
      if (cs.length || (nt.failed && nt.limit)) conf.push(nt);   // fixed-blocked failures are reported, not retried
      for (const s of cs) { if (s >= 0) HIST[s] += hinc; else HISTV[-1 - s] += hinc; }
      nStates += cs.length;
    }
    const failed = list.filter((nt) => nt.failed);
    hist.push({it, conf: conf.length, states: nStates, failed: failed.length, pf: +pf.toFixed(2), ms: Date.now() - t0});
    post('progress', {it, done: true, conf: conf.length, states: nStates, failed: failed.map((nt) => nt.name + ':' + nt.failed + (nt.limit ? 'L' : '')).slice(0, 30), pf, ms: Date.now() - t0});
    await yieldNow();
    if (!conf.length || STOP) break;
    todo = conf;
    pf *= pfMul;
  }
  LASTRUN = {it, conf: conf.map((nt) => nt.name), hist, ms: Date.now() - t0};
  post('done', LASTRUN);
}
function exportRoutes(which) {
  const want = which ? new Set(which) : null, out = [];
  for (const nt of NET) {
    if (!nt.route || (want && !want.has(nt.name))) continue;
    out.push({net: nt.name,
      vias: nt.route.vias.map((v) => [v.x, v.y, nt.via.drill, nt.via.dia]),
      segs: nt.route.segs.filter((s) => Math.hypot(s.x2 - s.x1, s.y2 - s.y1) > 0.005).map((s) => [C.layers[s.l], s.x1, s.y1, s.x2, s.y2, s.w])});
  }
  return out;
}
// exact design-rule check of everything routed (fixed copper, other routed nets, board edge, hole spacing)
function verify(max) {
  const v = [], push = (m) => { if (v.length < max) v.push(m); };
  let n = 0;
  CAPS.forEach((c, id) => {
    if (!c.alive) return;
    const nm = NET[c.net].name;
    const x0 = Math.min(c.x1, c.x2) - c.r - 0.7, y0 = Math.min(c.y1, c.y2) - c.r - 0.7, xa = Math.max(c.x1, c.x2) + c.r + 0.7, ya = Math.max(c.y1, c.y2) + c.r + 0.7;
    hEach(FH, x0, y0, xa, ya, (oid) => {
      const o = OBJ[oid];
      if (!(o.lm & c.lm)) return false;
      if (o.net !== c.net || o.net < 0) {
        const need = c.r + ((o.kind === 'trk' && !c.via) ? C.clrTT : o.clr);
        const d = dSegObj(c.x1, c.y1, c.x2, c.y2, o);
        if (d < need - 1e-6) { n++; push(nm + ' vs ' + o.name + '(' + (o.net >= 0 ? NET[o.net].name : '-') + ') gap ' + (d - c.r).toFixed(3) + ' at ' + c.x1.toFixed(2) + ',' + c.y1.toFixed(2) + ' L' + c.lm); }
      }
      if (c.via && o.hole > 0) {
        const g = Math.hypot(c.x1 - o.hx, c.y1 - o.hy) - c.hole - o.hole;
        if (g < 0.3 - 1e-6) { n++; push(nm + ' via hole vs ' + o.name + ' ' + g.toFixed(3)); }
      }
      return false;
    });
    hEach(RH, x0, y0, xa, ya, (id2) => {
      if (id2 <= id) return false;
      const c2 = CAPS[id2];
      if (!c2.alive || !(c2.lm & c.lm)) return false;
      if (c.via && c2.via) {
        const g = Math.hypot(c.x1 - c2.x1, c.y1 - c2.y1) - c.hole - c2.hole;
        if (g < 0.3 - 1e-6) { n++; push(nm + ' via hole vs via ' + NET[c2.net].name + ' ' + g.toFixed(3)); }
      }
      if (c2.net === c.net) return false;
      const need = c.r + c2.r + ((c.via || c2.via) ? CLR0 : C.clrTT);
      const d = dSegSeg(c.x1, c.y1, c.x2, c.y2, c2.x1, c2.y1, c2.x2, c2.y2);
      if (d < need - 1e-6) { n++; push(nm + ' vs ' + NET[c2.net].name + ' gap ' + (d - c.r - c2.r).toFixed(3) + ' at ' + c.x1.toFixed(2) + ',' + c.y1.toFixed(2)); }
      return false;
    });
    const e = Math.min(edgeDist(c.x1, c.y1), edgeDist(c.x2, c.y2)) - c.r;
    if (e < C.edgeClr - 1e-6) { n++; push(nm + ' edge ' + e.toFixed(3)); }
  });
  return {violations: n, list: v};
}
function summary() {
  const nets = NET.filter((nt) => nt.islands.length > 1);
  let segs = 0, vias = 0, len = 0;
  for (const nt of nets) if (nt.route) { segs += nt.route.segs.length; vias += nt.route.vias.length; for (const s of nt.route.segs) len += Math.hypot(s.x2 - s.x1, s.y2 - s.y1); }
  return {nets: nets.length, routed: nets.filter((nt) => nt.route && !nt.failed).length, failed: nets.filter((nt) => nt.failed).map((nt) => nt.name + ':' + nt.failed),
    segs, vias, lenMm: Math.round(len), last: LASTRUN && {it: LASTRUN.it, conf: LASTRUN.conf.length, ms: LASTRUN.ms}};
}

self.onmessage = async (ev) => {
  const d = ev.data;
  try {
    if (d.cmd === 'init') { const t0 = Date.now(); init(d.board, d.cfg); post('init', {ms: Date.now() - t0, stats: STATS}); }
    else if (d.cmd === 'route') { STOP = false; await route(d.opts || {}); }
    else if (d.cmd === 'stop') STOP = true;
    else if (d.cmd === 'result') post('result', {nets: exportRoutes(d.which)});
    else if (d.cmd === 'verify') post('verify', verify(d.max || 40));
    else if (d.cmd === 'summary') post('summary', summary());
    else if (d.cmd === 'eval') post('eval', {res: String((0, eval)(d.code))});
  } catch (err) {
    post('error', {msg: String((err && err.stack) || err)});
  }
};
