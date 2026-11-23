"""Sisipkan bagian ROEVER v2 ke web/index.html (+CSS, +JS kalkulator, +nav). Idempoten.
Juga mengonversi render v2 ke WebP di web/assets/img/v2/."""
import os, glob, re
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda *p: os.path.join(R, *p)
os.makedirs(F("web", "assets", "img", "v2"), exist_ok=True)
for src in glob.glob(F("renders", "v2", "*.png")) + [F("figures", "out", "v2_potential_map.png")]:
    im = Image.open(src); im.thumbnail((1920, 1920)); im.save(F("web", "assets", "img", "v2", os.path.basename(src)[:-4] + ".webp"), quality=85, method=5)
idx = F("web", "index.html"); s = open(idx, encoding="utf-8").read()
sec = open(F("web", "v2-section.html"), encoding="utf-8").read()
s = re.sub(r"<!-- ROEVER v2 START -->.*?<!-- ROEVER v2 END -->\n", "", s, flags=re.S)
s = s.replace("<!-- 05 HASIL -->", "<!-- ROEVER v2 START -->\n" + sec + "<!-- ROEVER v2 END -->\n<!-- 05 HASIL -->", 1)
if 'href="#v2"' not in s: s = s.replace('<a href="#hasil">Hasil Uji</a>', '<a href="#v2">Konsep v2</a><a href="#hasil">Hasil Uji</a>', 1)
if "js/v2.js" not in s: s = s.replace('<script src="js/landing.js"></script>', '<script src="js/landing.js"></script>\n<script src="js/v2.js"></script>', 1)
open(idx, "w", encoding="utf-8").write(s)
css = F("web", "css", "landing.css"); c = open(css, encoding="utf-8").read()
if ".v2-duo" not in c:
    c += """
/* ---- ROEVER v2 ---- */
.v2-duo{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.v2-duo figure,.v2-scenes figure,.v2-wide,.v2-map{margin:0;border-radius:var(--r-lg);overflow:hidden;position:relative}
.v2-duo figure{padding:18px}
.v2-duo img{width:100%;aspect-ratio:4/3;object-fit:contain;filter:drop-shadow(0 18px 30px rgba(0,0,0,.5))}
.v2-duo b{display:block;font:600 22px var(--f-display);margin:6px 0}
.v2-duo span{font-size:14px;color:var(--ink-2);line-height:1.55}
.v2-wide{margin:18px 0;border:1px solid var(--line);background:radial-gradient(circle at 50% 40%,#12304b,#06111f)}
.v2-wide img{width:100%;max-height:520px;object-fit:contain}
.v2-wide figcaption,.v2-map figcaption{position:absolute;left:14px;bottom:14px;right:14px;max-width:760px;font-size:14px;padding:10px 14px;border-radius:12px;background:rgba(3,8,16,.75);backdrop-filter:blur(8px)}
.v2-scenes{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-bottom:18px}
.v2-scenes figure{border:1px solid var(--line)}
.v2-scenes img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;transition:transform 1.2s var(--ease)}
.v2-scenes figure:hover img{transform:scale(1.04)}
.v2-scenes figcaption{padding:14px 16px;font-size:14px;color:var(--ink-2);line-height:1.5}
.v2-scenes figcaption b{display:block;color:var(--ink);font:600 19px var(--f-display);margin-bottom:4px}
.v2-sim{margin-bottom:18px}
.seg{display:inline-flex;border:1px solid var(--line-2);border-radius:999px;overflow:hidden;width:max-content}
.seg button{background:none;border:0;color:var(--ink-2);font:600 13px var(--f-body);padding:9px 14px;cursor:pointer}
.seg button.on{background:var(--water);color:var(--abyss)}
.pods{display:flex;flex-wrap:wrap;gap:8px;min-height:90px;align-content:flex-start;margin-bottom:22px}
.pods.paralel{flex-direction:column;flex-wrap:wrap;max-height:240px}
.bpod{width:64px;height:26px;border-radius:10px;background:var(--water-2);border:2px solid #062033;position:relative;animation:pop .4s var(--ease)}
.bpod::after{content:"";position:absolute;right:-8px;top:7px;width:6px;height:10px;border-radius:2px;background:var(--volt)}
.bpod::before{content:"";position:absolute;left:12px;top:5px;width:12px;height:12px;border-radius:50%;border:2.5px solid #7DF9FF;box-shadow:0 0 10px #22D3EE}
.v2-map{border:1px solid var(--line)}
.v2-map img{width:100%;display:block}
@media (max-width:1180px){.v2-duo{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.v2-duo,.v2-scenes{grid-template-columns:1fr}}
"""
    open(css, "w", encoding="utf-8").write(c)
print("v2 section inserted")
