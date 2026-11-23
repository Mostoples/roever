"""Pasang aset 3D Blender (renders/icons) ke web: konversi WebP, ikon di kartu/menu, tilt 3D, objek paralaks hero.
Idempoten: aman dijalankan ulang. python tools/apply_3d_web.py"""
import os, re, glob, subprocess, shutil
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda *p: os.path.join(R, *p)
SRC, DST = F("renders", "icons"), F("web", "assets", "img", "icons"); os.makedirs(F(DST, "anim"), exist_ok=True)
FF = shutil.which("ffmpeg") or (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]
for f in glob.glob(F(SRC, "*.png")):
    im = Image.open(f); im.thumbnail((256, 256)); im.save(F(DST, os.path.basename(f)[:-4] + ".webp"), quality=88, method=6)
for d in glob.glob(F(SRC, "anim", "*")):
    n = os.path.basename(d); fr = sorted(glob.glob(F(d, "f_*.png")))
    if len(fr) < 48: continue
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", "24", "-start_number", "1", "-i", F(d, "f_%04d.png"), "-loop", "0", "-c:v", "libwebp_anim",
                    "-lossless", "0", "-q:v", "78", "-pix_fmt", "yuva420p", F(DST, "anim", n + ".webp")], check=True)
anim = {os.path.basename(p)[:-5] for p in glob.glob(F(DST, "anim", "*.webp"))}
ic = lambda n, cls="ico3d", alt="": f'<img class="{cls}" src="assets/img/icons/{"anim/" if n in anim and "ico3d" in cls else ""}{n}.webp" alt="{alt}" loading="lazy" aria-hidden="true">'

# ---------------- index.html ----------------
p = F("web", "index.html"); s = open(p, encoding="utf-8").read()
s = re.sub(r'<img class="ico3d[^"]*"[^>]*>', "", s)                         # bersihkan pemasangan sebelumnya
_nodes = iter(("sensor", "chip", "antenna", "gateway", "dashboard"))
s = re.sub(r'<span class="ico">[^<]*</span>', lambda mm: f'<span class="ico">{ic(next(_nodes, "sensor"))}</span>', s)
cards = [m.start() for m in re.finditer(r'<article class="card glass electric reveal">', s)]
for pos, n in reversed(list(zip(cards[:3], ("fossil", "drop", "wrench")))):
    tag = '<article class="card glass electric reveal">'; s = s[:pos + len(tag)] + ic(n, "ico3d corner") + s[pos + len(tag):]
res = [m.start() for m in re.finditer(r'<div class="res glass electric reveal">', s)]
for pos, n in reversed(list(zip(res, ("bolt", "gauge", "shield", "antenna", "dashboard", "thermo", "wrench", "users")))):
    tag = '<div class="res glass electric reveal">'; s = s[:pos + len(tag)] + ic(n, "ico3d corner sm") + s[pos + len(tag):]
eco = [m.start() for m in re.finditer(r'<div class="eco glass reveal">', s)]
for pos, n in reversed(list(zip(eco, ("coin", "chart", "bolt", "house")))):
    tag = '<div class="eco glass reveal">'; s = s[:pos + len(tag)] + ic(n, "ico3d corner sm") + s[pos + len(tag):]
s = s.replace('<div class="sdg reveal"><span>', '<div class="sdg reveal">' + ic("leaf", "ico3d inline") + '<span>', 1) if 'ico3d inline' not in s else s
# objek melayang paralaks di hero
s = re.sub(r'\s*<div class="float3d".*?</div><!--/float3d-->', "", s, flags=re.S)
floats = ''.join(f'<img class="f3d" data-depth="{d}" style="left:{x}%;top:{y}%;width:{w}px" src="assets/img/icons/anim/{n}.webp" alt="" aria-hidden="true">'
                 for n, x, y, w, d in (("drop", 47, 14, 74, .6), ("bolt", 90, 62, 64, 1.0), ("chip", 52, 74, 58, .4), ("drop", 93, 16, 44, 1.3), ("antenna", 40, 6, 50, .5)) if n in anim)
s = s.replace('<header class="hero">', f'<header class="hero">\n  <div class="float3d" aria-hidden="true">{floats}</div><!--/float3d-->', 1)
open(p, "w", encoding="utf-8").write(s)

