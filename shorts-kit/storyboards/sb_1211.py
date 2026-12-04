"""1211 ドル円15分足(11/21〜11/24)の絵コンテ。デザインはテクニカル動画 1022 v15(PLAYBOOK 4.9987)。
元: ユーザーのリプレイ録画(6分40秒・無音)と高画質スクリーンショット 13枚(IMG_9124〜9137)。座標は各スクショの画素。"""
import sys
sys.argv = ["x"]
sys.path.insert(0, "/home/user/-/shorts-kit")
import chart_short as cs
from PIL import Image, ImageDraw, ImageFont

SRC = "/home/user/-/output/src_1211/pics/IMG_{}.png"
OUT = "/home/user/-/output/sb_1211"
W, H, PANEL_Y, PANEL_H = 1080, 1920, 940, 780
FH = "/home/user/-/shorts-kit/fonts/ShipporiMincho-ExtraBold.ttf"
FM = "/home/user/-/shorts-kit/fonts/ShipporiMincho-Medium.ttf"
cs.BG = (255, 255, 255)
INK, RED, BLUE, GREEN = (16, 18, 20), (150, 34, 32), (31, 104, 176), (24, 140, 84)
_f = {}


def F(s, p=FH):
    if (p, s) not in _f:
        _f[p, s] = ImageFont.truetype(p, s)
    return _f[p, s]


def pic(n, cx, cy, w):
    """スクショ n を中心(cx,cy)・幅 w で切り抜き、帯いっぱいに。戻り値: 画素→画面の変換"""
    src = Image.open(SRC.format(n)).convert("RGB")
    h = w * PANEL_H / W
    box = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    canvas = Image.new("RGB", src.size, (255, 255, 255))
    canvas.paste(src, (0, 0))
    def put(im):
        crop = canvas.crop(box).resize((W, PANEL_H), Image.LANCZOS)
        im.paste(crop, (0, PANEL_Y), cs.edge_mask())
    s = W / w
    return put, (lambda x, y: ((x - box[0]) * s, PANEL_Y + (y - box[1]) * s))


def shot(n, cx, cy, w, tate, marks=(), size=80):
    def f(im):
        put, P = pic(n, cx, cy, w)
        put(im)
        d = ImageDraw.Draw(im)
        for m in marks:
            k = m[0]
            if k == "dot":
                x, y = P(*m[1]); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=m[3], outline=(255, 255, 255), width=4)
                d.text((x - 26, y - 34), m[2], font=F(40), anchor="rm", fill=m[3], stroke_width=6, stroke_fill=(255, 255, 255))
            elif k == "ring":
                x, y = P(*m[1]); d.ellipse((x - 44, y - 44, x + 44, y + 44), outline=RED, width=8)
            elif k == "arrow":
                (x0, y0), (x1, y1) = P(*m[1]), P(*m[2]); d.line((x0, y0, x1, y1), fill=m[3], width=9)
                d.ellipse((x1 - 11, y1 - 11, x1 + 11, y1 + 11), fill=m[3])
            elif k == "label":
                x, y = P(*m[1]); d.text((x, y), m[2], font=F(44), anchor="mm", fill=m[3], stroke_width=7, stroke_fill=(255, 255, 255))
            elif k == "line":
                (x0, y0), (x1, y1) = P(*m[1]), P(*m[2]); d.line((x0, y0, x1, y1), fill=m[3], width=7)
        cs.draw_tate(im, tate, F(size), INK, 99, "right", y_top=540)
    return f


def end_card(im):
    d = ImageDraw.Draw(im)
    d.text((540, 760), "保存して、次のトレードで試す", font=F(64), anchor="mm", fill=BLUE)
    for n, l in enumerate(["教育目的であり、金融・投資助言では", "ありません。取引判断はご自身で", "行ってください。"]):
        d.text((540, 930 + n * 84), l, font=F(52), anchor="mm", fill=INK)


def summary(im):
    d = ImageDraw.Draw(im)
    d.multiline_text((50, 560), "① 急落の底では買わない\n② 短期リボンが75EMAを上に抜ける\n③ 抵抗帯が支えに変わる\n④ 押し目の切り下げラインを抜けたら買い\n⑤ 上がっていくチャネルの上限で決済",
                     font=F(40), fill=INK, spacing=14)
    put, P = pic("9136", 2050, 640, 1300)   # 9137 は TP/SL の pips が写るので使わない
    put(im)
    d.text((W - 60, 1700), "模式図(本番は値動きをなぞる+リボン)", font=F(28, FM), anchor="rm", fill=(90, 96, 104))


