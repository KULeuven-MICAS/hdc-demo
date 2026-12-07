/* "Can hypervectors remember addition?"  Fill in missing digits of single-digit sums.
 * record(a + b = c) = rho1(a) x PLUS x rho2(b) x EQ x rho3(tens) x units   (no tens piece if c < 10)
 * F = majority of all 100 records.  Unknown slot(s) = F x (all known pieces), then cleanup.
 */
(function () {
  "use strict";

  const D = 10000, SHOW = 1024;
  const SHIFT = { a: 1, b: 2, t: 3, u: 0 };
  const SLOTS = ["a", "b", "t", "u"];
  const NAME = { a: "first number", b: "second number", t: "tens of the answer", u: "units of the answer" };
  const SUP = ["⁰", "¹", "²", "³"];
  const FITS = 0.48;                   // a stored fact sits clearly below this distance (D = 10,000)
  const ZOOM = [0.40, 0.53];           // bar axis (distances of interest are 0.44 to 0.52)

  const $ = (id) => document.getElementById(id);
  const state = { seed: 2026 };
  const FACTS = [];
  for (let a = 0; a < 10; a++) for (let b = 0; b < 10; b++) FACTS.push({ a, b, t: a + b >= 10 ? 1 : null, u: (a + b) % 10 });

  /* ---------- vectors ---------- */
  function build() {
    const r = (name) => HDC.random(D, HDC.rng(HDC.hashSeed(name, state.seed)));
    const digit = [];
    for (let d = 0; d < 10; d++) digit.push(r("digit" + d));
    const PLUS = r("PLUS"), EQ = r("EQ"), TIE = r("TIE");
    // slot vectors: piece(slot, value); value null = "no piece" (zero vector)
    const piece = {};
    for (const s of SLOTS) piece[s] = digit.map((v) => HDC.permute(v, SHIFT[s], D));
    const pieceOf = (s, val) => (val === null ? HDC.zeros(D) : piece[s][val]);
    const record = (f) => {
      let v = HDC.bind(PLUS, EQ);
      for (const s of SLOTS) v = HDC.bind(v, pieceOf(s, f[s]));
      return v;
    };
    const F = HDC.bundle(FACTS.map(record), D, TIE);
    Object.assign(state, { digit, PLUS, EQ, piece, pieceOf, record, F });
  }

  function applyNoise() {
    const pct = +$("noise").value;
    const n = Math.round((pct / 100) * D);
    $("noiseOut").textContent = `${pct}%  (${n.toLocaleString("en")} of 10,000)`;
    state.Fn = n ? HDC.flip(state.F, D, n, HDC.rng(state.seed * 31 + pct)) : state.F;
  }

  /* ---------- drawing helpers ---------- */
  function tile(parent, label, v, result) {
    parent.classList.add("tiles");
    const fig = document.createElement("figure");
    fig.className = "tile";
    fig.innerHTML = `<canvas></canvas><figcaption>${label}</figcaption>`;
    parent.appendChild(fig);
    HDC.drawTile(fig.firstChild, v, SHOW, result);
  }
  function op(parent, text) {
    const o = document.createElement("div");
    o.className = "tileop";
    o.textContent = text;
    parent.appendChild(o);
  }
  function brk(parent) {
    const b = document.createElement("div");
    b.className = "tilebreak";
    parent.appendChild(b);
  }
  function clear(id) { const el = $(id); el.innerHTML = ""; el.classList.remove("tiles"); return el; }

  const show = (v) => (v === null ? "" : String(v));
  const factText = (f) => `${f.a} + ${f.b} = ${show(f.t)}${f.u}`;
  const pieceLabel = (s, val) => (SHIFT[s] ? `ρ${SUP[SHIFT[s]]}(${val})` : `${val}`);

  /* ---------- static sections ---------- */
  function renderStatic() {
    $("seedOut").textContent = state.seed;
    const cb = clear("codebook");
    state.digit.forEach((v, d) => tile(cb, String(d), v));
    brk(cb);
    tile(cb, "PLUS (+)", state.PLUS);
    tile(cb, "EQ (=)", state.EQ);

    const sd = clear("slotdemo");
    tile(sd, "7", state.digit[7]);
    op(sd, "→");
    tile(sd, "ρ¹(7) as a", state.piece.a[7]);
    tile(sd, "ρ²(7) as b", state.piece.b[7]);
    tile(sd, "ρ³(7) as tens", state.piece.t[7]);

    clear("memF");
    renderRecord(FACTS.find((f) => f.a === 7 && f.b === 8));
  }

  function renderRecord(f) {
    const parts = ["a", "b", "t", "u"].filter((s) => f[s] !== null);
    $("recFormula").textContent =
      `R(${factText(f)}) = ` +
      [pieceLabel("a", f.a), "PLUS", pieceLabel("b", f.b), "EQ", ...(f.t !== null ? [pieceLabel("t", f.t)] : []), pieceLabel("u", f.u)].join(" × ");
    const el = clear("record");
    tile(el, pieceLabel("a", f.a), state.piece.a[f.a]); op(el, "×");
    tile(el, "PLUS", state.PLUS); op(el, "×");
    tile(el, pieceLabel("b", f.b), state.piece.b[f.b]); op(el, "×");
    tile(el, "EQ", state.EQ); op(el, "×");
    if (f.t !== null) { tile(el, pieceLabel("t", f.t), state.piece.t[f.t]); op(el, "×"); }
    tile(el, pieceLabel("u", f.u), state.piece.u[f.u]); op(el, "=");
    tile(el, `R(${factText(f)})`, state.record(f), true);
    void parts;
  }

  function renderF() {
    const el = clear("memF");
    tile(el, "F" + ($("noise").value !== "0" ? " (noisy)" : ""), state.Fn, true);
  }

  /* ---------- the question ---------- */
  function readQuery() {
    const q = {};
    for (const s of SLOTS) {
      const v = $("s" + s).value;
      q[s] = v === "?" ? "?" : v === "-" ? null : +v;
    }
    return q;
  }

  // candidate values for one slot when it is unknown
  const candidates = (s) => (s === "t" ? [null, 1, 2, 3, 4, 5, 6, 7, 8, 9] : [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);

  function bars(list, bestSet) {
    const el = $("bars");
    el.innerHTML = "";
    const pos = (d) => Math.max(0, Math.min(100, ((d - ZOOM[0]) / (ZOOM[1] - ZOOM[0])) * 100));
    for (const { label, d } of list) {
      const row = document.createElement("div");
      row.className = "bar" + (bestSet.has(label) ? " best" : "");
      row.innerHTML = `<div class="lab">${label}</div>
        <div class="track"><div class="fill" style="width:${pos(d)}%"></div>
        <div class="half" style="left:${pos(0.5)}%"></div></div>
        <div class="val">${d.toFixed(3)}</div>`;
      el.appendChild(row);
    }
  }

  function setAnswer(ok, html) {
    const a = $("answer");
    a.className = "band answer" + (ok ? "" : " wrong");
    a.innerHTML = html;
  }

  function renderQuery() {
    renderF();
    const q = readQuery();
    const unknown = SLOTS.filter((s) => q[s] === "?");
    const known = SLOTS.filter((s) => q[s] !== "?");
    const matches = FACTS.filter((f) => known.every((s) => f[s] === q[s]));   // ground truth
    const qText = `${q.a === "?" ? "?" : q.a} + ${q.b === "?" ? "?" : q.b} = ${q.t === "?" ? "?" : show(q.t)}${q.u === "?" ? "?" : q.u}`;
    const askVec = clear("askVec");

    // unbind every known piece from F
    let v = HDC.bind(state.Fn, HDC.bind(state.PLUS, state.EQ));
    for (const s of known) v = HDC.bind(v, state.pieceOf(s, q[s]));
    const knownText = known.filter((s) => q[s] !== null).map((s) => pieceLabel(s, q[s]));

    if (unknown.length === 0) {
      const d = HDC.hamming(v, HDC.zeros(D)) / D;   // = distance between the record and F
      const stored = d < FITS;
      $("askFormula").textContent = `Is “${qText}” in memory?  compare R(${qText}) with F`;
      $("barsTitle").innerHTML = "<strong>Distance between this record and F</strong> (stored facts sit near 0.46, anything else near 0.50):";
      bars([{ label: "R vs F", d }], new Set(stored ? ["R vs F"] : []));
      const truth = matches.length > 0;
      setAnswer(stored === truth, `“${qText}” is ${stored ? "<strong>a stored fact</strong>" : "<strong>not a stored fact</strong>"} (distance ${d.toFixed(3)})` +
        (stored === truth ? "" : ", wrong! The noise is too strong."));
      return;
    }
    if (unknown.length > 2) {
      $("askFormula").textContent = qText;
      $("barsTitle").textContent = "";
      $("bars").innerHTML = "";
      setAnswer(false, "Too many unknowns: use at most two “?”.");
      return;
    }

    $("askFormula").textContent = `F × ${["PLUS", "EQ", ...knownText].join(" × ")}  →  closest ${unknown.length === 1 ? "digit" : "pair"}?`;
    tile(askVec, "what is left", v, true);

    let list;
    if (unknown.length === 1) {
      const s = unknown[0];
      op(askVec, "→");
      tile(askVec, SHIFT[s] ? `undo ρ${SUP[SHIFT[s]]}` : "no shift to undo", HDC.permute(v, -SHIFT[s], D), true);
      list = candidates(s).map((val) => ({ label: val === null ? "no tens" : String(val), val, d: HDC.hamming(v, state.pieceOf(s, val)) / D }));
      $("barsTitle").innerHTML = `<strong>Compare with every digit for the ${NAME[s]}</strong> (Hamming ÷ D; axis zoomed to 0.40–0.53; dashed line = 0.5, unrelated):`;
    } else {
      const [s1, s2] = unknown;
      list = [];
      for (const v1 of candidates(s1)) for (const v2 of candidates(s2)) {
        const f = { ...q, [s1]: v1, [s2]: v2 };
        list.push({ label: factText(f), f, d: HDC.hamming(v, HDC.bind(state.pieceOf(s1, v1), state.pieceOf(s2, v2))) / D });
      }
      list.sort((x, y) => x.d - y.d);
      list = list.slice(0, 10);
      $("barsTitle").innerHTML = `<strong>The 10 closest of all ${candidates(s1).length * candidates(s2).length} possible pairs</strong> (axis zoomed to 0.40–0.53; dashed line = 0.5):`;
    }

    if (unknown.length === 1) {
      const best = list.reduce((x, y) => (y.d < x.d ? y : x));
      bars(list, new Set([best.label]));
      const s = unknown[0];
      const filled = factText({ ...q, [s]: best.val });
      if (matches.length === 1) {
        const ok = matches[0][s] === best.val;
        setAnswer(ok, ok
          ? (best.val === null && s === "t"
            ? `There is <strong>no tens digit</strong>:  ${factText(matches[0])}`
            : `The missing ${NAME[s]} is <strong>${best.label}</strong>:  ${factText(matches[0])}`)
          : `HDC says <strong>${best.label}</strong> (${filled}), wrong! The noise is too strong.`);
      } else {
        setAnswer(best.d >= FITS, best.d >= FITS
          ? `No stored fact fits “${qText}”: every candidate is near 0.50, as it should be.`
          : `HDC says ${filled}, but no stored fact fits “${qText}”.`);
      }
      // show the record of the fact being recalled
      if (matches.length === 1) renderRecord(matches[0]);
    } else {
      const fit = list.filter((x) => x.d < FITS);
      bars(list, new Set(fit.map((x) => x.label)));
      const truth = new Set(matches.map(factText));
      const got = new Set(fit.map((x) => x.label));
      const ok = truth.size === got.size && [...truth].every((t) => got.has(t));
      setAnswer(ok, truth.size === 0
        ? (ok ? `No stored fact fits “${qText}”.` : `HDC suggests ${[...got].join(", ")}, but no stored fact fits.`)
        : ok
          ? `Every fact that fits stands out: <strong>${[...got].join(", ")}</strong>`
          : `HDC found ${[...got].join(", ") || "nothing"}; the true facts are ${[...truth].join(", ")}. The noise is too strong.`);
      if (matches.length) renderRecord(matches[0]);
    }
  }

  /* ---------- wiring ---------- */
  function fillSelect(id, values, value) {
    const sel = $(id);
    for (const [v, t] of values) {
      const o = document.createElement("option");
      o.value = v; o.textContent = t;
      sel.appendChild(o);
    }
    sel.value = value;
  }

  function setQuery(str) {
    const [a, b, t, u] = str.split(",");
    $("sa").value = a; $("sb").value = b; $("st").value = t; $("su").value = u;
    renderQuery();
  }

  function init() {
    const digits = [...Array(10).keys()].map((d) => [String(d), String(d)]);
    fillSelect("sa", [["?", "?"], ...digits], "7");
    fillSelect("sb", [["?", "?"], ...digits], "8");
    fillSelect("st", [["?", "?"], ["-", "–"], ...digits.slice(1)], "?");
    fillSelect("su", [["?", "?"], ...digits], "5");
    for (const s of SLOTS) $("s" + s).addEventListener("change", renderQuery);
    document.querySelectorAll(".presets button").forEach((b) => b.addEventListener("click", () => setQuery(b.dataset.q)));
    $("noise").addEventListener("input", () => { applyNoise(); renderQuery(); });
    $("reseed").addEventListener("click", () => {
      state.seed = Math.floor(Math.random() * 100000);
      build(); applyNoise(); renderStatic(); renderQuery();
    });
    let t;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { renderStatic(); renderQuery(); }, 150); });
    build(); applyNoise(); renderStatic(); renderQuery();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
