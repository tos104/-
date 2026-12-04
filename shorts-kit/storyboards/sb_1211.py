"""1211 ドル円15分足(11/21〜11/24)の絵コンテ。デザインはテクニカル動画 1022 v15(PLAYBOOK 4.9987)。
元: ユーザーのリプレイ録画(6分40秒・無音)と高画質スクリーンショット 13枚(IMG_9124〜9137)。座標は各スクショの画素。"""
import sys
sys.argv = ["x"]
sys.path.insert(0, "/home/user/-/shorts-kit")
import chart_short as cs
from PIL import Image, ImageDraw, ImageFont

SRC = "/home/user/-/output/src_1211/pics/IMG_{}.png"
OUT = "/home/user/-/output/sb_1211"
W, H, PANEL_Y, PANEL_H = 1080, 1920, 680, 568   # 縦書き(上 300〜675)と重ねず、下はセーフゾーンの 1248 まで
SAFE = (48, 288, 888, 1248)   # 左・上・右・下(Socialync の 1080x1920 の値。最も厳しい)
FH = "/home/user/-/shorts-kit/fonts/ShipporiMincho-ExtraBold.ttf"
FM = "/home/user/-/shorts-kit/fonts/ShipporiMincho-Medium.ttf"
cs.BG = (255, 255, 255)
INK, RED, BLUE, GREEN = (16, 18, 20), (150, 34, 32), (31, 104, 176), (24, 140, 84)
cs.PANEL_H = PANEL_H      # 帯の高さに合わせて、上下をぼかすマスクを作り直す
_f = {}


def F(s, p=FH):
    if (p, s) not in _f:
        _f[p, s] = ImageFont.truetype(p, s)
    return _f[p, s]


def pic(n, cx, cy, w):
    """スクショ n を中心(cx,cy)・幅 w で切り抜き、帯いっぱいに。戻り値: 画素→画面の変換"""
    src = Image.open(SRC.format(n)).convert("RGB")
    cx += w * 0.18          # 見せたい所(最新の足)をボタン列(右 192px)より左に置く
    h = w * PANEL_H / W
    box = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    canvas = Image.new("RGB", src.size, (255, 255, 255))
    canvas.paste(src, (0, 0))
    ImageDraw.Draw(canvas).rectangle((2680, 0, src.width, src.height), fill=(255, 255, 255))   # 価格の目盛り
    ImageDraw.Draw(canvas).rectangle((0, 0, src.width, 110), fill=(255, 255, 255))            # 上の日時・メニュー
    ImageDraw.Draw(canvas).rectangle((0, 1060, src.width, src.height), fill=(255, 255, 255))  # 時間の目盛り
    def put(im):
        crop = canvas.crop(box).resize((W, PANEL_H), Image.LANCZOS)
        im.paste(crop, (0, PANEL_Y), cs.edge_mask())
    s = W / w
    return put, (lambda x, y: ((x - box[0]) * s, PANEL_Y + (y - box[1]) * s))


def shot(n, cx, cy, w, tate, marks=(), size=72, color=None):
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
        cs.draw_tate(im, tate, F(size), color or INK, 99, "right", y_top=300, right_edge=SAFE[2])
    return f


def end_card(im):
    d = ImageDraw.Draw(im)
    d.text((540, 760), "保存して、次のトレードで試す", font=F(64), anchor="mm", fill=BLUE)
    for n, l in enumerate(["教育目的であり、金融・投資助言では", "ありません。取引判断はご自身で", "行ってください。"]):
        d.text((540, 930 + n * 84), l, font=F(52), anchor="mm", fill=INK)


