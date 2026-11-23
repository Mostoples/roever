/* Kalkulator ROEVER v2 (skenario hidrokinetik). Sama dengan figures/make_v2_figures.py. */
(function () {
  const $ = id => document.getElementById(id); if (!$("v2v")) return;
  const RHO = 1000, CP = .25, ARRAY = .8, VPOD = 24;
  const fmt = (v, d = 0) => v.toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });
  let d = .32, mode = "seri";
  const seg = (id, fn) => $(id).addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return;
    $(id).querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); fn(b); upd(true); });
  seg("v2size", b => { d = +b.dataset.d; $("v2v").value = d > .4 ? 2 : 1.2; });
  seg("v2mode", b => { mode = b.dataset.m; });
  function upd(zap) {
    const v = +$("v2v").value, n = +$("v2n").value;
    for (const id of ["v2v", "v2n"]) { const el = $(id); el.style.setProperty("--p", (el.value - el.min) / (el.max - el.min) * 100 + "%"); }
    const p1 = .5 * RHO * Math.PI * d * d / 4 * v ** 3 * CP, tot = p1 * n * (mode === "seri" && n > 1 ? ARRAY : 1), e = tot * 24 / 1000;
    $("v2sV").textContent = (d > .4 ? "L" : "S") + " · Ø " + fmt(d, 2) + " m"; $("v2vV").textContent = fmt(v, 1) + " m/s"; $("v2nV").textContent = n; $("v2mV").textContent = mode;
    $("v2p1").textContent = fmt(p1, 1) + " W"; $("v2pt").textContent = tot >= 1000 ? fmt(tot / 1000, 2) + " kW" : fmt(tot) + " W";
    $("v2e").textContent = fmt(e, 1) + " kWh"; $("v2h").textContent = fmt(Math.floor(e / 2));
    const V = mode === "seri" ? VPOD * n : VPOD; $("v2vb").textContent = fmt(V) + " V DC"; $("v2ib").textContent = fmt(tot / V, 1) + " A";
    const box = $("v2pods"); box.className = "pods " + mode;
    while (box.children.length < n) box.appendChild(Object.assign(document.createElement("i"), { className: "bpod" }));
    while (box.children.length > n) box.lastChild.remove();
    if (zap && window.FX) { const r = box.lastChild.getBoundingClientRect(); FX.spark(r.left + r.width / 2, r.top + r.height / 2, 3); }
  }
  ["v2v", "v2n"].forEach(id => $(id).addEventListener("input", () => upd(Math.random() < .3)));
  upd(false);
})();
