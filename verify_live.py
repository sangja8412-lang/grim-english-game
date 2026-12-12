import asyncio
from playwright.async_api import async_playwright
URL = "https://sangja8412-lang.github.io/grim-english-game/"
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage"])
        for w,h,tag in [(390,844,"live-mobile"),(1440,900,"live-desktop")]:
            ctx = await b.new_context(viewport={"width":w,"height":h}, device_scale_factor=2, locale="ko-KR")
            pg = await ctx.new_page()
            errs=[]; fails=[]
            pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("pageerror", lambda e: errs.append("pageerror "+str(e)))
            pg.on("requestfailed", lambda r: fails.append(r.url))
            await pg.goto(URL, wait_until="networkidle")
            await pg.wait_for_timeout(800)
            print(tag, "title:", await pg.title())
            print(tag, "tiles:", await pg.locator(".tile").count(), "images ok:",
                  await pg.evaluate("async () => {const im=new Image();im.src='img/e21-2.jpg';await im.decode();return im.naturalWidth;}"))
            await pg.screenshot(path=f"shots/{tag}-home.png")
            await pg.click('[data-ep="21"]'); await pg.wait_for_timeout(800)
            texts = await pg.locator(".opt").all_inner_texts()
            correct = await pg.evaluate("""() => {const hint=document.querySelector('.q-hint').innerText.trim();
                for (const e of window.GAME_DATA.episodes) for (const x of e.expressions) if (x.ko===hint) return x.en;}""")
            ci = [t.split("\n")[-1].strip() for t in texts].index(correct)
            await pg.locator(".opt").nth(ci).click(); await pg.wait_for_timeout(500)
            fb = await pg.locator(".feedback").inner_text()
            print(tag, "feedback:", fb.replace("\n"," | ")[:120])
            await pg.screenshot(path=f"shots/{tag}-quiz.png")
            await pg.click("#next-q"); await pg.wait_for_timeout(400)
            await pg.locator(".opt").nth(0).click(); await pg.wait_for_timeout(400)
            await pg.click("#next-q"); await pg.wait_for_timeout(400)
            await pg.locator(".opt").nth(0).click(); await pg.wait_for_timeout(400)
            await pg.click("#to-result"); await pg.wait_for_timeout(700)
            print(tag, "result:", await pg.locator(".ring-num").inner_text())
            await pg.screenshot(path=f"shots/{tag}-result.png")
            print(tag, "console errors:", errs)
            print(tag, "failed:", [f for f in fails if "favicon" not in f])
            await ctx.close()
        await b.close()
asyncio.run(m())
