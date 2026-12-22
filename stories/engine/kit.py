import numpy as np
from PIL import Image, ImageDraw, ImageChops


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ---- locked palette: cobalt / salmon skin / pale lilac / gold + red accents ----
INK = hexc('170b08')
INKR = hexc('5a1a0e')
COB = hexc('3048bd')
COB_D = hexc('1d2b85')
COB_DD = hexc('121a58')
SAL = hexc('ee826a')
SAL_D = hexc('c4524b')
SAL_L = hexc('f9ab92')
PALE = hexc('ebddf7')
PALE_D = hexc('c3b1de')
GOLD = hexc('eab63b')
GOLD_D = hexc('b8841f')
RED = hexc('cc362f')
RED_D = hexc('8f211d')
DARK_MOUTH = hexc('2a0b09')


def catmull(pts, n=8, closed=False):
    P = np.array(pts, float)
    if len(P) < 3:
        return P
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
        m = len(P)
    else:
        Q = np.vstack([P[0], P, P[-1]])
        m = len(P) - 1
    out = []
    for i in range(1, m + 1):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(P[-1])
    return np.array(out)


def _smooth_noise(rng, n, k):
    k = max(2, int(k))
    z = rng.normal(0, 1, n + 2 * k)
    z = np.convolve(z, np.ones(k) / k, 'same')[k:k + n]
    return z * 2.4


