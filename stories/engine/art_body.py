import numpy as np
from PIL import Image, ImageOps
from kit import *
from PIL import ImageFont

TW, TH = 720, 800
TPIV = (360, 70)          # neck base
SHOULDER = {'L': (130, 190), 'R': (590, 190)}   # in torso canvas px

UW, UH = 220, 300
UPIV = (110, 70)          # shoulder joint
FW, FH = 180, 300
FPIV = (90, 50)           # elbow
HWc, HHc = 300, 340
HPIVc = (150, 60)         # wrist

PLAID_L = hexc('5a74d6')


def plaid(pen, mask, box, dark, light, step=34, tilt=0.0, seedtag=0):
    x0, y0, x1, y1 = box
    for k in range(int((x1 - x0) / step) + 2):
        x = x0 + k * step
        pen.clip(mask, [(x, y0), (x + 6, y0), (x + 6 + tilt, y1), (x + tilt, y1)], dark)
        if k % 2 == 0:
            pen.clip(mask, [(x + 14, y0), (x + 16, y0), (x + 16 + tilt, y1), (x + 14 + tilt, y1)], light)
    for k in range(int((y1 - y0) / step) + 2):
        y = y0 + k * step
        pen.clip(mask, [(x0, y), (x1, y), (x1, y + 6), (x0, y + 6)], dark)
        if k % 2 == 0:
            pen.clip(mask, [(x0, y + 14), (x1, y + 14), (x1, y + 16), (x0, y + 16)], light)


KIND = {
    'contractor': dict(base=COB, shade=COB_D, plaid=True),
    'attacker': dict(base=COB_D, shade=COB_DD, plaid=False),
    'analyst': dict(base=PALE, shade=PALE_D, plaid=False),
    'caller': dict(base=RED, shade=RED_D, plaid=False),
    'agent': dict(base=PALE, shade=PALE_D, plaid=False),
    'guest': dict(base=GOLD, shade=GOLD_D, plaid=False),
    'manager': dict(base=RED, shade=RED_D, plaid=False),
    'engineer': dict(base=PALE_D, shade=hexc('8c9cb4'), plaid=False),
    'tech': dict(base=PALE, shade=PALE_D, plaid=False),
    'foreman': dict(base=RED, shade=RED_D, plaid=False),
    'dev': dict(base=COB, shade=COB_D, plaid=False),
    'hacker': dict(base=hexc('222a44'), shade=COB_DD, plaid=False),
    'chief': dict(base=COB_DD, shade=hexc('0a0d1c'), plaid=False),
    'ceo': dict(base=COB, shade=COB_D, plaid=False),
    'verma': dict(base=PALE, shade=PALE_D, plaid=False),
    'courier': dict(base=RED, shade=RED_D, plaid=False),
    'cop': dict(base=GOLD, shade=GOLD_D, plaid=False),
    'cbi': dict(base=COB_DD, shade=hexc('0a0e20'), plaid=False),
}


