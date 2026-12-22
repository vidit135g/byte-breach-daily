import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageOps
from scipy.ndimage import gaussian_filter
from kit import *

W, H, FPS = 1080, 1920, 30
CAPFONT = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'fonts', 'Poppins-Bold.ttf')
CAPS, CUTS = [], []


class L:
    def __init__(self, img, ss, piv, mirror=False):
        if mirror:
            img = ImageOps.mirror(img)
            piv = (img.width / ss - piv[0], piv[1])
        self.base, self.ss, self.piv = img, ss, piv
        self._l = {}

    def level(self, n):
        if n not in self._l:
            w, h = round(self.base.width * n / self.ss), round(self.base.height * n / self.ss)
            self._l[n] = self.base if abs(self.ss - n) < 1e-6 else self.base.resize((w, h), Image.LANCZOS)
        return self._l[n]


def blit(frame, lay, wx, wy, rot=0.0, ls=1.0, par=1.0, cam=(540, 960, 1.0)):
    cx, cy, z = cam
    sx = (wx - cx * par) * z + W / 2
    sy = (wy - cy * par) * z + H / 2
    eff = ls * z
    if eff <= 1.0:
        img, n, k = lay.level(1), 1, eff
    else:
        img, n, k = lay.level(2), 2, eff / 2
    if k < 0.01:
        return
    px, py = lay.piv[0] * n, lay.piv[1] * n
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    w, h = img.size
    xs, ys = [], []
    for (x, y) in ((0, 0), (w, 0), (w, h), (0, h)):
        xs.append(sx + c * k * (x - px) + s * k * (y - py))
        ys.append(sy - s * k * (x - px) + c * k * (y - py))
    x0, x1 = max(0, int(math.floor(min(xs)))), min(W, int(math.ceil(max(xs))))
    y0, y1 = max(0, int(math.floor(min(ys)))), min(H, int(math.ceil(max(ys))))
    if x1 <= x0 or y1 <= y0:
        return
    a, b, d, e = c / k, -s / k, s / k, c / k
    cc = px + a * (x0 - sx) + b * (y0 - sy)
    ff = py + d * (x0 - sx) + e * (y0 - sy)
    tile = img.transform((x1 - x0, y1 - y0), Image.AFFINE, (a, b, cc, d, e, ff), resample=Image.BICUBIC)
    frame.alpha_composite(tile, (x0, y0))


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def spring(ts):
    if ts <= 0:
        return 0.0
    return 1 - math.exp(-9 * ts) * math.cos(20 * ts)


def ik(S, Hp, a, b, prefer_x):
    dx, dy = Hp[0] - S[0], Hp[1] - S[1]
    d = float(np.clip(math.hypot(dx, dy), abs(a - b) + 1, a + b - 1))
    base = math.atan2(dx, dy)
    al = math.acos(float(np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1)))
    best = None
    for sg in (1, -1):
        th1 = base + sg * al
        E = (S[0] + a * math.sin(th1), S[1] + a * math.cos(th1))
        sc_ = abs(E[0] - prefer_x)
        if best is None or sc_ > best[0]:
            best = (sc_, th1, E)
    _, th1, E = best
    th2 = math.atan2(Hp[0] - E[0], Hp[1] - E[1])
    return math.degrees(th1), math.degrees(th2), E


def rotv(v, rot):
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    return (c * v[0] + s * v[1], -s * v[0] + c * v[1])


def dust(frame, cam, f, col=(236, 214, 232, 200)):
    d = ImageDraw.Draw(frame)
    cx, cy, z = cam
    rs = np.random.RandomState(77)
    for i in range(30):
        x0, y0 = rs.uniform(0, 1080), rs.uniform(300, 1250)
        sp = rs.uniform(6, 22)
        x = (x0 + math.sin(f * 0.04 + i) * 18 + f * sp * 0.04) % 1180 - 50
        y = (y0 - f * sp * 0.05 + math.cos(f * 0.05 + i * 2) * 10) % 1000 + 300
        sx, sy = (x - cx) * z + W / 2, (y - cy) * z + H / 2
        r = rs.uniform(1.8, 3.4) * z
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)


