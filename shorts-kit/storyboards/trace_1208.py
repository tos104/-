"""fx_usdjpy_1208 の模式図の線を 9775(12/9 0:44・全体が見える最後の画面)からなぞり、9776 の座標(台本の基準)で返す。
値動き: 足ごとの高値と安値の真ん中をならし、大きな山と谷はヒゲの先まで寄せる(trace_price_1211.py と同じ考え方)。
移動平均線: 線の色の点のうち、前の列の位置に近いものをたどる(1121 v5 の教訓: 別の線や塗りに飛ばない)。"""
import json
import numpy as np
from PIL import Image

cal = json.load(open('/home/user/-/output/fx_1208/cal.json'))
c, R = cal['9775'], cal['9776']
a = np.asarray(Image.open('/home/user/-/output/fx_1208/assets/IMG_9775.png').convert('RGB')).astype(int)
ref_x = lambda x: x - c['L']
ref_y = lambda y: R['y158'] - ((158 + (c['y158'] - y) / c['ppu']) - 158) * R['ppu']
X0, X1 = 60, 952                                   # 9775 の足がある範囲(画像の x)

dark = a.max(2) < 60
dark[:300] = 0; dark[2280:] = 0; dark[:, 1180:] = 0
X, HI, LO = [], [], []
for x in range(X0, X1, 2):
    col = np.flatnonzero(dark[:, x])
    if len(col):
        X.append(x); HI.append(col.min()); LO.append(col.max())
X, HI, LO = map(lambda v: np.array(v, float), (X, HI, LO))


def smooth(v, sig):
    k = np.exp(-0.5 * (np.arange(-int(3 * sig), int(3 * sig) + 1) / sig) ** 2); k /= k.sum()
    n = len(k) // 2
    return np.convolve(np.pad(v, n, mode='edge'), k, 'valid')


TH = 110                                            # 山と谷の最小の値幅(px)
y = smooth((HI + LO) / 2, 7)
z = [[0, 'H']]
for i in range(len(X)):
    last = z[-1]
    if last[1] == 'H':
        if HI[i] < HI[last[0]]: last[0] = i
        elif LO[i] - HI[last[0]] >= TH: z.append([i, 'L'])
    else:
        if LO[i] > LO[last[0]]: last[0] = i
        elif LO[last[0]] - HI[i] >= TH: z.append([i, 'H'])
for i, kd in z:
    ext = LO[i] if kd == 'L' else HI[i]
    w = np.exp(-0.5 * ((X - X[i]) / 6) ** 2)
    y = y * (1 - w) + ext * w
path = [[round(float(ref_x(p)), 1), round(float(ref_y(q)), 1)] for p, q in zip(X, y)]

COL = {"red": (240, 50, 50), "blue": (20, 60, 240), "orange": (220, 150, 10), "green": (64, 208, 96)}
ma = {}
for name, rgb in COL.items():
    m = np.abs(a - np.array(rgb)).sum(2) < 90
    m[:300] = 0; m[2280:] = 0; m[:, 1180:] = 0
    pts, prev = [], None
    for x in range(X0, X1, 4):
        ys = np.flatnonzero(m[:, x])
        if not len(ys):
            continue
        yy = ys[np.argmin(np.abs(ys - prev))] if prev is not None else np.median(ys)
        if prev is not None and abs(yy - prev) > 60:
            continue
        prev = yy; pts.append((x, yy))
    px = np.array([p[0] for p in pts], float); py = smooth(np.array([p[1] for p in pts], float), 2)
    ma[name] = [[round(float(ref_x(p)), 1), round(float(ref_y(q)), 1)] for p, q in zip(px, py)]
    print(name, len(pts), 'x', px.min(), px.max())

json.dump({"path": path, "ma": ma}, open('/home/user/-/shorts-kit/storyboards/trace_1208_9775.json', 'w'))
# 確認用: なぞった線を 9775 に重ねる
from PIL import ImageDraw
im = Image.open('/home/user/-/output/fx_1208/assets/IMG_9775.png').convert('RGB'); d = ImageDraw.Draw(im)
inv = lambda q: c['y158'] - ((158 + (R['y158'] - q) / R['ppu']) - 158) * c['ppu']
d.line([(p[0] + c['L'], inv(p[1])) for p in path], fill=(255, 0, 255), width=4)
for name in ma:
    d.line([(p[0] + c['L'], inv(p[1])) for p in ma[name]], fill=(0, 0, 0), width=2)
im.crop((0, 700, 1180, 1900)).resize((590, 600)).save('/home/user/-/output/fx_1208/trace_check.png')