def draw_torso(seed=11, kind='contractor'):
    if kind not in KIND:
        import art_extra; art_extra.kinds()
    K = KIND[kind]
    pen = Pen(TW, TH, ss=2, seed=seed)
    shape = [(262, 52), (168, 100), (104, 176), (92, 300), (106, 560), (124, 780), (596, 780), (614, 560), (628, 300),
             (616, 176), (552, 100), (458, 52)]
    pen.poly(shape, K['base'], jit=0.8)
    m = pen.mask(shape)
    pen.clip(m, [(60, 40), (350, 40), (318, 300), (352, 520), (330, 800), (60, 800)], K['shade'])   # shade side
    if K['plaid']:
        plaid(pen, m, (60, 40, 660, 800), COB_DD, PLAID_L, 52, 4)
    pen.stroke(shape[:12], 5, INK, closed=True, taper=0.2)
    # neck (under collar)
    pen.reseed(seed + 1)
    pen.capsule([(360, 30), (360, 130)], [64, 70], SAL_D, 3.6)
    pen.reseed(seed + 2)
    if kind in ('attacker', 'hacker'):
        pen.capsule([(300, 70), (360, 112), (420, 70)], [40, 48, 40], COB_DD, 4.0)
        pen.stroke([(318, 130), (312, 300)], 5.6, PALE, taper=0.1)
        pen.stroke([(402, 130), (408, 300)], 5.6, PALE, taper=0.1)
        pen.disc(312, 304, 7, GOLD); pen.disc(408, 304, 7, GOLD)
        pen.stroke([(360, 150), (360, 780)], 3.4, INK, taper=0.1)
        pen.poly([(250, 560), (470, 560), (500, 760), (220, 760)], K['shade'], smooth=False, jit=0.6)
        pen.stroke([(250, 560), (470, 560), (500, 760), (220, 760), (250, 560)], 3.6, INK, smooth=False, taper=0.05)
    elif kind in __import__('art_extra').NX:
        pen.reseed(seed + 2)
        nk = [(262, 52), (300, 150), (360, 190), (420, 150), (458, 52)]
        pen.poly(nk + [(360, 40)], SAL_D, jit=0.4)
        pen.stroke(nk, 4.4, INK, taper=0.1)
        if kind in ('chintu', 'citizen', 'mp', 'judge', 'fufa', 'king'):
            pen.stroke([(360, 190), (360, 780)], 3.4, INK, taper=0.1)
    else:
        pen.reseed(seed + 2)
        # collar: pale lilac points either side of a V
        cl = [(286, 44), (360, 132), (326, 176), (228, 100), (258, 56)]
        cr = [(2 * 360 - x, y) for x, y in cl]
        pen.poly(cl, PALE_D, smooth=False, jit=0.6)
        pen.poly(cr, PALE, smooth=False, jit=0.6)
        pen.stroke(cl + [cl[0]], 4, INK, closed=False, smooth=False, taper=0.05)
        pen.stroke(cr + [cr[0]], 4, INK, closed=False, smooth=False, taper=0.05)
        pen.stroke([(360, 132), (360, 780)], 3.4, INK, taper=0.1)               # placket
        for k in range(5):
            y = 230 + k * 110
            pen.disc(375, y, 11, PALE)
            pen.stroke([(375 + 11 * np.cos(a), y + 11 * np.sin(a)) for a in np.linspace(0, 6.28, 14)], 2.6, INK, closed=True)
            pen.disc(372, y - 2, 2, INK); pen.disc(378, y + 2, 2, INK)
        # chest pocket + gold badge
        pen.poly([(448, 270), (556, 270), (556, 370), (448, 370)], COB, smooth=False, jit=0.5)
        pk = pen.mask([(448, 270), (556, 270), (556, 370), (448, 370)], smooth=False)
        plaid(pen, pk, (440, 260, 570, 380), COB_DD, PLAID_L, 52, 4)
        pen.stroke([(448, 270), (556, 270), (556, 370), (448, 370), (448, 270)], 3.4, INK, smooth=False, taper=0.05)
        pen.stroke([(448, 300), (502, 316), (556, 300)], 3.0, INK)
        pen.poly([(478, 322), (528, 322), (528, 350), (478, 350)], GOLD, jit=0.5)
        pen.stroke([(478, 322), (528, 322), (528, 350), (478, 350), (478, 322)], 2.6, INK, smooth=False, taper=0.05)
        pen.stroke([(488, 336), (518, 336)], 2.4, INK, taper=0.3)
    if kind == 'analyst':
        pen.reseed(seed + 3)
        for sgn in (-1, 1):
            vp = [(360 + sgn * 230, 120), (360 + sgn * 80, 60), (360 + sgn * 28, 170), (360 + sgn * 34, 780), (360 + sgn * 240, 780), (360 + sgn * 264, 300)]
            pen.poly(vp, COB_D if sgn < 0 else COB, smooth=False, jit=0.6)
            pen.stroke(vp + [vp[0]], 4, INK, smooth=False, taper=0.05)
        pen.stroke([(318, 90), (352, 260), (360, 330)], 5, RED, taper=0.05)
        pen.stroke([(402, 90), (368, 260), (360, 330)], 5, RED, taper=0.05)
        pen.poly([(330, 330), (392, 330), (392, 410), (330, 410)], GOLD, smooth=False, jit=0.4)
        pen.stroke([(330, 330), (392, 330), (392, 410), (330, 410), (330, 330)], 3.4, INK, smooth=False, taper=0.05)
        pen.stroke([(342, 372), (380, 372)], 3, INK, taper=0.2)
    if kind == 'agent':
        pen.reseed(seed + 4)
        tie = [(338, 132), (382, 132), (396, 210), (374, 440), (360, 462), (346, 440), (324, 210)]
        pen.poly(tie, COB, smooth=False, jit=0.5)
        pen.stroke(tie + [tie[0]], 4, INK, smooth=False, taper=0.05)
        for k in range(6):
            pen.stroke([(340 + k * 4, 180 + k * 40), (380 - k * 4, 200 + k * 40)], 3, COB_DD, taper=0.2)
        pen.stroke([(300, 90), (340, 240)], 5, RED, taper=0.05)
        pen.poly([(440, 300), (506, 300), (506, 380), (440, 380)], GOLD, smooth=False, jit=0.4)
        pen.stroke([(440, 300), (506, 300), (506, 380), (440, 380), (440, 300)], 3.4, INK, smooth=False, taper=0.05)
        pen.stroke([(452, 340), (494, 340)], 3, INK, taper=0.2)
    if kind == 'verma':
        pen.reseed(seed + 20)
        for sgn in (-1, 1):
            vp = [(360 + sgn * 230, 130), (360 + sgn * 90, 70), (360 + sgn * 30, 190), (360 + sgn * 36, 780), (360 + sgn * 244, 780), (360 + sgn * 262, 320)]
            pen.poly(vp, COB_D if sgn < 0 else COB, smooth=False, jit=0.6)
            pen.stroke(vp + [vp[0]], 4, INK, smooth=False, taper=0.05)
            for r_ in range(10):
                pen.ticks_along([(360 + sgn * 60, 220 + r_ * 54), (360 + sgn * 220, 230 + r_ * 54)], 14, 8, 1.57, 2, COB_DD, 0.15)
    if kind == 'cop':
        pen.reseed(seed + 21)
        for sgn in (-1, 1):
            pk = [(360 + sgn * 70, 240), (360 + sgn * 190, 240), (360 + sgn * 190, 350), (360 + sgn * 70, 350)]
            pen.poly(pk, GOLD_D, smooth=False, jit=0.4)
            pen.stroke(pk + [pk[0]], 3.4, INK, smooth=False, taper=0.03)
            pen.stroke([(360 + sgn * 70, 272), (360 + sgn * 190, 272)], 3, INK, taper=0.1)
            ep = [(360 + sgn * 160, 96), (360 + sgn * 250, 132), (360 + sgn * 240, 160), (360 + sgn * 150, 124)]
            pen.poly(ep, GOLD_D, smooth=False, jit=0.3)
            pen.stroke(ep + [ep[0]], 3, INK, smooth=False, taper=0.03)
        pen.poly([(440, 380), (540, 380), (540, 410), (440, 410)], INK, smooth=False, jit=0.3)
        pen.stroke([(300, 90), (250, 260)], 5, RED, taper=0.05)
    if kind == 'cbi':
        pen.reseed(seed + 22)
        pen.poly([(296, 60), (360, 280), (424, 60), (384, 52), (360, 100), (336, 52)], PALE, smooth=False, jit=0.4)
        tie = [(342, 130), (378, 130), (390, 200), (374, 420), (360, 440), (346, 420), (330, 200)]
        pen.poly(tie, RED_D, smooth=False, jit=0.5)
        pen.stroke(tie + [tie[0]], 4, INK, smooth=False, taper=0.05)
        pen.stroke([(296, 80), (330, 300)], 5, GOLD, taper=0.05)
        pen.poly([(300, 300), (366, 300), (366, 380), (300, 380)], PALE, smooth=False, jit=0.4)
        pen.stroke([(300, 300), (366, 300), (366, 380), (300, 380), (300, 300)], 3, INK, smooth=False, taper=0.05)
    if kind == 'dev':
        f_ = ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'fonts', 'Poppins-Bold.ttf'), int(110 * pen.ss))
        pen.d.text((360 * pen.ss, 470 * pen.ss), '</>', font=f_, fill=GOLD, anchor='mm')
    if kind == 'chief':
        pen.reseed(seed + 10)
        pen.poly([(296, 60), (360, 280), (424, 60), (384, 52), (360, 100), (336, 52)], PALE, smooth=False, jit=0.4)
        pen.stroke([(296, 60), (360, 280), (424, 60)], 3.4, INK, smooth=False, taper=0.05)
        tie = [(340, 130), (380, 130), (394, 200), (376, 420), (360, 440), (344, 420), (326, 200)]
        pen.poly(tie, RED, smooth=False, jit=0.5)
        pen.stroke(tie + [tie[0]], 4, INK, smooth=False, taper=0.05)
    if kind == 'manager':
        pen.reseed(seed + 6)
        for r_ in range(16):
            pen.ticks_along([(110, 150 + r_ * 38), (360, 160 + r_ * 38), (620, 150 + r_ * 38)], 14, 8, 1.57, 2, RED_D, 0.15)
    if kind == 'engineer':
        pen.reseed(seed + 7)
        pen.stroke([(300, 90), (340, 240)], 5, GOLD, taper=0.05)
        pen.poly([(440, 300), (506, 300), (506, 380), (440, 380)], PALE, smooth=False, jit=0.4)
        pen.stroke([(440, 300), (506, 300), (506, 380), (440, 380), (440, 300)], 3.4, INK, smooth=False, taper=0.05)
    if kind == 'tech':
        pen.reseed(seed + 8)
        tie = [(338, 132), (382, 132), (394, 200), (380, 400), (360, 420), (340, 400), (326, 200)]
        pen.poly(tie, RED, smooth=False, jit=0.5)
        pen.stroke(tie + [tie[0]], 4, INK, smooth=False, taper=0.05)
        pen.stroke([(300, 90), (330, 280)], 5, COB, taper=0.05)
    if kind == 'foreman':
        pen.reseed(seed + 9)
        for y0 in (250, 480):
            pen.clip(m, [(60, y0), (700, y0), (700, y0 + 54), (60, y0 + 54)], PALE)
        for x0 in (190, 530):
            pen.clip(m, [(x0, 90), (x0 + 52, 90), (x0 + 52, 780), (x0, 780)], PALE)
    if kind == 'guest':
        pen.reseed(seed + 5)
        for k in range(26):
            x, y = pen.rng.uniform(130, 600), pen.rng.uniform(180, 740)
            if 300 < x < 420 and y < 260:
                continue
            col = RED if k % 2 else PALE
            for a in range(5):
                pen.disc(x + 11 * np.cos(a * 1.2566), y + 11 * np.sin(a * 1.2566), 7.5, col)
            pen.disc(x, y, 6, GOLD_D)
        for k in range(14):
            a = np.pi * (0.1 + k * 0.062)
            pen.disc(360 + 138 * np.cos(a), 120 + 112 * np.sin(a), 14, (RED, PALE, GOLD)[k % 3])
            pen.stroke([(360 + 138 * np.cos(a) - 14, 120 + 112 * np.sin(a)), (360 + 138 * np.cos(a) + 14, 120 + 112 * np.sin(a))], 1.8, INK, smooth=False, taper=0.1)
    # cloth wrinkles
    for pts in ([(110, 300), (170, 340), (182, 420)], [(610, 300), (550, 340), (540, 420)],
                [(268, 520), (296, 590), (290, 660)], [(452, 520), (424, 600), (432, 670)]):
        pen.stroke(pts, 3.0, INK, taper=0.3)
    # stitched seams + dash rows (knit/woven texture)
    pen.ticks_along([(140, 130), (110, 250)], 9, 6, 1.5, 1.8, COB_DD, 0.2)
    pen.reseed(seed + 9)
    import art_extra as AX
    AX.torso(pen, kind, m)
    return pen.img