def summary(im, k=1.0):
    """まとめの模式図(1022 と同じ形): 9136 の値動き(高値と安値の真ん中)と短期・長期リボンをなぞり、抵抗帯・切り下げライン・引き直したチャネルを重ねる。"""
    import json, numpy as np
    t = json.load(open("/home/user/-/shorts-kit/storyboards/trace_1211_9136.json"))
    S = 0.68
    X = lambda x: SAFE[0] + 20 + (x - 1300) * S
    Y = lambda y: 600 + (y - 300) * S
    def clean(pts):
        xs = np.array([p[0] for p in pts], float); ys = np.array([p[1] for p in pts], float)
        med = np.array([np.median(ys[max(0, i - 5):i + 6]) for i in range(len(ys))])
        ok = np.abs(ys - med) < 18
        g = np.arange(1306, 2490, 6)
        return g, np.convolve(np.pad(np.interp(g, xs[ok], ys[ok]), 3, mode="edge"), np.ones(7) / 7, "valid")
    hx = np.array([h[0] for h in t["hl"]], float); hm = np.array([(h[1] + h[2]) / 2 for h in t["hl"]])
    hh = np.array([h[1] for h in t["hl"]], float)
    hm = np.where(hx >= 2482, hh, hm)                      # 最後は高値(ヒゲ)でチャネル上限まで届かせる
    g = np.arange(1306, 2490, 6)
    pm = np.convolve(np.pad(np.interp(g, hx, hm), 1, mode="edge"), np.ones(3) / 3, "valid")
    CH = lambda y0: (lambda x: y0 - 0.2476 * (x - 1440))      # 9136 で実測したチャネル(上・真ん中の点線・下)
    up = CH(684)
    path = [(X(x), Y(y)) for x, y in zip(g, pm)] + [(X(2494), Y(up(2494)))]
    BUY = (2200, float(np.interp(2200, g, pm)))            # 切り下げラインを実体で上に抜けた足(録画 9136 で実測)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
    for (fa, fb, cu, cd) in [("orange", "green", (245, 215, 90, 80), (110, 205, 130, 70)), ("red", "blue", (235, 110, 100, 80), (80, 130, 230, 70))]:
        ms = t["ma_smooth"]
        ga = np.array([p[0] for p in ms[fa]], float); ya = np.array([p[1] for p in ms[fa]], float)
        gb = np.array([p[0] for p in ms[fb]], float); yb = np.array([p[1] for p in ms[fb]], float)
        A = [(X(x), Y(y)) for x, y in zip(ga, ya)]; B = [(X(x), Y(y)) for x, y in zip(gb, yb)]
        upf = ya < yb
        i = 0
        while i < len(A) - 1:
            j = i
            while j < len(A) - 1 and upf[j + 1] == upf[i]:
                j += 1
            seg = slice(i, min(len(A), j + 2))
            dl.polygon(A[seg] + B[seg][::-1], fill=cu if upf[i] else cd)
            i = j + 1
        dl.line(B, fill=cd[:3] + (255,), width=4); dl.line(A, fill=cu[:3] + (255,), width=4)
    im.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(im)
    d.rectangle((X(1480), Y(733), X(2500), Y(754)), fill=(198, 216, 236), outline=BLUE, width=3)      # 抵抗帯(9136 で実測: x 1480〜, y 733〜754)
    d.line((X(2045), Y(597), X(2273), Y(798)), fill=(90, 90, 96), width=5)                           # 切り下げライン
    for y0, dash in [(684, False), (835, True), (985, False)]:                                     # 引き直したチャネル
        f_ = CH(y0); x = 1440
        while x < 2500:
            x2 = min(2500, x + (14 if dash else 1060))
            d.line((X(x), Y(f_(x)), X(x2), Y(f_(x2))), fill=(90, 90, 96), width=4)
            x += 26 if dash else 1060
    d.line(path, fill=INK, width=5, joint="curve")
    # 点と文字は一番手前に(読みやすいよう白いふち)
    bx, by = X(BUY[0]), Y(BUY[1])
    d.ellipse((bx - 13, by - 13, bx + 13, by + 13), fill=BLUE, outline=(255, 255, 255), width=3)
    ex, ey = X(2494), Y(up(2494))
    d.ellipse((ex - 13, ey - 13, ex + 13, ey + 13), fill=GREEN, outline=(255, 255, 255), width=3)
    kw = dict(stroke_width=6, stroke_fill=(255, 255, 255))
    d.text((bx, by - 22), "買い", font=F(34), anchor="mb", fill=BLUE, **kw)
    d.text((ex - 20, ey - 10), "決済", font=F(34), anchor="rb", fill=GREEN, **kw)
    d.text((X(1490), Y(760)), "抵抗帯→支え", font=F(32), fill=BLUE, **kw)
    d.multiline_text((SAFE[0] + 20, 300), "① 急落の底では買わない\n② 短期リボンが75EMAを上に抜ける\n③ 抵抗帯が支えに変わる\n④ 切り下げラインを抜けたら買い\n⑤ 下に抜けたらチャネルを引き直す\n⑥ 引き直した上限で決済",
                     font=F(34), fill=INK, spacing=12)
    d.text((SAFE[2], 1230), "模式図", font=F(28, FM), anchor="rm", fill=(90, 96, 104))



