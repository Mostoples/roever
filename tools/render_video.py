"""Render komposisi video HTML -> MP4.
python tools/render_video.py <name> [--preview t1,t2,...]   (name: showreel|ad|profile|usecase)"""
import asyncio, pathlib, sys, subprocess, glob, os, shutil, json
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parents[1]
name = sys.argv[1]; prev = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else None
FF = shutil.which("ffmpeg") or (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await b.new_page(viewport={"width": 1080 if name.startswith("ad") else 1920, "height": 1920 if name.startswith("ad") else 1080})
        await pg.goto((R / f"video/{name}.html").as_uri()); await pg.wait_for_timeout(1500)
        V = await pg.evaluate("({d:VIDEO.duration,fps:VIDEO.fps})")
        out = R / f"video/frames_{name}"
        if prev:
            out.mkdir(exist_ok=True)
            for t in map(float, prev.split(",")):
                await pg.evaluate(f"seek({t})"); await pg.screenshot(path=str(out / f"prev_{t:05.1f}.jpg"), type="jpeg", quality=80)
            print("preview ok"); await b.close(); return
        shutil.rmtree(out, ignore_errors=True); out.mkdir()
        n = int(V["d"] * V["fps"])
        for i in range(n):
            await pg.evaluate(f"seek({i / V['fps']})")
            await pg.screenshot(path=str(out / f"f_{i:05d}.jpg"), type="jpeg", quality=90)
            if i % 150 == 0: print(name, i, "/", n, flush=True)
        await b.close()
    wav = R / f"video/audio_{name}.wav"
    subprocess.run([sys.executable, str(R / "tools/music.py"), name, str(V["d"])], check=True)
    mp4 = R / f"video/ROEVER_{name}.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(V["fps"]), "-i", str(out / "f_%05d.jpg"), "-i", str(wav),
                    "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4)], check=True)
    print("done", mp4)
asyncio.run(main())
