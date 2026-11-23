/* ROEVER SIM — digital twin numerik (mode simulasi). Konstanta dari paper; model kurva = pendekatan
   karakteristik turbin Francis (efisiensi puncak di titik desain, turun saat Q,H menjauh).
   Figur paper (figures/make_figures.py) memakai rumus yang sama. */
(function () {
  const RHO = 1000, G = 9.81;
  const PAPER = {
    Pmax: 205, Hd: 5.0, Qd: 8, etaMax: .523, Phyd: 392, Vnom: 220, Vmin: 209, Vmax: 231, fMin: 49, fMax: 51,
    Tmax: 57, acc: 95.0, inferMs: 12, pdr: 98.2, loraKm: 3, latency: 1.4, kWhDay: 4.9, cost: 6500000, saving: 35,
    om: 500000, cf: .8, lcoe: 800, tam: 84.6, tamPU: 88.0, tamPEOU: 80.4, swapMin: 18, recycled: 60,
  };
  // asimetris: turun tajam di atas titik desain (overload), landai di bawahnya — sama dengan figures/make_figures.py
  const eta = (Q, H) => PAPER.etaMax * Math.exp(-Math.pow((Q - PAPER.Qd) / (Q > PAPER.Qd ? 2.2 : 6.5), 2) - Math.pow((H - PAPER.Hd) / (H > PAPER.Hd ? 1.2 : 3.2), 2));
  const pHyd = (Q, H) => RHO * G * (Q / 1000) * H;              // Q dalam L/s
  const pEl = (Q, H) => pHyd(Q, H) * eta(Q, H);
  const CLASSES = ["Normal", "Beban lebih mekanis (sumbatan)", "Under-voltage", "Lonjakan arus"];
  const CLS_KEY = [null, "clog", "uv", "surge"];

  /* LCOE sederhana: (biaya modal + O&M*umur) / (energi tahunan*umur) */
  function lcoe({ cost = PAPER.cost, om = PAPER.om, P = PAPER.Pmax, cf = PAPER.cf, years = 10 } = {}) {
    const kWh = P / 1000 * 8760 * cf * years; return (cost + om * years) / kWh;
  }
  function plan({ H = 5, Q = 8, demandKWh = 4.9, modulesMax = 12 }) {
    const per = pEl(Q, H), kWhDay = per * 24 / 1000;
    const n = Math.min(modulesMax, Math.max(1, Math.ceil(demandKWh / Math.max(kWhDay, .01))));
    return { per, kWhDay, n, eta: eta(Q, H), total: per * n, flowNeed: Q * n };
  }

  /* --------- simulator modul real-time (1 Hz, jendela fitur 10 s) --------- */
  class Module {
    constructor(id, opts = {}) {
      this.id = id; this.H = opts.H ?? 5.0; this.Q = opts.Q ?? 8; this.load = opts.load ?? .85;
      this.T = 31; this.fault = null; this.relay = true; this.online = true; this.maint = false; this.startup = 0;
      this.buf = []; this.window = []; this.energy = opts.energy ?? 0; this.health = opts.health ?? 96; this.hist = [];
      this.loraQueue = 0; this.rssi = opts.rssi ?? -96; this.dist = opts.dist ?? 1.2; this.ai = { cls: 0, p: [1, 0, 0, 0] };
      this.alarm = null; this.t = 0;
    }
    inject(f) { this.fault = f; }
    clear() { this.fault = null; this.relay = true; this.alarm = null; }
    step(dt = 1, graceS = 8) {
      this.t += dt; const n = () => (Math.random() - .5) * 2;
      if (this.maint) { Object.assign(this, { P: 0, V: 0, I: 0, f: 0, rpm: 0, vib: 0 }); this.T += (27 - this.T) * .02; return this.snapshot(); }
      let Q = this.Q * (1 + .015 * n()), H = this.H * (1 + .01 * n());
      const f = this.fault;
      if (this.startup < graceS) { this.startup += dt; Q *= .6 + .4 * this.startup / graceS; }
      let e = eta(Q, H);
      if (f === "clog") { Q *= .78; e *= .62; }
      let P = this.relay ? pHyd(Q, H) * e * (.55 + .45 * this.load) / 1 : 0;
      let rpm = 1525 * Math.sqrt(H / PAPER.Hd) * (this.relay ? 1 - .02 * this.load : 1.06) * (f === "clog" ? .93 : 1) + 5 * n();
      let V = PAPER.Vnom * (rpm / 1500) * (1 - .008 * this.load) + 1.2 * n();
      if (f === "uv") V *= .86;
      const Pok = P; let I = this.relay ? P / Math.max(V, 1) : 0;
      if (f === "surge") { I *= 2.4 + .4 * Math.random(); P = V * I; }
      const fr = rpm * 4 / 120 / 1;                                                   // PMG 4 kutub
      const vib = .22 + .05 * Math.abs(n()) + (f === "clog" ? .9 + .3 * Math.random() : 0);
      const Ttarget = 30 + 27 * (P / PAPER.Pmax) * this.load + (f === "surge" ? 14 : 0);
      this.T += (Ttarget - this.T) * .04;
      if (!this.relay) { P = 0; I = 0; }
      Object.assign(this, { P: Math.max(0, P), V, I, f: fr, rpm, vib, Qm: Q, Hm: H, eta: this.relay ? Pok / pHyd(Q, H) : 0 });
      this.energy += this.P * dt / 3600 / 1000;
      // jendela fitur 10 detik -> inferensi Edge AI
      this.window.push([this.V, this.I, this.vib, this.rpm, this.T]); if (this.window.length > 10) this.window.shift();
      this.infer(graceS);
      // LoRa: store-and-forward
      if (!this.online) this.loraQueue++; else if (this.loraQueue) this.loraQueue = Math.max(0, this.loraQueue - 5);
      this.rssi = -88 - this.dist * 9 + 2 * n();
      this.health = Math.max(40, Math.min(99, this.health - (f ? .08 : -.004)));
      const s = this.snapshot(); this.hist.push(s); if (this.hist.length > 600) this.hist.shift();
      return s;
    }
    /* "jaringan saraf kecil" disimulasikan: skor logit dari fitur statistik (mean/std/peak) -> softmax */
    infer(graceS) {
      const w = this.window; if (w.length < 3) return;
      const col = k => w.map(r => r[k]), mean = a => a.reduce((x, y) => x + y) / a.length;
      const std = a => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))); }, peak = a => Math.max(...a);
      const V = mean(col(0)), Ip = peak(col(1)), vib = mean(col(2)), vibS = std(col(2)), rpm = mean(col(3));
      const Inom = PAPER.Pmax / PAPER.Vnom;
      const z = [2.2,
        (vib - .6) * 9 + vibS * 6 + (1450 - rpm) / 80,
        (PAPER.Vmin - V) * .7 + 1 - Math.max(0, vib - .4) * 8,
        (Ip / Inom - 1.5) * 5];
      const ex = z.map(Math.exp), s = ex.reduce((a, b) => a + b); const p = ex.map(x => x / s);
      const cls = p.indexOf(Math.max(...p));
      this.ai = { cls, p, feat: { V, Ip, vib, vibS, rpm }, ms: 11 + Math.random() * 2.4 };
      this.calm = cls ? 0 : (this.calm || 0) + 1;
      if (this.alarm && this.relay && !this.fault && this.calm > 10) this.alarm = null;   // pulih otomatis
      if (cls && this.startup >= graceS && !this.alarm) {
        this.alarm = { cls, at: Date.now(), msg: CLASSES[cls] };
        if (cls === 3 || (cls === 1 && vib > 1.1)) this.relay = false;              // gangguan berat -> relai memutus beban
      }
    }
    snapshot() {
      return { t: this.t, id: this.id, P: this.P, V: this.V, I: this.I, f: this.f, rpm: this.rpm, vib: this.vib, T: this.T,
        Q: this.Qm ?? this.Q, H: this.Hm ?? this.H, eta: this.eta, relay: this.relay, cls: this.ai.cls };
    }
  }
  window.SIM = { PAPER, eta, pHyd, pEl, lcoe, plan, Module, CLASSES, CLS_KEY, RHO, G };
})();
