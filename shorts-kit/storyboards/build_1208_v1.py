"""fx_usdjpy_1208 v1 の台本を作る(2026-12-14 ユーザー指示「この素材でエントリーの仕方を伝えるショート」「作成動画見本(=1121 v16)のように」)。
素材 16 枚(1320x2400・USDJPY 15分足 12/8 8:59〜12/9 0:44)を 9776 の座標にそろえる(output/fx_1208/cal.json:
横は時間軸の目盛りとローソク足の重なりで実測、縦は価格の目盛り)。足は地続きで右へ伸ばす。
エントリーの根拠はユーザーの言葉: ①ダウの高値更新 ②トライアングルの抵抗帯へリテスト ③75EMA×短期MAリボン ④200SMAの抵抗抜け＝切り下げライン抜け。
覚えてほしい一文: 下への抜けはダマシもある。カットの順はチャートの時刻順(③の赤丸 15:14 → ②のリテスト 16:44)。"""
import json, sys
import numpy as np
sys.argv = ['x']; sys.path.insert(0, '/home/user/-/shorts-kit')
import chart_short as C

DST = '/home/user/-/shorts-kit/scripts/fx_usdjpy_1208_v1.json'
cal = json.load(open('/home/user/-/output/fx_1208/cal.json'))
R = cal['9776']
pics = {n: {"file": f"IMG_{n}.png", "L": v["L"], "y158": v["y158"], "ppu": v["ppu"]} for n, v in cal.items()}
T = lambda s: {"tate_side": "right", "tate_size": 80, **s}

shots = [
    T({"pic": "9784", "dur": 3.4, "tate": "トライアングルを\n下に抜けた…", "color": "red", "type": False, "tate_size": 92,
       "reveal": {"x": [560, 606], "until": 2.4},
       "markers": [{"type": "dot", "x": 603, "y": 1640, "t": 2.5, "color": "red", "text": "もし売ったら"}],
       "sfx": [["dive", 0.0, 0.45], ["whoosh", 1.6, 0.4], ["boom", 2.5, 0.5]],
       "note": "【冒頭】12/8 9:14。トライアングルと上の抵抗帯(青い箱)を見せ、トライアングルの下に抜けた足で「もし売ったら」"}),
    T({"pic": "9785", "dur": 2.4, "tate": "下への抜けは\nダマシもある", "tate_size": 92,
       "reveal": {"x": [606, 718], "until": 1.3},
       "markers": [{"type": "dot", "x": 603, "y": 1640, "t": -1.0, "color": "red"},
                   {"type": "arrow", "x": 610, "y": 1625, "x2": 712, "y2": 1375, "t": 0.9, "color": "mark"}],
       "mark": [715, 1355], "mark_t": 1.3,          # × はその時点の最新の足(2026-12-14 ユーザー指示)
       "sfx": [["swish", 0.9, 0.45], ["fail", 1.3, 0.55]],
       "note": "12:59 まで地続き。下抜けはすぐ戻り、抵抗帯の上へ(×)。覚えてほしい一文(ユーザー指定)"}),
    T({"pic": "9785", "dur": 2.4, "tate": "待てる人は\nここが違う", "type": False,
       "sfx": [["whoosh", 0.0, 0.45], ["sparkle", 0.9, 0.45]],
       "note": "引いて根拠の流れへつなぐ(2026-12-14 ユーザー指示「待てる人はここが違う ってシーンを入れて」。文言はユーザーの言葉)"}),
    T({"pic": "9782", "dur": 3.0, "tate": "①高値を\n更新",
       "reveal": {"x": [718, 778], "until": 1.2},
       "lines_from": {"pic": "9780", "t": 1.4, "wipe": 0.8},
       # 前の高値から新しい高値へ矢印(2026-12-14 ユーザーの手描き「描画つけて」)
       "markers": [{"type": "arrow", "x": 350, "y": 1290, "x2": 700, "y2": 1148, "t": 2.1, "color": "mark"}],
       "sfx": [["pop", 1.4, 0.5], ["pop", 2.0, 0.5], ["swish", 2.1, 0.45]],
       "note": "14:59。根拠① ダウの高値更新(ユーザー指定)。前の高値の「ー」→新しい高値の「ー」(9780 の印を左から出す)"}),
    T({"pic": "9787", "dur": 3.0, "tate": "②短期リボンが\n75EMAを\n上抜け",
       "tate_colors": [["短期リボン", "ma_red"], ["75EMA", "ma_yellow"]],   # 短期リボンはこの時上向き=赤
       "reveal": {"x": [778, 840], "until": 0.6},
       "sfx": [["pop", 1.0, 0.5]],
       "note": "15:14。根拠③ 75EMA×短期MAリボン(ユーザーの番号は③。時刻順でここに置く)。赤丸は素材の印"}),
    T({"pic": "9779", "dur": 3.0, "tate": "③抵抗帯に\nリテスト",
       "reveal": {"x": [786, 831], "until": 1.6},
       "callouts": [[300, 1400, "抵抗帯", "blue", 0.4]],
       # リテストの足を丸で囲む(2026-12-14 ユーザーの手描き「描画つけて」)
       "markers": [{"type": "ring", "x": 827, "y": 1452, "r": 36, "t": 1.7, "color": "mark"}],   # 大きさ・太さ・色は素材の赤丸と同じ
       "sfx": [["swish", 0.4, 0.45], ["chime", 1.7, 0.55]],
       "note": "16:44。根拠② トライアングルの抵抗帯へリテスト(ユーザー指定)。押して青い箱で止まる"}),
    T({"pic": "9778", "dur": 3.0, "tate": "④200SMAに\n切り下げライン", "tate_colors": [["200SMA", "ma_green"]],
       "reveal": {"x": [831, 943], "until": 1.5},
       "lines_from": {"pic": "9777", "t": 1.7, "wipe": 0.8},
       "sfx": [["whoosh", 1.7, 0.4]],
       "note": "20:29。根拠④ 200SMAの抵抗＝切り下げライン(ユーザー指定)。線は 9777 の線を左から引く"}),
    T({"pic": "9776", "dur": 3.0, "tate": "抜けたら\n買い",
       "reveal": {"x": [943, 975], "until": 0.8}, "punch": [1.0],
       "sfx": [["tape", 0.0, 0.4], ["chime", 1.0, 0.55]],
       "note": "20:44。赤矢印=切り下げライン(200SMA)を上に抜けてエントリー"}),
    T({"pic": "9775", "dur": 3.0, "tate": "根拠が4つ\nそろった所",
       "reveal": {"x": [975, 1071], "until": 2.0},
       "sfx": [["sparkle", 2.1, 0.55]],
       "note": "12/9 0:44。その後の上昇(金額・pips は出さない)"}),
]

