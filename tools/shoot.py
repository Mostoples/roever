"""QA web: buka halaman via Playwright, kumpulkan error console, ambil screenshot.
python tools/shoot.py <out_dir> [w h]"""
import sys, os, asyncio, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1] / "web"
OUT = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 1440; H = int(sys.argv[3]) if len(sys.argv) > 3 else 900
os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(f"[{m.type}] {m.text}") if m.type == "error" or (m.type == "warning" and "WebGL" not in m.text) else None)
        pg.on("pageerror", lambda e: errs.append(f"[pageerror] {e}"))
        u = lambda f: (ROOT / f).as_uri()
        await pg.goto(u("index.html")); await pg.wait_for_timeout(3500)
        await pg.screenshot(path=f"{OUT}/01_landing_hero.png")
        for i, sel in enumerate(["#masalah", "#cara-kerja .step:nth-of-type(4)", "#aiot", "#modular", "#hasil"]):
            await pg.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'center'}})"); await pg.wait_for_timeout(1600)
            await pg.screenshot(path=f"{OUT}/0{i+2}_landing_{i}.png")
        await pg.goto(u("login.html")); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=f"{OUT}/10_login.png")
        await pg.click("[data-demo='0']"); await pg.wait_for_timeout(3500)
        await pg.screenshot(path=f"{OUT}/11_app_overview.png")
        await pg.evaluate("location.hash='#module'"); await pg.wait_for_timeout(2500)
        await pg.evaluate("APP.inject(0,'surge')"); await pg.wait_for_timeout(6000)
        await pg.screenshot(path=f"{OUT}/12_app_module.png")
        for i, v in enumerate(["ai", "lora", "maint", "plan", "history", "settings"]):
            await pg.evaluate(f"location.hash='#{v}'"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/2{i}_app_{v}.png")
        await pg.evaluate("Auth.logout()"); await pg.wait_for_timeout(1200)
        await pg.click("[data-demo='2']"); await pg.wait_for_timeout(3000)
        await pg.screenshot(path=f"{OUT}/30_app_warga.png")
        print("\n".join(errs[:40]) or "no console errors")
        await b.close()
asyncio.run(main())
