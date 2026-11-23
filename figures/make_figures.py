"""Grafik paper ROEVER (matplotlib). Model = sama dengan web/js/sim.js.
python figures/make_figures.py  -> figures/out/*.png (300 dpi)
Label sumber di setiap grafik:  [paper] = angka hasil uji di paper, [simulasi] = model digital twin,
[ilustrasi] = data contoh untuk prosedur (ganti dengan data ukur tim)."""
import os, math, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
INK, INK2, MUTED = "#0B1B2B", "#3C5269", "#7A8CA0"
WATER, WATER2, DEEP, VOLT, OK, WARN, BAD = "#0EA5E9", "#22D3EE", "#0B5C84", "#EAB308", "#10B981", "#F97316", "#E11D48"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": "#B8C4D0", "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#E4EAF1", "grid.linewidth": .8, "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlecolor": INK,
    "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight"})

# ---- model (identik dengan sim.js) ----
RHO, G = 1000, 9.81
Pmax, Hd, Qd, ETA = 205, 5.0, 8.0, .523
# kurva asimetris: turun tajam di atas titik desain (overload), landai di bawahnya
sw = lambda x, d, lo, hi: np.where(x > d, hi, lo)
eta = lambda Q, H: ETA * np.exp(-((Q - Qd) / sw(Q, Qd, 6.5, 2.2)) ** 2 - ((H - Hd) / sw(H, Hd, 3.2, 1.2)) ** 2)
phyd = lambda Q, H: RHO * G * (Q / 1000) * H
pel = lambda Q, H: phyd(Q, H) * eta(Q, H)
def lcoe(P=Pmax, cost=6.5e6, om=5e5, cf=.8, years=10): return (cost + om * years) / (P / 1000 * 8760 * cf * years)

def tag(ax, kind):
    col = {"paper": OK, "simulasi": WATER, "ilustrasi": WARN}[kind]
    ax.text(1, 1.02, f"[{kind}]", transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=col, fontweight="bold")
def save(fig, name): fig.savefig(f"{OUT}/{name}.png", facecolor="white"); plt.close(fig); print("fig", name)

# 1. bauran pembangkit nasional  [paper]
fig, ax = plt.subplots(figsize=(6.4, 2.6))
parts = [("PLTU batubara", 60.53, "#475569"), ("Fosil lain", 91.58 - 60.53, "#94A3B8"), ("Terbarukan", 108 - 91.58, WATER)]
left = 0
for n, v, c in parts:
    ax.barh(0, v, left=left, color=c, height=.5); ax.text(left + v / 2, 0, f"{n}\n{v:.2f} GW ({v / 108 * 100:.0f}%)".replace(".", ","), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold"); left += v
ax.set_xlim(0, 108); ax.set_yticks([]); ax.set_xlabel("Kapasitas terpasang (GW), total 108 GW, April 2026"); ax.grid(False)
ax.set_title("Bauran kapasitas pembangkit listrik nasional", loc="left"); tag(ax, "paper"); save(fig, "c01_bauran_pembangkit")

# 2. potensi vs pemanfaatan air  [paper]
fig, ax = plt.subplots(figsize=(6.4, 2.8))
cats = ["Potensi PLTA", "Potensi PLTM & PLTMH", "Sudah dimanfaatkan (2019)"]; vals = [75091, 19385, 5976.03]
b = ax.bar(cats, vals, color=[DEEP, WATER, VOLT], width=.55)
for r, v in zip(b, vals): ax.text(r.get_x() + r.get_width() / 2, v + 1500, f"{v:,.0f} MW".replace(",", "."), ha="center", fontsize=9, color=INK, fontweight="bold")
ax.set_ylabel("MW"); ax.set_ylim(0, 85000); ax.set_title("Potensi energi air Indonesia baru dimanfaatkan ±6,4%", loc="left"); tag(ax, "paper")
save(fig, "c02_potensi_air")

# 3. peta kinerja P(Q,H) + titik uji  [simulasi + paper]
Q = np.linspace(2, 12, 200); H = np.linspace(2, 8, 200); QQ, HH = np.meshgrid(Q, H)
fig, ax = plt.subplots(figsize=(6.4, 4.2))
cf = ax.contourf(QQ, HH, pel(QQ, HH), levels=16, cmap="GnBu"); cb = fig.colorbar(cf, ax=ax); cb.set_label("Daya listrik P (W)")
cs = ax.contour(QQ, HH, eta(QQ, HH) * 100, levels=[30, 40, 45, 50], colors=INK, linewidths=.8)
ax.clabel(cs, fmt=lambda v: f"η {v:.0f}%", fontsize=8)
ax.plot(8, 5, marker="*", ms=16, color=VOLT, mec=INK); ax.annotate("Titik uji: 205 W, η 52,3%\n(H 5,0 m, Q 8 L/s)", (8, 5), (8.6, 6.6), fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="->", color=INK))
ax.add_patch(plt.Rectangle((2, 3), 8, 3, fill=False, ls="--", ec=BAD, lw=1.2)); ax.text(2.1, 3.1, "rentang rig uji (H 3–6 m, Q ≤ 10 L/s)", color=BAD, fontsize=8)
ax.set_xlabel("Debit Q (L/s)"); ax.set_ylabel("Head bersih H (m)"); ax.grid(False)
ax.set_title("Peta kinerja modul ROEVER: P = ρ·g·Q·H·η(Q,H)", loc="left"); tag(ax, "simulasi"); save(fig, "c03_peta_kinerja")

