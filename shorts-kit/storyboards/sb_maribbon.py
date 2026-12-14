"""nori 入口動画「MAribbon とは」の絵コンテ v1(2026-12-05)。

方針(ユーザーと決めたこと 2026-12-05):
- MAribbon を知らない人向けの入口動画。名前は途中で出す(困りごと → 答え)
- 見ている人の疑問の順(PLAYBOOK 4.9986)。図解ネオン白版(4.861・4.9987)
- 中身は書籍 p.45〜47(帯の組み合わせと色)・p.59〜60(横に交差 = レンジ、中では何もしない)だけ
- 「長い帯が黄色なら買いだけ」は本に同じ記述が無いため削った
- チャートは値動きの形を見せる模式(価格・数字は無し)。移動平均は模式の値動きから計算
"""
import sys
sys.path.insert(0, "/home/user/-/shorts-kit")
import numpy as np
from neon_stage import *
from PIL import Image, ImageDraw

OUT = "/home/user/-/output/sb_maribbon"
CAP_Y = 290
X0, X1, Y0, Y1 = 70, 1010, 700, 1560
YEL = (226, 160, 0)            # 黄(白地で読める濃さ)
GRN = (40, 150, 70)            # 緑(長期・下降)

# 模式の値動き: 下降 → 横ばい(レンジ) → 上昇(乱数は固定)
rng = np.random.default_rng(7)
seg = np.concatenate([np.linspace(0, -30, 260), np.linspace(-30, -45, 160),
                      -45 + 4 * np.sin(np.linspace(0, 6 * np.pi, 180)), np.linspace(-45, 5, 200)])
price = seg + np.cumsum(rng.normal(0, 0.35, seg.size)) * 0.3


def sma(a, n):
    return np.convolve(a, np.ones(n) / n, "full")[:a.size] * 0 + np.array([a[max(0, i - n + 1):i + 1].mean() for i in range(a.size)])


def ema(a, n):
    k, o = 2 / (n + 1), np.empty_like(a)
    o[0] = a[0]
    for i in range(1, a.size):
        o[i] = a[i] * k + o[i - 1] * (1 - k)
    return o


S20, S40, E75, S200 = sma(price, 20), sma(price, 40), ema(price, 75), sma(price, 200)
A = 220                                       # ここから表示(200 本の平均がそろってから)
VIS = slice(A, price.size)
lo, hi = min(price[VIS].min(), S200[VIS].min()) - 2, max(price[VIS].max(), S200[VIS].max()) + 2
RANGE = (420 - A, 600 - A)                    # レンジの区間(表示の何本目〜)


def px(i):
    return X0 + (X1 - X0) * i / (price.size - A - 1)


def py(v):
    return Y1 - (Y1 - Y0) * (v - lo) / (hi - lo)


def pts(a):
    return [(px(i), py(v)) for i, v in enumerate(a[VIS])]


def band(im, a, b, up_col, dn_col, alpha=0.30):
    """2 本の線の間を塗る。向き(速い線の傾き)で色を変える。"""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    av, bv = a[VIS], b[VIS]
    for i in range(av.size - 1):
        col = up_col if av[min(i + 6, av.size - 1)] >= av[i] else dn_col
        d.polygon([(px(i), py(av[i])), (px(i + 1), py(av[i + 1])), (px(i + 1), py(bv[i + 1])), (px(i), py(bv[i]))],
                  fill=col + (int(255 * alpha),))
        d.line([(px(i), py(av[i])), (px(i + 1), py(av[i + 1]))], fill=col + (255,), width=4)
        d.line([(px(i), py(bv[i])), (px(i + 1), py(bv[i + 1]))], fill=col + (255,), width=4)
    im.paste(Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB"))


def frame(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((X0 - 30, Y0 - 50, X1 + 30, Y1 + 50), 24, fill=(255, 255, 255), outline=GRID, width=3)


def price_line(im, col=INK, w=4):
    ImageDraw.Draw(im).line(pts(price), fill=col, width=w, joint="curve")


def lines_mess(im):            # 1: 線がたくさん絡む(どれを見ればいいか分からない)
    frame(im); price_line(im)
    for a, c in [(S20, (160, 120, 200)), (S40, (90, 170, 200)), (E75, (200, 140, 90)), (S200, (120, 120, 120)),
                 (sma(price, 10), (200, 100, 140)), (sma(price, 100), (110, 160, 110))]:
        ImageDraw.Draw(im).line(pts(a), fill=c, width=4)
    sticker(im, 820, 690, "どれを見る？", col=RED, angle=-6)


def pairs(im, colored=False, which="both"):
    frame(im)
    if which in ("both", "long"):
        band(im, E75, S200, YEL if colored else SUB, GRN if colored else SUB, 0.25)
    if which in ("both", "short"):
        band(im, S20, S40, RED if colored else SUB, BLUE if colored else SUB, 0.30)
    price_line(im)


def names(im):
    pairs(im)
    d = ImageDraw.Draw(im)
    i, j = 700 - A, 690 - A
    sticker(im, 330, 1450, "短い帯 20と40", col=INK, angle=-4)
    arrow(im, 470, 1410, px(560 - A), py(S20[560]) + 20, INK)
    sticker(im, 760, 1520, "長い帯 75と200", col=SUB, angle=-4)
    arrow(im, 800, 1480, px(720 - A), py(S200[720]) + 10, SUB)


def short_col(im):
    pairs(im, True, "short")
    sticker(im, 870, 760, "上向き＝赤", col=RED, angle=-6)
    sticker(im, 330, 1120, "下向き＝青", col=BLUE, angle=-6)


def long_col(im):
    pairs(im, True, "long")
    sticker(im, 870, 1000, "上昇＝黄", col=YEL, angle=-6)
    sticker(im, 300, 760, "下降＝緑", col=GRN, angle=-6)


def range_cut(im):
    pairs(im, True, "short")
    d = ImageDraw.Draw(im)
    x0, x1 = px(RANGE[0]), px(RANGE[1])
    seg_ = price[A + RANGE[0]:A + RANGE[1]]
    y0, y1 = py(seg_.max()) - 30, py(seg_.min()) + 30
    glow(im, lambda dd, c: dd.rectangle((x0, y0, x1, y1), outline=c, width=6), RED, 10, 0.3)
    sticker(im, (x0 + x1) / 2, y0 - 70, "何もしない", col=RED, angle=-6)


def summary(im):
    header(im, "まとめ", y=200)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 560, 990, 1180), 36, fill=(232, 248, 242), outline=GREEN, width=6)
    d.text((540, 640), "MAribbon の見方", font=F(46), anchor="mm", fill=INK)
    for n, it in enumerate(["① 線は2本ずつ帯で見る", "② 色で向きを見る", "　 短い帯 赤↑ 青↓", "　 長い帯 黄↑ 緑↓", "③ 横に絡んだら休む"]):
        d.text((150, 760 + n * 92), it, font=F(52), anchor="lm", fill=GREEN)


