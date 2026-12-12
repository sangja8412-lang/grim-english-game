#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""그림영어 1~21회(63표현) 데이터 -> data.js + 정리 문서"""
import json, os

YT = {
    1: "yypStPNQdv4", 2: "b4rBPwfU8-c", 3: "PtsV-mO2zfk", 4: "deuxkbAs2dU",
    5: "mMtO6ycLQZc", 6: "ffiE-XBRg-8", 7: "WP_uMUygSWI", 8: "oZdkLLSc5Q4",
    9: "h0Y4qDuZo-g", 10: "PR6Qs9OR7p8", 11: "sX7AqNc40JA", 12: "dkCFVYkiNS0",
    13: "HxeLPF2tf9M", 14: "7MwYvJl5VpQ", 15: "67KzW6oZHvc", 16: "SfvdJmu5wxQ",
    17: "VlEVqyQVFOQ", 18: "UQpOKI6GB80", 19: "_iM1M38O3hU", 20: "VJrUopOTKJc",
    21: "DUUr7LqOwMQ",
}

EP = [
    (1, "배부름", "🍕", [
        ("I'm good, thanks.", "더 드실래요? → 전 충분하다고 가볍게 사양할 때",
         "\"Want another slice of pizza?\" \"I'm good, thanks.\"", "피자 한 조각 더 먹을래? / 아니, 난 괜찮아, 고마워."),
        ("I'm full.", "배가 딱 기분 좋게 찼을 때 — 가장 무난한 기본 표현",
         "I can't eat another bite. I'm full.", "한 입도 더 못 먹겠어. 배불러."),
        ("I'm stuffed!", "칠면조·바비큐 먹고 난 뒤처럼 터질 것 같을 때",
         "That was a huge dinner. I'm stuffed!", "저녁을 엄청 먹었더니 배 터질 것 같아!"),
    ]),
    (2, "피곤함", "😴", [
        ("I'm a bit tired.", "살짝 피곤할 때 — 가장 무난한 기본 표현",
         "I'm a bit tired, so I'll go to bed early.", "좀 피곤해서 일찍 잘 거야."),
        ("I'm exhausted.", "기운이 쭉 빠질 만큼 지쳤을 때",
         "I worked all day without a break. I'm exhausted.", "하루 종일 쉬지 않고 일했더니 기운이 다 빠졌어."),
        ("I'm wiped out!", "야근 끝나고 소파에 쓰러질 때처럼 녹초가 됐을 때",
         "After the night shift, I'm wiped out.", "야근 끝나니까 완전 녹초가 됐어."),
    ]),
    (3, "바쁨", "😵‍💫", [
        ("I'm a bit busy.", "잠깐 손이 바쁠 때 — 가장 무난한 기본 표현",
         "I'm a bit busy right now. Can we talk later?", "지금 좀 바빠. 나중에 얘기해도 될까?"),
        ("I'm swamped.", "업무가 한꺼번에 몰려 정신이 없을 때",
         "I'm swamped this week with three deadlines.", "이번 주는 마감 세 개 때문에 정신이 없어."),
        ("I'm snowed under!", "서류·할 일 더미에 파묻혀 꼼짝 못 할 때",
         "I'm snowed under with paperwork!", "서류 더미에 파묻혀서 꼼짝도 못 해!"),
    ]),
    (4, "추움", "🥶", [
        ("It's a bit chilly.", "가을 끝 아침처럼 살짝 쌀쌀할 때",
         "Take a jacket. It's a bit chilly this morning.", "겉옷 챙겨. 오늘 아침은 좀 쌀쌀해."),
        ("It's freezing!", "칼바람에 몸이 굳을 만큼 얼어붙을 것 같을 때",
         "Close the window—it's freezing!", "창문 좀 닫아 줘, 얼어 죽겠어!"),
        ("It's bitterly cold!", "한파에 살을 에듯 추울 때 — 가장 센 표현",
         "Don't go out. It's bitterly cold today.", "나가지 마. 오늘은 살을 에듯이 추워."),
    ]),
    (5, "맛있음", "🍝", [
        ("It's pretty good.", "한 입 먹고 고개 끄덕이는 정도, 무난하게 괜찮을 때",
         "\"How's the soup?\" \"It's pretty good.\"", "국물 어때? / 꽤 괜찮은데."),
        ("It's delicious.", "눈 감고 미소 지을 만큼 진짜 맛있을 때",
         "Try this pasta. It's delicious.", "이 파스타 먹어 봐. 진짜 맛있어."),
        ("It's out of this world!", "감동이 밀려오는, 세상에서 제일 맛있을 때",
         "This dessert is out of this world!", "이 디저트는 정말 세상 밖 맛이야!"),
    ]),
    (6, "비쌈", "💸", [
        ("It's a bit pricey.", "싸진 않은데 그래도 넘어갈 만할 때",
         "The coffee here is a bit pricey, but it's good.", "여기 커피는 좀 비싼 편인데 맛있어."),
        ("It's pretty expensive.", "계산대에서 지갑이 아파오는 가격",
         "I like that jacket, but it's pretty expensive.", "그 재킷 마음에 드는데 꽤 비싸."),
        ("It's a total rip-off!", "부당할 만큼 터무니없는 완전 바가지 가격",
         "Ten dollars for a bottle of water? It's a total rip-off!", "물 한 병에 만 원이라고? 완전 바가지야!"),
    ]),
    (7, "기쁨", "🎉", [
        ("I'm pretty happy.", "특별한 날이 아니어도 꽤 기분이 좋을 때",
         "I got the day off, so I'm pretty happy.", "휴가를 받아서 기분이 꽤 좋아."),
        ("I'm thrilled!", "좋은 소식 하나에 어깨가 들썩일 만큼 엄청 신날 때",
         "I'm thrilled to hear the news!", "그 소식 들으니 엄청 신나!"),
        ("I'm over the moon!", "믿기지 않는 최고의 소식에 날아갈 것 같을 때",
         "She passed the exam—she's over the moon.", "그녀는 시험에 붙어서 날아갈 것 같아 해."),
    ]),
    (8, "짜증", "😤", [
        ("I'm a bit annoyed.", "작은 일에 신경이 쓰여 좀 거슬릴 때",
         "The neighbor's dog kept barking. I'm a bit annoyed.", "옆집 개가 계속 짖어서 좀 거슬려."),
        ("I'm frustrated.", "일이 안 풀려 머리를 감싸 쥘 만큼 답답할 때",
         "Nothing is working today. I'm frustrated.", "오늘 아무것도 안 풀려. 답답해서 미치겠어."),
        ("I'm furious!", "뚜껑이 열릴 만큼 완전 화났을 때",
         "They canceled my flight at the last minute. I'm furious!", "비행기를 막판에 취소했어. 완전 화났어!"),
    ]),
    (9, "놀람", "😲", [
        ("I'm surprised.", "예상 밖의 작은 소식에 생각보다 놀랐을 때",
         "I'm surprised he remembered my birthday.", "그가 내 생일을 기억하다니 놀랐어."),
        ("I'm shocked!", "소식에 얼어붙을 만큼 완전 충격일 때",
         "I'm shocked to hear the news.", "그 소식 듣고 완전 충격받았어."),
        ("My jaw dropped!", "말문이 턱 막혀 입이 다물어지지 않을 때",
         "When I saw the price, my jaw dropped.", "가격을 보고 입이 다물어지지 않았어."),
    ]),
    (10, "졸림", "😴", [
        ("I'm a bit sleepy.", "아침부터 눈이 스르르 내려올 만큼 살짝 졸릴 때",
         "I'm a bit sleepy after lunch.", "점심 먹고 나니 살짝 졸려."),
        ("I'm getting drowsy.", "몸이 나른하게 풀려가며 잠이 쏟아질 때",
         "The heated room is making me drowsy.", "따뜻한 방에 있으니 잠이 쏟아져."),
        ("I'm nodding off!", "고개가 툭 떨어질 만큼 꾸벅꾸벅 조는 중",
         "I keep nodding off in the meeting.", "회의 중에 계속 꾸벅꾸벅 조아."),
    ]),
    (11, "매운맛", "🌶️", [
        ("It's a bit spicy.", "맛있는데 볼이 살짝 화끈할 때",
         "\"How's the stew?\" \"It's a bit spicy, but good.\"", "찌개 어때? / 살짝 매운데 맛있어."),
        ("It's got a kick!", "맛은 있는데 땀이 송글 돋을 만큼 칼칼할 때",
         "This sauce is sweet, but it's got a kick!", "이 소스는 달콤한데 칼칼하게 매워!"),
        ("My mouth is on fire!", "우유가 급히 필요해지는, 입이 불탈 만큼 매울 때",
         "I ate too much kimchi—my mouth is on fire!", "김치를 너무 많이 먹었더니 입이 불타!"),
    ]),
    (12, "감사", "💛", [
        ("Thanks a lot!", "친구가 커피 한 잔 사줬을 때 가볍게",
         "Thanks a lot for the coffee!", "커피 사 줘서 정말 고마워!"),
        ("I really appreciate it.", "급할 때 도움을 받아 정말 고마울 때",
         "Thanks for helping me move. I really appreciate it.", "이사 도와줘서 정말 고마워요."),
        ("You're a lifesaver!", "큰 도움에 감탄이 절로 날 때",
         "You brought me an umbrella? You're a lifesaver!", "우산 가져왔어? 네가 날 살렸어!"),
    ]),
    (13, "사과", "🙏", [
        ("My bad!", "커피를 쏟았을 때처럼 툭 던지는 가벼운 사과",
         "Oops, my bad! I spilled your coffee.", "이런, 내 잘못이야! 커피 쏟았어."),
        ("I'm really sorry.", "약속에 늦어 폐를 끼쳤을 때",
         "I'm really sorry I'm late.", "늦어서 정말 미안해요."),
        ("I owe you an apology.", "마음 상하게 했을 때 꼭 쓰는 말",
         "I said something harsh yesterday. I owe you an apology.", "어제 내가 심한 말을 했어. 네게 사과할 게 있어."),
    ]),
    (14, "칭찬", "✨", [
        ("Looks good!", "훑어보고 가볍게 건네는 칭찬",
         "\"Here's the design.\" \"Looks good!\"", "디자인 여기 있어요. / 괜찮은데!"),
        ("You did great!", "수고한 사람에게 힘을 실어주는 칭찬",
         "You did great in the presentation today!", "오늘 발표 진짜 잘했어!"),
        ("You nailed it!", "완성도에 감탄할 만큼 완벽하게 해냈을 때",
         "The pitch went perfectly. You nailed it!", "발표가 완벽했어. 넌 정말 해냈어!"),
    ]),
    (15, "돈 부족", "💸", [
        ("I'm on a tight budget.", "살림이 빠듯해 예산이 빡빡할 때",
         "I'm on a tight budget this month, so I'm cooking at home.", "이번 달은 예산이 빡빡해서 집에서 해 먹어."),
        ("I'm short on cash.", "지갑에 현금이 얼마 없을 때",
         "Can I pay you next week? I'm short on cash.", "다음 주에 갚아도 돼? 지금 현금이 모자라."),
        ("I'm flat broke!", "통장까지 텅 비어 완전 거덜 났을 때",
         "I can't go out this weekend—I'm flat broke!", "이번 주말엔 못 나가, 완전 거덜 났어!"),
    ]),
    (16, "부탁", "🙌", [
        ("Can you give me a hand?", "옆자리 동료에게 가볍게 도움을 청할 때",
         "Can you give me a hand with these boxes?", "이 박스 옮기는 거 좀 도와줄래?"),
        ("Could you do me a favor?", "한 번만 봐 달라고 정중하게 부탁할 때",
         "Could you do me a favor and water my plants?", "부탁 하나만 들어줄 수 있어? 화분에 물 좀 줘."),
        ("Would you mind helping me out?", "윗사람이나 낯선 사람에게 조심스럽게 청할 때",
         "Would you mind helping me out with the report?", "혹시 보고서 작성 좀 도와주실 수 있을까요?"),
    ]),
    (17, "비 오는 날씨", "☔", [
        ("It's drizzling.", "우산 없이도 걸을 만한 보슬보슬 가랑비",
         "Take an umbrella—it's drizzling outside.", "우산 챙겨, 밖에 보슬비가 내려."),
        ("It's pouring!", "우산을 꼭 써야 하는 세찬 장대비",
         "Don't go out—it's pouring!", "나가지 마, 비가 세차게 쏟아져!"),
        ("It's coming down in buckets!", "밖에 나가기 무서운, 양동이로 붓듯 퍼붓는 폭우",
         "We can't drive in this. It's coming down in buckets!", "이런 날씨엔 운전 못 해. 양동이로 붓듯 퍼붓는다고!"),
    ]),
    (18, "지각", "⏰", [
        ("I'm running a bit late.", "약속에 살짝 늦을 때 가볍게",
         "I'm running a bit late—start without me.", "조금 늦어요, 저 빼고 먼저 시작하세요."),
        ("I'm behind schedule.", "계획보다 한참 뒤처져 일정이 꽤 밀렸을 때",
         "I'm behind schedule, so I'll need one more day.", "일정이 꽤 밀려서 하루 더 필요해요."),
        ("I won't make it on time!", "약속 시간에 도저히 못 맞출 때",
         "Traffic is terrible. I won't make it on time!", "차가 너무 막혀! 제시간에 못 가겠어!"),
    ]),
    (19, "긴장", "💓", [
        ("I'm a bit nervous.", "대기실에서 손을 만지작거릴 만큼 조금 긴장될 때",
         "I'm a bit nervous before the interview.", "면접 전이라 조금 긴장돼요."),
        ("I've got butterflies.", "발표 순서 직전, 속이 간질간질 떨릴 때",
         "I've got butterflies in my stomach.", "속이 간질간질 떨려요."),
        ("My heart is pounding!", "마이크 앞에서 심장이 쿵쾅거릴 때",
         "I'm next on stage, and my heart is pounding!", "다음이 내 순서라 심장이 터질 것 같아요!"),
    ]),
    (20, "거절", "🙅", [
        ("I'll pass, thanks.", "도넛을 권해 올 때 가볍게 손사래하며 사양할 때",
         "\"Want a donut?\" \"I'll pass, thanks.\"", "도넛 먹을래? / 난 사양할게, 고마워."),
        ("Maybe next time.", "지금은 어렵다고 부드럽게 넘길 때",
         "\"Can you come to dinner tonight?\" \"Maybe next time.\"", "오늘 저녁에 올 수 있어? / 다음에 기회 되면 갈게."),
        ("I'm afraid I can't make it.", "격식 있는 초대도 정중하게 거절할 때",
         "I'm afraid I can't make it to the wedding.", "죄송하지만 결혼식에 참석하기 어려울 것 같아요."),
    ]),
    (21, "약속 취소", "📞", [
        ("Something came up.", "전화로 갑자기 일이 생겼다고 가볍게 알릴 때",
         "I'm sorry, something came up. Can we meet tomorrow?", "미안해, 갑자기 일이 생겼어. 내일 만날 수 있을까?"),
        ("Let's take a rain check.", "다른 날로 부드럽게 미루자고 할 때",
         "\"Let's take a rain check.\" \"Sure, no problem.\"", "다음으로 미루면 안 될까? / 그럼, 괜찮아."),
        ("I have to call it off.", "미룰 수 없이 약속을 완전히 취소해야 할 때",
         "The weather is terrible, so I have to call it off.", "날씨가 너무 안 좋아서 약속을 완전히 취소해야겠어."),
    ]),
]

