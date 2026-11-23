"""Grafik konsep ROEVER v2 (pod hidrokinetik modular). python figures/make_v2_figures.py -> figures/out/v2_*.png
SEMUA angka = skenario rumus hidrokinetik P = 0,5·ρ·A·v³·Cp·η (belum diuji). Asumsi tertulis di setiap grafik."""
import os, json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
INK, INK2, MUT, WATER, DEEP, VOLT, OK = "#0B1B2B", "#3C5269", "#7A8CA0", "#0EA5E9", "#0B5C84", "#EAB308", "#10B981"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#E4EAF1", "axes.edgecolor": "#B8C4D0", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
RHO, CP = 1000, .25                       # Cp·η gabungan (asumsi konservatif turbin ulir ber-duct + generator)
POD = {"S": .32, "L": .60}                # diameter rotor (m)
ARRAY = .8                                # faktor susunan seri (pemulihan wake, jarak ≥ 12D)
P = lambda d, v: .5 * RHO * np.pi * d ** 2 / 4 * v ** 3 * CP
tag = lambda ax, k="skenario": ax.text(1, 1.02, f"[{k}]", transform=ax.transAxes, ha="right", fontsize=8, color=WATER, fontweight="bold")
def save(fig, n): fig.savefig(f"{OUT}/{n}.png", facecolor="white"); plt.close(fig); print("fig", n)

# 1. daya per pod vs kecepatan arus
v = np.linspace(.5, 3, 100); fig, ax = plt.subplots(figsize=(6.4, 3.3))
for k, c in (("S", WATER), ("L", DEEP)): ax.plot(v, P(POD[k], v), color=c, lw=2.4, label=f"Pod {k} (rotor Ø {POD[k]:.2f} m)".replace(".", ","))
ax.axvspan(.8, 1.5, color=OK, alpha=.08); ax.text(.82, 560, "saluran\nirigasi", fontsize=8, color="#047857")
ax.axvspan(1.5, 2.5, color=VOLT, alpha=.08); ax.text(1.55, 560, "sungai\nberarus", fontsize=8, color="#A16207")
ax.set_xlabel("Kecepatan arus v (m/s)"); ax.set_ylabel("Daya listrik per pod (W)"); ax.set_ylim(0, 650); ax.legend(loc="upper left", bbox_to_anchor=(.0, .82))
ax.set_title("P = ½·ρ·A·v³·Cp·η  (Cp·η = 0,25)", loc="left"); tag(ax); save(fig, "v2_power_curve")

# 2. skenario energi harian
sc = [("1 pod S\nirigasi 1,2 m/s", 1 * P(.32, 1.2) * 24 / 1000), ("7 pod S seri\nsaluran 1,2 m/s", 7 * ARRAY * P(.32, 1.2) * 24 / 1000),
      ("6 pod L paralel\nsungai 2,0 m/s", 6 * P(.6, 2.0) * 24 / 1000), ("1 km saluran\n250 pod S", 250 * ARRAY * P(.32, 1.2) * 24 / 1000)]
fig, ax = plt.subplots(figsize=(6.6, 3.2)); b = ax.bar([s[0] for s in sc], [s[1] for s in sc], color=[WATER, WATER, DEEP, VOLT], width=.6)
idn = lambda v, d=1: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
for r, (_, e) in zip(b, sc):
    sub = f"≈ {idn(e / 2, 0)} rumah*" if e >= 4 else f"≈ {idn(e * 1000 / 120, 0)} lampu LED 10 W·12 jam"
    ax.text(r.get_x() + r.get_width() / 2, e * 1.12, f"{idn(e)} kWh/hari\n{sub}", ha="center", fontsize=8.5, color=INK)
ax.set_yscale("log"); ax.set_ylim(.3, 600); ax.set_ylabel("Energi (kWh/hari, skala log)")
ax.set_title("Skenario energi harian modul ROEVER v2", loc="left"); tag(ax)
ax.text(0, -.32, "*asumsi 2 kWh/rumah/hari · seri: faktor susunan 0,8 · jarak pod 4 m", transform=ax.transAxes, fontsize=7.5, color=MUT); save(fig, "v2_scenarios")

# 3. skalabilitas: km saluran terpasang -> MW & rumah
km = np.array([1, 5, 10, 50, 100, 500, 1000]); per_km = 250 * ARRAY * P(.32, 1.2)
fig, ax = plt.subplots(figsize=(6.4, 3.2)); ax.loglog(km, km * per_km / 1e6, color=WATER, marker="o", lw=2.4)

for x in (1, 10, 100, 1000):
    mw = x * per_km / 1e6; ax.annotate(f"{idn(mw, 3 if mw < .1 else 2)} MW\n≈ {idn(x * per_km * 24 / 1000 / 2, 0)} rumah", (x, mw), (x * 1.25, mw * .3), fontsize=8, color=DEEP)
ax.set_xlabel("Panjang saluran irigasi terpasang (km)"); ax.set_ylabel("MW"); ax.set_title("Bila setiap titik saluran terpasang (pod S, 1,2 m/s)", loc="left"); tag(ax)
save(fig, "v2_scaling")

# 4. peta potensi ilustratif (jaringan sungai & saluran dengan titik modul)
rng = np.random.default_rng(5); fig, ax = plt.subplots(figsize=(7.2, 4.6)); ax.set_facecolor("#06111F"); fig.patch.set_facecolor("#06111F"); ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks([]); ax.set_yticks([])
t = np.linspace(0, 1, 300); main = np.c_[t * 10, 3 + 1.2 * np.sin(t * 6) + .4 * np.sin(t * 17)]
ax.plot(*main.T, color="#22D3EE", lw=6, alpha=.5); ax.plot(*main.T, color="#7DF9FF", lw=1.5)
nodes = []
for k in range(7):     # anak sungai & saluran irigasi
    i0 = rng.integers(20, 280); p0 = main[i0]; ang = rng.uniform(.6, 1.3) * (1 if k % 2 else -1); L = rng.uniform(1.5, 3.2)
    tt = np.linspace(0, 1, 60); br = np.c_[p0[0] + np.cos(ang) * L * tt + .2 * np.sin(tt * 8), p0[1] + np.sin(ang) * L * tt]
    ax.plot(*br.T, color="#22D3EE", lw=2.2, alpha=.45); ax.plot(*br.T, color="#A5F3FC", lw=.7)
    nodes += [br[j] for j in range(6, 60, 9)]
nodes += [main[j] for j in range(10, 300, 22)]
for x, y in nodes: ax.add_patch(Circle((x, y), .09, color="#FACC15", zorder=5)); ax.add_patch(Circle((x, y), .2, color="#FACC15", alpha=.18, zorder=4))
ax.text(.2, 6.1, f"{len(nodes)} titik modul · ilustrasi", color="#EAF6FF", fontsize=12, fontweight="bold")
ax.text(.2, 5.65, "sungai utama: pod L paralel · saluran: pod S seri", color="#A9C3D9", fontsize=9)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.set_aspect("equal")
fig.savefig(f"{OUT}/v2_potential_map.png", facecolor="#06111F", dpi=300, bbox_inches="tight"); plt.close(fig); print("fig v2_potential_map")
json.dump({k: round(e, 2) for k, e in [(s[0].replace("\n", " "), s[1]) for s in sc]} | {"per_km_kW": round(per_km / 1000, 2), "pod_S_1.2": round(float(P(.32, 1.2)), 1), "pod_L_2.0": round(float(P(.6, 2.0)), 1)},
          open(f"{OUT}/v2_numbers.json", "w"), ensure_ascii=False, indent=1)
