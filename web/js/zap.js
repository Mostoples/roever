/* ZAP — efek listrik bergaya kartun/anime gambar tangan (prosedural, tanpa aset).
   Busur = pita pipih bervariasi lebar, tikungan tajam, inti putih + tepi cyan + glow, "boil" tiap 2 frame.
   Dipakai web (fx.js) dan video (video/engine.js). Semua fungsi menggambar ke CanvasRenderingContext2D. */
(function () {
  const Z = window.ZAP = {};
  let r = 1; const seed = s => (r = (s * 2654435761) >>> 0 || 1); const R = () => ((r = Math.imul(r ^ r >>> 15, 2246822507) ^ Math.imul(r ^ r >>> 13, 3266489909)) >>> 0) / 4294967296;
  const C = { edge: "#22D3EE", mid: "#5FEFFF", core: "#F2FFFF", glow: "rgba(34,211,238,.95)" };
  Z.colors = C;

  /* jalur zig-zag kartun: sedikit titik, belokan tegas */
  function path(a, b, kinks, amp) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, pts = [a];
    let sg = R() < .5 ? 1 : -1;
    for (let i = 1; i < kinks; i++) {
      sg = R() < .72 ? -sg : sg;
      const t = i / kinks + (R() - .5) * .7 / kinks, o = sg * (.2 + R() * .9) * amp * L * Math.sin(Math.PI * t) ** .4;
      pts.push([a[0] + dx * t + nx * o, a[1] + dy * t + ny * o]);
    }
    pts.push(b); return pts;
  }
  /* pita: offset kiri-kanan dengan lebar meruncing di ujung */
  function ribbon(x, pts, w0, taper = 1) {
    const L = [], Rr = [], n = pts.length;
    for (let i = 0; i < n; i++) {
      const p = pts[i], q = pts[Math.min(n - 1, i + 1)], o = pts[Math.max(0, i - 1)];
      let tx = q[0] - o[0], ty = q[1] - o[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
      const t = i / (n - 1), w = w0 * (taper ? Math.max(.08, Math.sin(Math.PI * t) ** .55) : 1) * (.7 + R() * .6);
      L.push([p[0] - ty * w, p[1] + tx * w]); Rr.push([p[0] + ty * w * (.6 + R() * .5), p[1] - tx * w * (.6 + R() * .5)]);
    }
    x.beginPath(); L.forEach((p, i) => i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); for (let i = n - 1; i >= 0; i--) x.lineTo(Rr[i][0], Rr[i][1]); x.closePath();
  }
  /* busur utama + kait-kait cabang pendek */
  Z.bolt = function (x, a, b, s, alpha = 1, o = {}) {
    seed(s); const L = Math.hypot(b[0] - a[0], b[1] - a[1]), W = o.width ?? Math.max(3.5, Math.min(18, L * .036));
    const main = path(a, b, o.kinks ?? Math.max(4, Math.min(9, Math.round(L / 55))), o.amp ?? .16), hooks = [];
    for (let i = 0; i < (o.branches ?? 2); i++) {
      const k = 1 + Math.floor(R() * (main.length - 2)), p = main[k], ang = Math.atan2(b[1] - a[1], b[0] - a[0]) + (R() < .5 ? 1 : -1) * (.6 + R() * .9), l = L * (.12 + R() * .16);
      hooks.push(path(p, [p[0] + Math.cos(ang) * l, p[1] + Math.sin(ang) * l], 3, .35));
    }
    x.save(); x.globalAlpha = alpha; x.lineJoin = "miter";
    const fill = (w, col, blur) => { x.shadowColor = C.glow; x.shadowBlur = blur; x.fillStyle = col;
      const st = r; ribbon(x, main, w); x.fill(); hooks.forEach(h => { ribbon(x, h, w * .6); x.fill(); }); r = st; };
    const LT = document.documentElement.dataset.theme === "light", st0 = r; fill(W * 1.35, o.edge || (LT ? "#0E7490" : C.edge), LT ? 10 : 28); r = st0; fill(W * .85, C.mid, 0); r = st0; fill(W * .38, C.core, 6);
    x.restore();
  };
  /* coretan kecil (crackle) di sekitar titik — untuk percikan / klik */
  Z.crackle = function (x, cx, cy, size, s, alpha = 1) {
    seed(s); const n = 3 + Math.floor(R() * 3);
    for (let i = 0; i < n; i++) {
      const a = R() * Math.PI * 2, d0 = size * (.2 + R() * .3), d1 = size * (.65 + R() * .5);
      Z.bolt(x, [cx + Math.cos(a) * d0, cy + Math.sin(a) * d0], [cx + Math.cos(a + (R() - .5) * .8) * d1, cy + Math.sin(a + (R() - .5) * .8) * d1], s * 7 + i, alpha, { width: size * .05 + 1.5, kinks: 3, amp: .4, branches: 0 });
    }
  };
  /* busur yang menyusuri tepi kotak (judul/kartu bermuatan) */
  Z.outline = function (x, rc, s, alpha = 1) {
    seed(s); const pts = [[rc.x, rc.y], [rc.x + rc.w, rc.y], [rc.x + rc.w, rc.y + rc.h], [rc.x, rc.y + rc.h]], k = Math.floor(R() * 4), j = (k + 1) % 4;
    const t0 = R() * .5, t1 = t0 + .25 + R() * .25, P = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
    Z.bolt(x, P(pts[k], pts[j], t0), P(pts[k], pts[j], Math.min(1, t1)), s, alpha, { amp: .08, branches: 1 });
  };
  /* transisi pusaran radial cyan-putih ala kartun. k: 0..1 (masuk lalu keluar) */
  Z.swirl = function (x, w, h, k, rot = 0) {
    const cx = w / 2, cy = h / 2, Rm = Math.hypot(w, h) * .62, e = Math.sin(Math.PI * Math.min(1, Math.max(0, k)));
    if (e <= 0) return; x.save(); x.translate(cx, cy); x.rotate(rot + k * 2.4);
    const N = 14, spin = 1.25;
    x.fillStyle = C.edge; x.globalAlpha = Math.min(1, e * 1.6); x.fillRect(-Rm, -Rm, Rm * 2, Rm * 2);
    x.fillStyle = "#FFFFFF";
    for (let i = 0; i < N; i++) {
      const a0 = i / N * Math.PI * 2, wdt = Math.PI / N * (.55 + .35 * e);
      x.beginPath(); x.moveTo(0, 0);
      for (let j = 0; j <= 16; j++) { const t = j / 16, rr = Rm * t, a = a0 + spin * t * Math.PI * .5; x.lineTo(Math.cos(a - wdt * t) * rr, Math.sin(a - wdt * t) * rr); }
      for (let j = 16; j >= 0; j--) { const t = j / 16, rr = Rm * t, a = a0 + spin * t * Math.PI * .5; x.lineTo(Math.cos(a + wdt * t) * rr, Math.sin(a + wdt * t) * rr); }
      x.closePath(); x.fill();
    }
    const hole = Rm * (1 - e) * 1.1; if (hole > 2) { x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(0, 0, hole, 0, 7); x.fill(); }
    x.restore();
  };
})();