sc = {
    "assets": "../../output/fx_1208/assets", "pics": pics, "ref": {"L": 0, "y158": R["y158"], "ppu": R["ppu"]},
    "pic_white": [[0, 0, 1320, 120], [1180, 0, 1320, 2400], [0, 2280, 1320, 2400]],
    "header": "", "look": "vivid", "fps": 60, "type_cps": 24, "layout": "tate", "bg": [255, 255, 255], "panel_y": 520,
    "font_head": "ShipporiMincho-ExtraBold.ttf", "font_cap": "ShipporiMincho-ExtraBold.ttf", "font_tag": "ShipporiMincho-Medium.ttf",
    "edge_fade": 6, "shots": shots,
}

# ---- カメラ(1121 v8 と同じ考え方: 止める画面は見切れない範囲で一番寄り、出ている足の右端を画面 x=700 に) ----
C.BG = (255, 255, 255); C.PANEL_Y = sc['panel_y']; C.FPS = 60; C.EDGE_FADE = 6
ch = C.Charts('/home/user/-/output/fx_1208/assets', sc.get('look'))
RIGHT, MARGIN = 700, 0.10


def view(idx, w, right=None):
    xr = right if right is not None else max(shots[i]['reveal']['x'][1] for i in idx)
    for _ in range(30):
        cx = xr - w * RIGHT / C.W + w / 2
        tops, bots = [], []
        for i in idx:
            xs, tp, bt = C.candle_extent(sc, ch, shots[i]['pic'])
            sel = (xs >= cx - w / 2) & (xs <= xr)
            tops.append(tp[sel].min()); bots.append(bt[sel].max())
        top, bot = min(tops), max(bots)
        need = (bot - top) / (1 - 2 * MARGIN)
        if need <= w * C.PANEL_H / C.W:
            return [round(float(cx), 1), round(float((top + bot) / 2), 1), round(float(w), 1)]
        w = need * C.W / C.PANEL_H * 1.01
    raise SystemExit('no fit')


