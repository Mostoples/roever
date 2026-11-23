"""Tambahkan tipe scene v2 (duo, wiring, potmap) ke video/engine.js + CSS. Idempoten."""
import os
D = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(D, "engine.js"); s = open(p, encoding="utf-8").read()
NEW = r'''
    /* dua bentuk modul berdampingan */
    duo(s, el) {
      el.innerHTML = `<div class="center"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2>
        <div class="duo">${s.items.map(it => `<figure class="glass"><img src="${it.src}"><figcaption><b>${it.t}</b><span>${it.d}</span></figcaption></figure>`).join("")}</div></div>`;
      const figs = el.querySelectorAll("figure"), heads = el.querySelectorAll(".chip,.mid");
      return (lt, ctx) => {
        heads.forEach((x, i) => x.style.opacity = P(lt, .1 + i * .2, .5));
        figs.forEach((f, i) => { f.style.opacity = P(lt, .5 + i * .35, .5); f.style.transform = `translateY(${50 * (1 - P(lt, .5 + i * .35, .7))}px)`; });
        const b = boil(lt); if (lt > 1.4) figs.forEach((f, i) => { const r = f.getBoundingClientRect(); if ((b + i) % 6 < 2) ZAP.crackle(ctx.x, r.left + r.width * (.2 + .6 * i), r.top + 30, 60, b * 7 + i, .9); });
      };
    },
    /* skema seri vs paralel: pod = baterai, pulsa energi mengalir ke hub */
    wiring(s, el) {
      el.innerHTML = `<div class="wire-head"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1} <span class="grad">${s.l2}</span></h2></div>
        <div class="wire-lab" style="left:7%">SERI · saluran irigasi<small>tegangan bertambah</small></div><div class="wire-lab" style="left:58%">PARALEL · sungai lebar<small>arus bertambah</small></div>`;
      const heads = el.querySelectorAll(".wire-head > *,.wire-lab");
      const pod = (x, cx, cy, w, on) => {
        x.save(); x.fillStyle = "#0EA5E9"; x.strokeStyle = "#062033"; x.lineWidth = 4;
        x.beginPath(); x.roundRect(cx - w / 2, cy - w * .22, w, w * .44, w * .2); x.fill(); x.stroke();
        x.fillStyle = "#F4F8FB"; x.fillRect(cx + w * .28, cy - w * .2, w * .1, w * .4);
        x.fillStyle = "#FACC15"; x.beginPath(); x.roundRect(cx + w / 2, cy - w * .08, w * .1, w * .16, 4); x.fill(); x.stroke();
        x.strokeStyle = on ? "#7DF9FF" : "#24435a"; x.lineWidth = 5; x.shadowColor = "#22D3EE"; x.shadowBlur = on ? 18 : 0;
        x.beginPath(); x.arc(cx - w * .12, cy, w * .12, 0, 7); x.stroke(); x.restore();
      };
      const pulse = (x, pts, t, n = 4) => {
        const seg = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); tot += l; }
        x.save(); x.strokeStyle = "rgba(34,211,238,.35)"; x.lineWidth = 6; x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.stroke();
        for (let k = 0; k < n; k++) { let d = ((t * .35 + k / n) % 1) * tot, i = 0; while (d > seg[i] && i < seg.length - 1) d -= seg[i++];
          const u = d / seg[i], px = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, py = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u;
          x.fillStyle = "#F2FFFF"; x.shadowColor = "#22D3EE"; x.shadowBlur = 20; x.beginPath(); x.arc(px, py, 7, 0, 7); x.fill(); }
        x.restore();
      };
      const hub = (x, cx, cy, lvl) => { x.save(); x.fillStyle = "#F4F8FB"; x.strokeStyle = "#062033"; x.lineWidth = 4; x.beginPath(); x.roundRect(cx - 55, cy - 80, 110, 160, 14); x.fill(); x.stroke();
        for (let i = 0; i < 5; i++) { x.fillStyle = i < lvl ? "#FACC15" : "#1E2A36"; x.fillRect(cx - 35, cy + 55 - i * 26, 70, 18); }
        x.fillStyle = "#EAF6FF"; x.font = "700 20px JetBrains Mono"; x.textAlign = "center"; x.fillText("HUB", cx, cy - 92); x.restore(); };
      return (lt, ctx) => {
        heads.forEach((h, i) => h.style.opacity = P(lt, .1 + i * .2, .5));
        const x = ctx.x, W = ctx.W, H = ctx.H, on = i => lt > 1 + i * .35, b = boil(lt), wp = 120;
        const sy = H * .5, sx = i => W * (.11 + i * .1);
        for (let i = 0; i < 4; i++) if (lt > .6 + i * .3) pod(x, sx(i), sy, wp, on(i));
        const px = W * .66, py = i => H * (.42 + i * .1);
        for (let i = 0; i < 4; i++) if (lt > .6 + i * .3) pod(x, px, py(i), wp, on(i));
        if (lt > 2) {
          pulse(x, [[sx(0) - 72, sy], [sx(3) + 72, sy], [W * .5, sy], [W * .5, H * .86], [W * .555, H * .86]], lt);
          for (let i = 0; i < 4; i++) pulse(x, [[px + 72, py(i)], [W * .8, py(i)], [W * .8, H * .86], [W * .685, H * .86]], lt + i * .2, 2);
          hub(x, W * .62, H * .84, Math.min(5, Math.floor((lt - 2) * 1.6)));
          if (b % 5 < 2) ZAP.crackle(x, W * .62, H * .74, 90, b, 1);
        }
      };
    },
    /* peta potensi: jaringan sungai tergambar, titik modul muncul, counter naik */
    potmap(s, el) {
      el.innerHTML = `<div class="map-copy"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2}</span></h2>
        <div class="map-stats"><div><b class="mono mN">0</b><span>titik modul</span></div><div><b class="mono mP">0</b><span>kW terpasang</span></div><div><b class="mono mH">0</b><span>rumah terlayani*</span></div></div>
        <p class="desc" style="font-size:19px">${s.note || ""}</p></div>`;
      seed(77); const W = window.VIDEO.w, H = window.VIDEO.h, ox = W * .44, ow = W * .53;
      const main = []; for (let i = 0; i <= 120; i++) { const t = i / 120; main.push([ox + ow * t, H * (.5 + .16 * Math.sin(t * 5.5) + .05 * Math.sin(t * 17))]); }
      const br = []; for (let k = 0; k < 9; k++) { const p0 = main[10 + Math.floor(R() * 100)], up = k % 2 ? 1 : -1, L = H * (.16 + R() * .2), dx = (R() - .3) * 120, pts = [];
        for (let i = 0; i <= 40; i++) { const t = i / 40; pts.push([p0[0] + dx * t + 14 * Math.sin(t * 9), p0[1] + up * L * t]); } br.push(pts); }
      const nodes = []; main.forEach((p, i) => i % 7 === 3 && nodes.push({ p, big: 1 })); br.forEach(b => b.forEach((p, i) => i % 6 === 4 && nodes.push({ p, big: 0 })));
      nodes.sort((a, b) => a.p[0] - b.p[0]);
      const heads = el.querySelectorAll(".map-copy > *"), nN = el.querySelector(".mN"), nP = el.querySelector(".mP"), nH = el.querySelector(".mH");
      const draw = (x, pts, k, w, c) => { const n = Math.floor(pts.length * clamp(k)); if (n < 2) return; x.save(); x.strokeStyle = c; x.lineWidth = w; x.lineCap = "round"; x.shadowColor = "#22D3EE"; x.shadowBlur = 14;
        x.beginPath(); for (let i = 0; i < n; i++) i ? x.lineTo(...pts[i]) : x.moveTo(...pts[i]); x.stroke(); x.restore(); };
      return (lt, ctx) => {
        heads.forEach((h, i) => h.style.opacity = P(lt, .1 + i * .2, .5)); const x = ctx.x;
        draw(x, main, P(lt, .2, 1.4), 18, "rgba(34,211,238,.35)"); draw(x, main, P(lt, .2, 1.4), 4, "#9FF5FF");
        br.forEach((b, i) => { draw(x, b, P(lt, 1 + i * .12, .9), 8, "rgba(34,211,238,.3)"); draw(x, b, P(lt, 1 + i * .12, .9), 2.5, "#A5F3FC"); });
        const shown = Math.floor(nodes.length * P(lt, 2.2, s.dur - 3.6)); let kw = 0;
        for (let i = 0; i < shown; i++) { const n = nodes[i]; kw += n.big ? .283 * 6 : .0174 * 25 * .8;
          x.save(); x.fillStyle = "#FACC15"; x.shadowColor = "#FACC15"; x.shadowBlur = 18; x.beginPath(); x.arc(n.p[0], n.p[1], n.big ? 10 : 6, 0, 7); x.fill(); x.restore();
          if (i >= shown - 2) ZAP.crackle(x, n.p[0], n.p[1], 46, i * 13 + boil(lt), .9); }
        nN.textContent = shown; nP.textContent = kw.toLocaleString("id-ID", { maximumFractionDigits: 1 }); nH.textContent = Math.round(kw * 24 / 2).toLocaleString("id-ID");
      };
    },
'''
if "potmap(s, el)" not in s:
    i = s.index("  };\n\n  E.build"); s = s[:i] + NEW + s[i:]
    open(p, "w", encoding="utf-8").write(s)