# ---------------- app.html (menu) & login (akun demo) ----------------
p = F("web", "app.html"); s = open(p, encoding="utf-8").read()
for sym, n in (("◉", "dashboard"), ("⟁", "pod"), ("◈", "chip"), ("⌁", "antenna"), ("⚙", "gear"), ("◭", "pin"), ("☰", "chart"), ("⛭", "sliders")):
    s = s.replace(f"<span>{sym}</span>", f'<span><img class="nav3d" src="assets/img/icons/{n}.webp" alt=""></span>')
open(p, "w", encoding="utf-8").write(s)
p = F("web", "login.html"); s = open(p, encoding="utf-8").read()
for i, n in enumerate(("shield", "gear", "house")):
    s = re.sub(rf'<button data-demo="{i}">(<img[^>]*>)?', f'<button data-demo="{i}"><img class="demo3d" src="assets/img/icons/{n}.webp" alt="">', s, 1)
open(p, "w", encoding="utf-8").write(s)

# ---------------- CSS ----------------
CSS = """
/* ---- aset 3D Blender ---- */
.ico3d{display:block;width:84px;height:84px;object-fit:contain;filter:drop-shadow(0 14px 18px var(--shadow));animation:float3d 5s ease-in-out infinite;transform-style:preserve-3d}
.ico3d.corner{position:absolute;right:10px;top:-38px;width:118px;height:118px;pointer-events:none}
.ico3d.corner.sm{width:92px;height:92px;top:-30px;right:6px}
.ico3d.inline{display:inline-block;width:44px;height:44px;vertical-align:middle;animation:none}
.node .ico .ico3d{width:118px;height:118px;margin:-44px 0 -10px -14px}
@keyframes float3d{50%{transform:translateY(-8px) rotate(-2deg)}}
.card,.res,.eco{position:relative;overflow:visible}
.tilt{transform-style:preserve-3d;transition:transform .35s var(--ease),box-shadow .35s var(--ease);will-change:transform}
.tilt::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;transition:opacity .3s;
  background:radial-gradient(420px circle at var(--gx,50%) var(--gy,50%),rgba(255,255,255,.18),transparent 45%)}
.tilt:hover::before{opacity:1}
.tilt:hover{box-shadow:0 30px 60px var(--shadow)}
.tilt .ico3d.corner{transform:translateZ(60px)}
.float3d{position:absolute;inset:0;pointer-events:none;z-index:-1;overflow:hidden}
.float3d .f3d{position:absolute;filter:drop-shadow(0 16px 20px var(--shadow)) blur(.2px);opacity:.92;transition:transform .2s linear}
.twin canvas{-webkit-mask-image:radial-gradient(ellipse 72% 70% at 50% 50%,#000 58%,transparent 100%);mask-image:radial-gradient(ellipse 72% 70% at 50% 50%,#000 58%,transparent 100%)}
@media (max-width:980px){.float3d{display:none}.ico3d.corner{width:64px;height:64px;top:-18px}}
@media (prefers-reduced-motion:reduce){.ico3d{animation:none}}
"""
for css in ("landing.css",):
    c = open(F("web", "css", css), encoding="utf-8").read()
    c = re.sub(r"\n/\* ---- aset 3D Blender ---- \*/.*?(?=\n/\* ----|\Z)", "", c, flags=re.S) + CSS
    open(F("web", "css", css), "w", encoding="utf-8").write(c)
APPCSS = """
/* ---- aset 3D Blender ---- */
#nav a span .nav3d{width:30px;height:30px;object-fit:contain;filter:drop-shadow(0 4px 6px var(--shadow));transition:transform .3s var(--ease)}
#nav a span{width:30px}
#nav a:hover .nav3d,#nav a.on .nav3d{transform:translateY(-2px) scale(1.12) rotate(-6deg)}
.kpi,.mcard,.gauge{transform-style:preserve-3d}
"""
c = open(F("web", "css", "app.css"), encoding="utf-8").read()
c = re.sub(r"\n/\* ---- aset 3D Blender ---- \*/.*?(?=\n/\* ----|\Z)", "", c, flags=re.S) + APPCSS
open(F("web", "css", "app.css"), "w", encoding="utf-8").write(c)
p = F("web", "login.html"); s = open(p, encoding="utf-8").read()
if ".demo3d" not in s:
    s = s.replace("</style>", "  .demo3d{display:block;width:46px;height:46px;margin:0 auto 4px;object-fit:contain;filter:drop-shadow(0 6px 8px var(--shadow));transition:transform .3s var(--ease)}\n  .demo button:hover .demo3d{transform:translateY(-3px) rotate(-6deg) scale(1.08)}\n</style>", 1)
open(p, "w", encoding="utf-8").write(s)
print("3D assets applied | anim:", sorted(anim))