def sleeve_cap(pen, cx, cy, r, fill):
    pen.capsule([(cx, cy), (cx, cy + 1)], [r, r], fill, 3.8)


def draw_upper(lit, seed=21, kind='contractor'):
    pen = Pen(UW, UH, ss=3, seed=seed)
    K = KIND[kind]
    fill = K['base'] if lit else K['shade']
    dark = COB_DD
    chain, r = pen.capsule([(110, 70), (110, 150), (110, 236)], [58, 52, 46], fill, 3.6)
    shape = [(50, 10), (170, 10), (160, 290), (60, 290)]
    # clip plaid to the sleeve: rebuild mask from the filled capsule alpha
    alpha = pen.img.split()[3]
    if K['plaid']:
        plaid(pen, alpha, (40, 0, 190, 300), dark, PLAID_L if lit else COB, 48, 4)
    pen.reseed(seed + 1)
    pen.stroke([(78, 120), (96, 150), (86, 200)], 3.0, INK, taper=0.3)
    pen.stroke([(150, 100), (138, 140), (146, 180)], 2.6, INK, taper=0.3)
    # outline again on top for crisp line
    pen.stroke([(52, 72), (54, 150), (66, 236)], 4.2, INK, taper=0.2)
    pen.stroke([(168, 72), (166, 150), (154, 236)], 4.2, INK, taper=0.2)
    return pen.img