def stroke_edges(P, w, rng, taper=0.2, press=0.3, wob=0.5, closed=False):
    n = len(P)
    d = np.gradient(P, axis=0)
    L = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / L[:, None]
    t = np.linspace(0, 1, n)
    nz = _smooth_noise(rng, n, n // 7)
    nz2 = _smooth_noise(rng, n, n // 4)
    if closed:
        prof = np.ones(n)
    else:
        prof = np.clip(np.minimum(t, 1 - t) / taper, 0, 1) ** 0.65
    width = w * (0.22 + 0.78 * prof) * np.clip(1 + press * nz, 0.45, 1.7)
    C = P + nrm * (nz2 * wob)[:, None]
    return C + nrm * (width / 2)[:, None], C - nrm * (width / 2)[:, None]


class Pen:
    """A transparent canvas (nominal px x ss supersample) with hand-ink drawing tools."""

    def __init__(self, w, h, ss=3, seed=1):
        self.w, self.h, self.ss = w, h, ss
        self.img = Image.new('RGBA', (int(w * ss), int(h * ss)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.rng = np.random.RandomState(seed)

    def reseed(self, s):
        self.rng = np.random.RandomState(s)

    def _S(self, P):
        return [tuple(p) for p in (np.asarray(P, float) * self.ss)]

    # ---- fills ----
    def poly(self, pts, col, smooth=True, jit=0.7):
        P = catmull(pts, 6, True) if smooth else np.array(pts, float)
        if jit:
            P = P + self.rng.normal(0, jit, P.shape)
        self.d.polygon(self._S(P), fill=col)
        return P

    def mask(self, pts, smooth=True):
        m = Image.new('L', self.img.size, 0)
        P = catmull(pts, 6, True) if smooth else np.array(pts, float)
        ImageDraw.Draw(m).polygon(self._S(P), fill=255)
        return m

    def clip(self, mask, pts, col, smooth=False):
        m2 = self.mask(pts, smooth)
        m = ImageChops.multiply(m2, mask)
        self.img.paste(Image.new('RGBA', self.img.size, col), (0, 0), m)

    def stipple(self, mask, n, col, r=1.3, box=None):
        a = np.asarray(mask)
        x0, y0, x1, y1 = box if box else (0, 0, self.w, self.h)
        ss = self.ss
        for _ in range(n):
            x = self.rng.uniform(x0, x1)
            y = self.rng.uniform(y0, y1)
            yi, xi = int(y * ss), int(x * ss)
            if 0 <= yi < a.shape[0] and 0 <= xi < a.shape[1] and a[yi, xi] > 128:
                rr = r * self.rng.uniform(0.7, 1.3)
                self.d.ellipse([(x - rr) * ss, (y - rr) * ss, (x + rr) * ss, (y + rr) * ss], fill=col)

    # ---- ink ----
    def stroke(self, pts, w=4.0, col=INK, closed=False, smooth=True, taper=0.2, press=0.3, wob=0.5, n=7):
        if smooth and len(pts) > 2:
            P = catmull(pts, n, closed)
        else:
            P = np.array(pts, float)
            if len(P) == 2:
                P = np.linspace(P[0], P[1], 8)
        Lp, Rp = stroke_edges(P, w, self.rng, taper, press, wob, closed)
        Ls, Rs = Lp * self.ss, Rp * self.ss
        cnt = len(P) - 1 + (1 if closed else 0)
        for i in range(cnt):
            j = (i + 1) % len(P)
            self.d.polygon([tuple(Ls[i]), tuple(Ls[j]), tuple(Rs[j]), tuple(Rs[i])], fill=col)

    def tick(self, x, y, ang, ln, w=2.4, col=INK):
        dx, dy = np.cos(ang) * ln, np.sin(ang) * ln
        self.stroke([(x, y), (x + dx, y + dy)], w, col, smooth=False, taper=0.3, press=0.2, wob=0.15)

    def ticks_along(self, pts, step, ln, ang_off=1.2, w=2.2, col=INK, jitter=0.3):
        P = catmull(pts, 12)
        seg = np.hypot(*np.diff(P, axis=0).T)
        s = np.concatenate([[0], np.cumsum(seg)])
        t = 0.0
        while t < s[-1]:
            i = min(np.searchsorted(s, t), len(P) - 1)
            j = min(i + 1, len(P) - 1)
            dx, dy = P[j] - P[max(i - 1, 0)]
            a = np.arctan2(dy, dx) + ang_off + self.rng.normal(0, jitter)
            self.tick(P[i][0], P[i][1], a, ln * self.rng.uniform(0.7, 1.2), w, col)
            t += step * self.rng.uniform(0.8, 1.2)

    def capsule(self, chain, radii, fill, outline=3.2, smooth=True, shade=None):
        C = catmull(chain, 10) if smooth and len(chain) > 2 else np.array(chain, float)
        if len(C) == 2:
            C = np.linspace(C[0], C[1], 14)
        n = len(C)
        r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
        jit = np.convolve(self.rng.uniform(0.5, 1.5, n + 4), np.ones(5) / 5, 'same')[2:2 + n]
        ss = self.ss
        for (x, y), rr, jj in zip(C, r, jit):
            R = (rr + outline * jj) * ss
            self.d.ellipse([x * ss - R, y * ss - R, x * ss + R, y * ss + R], fill=INK)
        for (x, y), rr in zip(C, r):
            R = rr * ss
            self.d.ellipse([x * ss - R, y * ss - R, x * ss + R, y * ss + R], fill=fill)
        return C, r

    def disc(self, x, y, r, col):
        ss = self.ss
        self.d.ellipse([(x - r) * ss, (y - r) * ss, (x + r) * ss, (y + r) * ss], fill=col)


import os
if os.environ.get('PALETTE') == 'vegas':
    COB = hexc('5559d8'); COB_D = hexc('34349c'); COB_DD = hexc('1c1a58')
    RED = hexc('e83e78'); RED_D = hexc('96225a')

if os.environ.get('PALETTE') == 'port':
    COB = hexc('1e7aa6'); COB_D = hexc('124c70'); COB_DD = hexc('092a42')
    RED = hexc('f66a22'); RED_D = hexc('aa4212')
    PALE = hexc('e8eef4'); PALE_D = hexc('b0c0d0'); GOLD = hexc('fac832'); GOLD_D = hexc('c0921a')

if os.environ.get('PALETTE') == 'night':
    COB = hexc('3a4a70'); COB_D = hexc('242e4c'); COB_DD = hexc('12162a')
    RED = hexc('ff6e60'); RED_D = hexc('b03c38')
    PALE = hexc('ecf0e8'); PALE_D = hexc('b0baae'); GOLD = hexc('b8f03c'); GOLD_D = hexc('78aa1e')

if os.environ.get('PALETTE') == 'desi':
    COB = hexc('2f4fb0'); COB_D = hexc('1e3480'); COB_DD = hexc('121f50')
    SAL = hexc('c8784e'); SAL_D = hexc('9e5234'); SAL_L = hexc('e49a6c')
    PALE = hexc('f4e8d0'); PALE_D = hexc('cdbf9e'); GOLD = hexc('d4a856'); GOLD_D = hexc('a07c34')
    RED = hexc('c63a2e'); RED_D = hexc('8a2420')

_DESI_SKIN = dict(SAL=hexc('c8784e'), SAL_D=hexc('9e5234'), SAL_L=hexc('e49a6c'))
if os.environ.get('PALETTE') == 'civic':
    SAL, SAL_D, SAL_L = _DESI_SKIN.values()
    COB = hexc('2f4fb0'); COB_D = hexc('1e3480'); COB_DD = hexc('121f50')
    PALE = hexc('f6eed8'); PALE_D = hexc('d2c4a0'); GOLD = hexc('f0a03c'); GOLD_D = hexc('b8701e')
    RED = hexc('2f8f5a'); RED_D = hexc('1c5e3a')
if os.environ.get('PALETTE') == 'fort':
    SAL, SAL_D, SAL_L = hexc('c87458'), hexc('8e4a40'), hexc('ec9a80')
    COB = hexc('2c3670'); COB_D = hexc('1a2050'); COB_DD = hexc('0c0f2a')
    PALE = hexc('f2e4ee'); PALE_D = hexc('b8a6c4'); GOLD = hexc('e2b24a'); GOLD_D = hexc('a87a22')
    RED = hexc('c22e30'); RED_D = hexc('7e1a1e')
if os.environ.get('PALETTE') == 'home':
    SAL, SAL_D, SAL_L = _DESI_SKIN.values()
    COB = hexc('1f8a8a'); COB_D = hexc('136262'); COB_DD = hexc('0a3a3a')
    PALE = hexc('f8ecd4'); PALE_D = hexc('d8c49c'); GOLD = hexc('eab63a'); GOLD_D = hexc('b08420')
    RED = hexc('e0642c'); RED_D = hexc('a2401a')
