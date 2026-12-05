"""v9 のカメラ(v8 のエントリー位置と文言を直した版)。v8 のカメラ(2026-12-05 ユーザー指摘「カメラ演出はする時としない時のメリハリを。画面内をフラフラ動いて酔いそう」)。
動かすのは意味のある 4 か所だけ。それ以外のカットは止める(rect_end = rect)。
  0 冒頭: 引き → 急落の底へ寄る(v7 のまま)
  2 「売ってもダメなら」: 寄り → 引き(問いを全体で見せる)
  9 チャートが進む: 引きのまま、出てくる足に合わせて横へ送る(縮尺は変えない)
 10 「引き直す」: 引き → 決済の所へ寄る
決め手(買い・決済)は止めた画面で一瞬寄る(punch)。
止める画面は、そのカットで出る素材(ローソク足・移動平均線・抵抗帯)が上下で切れない範囲で一番寄り、
素材の右端が画面の x=RIGHT に来るように置く(右に縦書きを並べるため。ユーザー指定の位置関係)。"""
import sys, json, os
import numpy as np
sys.argv = ['x']; sys.path.insert(0, '/home/user/-/shorts-kit')
import chart_short as C

SRC, DST = '/home/user/-/shorts-kit/scripts/fx_usdjpy_1121_v8.json', '/home/user/-/shorts-kit/scripts/fx_usdjpy_1121_v9.json'
RIGHT, MARGIN = 700, 0.10
sc = json.load(open(SRC))
C.BG = tuple(sc['bg']); C.PANEL_Y = sc['panel_y']; C.FPS = 60
ch = C.Charts('/home/user/-/output/fx_1121/assets', sc.get('look'))
S = sc['shots']


def content_right(s):
    if s.get('reveal'):
        return s['reveal']['x'][1]
    xs, _, _ = C.candle_extent(sc, ch, s['pic'])
    return xs.max()


def view(idx, w=1300.0):
    """カット idx(複数)を 1 つの止めた画面で見せる。"""
    xr = max(content_right(S[i]) for i in idx)
    for _ in range(30):
        cx = xr - w * RIGHT / C.W + w / 2
        tops, bots = [], []
        for i in idx:
            xs, tp, bt = C.candle_extent(sc, ch, S[i]['pic'])
            sel = (xs >= cx - w / 2) & (xs <= xr)
            tops.append(tp[sel].min()); bots.append(bt[sel].max())
        top, bot = min(tops), max(bots)
        need = (bot - top) / (1 - 2 * MARGIN)
        h = w * C.PANEL_H / C.W
        if need <= h:
            return [round(float(cx), 1), round(float((top + bot) / 2), 1), round(float(w), 1)]
        w = need * C.W / C.PANEL_H * 1.01
    raise SystemExit('no fit')


# エントリー → チャネル → チャートが進む → 下抜け の順(2026-12-05 ユーザー指摘)
# エントリーは 9130 の赤矢印の足(基準 x≈2178・9130 の最後の足)。ユーザー指摘「赤矢印のところでエントリー。切り下げラインを抜けたのはここ」
# 9131 は同じ時点で逆三尊チャネルを引いた画像。そのあと 9133n(チャネルを消した 9133)で足を進め、チャネルの線は 9133 から重ねる
for k in ('reveal', 'lines_from'):
    S[7].pop(k, None); S[8].pop(k, None)
S[7].update(pic='9130', punch=[0.8])
S[7]['note'] = '11/23。赤矢印の足で切り下げラインを上に抜けてエントリー(ユーザー指定)。前のカットと同じ画面で止め、一瞬寄る'
S[8].update(pic='9131', trans='wipe', tate='決済は\n逆三尊チャネル')
S[8]['note'] = 'エントリーした時点で逆三尊チャネルを引く(9131・足はまだ進めない)。文言はユーザー指定「上昇チャネルじゃなくて逆三尊チャネル」'
S[9].update(pic='9133n', reveal={'x': [2181, 2462], 'until': 2.2}, lines_from={'pic': '9133', 't': -1.0},
            markers=[{'type': 'ring', 'x': 2412, 'y': 745.0, 'r': 34, 't': 1.75, 'color': 'red'}], punch=[1.75])
S[9]['note'] = 'チャネルを引いたあとチャートが進み、最初のチャネルの下の線を足が下に抜けた所(赤丸)'
for st in S[12]['steps']['stages']:
    st['name'] = st['name'].replace('決済は上昇チャネル', '決済は逆三尊チャネル')

A = view([1], 1300)                  # 寄り(底で売った所)
B = view([3, 4, 5, 6], 2000)         # 引き(全体の流れ)。寄りとの差をはっきりさせる
E = B                                # エントリーの足までは B に収まる(B は 9128 の抵抗帯の線の右端まで入れてある)
F = view([9], 2000)                  # 同じ引きで、下に抜けた足まで
Cv = view([11], 1500)                # 中くらい(決済の所)
S[0]['rect_end'] = A                 # 冒頭の終わり = 次の止めた画面
S[1]['rect'] = S[1]['rect_end'] = A
S[2]['rect'], S[2]['rect_end'] = A, B
for i in (3, 4, 5, 6):
    S[i]['rect'] = S[i]['rect_end'] = B
S[7]['rect'] = S[7]['rect_end'] = E      # 止めた画面で足を出す
S[8]['rect'] = S[8]['rect_end'] = E      # チャネルを引く間は止める
S[9]['rect'], S[9]['rect_end'] = E, F    # チャートが進む分だけ横へ送る
S[10]['rect'], S[10]['rect_end'] = F, Cv # 引き直す: 決済の所へ寄る
S[11]['rect'] = S[11]['rect_end'] = Cv
S[12]['steps']['title_y'] = 405     # 模式図の見出しを図のすぐ上に(ユーザー指摘 2026-12-05)
print('A', A, 'B', B, 'E', E, 'F', F, 'C', Cv)

out = ["{"]; keys = list(sc)
for i, k in enumerate(keys):
    end = "," if i < len(keys) - 1 else ""
    if k == "shots":
        out.append(' "shots": ['); out.append(",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in S)); out.append(" ]" + end)
    else:
        out.append(" " + json.dumps(k) + ": " + json.dumps(sc[k], ensure_ascii=False) + end)
out.append("}")
open(DST, 'w').write("\n".join(out) + "\n")
