"""English versions of the charts used in the videos -> figures/out/*_en.png (same data as make_figures.py / make_v2_figures.py)."""
import os, re, json, asyncio, pathlib, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out")
INK, INK2, MUT, WATER, DEEP, VOLT = "#0B1B2B", "#3C5269", "#7A8CA0", "#0EA5E9", "#0B5C84", "#EAB308"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#E4EAF1", "axes.edgecolor": "#B8C4D0", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
tag = lambda ax, k, c: ax.text(1, 1.02, f"[{k}]", transform=ax.transAxes, ha="right", fontsize=8, color=c, fontweight="bold")
def save(fig, n): fig.savefig(f"{OUT}/{n}.png", facecolor="white"); plt.close(fig); print("fig", n)

# c01 national generation mix [paper]
fig, ax = plt.subplots(figsize=(6.4, 2.6)); left = 0
for n, v, c in (("Coal power", 60.53, "#475569"), ("Other fossil", 91.58 - 60.53, "#94A3B8"), ("Renewable", 108 - 91.58, WATER)):
    ax.barh(0, v, left=left, color=c, height=.5); ax.text(left + v / 2, 0, f"{n}\n{v:.2f} GW ({v / 108 * 100:.0f}%)", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold"); left += v
ax.set_xlim(0, 108); ax.set_yticks([]); ax.grid(False); ax.set_xlabel("Installed capacity (GW), total 108 GW, April 2026")
ax.set_title("Indonesia's national generation capacity mix", loc="left"); tag(ax, "paper", "#10B981"); save(fig, "c01_bauran_pembangkit_en")

# c02 hydro potential vs utilization [paper]
fig, ax = plt.subplots(figsize=(6.4, 2.8)); vals = [75091, 19385, 5976.03]
b = ax.bar(["Large hydro potential", "Mini & micro-hydro potential", "Utilized (2019)"], vals, color=[DEEP, WATER, VOLT], width=.55)
for r, v in zip(b, vals): ax.text(r.get_x() + r.get_width() / 2, v + 1500, f"{v:,.0f} MW", ha="center", fontsize=9, color=INK, fontweight="bold")
ax.set_ylabel("MW"); ax.set_ylim(0, 85000); ax.set_title("Only ±6.4% of Indonesia's hydro potential is used", loc="left"); tag(ax, "paper", "#10B981"); save(fig, "c02_potensi_air_en")

# c11 economics [paper + simulation]
lcoe = lambda cf=.8, P=205, cost=6.5e6, om=5e5, y=10: (cost + om * y) / (P / 1000 * 8760 * cf * y)
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3))
axs[0].bar(["New materials\n(estimate)", "ROEVER\n(recycled)"], [10.0, 6.5], color=["#94A3B8", WATER], width=.55)
axs[0].text(0, 10.2, "IDR 10.0 M", ha="center", fontsize=9); axs[0].text(1, 6.7, "IDR 6.5 M (−35%)", ha="center", fontsize=9, fontweight="bold")
axs[0].set_ylabel("Component cost per module (IDR million)"); axs[0].set_ylim(0, 12); axs[0].set_title("Module cost", loc="left")
cfs = np.linspace(.4, .95, 50); axs[1].plot(cfs * 100, [lcoe(c) for c in cfs], color=VOLT, lw=2.2); axs[1].scatter([80], [lcoe()], color=INK, zorder=5)
axs[1].annotate(f"CF 80% → IDR {lcoe():.0f}/kWh", (80, lcoe()), (50, 1300), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
axs[1].set_xlabel("Capacity factor (%)"); axs[1].set_ylabel("Energy cost (IDR/kWh)"); axs[1].set_title("LCOE sensitivity (10 yr)", loc="left")
tag(axs[1], "simulation", WATER); fig.tight_layout(); save(fig, "c11_ekonomi_en")

# v2 scenarios [scenario]
RHO, CP, ARRAY = 1000, .25, .8; P = lambda d, v: .5 * RHO * np.pi * d ** 2 / 4 * v ** 3 * CP
sc = [("1 S pod\ncanal 1.2 m/s", P(.32, 1.2) * 24 / 1000), ("7 S pods series\ncanal 1.2 m/s", 7 * ARRAY * P(.32, 1.2) * 24 / 1000),
      ("6 L pods parallel\nriver 2.0 m/s", 6 * P(.6, 2.0) * 24 / 1000), ("1 km of canal\n250 S pods", 250 * ARRAY * P(.32, 1.2) * 24 / 1000)]
fig, ax = plt.subplots(figsize=(6.6, 3.2)); b = ax.bar([s[0] for s in sc], [s[1] for s in sc], color=[WATER, WATER, DEEP, VOLT], width=.6)
for r, (_, e) in zip(b, sc):
    sub = f"≈ {e / 2:,.0f} homes*" if e >= 4 else f"≈ {e * 1000 / 120:,.0f} 10 W LEDs · 12 h"
    ax.text(r.get_x() + r.get_width() / 2, e * 1.12, f"{e:,.1f} kWh/day\n{sub}", ha="center", fontsize=8.5, color=INK)
ax.set_yscale("log"); ax.set_ylim(.3, 600); ax.set_ylabel("Energy (kWh/day, log scale)"); ax.set_title("ROEVER v2 daily energy scenarios", loc="left"); tag(ax, "scenario", WATER)
ax.text(0, -.32, "*assumes 2 kWh/home/day · series: array factor 0.8 · pod spacing 4 m", transform=ax.transAxes, fontsize=7.5, color=MUT); save(fig, "v2_scenarios_en")

# d2 architecture diagram -> English via translation map
from playwright.async_api import async_playwright
m = json.load(open(os.path.join(D, "..", "video", "i18n", "map_en.json"), encoding="utf-8"))
src = open(os.path.join(D, "diagrams.html"), encoding="utf-8").read()
a, b2 = src.index('<div class="fig" id="d2"'), src.index("<!-- D3")
blk = src[a:b2]
for k in sorted(m, key=len, reverse=True): blk = blk.replace(">" + k + "<", ">" + m[k] + "<").replace("> " + k + "<", "> " + m[k] + "<")
blk = blk.replace("Arsitektur sistem AIoT ROEVER (4 lapisan)", m.get("Arsitektur sistem AIoT ROEVER (4 lapisan)", "ROEVER AIoT system architecture (4 layers)"))
html_en = src[:src.index("<!-- D1")] + blk + "</body></html>"
pth = os.path.join(D, "_d2_en.html"); open(pth, "w", encoding="utf-8").write(html_en)
async def shot():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=["--allow-file-access-from-files"]); pg = await br.new_page(device_scale_factor=2, viewport={"width": 1900, "height": 900})
        await pg.goto(pathlib.Path(pth).as_uri()); await pg.wait_for_timeout(2000); await pg.locator("#d2").screenshot(path=f"{OUT}/d2_en.png"); await br.close()
asyncio.run(shot()); print("fig d2_en")
left_id = [t for t in re.findall(r">([^<>]+)<", blk) if re.search(r"\b(dan|yang|untuk|lapisan|saat|dari)\b", t)]
print("possible untranslated in d2:", left_id[:5])
