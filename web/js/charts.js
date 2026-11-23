/* Grafik canvas ringan bergaya neon + gauge SVG. */
(function () {
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  function fit(cv) {
    const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1;
    if (cv.width !== Math.round(r.width * d) || cv.height !== Math.round(r.height * d)) { cv.width = r.width * d; cv.height = r.height * d; }
    const x = cv.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0); return [x, r.width, r.height];
  }
  /* series: [{data:[...], color, label, axis:'l'|'r', fill}] ; opt: {min,max,rmin,rmax,band:[lo,hi],bandR,unit,runit,xlabels} */
  function line(cv, series, opt = {}) {
    if (!cv.offsetParent) return;
    const [x, w, h] = fit(cv), bare = !!opt.bare, pl = bare ? 0 : 44, pr = bare ? 0 : opt.rmax != null ? 44 : 12, pt = bare ? 4 : 12, pb = bare ? 0 : opt.xlabels ? 26 : 14, W = w - pl - pr, H = h - pt - pb;
    x.clearRect(0, 0, w, h);
    const rng = (axis) => {
      const ss = series.filter(s => (s.axis || "l") === axis); if (!ss.length) return [0, 1];
      let lo = axis === "l" ? opt.min : opt.rmin, hi = axis === "l" ? opt.max : opt.rmax;
      const all = ss.flatMap(s => s.data).filter(Number.isFinite);
      if (lo == null) lo = Math.min(...all); if (hi == null) hi = Math.max(...all);
      if (hi - lo < 1e-6) { hi += 1; lo -= 1; } return [lo, hi];
    };
    const L = rng("l"), R = rng("r");
    const Y = (v, a) => { const [lo, hi] = a === "r" ? R : L; return pt + H - (v - lo) / (hi - lo) * H; };
    x.font = "11px JetBrains Mono, monospace"; x.fillStyle = css("--muted"); x.strokeStyle = "rgba(120,200,255,.08)"; x.lineWidth = 1;
    for (let i = 0; i <= 4 && !bare; i++) {
      const yy = pt + H * i / 4; x.beginPath(); x.moveTo(pl, yy); x.lineTo(pl + W, yy); x.stroke();
      const v = L[1] - (L[1] - L[0]) * i / 4; x.textAlign = "right"; x.fillText(+v.toFixed(v < 10 ? 1 : 0) + "", pl - 8, yy + 4);
      if (opt.rmax != null) { const rv = R[1] - (R[1] - R[0]) * i / 4; x.textAlign = "left"; x.fillText(+rv.toFixed(rv < 10 ? 1 : 0) + "", pl + W + 8, yy + 4); }
    }
    for (const [band, a, col] of [[opt.band, "l", "52,211,153"], [opt.bandR, "r", "250,204,21"]]) if (band) {
      x.fillStyle = `rgba(${col},.07)`; x.fillRect(pl, Y(band[1], a), W, Y(band[0], a) - Y(band[1], a));
      x.setLineDash([4, 4]); x.strokeStyle = `rgba(${col},.4)`; [band[0], band[1]].forEach(b => { x.beginPath(); x.moveTo(pl, Y(b, a)); x.lineTo(pl + W, Y(b, a)); x.stroke(); }); x.setLineDash([]);
    }
    if (opt.xlabels) { x.fillStyle = css("--muted"); x.textAlign = "center"; const n = opt.xlabels.length;
      opt.xlabels.forEach((l, i) => x.fillText(l, pl + W * (n === 1 ? .5 : i / (n - 1)), h - 6)); }
    for (const s of series) {
      const d = s.data, n = Math.max(d.length, opt.n || 0); if (d.length < 2) continue;
      const X = i => pl + W * (i + (n - d.length)) / (n - 1);
      x.beginPath(); d.forEach((v, i) => i ? x.lineTo(X(i), Y(v, s.axis)) : x.moveTo(X(i), Y(v, s.axis)));
      if (s.fill) {
        const g = x.createLinearGradient(0, pt, 0, pt + H); g.addColorStop(0, s.color + "55"); g.addColorStop(1, s.color + "00");
        x.save(); x.lineTo(X(d.length - 1), pt + H); x.lineTo(X(0), pt + H); x.closePath(); x.fillStyle = g; x.fill(); x.restore();
        x.beginPath(); d.forEach((v, i) => i ? x.lineTo(X(i), Y(v, s.axis)) : x.moveTo(X(i), Y(v, s.axis)));
      }
      x.strokeStyle = s.color; x.lineWidth = 2; x.shadowColor = s.color; x.shadowBlur = 10; x.lineJoin = "round"; x.stroke(); x.shadowBlur = 0;
      if (s.dot !== false) { const lx = X(d.length - 1), ly = Y(d[d.length - 1], s.axis);
        x.fillStyle = s.color; x.beginPath(); x.arc(lx, ly, 3.5, 0, 7); x.fill(); }
    }
  }
  function bars(cv, vals, opt = {}) {
    if (!cv.offsetParent) return;
    const [x, w, h] = fit(cv), pl = 44, pb = 24, pt = 12, W = w - pl - 12, H = h - pt - pb, mx = opt.max || Math.max(...vals.map(v => Math.max(v.a, v.b || 0))) * 1.1;
    x.clearRect(0, 0, w, h); x.font = "11px JetBrains Mono, monospace";
    for (let i = 0; i <= 4; i++) { const yy = pt + H * i / 4; x.strokeStyle = "rgba(120,200,255,.08)"; x.beginPath(); x.moveTo(pl, yy); x.lineTo(pl + W, yy); x.stroke();
      x.fillStyle = css("--muted"); x.textAlign = "right"; x.fillText(Math.round(mx * (1 - i / 4)), pl - 8, yy + 4); }
    const bw = W / vals.length;
    vals.forEach((v, i) => {
      const hh = v.a / mx * H, X = pl + i * bw + bw * .18;
      const g = x.createLinearGradient(0, pt + H - hh, 0, pt + H); g.addColorStop(0, v.col || "#22D3EE"); g.addColorStop(1, (v.col || "#22D3EE") + "22");
      x.fillStyle = g; x.fillRect(X, pt + H - hh, bw * .64, hh);
      if (v.b != null) { x.strokeStyle = "#FACC15"; x.lineWidth = 2; x.beginPath(); x.moveTo(X - 3, pt + H - v.b / mx * H); x.lineTo(X + bw * .64 + 3, pt + H - v.b / mx * H); x.stroke(); }
      x.fillStyle = css("--ink-2"); x.textAlign = "center"; x.fillText(v.l, X + bw * .32, h - 7);
    });
  }
  /* gauge busur 240° */
  function gauge(el, { label, unit, min, max, band, dec = 0, color = "#22D3EE" }) {
    const R = 46, C = 2 * Math.PI * R, arc = C * 240 / 360;
    el.innerHTML = `<svg viewBox="0 0 120 108"><circle cx="60" cy="60" r="${R}" fill="none" stroke="rgba(120,200,255,.1)" stroke-width="8" stroke-dasharray="${arc} ${C}" transform="rotate(150 60 60)" stroke-linecap="round"/>
      ${band ? `<circle cx="60" cy="60" r="${R + 8}" fill="none" stroke="rgba(52,211,153,.5)" stroke-width="2" stroke-dasharray="${(band[1] - band[0]) / (max - min) * C * (R + 8) / R * 240 / 360} ${C * 2}" stroke-dashoffset="${-(band[0] - min) / (max - min) * C * (R + 8) / R * 240 / 360}" transform="rotate(150 60 60)"/>` : ""}
      <circle class="g-val" cx="60" cy="60" r="${R}" fill="none" stroke="${color}" stroke-width="8" stroke-dasharray="0 ${C}" transform="rotate(150 60 60)" stroke-linecap="round" style="filter:drop-shadow(0 0 6px ${color});transition:stroke-dasharray .6s cubic-bezier(.22,1,.36,1),stroke .3s"/>
      <text x="60" y="62" text-anchor="middle" class="g-num">—</text><text x="60" y="80" text-anchor="middle" class="g-unit">${unit}</text></svg><span>${label}</span>`;
    const v = el.querySelector(".g-val"), n = el.querySelector(".g-num");
    return val => {
      const k = Math.max(0, Math.min(1, (val - min) / (max - min)));
      v.setAttribute("stroke-dasharray", `${arc * k} ${C}`);
      const bad = band && (val < band[0] || val > band[1]) && val > 0;
      v.setAttribute("stroke", bad ? "#F43F5E" : color); el.classList.toggle("alert", !!bad);
      n.textContent = val.toLocaleString("id-ID", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    };
  }
  window.Charts = { line, bars, gauge };
})();
