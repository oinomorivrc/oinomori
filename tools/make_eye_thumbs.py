"""住人一覧の目元サムネイルを作る（一覧で大きな紹介画像を読み込まないため）。
CAST_MEDIA の eye（キャラの切り抜き位置）と gold（背景の切り抜き位置）から、4:1 の小さな画像を2枚ずつ作る。
  img/cast/<key>/eye_bg.webp と eye_ch.webp
使い方: python3 tools/make_eye_thumbs.py
"""
import json, os
from PIL import Image
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
s = open(os.path.join(SITE, 'data/residents.js'), encoding='utf-8').read()
i = s.index('window.CAST_MEDIA = '); j = s.index('\n};', i) + 2
cm = json.loads(s[i + len('window.CAST_MEDIA = '):j])
W, H = 720, 180
tot = 0
def crop(src, x, y, cw, out, alpha):
    im = Image.open(os.path.join(SITE, src)).convert('RGBA' if alpha else 'RGB')
    sx = im.width / 1597; x, y, cw = x * sx, y * sx, cw * sx   # 座標は1597幅基準。画像が大きくてもそれに合わせる
    ch = cw / 4
    box = (round(x), round(y), round(x + cw), round(y + ch))
    c = Image.new(im.mode, (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0) if alpha else (28, 24, 32))
    c.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))), (max(0, -box[0]), max(0, -box[1])))
    c = c.resize((W, H), Image.LANCZOS)
    if alpha:   # 透明な所の色は0に（フィルターをかけたときSafariで透明度が落ちても白く出ない）
        import numpy as np
        a = np.array(c); a[a[..., 3] == 0] = 0; c = Image.fromarray(a)
    p = os.path.join(SITE, out); c.save(p, quality=78, method=6, **({'exact': True} if alpha else {}))
    return os.path.getsize(p)
for k, md in cm.items():
    if not md.get('eye'): continue
    g = md.get('gold') or md['eye']
    d = os.path.dirname(md['chara'])
    tot += crop(md.get('bgOwn', md['bg']), *g, f'{d}/eye_bg.webp', False)
    tot += crop(md['chara'], *md['eye'], f'{d}/eye_ch.webp', True)
print(len(cm), 'residents,', tot // 1024, 'KB total')
