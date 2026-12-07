/* Resonator network on a symbolic visual scene (after Frady, Kent, Olshausen & Sommer 2020).
 * MAP / bipolar: object = color * digit * row * col (element-wise), scene s = sum of objects (+ noise).
 * Resonator: each factor estimate <- sign( sum_i <B_i, s * other estimates> B_i ), updated one after another,
 * starting from the raw superposition of its codebook. Explain away found objects and restart.
 */
(function () {
  "use strict";

  const COLORS = [["blue", "#4C8DFF"], ["green", "#3DDC84"], ["cyan", "#3FD0E0"], ["red", "#FF5A5A"],
                  ["pink", "#FF7AD9"], ["yellow", "#FFD84A"], ["white", "#FFFFFF"]];
  const ROWS3 = ["top", "middle", "bottom"], COLS3 = ["left", "center", "right"];
  const $ = (id) => document.getElementById(id);

  /* ---------- MAP vector helpers (Float32Array of +-1 or sums) ---------- */
  function randPM(N, rand) {
    const v = new Float32Array(N);
    for (let i = 0; i < N; i++) v[i] = rand() < 0.5 ? -1 : 1;
    return v;
  }
  function mul(a, b) { const r = new Float32Array(a.length); for (let i = 0; i < a.length; i++) r[i] = a[i] * b[i]; return r; }
  function dot(a, b) { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function sumOf(list) { const r = new Float32Array(list[0].length); for (const v of list) for (let i = 0; i < r.length; i++) r[i] += v[i]; return r; }

  function makeBooks(N, sizes, seed) {
    return sizes.map((n, f) => [...Array(n)].map((_, i) => randPM(N, HDC.rng(HDC.hashSeed(`f${f}i${i}`, seed)))));
  }
  const objVec = (books, o) => o.reduce((acc, idx, f) => (acc ? mul(acc, books[f][idx]) : books[f][idx].slice()), null);

  function addNoise(s, cos, seed) {                  // noisy vector with a given cosine similarity to s
    if (cos >= 0.999) return s.slice();
    const N = s.length, rand = HDC.rng(seed);
    const norm = Math.sqrt(dot(s, s)) || 1;
    const n = new Float32Array(N);
    for (let i = 0; i < N; i++) {                    // Gaussian noise (Box-Muller)
      n[i] = Math.sqrt(-2 * Math.log(rand() + 1e-12)) * Math.cos(2 * Math.PI * rand());
    }
    const p = dot(n, s) / norm;
    for (let i = 0; i < N; i++) n[i] -= (p * s[i]) / norm; // make it orthogonal to s
    const nn = Math.sqrt(dot(n, n));
    const r = new Float32Array(N);
    for (let i = 0; i < N; i++) r[i] = norm * (cos * (s[i] / norm) + Math.sqrt(1 - cos * cos) * (n[i] / nn));
    return r;
  }

  /* ---------- one resonator run, step by step ---------- */
  class Resonator {
    constructor(s, books, record = true, rand = null) {
      this.s = s; this.books = books; this.F = books.length; this.N = s.length; this.record = record;
      // start: raw superposition of each codebook; on a restart: a randomly weighted superposition
      this.est = books.map((B) => {
        if (!rand) return sumOf(B);
        const r = new Float32Array(this.N);
        for (const b of B) { const w = rand(); for (let i = 0; i < this.N; i++) r[i] += w * b[i]; }
        return r;
      });
      this.f = 0; this.iter = 0; this.changed = false; this.done = false; this.converged = false;
      this.history = books.map(() => []);            // per factor: list of similarity columns
    }
    step() {                                         // update one factor
      if (this.done) return;
      const f = this.f, B = this.books[f];
      let u = this.s.slice();
      for (let g = 0; g < this.F; g++) if (g !== f) for (let i = 0; i < this.N; i++) u[i] *= this.est[g][i];
      const a = B.map((b) => dot(b, u));
      const nw = new Float32Array(this.N);
      for (let k = 0; k < B.length; k++) { const ak = a[k], b = B[k]; for (let i = 0; i < this.N; i++) nw[i] += ak * b[i]; }
      for (let i = 0; i < this.N; i++) nw[i] = nw[i] >= 0 ? 1 : -1;
      const old = this.est[f];
      for (let i = 0; i < this.N && !this.changed; i++) if (old[i] !== nw[i]) this.changed = true;
      this.est[f] = nw;
      if (this.record) this.history[f].push(B.map((b) => dot(b, nw) / this.N));
      this.f = (f + 1) % this.F;
      if (this.f === 0) {                            // one full iteration done
        this.iter++;
        if (!this.changed) { this.done = true; this.converged = true; }
        else if (this.iter >= Resonator.MAX) this.done = true;
        this.changed = false;
      }
    }
    iterate() { do this.step(); while (this.f !== 0 && !this.done); }
    run() { while (!this.done) this.step(); }
    decode() { return this.books.map((B, f) => { const c = B.map((b) => dot(b, this.est[f])); return c.indexOf(Math.max(...c)); }); }
  }
  Resonator.MAX = 60;

  /* =====================  part 1: the 3 x 3 scene  ===================== */
  const P = { N: 1000, seed: 2026, objects: [], color: 2, digit: 7, noise: 1, run: null, found: [], s: null, timer: null };
  const SIZES = [7, 10, 3, 3];
  const NAMES = [COLORS.map((c) => c[0]), [...Array(10).keys()].map(String), ROWS3, COLS3];
  const FACTOR = ["color", "digit", "row", "column"];

  function sceneClean() {
    return P.objects.length ? sumOf(P.objects.map((o) => objVec(P.books, o))) : new Float32Array(P.N);
  }

  function rebuild() {                               // scene or noise changed: restart the search
    stopPlay();
    P.clean = sceneClean();
    P.s = addNoise(P.clean, P.noise, P.seed + 7);
    P.res = P.s.slice();                             // residual after explaining away
    P.found = [];
    P.past = SIZES.map(() => []);
    P.lastF = -1;
    P.attempt = 0;                   // heat-map columns of earlier objects (null = separator)
    P.run = P.objects.length ? new Resonator(P.res, P.books) : null;
    P.status = P.objects.length ? "Ready: press Step, Iterate or Play." : "Place at least one object in the scene.";
    renderScene(); renderVector(); renderSearch();
  }

  /* ----- scene editor ----- */
  function renderPalette() {
    const cp = $("colorPick"), dp = $("digitPick");
    cp.innerHTML = ""; dp.innerHTML = "";
    COLORS.forEach(([name, hex], i) => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "swatch" + (i === P.color ? " sel" : ""); b.style.background = hex; b.title = name;
      b.setAttribute("aria-label", name);
      b.addEventListener("click", () => { P.color = i; renderPalette(); });
      cp.appendChild(b);
    });
    for (let d = 0; d < 10; d++) {
      const b = document.createElement("button");
      b.type = "button"; b.className = "digitbtn" + (d === P.digit ? " sel" : ""); b.textContent = d;
      b.addEventListener("click", () => { P.digit = d; renderPalette(); });
      dp.appendChild(b);
    }
  }

  function renderScene() {
    const g = $("scene");
    g.innerHTML = "";
    const foundCells = new Set(P.found.filter((x) => x.present).map((x) => `${x.o[2]},${x.o[3]}`));
    for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
      const cell = document.createElement("button");
      cell.type = "button";
      const o = P.objects.find((x) => x[2] === r && x[3] === c);
      cell.className = "cell" + (foundCells.has(`${r},${c}`) ? " found" : "");
      cell.setAttribute("aria-label", `${ROWS3[r]} ${COLS3[c]}`);
      if (o) { cell.textContent = o[1]; cell.style.color = COLORS[o[0]][1]; }
      cell.addEventListener("click", () => {
        const i = P.objects.findIndex((x) => x[2] === r && x[3] === c);
        if (i >= 0) P.objects.splice(i, 1);
        else if (P.objects.length < 3) P.objects.push([P.color, P.digit, r, c]);
        else return flash("At most 3 objects: tap an object to remove it first.");
        rebuild();
      });
      g.appendChild(cell);
    }
    $("sceneText").textContent = P.objects.length
      ? "Scene: " + P.objects.map((o) => `${NAMES[0][o[0]]} ${o[1]} (${ROWS3[o[2]]} ${COLS3[o[3]]})`).join(", ")
      : "Empty scene.";
  }
  function flash(msg) { $("sceneText").textContent = msg; }

  /* ----- scene vector as a small bar plot of its first elements ----- */
  function renderVector() {
    const cv = $("svec"), W = cv.clientWidth || 600, H = 90, dpr = window.devicePixelRatio || 1, n = 64;
    cv.width = W * dpr; cv.height = H * dpr;
    const ctx = cv.getContext("2d"); ctx.scale(dpr, dpr); ctx.clearRect(0, 0, W, H);
    const css = getComputedStyle(document.documentElement);
    const ink = css.getPropertyValue("--ink").trim(), pri = css.getPropertyValue("--pri").trim(), pale = css.getPropertyValue("--pale").trim();
    const max = 3.5, mid = H / 2, bw = W / n;
    ctx.strokeStyle = ink; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, mid); ctx.lineTo(W, mid); ctx.stroke();
    for (let i = 0; i < n; i++) {
      const v = P.s[i], c = P.clean[i];
      const h = Math.max(-1, Math.min(1, v / max)) * (H / 2 - 4);
      ctx.fillStyle = pri; ctx.fillRect(i * bw + 1, Math.min(mid, mid - h), bw - 2, Math.abs(h) || 1);
      if (P.noise < 0.999) {                           // outline = clean value
        const hc = (c / max) * (H / 2 - 4);
        ctx.strokeStyle = ink; ctx.lineWidth = 1.2;
        ctx.strokeRect(i * bw + 1.5, Math.min(mid, mid - hc), bw - 3, Math.abs(hc) || 1);
      }
    }
    $("noiseOut").textContent = P.noise >= 0.999 ? "none (similarity 1.00)" : `similarity to the clean scene ${P.noise.toFixed(2)}`;
    $("svecNote").textContent = P.noise >= 0.999
      ? "First 64 of the 1,000 elements. With k objects each element is a sum of k values of ±1."
      : "First 64 of the 1,000 elements. Bars = noisy vector, outlines = clean vector.";
  }


  /* ----- the network diagram (after Figure 1 of the paper), highlighted live ----- */
  const HAT = ["c\u0302", "d\u0302", "v\u0302", "h\u0302"];
  const BOOK = ["C Cᵀ", "D Dᵀ", "V Vᵀ", "H Hᵀ"];
  function bestGuess(f) {
    const cur = P.run ? P.run.history[f] : [];
    const hist = P.past[f].concat(cur);
    const last = [...hist].reverse().find((x) => x);
    return last ? NAMES[f][last.indexOf(Math.max(...last))] : "…";
  }
  function renderDiagram() {
    const svg = $("diagram");
    const css = getComputedStyle(document.documentElement);
    const C = { ink: css.getPropertyValue("--ink").trim(), pri: css.getPropertyValue("--pri").trim(),
                pale: css.getPropertyValue("--pale").trim(), tint: css.getPropertyValue("--tint").trim() };
    const Y = [52, 128, 204, 280], L = P.lastF;
    const parts = [`<defs>
      <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${C.ink}"/></marker>
      <marker id="ahp" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${C.pri}"/></marker>
      <marker id="ahl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${C.pale}"/></marker></defs>`];
    // feedback lines first (underneath)
    const busX = (f) => 468 + 18 * f;
    for (let f = 0; f < 4; f++) {
      const others = [0, 1, 2, 3].filter((g) => g !== f);
      for (const g of [0, 1, 2, 3]) {
        if (g === f) continue;
        const k = [0, 1, 2, 3].filter((x) => x !== g).indexOf(f);     // which of g's three inputs
        const lane = Y[g] - 23 - 6 * k, dropX = 118 + 38 * k;
        const on = g === L;
        parts.push(`<path d="M392 ${Y[f]} H${busX(f)} V${lane} H${dropX} V${Y[g] - 17}" fill="none"
          stroke="${on ? C.pri : C.pale}" stroke-width="${on ? 2.2 : 1.2}" marker-end="url(#${on ? "ahp" : "ahl"})"/>`);
      }
      void others;
    }
    // input s and its bus
    parts.push(`<text x="10" y="${(Y[0] + Y[3]) / 2 + 6}" font-size="20" font-weight="800" fill="${C.ink}">s</text>
      <path d="M26 ${(Y[0] + Y[3]) / 2} H40 M40 ${Y[0]} V${Y[3]}" stroke="${C.ink}" stroke-width="1.6" fill="none"/>`);
    for (let f = 0; f < 4; f++) {
      const y = Y[f], on = f === L, col = on ? C.pri : C.ink, w = on ? 2.4 : 1.4, fill = on ? C.tint : "#FFFFFF";
      const others = [0, 1, 2, 3].filter((g) => g !== f).map((g) => HAT[g]).join(" × ");
      parts.push(`
        <path d="M40 ${y} H68" stroke="${col}" stroke-width="${w}" marker-end="url(#${on ? "ahp" : "ah"})"/>
        <rect x="70" y="${y - 17}" width="162" height="34" rx="6" fill="${fill}" stroke="${col}" stroke-width="${w}"/>
        <text x="151" y="${y + 6}" font-size="16" font-weight="700" text-anchor="middle" fill="${C.ink}">s × ${others}</text>
        <path d="M232 ${y} H250" stroke="${col}" stroke-width="${w}" marker-end="url(#${on ? "ahp" : "ah"})"/>
        <rect x="252" y="${y - 17}" width="60" height="34" rx="4" fill="${fill}" stroke="${col}" stroke-width="${w}"/>
        <text x="282" y="${y + 5}" font-size="14" font-weight="800" text-anchor="middle" fill="${C.ink}">${BOOK[f]}</text>
        <path d="M312 ${y} H328" stroke="${col}" stroke-width="${w}" marker-end="url(#${on ? "ahp" : "ah"})"/>
        <circle cx="345" cy="${y}" r="15" fill="${fill}" stroke="${col}" stroke-width="${w}"/>
        <text x="345" y="${y + 5}" font-size="13" font-weight="800" text-anchor="middle" fill="${C.ink}">±1</text>
        <path d="M360 ${y} H392" stroke="${col}" stroke-width="${w}"/>
        <text x="398" y="${y - 3}" font-size="17" font-weight="800" fill="${col}">${HAT[f]}</text>
        <text x="398" y="${y + 15}" font-size="14" font-weight="700" fill="${col}">${bestGuess(f)}</text>`);
    }
    svg.innerHTML = parts.join("");
  }

  /* ----- heat maps ----- */
  function heat(canvas, hist, labels, best) {
    const rows = labels.length, cols = Math.max(hist.length, 1);
    const cw = 14, rh = 16, lab = 62, W = lab + Math.max(cols, 8) * cw, H = rows * rh;
    const dpr = window.devicePixelRatio || 1;
    canvas.width = W * dpr; canvas.height = H * dpr; canvas.style.width = W + "px"; canvas.style.height = H + "px";
    const ctx = canvas.getContext("2d"); ctx.scale(dpr, dpr); ctx.clearRect(0, 0, W, H);
    ctx.font = "600 11px Inter, system-ui, sans-serif"; ctx.textBaseline = "middle"; ctx.textAlign = "right";
    const lerp = (a, b, t) => Math.round(a + (b - a) * t);
    const T = [230, 238, 248], Nv = [15, 42, 74];      // tint -> navy
    for (let r = 0; r < rows; r++) {
      ctx.fillStyle = r === best ? "#1E5AA8" : "#15243B";
      ctx.fillText(labels[r], lab - 6, r * rh + rh / 2);
      for (let c = 0; c < hist.length; c++) {
        if (!hist[c]) continue;                           // separator between objects
        const t = Math.max(0, Math.min(1, hist[c][r]));
        ctx.fillStyle = `rgb(${lerp(T[0], Nv[0], t)},${lerp(T[1], Nv[1], t)},${lerp(T[2], Nv[2], t)})`;
        ctx.fillRect(lab + c * cw, r * rh + 1, cw - 1, rh - 2);
      }
    }
  }

  function renderSearch() {
    const run = P.run;
    const wrap = $("heatmaps");
    wrap.innerHTML = "";
    FACTOR.forEach((name, f) => {
      const box = document.createElement("div");
      box.className = "heatbox";
      const hist = P.past[f].concat(run ? run.history[f] : []);
      const cur = run ? run.history[f] : [];
      const last = cur.length ? cur[cur.length - 1] : [...hist].reverse().find((x) => x);
      const best = last ? last.indexOf(Math.max(...last)) : -1;
      box.innerHTML = `<div class="heathead">${name}: <strong>${best >= 0 ? NAMES[f][best] : "…"}</strong></div><canvas></canvas>`;
      wrap.appendChild(box);
      heat(box.lastChild, hist, NAMES[f], best);
    });
    renderDiagram();
    $("status").innerHTML = P.status;
    const list = $("foundList");
    list.innerHTML = P.found.map((x, i) => {
      const truth = P.objects.some((o) => o.every((v, k) => v === x.o[k]));
      return `<li>${x.present
        ? `<span class="chip" style="color:${COLORS[x.o[0]][1]}">${x.o[1]}</span> ${NAMES[0][x.o[0]]} ${x.o[1]}, ${ROWS3[x.o[2]]} ${COLS3[x.o[3]]} · ${x.iter} iterations ${truth ? "✓" : "✗ not in the scene"}`
        : "Nothing left: the remaining vector matches no object."}</li>`;
    }).join("");
    $("iterInfo").textContent = run ? `Object ${P.found.filter((x) => x.present).length + 1}, iteration ${run.iter + (run.f ? 1 : 0)}${run.f ? `, next update: ${FACTOR[run.f]}` : ""}` : "";
  }

  /* ----- search control ----- */
  function afterStep() {
    const run = P.run;
    if (run) P.lastF = (run.f + run.F - 1) % run.F;   // the factor that was just updated
    if (run && run.done) finishObject();
    else if (run) P.status = `Searching for object ${P.found.filter((x) => x.present).length + 1}: ` +
      `iteration ${run.iter + (run.f ? 1 : 0)}, just updated the ${FACTOR[P.lastF]} guess.`;
    renderScene(); renderSearch();
  }

  function finishObject() {
    const run = P.run;
    run.history.forEach((h, f) => { P.past[f].push(...h, null); });
    const o = run.decode();
    const v = objVec(P.books, o);
    const present = dot(v, P.res) / P.N > 0.5;       // does the found object really explain part of s?
    const label = `${NAMES[0][o[0]]} ${o[1]}, ${ROWS3[o[2]]} ${COLS3[o[3]]}`;
    if (!present && P.attempt < 3 && P.found.filter((x) => x.present).length < P.objects.length) {
      P.attempt++;                                   // spurious mix of several objects: restart
      P.status = `Converged to <strong>${label}</strong>, but that matches nothing in s: a spurious mix of ` +
        `parts of different objects. Restarting from a random guess (attempt ${P.attempt + 1})…`;
      P.run = new Resonator(P.res, P.books, true, HDC.rng(P.seed * 7 + P.found.length * 31 + P.attempt));
      return;
    }
    P.attempt = 0;
    P.found.push({ o, iter: run.iter, present, converged: run.converged });
    if (present) {
      for (let i = 0; i < P.N; i++) P.res[i] -= v[i];  // explain away
      P.status = run.converged
        ? `Converged after ${run.iter} iterations: <strong>${label}</strong>. Explained away; searching again…`
        : `No clean convergence after ${run.iter} iterations; best guess <strong>${label}</strong>.`;
      P.run = P.found.length < 6 ? new Resonator(P.res, P.books) : null;
    } else {
      const allFound = P.objects.every((t) => P.found.some((x) => x.present && x.o.every((v2, k) => v2 === t[k])));
      P.status = allFound ? "Done: nothing is left in the scene vector."
        : "Stopped: what is left no longer matches any object. Some objects were missed: the noise is too strong.";
      P.run = null;
      stopPlay();
    }
    const ok = P.objects.every((t) => P.found.some((x) => x.present && x.o.every((v2, k) => v2 === t[k])));
    if (!P.run || (ok && P.found.filter((x) => x.present).length === P.objects.length)) {
      if (ok) P.status = `All ${P.objects.length} object${P.objects.length > 1 ? "s" : ""} found. ` +
        `Brute force would compare against all 630 possible objects; the resonator only compares with the 23 codevectors per iteration.`;
      P.run = null;
      stopPlay();
    }
  }

  function stopPlay() { if (P.timer) clearInterval(P.timer); P.timer = null; $("play").textContent = "▶ Play"; }

  /* =====================  part 2: make it harder  ===================== */
  function trial(N, grid, k, cos, seed) {
    const sizes = [7, 10, grid, grid];
    const books = makeBooks(N, sizes, seed);
    const rand = HDC.rng(seed * 13 + 5), objs = [];
    while (objs.length < k) {
      const o = sizes.map((n) => Math.floor(rand() * n));
      if (!objs.some((x) => x.every((v, i) => v === o[i]))) objs.push(o);
    }
    let s = addNoise(sumOf(objs.map((o) => objVec(books, o))), cos, seed + 99);
    const found = [];
    let iters = 0;
    for (let j = 0; j < k; j++) {
      let o, v;
      for (let attempt = 0; attempt < 4; attempt++) {  // check against s; restart if it is a spurious mix
        const r = new Resonator(s, books, false, attempt ? rand : null);
        r.run();
        iters += r.iter;
        o = r.decode();
        v = objVec(books, o);
        if (dot(v, s) / N > 0.5) break;
      }
      found.push(o);
      for (let i = 0; i < N; i++) s[i] -= v[i];
    }
    const ok = objs.every((t) => found.some((o) => o.every((v, i) => v === t[i])));
    return { ok, iters: iters / k };
  }

  function runBatch() {
    const N = +$("hN").value, grid = +$("hGrid").value, k = +$("hObj").value, cos = +$("hNoise").value / 100;
    const total = 20;
    let done = 0, ok = 0, it = 0;
    $("hRun").disabled = true;
    const row = document.createElement("tr");
    $("hResults").prepend(row);
    const seed0 = Math.floor(Math.random() * 1e6);
    const space = 7 * 10 * grid * grid;
    const tick = () => {
      const r = trial(N, grid, k, cos, seed0 + done);
      done++; ok += r.ok; it += r.iters;
      row.innerHTML = `<td>${N.toLocaleString("en")}</td><td>${grid} × ${grid}</td><td>${k}</td><td>${cos.toFixed(2)}</td>` +
        `<td>${space.toLocaleString("en")}</td><td><strong>${Math.round((100 * ok) / done)}%</strong> (${done}/${total})</td><td>${(it / done).toFixed(1)}</td>`;
      if (done < total) setTimeout(tick, 0); else $("hRun").disabled = false;
    };
    tick();
  }

  /* =====================  wiring  ===================== */
  function init() {
    P.books = makeBooks(P.N, SIZES, P.seed);
    $("seedOut").textContent = P.seed;
    renderPalette();
    // the example from the paper: cyan 7 top-left, pink 3 top-right, red 8 middle-left
    P.objects = [[2, 7, 0, 0], [4, 3, 0, 2], [3, 8, 1, 0]];
    rebuild();

    $("paper").addEventListener("click", () => { P.objects = [[2, 7, 0, 0], [4, 3, 0, 2], [3, 8, 1, 0]]; rebuild(); });
    $("randomScene").addEventListener("click", () => {
      const k = 1 + Math.floor(Math.random() * 3), cells = [...Array(9).keys()].sort(() => Math.random() - 0.5).slice(0, k);
      P.objects = cells.map((c) => [Math.floor(Math.random() * 7), Math.floor(Math.random() * 10), Math.floor(c / 3), c % 3]);
      rebuild();
    });
    $("clearScene").addEventListener("click", () => { P.objects = []; rebuild(); });
    $("noise").addEventListener("input", (e) => { P.noise = +e.target.value / 100; rebuild(); });
    $("reseed").addEventListener("click", () => {
      P.seed = Math.floor(Math.random() * 100000); $("seedOut").textContent = P.seed;
      P.books = makeBooks(P.N, SIZES, P.seed); rebuild();
    });
    $("step").addEventListener("click", () => { stopPlay(); if (P.run) { P.run.step(); afterStep(); } });
    $("iterate").addEventListener("click", () => { stopPlay(); if (P.run) { P.run.iterate(); afterStep(); } });
    $("play").addEventListener("click", () => {
      if (P.timer) return stopPlay();
      if (!P.run) rebuild();
      if (!P.run) return;
      $("play").textContent = "❚❚ Pause";
      P.timer = setInterval(() => { if (!P.run) return stopPlay(); P.run.step(); afterStep(); }, 650);
    });
    $("restart").addEventListener("click", rebuild);
    $("hRun").addEventListener("click", runBatch);
    for (const id of ["hN", "hGrid", "hObj", "hNoise"]) {
      $(id).addEventListener("input", () => {
        $("hNOut").textContent = (+$("hN").value).toLocaleString("en");
        $("hGridOut").textContent = `${$("hGrid").value} × ${$("hGrid").value}`;
        $("hObjOut").textContent = $("hObj").value;
        $("hNoiseOut").textContent = (+$("hNoise").value / 100).toFixed(2);
        const g = +$("hGrid").value;
        $("hSpace").textContent = (7 * 10 * g * g).toLocaleString("en");
      });
      $(id).dispatchEvent(new Event("input"));
    }
    let t;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { renderVector(); }, 150); });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