W0 = view([0], 1500)              # 冒頭の引き(急落〜トライアングル)
A = view([0, 1], 800)             # 下抜け〜戻り
B = view([3, 4, 5], 1100)         # 根拠①〜③(止める)
E = view([6, 7], 1100)            # 切り下げライン〜エントリー(止める)
F = view([8], 1100)               # 結果
Z = [790.0, 1360.0, 520.0]        # ②: 短期リボンが 75EMA を抜ける所(素材の赤丸 基準 776,1371)に寄る(2026-12-14 ユーザー指示)
S = shots
S[0]['rect'], S[0]['rect_end'] = W0, A
S[1]['rect'] = S[1]['rect_end'] = A
WIDE = view([1], 2000)            # 見本(1121 v16)の「売ってもダメなら」と同じく全体に引く(幅 2000)
S[2]['rect'], S[2]['rect_end'] = A, WIDE     # 待てる人は: 引いて根拠の流れへ
S[3]['rect'], S[3]['rect_end'] = WIDE, B
S[4]['rect'], S[4]['rect_end'] = B, Z         # ②は交差に寄る
S[5]['rect'], S[5]['rect_end'] = Z, B         # ③で引き戻す
S[6]['rect'], S[6]['rect_end'] = B, E         # チャートが進む分だけ横へ
S[7]['rect'] = S[7]['rect_end'] = E
S[8]['rect'], S[8]['rect_end'] = E, F
print('W0', W0, 'A', A, 'B', B, 'E', E, 'F', F)

# ---- まとめの模式図(1121 v16 と同じ形)。値動きと MA は 9775 からなぞった線(storyboards/trace_1208.py) ----
tr = json.load(open('/home/user/-/shorts-kit/storyboards/trace_1208_9775.json'))
gx = np.arange(184, 1065, 4.0)
def rs(name):
    a = np.array(tr['ma'][name]); return [[float(x), round(float(np.interp(x, a[:, 0], a[:, 1])), 1)] for x in gx]
pa = np.array(tr['path'])
py = lambda x: round(float(np.interp(x, pa[:, 0], pa[:, 1])), 1)
seg = pa[(pa[:, 0] >= 800) & (pa[:, 0] <= 840)]
retest_x = float(seg[seg[:, 1].argmax(), 0])     # リテストの押し目(一番下)
seg = pa[(pa[:, 0] >= 700) & (pa[:, 0] <= 800)]
peak_x = float(seg[seg[:, 1].argmin(), 0])       # 新しい高値(一番上)
seg = pa[(pa[:, 0] >= 560) & (pa[:, 0] <= 640)]
low_x = float(seg[seg[:, 1].argmax(), 0])        # 下抜けの底
STG = [  # 名前, 始まり, 描く秒, 止める x, 待ち, 色分け
    ("下への抜けはダマシもある", 0.0, 1.5, 718, 0.0, []),
    ("① 高値を更新", 1.9, 0.6, peak_x + 4, 0.0, []),
    ("② 短期リボンが75EMAを上抜け", 3.1, 0.5, 800, 0.0, [["短期リボン", "ma_red"], ["75EMA", "ma_yellow"]]),
    ("③ 抵抗帯にリテスト", 4.3, 0.6, retest_x, 0.0, []),
    ("④ 切り下げラインを抜けたら買い", 5.5, 0.8, 937, 0.3, []),
    ("根拠が4つそろった所で買う", 7.4, 1.0, 1071, 0.0, [])]


def reach(i, x):
    """段階 i の中で、値動きの線が x に届く秒(段階の頭から)。印はこの時に出す(2026-12-14「タイミングが惜しい」)"""
    x0 = STG[i - 1][3] if i else pa[0, 0]
    k = (x - x0) / (STG[i][3] - x0)
    assert 0 <= k <= 1.0001, (i, x, k)
    lo, hi = 0.0, 1.0
    for _ in range(40):                # ease_io(u) = k を解く
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid * mid * (3 - 2 * mid) < k else (lo, mid)
    return round(STG[i][4] + lo * STG[i][2], 2)


