/* Language recognition with a pre-trained binary HDC model (see py/lang_train.py).
 * 4-gram = rho0(c0) x rho1(c1) x rho2(c2) x rho3(c3);  sentence = bundle of 4-grams (>= half);
 * prediction = closest of the 21 language HVs (Hamming distance).
 */
(function () {
  "use strict";

  const M = window.LANG_MODEL;
  const D = M.D, N = M.n;
  const nshow = () => (window.innerWidth < 560 ? 16 : 32);   // bits drawn per strip
  const SUP = ["⁰", "¹", "²", "³"];
  const $ = (id) => document.getElementById(id);

  /* ---------- load the model ---------- */
  function unpack(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Uint32Array(bytes.buffer);            // little-endian: bit k = word k>>5, bit k&31
  }
  const IM = M.im.map(unpack);
  const AM = M.am.map(unpack);
  const PERM = [...Array(N)].map((_, k) => IM.map((v) => HDC.permute(v, k, D)));
  const IDX = Object.fromEntries([...M.chars].map((c, i) => [c, i]));

  /* ---------- text cleaning, as in the training data ---------- */
  function clean(text) {
    const map = { ä: "ae", ö: "oe", ü: "ue", ß: "ss", å: "aa", æ: "ae", ø: "oe", œ: "oe" };
    let t = text.toLowerCase().replace(/[äöüßåæøœ]/g, (c) => map[c]);
    t = t.normalize("NFD").replace(/[̀-ͯ]/g, "");     // strip accents
    t = t.replace(/\s+/g, " ").replace(/[^a-z ]/g, "");
    return t.replace(/ +/g, " ").trim();
  }

  /* ---------- encoder state ---------- */
  const S = { text: "", truth: null, step: 0, counts: null, timer: null };
  const nGrams = () => Math.max(0, S.text.length - N + 1);

  function gramHV(i) {
    let v = PERM[0][IDX[S.text[i]]];
    for (let k = 1; k < N; k++) v = HDC.bind(v, PERM[k][IDX[S.text[i + k]]]);
    return v;
  }

  function addGram(i, sign) {
    const g = gramHV(i);
    for (let k = 0; k < D; k++) if ((g[k >>> 5] >>> (k & 31)) & 1) S.counts[k] += sign;
  }

  function sentenceHV() {                            // threshold at half the number of 4-grams so far
    const out = HDC.zeros(D);
    for (let k = 0; k < D; k++) if (2 * S.counts[k] >= S.step && S.step > 0) out[k >>> 5] |= (1 << (k & 31));
    return out;
  }

  function goTo(step) {
    step = Math.max(0, Math.min(nGrams(), step));
    while (S.step < step) addGram(S.step++, +1);
    while (S.step > step) addGram(--S.step, -1);
    render();
  }

  function load(text, truth) {
    stop();
    S.text = truth === null ? clean(text) : text;     // test sentences are already clean
    S.truth = truth;
    S.step = 0;
    S.counts = new Int32Array(D);
    renderChips();
    goTo(nGrams() ? 1 : 0);
    document.getElementById("chips").scrollIntoView({ behavior: "smooth", block: "center" });
  }

  /* ---------- drawing ---------- */
  function hvRow(parent, label, v, result, cls) {
    const row = document.createElement("div");
    row.className = "hvrow" + (cls ? " " + cls : "");
    row.innerHTML = `<div class="lab">${label}</div><div></div>`;
    parent.appendChild(row);
    HDC.drawStrip(row.children[1], v, nshow(), result);
    return row;
  }
  const show = (c) => (c === " " ? "␣" : c);

  function renderChips() {
    const el = $("chips");
    el.innerHTML = "";
    [...S.text].forEach((c, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = show(c);
      b.title = `go to the 4-gram starting here`;
      b.addEventListener("click", () => { stop(); goTo(Math.min(i + 1, nGrams())); });
      el.appendChild(b);
    });
  }

  function render() {
    const i = S.step - 1;                             // current 4-gram starts at i
    [...$("chips").children].forEach((b, j) => {
      b.className = j >= i && j < i + N && i >= 0 ? "cur" : j < i ? "done" : "";
    });
    $("progress").textContent = nGrams()
      ? `4-gram ${S.step} of ${nGrams()}` + (S.step === nGrams() ? " (whole sentence encoded)" : "")
      : "Type at least 4 letters.";

    // the current 4-gram
    const g = $("gram");
    g.innerHTML = "";
    if (i >= 0) {
      const head = document.createElement("div");
      head.className = "gramhead";
      head.innerHTML = `<span></span><span>letter HV</span><span></span><span>shifted by its place</span>`;
      g.appendChild(head);
      for (let k = 0; k < N; k++) {
        const c = S.text[i + k];
        const row = document.createElement("div");
        row.className = "gramrow";
        row.innerHTML = `<div class="lab">“${show(c)}” at place ${k}</div><div></div><div class="op">→ ρ${SUP[k]}</div><div></div>`;
        g.appendChild(row);
        HDC.drawStrip(row.children[1], IM[IDX[c]], nshow(), false);
        HDC.drawStrip(row.children[3], PERM[k][IDX[c]], nshow(), false);
      }
      const res = document.createElement("div");
      res.className = "gramrow result";
      const name = [...S.text.slice(i, i + N)].map(show).join("");
      res.innerHTML = `<div class="lab">4-gram “${name}”</div><div class="formula">bind the four shifted HVs:</div><div class="op">=</div><div></div>`;
      g.appendChild(res);
      HDC.drawStrip(res.children[3], gramHV(i), nshow(), true);
    }

    const b = $("bundle");
    b.innerHTML = "";
    const sent = sentenceHV();
    hvRow(b, `sentence (${S.step} 4-grams)`, sent, true);
    renderCompare(sent);
  }

  function renderCompare(sent) {
    const el = $("compare");
    el.innerHTML = "";
    if (!S.step) { $("answer").textContent = "Pick or type a sentence first."; return; }
    const res = AM.map((v, li) => ({ li, d: HDC.hamming(sent, v) / D }))
      .sort((a, b) => M.langs[a.li].name.localeCompare(M.langs[b.li].name));     // fixed, alphabetical
    const best = res.reduce((x, y) => (y.d < x.d ? y : x)).li;
    const Z0 = 0.35, Z1 = 0.52;                       // zoomed axis
    const pos = (d) => Math.max(0, Math.min(100, ((d - Z0) / (Z1 - Z0)) * 100));
    for (const { li, d } of res) {
      const L = M.langs[li];
      const row = document.createElement("div");
      row.className = "cmprow" + (li === best ? " best" : "") + (li === S.truth ? " truth" : "");
      row.innerHTML = `<div class="lab">${L.name}</div><div></div>
        <div class="track"><div class="fill" style="width:${pos(d)}%"></div>
        <div class="half" style="left:${pos(0.5)}%"></div></div><div class="val">${d.toFixed(3)}</div>`;
      el.appendChild(row);
      HDC.drawStrip(row.children[1], AM[li], nshow(), true);
    }
    const done = S.step === nGrams();
    const pred = M.langs[best].name;
    const a = $("answer");
    const wrong = S.truth !== null && done && best !== S.truth;
    a.className = "band answer" + (wrong ? " wrong" : "");
    a.innerHTML = (done ? "Prediction: " : `So far (${S.step} of ${nGrams()} 4-grams): `) + `<strong>${pred}</strong>` +
      (S.truth !== null && done ? (best === S.truth ? ` ✓ (it is ${M.langs[S.truth].name})` : `, but it is ${M.langs[S.truth].name}`) : "");
  }

  /* ---------- controls ---------- */
  function stop() {
    if (S.timer) clearInterval(S.timer);
    S.timer = null;
    $("play").textContent = "▶ Play";
  }
  function play() {
    if (S.timer) return stop();
    if (S.step === nGrams()) goTo(1);
    $("play").textContent = "❚❚ Pause";
    S.timer = setInterval(() => { if (S.step >= nGrams()) stop(); else goTo(S.step + 1); }, 220);
  }

  function renderSamples() {
    const li = +$("lang").value;
    const el = $("samples");
    el.innerHTML = "";
    M.samples[M.langs[li].code].forEach((t) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "sample";
      b.textContent = t;
      b.addEventListener("click", () => {
        el.querySelectorAll(".sample").forEach((x) => x.classList.remove("sel"));
        b.classList.add("sel");
        load(t, li);
      });
      el.appendChild(b);
    });
  }

  function init() {
    $("modelInfo").innerHTML = `21 languages, trained on ${M.numTrain} sentences each; ` +
      `<strong>${(M.accuracy * 100).toFixed(1)}%</strong> correct on ${"20,979"} test sentences.`;
    const sel = $("lang");
    M.langs.forEach((L, i) => {
      const o = document.createElement("option");
      o.value = i; o.textContent = L.name;
      sel.appendChild(o);
    });
    sel.value = M.langs.findIndex((L) => L.code === "eng");
    sel.addEventListener("change", renderSamples);
    renderSamples();
    $("useOwn").addEventListener("click", () => load($("own").value, null));
    $("next").addEventListener("click", () => { stop(); goTo(S.step + 1); });
    $("back").addEventListener("click", () => { stop(); goTo(S.step - 1); });
    $("end").addEventListener("click", () => { stop(); goTo(nGrams()); });
    $("play").addEventListener("click", play);
    let t;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(render, 150); });
    // start with the first English sample, at the first 4-gram
    const first = $("samples").firstChild;
    first.classList.add("sel");
    S.text = first.textContent; S.truth = +sel.value; S.counts = new Int32Array(D);
    renderChips();
    goTo(1);
  }

  document.addEventListener("DOMContentLoaded", init);
})();
