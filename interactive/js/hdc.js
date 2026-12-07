/* Minimal binary HDC library for the browser demos.
 * Hypervectors are packed bits in Uint32Array (32 elements per word).
 * Plain script (no modules) so pages also work when opened as local files.
 * Exposes a global `HDC` object.
 */
(function (global) {
  "use strict";

  /* ---------- seeded random numbers (mulberry32) ---------- */
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* string -> 32-bit seed (so "dollar" always gives the same vector for a given seed) */
  function hashSeed(str, seed) {
    let h = (2166136261 ^ seed) >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h;
  }

  const words = (D) => Math.ceil(D / 32);
  const tailMask = (D) => (D % 32 === 0 ? 0xFFFFFFFF : ((1 << (D % 32)) - 1) >>> 0);

  /* random hypervector: each bit 0/1 with probability 1/2 */
  function random(D, rand) {
    const v = new Uint32Array(words(D));
    for (let i = 0; i < v.length; i++) v[i] = Math.floor(rand() * 4294967296) >>> 0;
    v[v.length - 1] &= tailMask(D);
    return v;
  }

  /* binding = XOR */
  function bind(a, b) {
    const r = new Uint32Array(a.length);
    for (let i = 0; i < a.length; i++) r[i] = (a[i] ^ b[i]) >>> 0;
    return r;
  }

  /* bundling of three vectors = bitwise majority */
  function majority3(a, b, c) {
    const r = new Uint32Array(a.length);
    for (let i = 0; i < a.length; i++) r[i] = ((a[i] & b[i]) | (a[i] & c[i]) | (b[i] & c[i])) >>> 0;
    return r;
  }

  /* bundling of any number of vectors = per-element majority; ties broken by `tie` (a random HV) */
  function bundle(list, D, tie) {
    const n = list.length;
    const r = new Uint32Array(words(D));
    for (let k = 0; k < D; k++) {
      const w = k >>> 5, b = k & 31;
      let ones = 0;
      for (const v of list) ones += (v[w] >>> b) & 1;
      let bit = 2 * ones > n ? 1 : 0;
      if (2 * ones === n && tie) bit = (tie[w] >>> b) & 1;
      if (bit) r[w] |= (1 << b);
    }
    return r;
  }

  function popcount32(x) {
    x = x - ((x >>> 1) & 0x55555555);
    x = (x & 0x33333333) + ((x >>> 2) & 0x33333333);
    return (Math.imul((x + (x >>> 4)) & 0x0F0F0F0F, 0x01010101) >>> 24);
  }

  /* Hamming distance (number of differing bits) */
  function hamming(a, b) {
    let d = 0;
    for (let i = 0; i < a.length; i++) d += popcount32((a[i] ^ b[i]) >>> 0);
    return d;
  }

  /* flip exactly `count` distinct random bits */
  function flip(v, D, count, rand) {
    const r = new Uint32Array(v);
    const idx = Array.from({ length: D }, (_, i) => i);
    for (let i = 0; i < count; i++) {           // partial Fisher-Yates
      const j = i + Math.floor(rand() * (D - i));
      [idx[i], idx[j]] = [idx[j], idx[i]];
      const k = idx[i];
      r[k >>> 5] ^= (1 << (k & 31));
    }
    return r;
  }

  function bit(v, k) { return (v[k >>> 5] >>> (k & 31)) & 1; }

  /* cleanup: nearest item in an item memory {name: hv} by Hamming distance */
  function cleanup(query, memory) {
    let best = null, bestD = Infinity;
    for (const [name, hv] of Object.entries(memory)) {
      const d = hamming(query, hv);
      if (d < bestD) { best = name; bestD = d; }
    }
    return { name: best, distance: bestD };
  }

  /* draw the first `n` bits of a HV into a container as coloured cells */
  function drawStrip(el, v, n, result) {
    el.classList.add("strip");
    if (result) el.classList.add("result");
    el.style.setProperty("--cells", n);
    if (el.children.length !== n) {
      el.innerHTML = "";
      for (let k = 0; k < n; k++) el.appendChild(document.createElement("i"));
    }
    for (let k = 0; k < n; k++) el.children[k].className = bit(v, k) ? "on" : "";
  }

  /* cyclic permutation rho^k: bit i moves to position (i + k) mod D */
  function permute(v, k, D) {
    const r = new Uint32Array(v.length);
    k = ((k % D) + D) % D;
    if (k === 0) { r.set(v); return r; }
    for (let i = 0; i < D; i++) {
      if ((v[i >>> 5] >>> (i & 31)) & 1) {
        const j = (i + k) % D;
        r[j >>> 5] |= (1 << (j & 31));
      }
    }
    return r;
  }

  function zeros(D) { return new Uint32Array(words(D)); }

  /* grid for drawing all D bits as a near-square tile: 1024 -> 32 x 32 */
  function tileGrid(D) {
    const cols = 2 ** Math.ceil(Math.log2(D) / 2);
    return { cols, rows: Math.ceil(D / cols) };
  }

  /* draw all D bits on a canvas, sized by CSS; sharp on high-DPI screens */
  function drawTile(canvas, v, D, result) {
    const { cols, rows } = tileGrid(D);
    const css = canvas.getBoundingClientRect().width || 120;
    const dpr = window.devicePixelRatio || 1;
    const cell = Math.max(1, Math.floor((css * dpr) / cols));
    const gap = cell >= 5 ? 1 : 0;
    canvas.width = cell * cols;
    canvas.height = cell * rows;
    const ctx = canvas.getContext("2d");
    const css_ = getComputedStyle(document.documentElement);
    const on = css_.getPropertyValue(result ? "--navy" : "--pri").trim();
    const off = result ? "#CFDDF0" : css_.getPropertyValue("--pale").trim();
    ctx.fillStyle = off;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    if (gap) {                                  // draw cell borders as background gaps
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let k = 0; k < D; k++) {
        ctx.fillStyle = bit(v, k) ? on : off;
        ctx.fillRect((k % cols) * cell, Math.floor(k / cols) * cell, cell - gap, cell - gap);
      }
    } else {
      ctx.fillStyle = on;
      for (let k = 0; k < D; k++) if (bit(v, k)) ctx.fillRect((k % cols) * cell, Math.floor(k / cols) * cell, cell, cell);
    }
  }

  global.HDC = { permute, zeros, tileGrid, drawTile, rng, hashSeed, random, bind, majority3, bundle, hamming, flip, bit, cleanup, drawStrip };
})(window);
