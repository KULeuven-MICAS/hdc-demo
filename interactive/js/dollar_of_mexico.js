/* "What is the dollar of Mexico?" (Kanerva 2010) with binary hypervectors. */
(function () {
  "use strict";

  const DIMS = [64, 128, 256, 512, 1024, 2048, 4096, 10000];
  let NSHOW = 48;                            // bits drawn per strip (fewer on phones)
  const nShow = () => (window.innerWidth < 560 ? 20 : 48);

  const ROLES = [["NAME", "NAME"], ["CAPITAL", "CAPITAL"], ["CURRENCY", "CURRENCY"]];
  const VALUES = [
    ["USA", "USA (name)"], ["WDC", "Washington DC"], ["DOL", "dollar"],
    ["MEX", "Mexico (name)"], ["MXC", "Mexico City"], ["PES", "peso"],
  ];
  const LABEL = Object.fromEntries([...ROLES, ...VALUES]);
  const PAIRS = { DOL: "PES", PES: "DOL", WDC: "MXC", MXC: "WDC", USA: "MEX", MEX: "USA" };
  const QUESTION = {
    DOL: "the dollar of Mexico", PES: "the peso of the USA",
    WDC: "the Washington DC of Mexico", MXC: "the Mexico City of the USA",
    USA: "the USA of Mexico", MEX: "the Mexico of the USA",
  };

  const $ = (id) => document.getElementById(id);
  const TILE_MAX = 4;                       // index of D = 1024: largest D shown as full tiles
  const state = { D: DIMS[TILE_MAX], seed: 2026, item: {}, F: null, Fnoisy: null, tiles: true };

  /* ---------- helpers to build the page ---------- */
  function hvRow(parent, label, v, result) {
    if (state.tiles) return hvTile(parent, label, v, result);
    const row = document.createElement("div");
    row.className = "hvrow";
    row.innerHTML = `<div class="lab">${label}</div><div></div>`;
    parent.appendChild(row);
    HDC.drawStrip(row.children[1], v, NSHOW, result);
  }

  /* all D bits as a small square tile drawn on a canvas */
  function hvTile(parent, label, v, result) {
    parent.classList.add("tiles");
    const fig = document.createElement("figure");
    fig.className = "tile";
    fig.innerHTML = `<canvas></canvas><figcaption>${label}</figcaption>`;
    parent.appendChild(fig);
    HDC.drawTile(fig.firstChild, v, state.D, result);
  }

  /* separator: in strip view a line; in tile view an arrow ("arrow") or a line break ("break") */
  function rule(parent, kind = "arrow") {
    const r = document.createElement("div");
    if (!state.tiles) r.className = "rule";
    else if (kind === "break") r.className = "tilebreak";
    else { r.className = "tileop"; r.textContent = "→"; }
    parent.appendChild(r);
  }

  function clear(el) {
    el.innerHTML = "";
    el.classList.remove("tiles");
  }

  /* ---------- the HDC part ---------- */
  function build() {
    const D = state.D, it = {};
    for (const [k] of [...ROLES, ...VALUES]) it[k] = HDC.random(D, HDC.rng(HDC.hashSeed(k, state.seed)));
    state.item = it;
    const B = HDC.bind;
    state.pairs = {
      USA: [B(it.NAME, it.USA), B(it.CAPITAL, it.WDC), B(it.CURRENCY, it.DOL)],
      MEX: [B(it.NAME, it.MEX), B(it.CAPITAL, it.MXC), B(it.CURRENCY, it.PES)],
    };
    state.rec = {
      USA: HDC.majority3(...state.pairs.USA),
      MEX: HDC.majority3(...state.pairs.MEX),
    };
    state.F = B(state.rec.USA, state.rec.MEX);
  }

  function applyNoise() {
    const pct = +$("noise").value;
    const n = Math.round(pct / 100 * state.D);
    $("noiseOut").textContent = `${pct}%  (${n.toLocaleString("en")} of ${state.D.toLocaleString("en")})`;
    state.Fnoisy = n ? HDC.flip(state.F, state.D, n, HDC.rng(state.seed * 31 + pct)) : state.F;
  }

  /* ---------- rendering ---------- */
  function renderStatic() {
    const g = HDC.tileGrid(state.D);
    $("drawNote").textContent = state.tiles
      ? `All ${state.D.toLocaleString("en")} bits of each HV are drawn as a ${g.cols} × ${g.rows} tile, row by row. Dark = 1, light = 0.`
      : `Only the first ${NSHOW} of the D bits are drawn. Dark = 1, light = 0.`;
    const items = $("items");
    clear(items);
    for (const [k, name] of ROLES) hvRow(items, name, state.item[k]);
    rule(items, "break");
    for (const [k, name] of VALUES) hvRow(items, name, state.item[k]);

    for (const c of ["USA", "MEX"]) {
      const el = $("rec" + c);
      clear(el);
      const names = c === "USA" ? ["USA", "WDC", "DOL"] : ["MEX", "MXC", "PES"];
      ["NAME", "CAPITAL", "CURRENCY"].forEach((r, i) => hvRow(el, `${r}×${names[i]}`, state.pairs[c][i]));
      rule(el);
      hvRow(el, c, state.rec[c], true);
    }
  }

  function renderQuery() {
    const F = state.Fnoisy;
    clear($("mapF"));
    hvRow($("mapF"), "F", F, true);

    const q = $("query").value;
    const res = HDC.bind(state.item[q], F);
    $("queryFormula").innerHTML =
      `${q} × F = ${q} × USA × MEX<br>` +
      `= ${q} × (NAME×USA + CAPITAL×WDC + CURRENCY×DOL) × (NAME×MEX + CAPITAL×MXC + CURRENCY×PES)<br>` +
      `→ which item in memory is closest?`;
    clear($("queryVec"));
    hvRow($("queryVec"), `${q} × F`, res, true);

    // compare with every item in memory
    const dist = {};
    for (const [k, hv] of Object.entries(state.item)) dist[k] = HDC.hamming(res, hv) / state.D;
    const best = Object.keys(dist).reduce((a, b) => (dist[b] < dist[a] ? b : a));
    const bars = $("bars");
    bars.innerHTML = "";
    const SCALE = 0.65;                       // bar width = distance / SCALE
    for (const [k] of [...ROLES, ...VALUES]) {
      const row = document.createElement("div");
      row.className = "bar" + (k === best ? " best" : "");
      const w = Math.min(100, (dist[k] / SCALE) * 100);
      row.innerHTML = `<div class="lab">${k}</div>
        <div class="track"><div class="fill" style="width:${w}%"></div>
        <div class="half" style="left:${(0.5 / SCALE) * 100}%"></div></div>
        <div class="val">${dist[k].toFixed(2)}</div>`;
      bars.appendChild(row);
    }

    const ok = best === PAIRS[q];
    const ans = $("answer");
    ans.className = "band answer" + (ok ? "" : " wrong");
    ans.innerHTML = ok
      ? `What is ${QUESTION[q]}? → <strong>${LABEL[best]}</strong> (distance ${dist[best].toFixed(2)} vs ≈ 0.50 for the rest)`
      : `What is ${QUESTION[q]}? → <strong>${LABEL[best]}</strong>, wrong! The noise is too strong for D = ${state.D.toLocaleString("en")}.`;
  }

  function renderAll() {
    NSHOW = nShow();
    $("dimOut").textContent = state.D.toLocaleString("en");
    $("seedOut").textContent = state.seed;
    build();
    applyNoise();
    renderStatic();
    renderQuery();
  }

  /* ---------- wiring ---------- */
  function init() {
    const sel = $("query");
    for (const [k, name] of VALUES) {
      const o = document.createElement("option");
      o.value = k;
      o.textContent = `${name}  (what is ${QUESTION[k]}?)`;
      sel.appendChild(o);
    }
    sel.value = "DOL";

    const dim = $("dim");
    const setView = () => {
      state.tiles = $("view").value === "tiles";
      dim.max = state.tiles ? TILE_MAX : DIMS.length - 1;
      if (+dim.value > +dim.max) dim.value = dim.max;
      state.D = DIMS[+dim.value];
      renderAll();
    };
    dim.value = TILE_MAX;
    $("view").addEventListener("change", setView);
    dim.addEventListener("input", (e) => { state.D = DIMS[+e.target.value]; renderAll(); });
    $("reseed").addEventListener("click", () => { state.seed = Math.floor(Math.random() * 100000); renderAll(); });
    $("noise").addEventListener("input", () => { applyNoise(); renderQuery(); });
    sel.addEventListener("change", renderQuery);
    let t;
    window.addEventListener("resize", () => {
      clearTimeout(t);
      t = setTimeout(() => { if (state.tiles || nShow() !== NSHOW) { NSHOW = nShow(); renderStatic(); renderQuery(); } }, 150);
    });
    setView();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
