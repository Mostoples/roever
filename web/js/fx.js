/* ROEVER FX — efek air (WebGL caustics + riak mouse) & listrik (petir prosedural, border bermuatan).
   Dipakai landing, login, dan app. Tanpa dependensi. */
(function () {
  const FX = (window.FX = {});
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- 1. AIR: shader kaustik mengalir ---------- */
  FX.water = function (opts = {}) {
    const cv = document.createElement("canvas"); cv.id = "fx-water"; document.body.prepend(cv);
    const gl = cv.getContext("webgl", { premultipliedAlpha: false, antialias: false });
    if (!gl) return;
    const vs = "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
    const fs = `precision highp float;
uniform vec2 r;uniform float t;uniform vec2 m;uniform float ripT;uniform vec2 ripP;uniform float k;uniform float scroll;uniform float light;
// kaustik air ala "water turbulence" + aliran ke kanan + riak dari klik
float caust(vec2 uv,float tt){vec2 p=mod(uv*6.2832,6.2832)-250.;vec2 i=p;float c=1.;float inten=.005;
 for(int n=0;n<5;n++){float t2=tt*(1.-(3.5/float(n+1)));i=p+vec2(cos(t2-i.x)+sin(t2+i.y),sin(t2-i.y)+cos(t2+i.x));
 c+=1./length(vec2(p.x/(sin(i.x+t2)/inten),p.y/(cos(i.y+t2)/inten)));}
 c/=5.;c=1.17-pow(c,1.4);return pow(abs(c),8.);}
void main(){vec2 uv=gl_FragCoord.xy/r;vec2 a=vec2(r.x/r.y,1.);vec2 q=uv*a;
 vec2 d=q-m*a;float md=length(d);
 float rp=0.;if(ripT>0.){float rr=length(q-ripP*a);rp=sin(40.*rr-ripT*12.)*exp(-3.*rr)*exp(-ripT*1.6)*.06;}
 vec2 flow=q*.55+vec2(t*.025,scroll*.15);flow+=normalize(d+1e-4)*.03*exp(-md*4.)+rp;
 float c=caust(flow,t*.35);
 vec3 deep=vec3(.012,.031,.063),mid=vec3(.02,.17,.29),hi=vec3(.13,.83,.93);
 float depth=smoothstep(1.2,-.2,uv.y+scroll*.3);
 vec3 col=mix(deep,mid,depth*.55);col+=hi*c*(.35+.4*depth)*k;
 vec3 lcol=mix(vec3(.93,.96,.985),vec3(.80,.91,.96),depth*.7);lcol+=vec3(1.)*c*.55*k;lcol=mix(lcol,vec3(.55,.85,.93),c*.25*k);
 col=mix(col,lcol,light);
 col+=vec3(.98,.8,.08)*exp(-md*9.)*.05;            // pantulan "muatan" dekat kursor
 col*=1.-mix(.55,.12,light)*length(uv-.5);                           // vignette
 gl_FragColor=vec4(col,1.);}`;
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const U = n => gl.getUniformLocation(pr, n);
    const st = { m: [.5, .5], tm: [.5, .5], rip: -1, ripP: [.5, .5], k: opts.intensity ?? 1, light: document.documentElement.dataset.theme === "light" ? 1 : 0 };
    const scale = opts.scale ?? .5;
    function size() { cv.width = innerWidth * scale; cv.height = innerHeight * scale; gl.viewport(0, 0, cv.width, cv.height); }
    size(); addEventListener("resize", size);
    addEventListener("pointermove", e => { st.tm = [e.clientX / innerWidth, 1 - e.clientY / innerHeight]; });
    addEventListener("pointerdown", e => { st.rip = 0; st.ripP = [e.clientX / innerWidth, 1 - e.clientY / innerHeight]; });
    const t0 = performance.now();
    (function loop(now) {
      st.m[0] += (st.tm[0] - st.m[0]) * .06; st.m[1] += (st.tm[1] - st.m[1]) * .06;
      if (st.rip >= 0) st.rip += 1 / 60; if (st.rip > 4) st.rip = -1;
      const t = reduce ? 0 : (now - t0) / 1000;
      gl.uniform2f(U("r"), cv.width, cv.height); gl.uniform1f(U("t"), t); gl.uniform2f(U("m"), st.m[0], st.m[1]);
      gl.uniform1f(U("ripT"), st.rip); gl.uniform2f(U("ripP"), st.ripP[0], st.ripP[1]); gl.uniform1f(U("k"), st.k);
      gl.uniform1f(U("scroll"), scrollY / Math.max(1, document.body.scrollHeight - innerHeight));
      st.light += ((document.documentElement.dataset.theme === "light" ? 1 : 0) - st.light) * .08; gl.uniform1f(U("light"), st.light);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (!document.hidden) requestAnimationFrame(loop); else setTimeout(() => requestAnimationFrame(loop), 300);
    })(t0);
    FX.waterState = st;
  };

  /* ---------- 2. LISTRIK: petir prosedural (midpoint displacement + cabang) ---------- */
  let bc, bx, bolts = [];
  function boltLayer() {
    if (bc) return; bc = document.createElement("canvas"); bc.id = "fx-bolt"; document.body.appendChild(bc);
    bx = bc.getContext("2d");
    const sz = () => { bc.width = innerWidth * devicePixelRatio; bc.height = innerHeight * devicePixelRatio; bx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0); };
    sz(); addEventListener("resize", sz);
    let fr = 0;
    (function loop() {
      fr++; bx.clearRect(0, 0, innerWidth, innerHeight);
      bolts = bolts.filter(b => b.life > 0);
      for (const b of bolts) {
        if (fr % 2 === 0) b.seed++;                       // "boil" gambar-tangan: bentuk berganti tiap 2 frame
        const a = Math.min(1, b.life / Math.min(6, b.max));
        if (b.kind === "crackle") ZAP.crackle(bx, b.a[0], b.a[1], b.size, b.seed, a);
        else ZAP.bolt(bx, b.a, b.b, b.seed, a, { branches: b.branches, width: b.width });
        b.life--;
      }
      requestAnimationFrame(loop);
    })();
  }
  function jag(a, b, rough = .22, depth = 6) {
    let pts = [a, b];
    for (let d = 0; d < depth; d++) {
      const out = [pts[0]];
      for (let i = 1; i < pts.length; i++) {
        const p = pts[i - 1], q = pts[i], len = Math.hypot(q[0] - p[0], q[1] - p[1]);
        const nx = -(q[1] - p[1]) / (len || 1), ny = (q[0] - p[0]) / (len || 1), o = (Math.random() - .5) * len * rough;
        out.push([(p[0] + q[0]) / 2 + nx * o, (p[1] + q[1]) / 2 + ny * o], q);
      }
      pts = out;
    }
    return pts;
  }
  FX.bolt = function (a, b, opts = {}) {
    if (reduce || !window.ZAP) return; boltLayer();
    bolts.push({ a, b, seed: Math.random() * 1e6 | 0, branches: opts.branches ?? 2, width: opts.width, life: opts.life ?? 14, max: opts.life ?? 14 });
  };
  FX.boltBetween = function (elA, elB, opts) {
    const ra = elA.getBoundingClientRect(), rb = elB.getBoundingClientRect();
    FX.bolt([ra.left + ra.width / 2, ra.top + ra.height / 2], [rb.left + rb.width / 2, rb.top + rb.height / 2], opts);
  };
  FX.spark = function (x, y, n = 3) {           // percikan coretan kartun (klik / hover tombol)
    if (reduce || !window.ZAP) return; boltLayer();
    bolts.push({ kind: "crackle", a: [x, y], size: 24 + n * 9, seed: Math.random() * 1e6 | 0, life: 10, max: 10 });
  };

  /* ---------- 3. filter SVG untuk border listrik (.electric) ---------- */
  FX.electricFilter = function () {
    if (document.getElementById("electric")) return;
    const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("width", 0); s.setAttribute("height", 0); s.style.position = "absolute";
    s.innerHTML = `<filter id="electric" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="turbulence" baseFrequency="0.035" numOctaves="2" seed="2" result="n">
        <animate attributeName="seed" values="1;2;3;4;5;6;7;8" dur="0.5s" repeatCount="indefinite" calcMode="discrete"/></feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter>`;
    document.body.appendChild(s);
  };

  /* ---------- 4. kursor, reveal, counter, tombol magnetik ---------- */
  /* ---------- 5. kedalaman 3D: tilt kartu & paralaks objek Blender ---------- */
  FX.tilt = function (sel = ".card,.res,.eco,.node,.mcard,.kpi,.v2-duo figure,.step,.stat") {
    if (reduce || matchMedia("(hover: none)").matches) return;
    document.querySelectorAll(sel).forEach(el => {
      el.classList.add("tilt");
      el.addEventListener("pointermove", e => { const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        el.style.transform = `perspective(900px) rotateX(${(.5 - y) * 10}deg) rotateY(${(x - .5) * 12}deg) translateZ(6px)`;
        el.style.setProperty("--gx", x * 100 + "%"); el.style.setProperty("--gy", y * 100 + "%"); });
      el.addEventListener("pointerleave", () => el.style.transform = "");
    });
  };
  FX.parallax = function () {
    const items = [...document.querySelectorAll(".f3d")]; if (!items.length || reduce) return;
    let mx = 0, my = 0; addEventListener("pointermove", e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; });
    (function loop() { const sy = scrollY;
      items.forEach(i => { const d = +i.dataset.depth || .5; i.style.transform = `translate3d(${-mx * 60 * d}px,${-my * 40 * d - sy * .25 * d}px,0) rotate(${mx * 12 * d}deg)`; });
      requestAnimationFrame(loop); })();
  };
  FX.ambient = function () {
    setTimeout(() => { FX.tilt(); FX.parallax(); }, 0);
    FX.electricFilter();
    const g = document.createElement("div"); g.className = "cursor-glow"; document.body.appendChild(g);
    addEventListener("pointermove", e => { g.style.left = e.clientX + "px"; g.style.top = e.clientY + "px"; });
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { threshold: .15 });
    document.querySelectorAll(".reveal").forEach(el => io.observe(el));
    const cio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { FX.count(e.target); cio.unobserve(e.target); } }), { threshold: .6 });
    document.querySelectorAll("[data-count]").forEach(el => cio.observe(el));
    document.querySelectorAll(".btn").forEach(b => {
      b.addEventListener("pointermove", e => { const r = b.getBoundingClientRect();
        b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .15}px,${(e.clientY - r.top - r.height / 2) * .25 - 2}px)`; });
      b.addEventListener("pointerleave", () => b.style.transform = "");
      b.addEventListener("pointerenter", e => FX.spark(e.clientX, e.clientY, 2));
    });
    addEventListener("click", e => { if (e.target.closest("a,button,.btn")) FX.spark(e.clientX, e.clientY, 4); });
  };
  FX.count = function (el) {
    const end = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0), dur = 1600, t0 = performance.now();
    const fmt = v => v.toLocaleString("id-ID", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    (function step(n) { const k = Math.min(1, (n - t0) / dur), e = 1 - Math.pow(1 - k, 4);
      el.textContent = fmt(end * e); if (k < 1) requestAnimationFrame(step); })(t0);
  };
})();
