// EasyEDA Pro grid router: page half (router_main.js). Written 2026-12-06 for the Silverado Gateway Rev A.
// Run in the EasyEDA Pro editor with the PCB open and window.__eda set (Advanced > Run Script: top.__eda = eda;).
// This file defines window.__RT:
//   await __RT.load(workerFile)        -> starts router_worker.js (a File from an <input type=file>) in a Web Worker
//   await __RT.init()                  -> reads pads / tracks / vias / ratlines and builds the grid in the worker
//   __RT.send({cmd: 'route', opts})    -> negotiated routing; progress in __RT.st.progress, end in __RT.st.done
//   __RT.send({cmd: 'verify'})         -> exact clearance check of the routed copper
//   __RT.send({cmd: 'result'}); await __RT.write(__RT.st.result.nets)   -> creates the vias and tracks in EasyEDA
// Units: mm in the worker, mil in the EasyEDA PCB API.
window.__RT = (() => {
  const MM = 39.37007874, e = window.__eda;
  const st = {logs: [], progress: null, init: null, done: null, result: null, verify: null, summary: null, errors: [], evals: [], write: null};
  let W = null;

  // Net width classes, from silverado-platform hardware/gateway/pcb_setup.js (WIDTHS)
  const WIDTHS = {
    w080: ['VBAT_IN', 'VBAT_F', 'VBAT2_IN', 'VBAT2_F', 'VIN_RP', 'VIN_PROT', 'SS_SNS', 'VS_TLF', 'BOOST_SW', 'PRE_SW', 'CAN_SW', 'CORE_SW', 'PHY_SW'],
    w060: ['VIN_F', 'V_PREREG', 'VDD', '5V_CAN'],
    w040: ['V_UC', '+3V3', 'CANA_5V', 'CANB_5V', 'V_COM', 'PHY_1V0', 'BOOST_RSH', 'VBAT_ADC', 'VBAT2_ADC'],
    w030: ['QST', 'VREF_5V', 'QT1', 'QT2', 'PHY_3V3A', 'PHY_VDDIO', 'PHY_VDDA', 'PHY_VDD1P0', 'VDDM', 'VAREF1', 'VAREF2', 'WAKE_IN', 'WAKE_OR', 'TLF_DRG', 'SS_GATE', 'SS_GATE_M', 'IDA_GATE', 'IDB_GATE', 'IDA_VCAP', 'IDB_VCAP'],
  };
  const netClass = {};
  for (const [cls, nets] of Object.entries(WIDTHS)) for (const n of nets) netClass[n] = cls;

  const H = 1.6, D = 1.25, T = 1.25;   // non-preferred direction, diagonal, outer-layer factors
  const cfg = () => ({
    pitch: 0.08, layers: [1, 16, 19, 2],            // routing layers: Top, Inner2, Inner5, Bottom
    planeNets: ['GND', 'VDD', 'CANA_5V', 'CANB_5V'],
    r0: 0.0635, clrTT: 0.1, edgeClr: 0.3, holeGap: 0.32, nvR: 0.26, rVsig: 0.2, rWmax: 0.4,
    deltaO: 0.0045, deltaD: 0.009, deltaH: 0.007,
    // width levels per class; the board's net-class rules (rules() in pcb_setup.js) put every power class at >= 0.2 mm
    levels: {sig: [0.127], w030: [0.3, 0.2], w040: [0.4, 0.3, 0.2], w060: [0.6, 0.4, 0.3, 0.2], w080: [0.8, 0.6, 0.4, 0.3, 0.2]},
    levPow: 0.6,
    vias: {sig: {dia: 0.4, drill: 0.2, cost: 1.2}, w030: {dia: 0.5, drill: 0.3, cost: 2.0}, w040: {dia: 0.5, drill: 0.3, cost: 2.0}, w060: {dia: 0.5, drill: 0.3, cost: 2.5}, w080: {dia: 0.5, drill: 0.3, cost: 5.0}},
    // per layer, per direction (E, NE, N, NW, W, SW, S, SE): signals prefer Inner2 horizontal and Inner5 vertical
    ldfSig: [[T, T, T, T, T, T, T, T], [1, D, H, D, 1, D, H, D], [H, D, 1, D, H, D, 1, D], [T, T, T, T, T, T, T, T]],
    ldfWide: [[1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15], [1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4], [1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4], [1, 1, 1, 1, 1, 1, 1, 1]],
    turn: [0, 0.02, 0.12, 0.8, 5, 0.8, 0.12, 0.02],
    hWeight: 1.0, pf0: 0.5, pfMul: 1.5, hinc: 0.06, maxIt: 60, maxExp: 4000000,
    netClass,
  });

  function onmsg(ev) {
    const d = ev.data;
    if (d.type === 'log') st.logs.push(d.msg);
    else if (d.type === 'progress') st.progress = d;
    else if (d.type === 'init') st.init = d;
    else if (d.type === 'done') st.done = d;
    else if (d.type === 'result') st.result = d;
    else if (d.type === 'verify') st.verify = d;
    else if (d.type === 'summary') st.summary = d;
    else if (d.type === 'error') st.errors.push(d.msg);
    else if (d.type === 'eval') st.evals.push(d.res);
  }
  async function load(file) {
    const src = await file.text();
    if (W) W.terminate();
    W = new Worker(URL.createObjectURL(new Blob([src], {type: 'text/javascript'})));
    W.onmessage = onmsg;
    W.onerror = (er) => st.errors.push('worker: ' + (er.message || String(er)));
    return src.length;
  }
  function padRec(p, des) {
    const h = p.hole ? Math.max(+p.hole[1] || 0, +p.hole[2] || 0) / MM : 0;
    return {des, num: p.padNumber, net: p.net || '', layer: p.layer, x: p.x / MM, y: p.y / MM, rot: +p.rotation || 0,
      shape: p.pad[0], w: p.pad[1] / MM, h: p.pad[2] / MM, hole: h || null};
  }
  async function extract() {
    const comps = await e.pcb_PrimitiveComponent.getAll();
    const pads = [], seen = new Set();
    for (const c of comps) {
      const ps = await e.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
      for (const p of ps) { seen.add(p.primitiveId); pads.push(padRec(p, c.designator)); }
    }
    for (const p of await e.pcb_PrimitivePad.getAll()) if (!seen.has(p.primitiveId)) pads.push(padRec(p, 'PAD'));
    const tracks = (await e.pcb_PrimitiveLine.getAll()).map((l) => ({net: l.net || '', layer: l.layer,
      x1: l.startX / MM, y1: l.startY / MM, x2: l.endX / MM, y2: l.endY / MM, w: l.lineWidth / MM}));
    const vias = (await e.pcb_PrimitiveVia.getAll()).map((v) => ({net: v.net || '', x: v.x / MM, y: v.y / MM, dia: v.diameter / MM, drill: v.holeDiameter / MM}));
    const rats = {};
    let cur = null, guard = 0;
    do {
      const r = await e.pcb_Document.getRatlines(cur ? {cursor: cur, limit: 1000} : {limit: 1000});
      for (const it of r.items || []) rats[it.net] = (rats[it.net] || 0) + 1;
      cur = r.hasMore ? r.nextCursor : null;
    } while (cur && ++guard < 50);
    const nets = [...new Set(pads.map((p) => p.net).concat(tracks.map((t) => t.net), vias.map((v) => v.net)).filter(Boolean))].sort();
    return {pads, tracks, vias, rats, nets, ox: 0, oy: 0, edge: {x0: 0, y0: 0, x1: 160, y1: 110, r: 3}};
  }
  async function init(cfgOverride) {
    st.init = null;
    const board = await extract();
    st.board = {pads: board.pads.length, tracks: board.tracks.length, vias: board.vias.length, nets: board.nets.length,
      rats: Object.values(board.rats).reduce((a, b) => a + b, 0)};
    W.postMessage({cmd: 'init', board, cfg: Object.assign(cfg(), cfgOverride || {})});
    return st.board;
  }
  const send = (m) => W.postMessage(m);
  // create the routed vias (first, so tracks attach) and tracks; runs in the background, progress in st.write
  async function write(nets) {
    const w = st.write = {done: 0, total: 0, vias: 0, lines: 0, errors: [], finished: false, t0: Date.now()};
    for (const nd of nets) w.total += nd.segs.length + nd.vias.length;
    for (const nd of nets) {
      for (const v of nd.vias) {
        try { await e.pcb_PrimitiveVia.create(nd.net, v[0] * MM, v[1] * MM, v[2] * MM, v[3] * MM); w.vias++; } catch (err) { w.errors.push(nd.net + ' via ' + err.message); }
        w.done++;
      }
      for (const s of nd.segs) {
        try { await e.pcb_PrimitiveLine.create(nd.net, s[0], s[1] * MM, s[2] * MM, s[3] * MM, s[4] * MM, s[5] * MM); w.lines++; } catch (err) { w.errors.push(nd.net + ' line ' + err.message); }
        w.done++;
      }
    }
    w.finished = true; w.ms = Date.now() - w.t0;
    return w;
  }
  const clean = (s) => String(s).replace(/[=&?%]/g, ' ');
  return {st, cfg, load, extract, init, send, write, clean, WIDTHS, worker: () => W};
})();
