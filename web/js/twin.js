/* ROEVER Digital Twin v2 — pod hidrokinetik "baterai" (three.js r147 classic).
   Model: blender/roever_v2.py job "glb" -> assets/roever-glb.js (base64).
   Twin.create(el, opts) -> { setExplode(0..1), setFlow(0..1), setFault(type|null), setLoad(0..1) } */
(function () {
  // Blender (x, y, z) -> three (x, z, -y). Sumbu aliran = +x (hulu di -x, hidung & kisi di depan).
  const EXPLODE = [            // [regex nama, dx, dy, keluar-samping] pada explode = 1 (meter)
    [/^ROTOR/, -.6, 0, 0], [/^(guard|nose)/, -.95, 0, 0],
    [/^(generator|cap|led_ring|terminal_plus)/, .42, 0, 0], [/^strut/, .22, 0, 0],
    [/^(float|float_cap|clamp)/, 0, 0, .42], [/^(dock|stud|plug)/, 0, .5, 0],
  ];
  const DUCT_R = .16, LEN = 1.0;

  function b64ToBuf(b64) { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u.buffer; }

  function create(el, opts = {}) {
    const W = () => el.clientWidth, H = () => el.clientHeight;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(W(), H());
    renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .78;
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(32, W() / H(), .05, 50);
    cam.position.set(...(opts.cam || [2.0, 1.0, 2.4]));
    const ctl = new THREE.OrbitControls(cam, renderer.domElement);
    ctl.target.set(opts.targetX ?? 0, opts.targetY ?? .05, 0); ctl.enableDamping = true; ctl.enablePan = false;
    ctl.minDistance = 1.2; ctl.maxDistance = 6; ctl.autoRotate = opts.autoRotate ?? true; ctl.autoRotateSpeed = .8;
    ctl.enableZoom = opts.zoom ?? true;

    scene.add(new THREE.HemisphereLight(0x9fdcff, 0x081422, .75));
    const key = new THREE.DirectionalLight(0xffffff, 1.5); key.position.set(3, 4, 2); scene.add(key);
    const rim = new THREE.DirectionalLight(0x22d3ee, 1.6); rim.position.set(-3, 2, -3); scene.add(rim);
    const glow = new THREE.PointLight(0x22d3ee, 0, 1.6); scene.add(glow);

    // lantai: cincin hologram + "arus" garis permukaan
    const grid = new THREE.Group(); grid.position.y = -.42; scene.add(grid);
    for (let i = 1; i <= 4; i++) {
      const g = new THREE.Mesh(new THREE.RingGeometry(i * .34, i * .34 + .006, 96), new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: .35 / i, side: THREE.DoubleSide }));
      g.rotation.x = -Math.PI / 2; grid.add(g);
    }

    let composer = null;
    if (THREE.EffectComposer && opts.bloom !== false) {
      composer = new THREE.EffectComposer(renderer);
      composer.addPass(new THREE.RenderPass(scene, cam));
      composer.addPass(new THREE.UnrealBloomPass(new THREE.Vector2(W(), H()), .55, .45, .92));
    }

    const st = { explode: 0, ex: 0, flow: 1, load: .8, fault: null, parts: [], rotor: null, led: null, plug: null, t: 0 };
    const api = { setExplode: v => st.explode = v, setFlow: v => st.flow = v, setLoad: v => st.load = v, setFault: f => st.fault = f, controls: ctl, camera: cam };

    // ---- partikel air: masuk dari hulu, berpilin mengikuti rotor ulir di dalam duct, keluar di hilir ----
    const N = 520, pg = new THREE.BufferGeometry(), pos = new Float32Array(N * 3), seed = new Float32Array(N * 2);
    for (let i = 0; i < N * 2; i++) seed[i] = Math.random();
    pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const pm = new THREE.PointsMaterial({ color: 0x5eead4, size: .03, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending, map: dotTex() });
    scene.add(new THREE.Points(pg, pm));

    // ---- cincin sinyal LoRa dari konektor ----
    const rings = [];
    for (let i = 0; i < 3; i++) {
      const r = new THREE.Mesh(new THREE.TorusGeometry(.08, .004, 8, 64), new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true }));
      r.rotation.x = Math.PI / 2; scene.add(r); rings.push(r);
    }

    new THREE.GLTFLoader().parse(b64ToBuf(window.ROEVER_GLB), "", g => {
      const root = g.scene.getObjectByName("POD") || g.scene;
      g.scene.traverse(o => { if (o.isMesh) { o.material.envMapIntensity = 1; if (/ledE|voltE|cable|screen/i.test(o.material.name)) o.material.toneMapped = false; } });
      [...root.children].forEach(o => {
        const rule = EXPLODE.find(r => r[0].test(o.name)) || [0, 0, 0, 0];
        const side = Math.sign(o.position.z) || 0;
        st.parts.push({ o, base: o.position.clone(), dx: rule[1], dy: rule[2], dz: rule[3] * side });
        if (/^ROTOR/.test(o.name)) st.rotor = o;
        if (/^led_ring/.test(o.name)) st.led = o;
        if (/^plug/.test(o.name)) st.plug = o;
      });
      if (st.led) st.led.material = st.led.material.clone();
      scene.add(g.scene);
      opts.onReady && opts.onReady(api);
    }, e => console.error("GLB", e));

    const clock = new THREE.Clock(); let visible = true;
    new IntersectionObserver(e => visible = e[0].isIntersecting).observe(el);
    function frame() {
      if (!visible || !el.clientWidth || !el.clientHeight) { clock.getDelta(); return requestAnimationFrame(frame); }
      const dt = Math.min(clock.getDelta(), .05); st.t += dt;
      st.ex += (st.explode - st.ex) * .08;
      for (const p of st.parts) p.o.position.set(p.base.x + p.dx * st.ex, p.base.y + p.dy * st.ex, p.base.z + p.dz * st.ex);
      const fault = st.fault, live = st.flow > .1 && fault !== "trip";
      const spin = st.flow * (fault === "clog" ? .35 : fault === "uv" ? .75 : 1);
      if (st.rotor) st.rotor.rotation.x += dt * 7 * spin;
      // air: x dari -1.5 ke 1.5; di dalam duct (|x| < LEN/2) berpilin, di luar mengalir lurus
      const speed = .16 * st.flow * (fault === "clog" ? .35 : 1), rx = -.6 * st.ex;
      for (let i = 0; i < N; i++) {
        const u = (seed[i] + st.t * speed) % 1, x = -1.5 + 3 * u, r0 = DUCT_R * (.3 + .65 * seed[N + i]);
        const inside = Math.abs(x - rx * .5) < LEN / 2 + .05, a = seed[i] * 40 + (inside ? x * 9 + st.t * 4 * spin : 0);
        const r = inside ? r0 : r0 * 1.6 + .02;
        pos[i * 3] = x; pos[i * 3 + 1] = Math.sin(a) * r; pos[i * 3 + 2] = Math.cos(a) * r;
      }
      pg.attributes.position.needsUpdate = true;
      pm.color.set(fault === "clog" ? 0x8b6b4a : 0x5eead4); pm.opacity = .3 + .6 * st.flow;
      // LED "baterai": berdenyut saat memproduksi, merah saat gangguan, padam saat trip
      if (st.led) {
        const m = st.led.material, k = live ? 2.5 + 2 * Math.sin(st.t * 5) * st.load : .05;
        m.emissive && m.emissive.set(fault && fault !== "trip" ? 0xf43f5e : 0x22d3ee); m.emissiveIntensity = k;
        glow.position.copy(st.led.getWorldPosition(new THREE.Vector3())); glow.intensity = live ? 1.5 + Math.sin(st.t * 5) : 0;
        glow.color.set(fault ? 0xf43f5e : 0x22d3ee);
      }
      if (st.plug) {
        const pp = st.plug.getWorldPosition(new THREE.Vector3());
        rings.forEach((r, i) => { const k = (st.t * .6 + i / 3) % 1; r.position.copy(pp).add(new THREE.Vector3(0, .05 + k * .3, 0));
          r.scale.setScalar(.3 + k * 1.8); r.material.opacity = (1 - k) * .8; r.material.color.set(fault ? 0xf43f5e : 0x22d3ee); });
      }
      grid.rotation.y += dt * .1;
      ctl.update();
      const dark = document.documentElement.dataset.theme !== "light";
      renderer.toneMappingExposure = dark ? .78 : 1.0; grid.children.forEach(g => g.material.color.set(dark ? 0x22d3ee : 0x0891b2));
      composer && dark ? composer.render() : renderer.render(scene, cam);
      requestAnimationFrame(frame);
    }
    frame();
    new ResizeObserver(() => { if (!W() || !H()) return; renderer.setSize(W(), H()); cam.aspect = W() / H(); cam.updateProjectionMatrix(); composer && composer.setSize(W(), H()); }).observe(el);
    return api;
  }

  function dotTex() {
    const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d");
    const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.4, "rgba(160,240,255,.6)"); g.addColorStop(1, "rgba(0,0,0,0)");
    x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
  }
  window.Twin = { create };
})();