CUTS = [
    (2.6, shot("9124", 2330, 760, 520, "急落の後\n底で\n買うと…", [("dot", (2490, 878), "もし買ったら", RED)], 88, RED),
     "【冒頭・ネガティブ訴求】11/21 3:14。急落の途中の底に「もし買ったら」(1022 と同じ型)"),
    (2.4, shot("9125", 2380, 820, 560, "さらに\n下がる", [("dot", (2490, 878), "", RED), ("arrow", (2495, 890), (2505, 980), RED)]),
     "11/21 5:14。地続きで右へ。買った所からさらに下へ"),
    (2.0, shot("9126", 2150, 620, 1150, "待てる人は\nここが違う"), "1.5倍速で 11/23 11:14 まで流して引く"),
    (3.0, shot("9127", 2330, 700, 600, "短期\nリボンが\n75EMA\n上抜け", [("ring", (2475, 768))]),
     "11/23 12:59。赤丸=短期リボンが75EMA(黄の線)を上に抜けた所 ※赤丸の意味は推測・要確認"),
    (3.0, shot("9128", 2200, 740, 900, "止まった\n所に\n抵抗帯", [("label", (2000, 700), "抵抗帯", BLUE)]),
     "抵抗帯(158.97 付近)を引く。下げの途中で止まった所"),
    (3.0, shot("9129", 2300, 760, 700, "押し目に\n切り下げ\nライン"), "11/23 14:59。抵抗帯の上で押し目、切り下げラインを引く"),
    (3.0, shot("9130", 2330, 760, 600, "抵抗帯が\n支えに", [("label", (2380, 860), "支え", GREEN)]),
     "11/23 15:29。赤い矢印=抵抗帯まで押して支えられた所(レジサポ転換)"),
    (3.0, shot("9133", 2350, 820, 650, "切り下げ\nラインを\n抜けたら\n買い", ()),
     "11/23 22:59。ラインを抜けて上へ ※買った足の位置は要確認(青い点は位置が分かってから)"),
    (3.0, shot("9132", 2150, 720, 1100, "決済は\n上昇\nチャネル"), "安値を結んだ線と平行な線(真ん中に点線)"),
    (3.0, shot("9133", 2330, 800, 700, "下に\n抜けたら\n角度が\n変わった", [("ring", (2490, 745))]),
     "11/23 22:59。最初のチャネルの下の線をローソク足が下に抜けた(赤丸)"),
    (3.0, shot("9135", 2150, 720, 1100, "チャネルを\n引き直す"), "11/23 22:59。下の線の角度を変えて引き直したチャネル(録画 4:55〜5:05)"),
    (3.0, shot("9136", 2330, 600, 800, "引き直した\n上限に\nタッチで\n決済", [("ring", (2490, 410))]), "11/24 1:29。赤のチェック=引き直したチャネルの上限にタッチ"),
    (7.0, summary, "まとめの模式図(1022 と同じ・段階ごとに描く・短期/長期リボン必須)"),
    (2.0, end_card, "保存の画面(① と同じ形)"),
]

TW, TH = 300, 533
cols = 6
rows = (len(CUTS) + cols - 1) // cols
b = Image.new("RGB", (cols * (TW + 16) + 20, 140 + rows * (TH + 170)), (236, 238, 240))
bd = ImageDraw.Draw(b)
bd.text((20, 20), "1211 ドル円15分足 v4: 冒頭を赤字・小書き文字を縦書き字形に・チャネルの引き直し・模式図をなぞり直し・セーフゾーン(赤い枠の外は UI が重なる)", font=F(32), fill=INK)
total = sum(c[0] for c in CUTS)
bd.text((20, 72), f"計 {total:.1f} 秒・{len(CUTS)}カット・デザインは 1022 v15(白地・チャート大・右上の縦書き・地続き)・声は VOICEVOX 予定", font=F(26), fill=RED)
t0 = 0
for k, (dur, fn, why) in enumerate(CUTS):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    fn(im)
    im.save(f"{OUT}/cut{k+1:02d}.png")
    ov = im.copy(); od = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = SAFE
    for (a_, b_) in [((0, 0, W, y0), None), ((0, y1, W, H), None), ((x1, y0, W, y1), None), ((0, y0, x0, y1), None)]:
        od.rectangle(a_, fill=(255, 120, 120))
    im = Image.blend(im, ov, 0.18)
    ImageDraw.Draw(im).rectangle(SAFE, outline=(220, 60, 60), width=4)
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
b.save(f"{OUT}/board_1211_v4.png")
print(total)