at = lambda i, x: round(STG[i][1] + reach(i, x), 2)
S.append({"diagram": "steps", "dur": 9.0, "panel_y": 680,
    "note": "まとめの模式図(1121 v16 と同じ)。値動き・MA は 9775 から実測でなぞった線。トライアングル・抵抗帯・高値の印・切り下げラインは素材の線の座標",
    "sfx": [["tick", 0.0, 0.45], ["boom", at(0, low_x), 0.4], ["fail", 1.5, 0.5], ["tick", 1.9, 0.45],
            ["pop", at(1, peak_x), 0.45], ["tick", 3.1, 0.45], ["pop", 3.3, 0.45], ["tick", 4.3, 0.45],
            ["chime", at(3, retest_x), 0.5], ["tick", 5.5, 0.45], ["chime", at(4, 937), 0.5], ["sparkle", 7.9, 0.5]],
    "steps": {"xmap": [[180, 68], [1071, 884]], "ymap": [957, 660, 0.9], "title_y": 405, "tag_y": 1340,   # 段階の文字と MA が重ならないよう下げた(2026-12-14 ユーザー指摘)
        "path": tr['path'],
        "ribbons": [
            {"a": rs('orange'), "b": rs('green'), "a_color": [245, 215, 90], "b_color": [110, 205, 130],
             "up_fill": [245, 215, 90, 80], "down_fill": [110, 205, 130, 70]},
            {"a": rs('red'), "b": rs('blue'), "a_color": [235, 110, 100], "b_color": [80, 130, 230],
             "up_fill": [235, 110, 100, 80], "down_fill": [80, 130, 230, 70]}],
        "stages": [dict(name=n, t=t, draw=d, x=x, hold=h, colors=c) for n, t, d, x, h, c in STG],
        "items": [
            {"type": "band", "step": 0, "x": [225, 1071], "y": [1420, 1463], "label": "抵抗帯"},
            {"type": "line", "step": 0, "p": [[255, 1291.8], [642, 1441.4]]},
            {"type": "line", "step": 0, "p": [[286, 1625.8], [634, 1502.9]]},
            {"type": "dot", "step": 0, "dt": reach(0, low_x), "x": low_x, "y": py(low_x), "color": "red", "text": "売ると…", "size": 32},
            {"type": "line", "step": 1, "width": 6, "p": [[266, 1283], [338, 1283]]},
            {"type": "line", "step": 1, "dt": reach(1, peak_x), "width": 6, "p": [[739, 1113], [811, 1113]]},
            # 丸は素材の赤丸と同じ赤・太さ(基準 5px × 横の倍率 0.92)。②は素材の赤丸の位置(短期リボンが 75EMA を抜ける所)
            {"type": "ring", "step": 2, "dt": 0.2, "x": 776, "y": 1371, "r": 33, "width": 5, "color": "mark"},
            {"type": "ring", "step": 3, "dt": reach(3, retest_x), "x": retest_x, "y": py(retest_x), "r": 33, "width": 5, "color": "mark"},
            {"type": "line", "step": 4, "p": [[713, 1143.4], [1062, 1227.2]]},
            {"type": "dot", "step": 4, "dt": reach(4, 937), "x": 937, "y": 1197,   # 値動きの線が切り下げラインを抜ける所(素材の赤矢印 x≈950 の 1〜2 本手前)
             "color": "blue", "text": "買い",
             "text_dxy": [12, 30], "anchor": "lt", "size": 34}]}})

S.append({"card": "教育目的であり、金融・投資助言ではありません。取引判断はご自身で行ってください。", "dur": 2.0,
          "cta": "保存して、次のトレードで試す", "note": "保存の画面(1121 と同じ)", "sfx": [["logo", 0.1, 0.55]]})
json.dump(sc, open(DST, 'w'), ensure_ascii=False, indent=1)
print('wrote', DST, 'total', sum(s['dur'] for s in S))
