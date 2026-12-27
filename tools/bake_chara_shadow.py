"""キャラ画像に影を焼き込む（ブラウザで drop-shadow を計算させないため）。
元画像は tools/cast_src/<key>.webp に保存し、そこから site/img/cast/<key>/chara.webp を作る。
影は CSS の drop-shadow(-12px 12px 26px rgba(0,0,0,.45)) を、表示幅およそ1100pxで見たときと同じになるよう換算。
"""
import glob, os, shutil
from PIL import Image, ImageFilter, ImageChops
ROOT = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(ROOT, '..', 'site')
SRC = os.path.join(ROOT, 'cast_src'); os.makedirs(SRC, exist_ok=True)
K = 1597 / 1100                      # 表示サイズ → 元画像サイズ
DX, DY, SIGMA, A = round(-12 * K), round(12 * K), 13 * K, .45
tot0 = tot1 = 0
for f in sorted(glob.glob(os.path.join(SITE, 'img/cast/*/chara.webp'))):
    key = f.split(os.sep)[-2]; src = os.path.join(SRC, key + '.webp')
    if not os.path.exists(src): shutil.copy(f, src)
    im = Image.open(src).convert('RGBA'); tot0 += os.path.getsize(src)
    a = im.getchannel('A')
    sh = Image.new('L', im.size, 0); sh.paste(a, (DX, DY))
    sh = sh.filter(ImageFilter.GaussianBlur(SIGMA)).point(lambda v: int(v * A))
    base = Image.new('RGBA', im.size, (0, 0, 0, 0)); base.putalpha(sh)
    out = Image.alpha_composite(base, im)
    out.save(f, quality=82, method=6, alpha_quality=90); tot1 += os.path.getsize(f)
print('chara', tot0 // 1024, 'KB ->', tot1 // 1024, 'KB')