# 4. kurva P & η vs Q pada H=5  [simulasi]
fig, ax = plt.subplots(figsize=(6.4, 3.4)); Q = np.linspace(2, 12, 100)
ax.plot(Q, phyd(Q, 5), color=MUTED, ls="--", label="Daya hidraulik ρgQH"); ax.plot(Q, pel(Q, 5), color=WATER, lw=2.4, label="Daya listrik P")
ax.scatter([8], [205], s=60, color=VOLT, edgecolor=INK, zorder=5, label="Hasil uji 205 W [paper]"); ax.scatter([8], [392], s=40, color="white", edgecolor=INK, zorder=5)
ax.text(8.2, 380, "392 W", fontsize=8.5); ax.set_xlabel("Debit Q (L/s), H = 5,0 m"); ax.set_ylabel("Daya (W)")
a2 = ax.twinx(); a2.plot(Q, eta(Q, 5) * 100, color=VOLT, lw=2); a2.set_ylabel("Efisiensi η (%)", color="#A16207"); a2.set_ylim(0, 70); a2.grid(False); a2.spines["right"].set_visible(True)
ax.legend(loc="upper left", fontsize=8.5); ax.set_title("Daya dan efisiensi terhadap debit", loc="left"); tag(ax, "simulasi"); save(fig, "c04_kurva_daya_efisiensi")

# 5. kestabilan V & f pada beban 25–100%  [simulasi, batas = paper]
rng = np.random.default_rng(7); loads = [25, 50, 75, 100]
fig, axs = plt.subplots(1, 2, figsize=(6.6, 3))
for i, L in enumerate(loads):
    rpm = 1525 * (1 - .02 * L / 100) + rng.normal(0, 5, 600); V = 220 * rpm / 1500 * (1 - .008 * L / 100) + rng.normal(0, 1.2, 600); f = rpm * 4 / 120
    axs[0].boxplot(V, positions=[i], widths=.5, showfliers=False, patch_artist=True, boxprops=dict(facecolor="#CFF3FB", color=DEEP), medianprops=dict(color=INK))
    axs[1].boxplot(f, positions=[i], widths=.5, showfliers=False, patch_artist=True, boxprops=dict(facecolor="#FEF3C7", color="#A16207"), medianprops=dict(color=INK))
