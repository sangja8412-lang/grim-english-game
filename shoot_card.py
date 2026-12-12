import asyncio
from playwright.async_api import async_playwright
import os
OUT="/workspace/tmp/cards"
os.makedirs(OUT, exist_ok=True)
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage","--allow-file-access-from-files"])
        ctx=await b.new_context(viewport={"width":1080,"height":1400}, device_scale_factor=1)
        pg=await ctx.new_page()
        await pg.goto("file:///workspace/work/grim-english-game/card.html", wait_until="networkidle")
        await pg.evaluate("() => document.fonts.ready")
        await pg.wait_for_timeout(900)
        print("font:", await pg.evaluate("() => document.fonts.check('16px \"Pretendard Variable\"')"))
        for i in range(1,5):
            el=await pg.query_selector(f"#s{i}")
            await el.screenshot(path=f"{OUT}/slide-{i}.png")
        await b.close()
asyncio.run(m())
