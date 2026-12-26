import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '/mnt/user-data/uploads/6cc71aa1-image.png'
LOGO = '/home/claude/oinomori_logo_white.png'
SERIF_B = '/home/claude/tsukimi/tamanegi.ttf'
SERIF_S = '/home/claude/tsukimi/tamanegi.ttf'
rng = np.random.default_rng(7)

img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32) / 255
H, W = img.shape[:2]
src0 = img.copy()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- retouch (minimal) ----------
lum = img @ np.array([.299, .587, .114], np.float32)
# lift only the deep shadows a little so dark clothing/figures read; leave mids/highlights as shot
lift = np.clip(1 - lum / 0.25, 0, 1) ** 2
img = np.clip(img + lift[..., None] * 0.035, 0, 1)
# very light local contrast
blur = cv2.GaussianBlur(img, (0, 0), 40)
img = np.clip(img + (img - blur) * 0.15, 0, 1)

# legibility: soft dark wash behind the centre block and the bottom block
cx = np.exp(-((xx - W / 2) / (W * 0.34)) ** 4)
wash = np.clip(np.exp(-((yy - 1640) / 520) ** 4) * 0.45 * cx, 0, 1)
wash += np.exp(-((yy - 3620) / 280) ** 4) * 0.38
img *= (1 - np.clip(wash, 0, 0.75))[..., None]

# grain
img = np.clip(img, 0, 1)
base = Image.fromarray((img * 255).astype(np.uint8)).convert('RGBA')

