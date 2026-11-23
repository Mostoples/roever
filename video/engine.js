/* ROEVER video engine — komposisi HTML deterministik: window.seek(t) menggambar frame pada waktu t.
   Konfigurasi: window.VIDEO = { w, h, fps, scenes:[{type, dur, ...}] } lalu panggil Engine.build(). */
(function () {
  const E = window.Engine = {};
  const I18N = {
    id: { series: "SERI · saluran irigasi", seriesSub: "tegangan bertambah", par: "PARALEL · sungai lebar", parSub: "arus bertambah", nodes: "titik modul", kw: "kW terpasang", homes: "rumah terlayani*" },
    en: { series: "SERIES · irrigation canal", seriesSub: "voltage adds up", par: "PARALLEL · wide river", parSub: "current adds up", nodes: "module points", kw: "kW installed", homes: "homes served*" } };
  const T = k => (I18N[(window.VIDEO && window.VIDEO.lang) || "id"] || I18N.id)[k];
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = x => 1 - Math.pow(1 - clamp(x), 3);
  const easeIO = x => (x = clamp(x), x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const P = (t, a, d) => ease((t - a) / d);           // progres ter-ease dari a selama d detik
  E.P = P; E.clamp = clamp; E.ease = ease;
  const pad = n => String(n).padStart(4, "0");
  let rnd = 1; const seed = s => rnd = s >>> 0 || 1; const R = () => ((rnd = Math.imul(rnd ^ rnd >>> 15, 2246822507) ^ Math.imul(rnd ^ rnd >>> 13, 3266489909)) >>> 0) / 4294967296;

  /* ---------- air: shader kaustik (deterministik) ---------- */
  function Water(cv) {
    const gl = cv.getContext("webgl", { preserveDrawingBuffer: true });
    const fs = `precision highp float;uniform vec2 r;uniform float t;uniform float k;uniform vec3 tint;uniform float light;
float caust(vec2 uv,float tt){vec2 p=mod(uv*6.2832,6.2832)-250.;vec2 i=p;float c=1.;float inten=.005;
 for(int n=0;n<5;n++){float t2=tt*(1.-(3.5/float(n+1)));i=p+vec2(cos(t2-i.x)+sin(t2+i.y),sin(t2-i.y)+cos(t2+i.x));
 c+=1./length(vec2(p.x/(sin(i.x+t2)/inten),p.y/(cos(i.y+t2)/inten)));}c/=5.;c=1.17-pow(c,1.4);return pow(abs(c),8.);}
void main(){vec2 uv=gl_FragCoord.xy/r;vec2 q=uv*vec2(r.x/r.y,1.);float c=caust(q*.55+vec2(t*.03,0.),t*.35);
 vec3 col=mix(vec3(.012,.031,.063),vec3(.02,.17,.29),smoothstep(1.2,-.2,uv.y)*.6);col+=tint*c*.55*k;col*=1.-.55*length(uv-.5);
 vec3 lc=mix(vec3(.94,.97,.99),vec3(.80,.91,.96),smoothstep(1.2,-.2,uv.y)*.75);lc+=vec3(1.)*c*.5*k;lc=mix(lc,vec3(.55,.85,.93),c*.22*k);lc*=1.-.1*length(uv-.5);
 gl_FragColor=vec4(mix(col,lc,light),1.);}`;
    const sh = (ty, s) => { const o = gl.createShader(ty); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}")); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const U = n => gl.getUniformLocation(pr, n);
    return (t, k = 1, tint = [.13, .83, .93]) => { gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(U("r"), cv.width, cv.height); gl.uniform1f(U("t"), t); gl.uniform1f(U("k"), k); gl.uniform3f(U("tint"), ...tint); gl.uniform1f(U("light"), window.VIDEO && window.VIDEO.light ? 1 : 0); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  }

  /* ---------- listrik: petir seeded ---------- */
  function jag(a, b, rough, depth) {
    let pts = [a, b];
    for (let d = 0; d < depth; d++) { const o = [pts[0]];
      for (let i = 1; i < pts.length; i++) { const p = pts[i - 1], q = pts[i], L = Math.hypot(q[0] - p[0], q[1] - p[1]), nx = -(q[1] - p[1]) / (L || 1), ny = (q[0] - p[0]) / (L || 1), off = (R() - .5) * L * rough;
        o.push([(p[0] + q[0]) / 2 + nx * off, (p[1] + q[1]) / 2 + ny * off], q); } pts = o; }
    return pts;
  }
  E.bolt = (x, a, b, s, alpha = 1, opt = {}) => window.ZAP && ZAP.bolt(x, a, b, s, alpha, opt);
  const boil = t => Math.floor(t * 15);           // bentuk berganti 15x/detik = animasi "on twos"

  /* ---------- pembangun scene ---------- */
  const h = (tag, cls, html, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; parent && parent.appendChild(e); return e; };
  const imgs = [];   // urutan gambar yang perlu menunggu decode
  function seqImg(el, dir, count, fps, lt, opt = {}) {
    let f = Math.floor(lt * fps); f = opt.loop ? f % count : Math.min(count - 1, f);
    const src = `${dir}/${opt.prefix || "f_"}${pad(f + (opt.start ?? 0))}.${opt.ext || "jpg"}`;
    if (!el.src.endsWith(src.replace(/^\.\.\//, ""))) { el.src = src; imgs.push(el); }
  }
  E.seqImg = seqImg;

  const TYPES = {
    /* logo + tagline dengan petir pembuka */
    logo(s, el) {
      el.innerHTML = `<div class="center"><img class="logo" src="../web/assets/img/logo.svg"><h1 class="word">ROEVER</h1><p class="tag">${s.tag || ""}</p>${s.sub ? `<p class="sub">${s.sub}</p>` : ""}</div>`;
      const [lg, w, tg, sb] = el.querySelectorAll(".logo,.word,.tag,.sub");
      return (lt, ctx) => {
        lg.style.opacity = P(lt, .1, .5); lg.style.transform = `scale(${.6 + .4 * P(lt, .1, .8)})`;
        w.style.opacity = P(lt, .45, .6); w.style.letterSpacing = `${.6 - .42 * P(lt, .45, 1.2)}em`;
        tg.style.opacity = P(lt, 1.1, .6); tg.style.transform = `translateY(${20 * (1 - P(lt, 1.1, .6))}px)`;
        if (sb) sb.style.opacity = P(lt, 1.6, .6);
        const rw = w.getBoundingClientRect(), rl = lg.getBoundingClientRect(), b = boil(lt);
        if (lt > .3 && lt < 1.6) ZAP.crackle(ctx.x, rl.left + rl.width / 2, rl.top + rl.height / 2, rl.width * .9, b, clamp(1.6 - lt));
        if (lt > .7) ZAP.outline(ctx.x, { x: rw.left - 10, y: rw.top - 6, w: rw.width + 20, h: rw.height + 12 }, b * 3 + 1, lt < 2.5 ? 1 : .55);
        if (lt > .7 && b % 3 === 0) ZAP.bolt(ctx.x, [rw.left, rw.top + rw.height * .2], [rw.right, rw.top + rw.height * .25], b + 50, .85, { amp: .07, branches: 1 });
      };
    },
    /* judul besar dua baris + chip */
    title(s, el) {
      el.innerHTML = `<div class="center ${s.align || ""}"><span class="chip"><i></i>${s.chip || ""}</span><h2 class="big">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2>${s.desc ? `<p class="desc">${s.desc}</p>` : ""}</div>`;
      const parts = el.querySelectorAll(".chip,.big,.desc");
      return lt => parts.forEach((p, i) => { p.style.opacity = P(lt, .15 + i * .25, .6); p.style.transform = `translateY(${30 * (1 - P(lt, .15 + i * .25, .7))}px)`; });
    },
    /* angka besar berderet */
    stats(s, el) {
      el.innerHTML = `<div class="center"><span class="chip"><i></i>${s.chip || ""}</span><h2 class="mid">${s.title || ""}</h2><div class="stats">${s.items.map(it => `<div class="stat glass"><b><em>0</em><small>${it.u}</small></b><span>${it.l}</span></div>`).join("")}</div></div>`;
      const cards = el.querySelectorAll(".stat"), heads = el.querySelectorAll(".chip,.mid");
      return lt => {
        heads.forEach((x, i) => { x.style.opacity = P(lt, .1 + i * .2, .5); });
        cards.forEach((c, i) => { const it = s.items[i], k = P(lt, .5 + i * .18, 1.2);
          c.style.opacity = P(lt, .4 + i * .18, .4); c.style.transform = `translateY(${40 * (1 - P(lt, .4 + i * .18, .6))}px)`;
          c.querySelector("em").textContent = (it.v * k).toLocaleString(window.VIDEO.locale || "id-ID", { minimumFractionDigits: it.d || 0, maximumFractionDigits: it.d || 0 }); });
      };
    },
    /* footage app dalam laptop + teks samping */
    device(s, el) {
      el.innerHTML = `<div class="split ${s.side === "left" ? "rev" : ""}"><div class="laptop"><div class="screen"><img class="foot"></div><div class="base"></div></div>
        <div class="copy"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2><p class="desc">${s.desc || ""}</p><div class="pills">${(s.pills || []).map(p => `<span>${p}</span>`).join("")}</div></div></div>`;
      const img = el.querySelector(".foot"), lap = el.querySelector(".laptop"), parts = el.querySelectorAll(".copy .chip,.copy .mid,.copy .desc"), pills = el.querySelectorAll(".pills span");
      return lt => {
        seqImg(img, `${window.VIDEO.footage || "footage"}/${s.clip}`, s.frames, s.fps || 15, lt + (s.offset || 0));
        lap.style.opacity = P(lt, 0, .6); lap.style.transform = `perspective(1800px) rotateY(${(s.side === "left" ? 1 : -1) * (14 - 10 * P(lt, 0, 1.2))}deg) scale(${.94 + .06 * P(lt, 0, 1)}) translateY(${30 * (1 - P(lt, 0, .8))}px)`;
        parts.forEach((p, i) => { p.style.opacity = P(lt, .3 + i * .2, .5); p.style.transform = `translateX(${(s.side === "left" ? -1 : 1) * 40 * (1 - P(lt, .3 + i * .2, .6))}px)`; });
        pills.forEach((p, i) => { p.style.opacity = P(lt, .9 + i * .15, .4); p.style.transform = `scale(${.8 + .2 * P(lt, .9 + i * .15, .4)})`; });
      };
    },
    /* model 3D berputar (turntable PNG) + label melayang */
    turntable(s, el) {
      el.innerHTML = `<div class="split ${s.side === "left" ? "rev" : ""}"><div class="tt"><div class="halo"></div><img class="spin"></div>
        <div class="copy"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2><p class="desc">${s.desc || ""}</p><div class="pills">${(s.pills || []).map(p => `<span>${p}</span>`).join("")}</div></div></div>`;
      const img = el.querySelector(".spin"), parts = el.querySelectorAll(".copy .chip,.copy .mid,.copy .desc,.pills span");
      return (lt, ctx) => {
        seqImg(img, s.dir || "../renders/turntable", s.count || 72, s.sfps || 24, lt, { loop: true, ext: "png", start: 1 });
        img.style.opacity = P(lt, 0, .5); img.style.transform = `scale(${.85 + .15 * P(lt, 0, 1)})`;
        parts.forEach((p, i) => { p.style.opacity = P(lt, .3 + i * .15, .5); p.style.transform = `translateY(${30 * (1 - P(lt, .3 + i * .15, .6))}px)`; });
        if (s.zap) { const r = img.getBoundingClientRect(); const k = boil(lt); if (k % 5 < 3) E.bolt(ctx.x, [r.left + r.width * (s.zx ?? .5), r.top + r.height * (s.zy ?? .24)], [r.left + r.width * ((s.zx ?? .5) + .25 + .06 * Math.sin(k)), r.top + r.height * ((s.zy ?? .24) - .14)], 300 + k, .95, { branches: 1 }); }
      };
    },
    /* gambar penuh (render/foto) dengan Ken Burns + caption */
    image(s, el) {
      el.innerHTML = `<div class="full ${s.contain ? "contain" : ""}"><img class="kb" src="${s.src}"></div><div class="cap glass"><span class="chip"><i></i>${s.chip || ""}</span><h3>${s.title || ""}</h3>${s.desc ? `<p>${s.desc}</p>` : ""}</div>`;
      const img = el.querySelector(".kb"), cap = el.querySelector(".cap");
      return (lt, ctx) => {
        const k = clamp(lt / s.dur); img.style.transform = `scale(${(s.z0 || 1.05) + ((s.z1 || 1.18) - (s.z0 || 1.05)) * easeIO(k)}) translate(${(s.px || -2) * easeIO(k)}%,${(s.py || 0) * easeIO(k)}%)`;
        cap.style.opacity = P(lt, .5, .6); cap.style.transform = `translateY(${30 * (1 - P(lt, .5, .7))}px)`;
      };
    },
    /* urutan frame flythrough Blender */
    fly(s, el) {
      el.innerHTML = `<div class="full"><img class="fl"></div><div class="cap glass"><span class="chip"><i></i>${s.chip || ""}</span><h3>${s.title || ""}</h3>${s.desc ? `<p>${s.desc}</p>` : ""}</div>`;
      const img = el.querySelector(".fl"), cap = el.querySelector(".cap");
      return lt => { seqImg(img, s.dir || "../renders/flythrough", s.count || 150, (s.count || 150) / s.dur, lt, { ext: "png", start: 1 }); cap.style.opacity = P(lt, .6, .6); };
    },
    /* grafik/diagram di atas kartu putih */
    chart(s, el) {
      el.innerHTML = `<div class="chartwrap"><div class="ch-copy"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2><p class="desc">${s.desc || ""}</p></div><div class="paper"><img src="${s.src}"></div></div>`;
      const pp = el.querySelector(".paper"), parts = el.querySelectorAll(".ch-copy > *");
      return lt => { pp.style.opacity = P(lt, .2, .6); pp.style.transform = `translateY(${40 * (1 - P(lt, .2, .8))}px) rotate(${-1.5 * (1 - P(lt, .2, .8))}deg)`;
        parts.forEach((p, i) => p.style.opacity = P(lt, .1 + i * .2, .5)); };
    },
    /* alur bernomor (langkah) */
    steps(s, el) {
      el.innerHTML = `<div class="center"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.title}</h2><div class="steps">${s.items.map((it, i) => `<div class="stp glass"><b>${String(i + 1).padStart(2, "0")}</b><h4>${it[0]}</h4><p>${it[1]}</p></div>`).join("")}</div></div>`;
      const cards = el.querySelectorAll(".stp"), heads = el.querySelectorAll(".chip,.mid");
      return (lt, ctx) => {
        heads.forEach((x, i) => x.style.opacity = P(lt, .1 + i * .2, .5));
        const per = (s.dur - 1.2) / cards.length;
        cards.forEach((c, i) => { c.style.opacity = P(lt, .6 + i * per * .6, .5); c.classList.toggle("on", lt > .6 + i * per && lt < .6 + (i + 1) * per + .2); });
        const on = [...cards].find(c => c.classList.contains("on")), idx = [...cards].indexOf(on);
        if (on && idx > 0 && boil(lt) % 4 < 2) { const a = cards[idx - 1].getBoundingClientRect(), b = on.getBoundingClientRect();
          E.bolt(ctx.x, [a.right, a.top + a.height / 2], [b.left, b.top + b.height / 2], idx * 31 + boil(lt), .9, { branches: 1 }); }
      };
    },
    /* tim */
    team(s, el) {
      el.innerHTML = `<div class="center"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.title}</h2><div class="team">${s.names.map(n => `<div class="mem glass"><i>${n.split(" ").slice(0, 2).map(w => w[0]).join("")}</i><b>${n}</b></div>`).join("")}</div><p class="desc">${s.desc || ""}</p></div>`;
      const m = el.querySelectorAll(".mem"), heads = el.querySelectorAll(".chip,.mid,.desc");
      return lt => { heads.forEach((x, i) => x.style.opacity = P(lt, .1 + i * .3, .5)); m.forEach((c, i) => { c.style.opacity = P(lt, .5 + i * .12, .4); c.style.transform = `translateY(${30 * (1 - P(lt, .5 + i * .12, .5))}px)`; }); };
    },

    /* dua bentuk modul berdampingan */
    duo(s, el) {
      el.innerHTML = `<div class="center"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1}<br><span class="grad">${s.l2 || ""}</span></h2>
        <div class="duo" style="grid-template-columns:repeat(${s.items.length},1fr)">${s.items.map(it => `<figure class="glass"><img src="${it.src}"><figcaption><b>${it.t}</b><span>${it.d}</span></figcaption></figure>`).join("")}</div></div>`;
      const figs = el.querySelectorAll("figure"), heads = el.querySelectorAll(".chip,.mid");
      return (lt, ctx) => {
        heads.forEach((x, i) => x.style.opacity = P(lt, .1 + i * .2, .5));
        figs.forEach((f, i) => { f.style.opacity = P(lt, .5 + i * .35, .5); f.style.transform = `translateY(${50 * (1 - P(lt, .5 + i * .35, .7))}px)`; });
        const b = boil(lt); if (lt > 1.4) figs.forEach((f, i) => { const r = f.getBoundingClientRect(); if ((b + i) % 6 < 2) ZAP.crackle(ctx.x, r.left + r.width * .5, r.top + 30, 60, b * 7 + i, .9); });
      };
    },
    /* skema seri vs paralel: pod = baterai, pulsa energi mengalir ke hub */
    wiring(s, el) {
      el.innerHTML = `<div class="wire-head"><span class="chip"><i></i>${s.chip}</span><h2 class="mid">${s.l1} <span class="grad">${s.l2}</span></h2></div>
        <div class="wire-lab" style="left:7%">${T("series")}<small>${T("seriesSub")}</small></div><div class="wire-lab" style="left:58%">${T("par")}<small>${T("parSub")}</small></div>`;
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
        x.fillStyle = window.VIDEO.light ? "#0B1B2B" : "#EAF6FF"; x.font = "700 20px JetBrains Mono"; x.textAlign = "center"; x.fillText("HUB", cx, cy - 92); x.restore(); };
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
        <div class="map-stats"><div><b class="mono mN">0</b><span>${T("nodes")}</span></div><div><b class="mono mP">0</b><span>${T("kw")}</span></div><div><b class="mono mH">0</b><span>${T("homes")}</span></div></div>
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
        nN.textContent = shown; nP.textContent = kw.toLocaleString(window.VIDEO.locale || "id-ID", { maximumFractionDigits: 1 }); nH.textContent = Math.round(kw * 24 / 2).toLocaleString(window.VIDEO.locale || "id-ID");
      };
    },
  };

  E.build = function () {
    const V = window.VIDEO, root = document.getElementById("stage");
    root.style.width = V.w + "px"; root.style.height = V.h + "px";
    const wc = h("canvas", "bg", null, root); wc.width = V.w / 2; wc.height = V.h / 2; const water = Water(wc);
    const layer = h("div", "layer", null, root);
    const fx = h("canvas", "fxc", null, root); fx.width = V.w; fx.height = V.h; const x = fx.getContext("2d");
    const bar = h("div", "progress", null, root);
    let at = 0; const X = V.xfade ?? .5;
    const scenes = V.scenes.map((s, i) => { const el = h("section", "scene s-" + s.type + (s.cls ? " " + s.cls : ""), null, layer);
      const sc = { ...s, el, at, upd: TYPES[s.type](s, el) }; at += s.dur - (i < V.scenes.length - 1 ? X : 0); return sc; });
    V.duration = at;
    window.seek = async function (t) {
      imgs.length = 0; x.clearRect(0, 0, V.w, V.h);
      water(t, V.waterK ?? 1);
      const ctx = { x, W: V.w, H: V.h, t };
      for (const s of scenes) {
        const lt = t - s.at, vis = lt >= -0.01 && lt <= s.dur;
        s.el.style.display = vis ? "block" : "none"; if (!vis) continue;
        const last = s === scenes[scenes.length - 1];
        s.el.style.opacity = Math.min(s.at === 0 ? 1 : clamp(lt / X), last ? 1 : clamp((s.dur - lt) / X));
        s.upd(lt, ctx);
        if (s.bolt && lt > s.dur - X - .1 && lt < s.dur) E.bolt(x, [-20, V.h * .52], [V.w + 20, V.h * .44], boil(t), 1 - clamp((lt - s.dur + X) / X), { branches: 3, width: 16, amp: .1 });
        if (s.swirl && lt < .75) ZAP.swirl(x, V.w, V.h, clamp((lt + .02) / .75), t * .8);
      }
      if (V.onFrame) V.onFrame(t, ctx);
      bar.style.width = (t / V.duration * 100) + "%";
      await Promise.all(imgs.map(i => i.decode ? i.decode().catch(() => {}) : 0));
      await document.fonts.ready;
    };
    window.seek(0);
    return V;
  };
})();