for a, lo, hi, u in ((axs[0], 209, 231, "Tegangan (V)"), (axs[1], 49, 51, "Frekuensi (Hz)")):
    a.axhspan(lo, hi, color=OK, alpha=.08); a.axhline(lo, color=OK, ls="--", lw=1); a.axhline(hi, color=OK, ls="--", lw=1)
    a.set_xticks(range(4), [f"{l}%" for l in loads]); a.set_xlabel("Beban"); a.set_ylabel(u)
axs[0].set_ylim(200, 240); axs[1].set_ylim(48, 52); axs[0].set_title("Tegangan keluaran", loc="left"); axs[1].set_title("Frekuensi", loc="left")
tag(axs[1], "simulasi"); fig.tight_layout(); save(fig, "c05_kestabilan_vf")

# 6. kenaikan suhu generator  [simulasi, maks = paper]
t = np.arange(0, 3600, 10); T = 30 + 27 * (1 - np.exp(-t / 520))
fig, ax = plt.subplots(figsize=(6.4, 2.8)); ax.plot(t / 60, T, color=WARN, lw=2.2)
ax.axhline(57, color=BAD, ls="--", lw=1); ax.text(1, 57.6, "57 °C: suhu maks terukur pada beban penuh [paper]", fontsize=8.5, color=BAD)
ax.set_xlabel("Waktu operasi beban penuh (menit)"); ax.set_ylabel("Suhu generator (°C)"); ax.set_ylim(25, 62)
ax.set_title("Model termal orde-1 generator (τ ≈ 8,7 menit)", loc="left"); tag(ax, "simulasi"); save(fig, "c06_suhu_generator")

# 7. confusion matrix  [paper]
fig, ax = plt.subplots(figsize=(4.2, 3.6)); M = np.array([[38, 2], [2, 38]])
ax.imshow(M, cmap="Blues", vmin=0, vmax=45); ax.grid(False)
for i in range(2):
    for j in range(2): ax.text(j, i, M[i, j], ha="center", va="center", fontsize=22, fontweight="bold", color="white" if M[i, j] > 20 else INK)
ax.set_xticks([0, 1], ["Normal", "Gangguan"]); ax.set_yticks([0, 1], ["Normal", "Gangguan"]); ax.set_xlabel("Prediksi Edge AI"); ax.set_ylabel("Kondisi aktual")
ax.set_title("Matriks konfusi: akurasi 95,0% (n = 80)", loc="left"); tag(ax, "paper"); save(fig, "c07_confusion_matrix")

# 8. contoh deteksi gangguan (time series)  [simulasi]
t = np.arange(0, 90); rng = np.random.default_rng(3)
vib = .22 + .05 * np.abs(rng.normal(size=90)); vib[40:] += .9 + .3 * rng.random(50)
V = 218 + rng.normal(0, 1.2, 90); V[40:] = 203 + rng.normal(0, 1.2, 50)
p_clog = 1 / (1 + np.exp(-(np.convolve(vib, np.ones(10) / 10, "same") - .6) * 9 + 2)); p_clog[:38] = np.clip(p_clog[:38], 0, .05)
fig, axs = plt.subplots(3, 1, figsize=(6.4, 4.6), sharex=True)
axs[0].plot(t, vib, color="#7C3AED"); axs[0].set_ylabel("Getaran (g)")
axs[1].plot(t, V, color=WATER); axs[1].axhline(209, color=OK, ls="--", lw=1); axs[1].set_ylabel("V")
axs[2].fill_between(t, p_clog, color=WARN, alpha=.4); axs[2].plot(t, p_clog, color=WARN); axs[2].set_ylabel("P(sumbatan)"); axs[2].set_ylim(0, 1.05)
for a in axs: a.axvline(40, color=BAD, lw=1, ls=":")
axs[0].text(41, axs[0].get_ylim()[1] * .85, "sumbatan disuntikkan", color=BAD, fontsize=8); axs[2].text(44, .5, "terdeteksi ±3 s\n(jendela 10 s)", fontsize=8, color=INK)
axs[2].set_xlabel("Waktu (s)"); axs[0].set_title("Respons Edge AI terhadap sumbatan sampah", loc="left"); tag(axs[0], "simulasi"); fig.tight_layout(); save(fig, "c08_deteksi_gangguan")

