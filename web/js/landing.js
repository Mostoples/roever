(function () {
  FX.water({ intensity: 1 }); FX.ambient();
  const fmt = (v, d = 0) => v.toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });

  // hero twin
  Twin.create(document.getElementById("twin-hero"), { cam: [2.3, 1.0, 2.8], targetY: .0, targetX: .08, zoom: false });

  // scrollytelling: explode terikat langkah aktif
  let how = null;
  Twin.create(document.getElementById("twin-how"), { cam: [2.7, 1.6, 3.7], targetY: .05, targetX: .05, autoRotate: true, zoom: false, onReady: a => how = a });
  const steps = [...document.querySelectorAll(".step")];
  const sio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    steps.forEach(s => s.classList.toggle("active", s === e.target));
    const i = steps.indexOf(e.target);
    document.getElementById("how-step").textContent = `0${i + 1} / 0${steps.length}`;
    document.getElementById("how-prog").style.width = `${(i + 1) / steps.length * 100}%`;
    if (how) { how.setExplode(+e.target.dataset.ex); how.setFlow(+e.target.dataset.flow); }
    const r = e.target.getBoundingClientRect(), tw = document.getElementById("twin-how").getBoundingClientRect();
    if (i === 3 || i === 4) FX.bolt([tw.left + tw.width * .5, tw.top + tw.height * .3], [r.left, r.top + r.height / 2], { branches: 3 });
  }), { rootMargin: "-45% 0px -45% 0px" });
  steps.forEach(s => sio.observe(s));

  // pipeline AIoT: petir merambat node ke node secara berkala
  const nodes = [...document.querySelectorAll("[data-node]")];
  let k = 0;
  setInterval(() => {
    const pipe = document.getElementById("pipe").getBoundingClientRect();
    if (pipe.bottom < 0 || pipe.top > innerHeight || innerWidth < 980) return;
    const a = nodes[k % (nodes.length - 1)], b = nodes[k % (nodes.length - 1) + 1];
    nodes.forEach(n => n.classList.remove("charged")); a.classList.add("charged"); b.classList.add("charged");
    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    FX.bolt([ra.right - 4, ra.top + ra.height / 2], [rb.left + 4, rb.top + rb.height / 2], { branches: 1, life: 18, rough: .3 });
    k++;
  }, 900);

  // simulasi modular
  const $ = id => document.getElementById(id);
  function upd() {
    const H = +$("H").value, Q = +$("Q").value, N = +$("N").value;
    for (const id of ["H", "Q", "N"]) { const el = $(id); el.style.setProperty("--p", (el.value - el.min) / (el.max - el.min) * 100 + "%"); }
    const per = SIM.pEl(Q, H), P = per * N, kWh = P * 24 / 1000;
    $("vH").textContent = fmt(H, 1) + " m"; $("vQ").textContent = fmt(Q, 1) + " L/s"; $("vN").textContent = N;
    $("oP").textContent = fmt(P) + " W"; $("oE").textContent = fmt(kWh, 1) + " kWh";
    $("oL").textContent = fmt(Math.floor(kWh * 1000 / (10 * 12))); $("oEta").textContent = fmt(SIM.eta(Q, H) * 100, 1) + "%";
    $("oC").textContent = "Rp" + fmt(Math.round(SIM.lcoe({ P: per }) / 10) * 10) + "/kWh"; $("oQ").textContent = fmt(Q * N, 1) + " L/s";
    const mods = $("mods");
    while (mods.children.length < N) mods.appendChild(Object.assign(document.createElement("div"), { className: "mod" }));
    while (mods.children.length > N) mods.lastChild.remove();
    [...mods.children].forEach(m => m.style.setProperty("--fill", Math.min(100, per / 2.6) + "%"));
  }
  ["H", "Q", "N"].forEach(id => $(id).addEventListener("input", e => {
    upd(); const r = e.target.getBoundingClientRect(), m = $("mods").lastChild.getBoundingClientRect();
    if (Math.random() < .35) FX.bolt([r.right, r.top], [m.left + m.width / 2, m.top + 8], { branches: 1, life: 10 });
  }));
  upd();
})();
