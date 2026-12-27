"""Figmaの2倍書き出し（背景｜人物｜前景 を横に並べた1枚）を3枚に切り分けて、サイト用のwebpにする。
入力: 引数のフォルダ内の <key>.png（幅 3194*3+80、高さ 2342）
出力: site/img/cast/<key>/bg.webp, chara.webp, fg.webp（幅 OUT_W）
"""
import os, sys, glob
from PIL import Image
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
W, H, GAP, OUT_W = 3194, 2342, 40, 2396
OUT_H = round(H * OUT_W / W)
src_dir = sys.argv[1]
keys = sys.argv[2:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(src_dir, '*.png')))]
for k in keys:
    im = Image.open(os.path.join(src_dir, k + '.png')).convert('RGBA')
    assert im.size == (W * 3 + GAP * 2, H), (k, im.size)
    d = os.path.join(SITE, 'img/cast', k); os.makedirs(d, exist_ok=True)
    sizes = []
    for n, (name, q, alpha) in enumerate([('bg', 84, False), ('chara', 88, True), ('fg', 86, True)]):
        p = im.crop((n * (W + GAP), 0, n * (W + GAP) + W, H)).resize((OUT_W, OUT_H), Image.LANCZOS)
        if not alpha: p = p.convert('RGB')
        out = os.path.join(d, name + '.webp')
        p.save(out, quality=q, method=6, **({'alpha_quality': 100} if alpha else {}))
        sizes.append(f'{name} {os.path.getsize(out)//1024}KB')
    print(k, ', '.join(sizes))
