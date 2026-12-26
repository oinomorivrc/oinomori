import sys, numpy as np, cv2
sys.path.insert(0, '/home/claude/countdown')
from brushlib import brush
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = '/home/claude/tsukimi/tamanegi.ttf'
LOGO = Image.open('/home/claude/oinomori_logo_white.png')
UP = '/mnt/user-data/uploads/'

def load(path, size):
    im = Image.open(path).convert('RGB')
    # cover-resize to target
    tw, th = size
    s = max(tw / im.width, th / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - tw) // 2, (im.height - th) // 2
    im = im.crop((l, t, l + tw, t + th))
    a = np.asarray(im).astype(np.float32) / 255
    lum = a @ np.array([.299, .587, .114], np.float32)
    a = np.clip(a + (np.clip(1 - lum / 0.25, 0, 1) ** 2)[..., None] * 0.035, 0, 1)
    return a

def darken(a, cx, cy, rx, ry, k, p=2.5):
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) ** (p / 2))
    return a * (1 - m * k)[..., None]

class Canvas:
    def __init__(self, arr):
        self.im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        self.W, self.H = self.im.size

    def _glyph_layer(self):
        return Image.new('RGBA', self.im.size, (0, 0, 0, 0))

    def _commit(self, layer, size):
        a = layer.split()[3]
        sh = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(max(2, size * 0.14))).point(lambda p: min(255, p * 2.6)))
        self.im.alpha_composite(sh)
        self.im.alpha_composite(layer)

    def text(self, s, cx, cy, size, spacing=0, fill=(255, 255, 255)):
        f = ImageFont.truetype(FONT, size)
        ws = [f.getlength(c) for c in s]
        total = sum(ws) + spacing * (len(s) - 1)
        L = self._glyph_layer(); d = ImageDraw.Draw(L)
        x = cx - total / 2; sw = max(1, int(size * 0.022))
        for c, w in zip(s, ws):
            d.text((x, cy), c, font=f, fill=fill + (255,), anchor='lm', stroke_width=sw, stroke_fill=fill + (255,))
            x += w + spacing
        self._commit(L, size)

    def vtext(self, s, cx, top, size, spacing=0, fill=(255, 255, 255)):
        f = ImageFont.truetype(FONT, size)
        L = self._glyph_layer(); d = ImageDraw.Draw(L)
        y = top; sw = max(1, int(size * 0.022))
        for c in s:
            if c in '、。':
                d.text((cx + size * 0.6, y - size * 0.05), c, font=f, fill=fill + (255,), anchor='mm', stroke_width=sw, stroke_fill=fill + (255,))
                y += size * 0.8 + spacing
                continue
            if c in 'ー〜～（）「」':
                g = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0))
                ImageDraw.Draw(g).text((size, size), c, font=f, fill=fill + (255,), anchor='mm', stroke_width=sw, stroke_fill=fill + (255,))
                g = g.rotate(-90)
                L.alpha_composite(g, (int(cx - size), int(y + size / 2 - size)))
            else:
                d.text((cx, y + size / 2), c, font=f, fill=fill + (255,), anchor='mm', stroke_width=sw, stroke_fill=fill + (255,))
            y += size + spacing
        self._commit(L, size)
        return y

    def band(self, cx, cy, w, h, seed, dry=0.4, vertical=False, flip=False):
        b = brush(w, h, seed, dry)
        if flip: b = b.transpose(Image.FLIP_LEFT_RIGHT)
        if vertical: b = b.rotate(-90, expand=True)
        self.im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))

    def logo(self, cx, cy, w):
        lg = LOGO.resize((w, int(w * LOGO.height / LOGO.width)), Image.LANCZOS)
        g = Image.new('RGBA', lg.size, (0, 0, 0, 0)); g.putalpha(lg.split()[3].filter(ImageFilter.GaussianBlur(w * 0.015)))
        p = (int(cx - lg.width / 2), int(cy - lg.height / 2))
        self.im.alpha_composite(g, p); self.im.alpha_composite(g, p); self.im.alpha_composite(lg, p)

    def save(self, name):
        self.im.convert('RGB').save(f'/home/claude/countdown/{name}', quality=93)
        self.im.convert('RGB').resize((self.W // 3, self.H // 3)).save(f'/tmp/{name}', quality=80)

DATE = '十一月二十二日（日）二十二時より'
TAG = '#オイノモリVRC'
LW, LH = 2560, 1440

def hblock(c, X, count, lines, dy=0):
    c.logo(X, 300 + dy, 380)
    c.text('月見祭まで', X, 600 + dy, 84, 14)
    c.band(X + 10, 780 + dy, 860, 220, 50 + len(count), dry=0.35)
    c.text(count, X, 780 + dy, 170, 24)
    y = 975 + dy
    for ln in lines:
        c.text(ln, X, y, 44, 3); y += 62
    c.text(DATE, X, y + 28, 50, 3)
    c.text(TAG, X, 1350, 38, 2, fill=(230, 200, 150))

# ---- 5: blurred street, text on right ----
a = load(UP + '4c916fc9-image.png', (LW, LH))
a = darken(a, 2105, 760, 620, 780, 0.6)
c = Canvas(a)
hblock(c, 2105, 'あと五日', ['此度は大通りを開け放ちます。'])
c.save('countdown_5.jpg')

# ---- 4: moon couple, text left (between edge and figure) ----
a = load(UP + '428f5de0-image.png', (LW, LH))
a0 = a.copy()
a = darken(a, 480, 840, 500, 720, 0.6)
yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
mk = np.clip((250 - np.sqrt((xx - 930) ** 2 + (yy - 570) ** 2)) / 40, 0, 1)[..., None]
a = a * (1 - mk) + a0 * mk
c = Canvas(a)
hblock(c, 480, 'あと四日', ['御手紙は要りません。', 'どなたでもお越しください。'], dy=40)
c.save('countdown_4.jpg')

# ---- 3: torii street, text right ----
a = load(UP + 'f27bac95-image.png', (LW, LH))
a = darken(a, 2060, 720, 640, 760, 0.62)
c = Canvas(a)
hblock(c, 2060, 'あと三日', ['住人たちが大通りにてお待ちしております。'])
c.save('countdown_3.jpg')

VW, VH = 1440, 2560
# ---- 2: vertical alley, vertical text on left wall ----
a = load(UP + '66249929-image.png', (VW, VH))
a = darken(a, 320, 1250, 380, 1000, 0.45)
c = Canvas(a)
c.logo(330, 470, 470)
c.vtext('月見祭まで', 560, 820, 92, 10)
c.band(350, 1240, 900, 230, 21, dry=0.35, vertical=True)
c.vtext('あと二日', 350, 830, 190, 18)
c.vtext('気の向くまま、言葉を交わしにお越しください。', 140, 820, 56, 4)
c.text('十一月二十二日（日）', 330, 2150, 54, 3)
c.text('二十二時より', 330, 2230, 54, 3)
c.text(TAG, 330, 2470, 40, 2, fill=(230, 200, 150))
c.save('countdown_2.jpg')

# ---- 1: lantern roof, vertical layout like あと二日 ----
a = load(UP + 'bbb4ef52-image.png', (VW, VH))
a = darken(a, 230, 640, 430, 760, 0.62)
a = darken(a, 1100, 290, 380, 300, 0.35)
a = darken(a, 1050, 2300, 380, 260, 0.45)
c = Canvas(a)
c.logo(1100, 290, 470)
c.vtext('月見祭まで', 545, 110, 92, 10)
c.band(335, 520, 900, 230, 12, dry=0.35, vertical=True)
c.vtext('あと一日', 335, 120, 190, 18)
c.vtext('明日の宵、大通りにてお待ちしております。', 120, 110, 56, 4)
c.text('十一月二十二日（日）', 1050, 2200, 54, 3)
c.text('二十二時より', 1050, 2280, 54, 3)
c.text(TAG, 1050, 2470, 40, 2, fill=(230, 200, 150))
c.save('countdown_1.jpg')
print('ok')
