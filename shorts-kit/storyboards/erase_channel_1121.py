"""IMG_9133(11/23 22:59)から最初のチャネルの線(3 本)だけを消した IMG_9133n.png を作る。
エントリーの時点でチャネルを見せるのは早い(2026-12-04 ユーザー指摘)ため、エントリーのカットはこの画像を使う。
線の位置(基準座標): 傾き -0.314、上 689・真ん中の点線 830・下 970 @x1522。9133 は基準より x が 78 右。
ローソク足(黒)と移動平均線(彩度の高い色)は残し、線の帯(±4px)を上下 8px 離れた所の色で塗る。交点に小さな白い点が残ることがある。"""
import numpy as np
from PIL import Image
D = '/home/user/-/output/fx_1121/assets/'
a = np.asarray(Image.open(D + 'IMG_9133.png').convert('RGB')).astype(int); b = a.copy()
H = a.shape[0]
gray = (np.abs(a[..., 0] - a[..., 1]) < 14) & (np.abs(a[..., 1] - a[..., 2]) < 16) & (a.min(2) > 75) & (a.max(2) < 235)
keep = lambda p: p.max() < 70 or (p.max() - p.min()) > 90
for y0 in (689, 830, 970):
    for px in range(0, 2690):
        yc = y0 - 0.314 * (px - 78 - 1522)
        if not (20 <= yc < H - 20): continue
        c = np.flatnonzero(gray[int(yc) - 8:int(yc) + 9, px])
        yl = int(yc) - 8 + int(np.median(c)) if len(c) else int(yc)
        up, dn = a[yl - 8, px], a[yl + 8, px]
        for y in range(yl - 4, yl + 5):
            if keep(a[y, px]): continue
            src = up if y <= yl else dn
            if keep(src): src = dn if y <= yl else up
            if keep(src): continue
            b[y, px] = src
Image.fromarray(b.astype('uint8')).save(D + 'IMG_9133n.png')
