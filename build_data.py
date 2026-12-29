#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""그림영어 쇼츠 데이터 -> data.js + 정리 문서 (회차 수·표현 수는 EP 목록에서 자동 계산)"""
import json, os

YT = {
    1: "yypStPNQdv4", 2: "b4rBPwfU8-c", 3: "PtsV-mO2zfk", 4: "deuxkbAs2dU",
    5: "mMtO6ycLQZc", 6: "ffiE-XBRg-8", 7: "WP_uMUygSWI", 8: "oZdkLLSc5Q4",
    9: "h0Y4qDuZo-g", 10: "PR6Qs9OR7p8", 11: "sX7AqNc40JA", 12: "dkCFVYkiNS0",
    13: "HxeLPF2tf9M", 14: "7MwYvJl5VpQ", 15: "67KzW6oZHvc", 16: "SfvdJmu5wxQ",
    17: "VlEVqyQVFOQ", 18: "UQpOKI6GB80", 19: "_iM1M38O3hU", 20: "VJrUopOTKJc",
    21: "DUUr7LqOwMQ",
    22: "kL_d_zRgbIA", 23: "dsCYUhKy0OE", 24: "cbY2ahUszoc", 25: "ZGMTH5zy1hA",
    26: "IIlWPjmEaPI", 27: "WXRmRK1KaxE", 28: "lF-1lvmx9KU", 29: "7zLS1qQQk3Y",
    30: "PwGRatwYCDI", 31: "8wSSV2MQ9Pk", 32: "MkH281k9hnY",
    33: "5lEpwz6qGqs", 34: "gkx8DRwxp8E", 35: "JKyXkrFjA-w", 36: "VwT3eBQ48pA",
    37: "Zk2TH6cVnDk", 38: "rW-Fc1_Ayu4",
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
    (22, "불면", "🌙", [
        ("I can't sleep.", "잠이 안 와요 — 누워도 잠이 안 올 때",
         "I drank coffee too late. I can't sleep.", "커피를 너무 늦게 마셨더니 잠이 안 와."),
        ("I'm tossing and turning.", "뒤척이고 있어요 — 자려고 뒤척이는 밤에",
         "I'm still tossing and turning at 2 a.m.", "새벽 2시인데 아직도 뒤척이고 있어."),
        ("I didn't sleep a wink!", "한숨도 못 잤어요! — 밤새 뜬눈으로 지새운 아침",
         "The baby cried all night. I didn't sleep a wink!", "아기가 밤새 울어서 한숨도 못 잤어!"),
    ]),
    (23, "길 막힘", "🚗", [
        ("Traffic is a bit slow.", "차가 살짝 밀려요 — 앞차가 조금씩 밀릴 때",
         "Traffic is a bit slow, so I might be ten minutes late.", "차가 좀 밀려서 10분쯤 늦을 것 같아."),
        ("Traffic is backed up.", "도로가 줄줄이 막혔어요 — 차들이 끝없이 늘어설 때",
         "Traffic is backed up on the highway this morning.", "오늘 아침 고속도로가 줄줄이 막혀 있어."),
        ("I'm stuck in bumper-to-bumper traffic!", "앞뒤 꽉 막혀 꼼짝 못 해요! — 차가 빼곡히 붙어 꼼짝도 못 할 때",
         "I'm stuck in bumper-to-bumper traffic—I'll call you later.", "앞뒤 꽉 막혀서 꼼짝도 못 해. 이따 전화할게."),
    ]),
    (24, "길 잃음", "🧭", [
        ("I think I took a wrong turn.", "길을 잘못 든 것 같아요 — 지도랑 길이 자꾸 안 맞을 때",
         "I think I took a wrong turn back there. Let me check the map.", "아까 거기서 길을 잘못 든 것 같아. 지도 좀 볼게."),
        ("I'm completely lost.", "완전히 길을 잃었어요 — 아무리 둘러봐도 모르는 동네일 때",
         "I'm completely lost. Could you show me where I am on the map?", "완전히 길을 잃었어요. 지도에서 제가 어딘지 알려주실 수 있나요?"),
        ("I have no idea where I am!", "내가 어딘지 전혀 몰라요! — 낯선 동네 한복판에 섰을 때",
         "My phone is dead, and I have no idea where I am!", "폰 배가 나갔는데 내가 어딘지 전혀 몰라!"),
    ]),
    (25, "민망함", "😳", [
        ("I'm a bit embarrassed.", "조금 민망해요 — 물컵을 살짝 엎질렀을 때",
         "I knocked over my water glass at lunch. I'm a bit embarrassed.", "점심에 물컵을 엎질러서 조금 민망해."),
        ("I'm mortified!", "완전히 창피해요 — 얼굴이 새빨개질 때",
         "I called my boss \"mom\" by mistake. I'm mortified!", "실수로 상사를 \"엄마\"라고 불렀어. 완전히 창피해!"),
        ("I wanted to crawl into a hole!", "쥐구멍에 숨고 싶어요! — 사람들 앞에서 크게 실수했을 때",
         "Everyone laughed when I tripped on stage. I wanted to crawl into a hole!", "무대에서 넘어졌을 때 다들 웃어서 쥐구멍에 숨고 싶었어!"),
    ]),
    (26, "깜빡함", "🤯", [
        ("It slipped my mind.", "깜빡했어요 — 약속을 살짝 잊었을 때",
         "I'm sorry I missed your call. It slipped my mind.", "전화한 걸 놓쳐서 미안해. 깜빡하고 있었어."),
        ("I completely forgot!", "완전히 잊어버렸어요! — 중요한 걸 통째로 잊었을 때",
         "I completely forgot to bring my laptop charger!", "노트북 충전기를 가져오는 걸 완전히 잊어버렸어!"),
        ("My mind went completely blank!", "머리가 하얘졌어요! — 말하려는데 생각이 안 날 때",
         "When they asked me the question, my mind went completely blank!", "질문을 받았는데 머리가 완전히 하얘졌어!"),
    ]),
    (27, "배고픔", "🍚", [
        ("I'm a bit hungry.", "살짝 출출해요 — 간식 생각이 슬슬 날 때",
         "Is there anything to snack on? I'm a bit hungry.", "먹을 거 뭐 없어? 살짝 출출해."),
        ("I'm starving!", "배가 등에 붙었어요! — 밥 시간이 한참 지났을 때",
         "We skipped lunch. I'm starving!", "점심을 걸렀더니 배가 등에 붙은 것 같아!"),
        ("I could eat a horse!", "뭐든 다 먹을 수 있을 것 같아요! — 배고파서 아무거나 다 먹을 수 있을 때",
         "I could eat a horse! Let's order something right now.", "아무거나 다 먹을 것 같아! 지금 바로 뭐 좀 시키자."),
    ]),
    (28, "심심함", "🥱", [
        ("I'm a bit bored.", "살짝 심심해요 — 할 일이 없어 슬슬 지겨워질 때",
         "There's nothing to do at home. I'm a bit bored.", "집에 할 게 없어서 살짝 심심해."),
        ("I'm bored out of my mind.", "심심해서 미칠 것 같아요! — 아무것도 손에 안 잡힐 때",
         "It's been raining all day, and I'm bored out of my mind.", "하루 종일 비가 와서 심심해서 미칠 것 같아."),
        ("I'm dying of boredom!", "심심해서 죽겠어요! — 심심함이 극에 달했을 때",
         "There's no Wi-Fi at the cabin. I'm dying of boredom!", "숙소에 와이파이도 안 터져. 심심해서 죽겠어!"),
    ]),
    (29, "설렘", "✨", [
        ("I'm looking forward to it.", "기대돼요 — 다음 날이 살짝 설레어질 때",
         "We're going to Jeju next week. I'm looking forward to it.", "다음 주에 제주에 가. 기대돼."),
        ("I can't wait!", "진짜 기대돼서 못 참겠어요! — 생각만 해도 들뜰 때",
         "The new game comes out tomorrow. I can't wait!", "새 게임이 내일 나온대. 진짜 기대돼서 못 참겠어!"),
        ("I'm counting down the days!", "손꼽아 기다려요! — 크리스마스처럼 날짜를 세며 기다릴 때",
         "Only three days left until the concert. I'm counting down the days!", "콘서트까지 사흘 남았어. 손꼽아 기다리고 있어!"),
    ]),
    (30, "멘붕", "🤯", [
        ("I'm a bit confused.", "살짝 헷갈려요 — 뭔가 좀 헷갈릴 때",
         "Can you explain that again? I'm a bit confused.", "다시 한번 설명해 줄래? 살짝 헷갈려."),
        ("None of this makes sense.", "이해가 하나도 안 돼요! — 말이 도무지 통하지 않을 때",
         "None of this makes sense. Can you show me an example?", "이게 하나도 이해가 안 돼. 예시를 하나 보여 줄래?"),
        ("It went right over my head!", "하나도 못 알아들었어요! — 머리 위로 그냥 지나가 버릴 때",
         "He explained it too fast, so it went right over my head!", "너무 빨리 설명해서 하나도 못 알아들었어!"),
    ]),
    (31, "걱정", "😰", [
        ("I'm a bit worried.", "살짝 걱정돼요 — 마음이 살짝 조마조마할 때",
         "The test results come out tomorrow, so I'm a bit worried.", "검사 결과가 내일 나와서 살짝 걱정돼."),
        ("It's weighing on my mind.", "계속 마음에 걸려요! — 신경 쓰이고 스트레스받을 때",
         "I haven't heard back from the company. It's weighing on my mind.", "회사에서 아직 연락이 없어. 계속 마음에 걸려."),
        ("I'm worried sick!", "걱정돼서 병날 것 같아요! — 너무 걱정돼 몸이 아플 지경일 때",
         "My son hasn't come home yet and his phone is off. I'm worried sick!", "아들이 아직 안 들어오고 폰도 꺼져 있어. 걱정돼서 병날 것 같아!"),
    ]),
    (32, "부러움", "💚", [
        ("Lucky you!", "운 좋겠다! — 가볍게 부러울 때 툭 던지는 한마디",
         "You won free tickets? Lucky you!", "공짜 표에 당첨됐다고? 운 좋겠다!"),
        ("I'm so jealous!", "진심으로 완전 부러워! — 진심으로 꽤 부러울 때 쓰는 표현",
         "You're going to Paris next week? I'm so jealous!", "다음 주에 파리에 간다고? 진심으로 완전 부러워!"),
        ("I'm green with envy!", "배 아플 만큼 부러워! — 질투 날 만큼 엄청 부러울 때",
         "He got promoted twice in one year. I'm green with envy!", "그는 1년에 두 번 승진했어. 배 아플 만큼 부러워!"),
    ]),
    (33, "실망", "😞", [
        ("I'm a bit let down.", "살짝 아쉬워! — 살짝 아쉬울 때 툭 던지는 한마디",
         "I couldn't get tickets for the concert. I'm a bit let down.", "콘서트 표를 못 구했어. 살짝 아쉬워."),
        ("That's a huge bummer.", "진짜 아쉽다! — 꽤 허탈하고 실망할 때 쓰는 표현",
         "You can't make it to the trip? That's a huge bummer.", "여행 못 온다고? 진짜 아쉽다."),
        ("I'm crushed!", "완전 멘탈 붕괴! — 마음 무너질 만큼 실망할 때",
         "Our team lost in the final. I'm crushed!", "우리 팀이 결승에서 졌어. 완전 멘탈 붕괴야!"),
    ]),
    (34, "귀찮음", "😩", [
        ("I'm feeling lazy.", "살짝 귀찮아! — 살짝 귀찮을 때 툭 던지는 한마디",
         "I'm feeling lazy, so let's just order in.", "살짝 귀찮으니까 그냥 배달 시켜 먹자."),
        ("I can't be bothered.", "진짜 하기 싫다! — 진짜 하기 싫을 때 쓰는 표현",
         "I can't be bothered to cook tonight. Let's go out.", "오늘 저녁은 진짜 하기 싫어. 나가서 먹자."),
        ("I'm glued to the couch!", "소파에 붙어 꼼짝 못 해! — 소파에 붙어 꼼짝 못 할 때",
         "It's too cold to go out. I'm glued to the couch!", "나가기엔 너무 추워. 소파에 붙어 꼼짝 못 하겠어!"),
    ]),
    (35, "짠맛", "🧂", [
        ("It's a bit salty.", "살짝 짭짤해! — 살짝 짭짤할 때 툭 던지는 한마디",
         "\"How's the soup?\" \"It's a bit salty, but good.\"", "국물 어때? / 살짝 짭짤한데 맛있어."),
        ("It's way too salty.", "진짜 너무 짜! — 진짜 너무 짤 때 쓰는 표현",
         "I added too much salt. It's way too salty!", "소금을 너무 많이 넣었어. 진짜 너무 짜!"),
        ("It's a salt bomb!", "완전 소금 폭탄이야! — 완전 소금 폭탄일 때",
         "Don't add the sauce. It's a salt bomb!", "소스는 넣지 마. 완전 소금 폭탄이야!"),
    ]),
    (36, "바람", "💨", [
        ("It's a bit breezy.", "살짝 선선해! — 살짝 부는 바람에 툭 던지는 한마디",
         "It's a bit breezy by the river, so bring a jacket.", "강가라서 살짝 선선해. 겉옷 챙겨."),
        ("It's really windy.", "바람이 꽤 세네! — 바람이 꽤 세게 불 때 쓰는 표현",
         "Hold on to your hat. It's really windy today!", "모자 꼭 잡아. 오늘 바람이 꽤 세!"),
        ("It's howling out here!", "날아갈 만큼 칼바람이야! — 칼바람이 휘몰아칠 때",
         "Don't open that door. It's howling out here!", "그 문 열지 마. 날아갈 만큼 칼바람이야!"),
    ]),
    (37, "눈", "❄️", [
        ("It's just flurries.", "살짝 눈발만 날려! — 살짝 눈발만 날릴 때 쓰는 표현",
         "Don't worry, it's just flurries. The roads are fine.", "걱정 마, 살짝 눈발만 날려. 길은 괜찮아."),
        ("It's piling up fast!", "눈이 금방 쌓이네! — 눈이 순식간에 쌓일 때 쓰는 표현",
         "Look outside. It's piling up fast!", "밖 좀 봐. 눈이 금방 쌓이네!"),
        ("It's a total whiteout!", "앞이 안 보이는 폭설이야! — 앞이 안 보이는 폭설일 때",
         "I can't see the road. It's a total whiteout!", "도로가 안 보여. 앞이 안 보이는 폭설이야!"),
    ]),
    (38, "웃김", "😂", [
        ("That's pretty funny.", "살짝 피식했어! — 살짝 피식했을 때 쓰는 표현",
         "\"Did you see that dog video?\" \"Yeah, that's pretty funny.\"", "그 강아지 영상 봤어? / 응, 살짝 피식했어."),
        ("That cracked me up!", "진짜 빵 터졌어! — 진짜 빵 터졌을 때 쓰는 표현",
         "Did you see his face? That cracked me up!", "걔 표정 봤어? 진짜 빵 터졌어!"),
        ("I'm dying laughing!", "웃겨서 숨 넘어갈 뻔! — 웃겨서 숨 넘어갈 뻔할 때",
         "Stop, stop—I'm dying laughing!", "그만, 그만—웃겨서 숨 넘어갈 것 같아!"),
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
nos = [e["no"] for e in eps]
span = f"{min(nos)}~{max(nos)}" if len(eps) > 1 else f"{nos[0]}"
with open(os.path.join(root, "data.js"), "w", encoding="utf-8") as f:
    f.write(f"// 그림영어 쇼츠 {span}회 · {len(items)}개 표현 (2026-12-29 갱신)\n")
    f.write("window.GAME_DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")

# 정리 문서
doc_dir = "/workspace/documents/grim-english"
md = [f"# 그림영어 쇼츠 {span}회 표현 정리", "",
      f"- 채널: 그림영어 (@GRIM_ENG) · 총 {len(eps)}회 · {len(items)}개 표현",
      "- 게임: https://sangja8412-lang.github.io/grim-english-game/", ""]
for e in eps:
    md.append(f"## {e['no']}회 · {e['topic']} {e['emoji']}")
    md.append(f"- 영상: {e['yt']}")
    for s, x in enumerate(e["expressions"], 1):
        md.append(f"{s}. **{x['en']}** — {x['ko']}")
        md.append(f"   - {x['ex_en']} ({x['ex_ko']})")
    md.append("")
if os.path.isdir(doc_dir):
    doc_name = f"그림영어_{min(nos)}-{max(nos)}회_표현정리.md" if len(eps) > 1 else f"그림영어_{nos[0]}회_표현정리.md"
    with open(os.path.join(doc_dir, doc_name), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

print("episodes", len(eps), "items", len(items))