eps = []
items = []
for ep_no, topic, emoji, rows in EP:
    e = {
        "no": ep_no,
        "topic": topic,
        "emoji": emoji,
        "yt": f"https://youtube.com/shorts/{YT[ep_no]}",
        "expressions": [],
    }
    for stage, (en, hint, ex_en, ex_ko) in enumerate(rows, 1):
        item = {
            "ep": ep_no, "stage": stage, "en": en, "ko": hint,
            "ex_en": ex_en, "ex_ko": ex_ko,
            "img": f"img/e{ep_no:02d}-{stage}.jpg",
        }
        e["expressions"].append(item)
        items.append(item)
    eps.append(e)

root = os.path.dirname(os.path.abspath(__file__))
data = {"channel": "https://www.youtube.com/@GRIM_ENG", "instagram": "https://www.instagram.com/grim_eng_daily/", "episodes": eps}
with open(os.path.join(root, "data.js"), "w", encoding="utf-8") as f:
    f.write("// 그림영어 쇼츠 1~21회 · 63개 표현 (2026-12-13 생성)\n")
    f.write("window.GAME_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")

# 정리 문서
md = ["# 그림영어 쇼츠 1~21회 표현 정리", "",
      "- 채널: 그림영어 (@GRIM_ENG) · 총 21회 · 63개 표현",
      "- 게임: https://sangja8412-lang.github.io/grim-english-game/", ""]
for e in eps:
    md.append(f"## {e['no']}회 · {e['topic']} {e['emoji']}")
    md.append(f"- 영상: {e['yt']}")
    for s, x in enumerate(e["expressions"], 1):
        md.append(f"{s}. **{x['en']}** — {x['ko']}")
        md.append(f"   - {x['ex_en']} ({x['ex_ko']})")
    md.append("")
with open("/workspace/documents/grim-english/그림영어_1-21회_표현정리.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md))

print("episodes", len(eps), "items", len(items))