_noise = {}


def finish(im, f):
    if 'mot' not in _noise:
        rs = np.random.RandomState(3)
        m = gaussian_filter(rs.normal(0, 1, (H // 8, W // 8)), 6)
        m = (m - m.mean()) / m.std()
        _noise['mot'] = np.asarray(Image.fromarray(((m * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 128 - 1
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        _noise['vig'] = (1 - 0.30 * np.clip(r - 0.35, 0, 1) ** 1.6).astype(np.float32)
    im = im.filter(ImageFilter.GaussianBlur(0.8)).filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    y, cb, cr = im.convert('YCbCr').split()
    cb = ImageChops.offset(cb.filter(ImageFilter.GaussianBlur(2.2)), 2, 0)
    cr = ImageChops.offset(cr.filter(ImageFilter.GaussianBlur(2.2)), -2, 1)
    im = Image.merge('YCbCr', (y, cb, cr)).convert('RGB')
    a = np.asarray(im, np.float32)
    bl = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC), np.float32)
    a = a + 0.20 * np.clip(bl - 110, 0, None)
    a = a * (1 + 0.022 * np.roll(_noise['mot'], (f // 2, f // 3), (0, 1))[..., None])
    a[..., 0] *= 1.035
    a[..., 2] *= 0.955
    floor = np.array([30, 15, 11], np.float32)
    a = floor + a * (1 - floor / 255)
    a = a * _noise['vig'][..., None]
    g = np.random.RandomState(9000 + f).normal(0, 3.2, (H // 2, W // 2)).astype(np.float32)
    a = a + np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def whip_amount(f):
    for c in CUTS:
        if c - 3 <= f < c:
            return (f - (c - 3) + 1) / 3
        if c <= f < c + 3:
            return 1 - (f - c) / 3
    return 0.0


def whip(im, s):
    acc = np.zeros((H, W, 3), np.float32)
    n = 6
    for i in range(n):
        u = i / (n - 1)
        k = 1 + s * 0.14 * u
        dx = s * 70 * (u - 0.5)
        acc += np.asarray(im.transform((W, H), Image.AFFINE, (1 / k, 0, W / 2 - (W / 2) / k + dx, 0, 1 / k, H / 2 - (H / 2) / k), resample=Image.BILINEAR), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


def captions(im, f):
    for (a, b, txt) in CAPS:
        if a <= f < b:
            k = f - a
            alpha = 0.35 if k < 3 else 1.0
            pop = 1 + 0.14 * math.exp(-k / 2.2) * (1 if k >= 3 else 0.4)
            size = 120
            font = ImageFont.truetype(CAPFONT, size)
            words = txt.split()
            lines = [txt]
            if font.getlength(txt) > 900:
                mid = (len(words) + 1) // 2
                lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
                size = 110
                font = ImageFont.truetype(CAPFONT, size)
            for ln in lines:
                if font.getlength(ln) > 940:
                    size = int(size * 940 / font.getlength(ln))
                    font = ImageFont.truetype(CAPFONT, size)
            lay = Image.new('RGBA', (W, 460), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            y = 230 - (len(lines) * size * 1.02) / 2
            for ln in lines:
                d.text((W / 2, y), ln, font=font, fill=(255, 226, 26, int(255 * alpha)), anchor='ma', stroke_width=11, stroke_fill=(23, 11, 8, int(255 * alpha)))
                y += size * 1.02
            if abs(pop - 1) > 0.005:
                lay2 = lay.resize((int(W * pop), int(460 * pop)), Image.BICUBIC)
                lay = Image.new('RGBA', (W, 460), (0, 0, 0, 0))
                lay.alpha_composite(lay2, (-(lay2.width - W) // 2, -(lay2.height - 460) // 2))
            out = im.convert('RGBA')
            out.alpha_composite(lay, (0, 1370))
            return out.convert('RGB')
    return im
