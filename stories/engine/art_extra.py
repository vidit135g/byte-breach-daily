"""Extra cast kinds for the genre stories (Delimitation, Bhangarh, Fufaji). Hooks are called from art_cast.draw_head
(back/front) and art_body.draw_torso (torso)."""
import numpy as np
from kit import *

SMOOTH = {'didi', 'princess', 'maid', 'mummy', 'pinky', 'chintu', 'citizen'}       # no stubble, soft folds
NOSTUB = SMOOTH | {'dadi', 'sage', 'tantrik', 'king', 'judge', 'mp', 'fufa'}         # stubble ticks off (beards drawn instead)
NX = {'didi': 0.92, 'princess': 0.88, 'maid': 0.9, 'mummy': 0.95, 'pinky': 0.88, 'chintu': 0.9, 'citizen': 0.94,
      'dadi': 0.92, 'sage': 0.9, 'tantrik': 1.02, 'king': 1.06, 'judge': 0.96, 'mp': 1.04, 'fufa': 1.12}
FEMALE = {'didi', 'princess', 'maid', 'mummy', 'pinky', 'dadi'}


def ell(cx, cy, rx, ry, n=18):
    return [(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def hair_col(kind):
    return {'dadi': PALE_D, 'sage': PALE, 'judge': PALE_D}.get(kind, INK)


def back(pen, kind, dj, R):
    R('xback')
    if kind in ('princess', 'pinky'):
        m = [(120, 230), (96, 380), (84, 560), (130, 620), (430, 620), (476, 560), (464, 380), (440, 230), (280, 150)]
        pen.poly(m, INK, jit=0.8)
        for k in range(8):
            pen.stroke([(110 + k * 48, 420), (106 + k * 48, 600)], 2, COB_D, taper=0.3)
    if kind == 'tantrik':
        m = [(110, 200), (60, 380), (40, 600), (110, 640), (450, 640), (520, 600), (500, 380), (450, 200), (280, 120)]
        pen.poly(m, INK, jit=2.2)
        pen.ticks_along([(60, 400), (50, 600)], 18, 26, 0.2, 3, INK, 0.4)
        pen.ticks_along([(500, 400), (510, 600)], 18, 26, -0.2, 3, INK, 0.4)
    if kind in ('mummy', 'didi', 'dadi'):
        c = hair_col(kind)
        pen.poly(ell(280, 118, 74, 58, 16), c, jit=0.6)
        pen.stroke(ell(280, 118, 74, 58, 18), 4, INK, closed=True)
        pen.stroke([(230, 112), (280, 96), (330, 112)], 2.4, INKR if c != INK else PALE_D, taper=0.3)


def front_hair_parted(pen, kind):
    c = hair_col(kind)
    h = [(128, 250), (146, 168), (214, 116), (280, 106), (346, 116), (414, 168), (432, 250), (392, 200), (300, 172),
         (280, 196), (260, 172), (168, 200)]
    pen.poly(h, c, smooth=False, jit=0.5)
    pen.stroke(h + [h[0]], 3.6, INK, smooth=False, taper=0.05)
    for k in range(5):
        pen.tick(190 + k * 22, 150 + k * 4, 2.5, 18, 1.6, PALE_D if c == INK else INKR)
        pen.tick(370 - k * 22, 150 + k * 4, 0.6, 18, 1.6, PALE_D if c == INK else INKR)


def bindi(pen, r=8, col=None):
    pen.disc(280, 246, r, col or hexc('c8282a'))


def earrings(pen):
    for x in (112, 448):
        pen.disc(x, 350, 11, GOLD)
        pen.stroke(ell(x, 350, 11, 11, 10), 2.4, INK, closed=True)


def lashes(pen):
    for (cx, s) in ((222, -1), (338, 1)):
        for k in range(3):
            pen.tick(cx + s * (26 + k * 4), 276 - k * 6, (np.pi if s < 0 else 0) - s * 0.5 - k * 0.2 * s, 12, 2.2, INK)


def glasses_round(pen, w=5.5):
    for cx in (222, 338):
        pen.stroke(ell(cx, 284, 44, 40, 22), w, INK, closed=True)
        pen.stroke([(cx - 26, 266), (cx - 8, 258)], 3, PALE, taper=0.3)
    pen.stroke([(266, 280), (294, 280)], w, INK)


def stache(pen, col, w=1.0, curl=False):
    pts = [(280, 362), (280 + 50 * w, 352), (280 + 98 * w, 370), (280 + (130 if curl else 108) * w, 350 if curl else 388),
           (280 + 76 * w, 400), (280, 390)]
    for s in (-1, 1):
        pen.poly([(280 + s * (x - 280), y) for x, y in pts], col, jit=0.4)
        if col != INK:
            pen.stroke([(280 + s * (x - 280), y) for x, y in pts], 3, INK, closed=True)


def beard(pen, col, dj, length=180):
    b = [(130, 330), (150, 430 + dj * .5), (200, 480 + dj * .8 + length * .3), (280, 500 + dj + length), (360, 480 + dj * .8 + length * .3),
         (410, 430 + dj * .5), (430, 330), (380, 410 + dj * .5), (330, 440 + dj), (280, 446 + dj), (230, 440 + dj), (180, 410 + dj * .5)]
    pen.poly(b, col, smooth=False, jit=1.2)
    pen.stroke(b + [b[0]], 3.6, INK, smooth=False, taper=0.05)
    for k in range(10):
        pen.tick(200 + k * 16, 470 + dj + (k % 3) * 20, 1.57 + (k - 5) * 0.08, 30, 1.8, INKR if col != INK else PALE_D)


def front(pen, kind, dj, e, R):
    R('xfront')
    if kind in FEMALE:
        lashes(pen)
    if kind == 'sage':
        pen.stroke([(150, 196), (280, 150), (410, 196)], 10, PALE_D, taper=0.3)
    if kind in ('didi', 'mummy', 'dadi'):
        front_hair_parted(pen, kind)
        bindi(pen, 7 if kind == 'dadi' else 9)
        earrings(pen)
    if kind == 'didi':
        glasses_round(pen)
    if kind == 'dadi':
        glasses_round(pen, 4.5)
    if kind in ('princess', 'pinky'):
        front_hair_parted(pen, kind)
        earrings(pen)
    if kind == 'princess':
        pen.stroke([(280, 108), (280, 196)], 3, GOLD, taper=0.05)
        pen.poly(ell(280, 206, 14, 18, 10), GOLD, jit=0.2)
        pen.stroke(ell(280, 206, 14, 18, 12), 2.6, INK, closed=True)
        pen.disc(280, 206, 5, RED)
        pen.stroke(ell(306, 372, 16, 16, 14), 4, GOLD, closed=True)
        du = [(110, 260), (130, 150), (210, 96), (280, 84), (350, 96), (430, 150), (450, 260)]
        pen.stroke(du, 16, RED, taper=0.05, press=0.1)
        pen.stroke([(x, y - 9) for x, y in du], 3, INK, taper=0.1)
        pen.ticks_along(du, 22, 5, 1.57, 2.4, GOLD, 0.1)
    if kind == 'maid':
        cloth = [(96, 380), (104, 200), (180, 110), (280, 90), (380, 110), (456, 200), (464, 380), (420, 260), (280, 196), (140, 260)]
        pen.poly(cloth, PALE_D, smooth=False, jit=0.6)
        pen.stroke(cloth + [cloth[0]], 4, INK, smooth=False, taper=0.05)
        bindi(pen, 6)
    if kind == 'chintu':
        h = [(130, 240), (128, 160), (170, 110), (230, 84), (300, 80), (370, 96), (420, 140), (436, 230), (400, 190), (360, 200),
             (330, 168), (290, 196), (250, 166), (200, 200), (170, 186)]
        pen.poly(h, INK, smooth=False, jit=1.0)
        for k in range(6):
            pen.tick(180 + k * 40, 110 + (k % 2) * 14, -1.0 + k * 0.3, 22, 2, PALE_D)
    if kind == 'citizen':
        h = [(140, 230), (150, 160), (210, 112), (290, 100), (370, 112), (420, 160), (424, 230), (360, 184), (250, 176)]
        pen.poly(h, INK, smooth=False, jit=0.5)
        pen.poly([(240, 378), (280, 370), (320, 378), (316, 388), (280, 382), (244, 388)], INK, smooth=False, jit=0.3)
    if kind == 'mp':
        h = [(132, 250), (140, 170), (200, 118), (290, 104), (380, 116), (428, 170), (432, 250), (400, 196), (240, 168), (170, 200)]
        pen.poly(h, PALE_D, smooth=False, jit=0.5)
        pen.stroke(h + [h[0]], 3.6, INK, smooth=False, taper=0.05)
        pen.stroke([(240, 120), (226, 180)], 3, INK, taper=0.3)
        stache(pen, INK, 0.9)
    if kind == 'judge':
        for s in (-1, 1):
            t = [(280 + s * 150, 230), (280 + s * 170, 300), (280 + s * 156, 360), (280 + s * 136, 300)]
            pen.poly(t, PALE_D, jit=0.5)
            pen.stroke(t, 3, INK, closed=True)
        glasses_round(pen, 4.5)
    if kind == 'fufa':
        for s in (-1, 1):
            t = [(280 + s * 140, 200), (280 + s * 172, 260), (280 + s * 168, 336), (280 + s * 140, 316), (280 + s * 132, 250)]
            pen.poly(t, INK, jit=0.5)
        pen.stroke([(220, 150), (300, 134), (340, 150)], 4, INK, taper=0.2)
        pen.stroke([(230, 162), (310, 148)], 3, INK, taper=0.3)
        glasses_round(pen, 7.5)
        stache(pen, INK, 1.25, curl=True)
    if kind == 'tantrik':
        st = [(130, 260), (150, 160), (220, 110), (280, 100), (340, 110), (410, 160), (430, 260), (380, 200), (280, 186), (180, 200)]
        pen.poly(st, INK, smooth=False, jit=1.6)
        for k in range(3):
            pen.stroke([(220, 214 + k * 12), (340, 214 + k * 12)], 4, PALE, taper=0.2)
        pen.disc(280, 238, 7, hexc('c8282a'))
        beard(pen, INK, dj, 170)
        stache(pen, INK, 1.0)
    if kind == 'sage':
        pen.poly(ell(280, 96, 32, 28, 12), PALE_D, jit=0.4)
        pen.stroke(ell(280, 96, 32, 28, 14), 3.4, INK, closed=True)
        for k in range(3):
            pen.stroke([(224, 214 + k * 12), (336, 214 + k * 12)], 4, PALE, taper=0.2)
        pen.disc(280, 240, 7, hexc('c8282a'))
        beard(pen, PALE, dj, 210)
        stache(pen, PALE, 0.95)
    if kind == 'king':
        tb = [(112, 240), (118, 150), (170, 90), (280, 62), (390, 90), (442, 150), (448, 240), (280, 214)]
        pen.poly(tb, GOLD, jit=0.6)
        pen.clip(pen.mask(tb), [(80, 40), (250, 40), (230, 260), (80, 260)], GOLD_D)
        for k in range(4):
            pen.stroke([(120, 200 - k * 34), (280, 180 - k * 40), (440, 200 - k * 34)], 5, RED, taper=0.05)
        pen.stroke(tb[:7], 4.6, INK, taper=0.15)
        pen.poly(ell(280, 150, 20, 26, 12), RED, jit=0.3)
        pen.stroke(ell(280, 150, 20, 26, 14), 3, INK, closed=True)
        pen.stroke([(290, 130), (330, 60), (350, 30)], 10, PALE, taper=0.3)
        stache(pen, INK, 1.3, curl=True)


def torso(pen, kind, m):
    """Garment detail painted inside the torso mask m (torso canvas 720x800, neck ~ (360,70))."""
    if kind in ('didi', 'mummy'):
        band = [(150, 110), (300, 70), (600, 700), (470, 790)]
        pen.clip(m, band, RED if kind == 'didi' else GOLD)
        pen.stroke([(150, 110), (470, 790)], 4, INK, smooth=False, taper=0.05)
        pen.stroke([(300, 70), (600, 700)], 4, INK, smooth=False, taper=0.05)
        pen.ticks_along([(160, 130), (480, 780)], 20, 8, 1.57, 2.4, GOLD if kind == 'didi' else RED, 0.1)
        if kind == 'mummy':
            pen.stroke([(300, 110), (360, 240), (420, 110)], 4, INK, taper=0.05)
            pen.disc(360, 250, 11, GOLD)
    if kind == 'princess':
        for k in range(30):
            pen.disc(pen.rng.uniform(150, 580), pen.rng.uniform(160, 760), 5, GOLD)
        pen.stroke([(270, 100), (360, 210), (450, 100)], 10, GOLD, taper=0.05)
        for k in range(7):
            pen.disc(290 + k * 24, 140 + abs(k - 3) * -12 + 60, 7, PALE)
        pen.clip(m, [(380, 60), (470, 60), (660, 560), (580, 620)], GOLD_D)
    if kind == 'dadi':
        for r in range(12):
            pen.ticks_along([(110, 160 + r * 52), (360, 168 + r * 52), (610, 160 + r * 52)], 16, 7, 1.57, 2, PALE, 0.15)
    if kind == 'tantrik' or kind == 'sage':
        drape = [(120, 120), (330, 80), (620, 760), (420, 790)]
        pen.clip(m, drape, INK if kind == 'tantrik' else RED_D)
        for k in range(16):
            a = np.pi * (0.1 + k * 0.05)
            x, y = 360 + 150 * np.cos(a), 110 + 170 * np.sin(a)
            pen.disc(x, y, 9, hexc('6a3a24'))
            pen.stroke(ell(x, y, 9, 9, 8), 1.8, INK, closed=True)
    if kind == 'king':
        pen.clip(m, [(100, 380), (640, 380), (640, 450), (100, 450)], RED)
        for k in range(9):
            pen.disc(300 + k * 15, 120 + abs(k - 4) * -10 + 50, 6, PALE)
    if kind == 'mp':
        for s in (-1, 1):
            jk = [(360 + s * 240, 140), (360 + s * 90, 70), (360 + s * 30, 200), (360 + s * 36, 780), (360 + s * 250, 780), (360 + s * 270, 320)]
            pen.poly(jk, COB_DD, smooth=False, jit=0.6)
            pen.stroke(jk + [jk[0]], 4, INK, smooth=False, taper=0.05)
        for k in range(4):
            pen.disc(400, 260 + k * 110, 9, GOLD)
    if kind == 'judge':
        pen.poly([(330, 110), (356, 110), (352, 230), (326, 230)], PALE, smooth=False, jit=0.3)
        pen.poly([(364, 110), (390, 110), (394, 230), (368, 230)], PALE, smooth=False, jit=0.3)
        pen.stroke([(330, 110), (352, 230)], 3, INK, smooth=False)
        pen.stroke([(390, 110), (368, 230)], 3, INK, smooth=False)
    if kind == 'fufa':
        for s in (-1, 1):
            pk = [(360 + s * 70, 250), (360 + s * 190, 250), (360 + s * 190, 350), (360 + s * 70, 350)]
            pen.poly(pk, hexc('8a7044'), smooth=False, jit=0.4)
            pen.stroke(pk + [pk[0]], 3.4, INK, smooth=False, taper=0.03)
            pen.stroke([(360 + s * 70, 280), (360 + s * 190, 280)], 3, INK, taper=0.1)
        pen.stroke([(150, 540), (570, 540)], 22, hexc('5a4024'), taper=0.02)
    if kind == 'chintu':
        for x in (320, 400):
            pen.stroke([(x, 120), (x - 6, 300)], 5, PALE, taper=0.1)
            pen.disc(x - 6, 304, 8, PALE)
        pen.poly([(200, 520), (520, 520), (500, 640), (220, 640)], tuple(int(v * .82) for v in RED[:3]) + (255,), smooth=False, jit=0.4)
        pen.stroke([(200, 520), (520, 520), (500, 640), (220, 640), (200, 520)], 3.4, INK, smooth=False, taper=0.03)
    if kind == 'pinky':
        for k in range(14):
            pen.stroke([(300 + (k % 2) * 120, 150 + k * 40), (300 + (k % 2) * 120 + 18, 162 + k * 40)], 4, RED, taper=0.2)


def kinds():
    import art_body as AB
    D = {'didi': (GOLD, GOLD_D), 'mp': (PALE, PALE_D), 'judge': (hexc('1a1626'), hexc('0c0a14')), 'citizen': (COB, COB_D),
         'princess': (RED, RED_D), 'maid': (PALE_D, hexc('a8987a')), 'tantrik': (hexc('3a2a2a'), hexc('1c1414')),
         'sage': (GOLD, GOLD_D), 'king': (GOLD, GOLD_D),
         'fufa': (hexc('b09060'), hexc('8a7044')), 'chintu': (RED, RED_D), 'mummy': (COB, COB_D), 'dadi': (PALE_D, hexc('a8987a')),
         'pinky': (PALE, PALE_D)}
    for k, (b, s) in D.items():
        AB.KIND[k] = dict(base=b, shade=s, plaid=(k == 'citizen'))
