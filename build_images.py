#!/usr/bin/env python3
"""그림영어 웹게임용 삽화(정사각 720x720)와 카드뉴스용 4:5 컷을 만든다."""
from PIL import Image
import os, sys

WS = "/workspace"
OUT = os.path.join(WS, "work/grim-english-game/img")
CARD = os.path.join(WS, "work/grim-english-game/card-src")
os.makedirs(OUT, exist_ok=True)
os.makedirs(CARD, exist_ok=True)

SRC = {
    1: ("frame", "/workspace/tmp/e01_s%d.png"),
    2: ("cut", "/workspace/work/grim02/cut%d_stage%d.png"),
    3: ("cut", "/workspace/work/grim03/cut%d_stage%d.png"),
    4: ("cut", "/workspace/work/grim04/cut%d_stage%d.png"),
    5: ("cut", "/workspace/work/grim05/cut%d_stage%d.png"),
    6: ("cut", "/workspace/work/grim06/cut%d_stage%d.png"),
    7: ("cut", "/workspace/work/grim07/cut%d_stage%d.png"),
    8: ("cut", "/workspace/work/grim08/cut%d_stage%d.png"),
    9: ("cut", "/workspace/work/grim09/cut%d_stage%d.png"),
    10: ("cut", "/workspace/work/grim10/cut%d_stage%d.png"),
    11: ("cut", "/workspace/work/grim11/cut%d_stage%d.png"),
    12: ("cut", "/workspace/work/grim12/cut%d_stage%d.png"),
    13: ("cut", "/workspace/work/grim13/cut%d_stage%d.png"),
    14: ("frame", "/workspace/tmp/e14_s%d.png"),
    15: ("cut", "/workspace/work/grim15i/cut%d_stage%d.png"),
    16: ("cut", "/workspace/work/grim16/cut%d_stage%d.png"),
    17: ("cut", "/workspace/work/grim17/cut%d_stage%d.png"),
    18: ("cut", "/workspace/work/grim18/cut%d_stage%d.png"),
    19: ("cut", "/workspace/work/grim19/cut%d_stage%d.png"),
    20: ("cut", "/workspace/work/grim20/cut%d_stage%d.png"),
    21: ("cut", "/workspace/work/grim21/cut%d_stage%d.png"),
    22: ("cut", "/workspace/work/grim22/cut%d_stage%d.png"),
    23: ("cut", "/workspace/work/grim23/cut%d_stage%d.png"),
    24: ("cut", "/workspace/work/grim24/cut%d_stage%d.png"),
    25: ("cut", "/workspace/work/grim25/cut%d_stage%d.png"),
    26: ("cut", "/workspace/work/grim26/cut%d_stage%d.png"),
    27: ("cut", "/workspace/work/grim27/cut%d_stage%d.png"),
    28: ("cut", "/workspace/work/grim28/cut%d_stage%d.png"),
    29: ("cut", "/workspace/work/grim29/cut%d_stage%d.png"),
    30: ("cut", "/workspace/work/grim30/cut%d_stage%d.png"),
    31: ("cut", "/workspace/work/grim31/cut%d_stage%d.png"),
    32: ("cut", "/workspace/work/grim32/cut%d_stage%d.png"),
    33: ("cut", "/workspace/work/grim33/cut%d_stage%d.png"),
    34: ("cut", "/workspace/work/grim34/cut%d_stage%d.png"),
    35: ("cut", "/workspace/work/grim35/cut%d_stage%d.png"),
    36: ("cut", "/workspace/work/grim36/cut%d_stage%d.png"),
    37: ("cut", "/workspace/work/grim37/cut%d_stage%d.png"),
    38: ("cut", "/workspace/work/grim38/cut%d_stage%d.png"),
}

# 33~38회는 컷마다 인물 높이가 달라 정사각 크롭의 top_frac을 따로 잡는다.
# (기본 0.0 = 위쪽 기준. 34회 1단계·37회 1단계·38회 전 단계는 인물이 아래쪽이라 아래로 내림)
CROP = {
    (34, 1): 0.075,
    (37, 1): 0.030,
    (38, 1): 0.208,
    (38, 2): 0.186,
    (38, 3): 0.223,
}

# 이미 있는 삽화는 덮어쓰지 않는다(1~21회 원본 보존, 22회 이후만 새로 생성). --force로 전체 재생성.
# 33~38회는 cut2~4(1·2·3단계) 원본을 756×1344 → 정사각 720×720 JPEG(품질 84)로 저장.
FORCE = "--force" in sys.argv


def square(im, top_frac=0.0):
    w, h = im.size
    side = min(w, h)
    y = int(h * top_frac) if h > w else 0
    y = min(y, h - side)
    x = (w - side) // 2
    return im.crop((x, y, x + side, y + side))


def four_five(im, top_frac=0.02):
    w, h = im.size
    th = int(w * 5 / 4)
    y = int(h * top_frac)
    y = min(y, h - th)
    return im.crop((0, y, w, y + th))


for ep, (kind, pat) in SRC.items():
    for s in (1, 2, 3):
        out_path = os.path.join(OUT, f"e{ep:02d}-{s}.jpg")
        if os.path.exists(out_path) and not FORCE:
            continue
        path = pat % (s,) if kind == "frame" else pat % (s + 1, s)
        if not os.path.exists(path):
            print("MISSING", path); sys.exit(1)
        im = Image.open(path).convert("RGB")
        sq = square(im, CROP.get((ep, s), 0.0)).resize((720, 720), Image.LANCZOS)
        sq.save(os.path.join(OUT, f"e{ep:02d}-{s}.jpg"), quality=84, optimize=True)
        if ep == 21:
            ff = four_five(im).resize((1100, 1375), Image.LANCZOS)
            ff.save(os.path.join(CARD, f"e21-{s}.jpg"), quality=90, optimize=True)

# 21회 훅(표지용)
hook = Image.open("/workspace/work/grim21/cut1_hook.png").convert("RGB")
four_five(hook).resize((1100, 1375), Image.LANCZOS).save(os.path.join(CARD, "e21-hook.jpg"), quality=90, optimize=True)
square(hook).resize((720, 720), Image.LANCZOS).save(os.path.join(OUT, "e21-hook.jpg"), quality=84, optimize=True)

# 몽타주(검수용)
files = [f"e{ep:02d}-{s}.jpg" for ep in sorted(SRC) for s in (1, 2, 3)]
cell = 120
cols = 9
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell, rows * (cell + 14)), "white")
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(os.path.join(OUT, f)).resize((cell, cell))
    x, y = (i % cols) * cell, (i // cols) * (cell + 14)
    sheet.paste(im, (x, y))
    d.text((x + 3, y + cell + 1), f[:-4], fill="black")
sheet.save("/workspace/tmp/game_montage.jpg", quality=80)
print("ok", len(files), "files")
