# 그림영어 3단계 게임

유튜브 쇼츠 채널 **그림영어(@GRIM_ENG)** 의 1~38회, 114개 표현을 그림 퀴즈로 복습하는 웹 미니게임입니다.

- 라이브: https://sangja8412-lang.github.io/grim-english-game/
- 유튜브: https://www.youtube.com/@GRIM_ENG
- 인스타: https://www.instagram.com/grim_eng_daily/

## 게임 구성

| 모드 | 내용 |
| --- | --- |
| 회차별 3표현 퀴즈 | 1~38회 중 회차를 골라 3문제. 그림 + 한국어 상황 힌트를 보고 영어 표현을 고릅니다. |
| 랜덤 10문제 챌린지 | 114개 표현에서 무작위 10문제. 점수·복습 요약과 오답 다시 보기를 제공합니다. |

- 정답을 고르면 예문(영/한)·뜻과 해당 회차 쇼츠 링크가 열립니다.
- 정답(밝은 2음)·오답(낮은 2음)·만점(3음 아르페지오) 효과음이 Web Audio API로 바로 울립니다(외부 오디오 파일 없음). 헤더의 🔊/🔇 버튼으로 끄고 켜며, 설정은 기존 기록(`grim-english-game-v1`)과 분리된 `grim-english-game-sfx`에 저장됩니다.
- 오답 보기는 같은 단계(1·2·3단계)의 다른 회차 표현으로 구성해, 강도 차이를 구별하는 훈련이 되도록 했습니다.
- 푼 회차와 챌린지 최고 점수는 브라우저 localStorage에 저장됩니다.

## 파일

- `index.html` · `styles.css` · `app.js` — 게임 본체 (빌드 도구 없음, 정적 파일)
- `data.js` — 38회 114표현 데이터 (`build_data.py`가 생성). 회차 수·표현 수·최신 회차·다음 회차 순환은 이 파일에서 자동 계산됩니다.
- `img/` — 회차별 3단계 삽화 114장 (720×720 JPEG, `build_images.py`가 생성. 이미 있는 파일은 `--force` 전까지 유지)
- `shots/` — 390×844 / 1440×900 검증 스크린샷
- `verify.py` — Playwright 자동 검증 (홈→퀴즈 정답·오답→결과, 챌린지 10문제, 콘솔 에러·가로 넘침 검사)
- `verify_sfx.py` — 효과음 검증 (정답·오답·만점 Web Audio 호출, 토글·localStorage 유지, 320/360/390/430/1440px 헤더 레이아웃, 콘솔 에러 0)

## 로컬 실행

```bash
python3 -m http.server 8765
# http://127.0.0.1:8765/
```

## 데이터 갱신

`build_data.py` 의 `EP` 목록과 `YT` 에 회차를 추가하고 `python3 build_data.py` 를 실행하면 `data.js` 와
`documents/grim-english/그림영어_1-38회_표현정리.md` 가 함께 갱신됩니다.
다음 회차부터는 `data.js`(또는 `build_data.py` → `data.js`)와 그림만 추가하면 홈의 회차 수·진행률·최신 회차 버튼·다음 회차 순환이 자동으로 반영됩니다.