# ---------- ink brush band ----------
def brush(w, h, seed, dry=0.5):
    r = np.random.default_rng(seed)
    pad = int(h * 0.35)
    Hh, Ww = h + pad * 2, w
    Y, X = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    t = X / Ww
    wob = cv2.resize(r.random((1, 5)).astype(np.float32), (Ww, 1), interpolation=cv2.INTER_CUBIC)[0]
    half = h / 2 * (1 - 0.30 * np.clip((t - 0.45) / 0.55, 0, 1) ** 1.3) * (0.92 + 0.16 * wob)
    hf = cv2.resize(r.random((1, Ww // 16)).astype(np.float32), (Ww, 1))[0]
    hf2 = cv2.resize(r.random((1, Ww // 16)).astype(np.float32), (Ww, 1))[0]
    cy = pad + h / 2 + (t - 0.5) * h * 0.10
    top = cy - half - (hf - .5) * h * 0.06
    bot = cy + half + (hf2 - .5) * h * 0.06
    inside = (Y > top) & (Y < bot)
    rows = np.arange(Hh)
    fib_end = (1 - dry) + dry * r.random(Hh) ** 0.6
    fib_end = cv2.GaussianBlur(fib_end.reshape(-1, 1).astype(np.float32), (1, 0), 0.6).ravel() if False else fib_end
    fib_start = r.random(Hh) * 0.035
    fiber = (t > fib_start[:, None]) & (t < fib_end[:, None])
    gapn = cv2.resize(r.random((Hh, max(6, Ww // 90))).astype(np.float32), (Ww, Hh), interpolation=cv2.INTER_LINEAR)
    gap_thr = np.clip((t - 0.4) / 0.6, 0, 1) * 0.55
    a = (inside & fiber & (gapn > gap_thr)).astype(np.float32)
    for _ in range(int(w / 180)):
        ex = r.choice([r.uniform(0, 0.06), r.uniform(0.75, 1.0)])
        sx, sy = ex * Ww, cy[0, 0] + r.normal(0, h * 0.55)
        rr = r.uniform(2, h * 0.03)
        a[((X - sx) ** 2 + (Y - sy) ** 2) < rr * rr] = 1
    a = cv2.GaussianBlur(a, (0, 0), 0.9)
    rgba = np.zeros((Hh, Ww, 4), np.uint8)
    rgba[..., 0] = 10; rgba[..., 1] = 8; rgba[..., 2] = 8
    rgba[..., 3] = np.clip(a * 250, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba).rotate(-1.2, resample=Image.BICUBIC, expand=True)

def put_band(cxp, cyp, w, h, seed, flip=False, dry=0.5):
    b = brush(w, h, seed, dry)
    if flip: b = b.transpose(Image.FLIP_LEFT_RIGHT)
    base.alpha_composite(b, (int(cxp - w / 2), int(cyp - b.height / 2)))

# ---------- text ----------
def font(path, size): return ImageFont.truetype(path, size, index=0)

def text_c(s, cy, size, path=SERIF_B, spacing=0, fill=(255, 255, 255), shadow=True, cxp=None):
    f = font(path, size)
    cxp = W / 2 if cxp is None else cxp
    chars = list(s)
    widths = [f.getlength(c) for c in chars]
    total = sum(widths) + spacing * (len(chars) - 1)
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = cxp - total / 2
    for c, wdt in zip(chars, widths):
        sw = max(1, int(size * 0.022))
        d.text((x, cy), c, font=f, fill=fill + (255,), anchor='lm', stroke_width=sw, stroke_fill=fill + (255,))
        x += wdt + spacing
    if shadow:
        a = layer.split()[3]
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(size * 0.14)).point(lambda p: min(255, p * 2.6)))
        base.alpha_composite(sh)
    base.alpha_composite(layer)

# Top: title
put_band(W / 2 - 40, 395, 1700, 300, 11, dry=0.45)
text_c('― 特別な祭の報せ ―', 175, 64, SERIF_S, spacing=10)
text_c('月見祭', 395, 250, SERIF_B, spacing=60)

# Centre: logo
logo = Image.open(LOGO)
ls = 600
logo = logo.resize((ls, int(ls * logo.height / logo.width)), Image.LANCZOS)
glow = Image.new('RGBA', logo.size, (0, 0, 0, 0)); glow.putalpha(logo.split()[3].filter(ImageFilter.GaussianBlur(10)))
lx, ly = int(W / 2 - ls / 2), 760
base.alpha_composite(glow, (lx, ly)); base.alpha_composite(logo, (lx, ly))

# Date band
put_band(W / 2 - 20, 1495, 1300, 250, 23, dry=0.4)
text_c('11月22日 日曜日', 1440, 108, SERIF_B, spacing=8)
text_c('22時00分～', 1565, 96, SERIF_B, spacing=8)

# Overview
lines = [
    'いつもの一対一の祭とは趣を変え、',
    '此度は大通りを開け放ちます。',
    '',
    '御手紙は要りません。',
    '通りを歩み、出会った住人と',
    '気の向くまま言葉を交わしてくださいませ。',
]
y = 1745
for ln in lines:
    if ln: text_c(ln, y, 54, SERIF_S, spacing=4)
    y += 70 if ln else 34

# Bottom: how to join
put_band(W / 2, 3405, 900, 120, 31, dry=0.35)
text_c('【参席の作法】', 3405, 70, SERIF_B, spacing=8)
text_c('狼森のグループへ参じ、開かれし門よりお入りください。', 3520, 52, SERIF_S, spacing=2)
text_c('（グループインスタンスへのジョイン制）', 3595, 42, SERIF_S, spacing=2, fill=(225, 220, 210))
text_c('皆様のお越しを静かにお待ちしております。', 3700, 46, SERIF_S, spacing=2)
text_c('#オイノモリVRC', 3785, 40, SERIF_S, spacing=2, fill=(230, 200, 150))

out = base.convert('RGB')
out.save('/home/claude/tsukimi/tsukimi_full.png')
out.resize((1440, 2560), Image.LANCZOS).save('/home/claude/tsukimi/tsukimi_x.jpg', quality=93)
out.resize((720, 1280), Image.LANCZOS).save('/tmp/tsukimi_prev.jpg', quality=85)
print('done')
