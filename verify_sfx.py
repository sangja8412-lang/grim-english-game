#!/usr/bin/env python3
"""그림영어 복습게임 효과음 검증.

- 정답(C5→E5 2음) · 오답(E3→C#3 2음) · 만점(E5→G5→C6 3음) Web Audio 호출 확인
- 첫 사용자 제스처에서 AudioContext가 만들어지고 resume·무음 버퍼로 열리는지 (iOS Safari 잠금 해제)
- 🔊 토글 전환 · localStorage(`grim-english-game-sfx`) 유지 · 기존 `grim-english-game-v1` 무손상
- 360 / 390 / 430px(및 320px) 헤더 줄바꿈·겹침·가로 스크롤 0건
- 콘솔 에러·pageerror·실패 요청 0건
"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "shots")
PORT = int(os.environ.get("SFX_PORT", "8765"))
BASE = os.environ.get("SFX_BASE") or f"http://127.0.0.1:{PORT}/"

AUDIO_PROBE = """
(() => {
  const P = window.__sfx = { ctxCount: 0, resumes: 0, buffers: 0, oscs: [], ctx: null, stateAtCreate: null };
  const Orig = window.AudioContext || window.webkitAudioContext;
  if (!Orig) return;
  const origOsc = Orig.prototype.createOscillator;
  Orig.prototype.createOscillator = function () {
    const osc = origOsc.call(this);
    const rec = { freq: null, timbre: null, waves: 0, started: false };
    P.oscs.push(rec);
    const spw = osc.setPeriodicWave.bind(osc);
    osc.setPeriodicWave = function (w) { rec.waves++; rec.timbre = "periodic"; return spw(w); };
    const sv = osc.frequency.setValueAtTime.bind(osc.frequency);
    osc.frequency.setValueAtTime = function (v, t) { rec.freq = v; return sv(v, t); };
    const st = osc.start.bind(osc);
    osc.start = function (when) { rec.started = true; if (!rec.timbre) rec.timbre = osc.type; return st(when); };
    return osc;
  };
  const origResume = Orig.prototype.resume;
  Orig.prototype.resume = function () { P.resumes++; return origResume.call(this); };
  const origBuf = Orig.prototype.createBufferSource;
  Orig.prototype.createBufferSource = function () { P.buffers++; return origBuf.call(this); };
  const ProxyAC = new Proxy(Orig, {
    construct(target, args) { const inst = new target(...args); P.ctxCount++; P.ctx = inst; P.stateAtCreate = inst.state; return inst; }
  });
  try { window.AudioContext = ProxyAC; } catch (e) {}
  try { window.webkitAudioContext = ProxyAC; } catch (e) {}
})();
"""

LAYOUT_JS = """
() => {
  const box = el => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, right: r.right, bottom: r.bottom }; };
  const vw = document.documentElement.clientWidth;
  const tb = document.querySelector('.topbar');
  const brand = document.querySelector('.brand');
  const socials = document.querySelector('.socials');
  const items = [...socials.children].map(el => ({ id: el.id || el.className, ...box(el) }));
  const tbb = box(tb);
  const bb = box(brand), sb = box(socials);
  const issues = [];
  if (document.documentElement.scrollWidth > vw + 1) issues.push('horizontal scroll ' + document.documentElement.scrollWidth + '>' + vw);
  if (bb.right > sb.x + 0.5) issues.push('brand overlaps socials: ' + Math.round(bb.right) + ' > ' + Math.round(sb.x));
  if (bb.x < -0.5 || sb.right > vw + 0.5) issues.push('header outside viewport ' + Math.round(bb.x) + '..' + Math.round(sb.right) + ' vw=' + vw);
  const centers = [bb.y + bb.h / 2, ...items.map(i => i.y + i.h / 2)];
  if (Math.max(...centers) - Math.min(...centers) > 2.5) issues.push('header wrapped/uneven rows: ' + centers.map(Math.round).join(','));
  if (tbb.h > 64) issues.push('topbar too tall (wrapped?): ' + Math.round(tbb.h));
  items.forEach((it, i) => {
    if (it.w < 26 || it.h < 38) issues.push(it.id + ' small touch target ' + Math.round(it.w) + 'x' + Math.round(it.h));
    if (it.right > vw + 0.5 || it.x < -0.5) issues.push(it.id + ' outside viewport');
    if (i > 0) {
      const prev = items[i - 1];
      if (it.x < prev.right + 0.5) issues.push(it.id + ' overlaps previous button');
    }
  });
  const toggle = document.getElementById('sfx-toggle');
  const tb2 = toggle ? box(toggle) : null;
  return { vw, topbarH: tbb.h, brand: bb, socials: sb, items, toggle: tb2, issues };
}
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def start_server():
    handler = functools.partial(Quiet, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def check(issues, cond, msg):
    if not cond:
        issues.append(msg)
    return cond


def near(a, b, tol=0.6):
    return a is not None and abs(a - b) <= tol


def freq_issue(oscs, expected, timbre):
    if len(oscs) != len(expected):
        return "osc count %d != %d (%s)" % (len(oscs), len(expected), oscs)
    for i, (o, f) in enumerate(zip(oscs, expected)):
        if not near(o["freq"], f):
            return "osc[%d] freq %s != %s" % (i, o["freq"], f)
        if not o["started"]:
            return "osc[%d] not started" % i
        if o["timbre"] != timbre:
            return "osc[%d] timbre %s != %s" % (i, o["timbre"], timbre)
    return None


async def audio_state(pg):
    return await pg.evaluate("""() => { const P = window.__sfx;
      return { ctxCount: P.ctxCount, resumes: P.resumes, buffers: P.buffers, stateAtCreate: P.stateAtCreate,
               state: P.ctx ? P.ctx.state : null, oscs: P.oscs.map(o => ({...o})) }; }""")


async def reset_oscs(pg):
    await pg.evaluate("() => { window.__sfx.oscs = []; }")


async def option_ens(pg):
    return [t.strip() for t in await pg.locator(".opt .en").all_inner_texts()]


async def correct_idx(pg):
    correct = await pg.evaluate("""() => { const hint = document.querySelector('.q-hint').innerText.trim();
      for (const e of window.GAME_DATA.episodes) for (const x of e.expressions) if (x.ko === hint) return x.en; return null; }""")
    ens = await option_ens(pg)
    return ens.index(correct)


async def answer_and_read(pg, want_correct):
    """현재 문제를 정답/오답으로 답하고 그 순간 만들어진 oscillator 기록을 돌려준다."""
    ci = await correct_idx(pg)
    pick = ci if want_correct else (ci + 1) % 4
    await reset_oscs(pg)
    await pg.locator(".opt").nth(pick).click()
    await pg.wait_for_timeout(160)
    return (await audio_state(pg))["oscs"]


async def main():
    issues = []
    report = {}
    srv = None
    if not os.environ.get("SFX_BASE"):
        srv = start_server()

    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])

        # ---------- 1) 기능: 효과음 · 토글 · 저장소 (390x844) ----------
        for vw, vh in ((390, 844), (360, 844), (430, 844), (320, 844), (1440, 900)):
            ctx = await b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2, locale="ko-KR")
            await ctx.add_init_script(AUDIO_PROBE)
            pg = await ctx.new_page()
            errs, fails = [], []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
            pg.on("requestfailed", lambda r: fails.append(r.url + " :: " + str(r.failure)))
            await pg.goto(BASE, wait_until="networkidle")
            await pg.wait_for_timeout(500)

            # 헤더 레이아웃 (홈)
            lay = await pg.evaluate(LAYOUT_JS)
            report[f"layout_home_{vw}"] = lay
            for msg in lay["issues"]:
                issues.append(f"[{vw}] home header: {msg}")
            if vw in (360, 390, 430, 320):
                await pg.screenshot(path=os.path.join(OUT, f"sfx-header-{vw}.png"), clip={"x": 0, "y": 0, "width": vw, "height": 70})

            if vw != 390:
                if errs:
                    issues.append(f"[{vw}] console errors: {errs}")
                if [f for f in fails if "favicon" not in f]:
                    issues.append(f"[{vw}] failed requests: {fails}")
                await ctx.close()
                continue

            # 토글 초기 상태
            tog = await pg.evaluate("""() => { const b = document.getElementById('sfx-toggle');
              return b ? { pressed: b.getAttribute('aria-pressed'), label: b.getAttribute('aria-label'), title: b.title, sfx: localStorage.getItem('grim-english-game-sfx') } : null; }""")
            check(issues, tog is not None, "sfx toggle missing")
            check(issues, tog and tog["pressed"] == "true", f"toggle default pressed: {tog}")
            check(issues, tog and tog["label"] == "효과음 끄기", f"toggle default label: {tog}")
            check(issues, tog and tog["sfx"] is None, f"sfx storage should be empty before any toggle: {tog}")

            # 첫 제스처 전에는 AudioContext를 만들지 않는다 (iOS 잠금 해제는 사용자 제스처 안에서)
            a0 = await audio_state(pg)
            check(issues, a0["ctxCount"] == 0, f"AudioContext created before gesture: {a0['ctxCount']}")

            # 회차 1 입장 (첫 제스처)
            await pg.locator('[data-ep="1"]').click()
            await pg.wait_for_timeout(450)
            a1 = await audio_state(pg)
            check(issues, a1["ctxCount"] == 1, f"AudioContext not created on first tap: {a1['ctxCount']}")
            check(issues, a1["buffers"] >= 1, f"iOS silent unlock buffer not played: {a1['buffers']}")
            check(issues, a1["state"] == "running", f"AudioContext state after tap: {a1['state']}")
            check(issues, a1["stateAtCreate"] == "running" or a1["resumes"] >= 1, f"suspended context was not resumed: {a1['stateAtCreate']} / resumes {a1['resumes']}")
            report["unlock"] = {k: a1[k] for k in ("ctxCount", "resumes", "buffers", "stateAtCreate", "state")}

            # 레이아웃 (퀴즈 화면)
            lay_q = await pg.evaluate(LAYOUT_JS)
            for msg in lay_q["issues"]:
                issues.append(f"[390] quiz header: {msg}")
            check(issues, await pg.evaluate("() => document.getElementById('screen').dataset.view") == "quiz", "not in quiz view")

            # Q1 오답 → E3 → C#3
            oscs = await answer_and_read(pg, False)
            e = freq_issue(oscs, [164.81, 138.59], "triangle")
            check(issues, e is None, f"wrong sfx: {e}")
            report["wrong"] = oscs
            await pg.screenshot(path=os.path.join(OUT, "sfx-quiz-wrong-390.png"))

            # Q2 정답 → C5 → E5
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(320)
            oscs = await answer_and_read(pg, True)
            e = freq_issue(oscs, [523.25, 659.25], "periodic")
            check(issues, e is None, f"correct sfx: {e}")
            report["correct"] = oscs
            await pg.screenshot(path=os.path.join(OUT, "sfx-quiz-correct-390.png"))

            # Q3 정답 → 정답음 후 '결과 보기' → 2/3이므로 보너스 없음
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(320)
            oscs = await answer_and_read(pg, True)
            e = freq_issue(oscs, [523.25, 659.25], "periodic")
            check(issues, e is None, f"q3 correct sfx: {e}")
            await reset_oscs(pg)
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(350)
            a_res = await audio_state(pg)
            view = await pg.evaluate("() => document.getElementById('screen').dataset.view")
            score = await pg.evaluate("() => document.querySelector('.ring-num').innerText.replace(/\\s+/g,'')")
            report["result_2of3"] = {"view": view, "score": score, "bonusOscs": len(a_res["oscs"])}
            check(issues, view == "result", f"expected result view, got {view}")
            check(issues, score == "2/3", f"expected 2/3, got {score}")
            check(issues, len(a_res["oscs"]) == 0, f"bonus played on 2/3: {len(a_res['oscs'])} oscs")

            # 만점: 같은 회차 다시 → 3문제 모두 정답 → '결과 보기'에서 E5→G5→C6 아르페지오
            await pg.locator("#again").click()
            await pg.wait_for_timeout(320)
            for qi in range(3):
                oscs = await answer_and_read(pg, True)
                e = freq_issue(oscs, [523.25, 659.25], "periodic")
                check(issues, e is None, f"perfect q{qi} sfx: {e}")
                if qi < 2:
                    await pg.locator("#next-action").click()
                    await pg.wait_for_timeout(300)
            await reset_oscs(pg)
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(350)
            a_perf = await audio_state(pg)
            e = freq_issue(a_perf["oscs"], [659.25, 783.99, 1046.5], "periodic")
            check(issues, e is None, f"bonus sfx: {e}")
            head = await pg.evaluate("() => document.querySelector('.result h2').innerText")
            check(issues, "완벽" in head, f"perfect heading: {head}")
            report["bonus"] = {"head": head, "oscs": a_perf["oscs"]}
            await pg.screenshot(path=os.path.join(OUT, "sfx-result-perfect-390.png"))

            # 기존 기록 키가 그대로 살아 있는지
            legacy = await pg.evaluate("() => localStorage.getItem('grim-english-game-v1')")
            check(issues, legacy is not None and json.loads(legacy).get("eps", {}).get("1") == 3, f"legacy store damaged: {legacy}")
            report["legacy_store"] = legacy

            # 토글 끄기 → 저장 · 소리 0 → 다시 켜기 → 소리 재개
            await pg.locator("#sfx-toggle").click()
            await pg.wait_for_timeout(200)
            t_off = await pg.evaluate("""() => { const b = document.getElementById('sfx-toggle');
              return { pressed: b.getAttribute('aria-pressed'), label: b.getAttribute('aria-label'), sfx: localStorage.getItem('grim-english-game-sfx'), view: document.getElementById('screen').dataset.view }; }""")
            check(issues, t_off["pressed"] == "false" and t_off["label"] == "효과음 켜기", f"toggle off state: {t_off}")
            check(issues, t_off["sfx"] == "off", f"toggle off storage: {t_off}")
            check(issues, t_off["view"] == "result", f"toggle changed screen: {t_off}")
            await pg.locator("#again").click()
            await pg.wait_for_timeout(320)
            oscs = await answer_and_read(pg, True)
            check(issues, len(oscs) == 0, f"sound played while off: {len(oscs)} oscs")
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(300)
            await pg.locator("#sfx-toggle").click()
            await pg.wait_for_timeout(200)
            t_on = await pg.evaluate("""() => ({ pressed: document.getElementById('sfx-toggle').getAttribute('aria-pressed'), sfx: localStorage.getItem('grim-english-game-sfx'), view: document.getElementById('screen').dataset.view })""")
            check(issues, t_on["pressed"] == "true" and t_on["sfx"] == "on" and t_on["view"] == "quiz", f"toggle on state: {t_on}")
            oscs = await answer_and_read(pg, False)
            e = freq_issue(oscs, [164.81, 138.59], "triangle")
            check(issues, e is None, f"after re-enable wrong sfx: {e}")
            report["toggle_off"] = t_off
            report["toggle_on"] = t_on

            # 꺼진 상태로 새로고침해도 유지 + 소리 0
            await pg.locator("#sfx-toggle").click()
            await pg.wait_for_timeout(150)
            await pg.goto(BASE, wait_until="networkidle")
            await pg.wait_for_timeout(500)
            p_off = await pg.evaluate("""() => ({ pressed: document.getElementById('sfx-toggle').getAttribute('aria-pressed'), sfx: localStorage.getItem('grim-english-game-sfx'), view: document.getElementById('screen').dataset.view })""")
            check(issues, p_off["pressed"] == "false" and p_off["sfx"] == "off", f"toggle not persisted after reload: {p_off}")
            check(issues, p_off["view"] == "home", f"reload did not land on home: {p_off}")
            await pg.locator('[data-ep="1"]').click()
            await pg.wait_for_timeout(400)
            oscs = await answer_and_read(pg, True)
            check(issues, len(oscs) == 0, f"sound played after reload while off: {len(oscs)} oscs")
            await pg.locator("#sfx-toggle").click()
            await pg.wait_for_timeout(150)
            await pg.goto(BASE, wait_until="networkidle")
            await pg.wait_for_timeout(500)
            p_on = await pg.evaluate("""() => ({ pressed: document.getElementById('sfx-toggle').getAttribute('aria-pressed'), sfx: localStorage.getItem('grim-english-game-sfx') })""")
            check(issues, p_on["pressed"] == "true" and p_on["sfx"] == "on", f"toggle on not persisted after reload: {p_on}")
            report["persist"] = {"off": p_off, "on": p_on}

            # 챌린지 10/10 만점도 보너스가 나는지 (짧게: 10문제 모두 정답)
            await pg.locator("#go-challenge").click()
            await pg.wait_for_timeout(400)
            for qi in range(10):
                ci = await correct_idx(pg)
                await reset_oscs(pg)
                await pg.locator(".opt").nth(ci).click()
                await pg.wait_for_timeout(120)
                if qi < 9:
                    await pg.locator("#next-action").click()
                    await pg.wait_for_timeout(220)
            await reset_oscs(pg)
            await pg.locator("#next-action").click()
            await pg.wait_for_timeout(350)
            a_ch = await audio_state(pg)
            e = freq_issue(a_ch["oscs"], [659.25, 783.99, 1046.5], "periodic")
            ch_score = await pg.evaluate("() => document.querySelector('.ring-num').innerText.replace(/\\s+/g,'')")
            report["challenge_bonus"] = {"score": ch_score, "oscs": a_ch["oscs"]}
            check(issues, ch_score == "10/10", f"challenge score: {ch_score}")
            check(issues, e is None, f"challenge bonus sfx: {e}")

            if errs:
                issues.append(f"[390] console errors: {errs}")
            if [f for f in fails if "favicon" not in f]:
                issues.append(f"[390] failed requests: {fails}")
            report["console_errors"] = errs
            report["failed_requests"] = [f for f in fails if "favicon" not in f]
            await ctx.close()

        await b.close()
    if srv:
        srv.shutdown()

    print(json.dumps(report, ensure_ascii=False, indent=1))
    print("\nISSUES:")
    if issues:
        for i in issues:
            print(" -", i)
        sys.exit(1)
    print("none")


if __name__ == "__main__":
    asyncio.run(main())
