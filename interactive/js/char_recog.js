/* Character recognition with binary HDC, after hypercorex hdc_exp/char_recog.py ("bind" encoding).
 * pixel i -> VALUE[pixel] x POS[i];  letter HV = (count of 1s over the 35 pixels >= 17)
 * training: class HV = encoding of each clean letter;  inference: smallest Hamming distance.
 */
(function () {
  "use strict";

  const D = 1024, ROWS = 7, COLS = 5, NPIX = 35, THRESH = 17;
  const nshow = () => (window.innerWidth < 560 ? 20 : 32);   // bits drawn per strip
  const LETTERS = [...Array(26)].map((_, i) => String.fromCharCode(65 + i));
  const IMGS = window.CHAR_DATA.map((s) => [...s].map(Number));

  const $ = (id) => document.getElementById(id);
  const state = { seed: 2026, sel: 0, img: IMGS[0].slice(), own: false };

  /* ---------- HDC part ---------- */
  function buildItemMemory() {
    const r = (name) => HDC.random(D, HDC.rng(HDC.hashSeed(name, state.seed)));
    state.VALUE = [r("VALUE0"), r("VALUE1")];
    state.POS = [...Array(NPIX)].map((_, i) => r("POS" + i));
  }

  function encode(img) {
    const counts = new Uint8Array(D);
    for (let i = 0; i < NPIX; i++) {
      const v = HDC.bind(state.VALUE[img[i]], state.POS[i]);
      for (let k = 0; k < D; k++) counts[k] += (v[k >>> 5] >>> (k & 31)) & 1;
    }
    const out = HDC.zeros(D);
    for (let k = 0; k < D; k++) if (counts[k] >= THRESH) out[k >>> 5] |= (1 << (k & 31));
    return out;
  }

  function train() {
    const t0 = performance.now();
    buildItemMemory();
    state.AM = IMGS.map(encode);
    state.trainMs = performance.now() - t0;
  }

  /* ---------- drawing ---------- */
  function hvRow(parent, label, v, result) {
    const row = document.createElement("div");
    row.className = "hvrow";
    row.innerHTML = `<div class="lab">${label}</div><div></div>`;
    parent.appendChild(row);
    HDC.drawStrip(row.children[1], v, nshow(), result);
  }
  function dots(parent) {
    const row = document.createElement("div");
    row.className = "hvrow";
    row.innerHTML = `<div class="lab">⋮</div><div></div>`;
    parent.appendChild(row);
  }
  function rule(parent) {
    const r = document.createElement("div");
    r.className = "rule";
    parent.appendChild(r);
  }

  function pixGrid(el, img, opts = {}) {
    el.innerHTML = "";
    img.forEach((p, i) => {
      const c = document.createElement(opts.clickable ? "button" : "i");
      c.className = (p ? "on" : "") + (opts.orig && opts.orig[i] !== p ? " changed" : "");
      if (opts.clickable) {
        c.type = "button";
        c.setAttribute("aria-label", `pixel row ${Math.floor(i / COLS) + 1}, column ${(i % COLS) + 1}`);
        c.addEventListener("click", () => opts.onClick(i));
      }
      el.appendChild(c);
    });
  }

  /* ---------- sections ---------- */
  function renderLetters() {
    const el = $("letters");
    el.innerHTML = "";
    IMGS.forEach((img, c) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "letter" + (c === state.sel && !state.own ? " sel" : "");
      b.innerHTML = `<div class="pixgrid small"></div><span>${LETTERS[c]}</span>`;
      pixGrid(b.firstChild, img);
      b.addEventListener("click", () => selectLetter(c));
      el.appendChild(b);
    });
  }

  function renderEncoding() {
    const c = state.sel, img = IMGS[c];
    $("encFormula").textContent = `${LETTERS[c]} = bundle( VALUE[pixel 1] × POS 1, VALUE[pixel 2] × POS 2, …, VALUE[pixel 35] × POS 35 )`;
    const el = $("encoding");
    el.innerHTML = "";
    hvRow(el, "VALUE white", state.VALUE[0]);
    hvRow(el, "VALUE black", state.VALUE[1]);
    hvRow(el, "POS 1", state.POS[0]);
    hvRow(el, "POS 2", state.POS[1]);
    dots(el);
    hvRow(el, "POS 35", state.POS[34]);
    rule(el);
    const name = (i) => (img[i] ? "black" : "white");
    hvRow(el, `${name(0)} × POS 1`, HDC.bind(state.VALUE[img[0]], state.POS[0]));
    hvRow(el, `${name(1)} × POS 2`, HDC.bind(state.VALUE[img[1]], state.POS[1]));
    dots(el);
    hvRow(el, `${name(34)} × POS 35`, HDC.bind(state.VALUE[img[34]], state.POS[34]));
    rule(el);
    hvRow(el, `letter ${LETTERS[c]}`, state.AM[c], true);
  }

  function renderAM() {
    $("trainInfo").textContent =
      `Trained 26 letters live in your browser in ${state.trainMs.toFixed(1)} ms (D = 1,024, seed ${state.seed}).`;
    const el = $("am");
    el.innerHTML = "";
    state.AM.forEach((v, c) => hvRow(el, LETTERS[c], v, true));
  }

  function renderPlay() {
    const orig = state.own ? null : IMGS[state.sel];
    pixGrid($("canvasGrid"), state.img, { clickable: true, orig, onClick: flipPixel });
    const changed = orig ? state.img.reduce((n, p, i) => n + (p !== orig[i]), 0) : null;
    $("flipCount").textContent = state.own
      ? `Your own drawing: ${state.img.reduce((a, b) => a + b, 0)} black pixels.`
      : `${changed} of 35 pixels changed from the original ${LETTERS[state.sel]}.`;

    const q = encode(state.img);
    const qv = $("queryVec");
    qv.innerHTML = "";
    hvRow(qv, "your image", q, true);

    const dist = state.AM.map((v, c) => ({ c, d: HDC.hamming(q, v) / D })).sort((a, b) => a.d - b.d);
    const best = dist[0];
    const el = $("bars");
    el.innerHTML = "";
    const SCALE = 0.65;
    for (const { c, d } of dist.slice(0, 8)) {
      const row = document.createElement("div");
      row.className = "bar" + (c === best.c ? " best" : "");
      row.innerHTML = `<div class="lab">${LETTERS[c]}</div>
        <div class="track"><div class="fill" style="width:${Math.min(100, (d / SCALE) * 100)}%"></div>
        <div class="half" style="left:${(0.5 / SCALE) * 100}%"></div></div>
        <div class="val">${d.toFixed(2)}</div>`;
      el.appendChild(row);
    }

    const ans = $("answer");
    if (state.own) {
      ans.className = "band answer";
      ans.innerHTML = `Your drawing looks most like <strong>${LETTERS[best.c]}</strong> (distance ${best.d.toFixed(2)}).`;
    } else {
      const ok = best.c === state.sel;
      ans.className = "band answer" + (ok ? "" : " wrong");
      ans.innerHTML = ok
        ? `Still recognised as <strong>${LETTERS[best.c]}</strong> (distance ${best.d.toFixed(2)}).`
        : `Now recognised as <strong>${LETTERS[best.c]}</strong>, no longer ${LETTERS[state.sel]}!`;
    }
  }

  /* ---------- interaction ---------- */
  function selectLetter(c) {
    state.sel = c;
    state.own = false;
    state.img = IMGS[c].slice();
    renderLetters();
    renderEncoding();
    renderPlay();
  }

  function flipPixel(i) {
    state.img[i] ^= 1;
    renderPlay();
  }

  function retrain() {
    train();
    renderEncoding();
    renderAM();
    renderPlay();
  }

  function init() {
    $("seedOut").textContent = state.seed;
    $("reseed").addEventListener("click", () => {
      state.seed = Math.floor(Math.random() * 100000);
      $("seedOut").textContent = state.seed;
      retrain();
    });
    $("reset").addEventListener("click", () => selectLetter(state.sel));
    $("randflip").addEventListener("click", () => flipPixel(Math.floor(Math.random() * NPIX)));
    $("clearAll").addEventListener("click", () => {
      state.own = true;
      state.img = new Array(NPIX).fill(0);
      renderLetters();
      renderPlay();
    });
    let t;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { renderEncoding(); renderAM(); renderPlay(); }, 150); });
    train();
    renderLetters();
    renderEncoding();
    renderAM();
    renderPlay();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