def draw_forearm(lit, seed=31, kind='contractor'):
    K = KIND[kind]
    pen = Pen(FW, FH, ss=3, seed=seed)
    skin = SAL if lit else SAL_D
    pen.capsule([(90, 50), (90, 140), (90, 232)], [44, 38, 31], skin, 3.4)
    alpha = pen.img.split()[3]
    sh = [(0, 0), (80, 0), (74, 160), (84, 300), (0, 300)]
    if lit:
        pen.clip(alpha, sh, SAL_D)
        pen.clip(alpha, [(112, 80), (140, 80), (136, 200), (108, 220)], SAL_L)
    # rolled sleeve cuff
    pen.reseed(seed + 1)
    cp = Pen(FW, FH, ss=3, seed=seed + 5)
    cp.capsule([(90, 40), (90, 92)], [54, 50], K['base'] if lit else K['shade'], 3.6)
    if K['plaid']:
        plaid(cp, cp.img.split()[3], (30, 0, 150, 110), COB_DD, PLAID_L if lit else COB, 36, 3)
    pen.img.alpha_composite(cp.img)
    pen.stroke([(40, 96), (90, 108), (140, 96)], 3.6, INK, taper=0.2)
    # hair ticks, tendons, wrist bone
    pen.reseed(seed + 2)
    for k in range(46):
        x = pen.rng.uniform(62, 120)
        y = pen.rng.uniform(112, 214)
        pen.tick(x, y, np.pi / 2 + pen.rng.uniform(-0.5, 0.5), pen.rng.uniform(5, 9), 1.7, INKR)
    pen.stroke([(76, 130), (80, 180), (82, 226)], 2.4, INKR, taper=0.3)
    pen.stroke([(104, 140), (100, 190), (98, 228)], 2.4, INKR, taper=0.3)
    pen.stroke([(112, 214), (122, 224), (116, 236)], 2.6, INK, taper=0.3)
    return pen.img


