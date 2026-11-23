"""Render figures/diagrams.html -> figures/out/d*.png (2x)."""
import asyncio, pathlib
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parents[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = await b.new_page(device_scale_factor=2, viewport={"width": 1900, "height": 1200})
        await pg.goto((R / "figures/diagrams.html").as_uri()); await pg.wait_for_timeout(2500)
        for i in range(1, 8):
            await pg.locator(f"#d{i}").screenshot(path=str(R / f"figures/out/d{i}.png")); print("d", i)
        await b.close()
asyncio.run(main())
