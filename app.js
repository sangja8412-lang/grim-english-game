/* 그림영어 3단계 게임 — 바닐라 JS */
(function () {
  "use strict";

  const D = window.GAME_DATA;
  const EPS = D.episodes;
  const ALL = [];
  EPS.forEach(function (e) {
    e.expressions.forEach(function (x) { ALL.push(Object.assign({ topic: e.topic, emoji: e.emoji, epNo: e.no, yt: e.yt }, x)); });
  });
  // 회차 수·표현 수·최신 회차·순환 순서는 data.js에서 자동 계산한다.
  const EP_COUNT = EPS.length;
  const ITEM_COUNT = ALL.length;
  const NOS = EPS.map(function (e) { return e.no; }).sort(function (a, b) { return a - b; });
  const LATEST = EPS.reduce(function (a, e) { return e.no > a.no ? e : a; }, EPS[0]);
  function nextEpisodeNo(no) {
    const i = NOS.indexOf(no);
    if (i < 0) return NOS[0];
    return NOS[(i + 1) % NOS.length];
  }
  // 제목·설명·OG·푸터의 회차 수·표현 수도 data.js만 바꾸면 맞춰지도록 동기화한다.
  function syncCountTexts() {
    if (!NOS.length) return;
    const span = NOS.length > 1 ? NOS[0] + "~" + NOS[NOS.length - 1] : String(NOS[0]);
    document.title = "그림영어 3단계 게임 · 쇼츠 " + ITEM_COUNT + "개 표현 복습";
    const desc = document.querySelector('meta[name="description"]');
    if (desc) desc.setAttribute("content", "그림영어 쇼츠 " + span + "회, " + ITEM_COUNT + "개 영어 표현을 그림 퀴즈로 복습하는 미니게임.");
    const og = document.querySelector('meta[property="og:description"]');
    if (og) og.setAttribute("content", "그림만 보고 원어민 표현 3단계를 맞혀 보세요. " + EP_COUNT + "회 · " + ITEM_COUNT + "개 표현.");
    const epText = document.querySelector('[data-count="episodes"]');
    if (epText) epText.textContent = "그림영어 쇼츠 " + span + "회";
    const itemText = document.querySelector('[data-count="expressions"]');
    if (itemText) itemText.textContent = ITEM_COUNT + "개 표현";
  }
  syncCountTexts();

  const screenEl = document.getElementById("screen");
  const STORE_KEY = "grim-english-game-v1";

  /* ---------- 저장소 ---------- */
  function loadState() {
    try {
      const s = JSON.parse(localStorage.getItem(STORE_KEY) || "{}");
      return { best: s.best || 0, eps: s.eps || {}, seen: s.seen || {} };
    } catch (e) {
      return { best: 0, eps: {}, seen: {} };
    }
  }
  function saveState(s) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(s)); } catch (e) {}
  }
  let store = loadState();

  /* ---------- 효과음 (Web Audio API · 외부 파일 없음) ---------- */
  // 정답: 밝은 2음 상승(C5→E5) / 오답: 부드러운 낮은 2음(E3→C#3) / 만점: 3음 상승 아르페지오(E5→G5→C6)
  const SFX_KEY = "grim-english-game-sfx";
  let sfxOn = true;
  try { sfxOn = localStorage.getItem(SFX_KEY) !== "off"; } catch (e) {}
  let audioCtx = null;
  let audioUnlocked = false;

  function getAudioCtx() {
    if (audioCtx) return audioCtx;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    try { audioCtx = new AC(); } catch (e) { audioCtx = null; }
    return audioCtx;
  }
  // iOS Safari는 사용자 제스처 안에서 컨텍스트를 만들고 resume() + 무음 재생까지 해야 소리가 열린다.
  function unlockAudio() {
    const ctx = getAudioCtx();
    if (!ctx) return;
    if (ctx.state === "running" && audioUnlocked) return;
    if (ctx.state === "suspended") {
      try { const p = ctx.resume(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
    }
    if (!audioUnlocked) {
      audioUnlocked = true;
      try {
        const src = ctx.createBufferSource();
        src.buffer = ctx.createBuffer(1, 1, 22050);
        src.connect(ctx.destination);
        src.start(0);
      } catch (e) {}
    }
  }
  ["pointerdown", "touchstart", "click", "keydown"].forEach(function (ev) {
    document.addEventListener(ev, unlockAudio, { passive: true, capture: true });
  });

  function chimeWave(ctx) {
    // 밝고 둥근 차임 음색: 1·2·3·4배음을 옅게 섞은 주기파 (미지원 시 삼각파로 대체)
    try {
      const real = new Float32Array(5);
      const imag = new Float32Array([0, 1, 0.3, 0.12, 0.04]);
      return ctx.createPeriodicWave(real, imag);
    } catch (e) { return null; }
  }
  function playNote(ctx, freq, at, dur, peak, timbre) {
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    if (timbre === "chime") {
      const w = chimeWave(ctx);
      if (w) osc.setPeriodicWave(w); else osc.type = "triangle";
    } else {
      osc.type = timbre || "sine";
    }
    osc.frequency.setValueAtTime(freq, at);
    g.gain.setValueAtTime(0.0001, at);
    g.gain.linearRampToValueAtTime(peak, at + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    osc.connect(g);
    g.connect(ctx.destination);
    osc.start(at);
    osc.stop(at + dur + 0.03);
  }
  const SFX = {
    correct: function (ctx, t) { // C5 → E5, 약 0.35s
      playNote(ctx, 523.25, t, 0.16, 0.20, "chime");
      playNote(ctx, 659.25, t + 0.095, 0.25, 0.22, "chime");
    },
    wrong: function (ctx, t) { // E3 → C#3, 약 0.30s · 낮고 부드러운 삼각파
      playNote(ctx, 164.81, t, 0.16, 0.11, "triangle");
      playNote(ctx, 138.59, t + 0.10, 0.20, 0.12, "triangle");
    },
    bonus: function (ctx, t) { // E5 → G5 → C6, 약 0.45s
      playNote(ctx, 659.25, t, 0.16, 0.17, "chime");
      playNote(ctx, 783.99, t + 0.10, 0.16, 0.18, "chime");
      playNote(ctx, 1046.5, t + 0.20, 0.25, 0.20, "chime");
    }
  };
  function playSfx(kind) {
    if (!sfxOn) return;
    const ctx = getAudioCtx();
    if (!ctx) return;
    if (ctx.state === "suspended") {
      try { const p = ctx.resume(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
    }
    const fn = SFX[kind];
    if (!fn) return;
    try { fn(ctx, ctx.currentTime + 0.01); } catch (e) {}
  }
  const sfxBtn = document.getElementById("sfx-toggle");
  function syncSfxButton() {
    if (!sfxBtn) return;
    sfxBtn.setAttribute("aria-pressed", sfxOn ? "true" : "false");
    sfxBtn.setAttribute("aria-label", sfxOn ? "효과음 끄기" : "효과음 켜기");
    sfxBtn.title = sfxOn ? "효과음 켜짐" : "효과음 꺼짐";
  }
  syncSfxButton();
  if (sfxBtn) sfxBtn.addEventListener("click", function () {
    sfxOn = !sfxOn;
    try { localStorage.setItem(SFX_KEY, sfxOn ? "on" : "off"); } catch (e) {}
    syncSfxButton();
  });

  /* ---------- 유틸 ---------- */
  function shuffle(a) {
    const r = a.slice();
    for (let i = r.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const t = r[i]; r[i] = r[j]; r[j] = t;
    }
    return r;
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function pad(n) { return n < 10 ? "0" + n : "" + n; }
  function epByNo(no) { return EPS.find(function (e) { return e.no === no; }); }
  function scrollTop() { window.scrollTo({ top: 0, behavior: "auto" }); }

  /* ---------- 문제 만들기 ---------- */
  // 같은 단계(1·2·3)의 다른 회차 표현을 오답으로 → 강도 비교가 핵심
  function makeOptions(item) {
    const used = {};
    used[item.en] = true;
    function addUnique(list, out, max) {
      for (let i = 0; i < list.length && out.length < max; i++) {
        const x = list[i];
        if (used[x.en]) continue;
        used[x.en] = true;
        out.push(x);
      }
    }
    // 같은 단계(1·2·3)의 다른 회차 표현을 오답으로 → 강도 비교가 핵심
    const pool = ALL.filter(function (x) { return x.stage === item.stage && x.ep !== item.ep; });
    const fallback = ALL.filter(function (x) { return x.ep !== item.ep; });
    const picks = [];
    addUnique(shuffle(pool), picks, 3);
    if (picks.length < 3) addUnique(shuffle(fallback), picks, 3);
    return shuffle([item].concat(picks)).map(function (x) {
      return { en: x.en, correct: x.en === item.en };
    });
  }

  let game = null;
  let skipHash = false;

  function setHash(h) {
    if ((location.hash || "").replace("#", "") === h) return;
    skipHash = true;
    location.hash = h;
  }

  const STAGES = ["가볍게", "기본", "강하게"];
  const SAMPLE = epByNo(14) || EPS[0];
  let focusNext = false;

  function strength(stage) {
    return '<div class="intensity" aria-label="표현 강도 ' + stage + '단계: ' + STAGES[stage - 1] + '">' +
      STAGES.map(function (name, i) {
        return '<span' + (i + 1 === stage ? ' class="active" aria-current="step"' : '') + '>' + (i + 1) + ' ' + name + '</span>';
      }).join("") + '</div>';
  }
  function focusHeading(el) { if (el) el.focus({ preventScroll: true }); }
  function startSample() {
    game = { mode: "sample", queue: [ALL.find(function (x) {
      return x.epNo === SAMPLE.no && x.stage === 2;
    })], idx: 0, correct: 0, log: [], answered: false, options: null, streak: 0 };
    renderQuiz();
  }

  function startEpisode(no) {
    const e = epByNo(no);
    if (!e) return location.hash = "";
    game = {
      mode: "episode",
      epNo: no,
      topic: e.topic,
      emoji: e.emoji,
      yt: e.yt,
      queue: e.expressions.map(function (x) { return Object.assign({ topic: e.topic, emoji: e.emoji, epNo: e.no, yt: e.yt }, x); }),
      idx: 0,
      correct: 0,
      log: [],
      answered: false,
      options: null
    };
    setHash("ep" + no);
    renderQuiz();
  }

  function startChallenge() {
    game = {
      mode: "challenge",
      queue: shuffle(ALL).slice(0, 10),
      idx: 0,
      correct: 0,
      log: [],
      answered: false,
      options: null
    };
    setHash("challenge");
    renderQuiz();
  }

  /* ---------- 홈 ---------- */
  function renderHome() {
    const solved = EPS.filter(function (e) { return typeof store.eps[e.no] === "number"; }).length;
    const seen = ALL.filter(function (x) { return !!store.seen[x.epNo + "-" + x.stage]; }).length;
    const art = SAMPLE.expressions.map(function (x) {
      return '<img src="' + esc(x.img) + '" alt="" width="116" height="116" decoding="async" />';
    }).join("");
    const latest = LATEST;
    const tiles = EPS.slice().sort(function (a, b) { return b.no - a.no; }).map(function (e) {
      const got = store.eps[e.no];
      const done = typeof got === "number";
      const started = e.expressions.some(function (x) { return !!store.seen[e.no + "-" + x.stage]; });
      const status = done ? "완료 · " + got + "/3" : started ? "풀어봄" : "미시작";
      return (
        '<button class="tile' + (done ? " done" : "") + (e.no === latest.no ? " latest" : "") + '" data-ep="' + e.no + '" aria-label="' + e.no + '회 ' + esc(e.topic) + ' 풀기, ' + status + '">' +
        '<span class="no">' + pad(e.no) + "회</span>" +
        '<img class="tile-art" src="' + esc(e.expressions[0].img) + '" alt="" width="96" height="72" loading="lazy" />' +
        '<span class="topic">' + esc(e.topic) + "</span>" +
        '<span class="mark' + (started || done ? " marked" : "") + '">' + status + "</span>" +
        "</button>"
      );
    }).join("");

    screenEl.innerHTML =
      '<div class="fade">' +
        '<section class="hero">' +
          '<span class="hero-kicker">그림영어 · 3단계 표현</span>' +
          '<h1 tabindex="-1">같은 뜻도,<br><em>세기가 달라요.</em></h1>' +
          '<div class="hero-art" aria-hidden="true">' + art + '</div>' +
          '<p>그림 한 장 보고, 이 상황에 딱 맞는 영어를 골라보세요.</p>' +
          '<button class="btn btn-primary" id="go-sample">한 문제 맛보기 <span aria-hidden="true">→</span></button>' +
        '</section>' +
        '<section class="learning-summary" aria-label="학습 기록"><strong>완료 ' + solved + '/' + EP_COUNT + '회</strong>' +
          '<span>새 기록에서 풀어본 표현 ' + seen + '/' + ITEM_COUNT + '</span><progress value="' + seen + '" max="' + ITEM_COUNT + '" aria-label="새 기록에서 풀어본 표현"></progress></section>' +

        '<section class="cta">' +
          '<button class="btn btn-primary" id="go-challenge">' +
            "<span>랜덤 10문제 챌린지</span>" +
            "<small>" + (store.best > 0 ? "최고 " + store.best + "/10" : "전체에서 무작위") + "</small>" +
          "</button>" +
          '<div class="btn-row">' +
            '<button class="btn btn-ghost" id="go-latest">최신 ' + latest.no + "회 <b>" + esc(latest.topic) + "</b></button>" +
            '<button class="btn btn-ghost" id="go-first">1회부터</button>' +
          "</div>" +
        "</section>" +

        '<section class="section-head"><h2>회차별로 풀기</h2><span>최신순</span></section>' +
        '<div class="grid">' + tiles + "</div>" +
      "</div>";

    screenEl.dataset.view = "home";
    if (focusNext) { focusHeading(screenEl.querySelector("h1")); focusNext = false; }
    document.getElementById("go-sample").addEventListener("click", startSample);
    document.getElementById("go-challenge").addEventListener("click", startChallenge);
    document.getElementById("go-latest").addEventListener("click", function () { startEpisode(latest.no); });
    document.getElementById("go-first").addEventListener("click", function () { startEpisode(1); });
    screenEl.querySelectorAll("[data-ep]").forEach(function (b) {
      b.addEventListener("click", function () { startEpisode(Number(b.dataset.ep)); });
    });
    scrollTop();
  }

  /* ---------- 퀴즈 ---------- */
  function renderQuiz() {
    const q = game.queue[game.idx];
    const total = game.queue.length;
    const pct = (game.idx / total) * 100;
    game.answered = false;
    game.options = makeOptions(q);

    const tag = game.mode === "challenge"
      ? "랜덤 챌린지"
      : game.mode === "sample" ? "맛보기 · " + q.topic : q.epNo + "회 · " + q.topic;

    screenEl.innerHTML =
      '<div class="fade">' +
        '<div class="quiz-top">' +
          '<button class="icon-btn" id="quit" aria-label="그만두고 홈으로">' +
            '<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>' +
          "</button>" +
          '<div class="progress-wrap">' +
            '<div class="progress-meta"><span><b>' + (game.idx + 1) + "</b> / " + total + "</span>" +
              "<span>" + esc(tag) + "</span></div>" +
            '<div class="bar" role="progressbar" aria-label="답한 문제" aria-valuemin="0" aria-valuemax="' + total + '" aria-valuenow="' + game.idx + '"><i style="width:' + pct + '%"></i></div>' +
          "</div>" +
          (game.mode === "challenge" ? '<span class="score-chip">' + game.correct + "점</span>" : "") +
        "</div>" +

        '<div class="q-card">' +
          '<div class="q-media">' +
            '<img src="' + q.img + '" alt="상황을 보여주는 그림" draggable="false" />' +
            '<span class="q-tag">' + esc(tag) + "</span>" +
          "</div>" +
          '<div class="q-body">' +
            '<h1 class="q-prompt" id="q-title" tabindex="-1">이 상황에 맞는 영어는?</h1>' +
            '<div class="q-hint">' + esc(q.ko) + "</div>" +
          "</div>" +
        "</div>" +

        '<div class="options" id="opts">' +
          game.options.map(function (o, i) {
            return '<button class="opt" data-i="' + i + '"><span class="key">' + "ABCD"[i] + "</span><span class=\"en\">" + esc(o.en) + "</span></button>";
          }).join("") +
        "</div>" +
        '<div id="fb-slot" class="fb-slot"><p class="sr" role="status" id="answer-status"></p><div class="quiz-feedback" id="feedback-content"></div></div>' +
      "</div>";

    screenEl.dataset.view = "quiz";
    focusHeading(document.getElementById("q-title"));
    document.getElementById("quit").addEventListener("click", goHome);
    screenEl.querySelectorAll(".opt").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (game.answered) return;
        answer(Number(btn.dataset.i));
      });
    });

    // 다음 문제 이미지 미리 받기
    const nxt = game.queue[game.idx + 1];
    if (nxt) { const im = new Image(); im.src = nxt.img; }
    scrollTop();
  }

  function answer(pickedIdx) {
    if (game.answered) return;
    game.answered = true;
    const q = game.queue[game.idx];
    const picked = game.options[pickedIdx];
    const ok = picked.correct;
    playSfx(ok ? "correct" : "wrong");
    if (ok) game.correct++;
    game.streak = ok ? (game.streak || 0) + 1 : 0;
    if (game.mode !== "sample") {
      store.seen[q.epNo + "-" + q.stage] = true;
      saveState(store);
    }
    game.log.push({ q: q, ok: ok, picked: picked.en });

    const optEls = screenEl.querySelectorAll(".opt");
    optEls.forEach(function (el, i) {
      el.disabled = true;
      const o = game.options[i];
      if (o.correct) el.classList.add("correct");
      else if (i === pickedIdx) el.classList.add("wrong");
      else el.classList.add("dim");
    });
    screenEl.querySelector(".bar").setAttribute("aria-valuenow", String(game.idx + 1));
    screenEl.querySelector(".bar i").style.width = ((game.idx + 1) / game.queue.length) * 100 + "%";
    if (game.mode === "challenge") {
      const chip = screenEl.querySelector(".score-chip");
      if (chip) chip.textContent = game.correct + "점";
    }

    const last = game.idx === game.queue.length - 1;
    const fb = document.getElementById("feedback-content");
    const isSample = game.mode === "sample";
    fb.className = "quiz-feedback " + (ok ? "ok" : "no");
    fb.innerHTML =
      '<div class="fb-summary"><strong>' + (ok ? '✓ 정답!' : '✕ 정답은') + '</strong> <b>' + esc(q.en) + '</b>' +
      (game.streak >= 2 ? '<span class="combo">' + game.streak + '연속</span>' : '') + '</div>' +
      strength(q.stage) +
      '<div class="quiz-dock"><button class="btn btn-primary" id="next-action">' +
        (isSample ? SAMPLE.no + '회 3문제 풀기' : last ? '결과 보기' : '다음 문제') + ' <span aria-hidden="true">→</span></button></div>' +
      '<details class="answer-details"><summary>예문과 쇼츠 보기</summary><p>' + esc(q.ex_en) + '<br>' +
        esc(q.ex_ko) + '</p><a class="fb-link" href="' + esc(q.yt) + '" target="_blank" rel="noopener">' +
        q.epNo + '회 쇼츠 보기 ↗</a></details>';
    document.getElementById("answer-status").textContent = (ok ? "정답입니다. " : "정답은 ") + q.en + ". 강도 " + q.stage + "단계.";
    const btn = document.getElementById("next-action");
    // Some older Safari versions ignore preventScroll on focus; keep the prompt in view.
    const y = window.scrollY;
    focusHeading(btn);
    if (window.scrollY !== y) window.scrollTo(0, y);
    btn.addEventListener("click", function () {
      if (isSample) startEpisode(SAMPLE.no);
      else if (last) renderResult();
      else { game.idx++; renderQuiz(); }
    });
  }

  /* ---------- 결과 ---------- */
  function renderResult() {
    const total = game.queue.length;
    const score = game.correct;
    const pct = Math.round((score / total) * 100);
    const wrong = game.log.filter(function (l) { return !l.ok; });
    if (pct === 100) playSfx("bonus");

    if (game.mode === "challenge") {
      if (score > store.best) { store.best = score; saveState(store); }
    } else {
      const prev = store.eps[game.epNo];
      if (typeof prev !== "number" || score > prev) { store.eps[game.epNo] = score; saveState(store); }
    }

    let head, sub, stars = "";
    if (pct === 100) {
      head = "완벽해요! 찢었어요 ✨";
      sub = total === 3 ? "세 단계를 정확히 갈랐어요. 이 표현은 이제 내 것." : "10문제 전부 정답! 원어민 감각 그대로예요.";
      stars = "★★★";
    } else if ((total === 3 && score === 2) || pct >= 70) {
      head = "좋아요, 거의 다 왔어요";
      sub = total === 3 ? "한 문제만 다시 보면 3/3이에요." : "헷갈린 표현만 한 번 더 보면 완벽해집니다.";
      stars = "★★☆";
    } else if (pct >= 40) {
      head = "조금만 더!";
      sub = "같은 뜻도 강도가 다르다는 것만 기억하면 금방 늘어요.";
      stars = "★☆☆";
    } else {
      head = "이제 시작이에요";
      sub = "틀린 표현에 정답이 정리돼 있어요. 그 회차 쇼츠를 한 번 보면 확실해집니다.";
      stars = "☆☆☆";
    }

    const circ = 2 * Math.PI * 64;
    const reviewHTML = wrong.length
      ? '<div class="review"><h3>다시 볼 표현 ' + wrong.length + "개</h3><ul>" +
        wrong.map(function (l) {
          return '<li><span class="r-en">' + esc(l.q.en) + "</span>" +
            '<span class="r-meta">' + l.q.epNo + "회 · " + esc(l.q.topic) + " · " + l.q.stage + "단계</span>" +
            '<span class="r-ko">' + esc(l.q.ko) + "</span></li>";
        }).join("") + "</ul></div>"
      : '<div class="perfect">틀린 문제가 없어요. 이 회차 표현을 그대로 말해 보세요 — 입에 붙는 순간 진짜 내 표현이 됩니다.</div>';

    const nextNo = game.mode === "episode" ? nextEpisodeNo(game.epNo) : null;
    const actions =
      '<div class="btn-row">' +
        (game.mode === "episode"
          ? '<button class="btn btn-primary" id="again">이 회차 다시</button>' +
            '<button class="btn btn-ghost" id="next-ep">' + nextNo + "회 풀기</button>"
          : '<button class="btn btn-primary" id="again">한 번 더</button>' +
            '<button class="btn btn-ghost" id="to-home">회차 고르기</button>') +
      "</div>" +
      '<div class="btn-row" style="margin-top:8px">' +
        '<a class="btn btn-ghost" href="' + (game.mode === "episode" ? game.yt : D.channel) + '" target="_blank" rel="noopener" style="justify-content:center">' +
          (game.mode === "episode" ? "이 회차 쇼츠 보기 ↗" : "유튜브 채널 가기 ↗") + "</a>" +
        '<button class="btn btn-ghost" id="to-home2" style="justify-content:center">홈으로</button>' +
      "</div>";

    screenEl.dataset.view = "result";
    const rep = (game.log.find(function (l) { return l.ok; }) || game.log[0]).q;
    screenEl.innerHTML =
      '<div class="result fade' + (score === total ? ' result-perfect' : '') + '">' +
        '<div class="ring">' +
          '<svg viewBox="0 0 148 148" aria-hidden="true">' +
            '<circle class="track" cx="74" cy="74" r="64"></circle>' +
            '<circle class="val" cx="74" cy="74" r="64" stroke-dasharray="' + circ + '" stroke-dashoffset="' + circ + '"></circle>' +
          "</svg>" +
          '<div class="ring-num">' + score + "<small>/" + total + "</small></div>" +
        "</div>" +
        '<div class="stars" aria-hidden="true">' + stars + "</div>" +
        '<h2 id="result-title" tabindex="-1">' + head + "</h2>" +
        '<p class="sub">' + (game.mode === "episode" ? game.emoji + " " + game.epNo + "회 · " + esc(game.topic) + "<br>" : "") + sub + "</p>" +
        '<div class="share-strip"><div><strong>내 결과 카드</strong><small>' + esc(rep.en) + '</small></div>' +
          '<button class="btn btn-ghost" id="share-card" disabled>이미지 준비 중</button></div>' +
          '<p class="share-status" id="share-status" role="status"></p>' +
        reviewHTML +
        actions +
      "</div>";

    focusHeading(document.getElementById("result-title"));
    setupShare(rep, score, total, game.mode === "episode" ? game.epNo + "회 · " + game.topic : "랜덤 10문제 챌린지");
    const val = screenEl.querySelector(".ring .val");
    requestAnimationFrame(function () {
      val.style.strokeDashoffset = String(circ * (1 - score / total));
    });

    const again = document.getElementById("again");
    again.addEventListener("click", function () {
      if (game.mode === "episode") startEpisode(game.epNo);
      else startChallenge();
    });
    const nextEp = document.getElementById("next-ep");
    if (nextEp) nextEp.addEventListener("click", function () {
      startEpisode(nextNo);
    });
    ["to-home", "to-home2"].forEach(function (id) {
      const b = document.getElementById(id);
      if (b) b.addEventListener("click", goHome);
    });
    scrollTop();
  }

  /* ---------- 결과 카드: 저장과 공유 모두 같은 PNG ---------- */
  function canvasWrap(ctx, str, width, max) {
    const words = str.trim().split(/\s+/);
    const lines = [];
    let line = "";
    for (const word of words) {
      const candidate = line ? line + " " + word : word;
      if (line && ctx.measureText(candidate).width > width) { lines.push(line); line = word; }
      else line = candidate;
    }
    if (line) lines.push(line);
    if (lines.length > max) {
      lines.length = max;
      lines[max - 1] += "…";
    }
    return lines;
  }
  async function resultImage(rep, score, total, label) {
    const canvas = document.createElement("canvas");
    canvas.width = 1080; canvas.height = 1350;
    const ctx = canvas.getContext("2d");
    const art = new Image();
    art.src = rep.img;
    const waits = [art.decode ? art.decode() : Promise.resolve()];
    if (document.fonts) waits.push(document.fonts.ready);
    await Promise.race([Promise.allSettled(waits), new Promise(function (r) { setTimeout(r, 1800); })]);
    ctx.fillStyle = "#fff5e8"; ctx.fillRect(0, 0, 1080, 1350);
    ctx.fillStyle = "#ffd986"; ctx.fillRect(64, 64, 952, 562);
    if (art.complete && art.naturalWidth) {
      const k = Math.min(810 / art.naturalWidth, 510 / art.naturalHeight);
      const w = art.naturalWidth * k, h = art.naturalHeight * k;
      ctx.drawImage(art, (1080 - w) / 2, 90 + (510 - h) / 2, w, h);
    }
    ctx.fillStyle = "#ad3d1d"; ctx.font = '800 37px "Noto Sans KR", sans-serif';
    ctx.fillText("그림영어 · 3단계 표현", 82, 704, 900);
    ctx.fillStyle = "#2a1c17"; ctx.font = '900 120px "Noto Sans KR", sans-serif';
    ctx.fillText(score + " / " + total, 80, 854);
    ctx.font = '700 39px "Noto Sans KR", sans-serif';
    ctx.fillText(label, 82, 923, 900);
    ctx.font = '900 66px "Noto Sans KR", sans-serif';
    canvasWrap(ctx, rep.en, 910, 2).forEach(function (line, i) { ctx.fillText(line, 82, 1026 + 71*i, 910); });
    ctx.font = '600 36px "Noto Sans KR", sans-serif';
    ctx.fillText(STAGES[rep.stage - 1] + " · " + rep.stage + "단계", 82, 1190, 900);
    ctx.fillStyle = "#654c40"; ctx.font = '600 28px "Noto Sans KR", sans-serif';
    ctx.fillText("@grim_eng_daily  ·  @GRIM_ENG", 82, 1276);
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (blob) { if (blob) resolve(blob); else reject(new Error("빈 이미지")); }, "image/png");
    });
  }
  async function setupShare(rep, score, total, label) {
    const button = document.getElementById("share-card");
    const status = document.getElementById("share-status");
    let url = "", file;
    try {
      const blob = await resultImage(rep, score, total, label);
      if (!button.isConnected) return;
      url = URL.createObjectURL(blob);
      if (typeof File === "function") file = new File([blob], "grim-english-result.png", { type: "image/png" });
    } catch (_) {
      if (button.isConnected) { button.textContent = "이미지 준비 실패"; status.textContent = "다시 풀면 이미지를 다시 만들 수 있어요."; }
      return;
    }
    function showSave() {
      if (!button.isConnected) return;
      status.innerHTML = '<a download="grim-english-result.png" target="_blank" rel="noopener">PNG 저장</a> · <a target="_blank" rel="noopener">이미지 열기</a>';
      status.querySelectorAll("a").forEach(function (link) { link.href = url; });
      const im = document.createElement("img");
      im.className = "share-preview"; im.src = url; im.alt = "점수와 대표 표현이 들어간 결과 카드";
      status.appendChild(im);
      button.textContent = "이미지 준비됨";
      button.disabled = true;
    }
    let canShareFile = false;
    try { canShareFile = !!(file && navigator.share && navigator.canShare && navigator.canShare({ files: [file] })); } catch (_) {}
    button.disabled = false;
    button.textContent = canShareFile ? "공유하기" : "이미지 저장";
    button.addEventListener("click", async function () {
      if (canShareFile) {
        try { await navigator.share({ files: [file], title: "그림영어 퀴즈 결과" }); return; }
        catch (e) { if (e && e.name === "AbortError") return; }
      }
      showSave();
    });
    // Revoke on leaving the result view, not while an iPhone save menu is open.
    const obs = new MutationObserver(function () {
      if (!button.isConnected) { obs.disconnect(); setTimeout(function () { URL.revokeObjectURL(url); }, 30000); }
    });
    obs.observe(screenEl, { childList: true });
  }

  /* ---------- 이동 ---------- */
  function goHome() {
    setHash("");
    focusNext = true;
    game = null;
    renderHome();
  }

  function routeFromHash() {
    const h = (location.hash || "").replace("#", "");
    const m = h.match(/^ep(\d{1,3})$/);
    if (m && epByNo(Number(m[1]))) { startEpisode(Number(m[1])); return true; }
    if (h === "challenge") { startChallenge(); return true; }
    return false;
  }

  window.addEventListener("hashchange", function () {
    if (skipHash) { skipHash = false; return; }
    if (!routeFromHash()) { game = null; renderHome(); }
  });
  document.querySelector('[data-go="home"]').addEventListener("click", function (e) {
    e.preventDefault();
    goHome();
  });

  if (!routeFromHash()) renderHome();
})();
