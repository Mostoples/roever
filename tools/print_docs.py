"""Cetak brosur & poster (HTML) ke PDF + PNG pratinjau."""
import asyncio, pathlib
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parents[1]
JOBS = [("docs/brochure.html", "docs/ROEVER_Brosur_Trifold_A4.pdf", "297mm", "210mm", (1123, 794)),
        ("docs/poster.html", "docs/ROEVER_Poster_A2.pdf", "420mm", "594mm", (1587, 2245))]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files"])
        for src, pdf, w, h, vp in JOBS:
            pg = await b.new_page(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=2)
            await pg.goto((R / src).as_uri()); await pg.wait_for_timeout(2500)
            await pg.pdf(path=str(R / pdf), width=w, height=h, print_background=True)
            await pg.screenshot(path=str(R / pdf.replace(".pdf", ".png")), full_page=True); print("ok", pdf)
        await b.close()
asyncio.run(main())