def end_card(im):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(255, 255, 255))
    d.text((540, 760), "保存して、次のトレードで試す", font=F(64), anchor="mm", fill=(31, 104, 176))
    for n, l in enumerate(["教育目的であり、金融・投資助言では", "ありません。取引判断はご自身で", "行ってください。"]):
        d.text((540, 930 + n * 84), l, font=F(52), anchor="mm", fill=INK)


def cut(head=None, cap=None, final=False, ttl=None, draw=None):
    def f(im):
        if draw:
            draw(im)
        if head:
            header(im, head, y=200)
        if cap:
            caption(im, cap, y=CAP_Y, final=final)
        if ttl:
            title(im, ttl, y=170, size=96)
    return f


# (秒, 絵, 見ている人の頭の中 / なぜこのカット, 根拠)
CUTS = [
    (2.6, cut(ttl="移動平均線、\n{何本も}引いて\n迷ってない？", draw=lines_mess),
     "【入口】知らない人でも引っかかる悩み。「あ、俺かも」", "なし(問いかけ・要承認)"),
    (3.0, cut("結論", "線は2本ずつ\n「帯」で見る", draw=pairs),
     "「じゃあどうするの？」への答えを先に", "p.45〜47"),
    (3.4, cut("MAribbon とは", "短い帯＝20と40\n長い帯＝75と200", draw=names),
     "「どの線？」→ ここで初めて名前", "p.45〜47(20SMA・40SMA/75EMA・200SMA)"),
    (3.4, cut("色の意味①", "短い帯は\n上向き赤・下向き青", draw=short_col),
     "「色は何？」短い帯", "p.47(照合済み)"),
    (3.4, cut("色の意味②", "長い帯は\n上昇が黄・下降が緑", draw=long_col),
     "「長い方は？」長い帯", "p.47(照合済み)"),
    (3.4, cut("入らない時", "短い帯が横に絡んだら\nレンジ。何もしない", draw=range_cut),
     "「いつ使っちゃダメ？」", "p.59〜60"),
    (3.0, summary, "持ち帰る3つ(保存する理由)", "上のまとめ"),
    (2.0, end_card, "保存の画面(決定済みの形)", "-"),
]


def board():
    TW, TH, cols = 300, 533, 4
    rows = (len(CUTS) + cols - 1) // cols
    b = Image.new("RGB", (cols * (TW + 20) + 20, 150 + rows * (TH + 190)), (236, 238, 240))
    bd = ImageDraw.Draw(b)
    bd.text((20, 20), "nori 入口動画「MAribbon とは」絵コンテ v1(図解ネオン白版)", font=F(32), fill=INK)
    total = sum(c[0] for c in CUTS)
    bd.text((20, 72), f"計 {total:.1f} 秒・{len(CUTS)}カット・チャートは形だけの模式(価格なし)・文言はすべて要承認", font=F(24), fill=RED)
    t0 = 0
    for k, (dur, fn, why, src) in enumerate(CUTS):
        im = background(); fn(im)
        im.save(f"{OUT}/cut{k+1}.png")
        x, y = 20 + (k % cols) * (TW + 20), 150 + (k // cols) * (TH + 190)
        b.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
        cap = f"#{k+1} {t0:.1f}〜{t0+dur:.1f}秒\n{why}\n根拠 {src}"
        lines = []
        for para in cap.split("\n"):
            cur = ""
            for ch in para:
                if F(19, F_MED).getlength(cur + ch) > TW:
                    lines.append(cur); cur = ""
                cur += ch
            lines.append(cur)
        bd.multiline_text((x, y + TH + 8), "\n".join(lines[:7]), font=F(19, F_MED), fill=INK, spacing=3)
        t0 += dur
    b.save(f"{OUT}/board_v1.png")
    print(total, b.size)


board()