def draw_hand(variant, lit, seed=41):
    pen = Pen(HWc, HHc, ss=3, seed=seed)
    skin = SAL if lit else SAL_D
    light = SAL_L if lit else SAL
    nail = hexc('8c2f2c')
    # finger chains for a right hand seen from the back, pointing down
    base_x = [116, 143, 170, 195]
    lens = [66, 74, 68, 54]
    chains = []
    for i, bx in enumerate(base_x):
        L = lens[i]
        if variant == 'open':
            ang = [-0.30, -0.08, 0.12, 0.34][i]
            pts = [(bx, 150)]
            for seg in (0.38, 0.34, 0.28):
                x, y = pts[-1]
                pts.append((x + np.sin(ang) * L * seg, y + np.cos(ang) * L * seg))
        elif variant == 'relax':
            pts = [(bx, 150), (bx - 2 + i * 0.6, 150 + L * .4), (bx - 6 + i * .8, 150 + L * .72), (bx - 14 + i * 1.5, 150 + L * .92)]
        elif variant == 'point':
            if i == 0:
                pts = [(bx, 150), (bx - 2, 150 + 32), (bx - 3, 150 + 64), (bx - 3, 150 + 90)]
            else:
                pts = [(bx, 150), (bx - 1, 150 + 22), (bx - 7, 150 + 38), (bx - 15, 150 + 34)]
        chains.append(pts)
    # thumb
    if variant == 'open':
        th = [(106, 108), (76, 124), (60, 152)]
    elif variant == 'point':
        th = [(106, 108), (84, 130), (86, 156)]
    else:
        th = [(106, 108), (80, 132), (76, 160)]
    pen.reseed(seed + 1)
    pen.capsule(th, [21, 18, 15.5], skin, 3.2)
    pen.tick(74, 150, 0, 22, 2.0, INKR); pen.tick(70, 140, 0.2, 18, 2.0, INKR)
    order = [3, 2, 0, 1] if variant != 'point' else [3, 2, 1, 0]
    for i in order:
        pen.reseed(seed + 10 + i)
        pts = chains[i]
        pen.capsule(pts, [17, 15.5, 14, 12] if i != 3 else [14.5, 13, 11.5, 10], skin, 3.2)
        # crease ticks at the joints, a ring on the third finger, short dark nail at the tip
        for j in (1, 2):
            if variant == 'point' and i != 0 and j == 2:
                continue
            x, y = pts[j]
            pen.stroke([(x - 8, y - 1), (x, y + 2), (x + 8, y - 1)], 2.2, INKR, taper=0.3)
        if i == 2 and lit:
            x, y = pts[1]
            pen.stroke([(x - 13, y - 14), (x, y - 11), (x + 13, y - 14)], 6.4, INK, taper=0.05)
            pen.stroke([(x - 12, y - 14), (x, y - 11), (x + 12, y - 14)], 3.6, GOLD, taper=0.05)
        x, y = pts[-1]
        px, py = pts[-2]
        a = np.arctan2(y - py, x - px)
        nx, ny = x - np.cos(a) * 5, y - np.sin(a) * 5
        pen.poly([(nx - 6, ny - 5), (nx + 6, ny - 5), (nx + 5, ny + 6), (nx - 5, ny + 6)], nail, jit=0.3)
        pen.stroke([(nx - 6, ny - 5), (nx + 6, ny - 5), (nx + 5, ny + 6), (nx - 5, ny + 6)], 1.8, INK, closed=True)
    # palm / back of hand covers finger bases
    pen.reseed(seed + 30)
    palm = [(112, 40), (190, 40), (206, 96), (206, 150), (194, 168), (150, 172), (106, 166), (94, 130), (96, 80)]
    pen.poly(palm, skin, jit=0.6)
    pm = pen.mask(palm)
    pen.clip(pm, [(80, 30), (140, 30), (130, 100), (140, 200), (80, 200)], SAL_D if lit else hexc('a8423d'))
    pen.clip(pm, [(160, 60), (200, 70), (202, 120), (170, 110)], light)
    pen.stroke(palm[:6], 4.0, INK, taper=0.25)
    pen.stroke(palm[5:] + [palm[0]], 4.0, INK, taper=0.25)
    # knuckle bumps + tendon lines + hair ticks
    for bx in base_x:
        pen.reseed(seed + int(bx))
        pen.disc(bx, 158, 9.5, light)
        pen.stroke([(bx - 9, 154), (bx, 148), (bx + 9, 154)], 2.4, INK, taper=0.3)
        pen.stroke([(bx, 60), (bx - 1, 100), (bx, 138)], 2.0, INKR, taper=0.3)
    for k in range(28):
        pen.tick(pen.rng.uniform(112, 192), pen.rng.uniform(60, 136), np.pi / 2 + pen.rng.uniform(-.6, .6),
                 pen.rng.uniform(4, 7), 1.5, INKR)
    # wrist stub blends into the forearm
    pen.capsule([(150, 20), (150, 70)], [33, 33], skin, 0.0)
    return pen.img


def hand_left(img):
    return ImageOps.mirror(img)


if __name__ == '__main__':
    import time
    t = time.time()
    sheet = Image.new('RGBA', (1500, 760), (46, 68, 181, 255))
    tor = draw_torso()
    ua = draw_upper(True)
    fa = draw_forearm(True)
    hs = [draw_hand(v, True) for v in ('relax', 'open', 'point')]
    print('built', round(time.time() - t, 1))
    sheet.alpha_composite(tor.resize((int(TW * .8), int(TH * .8)), Image.LANCZOS), (10, 0))
    sheet.alpha_composite(ua.resize((UW * 2, UH * 2), Image.LANCZOS), (600, 0))
    sheet.alpha_composite(fa.resize((FW * 2, FH * 2), Image.LANCZOS), (800, 0))
    for i, h in enumerate(hs):
        sheet.alpha_composite(h.resize((HWc, HHc), Image.LANCZOS), (1000 + (i % 2) * 220, (i // 2) * 360))
    sheet.convert('RGB').save('body_sheet.png')
