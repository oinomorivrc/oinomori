import numpy as np, cv2
from PIL import Image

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

