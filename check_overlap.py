import asyncio, json
from playwright.async_api import async_playwright
URL="https://sangja8412-lang.github.io/grim-english-game/"
JS = """
() => {
  const out = {clipped: [], overlaps: [], hOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1};
  // 잘림: 내용이 박스보다 큰 텍스트 요소
  document.querySelectorAll('h1,h2,h3,p,span,div,button,a').forEach(el => {
    if (!el.textContent.trim()) return;
    if (el.children.length && [...el.children].some(c=>c.textContent.trim())) return; // 자식 있는 컨테이너 제외
    if (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2) {
      const r = el.getBoundingClientRect();
      if (r.width && r.height) out.clipped.push({tag: el.tagName, cls: (el.className||'').toString().slice(0,30), t: el.textContent.trim().slice(0,30), sh: el.scrollHeight, ch: el.clientHeight, sw: el.scrollWidth, cw: el.clientWidth});
    }
  });
  // 겹침: 형제 요소끼리 사각형 교차
  document.querySelectorAll('.grid, .options, .cta, .hero, .headline, .review, .result').forEach(box => {
    const kids = [...box.children].filter(k => k.getBoundingClientRect().height > 0);
    for (let i=0;i<kids.length;i++) for (let j=i+1;j<kids.length;j++) {
      const a = kids[i].getBoundingClientRect(), b = kids[j].getBoundingClientRect();
      const ox = Math.min(a.right,b.right) - Math.max(a.left,b.left);
      const oy = Math.min(a.bottom,b.bottom) - Math.max(a.top,b.top);
      if (ox > 2 && oy > 2) out.overlaps.push({pick: [kids[i].className.toString().slice(0,24), kids[j].className.toString().slice(0,24)], ox: Math.round(ox), oy: Math.round(oy)});
    }
  });
  return out;
}
"""
async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage"])
        for w,h,tag in [(390,844,"mobile"),(1440,900,"desktop")]:
            ctx=await b.new_context(viewport={"width":w,"height":h}, device_scale_factor=2, locale="ko-KR")
            pg=await ctx.new_page()
            await pg.goto(URL, wait_until="networkidle"); await pg.wait_for_timeout(700)
            print(tag,"home:", json.dumps(await pg.evaluate(JS), ensure_ascii=False)[:400])
            await pg.click('[data-ep="21"]'); await pg.wait_for_timeout(600)
            print(tag,"quiz:", json.dumps(await pg.evaluate(JS), ensure_ascii=False)[:400])
            await pg.locator(".opt").nth(0).click(); await pg.wait_for_timeout(500)
            print(tag,"answered:", json.dumps(await pg.evaluate(JS), ensure_ascii=False)[:400])
            await ctx.close()
        await b.close()
asyncio.run(run())
