/* Intro 3D ROEVER (three.js) — pod naik & klik ke rail, LED menyala, logo muncul. ±5 s.
   Sekali per sesi (sessionStorage), ?intro untuk memutar ulang, otomatis dilewati jika prefers-reduced-motion. */
(function () {
  const root = document.documentElement;
  const want = /[?&]intro\b/.test(location.search);
  let seen = false; try { seen = sessionStorage.getItem("roever.intro") === "1"; } catch {}
  if ((seen && !want) || matchMedia("(prefers-reduced-motion: reduce)").matches || !window.THREE || !window.ROEVER_GLB) { root.classList.remove("intro-on"); return; }
  try { sessionStorage.setItem("roever.intro", "1"); } catch {}

  const DUR = 5.4, light = () => root.dataset.theme === "light";
  const wrap = document.createElement("div"); wrap.id = "intro";
  wrap.innerHTML = `<div class="i-logo"><img src="assets/img/logo.svg" alt=""><b>ROEVER</b><span>Arus sungai jadi listrik · dijaga oleh AI</span></div>
    <button class="i-skip" type="button">Lewati ›</button><div class="i-bar"><i></i></div>`;
  document.body.prepend(wrap);
  const fx = document.createElement("canvas"); fx.className = "i-fx"; wrap.appendChild(fx);
  const fxx = fx.getContext("2d");

  const W = () => innerWidth, H = () => innerHeight;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(W(), H());
  renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.domElement.className = "i-gl"; wrap.prepend(renderer.domElement);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W() / H(), .05, 60);
  scene.add(new THREE.HemisphereLight(0xbfe9ff, 0x0b1b2b, 1.0));
  const key = new THREE.DirectionalLight(0xffffff, 1.8); key.position.set(3, 5, 4); scene.add(key);
  const rim = new THREE.DirectionalLight(0x22d3ee, 2.2); rim.position.set(-4, 2, -3); scene.add(rim);
  let composer = null;
  if (THREE.EffectComposer) { composer = new THREE.EffectComposer(renderer); composer.addPass(new THREE.RenderPass(scene, cam)); composer.addPass(new THREE.UnrealBloomPass(new THREE.Vector2(W(), H()), .7, .5, .85)); }

  // rail ber-stud (lego) di atas, pod digantung di bawahnya
  const alu = new THREE.MeshStandardMaterial({ color: 0xb9c4ce, metalness: .9, roughness: .3 }), white = new THREE.MeshStandardMaterial({ color: 0xf4f8fb, roughness: .35 });
  const rail = new THREE.Group(); scene.add(rail);
  const beam = new THREE.Mesh(new THREE.BoxGeometry(4.6, .08, .12), alu); beam.position.y = .3; rail.add(beam);
  for (let i = 0; i < 18; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(.02, .02, .025, 16), white); s.position.set(-2.2 + i * .26, .35, 0); rail.add(s); }
  // arus air: partikel mengalir sepanjang +z (sumbu pod)
  const N = 900, pg = new THREE.BufferGeometry(), pos = new Float32Array(N * 3), sd = new Float32Array(N * 3);
  for (let i = 0; i < N * 3; i++) sd[i] = Math.random();
  pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const pm = new THREE.PointsMaterial({ color: 0x5eead4, size: .035, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: dot() });
  scene.add(new THREE.Points(pg, pm));

  const pods = [], X = [-1.35, 0, 1.35], T0 = [.55, 1.05, 1.55];
  const raw = atob(window.ROEVER_GLB), buf = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) buf[i] = raw.charCodeAt(i);
  new THREE.GLTFLoader().parse(buf.buffer, "", g => {
    const base = g.scene;
    X.forEach((x, i) => {
      const p = base.clone(true); p.rotation.y = -Math.PI / 2; p.position.set(x, -3, 0);
      let led = null, rot = null;
      p.traverse(o => { if (/^led_ring/.test(o.name) && o.isMesh) { o.material = o.material.clone(); led = o; } if (/^ROTOR/.test(o.name)) rot = o; });
      if (led) led.material.emissiveIntensity = 0;
      scene.add(p); pods.push({ p, led, rot, on: false, x });
    });
    t0 = performance.now();   // jam intro mulai setelah model siap
  });

  let t0 = null; const tBoot = performance.now(); let done = false, skipT = null, vt = 0, last = 0;
  const ease = (x, a = 0, b = 1) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return 1 - Math.pow(1 - x, 3); };
  const back = x => { x = Math.min(1, Math.max(0, x)); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const proj = v => { const q = v.clone().project(cam); return [(q.x + 1) / 2 * W(), (1 - q.y) / 2 * H()]; };
  const logo = wrap.querySelector(".i-logo"), word = logo.querySelector("b"), bar = wrap.querySelector(".i-bar i");
  function finish() { if (skipT === null) skipT = t0 ? vt : 0; if (!t0) t0 = performance.now(); }
  wrap.querySelector(".i-skip").onclick = e => { e.stopPropagation(); finish(); };
  wrap.addEventListener("click", finish); addEventListener("keydown", e => { if (e.key === "Escape") finish(); }, { once: true });

  function size() { renderer.setSize(W(), H()); cam.aspect = W() / H(); cam.updateProjectionMatrix(); composer && composer.setSize(W(), H()); fx.width = W() * devicePixelRatio; fx.height = H() * devicePixelRatio; fxx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0); }
  size(); addEventListener("resize", size);

  (function frame(now) {
    if (done) return;
    if (!t0 && now - tBoot > 8000) t0 = now;              // model gagal dimuat: tetap jalan
    if (t0) vt += Math.min(.25, (now - (last || now)) / 1000); last = now;
    const t = t0 ? vt : 0, L = light();
    wrap.classList.toggle("light", L);
    // kamera: dari dekat & rendah mundur naik, sedikit mengorbit
    const k = ease(t, 0, 3.6), a = -.5 + .35 * k;
    cam.position.set(Math.sin(a) * (2.6 + 3.4 * k), .15 + 1.25 * k, Math.cos(a) * (2.6 + 3.4 * k)); cam.lookAt(0, -.05 + .1 * k, 0);
    // air
    for (let i = 0; i < N; i++) {
      const u = (sd[i] + t * .25) % 1;
      pos[i * 3] = -3 + 6 * sd[N + i]; pos[i * 3 + 1] = -.55 + .5 * sd[2 * N + i] + .04 * Math.sin(u * 20 + i); pos[i * 3 + 2] = 4 - 8 * u;
    }
    pg.attributes.position.needsUpdate = true; pm.opacity = .8; pm.color.set(L ? 0x0891b2 : 0x5eead4);
    pm.blending = L ? THREE.NormalBlending : THREE.AdditiveBlending;
    // pod naik + klik
    fxx.clearRect(0, 0, W(), H());
    pods.forEach((d, i) => {
      const k2 = (t - T0[i]) / .7; d.p.position.y = -3 + 3 * back(k2);
      if (d.rot) d.rot.rotation.x += .25;
      if (k2 >= 1 && !d.on) d.on = t;
      if (d.led) d.led.material.emissiveIntensity = d.on ? 4 + 2 * Math.sin(t * 8 + i) : 0;
      if (d.on && t - d.on < .45 && window.ZAP) {
        const [sx, sy] = proj(new THREE.Vector3(d.x, .3, 0)); ZAP.crackle(fxx, sx, sy, 70, Math.floor(t * 15) + i * 9, 1 - (t - d.on) / .45);
      }
    });
    // busur energi antar pod setelah semuanya terpasang
    if (t > 2.3 && window.ZAP && Math.floor(t * 15) % 3 !== 0) {
      const a2 = proj(new THREE.Vector3(-1.35, .33, 0)), b2 = proj(new THREE.Vector3(1.35, .33, 0));
      ZAP.bolt(fxx, a2, b2, Math.floor(t * 15), Math.min(1, (t - 2.3) * 3), { amp: .08, branches: 2 });
    }
    // logo
    const lk = ease(t, 2.6, 3.4); logo.style.opacity = lk; logo.style.transform = `translate(-50%,-50%) scale(${.9 + .1 * lk})`;
    if (t > 2.9 && window.ZAP) { const r = word.getBoundingClientRect(); ZAP.outline(fxx, { x: r.left - 12, y: r.top - 8, w: r.width + 24, h: r.height + 16 }, Math.floor(t * 15) * 3 + 1, .9); }
    bar.style.width = Math.min(100, t / DUR * 100) + "%";
    // keluar
    const end = skipT !== null ? skipT + .45 : DUR, out = ease(t, end - .6, end);
    wrap.style.opacity = 1 - out; wrap.style.transform = `scale(${1 + .08 * out})`;
    renderer.setClearColor(L ? 0xeef5fb : 0x030810, 1);
    composer && !L ? composer.render() : renderer.render(scene, cam);
    if (t >= end) {
      done = true; root.classList.remove("intro-on"); wrap.remove();
      renderer.dispose(); pg.dispose(); removeEventListener("resize", size);
      dispatchEvent(new Event("introdone")); return;
    }
    requestAnimationFrame(frame);
  })(performance.now());

  function dot() { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.4, "rgba(160,240,255,.6)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); }
})();