# 9. anggaran tautan LoRa  [simulasi; hasil uji = paper]
d = np.linspace(.1, 4, 200); fspl = 20 * np.log10(d) + 20 * np.log10(922) + 32.44; extra = 18 * np.log10(np.maximum(d, .1) / .1)
rssi = 14 + 3 + 3 - fspl - extra
fig, ax = plt.subplots(figsize=(6.4, 3)); ax.plot(d, rssi, color=WATER, lw=2.2, label="RSSI estimasi (Tx 14 dBm, antena 3 dBi)")
for sf, s in ((7, -123), (9, -129), (12, -137)): ax.axhline(s, ls="--", lw=1, color=MUTED); ax.text(3.92, s + 1, f"sensitivitas SF{sf}: {s} dBm", ha="right", fontsize=7.5, color=MUTED)
ax.axvspan(.5, 3, color=OK, alpha=.07); ax.text(.55, -82, "rentang uji 0,5–3 km:\nPDR 98,2%, latensi 1,4 s [paper]", fontsize=8.5, color="#047857")
ax.set_xlabel("Jarak (km)"); ax.set_ylabel("dBm"); ax.legend(loc="upper right", fontsize=8); ax.set_title("Anggaran tautan LoRa 922 MHz (model log-distance)", loc="left")
tag(ax, "simulasi"); save(fig, "c09_lora_link_budget")

# 10. TAM  [paper]
fig, ax = plt.subplots(figsize=(6.4, 2.4)); lab = ["Persepsi kegunaan", "Rata-rata keseluruhan", "Persepsi kemudahan"]; v = [88.0, 84.6, 80.4]
b = ax.barh(lab, v, color=[WATER, DEEP, VOLT], height=.55); ax.set_xlim(0, 100)
for r, x in zip(b, v): ax.text(x + 1, r.get_y() + r.get_height() / 2, f"{x:.1f}%".replace(".", ","), va="center", fontweight="bold", color=INK)
ax.set_xlabel("Skor (%) · 25 responden, Likert 5 poin"); ax.set_title("Penerimaan pengguna (TAM)", loc="left"); tag(ax, "paper"); save(fig, "c10_tam")

