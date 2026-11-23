(function () {
  const sess = Auth.guard(); if (!sess) return;
  FX.water({ intensity: .55, scale: .4 }); FX.ambient();
  const $ = id => document.getElementById(id), P = SIM.PAPER;
  const CV = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const fmt = (v, d = 0) => (Number.isFinite(v) ? v : 0).toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });
  const COLORS = ["#22D3EE", "#FACC15", "#A78BFA"];
  const isWarga = sess.role === "warga";
  document.body.classList.add("role-" + sess.role);

  // ---------- pengguna ----------
  $("uname").textContent = sess.name; $("urole").textContent = Auth.ROLES[sess.role]; $("avatar").textContent = sess.name[0].toUpperCase();
  $("logout").onclick = () => Auth.logout();
  $("user").onclick = e => { if (e.target.id !== "logout") $("user").classList.toggle("open"); };
  document.querySelectorAll("#nav a").forEach(a => { if (a.dataset.role && !a.dataset.role.split(" ").includes(sess.role)) a.remove(); });

  // ---------- simulasi armada ----------
  const mods = [
    new SIM.Module("ROEVER-01", { H: 5.0, Q: 8.0, load: .9, dist: .6, health: 97, energy: 2.1 }),
    new SIM.Module("ROEVER-02", { H: 5.0, Q: 7.6, load: .82, dist: 1.4, health: 92, energy: 1.9 }),
    new SIM.Module("ROEVER-03", { H: 4.9, Q: 7.2, load: .75, dist: 2.6, health: 88, energy: 1.7 }),
  ];
  mods.forEach(m => m.startup = 99);
  let speed = 1, grace = 8, sel = 0, events = [], logRows = [], synced = 0;
  const THR = { Vmin: P.Vmin, Vmax: P.Vmax, fMin: P.fMin, fMax: P.fMax, Tmax: 65, vibMax: 1.0, Imax: 2.0 };
  document.querySelectorAll(".speed button").forEach(b => b.onclick = () => {
    speed = +b.dataset.sp; document.querySelectorAll(".speed button").forEach(x => x.classList.toggle("on", x === b)); });

  function toast(msg, kind = "warn") {
    const t = document.createElement("div"); t.className = "toast " + kind; t.innerHTML = msg; $("toasts").appendChild(t);
    setTimeout(() => t.classList.add("out"), 4200); setTimeout(() => t.remove(), 4800);
    if (kind !== "ok") { const r = t.getBoundingClientRect(); FX.bolt([r.left, r.top + r.height / 2], [r.left - 160, r.top + 60 + Math.random() * 80], { branches: 2, color: kind === "bad" ? "rgba(244,63,94,.6)" : undefined }); }
  }

  // ---------- routing ----------
  const TITLES = { overview: "Ringkasan", warga: "Listrik Desa", module: "Modul & Digital Twin", ai: "Edge AI · Perawatan Prediktif", lora: "Jaringan LoRa",
    maint: "Perawatan", plan: "Perencana Lokasi", history: "Riwayat & Ekspor", settings: "Pengaturan" };
  function route() {
    let v = (location.hash || "#overview").slice(1);
    if (!document.querySelector(`#nav a[data-v="${v}"]`) && v !== "warga") v = "overview";
    if (isWarga && v === "overview") v = "warga";
    document.querySelectorAll(".view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
    document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.v === v || (v === "warga" && a.dataset.v === "overview")));
    $("vtitle").textContent = TITLES[v]; view = v;
    if (v === "module") ensureTwin();
    if (v === "plan") plan();
    if (v === "settings") settings();
    if (v === "maint") maint();
    render(true);
  }
  let view = "overview"; addEventListener("hashchange", route);

  // ---------- peta desa (SVG) ----------
  const svgNS = "http://www.w3.org/2000/svg";
  const MODPOS = [[300, 170], [390, 170], [480, 170]], HOUSES = [[150, 300], [230, 340], [330, 310], [430, 350], [530, 300], [610, 340], [700, 300]];
  function el(tag, attrs, parent) { const e = document.createElementNS(svgNS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; }
  const mapMods = MODPOS.map(([x, y], i) => {
    const g = el("g", { transform: `translate(${x} ${y})`, class: "map-mod" }, $("map-mods"));
    el("rect", { x: -26, y: -30, width: 52, height: 60, rx: 10, style: "fill:var(--panel-solid)", stroke: COLORS[i], "stroke-width": 1.5 }, g);
    el("circle", { class: "rotor", r: 12, fill: "none", stroke: COLORS[i], "stroke-width": 3, "stroke-dasharray": "6 4" }, g);
    const t = el("text", { y: 48, "text-anchor": "middle", class: "svg-t" }, g); t.textContent = "0" + (i + 1);
    g.style.cursor = "pointer"; g.onclick = () => { sel = i; location.hash = "#module"; };
    return g;
  });
  const cables = [];
  HOUSES.forEach(([x, y], i) => {
    const g = el("g", { transform: `translate(${x} ${y})` }, $("map-houses"));
    el("path", { d: "M-16 4 L0 -12 L16 4 V18 H-16Z", style: "fill:var(--panel-solid);stroke:var(--ink-2)", "stroke-width": 1.2 }, g);
    el("rect", { class: "win", x: -5, y: 4, width: 10, height: 9, rx: 1.5, fill: "#FACC15" }, g);
    const m = MODPOS[i % 3];
    cables.push(el("path", { class: "cable", d: `M${m[0]} ${m[1] + 30} C ${m[0]} ${m[1] + 80}, ${x} ${y - 60}, ${x} ${y - 12}`, stroke: "#FACC15", fill: "none", "stroke-width": 1.6 }, $("map-cables")));
  });
  MODPOS.forEach(m => el("path", { class: "cable data", d: `M${m[0] + 26} ${m[1] - 10} Q ${(m[0] + 680) / 2} ${m[1] - 70} 654 190`, stroke: "#22D3EE", fill: "none", "stroke-width": 1, opacity: .6 }, $("map-cables")));

  // ---------- kartu modul ----------
  $("modCards").innerHTML = mods.map((m, i) => `<div class="mcard glass electric" data-i="${i}">
      <div class="mh"><b>${m.id}</b><span class="st mono" id="st${i}">—</span></div>
      <div class="mbig mono"><em id="mp${i}">—</em><small>W</small></div>
      <div class="mrow mono"><span>V <b id="mv${i}">—</b></span><span>f <b id="mf${i}">—</b></span><span>T <b id="mt${i}">—</b></span></div>
      <div class="hbar"><i id="mh${i}"></i></div><div class="mrow mono muted"><span>kesehatan <b id="mhv${i}">—</b></span><span>LoRa <b id="ml${i}">—</b></span></div></div>`).join("");
  document.querySelectorAll(".mcard").forEach(c => c.onclick = () => { sel = +c.dataset.i; location.hash = "#module"; });
  $("legPow").innerHTML = mods.map((m, i) => `<span><i style="background:${COLORS[i]}"></i>${m.id}</span>`).join("");
  $("wMods").innerHTML = mods.map((m, i) => `<div class="wm" id="wm${i}"><i></i><b>Pembangkit ${i + 1}</b><span>—</span></div>`).join("");

  // ---------- modul & twin ----------
  $("modTabs").innerHTML = mods.map((m, i) => `<button data-i="${i}">${m.id}</button>`).join("");
  $("modTabs").onclick = e => { const b = e.target.closest("button"); if (b) { sel = +b.dataset.i; render(true); } };
  const G = {}, GDEF = [
    ["P", "Daya", "W", 0, 260, null, 0, "#FACC15"], ["V", "Tegangan", "V", 160, 260, [P.Vmin, P.Vmax], 0], ["I", "Arus", "A", 0, 3, null, 2],
    ["f", "Frekuensi", "Hz", 40, 56, [P.fMin, P.fMax], 1], ["rpm", "Putaran", "rpm", 0, 1800, null, 0], ["eta", "Efisiensi", "%", 0, 70, null, 1, "#FACC15"],
    ["Q", "Debit", "L/s", 0, 12, null, 1], ["H", "Head", "m", 0, 8, null, 1], ["T", "Suhu gen.", "°C", 20, 80, [0, 65], 0], ["vib", "Getaran", "g", 0, 2, [0, 1], 2],
  ];
  $("gauges").innerHTML = GDEF.map(g => `<div class="gauge glass" id="g-${g[0]}"></div>`).join("");
  GDEF.forEach(([k, label, unit, min, max, band, dec, color]) => G[k] = Charts.gauge($("g-" + k), { label, unit, min, max, band, dec, color }));
  let twin = null;
  function ensureTwin() {
    if (twin) return;
    Twin.create($("twin"), { cam: [2.3, 1.1, 2.8], targetY: .0, targetX: -.05, onReady: a => twin = a });
  }
  $("explode").oninput = e => { twin && twin.setExplode(+e.target.value); e.target.style.setProperty("--p", e.target.value * 100 + "%"); };
  document.querySelectorAll(".faults button").forEach(b => b.onclick = () => {
    if (sess.role === "warga") return;
    const m = mods[sel], f = b.dataset.f;
    if (f === "clear") { m.clear(); toast(`✓ ${m.id} dipulihkan, relai terhubung kembali.`, "ok"); }
    else { m.inject(f); toast(`⚠ Gangguan disuntikkan ke ${m.id}: <b>${b.textContent}</b>. Tunggu deteksi Edge AI…`); }
    const r = b.getBoundingClientRect(), t = $("twin").getBoundingClientRect();
    FX.bolt([r.left + r.width / 2, r.top], [t.left + t.width / 2, t.top + t.height * .45], { branches: 3, life: 18 });
  });

  // ---------- Edge AI ----------
  $("probs").innerHTML = SIM.CLASSES.map((c, i) => `<div class="prob"><span>${c}</span><div class="pb"><i id="pb${i}"></i></div><b class="mono" id="pv${i}">—</b></div>`).join("");
  $("grace").oninput = e => { grace = +e.target.value; $("graceV").textContent = grace + " s"; e.target.style.setProperty("--p", grace / 20 * 100 + "%"); };
  $("grace").style.setProperty("--p", "40%");
  function pushEvent(m, cls) {
    const sev = cls === 3 ? "bad" : "warn";
    events.unshift({ t: new Date(), id: m.id, cls, relay: m.relay });
    const tl = $("timeline"); tl.querySelector(".empty")?.remove();
    const row = document.createElement("div"); row.className = "ev " + sev;
    row.innerHTML = `<span class="mono">${new Date().toLocaleTimeString("id-ID")}</span><b>${m.id}</b><span>${SIM.CLASSES[cls]}</span><span class="mono">${m.relay ? "peringatan" : "RELAI MEMUTUS BEBAN"}</span>`;
    tl.prepend(row);
    toast(`${sev === "bad" ? "⛔" : "⚠"} <b>${m.id}</b>: Edge AI mendeteksi <b>${SIM.CLASSES[cls]}</b>${m.relay ? "" : ". Relai memutus beban."}`, sev);
  }

  // ---------- LoRa ----------
  $("links").innerHTML = mods.map((m, i) => `<div class="link"><div><b>${m.id}</b><small class="mono" id="lk${i}">—</small></div>
     <div class="q mono" id="lq${i}"></div><button class="btn ghost sm" data-l="${i}">Putuskan</button></div>`).join("");
  $("links").onclick = e => { const b = e.target.closest("button"); if (!b) return; const m = mods[+b.dataset.l];
    m.online = !m.online; b.textContent = m.online ? "Putuskan" : "Pulihkan";
    toast(m.online ? `✓ Tautan ${m.id} pulih. Buffer dikirim ulang.` : `⌁ Tautan ${m.id} putus. Data disimpan di memori perangkat (store-and-forward).`, m.online ? "ok" : "warn"); };
  const packets = [];
  function drawLora() {
    const cv = $("cLora"); if (!cv.offsetParent) return;
    const r = cv.getBoundingClientRect(), d = devicePixelRatio; cv.width = r.width * d; cv.height = r.height * d;
    const x = cv.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0);
    const cx = r.width * .5, cy = r.height * .52, k = Math.min(r.width, r.height) / 6.3;
    for (let i = 1; i <= 6; i++) { x.strokeStyle = `rgba(34,211,238,${i === 6 ? .35 : .1})`; x.setLineDash(i === 6 ? [5, 5] : []);
      x.beginPath(); x.arc(cx, cy, i * .5 * k, 0, 7); x.stroke(); x.fillStyle = CV("--muted"); x.font = "10px JetBrains Mono"; x.fillText(i * .5 + " km", cx + i * .5 * k + 4, cy - 4); }
    x.setLineDash([]);
    const now = performance.now() / 1000;
    mods.forEach((m, i) => {
      const a = -2.2 + i * 1.5, px = cx + Math.cos(a) * m.dist * k, py = cy + Math.sin(a) * m.dist * k;
      x.strokeStyle = m.online ? "rgba(34,211,238,.35)" : "rgba(244,63,94,.5)"; x.setLineDash(m.online ? [] : [3, 5]);
      x.beginPath(); x.moveTo(px, py); x.lineTo(cx, cy); x.stroke(); x.setLineDash([]);
      if (m.online) for (let j = 0; j < 3; j++) { const u = (now * .6 + j / 3 + i * .2) % 1;
        x.fillStyle = COLORS[i]; x.shadowColor = COLORS[i]; x.shadowBlur = 12; x.beginPath(); x.arc(px + (cx - px) * u, py + (cy - py) * u, 3, 0, 7); x.fill(); x.shadowBlur = 0; }
      x.fillStyle = CV("--panel-solid"); x.strokeStyle = COLORS[i]; x.lineWidth = 2; x.beginPath(); x.arc(px, py, 14, 0, 7); x.fill(); x.stroke(); x.lineWidth = 1;
      x.fillStyle = CV("--ink"); x.font = "600 11px Satoshi, sans-serif"; x.textAlign = "center"; x.fillText(m.id, px, py + 30);
      x.fillStyle = m.online ? CV("--ink-2") : "#F43F5E"; x.font = "10px JetBrains Mono"; x.fillText(m.online ? `${m.rssi.toFixed(0)} dBm` : `buffer ${m.loraQueue}`, px, py + 44); x.textAlign = "left";
    });
    const pulse = (now % 1.6) / 1.6; x.strokeStyle = `rgba(250,204,21,${1 - pulse})`; x.beginPath(); x.arc(cx, cy, 16 + pulse * 40, 0, 7); x.stroke();
    x.fillStyle = "#FACC15"; x.shadowColor = "#FACC15"; x.shadowBlur = 16; x.beginPath(); x.arc(cx, cy, 10, 0, 7); x.fill(); x.shadowBlur = 0;
    x.fillStyle = CV("--ink"); x.font = "600 11px Satoshi"; x.textAlign = "center"; x.fillText("GATEWAY", cx, cy + 28); x.textAlign = "left";
  }

  // ---------- perawatan ----------
  function maint() {
    $("maint").innerHTML = mods.map((m, i) => {
      const days = Math.max(3, Math.round((m.health - 60) * 2.2));
      return `<div class="panel glass mt">
        <div class="ph"><h3>${m.id}</h3><span class="st mono ${m.maint ? "warn" : ""}">${m.maint ? "DILEPAS UNTUK PERAWATAN" : "BEROPERASI"}</span></div>
        <div class="ring" style="--v:${m.health}"><b class="mono">${fmt(m.health)}%</b><small>indeks kesehatan</small></div>
        <ul class="mlist mono"><li><span>Perkiraan servis runner</span><b>${days} hari lagi</b></li><li><span>Pembersihan saringan</span><b>${Math.max(1, Math.round(days / 4))} hari lagi</b></li>
        <li><span>Energi kumulatif</span><b>${fmt(m.energy, 2)} kWh</b></li><li><span>Waktu lepas modul</span><b>±18 menit</b></li></ul>
        <button class="btn ${m.maint ? "" : "ghost"} sm" data-mt="${i}">${m.maint ? "Pasang kembali" : "Lepas untuk perawatan"}</button></div>`;
    }).join("");
    $("maint").querySelectorAll("[data-mt]").forEach(b => b.onclick = () => {
      const m = mods[+b.dataset.mt]; m.maint = !m.maint; if (!m.maint) { m.startup = 0; m.clear(); m.health = Math.min(99, m.health + 6); }
      toast(m.maint ? `⚙ ${m.id} dilepas. Modul lain tetap memasok listrik.` : `✓ ${m.id} terpasang kembali, start-up bertahap.`, m.maint ? "warn" : "ok"); maint();
    });
    const C = ["Kelurusan poros, kopling & dudukan diperiksa", "Uji kebocoran sebelum bertegangan", "Titik nol instrumen dibandingkan alat acuan; offset dicatat",
      "Fungsi pemutus proteksi (relai) terverifikasi", "Batas aman head, debit, putaran, tegangan, arus, suhu dicatat", "Saringan forebay dibersihkan dari sampah",
      "Firmware & catatan kalibrasi dibekukan"];
    let saved = {}; try { saved = JSON.parse(localStorage.getItem("roever.checks") || "{}"); } catch {}
    $("checks").innerHTML = C.map((c, i) => `<label class="ck"><input type="checkbox" data-c="${i}" ${saved[i] ? "checked" : ""}><span>${c}</span></label>`).join("");
    $("checks").onchange = e => { saved[e.target.dataset.c] = e.target.checked; try { localStorage.setItem("roever.checks", JSON.stringify(saved)); } catch {} };
  }

  // ---------- perencana lokasi ----------
  function plan() {
    const v = id => +$(id).value;
    const H = v("pHg") * (1 - v("pLoss") / 100), demand = v("pHouse") * (v("pLamp") * 10 * v("pHours") + v("pOther")) / 1000;
    const months = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
    const Qm = months.map((_, i) => v("pQd") + (v("pQw") - v("pQd")) * (.5 + .5 * Math.cos((i - 0.5) / 12 * 2 * Math.PI)));
    const Qper = Math.min(8, ...Qm.map(q => q * .7)), per = SIM.pEl(Qper, H), dayK = per * 24 / 1000;
    const n = Math.max(1, Math.ceil(demand / Math.max(dayK, .01)));
    const supply = Qm.map(q => { const usable = q * .7, k = Math.min(n, Math.floor(usable / 8) || 0), rest = Math.min(8, usable - k * 8);
      return (k * SIM.pEl(8, H) + (k < n && rest > 2 ? SIM.pEl(rest, H) : 0)) * 24 / 1000; });
    const lc = SIM.lcoe({ P: per });
    $("pOut").innerHTML = [["Modul disarankan", n], ["Kebutuhan desa", fmt(demand, 1) + " kWh/hari"], ["Head bersih", fmt(H, 2) + " m"],
      ["Daya per modul", fmt(per) + " W"], ["Biaya komponen", "Rp" + fmt(n * P.cost / 1e6, 1) + " jt"], ["Biaya energi", "Rp" + fmt(Math.round(lc / 10) * 10) + "/kWh"]]
      .map(([a, b]) => `<div><span>${a}</span><b class="mono">${b}</b></div>`).join("");
    const short = supply.filter(s => s < demand).length;
    $("pNote").textContent = short ? `${short} bulan defisit saat kemarau` : "pasokan cukup sepanjang tahun";
    $("pNote").style.color = short ? "var(--warn)" : "var(--ok)";
    Charts.bars($("cPlan"), months.map((l, i) => ({ l, a: supply[i], b: demand, col: supply[i] < demand ? "#FB923C" : "#22D3EE" })));
  }
  document.querySelectorAll(".plan-form input").forEach(i => i.oninput = plan);

  // ---------- pengaturan ----------
  function settings() {
    const T = [["Vmin", "Tegangan minimum (V)"], ["Vmax", "Tegangan maksimum (V)"], ["fMin", "Frekuensi minimum (Hz)"], ["fMax", "Frekuensi maksimum (Hz)"],
      ["Tmax", "Suhu generator maks (°C)"], ["vibMax", "Getaran maks (g RMS)"], ["Imax", "Arus maks (A)"]];
    $("thr").innerHTML = T.map(([k, l]) => `<label>${l}<input type="number" step=".1" data-k="${k}" value="${THR[k]}"></label>`).join("") +
      `<p class="hint">Default dari hasil commissioning paper: 209–231 V (±5% dari 220 V), 49–51 Hz, suhu uji maks 57 °C.</p>`;
    $("thr").oninput = e => { THR[e.target.dataset.k] = +e.target.value; };
    const us = Auth.users();
    $("users").innerHTML = `<table class="ut"><thead><tr><th>Nama</th><th>Email</th><th>Peran</th><th></th></tr></thead><tbody>${us.map(u => `<tr><td>${esc(u.name)}</td><td class="mono">${esc(u.email)}</td>
      <td><select data-u="${esc(u.email)}" ${u.email === sess.email ? "disabled" : ""}>${Object.entries(Auth.ROLES).map(([k, v]) => `<option value="${k}" ${u.role === k ? "selected" : ""}>${v}</option>`).join("")}</select></td>
      <td>${u.email === sess.email ? "<small class='muted'>Anda</small>" : `<button class="del" data-d="${esc(u.email)}">Hapus</button>`}</td></tr>`).join("")}</tbody></table>`;
    $("users").onchange = e => { try { Auth.setRole(e.target.dataset.u, e.target.value); toast("✓ Peran diperbarui.", "ok"); } catch (er) { toast(er.message, "bad"); } };
    $("users").onclick = e => { const d = e.target.dataset.d; if (!d) return; try { Auth.removeUser(d); settings(); toast("Pengguna dihapus.", "ok"); } catch (er) { toast(er.message, "bad"); } };
  }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // ---------- ekspor ----------
  $("csv").onclick = () => {
    const head = "waktu,modul,P_W,V,I_A,f_Hz,rpm,T_C,Q_Ls,H_m,eta,kelas_ai\n";
    const body = logRows.map(r => [r.time, r.id, r.P.toFixed(1), r.V.toFixed(1), r.I.toFixed(3), r.f.toFixed(2), r.rpm.toFixed(0), r.T.toFixed(1), r.Q.toFixed(2), r.H.toFixed(2), r.eta.toFixed(3), SIM.CLASSES[r.cls]].join(",")).join("\n");
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([head + body], { type: "text/csv" }));
    a.download = `roever_telemetri_${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.csv`; a.click();
    toast(`✓ ${logRows.length} baris telemetri diekspor.`, "ok");
  };
  $("sync").onclick = () => { const n = logRows.length - synced; synced = logRows.length; $("syncInfo").textContent = `Baris tersinkron: ${synced} · terakhir ${new Date().toLocaleTimeString("id-ID")}`;
    toast(`✓ ${n} baris dikirim gateway ke Google Spreadsheet (simulasi).`, "ok"); };

  // ---------- loop simulasi ----------
  let tick = 0, totalHist = [];
  function step() {
    for (let s = 0; s < speed; s++) {
      tick++;
      mods.forEach(m => {
        const before = m.alarm; const snap = m.step(1, grace);
        if (!before && m.alarm) pushEvent(m, m.alarm.cls);
        if (tick % 5 === 0) logRows.push({ ...snap, time: new Date().toISOString(), id: m.id });
      });
      if (logRows.length > 5000) logRows.splice(0, 1000);
      totalHist.push(mods.reduce((a, m) => a + m.P, 0)); if (totalHist.length > 120) totalHist.shift();
    }
    render();
  }
  setInterval(step, 1000);
  setInterval(() => { if (view === "lora") drawLora(); }, 50);
  setInterval(() => $("clock").textContent = new Date().toLocaleTimeString("id-ID"), 1000);

  function render(force) {
    const tot = mods.reduce((a, m) => a + m.P, 0), E = mods.reduce((a, m) => a + m.energy, 0), on = mods.filter(m => !m.maint && m.relay).length;
    const alarms = mods.filter(m => m.alarm);
    // overview
    $("kP").textContent = fmt(tot); $("kE").textContent = fmt(E, 2); $("kE2").textContent = `≈ ${fmt(E * 1000 / 120)} jam-lampu LED 10 W`;
    $("kM").textContent = on; $("kM2").textContent = mods.some(m => m.maint) ? "1 modul dalam perawatan" : "semua modul paralel";
    $("kA").textContent = alarms.length ? `${alarms.length} PERINGATAN` : "NORMAL"; $("kA").style.color = alarms.length ? "var(--bad)" : "var(--ok)";
    $("kA2").textContent = alarms.length ? alarms.map(m => m.id + ": " + SIM.CLASSES[m.alarm.cls]).join(" · ") : `inferensi ${fmt(mods[0].ai.ms || 12, 1)} ms · 4 kelas`;
    Charts.line($("sP"), [{ data: totalHist, color: "#FACC15", fill: true, dot: false }], { min: 0, n: 120, bare: true });
    mods.forEach((m, i) => {
      const st = m.maint ? ["PERAWATAN", "warn"] : !m.relay ? ["TRIP", "bad"] : m.alarm ? ["WASPADA", "warn"] : ["NORMAL", "ok"];
      const se = $("st" + i); se.textContent = st[0]; se.className = "st mono " + st[1];
      $("mp" + i).textContent = fmt(m.P); $("mv" + i).textContent = fmt(m.V) + " V"; $("mf" + i).textContent = fmt(m.f, 1) + " Hz"; $("mt" + i).textContent = fmt(m.T) + " °C";
      $("mh" + i).style.width = m.health + "%"; $("mhv" + i).textContent = fmt(m.health) + "%"; $("ml" + i).textContent = m.online ? fmt(m.rssi) + " dBm" : "buffer " + m.loraQueue;
      mapMods[i].classList.toggle("bad", st[1] !== "ok"); mapMods[i].querySelector(".rotor").style.animationDuration = m.P > 5 ? (2.4 - m.P / 120) + "s" : "0s";
      const w = $("wm" + i); w.className = "wm " + st[1]; w.querySelector("span").textContent = st[1] === "ok" ? "normal" : st[1] === "bad" ? "berhenti sementara, sedang ditangani" : m.maint ? "sedang dirawat" : "perlu dicek";
    });
    cables.forEach((c, i) => { const m = mods[i % 3]; const live = m.P > 5; c.classList.toggle("off", !live); c.style.animationDuration = (3.2 - m.P / 100) + "s";
      $("map-houses").children[i].querySelector(".win").style.opacity = live ? 1 : .15; });
    Charts.line($("cPow"), mods.map((m, i) => ({ data: m.hist.slice(-120).map(h => h.P), color: COLORS[i] })), { min: 0, max: 240, n: 120 });
    // warga
    const lamps = Math.floor(tot / 10);
    $("wE").textContent = fmt(E, 1) + " kWh"; $("wLamp").textContent = `setara ${fmt(E * 1000 / 120)} lampu LED menyala 12 jam`;
    $("wP").textContent = fmt(tot) + " W"; $("wLampNow").textContent = fmt(lamps);
    const bad = mods.some(m => !m.relay || m.alarm);
    $("wStatus").className = "w-status " + (bad ? "warn" : "ok"); $("wStatus").querySelector(".w-ico").textContent = bad ? "!" : "✓";
    $("wTitle").textContent = bad ? "Ada pembangkit yang sedang ditangani" : "Listrik desa aman";
    $("wDesc").textContent = bad ? "Operator sudah menerima peringatan otomatis. Pembangkit lain tetap menyala." : "Semua pembangkit bekerja normal.";
    // modul
    if (view === "module") {
      const m = mods[sel]; document.querySelectorAll("#modTabs button").forEach((b, i) => b.classList.toggle("on", i === sel));
      G.P(m.P); G.V(m.V); G.I(m.I); G.f(m.f); G.rpm(m.rpm); G.eta((m.eta || 0) * 100); G.Q(m.Qm || 0); G.H(m.Hm || 0); G.T(m.T); G.vib(m.vib);
      const h = m.hist.slice(-120);
      Charts.line($("cVF"), [{ data: h.map(x => x.V), color: "#22D3EE" }, { data: h.map(x => x.f), color: "#FACC15", axis: "r" }], { min: 160, max: 250, rmin: 40, rmax: 56, band: [THR.Vmin, THR.Vmax], bandR: [THR.fMin, THR.fMax], n: 120 });
      Charts.line($("cVT"), [{ data: h.map(x => x.vib), color: "#A78BFA" }, { data: h.map(x => x.T), color: "#FB923C", axis: "r" }], { min: 0, max: 2, rmin: 20, rmax: 80, n: 120 });
      if (twin) { twin.setFault(!m.relay ? "trip" : m.fault); twin.setFlow(m.maint ? 0 : 1); twin.setLoad(m.load); }
      $("relay").textContent = m.maint ? "MODUL DILEPAS" : m.relay ? "RELAI: TERHUBUNG" : "RELAI: TRIP — BEBAN DIPUTUS"; $("relay").className = "relay mono " + (m.relay && !m.maint ? "" : "bad");
    }
    if (view === "ai") {
      const m = mods[sel]; $("aiMod").textContent = m.id; $("aiMs").textContent = fmt(m.ai.ms || 12, 1) + " ms";
      m.ai.p.forEach((p, i) => { $("pb" + i).style.width = p * 100 + "%"; $("pv" + i).textContent = fmt(p * 100, 1) + "%"; $("pb" + i).parentElement.parentElement.classList.toggle("top", i === m.ai.cls); });
      const f = m.ai.feat || {};
      $("feat").innerHTML = [["V rata-rata", fmt(f.V, 1) + " V"], ["I puncak", fmt(f.Ip, 2) + " A"], ["getaran rata-rata", fmt(f.vib, 2) + " g"], ["σ getaran", fmt(f.vibS, 3) + " g"], ["rpm rata-rata", fmt(f.rpm)]]
        .map(([a, b]) => `<span>${a}</span><b>${b}</b>`).join("");
    }
    if (view === "lora") mods.forEach((m, i) => { $("lk" + i).textContent = m.online ? `jarak ${fmt(m.dist, 1)} km · RSSI ${fmt(m.rssi)} dBm · latensi ${fmt(1.1 + m.dist * .12, 1)} s` : "TERPUTUS · menyimpan ke memori";
      $("lq" + i).innerHTML = `<i style="width:${Math.min(100, m.loraQueue)}%"></i><span>${m.loraQueue} paket di buffer</span>`; });
    if (view === "maint" && tick % 10 === 0) maint();
    if (view === "history" && (force || tick % 2 === 0)) {
      $("log").querySelector("tbody").innerHTML = logRows.slice(-60).reverse().map(r => `<tr class="${r.cls ? "warn" : ""}"><td class="mono">${r.time.slice(11, 19)}</td><td>${r.id}</td><td class="mono">${fmt(r.P, 1)}</td><td class="mono">${fmt(r.V, 1)}</td><td class="mono">${fmt(r.I, 2)}</td><td class="mono">${fmt(r.f, 2)}</td><td class="mono">${fmt(r.rpm)}</td><td class="mono">${fmt(r.T, 1)}</td><td>${SIM.CLASSES[r.cls]}</td></tr>`).join("");
    }
  }
  addEventListener("resize", () => render(true));
  addEventListener("themechange", () => render(true));
  for (let i = 0; i < 90; i++) mods.forEach(m => { m.step(1, grace); }), totalHist.push(mods.reduce((a, m) => a + m.P, 0));
  mods.forEach(m => m.alarm = null);
  route();
  window.APP = { go: v => location.hash = "#" + v, mods, inject: (i, f) => { mods[i].inject(f); }, setSpeed: s => speed = s, select: i => { sel = i; render(true); } };
})();
