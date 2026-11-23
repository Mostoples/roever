"""Rekam urutan frame web app ROEVER sebagai footage video (JPG).
python tools/capture_app.py -> video/footage/<clip>/f_0000.jpg"""
import asyncio, pathlib, shutil
from playwright.async_api import async_playwright
import os
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "video" / os.environ.get("ROEVER_FOOTAGE", "footage")
SCHEME = os.environ.get("ROEVER_SCHEME", "dark")
W, H = 1600, 1000

import sys
ONLY = set(sys.argv[1:])
async def seq(pg, name, n, step=None, wait=60):
    if ONLY and name not in ONLY: return
    d = OUT / name; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for i in range(n):
        if step: await step(i)
        await pg.wait_for_timeout(wait)
        await pg.screenshot(path=str(d / f"f_{i:04d}.jpg"), type="jpeg", quality=82)
    print(name, n)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"])
        ctx = await b.new_context(viewport={"width": W, "height": H}, color_scheme=SCHEME)
        await ctx.add_init_script("try{sessionStorage.setItem('roever.intro','1')}catch(e){}")
        pg = await ctx.new_page()
        u = lambda f: (R / "web" / f).as_uri()
        # landing: hero lalu scroll halus
        await pg.goto(u("index.html")); await pg.wait_for_timeout(3000)
        await seq(pg, "landing_hero", 60)
        total = await pg.evaluate("document.body.scrollHeight - innerHeight")
        async def scroll(i): await pg.evaluate(f"scrollTo(0,{int(total * 0.62 * (i / 159) ** 1.1)})")
        await seq(pg, "landing_scroll", 160, scroll, 40)
        # login: isi akun demo
        await pg.goto(u("login.html")); await pg.wait_for_timeout(1500)
        async def login(i):
            if i == 20: await pg.fill("#le", "operator@roever.id")
            if i == 30: await pg.fill("#lp", "operator2026")
        await seq(pg, "login", 45, login)
        await pg.click("[data-demo='0']"); await pg.wait_for_timeout(3500)
        await pg.wait_for_function("window.APP", timeout=120000); await pg.evaluate("APP.setSpeed(5)")
        await seq(pg, "app_overview", 90, None, 90)
        await pg.evaluate("location.hash='#module'"); await pg.wait_for_timeout(2500)
        async def fault(i):
            if i == 25: await pg.evaluate("APP.inject(0,'clog')")
            if i == 85: await pg.evaluate("APP.inject(0,'surge')")
            if i == 30: await pg.evaluate("document.getElementById('explode').value=.6;document.getElementById('explode').dispatchEvent(new Event('input'))")
        await seq(pg, "app_module", 150, fault, 90)
        await pg.evaluate("location.hash='#ai'"); await pg.wait_for_timeout(1200)
        await seq(pg, "app_ai", 50, None, 90)
        await pg.evaluate("APP.mods.forEach(m=>m.clear());location.hash='#lora'"); await pg.wait_for_timeout(1200)
        async def lora(i):
            if i == 15: await pg.click("[data-l='2']")
            if i == 75: await pg.click("[data-l='2']")
        await seq(pg, "app_lora", 100, lora, 70)
        await pg.evaluate("location.hash='#maint'"); await pg.wait_for_timeout(1000)
        async def maint(i):
            if i == 15: await pg.click("[data-mt='1']")
        await seq(pg, "app_maint", 60, maint, 80)
        await pg.evaluate("location.hash='#plan'"); await pg.wait_for_timeout(1000)
        async def plan(i):
            if i % 6 == 0 and i: await pg.evaluate(f"document.getElementById('pHouse').value={20 + i // 2};document.getElementById('pHouse').dispatchEvent(new Event('input'))")
        await seq(pg, "app_plan", 60, plan, 60)
        await pg.evaluate("Auth.logout()"); await pg.wait_for_timeout(1000); await pg.click("[data-demo='2']"); await pg.wait_for_function("window.APP", timeout=120000); await pg.wait_for_timeout(1500)
        await seq(pg, "app_warga", 50, None, 90)
        await b.close()
asyncio.run(main())
