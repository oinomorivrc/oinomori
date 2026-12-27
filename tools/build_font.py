"""たまねぎ楷書のサブセットを2つに分けて作る。
  A: 全ページのHTMLとJSに出てくる文字（どのページでも読み込まれる）
  B: 住人データにだけ出てくる文字（住人ページで紹介文を開いたときだけ読み込まれる）
CSS の @font-face を unicode-range で2つに分けているので、ブラウザは必要な方だけ取りに行く。
使い方: python3 tools/build_font.py   （site/ のHTMLを作り直したあとに実行）
"""
import glob, html, re, os
from fontTools import subset
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, '..', 'site')
def chars(text): return {c for c in text if ord(c) > 32}
def page_text(path):
    t = open(path, encoding='utf-8').read()
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(t)
# A: ブラウザで実際にたまねぎ楷書になっている文字（collect_serif_chars.py の結果）＋JSが書き出す見出しなど
import subprocess, sys
A = chars(subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'collect_serif_chars.py')], capture_output=True, text=True).stdout)
A |= chars('開く閉じる前次0123456789０１２３４５６７８９ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!?、。・「」『』（）ー〜～…')
B = chars(open(os.path.join(SITE, 'data/residents.js'), encoding='utf-8').read()) - A
font = TTFont(os.path.join(ROOT, 'tamanegi.ttf'))
cmap = font.getBestCmap()
def build(cs, out):
    cs = sorted(c for c in cs if ord(c) in cmap)
    opts = subset.Options(); opts.flavor = 'woff'; opts.layout_features = ['*']; opts.name_IDs = ['*']; opts.notdef_outline = True
    f = TTFont(os.path.join(ROOT, 'tamanegi.ttf')); s = subset.Subsetter(opts); s.populate(text=''.join(cs)); s.subset(f)
    f.flavor = 'woff'; f.save(os.path.join(SITE, 'fonts', out))
    return cs
a = build(A, 'tamanegi-a.woff'); b = build(B, 'tamanegi-b.woff')
def ranges(cs):
    cps = sorted(ord(c) for c in cs); out = []; s = p = cps[0]
    for c in cps[1:]:
        if c == p + 1: p = c; continue
        out.append((s, p)); s = p = c
    out.append((s, p))
    return ', '.join(f'U+{x:X}' if x == y else f'U+{x:X}-{y:X}' for x, y in out)
open(os.path.join(SITE, 'fonts', 'unicode-range.txt'), 'w').write('A: ' + ranges(a) + '\nB: ' + ranges(b) + '\n')
print('A', len(a), 'chars', os.path.getsize(os.path.join(SITE, 'fonts/tamanegi-a.woff')) // 1024, 'KB')
print('B', len(b), 'chars', os.path.getsize(os.path.join(SITE, 'fonts/tamanegi-b.woff')) // 1024, 'KB')
