"""各ページをブラウザで開き、実際に『たまねぎ楷書』で表示される文字だけを集める（build_font.py が使う）"""
import sys, glob, os, json
from playwright.sync_api import sync_playwright
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
JS = """() => { const out = new Set(); const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const n = w.currentNode, el = n.parentElement; if (!el) continue;
    const cs = getComputedStyle(el); if (/Tamanegi/.test(cs.fontFamily)) for (const c of n.nodeValue) out.add(c);
    for (const ps of ['::before','::after']) { const p = getComputedStyle(el, ps); if (/Tamanegi/.test(p.fontFamily) && p.content && p.content !== 'none') for (const c of p.content.replace(/^"|"$/g,'')) out.add(c); } }
  return [...out].join(''); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    got = set()
    for vw in (1440, 390):
        for f in sorted(glob.glob(os.path.join(SITE, '*.html'))):
            pg = b.new_page(viewport={'width': vw, 'height': 900}); pg.goto('file://' + os.path.abspath(f)); pg.wait_for_timeout(1200)
            got |= set(pg.evaluate(JS)); pg.close()
    b.close()
print(''.join(sorted(got)))
