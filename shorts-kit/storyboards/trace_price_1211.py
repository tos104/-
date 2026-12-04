"""模式図の値動きの線(9136 の画面から)。2026-12-04 ユーザー指摘で作り直し。
おかしかった理由: (1) 山と谷の点だけを曲線でつないでいたので、点と点の間がローソク足と無関係な形になり、
足の高値〜安値の中にあるのは 31% だけだった (2) 間の細いトゲを消した時に、11/23 朝の一番の安値まで消していた。
直し方: 足ごとの高値と安値の真ん中をならした線を元にし、大きな山と谷ではヒゲの先まで寄せ、最後にどの足でも
高値〜安値の外に出ないよう切る。→ 線は全部ローソク足の中を通り、ヒゲが線に触れる所は線も触れる。"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
SIG_MID, SIG_PIV, TH = float(sys.argv[1]), float(sys.argv[2]), 100
a = np.asarray(Image.open('/home/user/-/output/src_1211/pics/IMG_9136.png').convert('RGB')).astype(int)
dark = a.max(2) < 70; dark[:120] = 0; dark[1050:] = 0; dark[:, 2690:] = 0
X, HI, LO = [], [], []
for x in range(1300, 2496, 2):
    c = np.flatnonzero(dark[:, x])
    if len(c): X.append(x); HI.append(c.min()); LO.append(c.max())
X, HI, LO = map(lambda v: np.array(v, float), (X, HI, LO))
k = np.arange(-int(3 * SIG_MID), int(3 * SIG_MID) + 1); k = np.exp(-0.5 * (k / SIG_MID) ** 2); k /= k.sum()
n = len(k) // 2
y = np.convolve(np.pad((HI + LO) / 2, n, mode='edge'), k, 'valid')
z = [[0, 'H']]
for i in range(len(X)):
    last = z[-1]
    if last[1] == 'H':
        if HI[i] < HI[last[0]]: last[0] = i
        elif LO[i] - HI[last[0]] >= TH: z.append([i, 'L'])
    else:
        if LO[i] > LO[last[0]]: last[0] = i
        elif LO[last[0]] - HI[i] >= TH: z.append([i, 'H'])
idx = [q[0] for q in z]
for j in range(1, len(z) - 1):
    seg = range(idx[j - 1], idx[j + 1] + 1)
    idx[j] = max(seg, key=lambda i: LO[i]) if z[j][1] == 'L' else min(seg, key=lambda i: HI[i])
for i, (_, kd) in zip(idx, z):
    ext = LO[i] if kd == 'L' else HI[i]
    w = np.exp(-0.5 * ((X - X[i]) / SIG_PIV) ** 2)
    y = y * (1 - w) + ext * w
# 足 1 本ずつの高値〜安値で切るとギザギザになるので、近く(左右 ENV 列)の一番の高値・安値の幅で切ってから、もう一度ならす
ENV = 6
EH = np.array([HI[max(0, i - ENV):i + ENV + 1].min() for i in range(len(X))])
EL = np.array([LO[max(0, i - ENV):i + ENV + 1].max() for i in range(len(X))])
y = np.clip(y, EH, EL)
k2 = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2); k2 /= k2.sum()
y = np.clip(np.convolve(np.pad(y, 12, mode='edge'), k2, 'valid'), EH, EL)
for i, (_, kd) in zip(idx, z):                    # 山と谷はヒゲの先に戻す(チャネルに触れる所)
    ext = LO[i] if kd == 'L' else HI[i]
    w = np.exp(-0.5 * ((X - X[i]) / SIG_PIV) ** 2)
    y = y * (1 - w) + ext * w
path = [[float(p), round(float(q), 1)] for p, q in zip(X, y)]
t = json.load(open('/home/user/-/shorts-kit/storyboards/trace_1211_9136.json'))
t["path_follow"] = path
cut = lambda q: 597 + (q - 2045) * (798 - 597) / (2273 - 2045)
xx = np.arange(2150, 2300, 0.5); yy = np.interp(xx, X, y); i = int(np.flatnonzero(yy < cut(xx) - 3)[0])
t["buy_follow"] = [float(xx[i]), float(yy[i])]
json.dump(t, open('/home/user/-/shorts-kit/storyboards/trace_1211_9136.json', 'w'))
print('in local candle range', round(float(((y >= EH - .5) & (y <= EL + .5)).mean()), 3), 'in candle', round(float(((y >= HI - .5) & (y <= LO + .5)).mean()), 3), 'buy', t["buy_follow"])
im = Image.open('/home/user/-/output/src_1211/pics/IMG_9136.png').convert('RGB'); d = ImageDraw.Draw(im)
d.line([(p[0], p[1]) for p in path], fill=(255, 0, 255), width=5)
im.crop((1300, 300, 2560, 1060)).resize((945, 570)).save('/home/user/-/output/sb_1211/line_check_after.png')
