"""カメラの揺れを止める(2026-12-04 ユーザー指摘「画面がフラフラして見づらい」)。
原因: fit_y が毎コマ、表示範囲の中身に合わせて縦位置と幅を変えていたので、範囲が動くたびに細かく揺れた。
直し方: 各カットの始めと終わりだけで見切れないよう合わせ(前のカットの終わり=次の始め)、その間はなめらかに動かす。
間のコマで見切れが出たカットは、始めと終わりを少しずつ引いて、0.1 秒ごとに見切れがなくなるまで繰り返す。"""
import sys, json, os
import numpy as np
sys.argv = ['x']; sys.path.insert(0, '/home/user/-/shorts-kit')
import chart_short as C
src, dst = '/home/user/-/shorts-kit/scripts/fx_usdjpy_1121_v4.json', '/home/user/-/shorts-kit/scripts/fx_usdjpy_1121_v5.json'
sc = json.load(open(src))
C.BG = (255, 255, 255); C.PANEL_Y = sc['panel_y']; C.PANEL_H = sc['panel_h']; C.EDGE_FADE = sc['edge_fade']; C.FPS = 60
C.F_HEAD = os.path.join(C.HERE, 'fonts', sc['font_head']); C.F_TAG = os.path.join(C.HERE, 'fonts', sc['font_tag']); C.F_CAP = C.F_HEAD
ch = C.Charts('/home/user/-/output/fx_1121/assets', sc.get('look'))
shots = sc['shots']
prev_end = None
for s in shots:
    if 'pic' not in s:
        continue
    st = prev_end or C.fit_view(sc, ch, s, 0.0, s['rect'])
    en = C.fit_view(sc, ch, s, s['dur'], s['rect_end'])
    s['rect'], s['rect_end'] = [round(v, 1) for v in st], [round(v, 1) for v in en]
    s.pop('punch', None)                         # 一瞬寄って戻る動きも揺れに見えるので外す
    prev_end = s['rect_end']
sc['fit_y'] = False

def clipped(i, s):
    for t in np.arange(0, s['dur'], 0.1):
        a = np.asarray(C.frame(sc, ch, i, float(t))).astype(int)
        for row in (C.PANEL_Y + 1, C.PANEL_Y + C.PANEL_H - 2):
            r = a[row]
            if (((r.max(1) < 70) | ((r.max(1) - r.min(1)) > 90)).sum()) > 3:
                return float(t)
    return None

for rnd in range(8):
    bad = []
    for i, s in enumerate(shots):
        if 'pic' in s:
            t = clipped(i, s)
            if t is not None:
                bad.append((i, t))
                s['rect'][2] *= 1.06; s['rect_end'][2] *= 1.06
    # 前の終わり=次の始め を保つ
    pe = None
    for s in shots:
        if 'pic' in s:
            if pe: s['rect'] = list(pe)
            pe = s['rect_end']
    print('round', rnd, 'clipped shots', bad)
    if not bad:
        break
out = ["{"]; keys = list(sc)
for i, k in enumerate(keys):
    end = "," if i < len(keys) - 1 else ""
    if k == "shots":
        out.append(' "shots": ['); out.append(",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in shots)); out.append(" ]" + end)
    else:
        out.append(" " + json.dumps(k) + ": " + json.dumps(sc[k], ensure_ascii=False) + end)
out.append("}")
open(dst, 'w').write("\n".join(out) + "\n")