# 11. ekonomi: biaya & sensitivitas LCOE  [paper + simulasi]
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3))
axs[0].bar(["Material baru\n(estimasi)", "ROEVER\n(daur ulang)"], [6.5 / .65, 6.5], color=["#94A3B8", WATER], width=.55)
axs[0].text(0, 10.2, "Rp10,0 jt", ha="center", fontsize=9); axs[0].text(1, 6.7, "Rp6,5 jt (−35%)", ha="center", fontsize=9, fontweight="bold")
axs[0].set_ylabel("Biaya komponen per modul (juta Rp)"); axs[0].set_ylim(0, 12); axs[0].set_title("Biaya modul", loc="left")
cfs = np.linspace(.4, .95, 50); axs[1].plot(cfs * 100, [lcoe(cf=c) for c in cfs], color=VOLT, lw=2.2)
axs[1].scatter([80], [lcoe()], color=INK, zorder=5); axs[1].annotate(f"CF 80% → Rp{lcoe():.0f}/kWh", (80, lcoe()), (52, 1300), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
axs[1].set_xlabel("Faktor kapasitas (%)"); axs[1].set_ylabel("Biaya energi (Rp/kWh)"); axs[1].set_title("Sensitivitas LCOE (10 th)", loc="left")
tag(axs[1], "simulasi"); fig.tight_layout(); save(fig, "c11_ekonomi")

# 12. skalabilitas modular  [simulasi dari titik uji]
n = np.arange(1, 9); fig, ax = plt.subplots(figsize=(6.4, 2.9))
ax.bar(n, n * 205, color=WATER, width=.6, label="Daya total (W)"); a2 = ax.twinx(); a2.plot(n, n * 4.9, color=VOLT, marker="o", lw=2, label="Energi (kWh/hari)")
a2.grid(False); a2.spines["right"].set_visible(True); a2.set_ylabel("kWh/hari", color="#A16207")
for x in n: ax.text(x, x * 205 + 20, f"{x * 20}", ha="center", fontsize=7.5, color=INK2)
ax.text(.6, 1700, "angka di atas batang = lampu LED 10 W × 12 jam", fontsize=8, color=INK2)
ax.set_xlabel("Jumlah modul paralel (Q = 8 L/s per modul)"); ax.set_ylabel("W"); ax.set_ylim(0, 1900)
ax.set_title("Skalabilitas kapasitas dengan modul paralel", loc="left"); tag(ax, "simulasi"); save(fig, "c12_skalabilitas")

# 13. kalibrasi sensor  [ilustrasi]
rng = np.random.default_rng(11); fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.7))
for a, (name, unit, ref, gain, off, sd) in zip(axs, [("Debit (sensor aliran)", "L/s", np.array([2, 4, 6, 8, 10]), .97, .12, .06),
        ("Tegangan (PZEM-004T)", "V", np.array([180, 200, 210, 220, 230, 240]), 1.004, -.6, .4), ("Suhu (DS18B20)", "°C", np.array([25, 35, 45, 55, 65]), 1.0, .35, .08)]):
    meas = ref * gain + off + rng.normal(0, sd, len(ref)); k, c = np.polyfit(meas, ref, 1); r2 = np.corrcoef(meas, ref)[0, 1] ** 2
    a.scatter(ref, meas, color=WATER, edgecolor=INK, zorder=3, s=28); a.plot(ref, ref, color=MUTED, ls="--", lw=1)
    a.set_title(name, fontsize=9, loc="left"); a.set_xlabel(f"Alat acuan ({unit})", fontsize=8.5); a.set_ylabel(f"Sensor ({unit})", fontsize=8.5)
    a.text(.04, .8, f"koreksi: y = {k:.3f}x {c:+.2f}\nR² = {r2:.4f}", transform=a.transAxes, fontsize=7.2, color=INK)
tag(axs[2], "ilustrasi"); fig.suptitle("Kalibrasi titik ganda terhadap alat ukur acuan (format lembar kalibrasi)", x=.01, ha="left", fontsize=10.5, fontweight="bold", color=INK)
fig.tight_layout(); save(fig, "c13_kalibrasi_sensor")

# 14. perencanaan musiman  [simulasi]
months = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
Qm = 22 + (45 - 22) * (.5 + .5 * np.cos((np.arange(12) - .5) / 12 * 2 * np.pi)); Hn = 6 * .85
nmod = 2; sup = [min(nmod, int(q * .7 // 8)) * pel(8, Hn) * 24 / 1000 for q in Qm]; dem = 20 * (3 * 10 * 12 + 60) / 1000
fig, ax = plt.subplots(figsize=(6.4, 2.8)); ax.bar(months, sup, color=[WATER if s >= dem else WARN for s in sup], width=.6, label="Pasokan 2 modul")
ax.axhline(dem, color=INK, ls="--", lw=1.2, label=f"Kebutuhan 20 rumah ({dem:.1f} kWh/hari)"); a2 = ax.twinx(); a2.plot(months, Qm, color=DEEP, marker=".", lw=1.4); a2.set_ylabel("Debit sungai (L/s)", color=DEEP); a2.grid(False); a2.spines["right"].set_visible(True)
ax.set_ylabel("kWh/hari"); ax.set_ylim(0, 13); ax.legend(loc="upper center", fontsize=8, ncol=2); ax.set_title("Contoh perencanaan lokasi: pasokan vs kebutuhan per bulan", loc="left"); tag(ax, "simulasi")
save(fig, "c14_perencanaan_musiman")
