#!/usr/bin/env python3
"""그림영어 게임 검증: 390x844 / 1440x900 에서 홈→회차 퀴즈(정답·오답)→결과, 챌린지 10문제, 콘솔 에러·겹침 수집."""
import asyncio, json, sys, re
from playwright.async_api import async_playwright

BASE = "http://127.0.0.1:8765/"
OUT = "/workspace/work/grim-english-game/shots"
issues = []

CHECK_JS = """
() => {
  const bad = [];
  const vw = document.documentElement.clientWidth;
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    if (r.right > vw + 1.5 || r.left < -1.5) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed') return;
      bad.push({tag: el.tagName, cls: el.className && el.className.toString().slice(0,40), left: Math.round(r.left), right: Math.round(r.right)});
    }
  });
  const de = document.documentElement;
  return {overflowX: de.scrollWidth > de.clientWidth + 1, docW: de.scrollWidth, clientW: de.clientWidth, bad: bad.slice(0, 12)};
}
"""

async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage"])
        for w, h, tag in [(390, 844, "mobile"), (1440, 900, "desktop")]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                      locale="ko-KR")
            page = await ctx.new_page()
            errors, failed = [], []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
            page.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))

            await page.goto(BASE, wait_until="networkidle")
            await page.wait_for_timeout(400)
            chk = await page.evaluate(CHECK_JS)
            if chk["overflowX"] or chk["bad"]:
                issues.append((tag, "home", chk))
            await page.screenshot(path=f"{OUT}/{tag}-home.png", full_page=(tag == "mobile"))

            # 회차 21 (표지 최신) 풀기
            await page.click('[data-ep="21"]')
            await page.wait_for_timeout(500)
            await page.screenshot(path=f"{OUT}/{tag}-quiz.png")
            chk = await page.evaluate(CHECK_JS)
            if chk["overflowX"] or chk["bad"]:
                issues.append((tag, "quiz", chk))

            # 3문제: 1번 정답, 2번 오답, 3번 정답
            answers_seen = []
            for i in range(3):
                opts = page.locator(".opt")
                n = await opts.count()
                assert n == 4, f"options {n}"
                texts = [(await opts.nth(k).inner_text()).split("\n")[-1].strip() for k in range(n)]
                answers_seen.append(texts)
                correct_en = await page.evaluate("""() => {
                    const hint = document.querySelector('.q-hint').innerText.trim();
                    for (const e of window.GAME_DATA.episodes) for (const x of e.expressions)
                        if (x.ko === hint) return x.en;
                    return null;
                }""")
                ci = texts.index(correct_en)
                pick = ci if i != 1 else (ci + 1) % n   # i==1 은 일부러 오답
                await opts.nth(pick).click()
                await page.wait_for_timeout(350)
                state = await page.evaluate("""() => {
                    const o = [...document.querySelectorAll('.opt')];
                    return {correctIdx: o.findIndex(e => e.classList.contains('correct')),
                            wrongIdx: o.findIndex(e => e.classList.contains('wrong')),
                            fb: !!document.querySelector('.feedback'),
                            fbClass: document.querySelector('.feedback') && document.querySelector('.feedback').className,
                            imgOk: (() => {const im=document.querySelector('.q-media img'); return im && im.complete && im.naturalWidth>0;})()};
                }""")
                if not state["fb"]:
                    issues.append((tag, f"q{i}", "no feedback"))
                if not state["imgOk"]:
                    issues.append((tag, f"q{i}", "image not loaded"))
                if i == 0 and state["fbClass"].find("ok") < 0:
                    issues.append((tag, "q0", "wrong feedback class on correct pick"))
                if i == 1 and state["fbClass"].find("no") < 0:
                    issues.append((tag, "q1", "expected wrong feedback"))
                if i == 0:
                    await page.screenshot(path=f"{OUT}/{tag}-quiz-answer.png")
                # 다음 / 결과
                btn = page.locator("#next-q")
                if await btn.count():
                    await btn.click()
                else:
                    await page.click("#to-result")
                await page.wait_for_timeout(350)

            await page.wait_for_timeout(400)
            res = await page.evaluate("""() => ({h2: document.querySelector('.result h2') && document.querySelector('.result h2').innerText,
                                               score: document.querySelector('.ring-num') && document.querySelector('.ring-num').innerText,
                                               review: document.querySelectorAll('.review li').length,
                                               hrefs: [...document.querySelectorAll('.fb-link')].length})""")
            await page.screenshot(path=f"{OUT}/{tag}-result.png", full_page=(tag == "mobile"))
            chk = await page.evaluate(CHECK_JS)
            if chk["overflowX"] or chk["bad"]:
                issues.append((tag, "result", chk))

            # 챌린지 10문제
            await page.click("#to-home2")
            await page.wait_for_timeout(300)
            await page.click("#go-challenge")
            await page.wait_for_timeout(400)
            for i in range(10):
                opts = page.locator(".opt")
                await opts.nth(0).click()
                await page.wait_for_timeout(180)
                btn = page.locator("#next-q")
                if await btn.count():
                    await btn.click()
                else:
                    await page.click("#to-result")
                await page.wait_for_timeout(180)
            await page.wait_for_timeout(400)
            cres = await page.evaluate("() => ({h2: document.querySelector('.result h2').innerText, score: document.querySelector('.ring-num').innerText})")
            await page.screenshot(path=f"{OUT}/{tag}-challenge-result.png")

            print(tag, "episode result:", res)
            print(tag, "challenge result:", cres)
            print(tag, "console errors:", errors)
            print(tag, "failed requests:", [f for f in failed if "favicon" not in f])
            if errors:
                issues.append((tag, "console", errors))
            if [f for f in failed if "favicon" not in f]:
                issues.append((tag, "requests", failed))
            await ctx.close()
        await b.close()

    print("\nISSUES:")
    for i in issues:
        print(" -", i)
    if not issues:
        print("none")

asyncio.run(run())