CUTS = [
    (2.6, shot("9124", 2330, 760, 520, "急落の後\n底で\n買うと…", [("dot", (2490, 878), "もし買ったら", RED)], 92),
     "【冒頭・ネガティブ訴求】11/21 3:14。急落の途中の底に「もし買ったら」(1022 と同じ型)"),
    (2.4, shot("9125", 2380, 820, 560, "さらに\n下がる", [("dot", (2490, 878), "", RED), ("arrow", (2495, 890), (2505, 980), RED)]),
     "11/21 5:14。地続きで右へ。買った所からさらに下へ"),
    (2.0, shot("9126", 2150, 620, 1150, "待てる人は\nここが違う"), "1.5倍速で 11/23 11:14 まで流して引く"),
    (3.0, shot("9127", 2330, 700, 600, "短期リボンが\n75EMAを\n上に抜ける", [("ring", (2475, 768))]),
     "11/23 12:59。赤丸=短期リボンが75EMA(黄の線)を上に抜けた所 ※赤丸の意味は推測・要確認"),
    (3.0, shot("9128", 2200, 740, 900, "下げの途中の\n安値・高値に\n抵抗帯", [("label", (2000, 700), "抵抗帯", BLUE)]),
     "抵抗帯(158.97 付近)を引く。下げの途中で止まった所"),
    (3.0, shot("9129", 2300, 760, 700, "押し目に\n切り下げ\nライン"), "11/23 14:59。抵抗帯の上で押し目、切り下げラインを引く"),
    (3.0, shot("9130", 2330, 760, 600, "抵抗帯が\n支えに", [("label", (2380, 860), "支え", GREEN)]),
     "11/23 15:29。赤い矢印=抵抗帯まで押して支えられた所(レジサポ転換)"),
    (3.0, shot("9133", 2350, 820, 650, "切り下げ\nラインを\n抜けたら\n買い", ()),
     "11/23 22:59。ラインを抜けて上へ ※買った足の位置は要確認(青い点は位置が分かってから)"),
    (3.0, shot("9132", 2150, 720, 1100, "決済は\n上がっていく\nチャネル"), "安値を結んだ線と平行な線(真ん中に点線)"),
    (3.0, shot("9136", 2330, 600, 800, "上限に\nタッチで\n決済", [("ring", (2490, 410))]), "11/24 1:29。赤のチェック=チャネル上限にタッチ"),
    (7.0, summary, "まとめの模式図(1022 と同じ・段階ごとに描く・短期/長期リボン必須)"),
    (2.0, end_card, "保存の画面(① と同じ形)"),
]

TW, TH = 300, 533
cols = 6
rows = (len(CUTS) + cols - 1) // cols
b = Image.new("RGB", (cols * (TW + 16) + 20, 140 + rows * (TH + 170)), (236, 238, 240))
bd = ImageDraw.Draw(b)
bd.text((20, 20), "1211 ドル円15分足 11/21〜11/24: 急落の底で買わず、レジサポ転換+ライン抜けで買い、チャネルで決済", font=F(32), fill=INK)
total = sum(c[0] for c in CUTS)
bd.text((20, 72), f"計 {total:.1f} 秒・{len(CUTS)}カット・デザインは 1022 v15(白地・チャート大・右上の縦書き・地続き)・声は VOICEVOX 予定", font=F(26), fill=RED)
t0 = 0
for k, (dur, fn, why) in enumerate(CUTS):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    fn(im)
    im.save(f"{OUT}/cut{k+1:02d}.png")
    x, y = 20 + (k % cols) * (TW + 16), 140 + (k // cols) * (TH + 170)
    b.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
    cap = f"#{k+1} {t0:.1f}〜{t0+dur:.1f}秒\n{why}"
    lines = []
    for para in cap.split("\n"):
        cur = ""
        for ch in para:
            if F(19, FM).getlength(cur + ch) > TW:
                lines.append(cur); cur = ""
            cur += ch
        lines.append(cur)
    bd.multiline_text((x, y + TH + 8), "\n".join(lines[:6]), font=F(19, FM), fill=INK, spacing=3)
    t0 += dur
b.save(f"{OUT}/board_1211_v1.png")
print(total)