CSS = '''
.duo{display:grid;grid-template-columns:1fr 1fr;gap:34px;margin-top:40px;width:100%;max-width:1600px}
.duo figure{margin:0;border-radius:26px;padding:20px;text-align:left}
.duo img{width:100%;height:440px;object-fit:contain;filter:drop-shadow(0 20px 40px rgba(0,0,0,.5))}
.duo figcaption b{display:block;font:600 34px var(--f-display);margin:8px 0}
.duo figcaption span{font-size:21px;color:var(--ink-2)}
.wire-head{position:absolute;left:6%;top:7%}
.wire-lab{position:absolute;top:29%;font:700 28px var(--f-display);color:var(--ink)}
.wire-lab small{display:block;font:600 18px var(--f-mono);color:var(--volt);margin-top:6px}
.map-copy{position:absolute;left:5%;top:12%;width:36%}
.map-stats{display:grid;grid-template-columns:1fr;gap:14px;margin-top:30px}
.map-stats div{padding:16px 22px;border-radius:18px;border:1px solid var(--line-2);background:rgba(12,28,48,.55)}
.map-stats b{display:block;font-size:54px;color:#fff;text-shadow:0 0 30px rgba(34,211,238,.5)}
.map-stats span{font-size:19px;color:var(--ink-2)}
.v .duo{grid-template-columns:1fr}.v .duo img{height:520px}
'''
c = os.path.join(D, "video.css"); cs = open(c, encoding="utf-8").read()
if ".duo{" not in cs: open(c, "a", encoding="utf-8").write(CSS)
print("ok")
