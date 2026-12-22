import numpy as np
from PIL import Image
from kit import *

HW, HH = 560, 620
HPIV = (280, 500)  # neck joint

TEETH = hexc('f3ead8')
TONGUE = hexc('d9675d')
EXPR = {
    'smug':    dict(dj=0,  eyes='smug',  brow='cock', mouth='smirk', cap=0,  gaze=(-1, 0.4)),
    'blink':   dict(dj=0,  eyes='blink', brow='cock', mouth='smirk', cap=0,  gaze=(-1, 0.4)),
    'focus':   dict(dj=0,  eyes='open',  brow='flat', mouth='line',  cap=0,  gaze=(-1, 0.6)),
    'startle': dict(dj=24, eyes='wide',  brow='up',   mouth='o',     cap=5,  gaze=(-0.4, 0.2)),
    'smirk':   dict(dj=0,  eyes='smug',  brow='cock', mouth='smirk', cap=0,  gaze=(0, 0.2)),
    'talk':    dict(dj=18, eyes='smug',  brow='cock', mouth='o',     cap=0,  gaze=(0, 0.2)),
    'smile':   dict(dj=12, eyes='open',  brow='soft', mouth='grin',  cap=0,  gaze=(0, 0.2)),
    'grin':    dict(dj=14, eyes='smug',  brow='cock', mouth='grin',  cap=0,  gaze=(0, 0.2)),
    'cackle':  dict(dj=40, eyes='open',  brow='up',   mouth='open',  cap=6,  gaze=(0, 0.2)),
    'shock':   dict(dj=64, eyes='shock', brow='up',   mouth='open',  cap=20, gaze=(-0.3, 0.1)),
}


def ellipse_pts(cx, cy, rx, ry, n=18, a0=0, a1=2 * np.pi):
    t = np.linspace(a0, a1, n, endpoint=False)
    return [(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in t]


def barbed(path, amp=5.0, step=2):
    P = catmull(path, 6)
    out = []
    for i, p in enumerate(P):
        if i % step == 0:
            out.append(p + np.array([0, amp * (1 if (i // step) % 2 else -0.3)]))
        else:
            out.append(p)
    return out


def draw_head(name, seed=7, kind='contractor'):
    e = EXPR[name]
    dj = e['dj']
    nx = {'analyst': 0.9, 'caller': 0.95, 'agent': 1.06, 'manager': 1.05, 'engineer': 0.96, 'tech': 0.98, 'foreman': 1.08, 'chief': 1.04, 'ceo': 0.98, 'verma': 0.94, 'courier': 0.98, 'cop': 1.1, 'cbi': 0.92}.get(kind, __import__('art_extra').NX.get(kind, 1.0))
    import art_extra as AX
    SH = hexc('5c2236')
    pen = Pen(HW, HH, ss=3, seed=seed)

    def R(tag):  # reseed per part => identical redraw every time
        pen.reseed(seed * 1000 + hash(tag) % 997)

    if kind == 'attacker':
        R('hoodback')
        hood = [(70, 560), (52, 330), (96, 170), (190, 78), (280, 56), (370, 78), (464, 170), (508, 330), (490, 560)]
        pen.poly(hood, COB_DD, jit=1.0)
        pen.stroke(hood[:5], 4.6, INK, taper=0.2)
        pen.stroke(hood[4:], 4.6, INK, taper=0.2)
    AX.back(pen, kind, dj, R)
    # ---------- ears ----------
    R('ears')
    pen.capsule([(112, 292), (112, 318)], [24, 26], SAL_D, 3.4)
    pen.capsule([(448, 292), (448, 318)], [24, 26], SAL, 3.4)
    pen.stroke([(108, 284), (100, 300), (110, 316)], 2.8, INK)
    pen.stroke([(452, 284), (460, 300), (450, 316)], 2.8, INK)

    # ---------- head mass ----------
    R('head')
    outline = [(160, 170), (130, 226), (112, 292), (110, 366), (126, 426 + dj * .55), (186, 470 + dj * .9),
               (280, 490 + dj), (374, 470 + dj * .9), (434, 426 + dj * .55), (450, 366), (448, 292), (430, 226),
               (400, 170), (280, 140)]
    outline = [(280 + (x - 280) * nx, y) for x, y in outline]
    if kind in AX.FEMALE or kind == 'chintu':
        outline = [(280 + (x - 280) * (1 - 0.2 * max(0, (y - 330) / 170)), y) for x, y in outline]
    pen.poly(outline, SAL, jit=0.9)
    hm = pen.mask(outline)
    # shade side (hard diagonal split) + light patches
    pen.clip(hm, [(80, 130), (258, 150), (232, 262), (266, 342), (240, 424), (310, 600), (80, 600)], SAL_D)
    pen.clip(hm, [(334, 250), (428, 262), (436, 352), (384, 408), (340, 336)], SAL_L)
    pen.clip(hm, [(200, 430 + dj * .6), (360, 430 + dj * .6), (340, 470 + dj), (220, 470 + dj)], SAL_D)
    # skin texture: pores & stubble (ticks + dots)
    pen.stipple(hm, 90 if kind in AX.SMOOTH else 260, INKR, 1.1, (120, 170, 440, 500 + dj))
    for k in range(0 if kind in AX.NOSTUB else 70):
        a = pen.rng.uniform(0.15, 0.85) * np.pi
        x = 280 + np.cos(a) * pen.rng.uniform(112, 140) * (1 if pen.rng.rand() > .5 else 1)
        y = 360 + dj * .5 + np.sin(a) * pen.rng.uniform(70, 105)
        if 120 < x < 440 and 392 < y < 470 + dj:
            pen.tick(x, y, pen.rng.uniform(1.0, 2.1), pen.rng.uniform(4, 7), 1.8, INKR)
    if kind == 'attacker':
        pen.clip(hm, [(80, 150), (480, 150), (480, 346), (310, 330), (252, 352), (80, 358)], SH)
    # head outline in three overlapping pen strokes
    R('outline')
    pen.stroke(outline[0:6], 4.6, INK, taper=0.22)
    pen.stroke(outline[5:11], 4.6, INK, taper=0.2)
    pen.stroke(outline[10:14] + outline[0:2], 4.4, INK, taper=0.22)

    # chin shadow onto the neck + second chin
    R('chin')
    pen.stroke([(226, 462 + dj), (260, 474 + dj), (302, 474 + dj), (336, 462 + dj)], 3.0, INKR, taper=0.3)
    pen.stroke([(250, 484 + dj), (280, 490 + dj), (312, 484 + dj)], 2.2, INKR, taper=0.3)

    # ---------- cheek bags, folds, wrinkles ----------
    R('folds')
    pen.stroke([(238, 342), (214, 392), (206, 440 + dj * .5)], 3.4, INK, taper=0.25)
    pen.stroke([(322, 342), (346, 392), (354, 440 + dj * .5)], 3.4, INK, taper=0.25)
    if kind not in AX.SMOOTH: pen.stroke([(166, 352), (176, 404 + dj * .5), (206, 448 + dj * .8)], 2.6, INKR, taper=0.25)
    if kind not in AX.SMOOTH: pen.stroke([(394, 352), (384, 404 + dj * .5), (354, 448 + dj * .8)], 2.6, INKR, taper=0.25)
    for (cx, side) in (() if kind in AX.SMOOTH else ((190, -1), (370, 1))):  # crow's feet
        for k in range(3):
            pen.tick(cx + side * 38, 274 + k * 9, side * 0.15 + (k - 1) * 0.35 + (0 if side > 0 else np.pi), 14, 2.0, INKR)

    # ---------- eyes ----------
    R('eyes')
    gx, gy = e['gaze']
    for (cx, cy, shade) in ((222, 284, True), (338, 284, False)):
        skin = SH if kind == 'attacker' else (SAL_D if shade else SAL)
        mode = e['eyes']
        if mode in ('smug', 'open', 'wide'):
            rx, ry = {'smug': (24, 15), 'open': (24, 17), 'wide': (26, 24)}[mode]
            pen.poly(ellipse_pts(cx, cy, rx, ry), PALE, jit=0.4)
            pen.disc(cx + gx * 5.5, cy + gy * 4, 6.8 if mode != 'wide' else 5.4, INK)
            pen.disc(cx + gx * 5.5 - 2, cy + gy * 4 - 2, 1.6, PALE)
            pen.stroke(ellipse_pts(cx, cy, rx, ry, 20), 2.6, INK, closed=True, press=0.2)
            if mode == 'smug':  # heavy hooded lid covers the upper half
                pen.poly([(cx - rx - 3, cy - ry - 4), (cx + rx + 3, cy - ry - 4), (cx + rx + 2, cy - 3),
                          (cx, cy - 6 if shade else cy - 4), (cx - rx - 2, cy - 2)], skin, smooth=False, jit=0.3)
                pen.stroke([(cx - rx - 4, cy - 2), (cx - 8, cy - 6), (cx + 10, cy - 6), (cx + rx + 5, cy - 1)], 6.2, INK)
                pen.stroke([(cx - rx, cy - 16), (cx, cy - 22), (cx + rx, cy - 16)], 2.6, INKR, taper=0.3)
            elif mode == 'open':
                pen.stroke([(cx - rx - 3, cy - 8), (cx - 6, cy - 17), (cx + 12, cy - 17), (cx + rx + 3, cy - 7)], 5.2, INK)
            else:
                pen.stroke([(cx - rx - 2, cy - 14), (cx, cy - 27), (cx + rx + 2, cy - 14)], 4.2, INK)
        elif mode == 'blink':
            pen.stroke([(cx - 28, cy - 3), (cx, cy + 6), (cx + 28, cy - 3)], 6.0, INK)
            for k in (-1, 0, 1):
                pen.tick(cx + k * 15, cy + 3 - abs(k) * 2, np.pi / 2 + k * 0.3, 8, 2.4)
        elif mode == 'shock':
            pen.poly(ellipse_pts(cx, cy, 32, 32, 22), PALE, jit=0.5)
            pen.stroke(ellipse_pts(cx, cy, 32, 32, 24), 3.4, INK, closed=True, press=0.25)
            pen.disc(cx + gx * 3, cy + gy * 3, 3.6, INK)
        if mode != 'blink':
            by = cy + {'wide': 30, 'shock': 38}.get(mode, 24)
            pen.stroke([(cx - 22, by), (cx, by + 6), (cx + 22, by)], 2.6, INKR, taper=0.3)
            pen.stroke([(cx - 14, by + 8), (cx, by + 12), (cx + 14, by + 8)], 2.2, INKR, taper=0.3)

    # ---------- brows ----------
    R('brows')
    B = {
        'cock': ([(178, 252), (214, 232), (254, 246)], [(306, 258), (344, 256), (384, 268)]),
        'flat': ([(180, 248), (220, 242), (258, 252)], [(302, 252), (340, 242), (380, 248)]),
        'up':   ([(176, 246), (214, 228), (256, 242)], [(304, 242), (346, 228), (384, 246)]),
        'soft': ([(182, 246), (220, 234), (258, 244)], [(302, 244), (340, 234), (378, 246)]),
    }[e['brow']]
    for pts in B:
        pen.stroke(pts, 15, INK, taper=0.3, press=0.2, wob=0.3)
        pen.stroke([(pts[0][0] + 6, pts[0][1] - 7), (pts[1][0], pts[1][1] - 8)], 2.4, PALE_D, taper=0.3)
    pen.stroke([(268, 246), (270, 266)], 2.6, INKR, taper=0.3)
    pen.stroke([(292, 246), (290, 266)], 2.6, INKR, taper=0.3)
    if e['brow'] == 'up':  # forehead wrinkles follow the skull
        for k, yy in enumerate((222, 232)):
            pen.stroke([(190 + k * 6, yy + 4), (280, yy - 3), (370 - k * 6, yy + 4)], 2.6, INKR, taper=0.3)

    # ---------- nose ----------
    R('nose')
    nose = [(262, 298), (300, 298), (324, 330), (314, 358), (280, 366), (246, 358), (238, 330)]
    nm = pen.mask(nose)
    pen.clip(nm, [(230, 290), (276, 296), (268, 372), (230, 372)], SAL_D)
    pen.clip(nm, [(296, 300), (330, 320), (322, 352), (292, 340)], SAL_L)
    pen.stroke([(256, 300), (238, 332), (244, 358), (268, 367)], 3.6, INK, taper=0.25)
    pen.stroke([(298, 300), (320, 332), (316, 356), (296, 365)], 3.2, INK, taper=0.25)
    pen.poly(ellipse_pts(262, 354, 8, 4.5, 10), INK, jit=0.3)
    pen.poly(ellipse_pts(300, 354, 8, 4.5, 10), INK, jit=0.3)
    pen.stipple(nm, 26, INKR, 1.2, (238, 298, 324, 366))

    # ---------- mouth ----------
    R('mouth')
    top = 398
    if e['mouth'] == 'smirk':
        pen.stroke([(234, 404), (262, 412), (300, 410), (336, 396)], 4.6, INK, taper=0.2)
        pen.stroke([(338, 380), (356, 394), (346, 408)], 2.8, INK, taper=0.3)
        pen.stroke([(254, 426), (282, 431), (308, 426)], 3.0, INKR, taper=0.3)
    elif e['mouth'] == 'line':
        pen.stroke([(238, 406), (280, 412), (322, 406)], 4.6, INK, taper=0.2)
        pen.stroke([(256, 428), (282, 432), (308, 428)], 3.0, INKR, taper=0.3)
        pen.stroke([(238, 406), (232, 400)], 2.6, INK, taper=0.4)
        pen.stroke([(322, 406), (328, 400)], 2.6, INK, taper=0.4)
    else:
        oh, hw = {'o': (36, 26), 'open': (76, 54), 'grin': (36, 76)}[e['mouth']]
        bot = top + oh
        mp = [(280 - hw, top + 2), (280, top - 3), (280 + hw, top + 2), (280 + hw * 1.07, top + oh * .55),
              (280 + hw * .8, bot - 4), (280, bot + 2), (280 - hw * .8, bot - 4), (280 - hw * 1.07, top + oh * .55)]
        pen.poly([(x + (x - 280) * .12, y + (y - (top + oh / 2)) * .12) for x, y in mp], SAL_D, jit=0.5)  # lip rim
        pen.poly(mp, DARK_MOUTH, jit=0.4)
        mm = pen.mask(mp)
        # tongue
        pen.clip(mm, ellipse_pts(280, bot - 6, hw * .62, oh * .38, 16), TONGUE)
        pen.stroke([(280 - 14, bot - 18), (280, bot - 12), (280 + 14, bot - 18)], 2.2, RED_D, taper=0.3)
        # gums + upper teeth, one by one
        nT = {'o': 4, 'open': 6, 'grin': 8}[e['mouth']]
        tw = (hw * 1.5) / nT
        x0 = 280 - tw * nT / 2
        pen.clip(mm, [(x0 - 6, top - 4), (x0 + tw * nT + 6, top - 4), (x0 + tw * nT + 6, top + 6), (x0 - 6, top + 6)], SAL_D)
        for k in range(nT):
            tc = GOLD if (e['mouth'] in ('open', 'grin') and k == (4 if e['mouth'] == 'open' else 6)) else TEETH
            pts = [(x0 + k * tw + 1, top + 4), (x0 + (k + 1) * tw - 1, top + 4), (x0 + (k + 1) * tw - 2, top + 22),
                   (x0 + k * tw + 2, top + 22)]
            pen.clip(mm, pts, tc)
            pen.stroke(pts + [pts[0]], 2.0, INK, smooth=False, closed=False, taper=0.05, press=0.1, wob=0.1)
        if e['mouth'] == 'open':
            nL = 5
            tw2 = (hw * 1.4) / nL
            x1 = 280 - tw2 * nL / 2
            for k in range(nL):
                pts = [(x1 + k * tw2 + 1, bot - 18), (x1 + (k + 1) * tw2 - 1, bot - 18), (x1 + (k + 1) * tw2 - 2, bot - 2),
                       (x1 + k * tw2 + 2, bot - 2)]
                pen.clip(mm, pts, TEETH)
                pen.stroke(pts + [pts[0]], 2.0, INK, smooth=False, taper=0.05, press=0.1, wob=0.1)
        pen.stroke(mp + [mp[0]], 4.0, INK, closed=True, press=0.25)

    if kind == 'contractor':
        # ---------- moustache: solid black, barbed edge ----------
        R('stache')
        right = [(284, 360), (310, 350), (348, 354), (380, 370), (398, 398), (404, 434)]
        underR = [(392, 424), (372, 404), (344, 396), (314, 396), (284, 392)]
        left = [(2 * 280 - x, y) for x, y in right]
        underL = [(2 * 280 - x, y) for x, y in underR]
        outline_m = list(catmull(right, 5)) + barbed(underR, 5.5, 2) + barbed(underL[::-1], 5.5, 2) + list(catmull(left[::-1], 5))
        pen.d.polygon(pen._S(outline_m), fill=INK)
        for k in range(8):
            x = 292 + k * 12 + pen.rng.uniform(-3, 3)
            for s in (1, -1):
                pen.tick(280 + s * (x - 280), 361 + k * 1.2, np.pi * (0.1 if s > 0 else 0.9) + s * .1, 11, 1.6, PALE_D)

    if kind == 'contractor':
        # ---------- cap (drawn last, pops up on shock) ----------
        R('cap')
        oy = -e['cap']

        def T(pts):
            return [(x, y + oy) for x, y in pts]
        dome = T([(140, 186), (148, 130), (196, 88), (280, 72), (364, 88), (412, 130), (420, 186)])
        pen.poly(dome, COB, jit=0.7)
        dm = pen.mask(dome)
        pen.clip(dm, T([(100, 60), (262, 60), (236, 130), (254, 200), (100, 200)]), COB_D)
        # plaid on the cap
        for k in range(7):
            pen.stroke(T([(150 + k * 40, 90), (150 + k * 40 - 8, 190)]), 1.6, COB_DD, smooth=False, taper=0.05)
        for k in range(3):
            pen.stroke(T([(140, 112 + k * 26), (420, 112 + k * 26 + 4)]), 1.6, COB_DD, smooth=False, taper=0.05)
        pen.stroke(T([(280, 74), (262, 132), (254, 192)]), 3.0, INK, taper=0.2)
        pen.stroke(T([(280, 74), (302, 132), (310, 192)]), 3.0, INK, taper=0.2)
        pen.stroke(dome[:4], 4.4, INK, taper=0.2)
        pen.stroke(dome[3:] , 4.4, INK, taper=0.2)
        pen.disc(280, 74 + oy, 7, GOLD)
        pen.stroke(ellipse_pts(280, 74 + oy, 7, 7, 10), 2.4, INK, closed=True)
        # snowflake patch
        pen.poly(T([(246, 120), (314, 120), (318, 160), (242, 160)]), GOLD, jit=0.5)
        pen.stroke(T([(246, 120), (314, 120), (318, 160), (242, 160)]), 2.8, INK, closed=True)
        for a in range(3):
            ang = a * np.pi / 3
            pen.stroke(T([(280 - 15 * np.cos(ang), 140 - 15 * np.sin(ang)), (280 + 15 * np.cos(ang), 140 + 15 * np.sin(ang))]),
                       2.6, INK, smooth=False, taper=0.1)
        # band + brim
        band = T([(138, 176), (280, 192), (422, 176), (420, 198), (280, 214), (140, 198)])
        pen.poly(band, COB_DD, jit=0.5)
        brim = T([(116, 186), (150, 172), (280, 190), (410, 172), (444, 186), (432, 214), (280, 236), (128, 214)])
        pen.poly(brim, COB_D, jit=0.6)
        bm = pen.mask(brim)
        pen.clip(bm, T([(300, 160), (460, 160), (460, 240), (330, 240)]), COB)
        pen.stroke(brim[:], 4.4, INK, closed=True, press=0.25)
        pen.ticks_along(T([(150, 200), (280, 222), (410, 200)]), 11, 7, 1.57, 2.0, COB_DD, 0.15)
    if kind == 'attacker':
        R('hoodfront')
        oy = -e['cap'] * 0.5
        rim = [(98, 372 + oy), (110, 280 + oy), (168, 220 + oy), (280, 196 + oy), (392, 220 + oy), (450, 280 + oy), (462, 372 + oy)]
        pen.stroke(rim, 44, COB_DD, taper=0.05, press=0.12, wob=1.0)
        pen.stroke([(x, y - 22) for x, y in rim], 4.6, INK, taper=0.15)
        pen.stroke([(x, y + 22) for x, y in rim[1:-1]], 3.6, INK, taper=0.25)
        pen.ticks_along([(120, 290 + oy), (200, 232 + oy), (280, 216 + oy), (360, 232 + oy), (440, 290 + oy)], 14, 9, 1.57, 2.0, COB, 0.15)




    if kind == 'verma':
        R('vfringe')
        for sgn in (-1, 1):
            fr_ = [(280 + sgn * 146, 214), (280 + sgn * 172, 262), (280 + sgn * 168, 334), (280 + sgn * 138, 322), (280 + sgn * 134, 254)]
            pen.poly(fr_, PALE, jit=0.6)
            pen.stroke(fr_[:3], 3, INK, taper=0.2)
        pen.stroke([(214, 176), (262, 162), (300, 166)], 5, SAL_L, taper=0.3)
        for k in range(3):
            pen.stroke([(214, 204 + k * 11), (280, 198 + k * 11), (346, 204 + k * 11)], 2.4, INKR, taper=0.3)
        R('vglass')
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke([(cx - 42, cy - 26), (cx + 42, cy - 26), (cx + 42, cy + 28), (cx - 42, cy + 28), (cx - 42, cy - 26)], 5.5, INK, smooth=False, taper=0.03)
        pen.stroke([(264, 276), (296, 276)], 5, INK)
        R('vstache')
        st = [(214, 376), (250, 360), (280, 366), (310, 360), (346, 376), (352, 398), (316, 392), (280, 384), (244, 392), (208, 398)]
        pen.poly(st, PALE, jit=0.5)
        pen.stroke(st, 3.4, INK, closed=True)
        for k in range(8):
            pen.tick(226 + k * 16, 372, 1.5, 12, 1.6, PALE_D)
    if kind == 'courier':
        R('ccap')
        dome = [(140, 214), (150, 150), (206, 104), (280, 88), (354, 104), (410, 150), (420, 214)]
        pen.poly(dome, RED, jit=0.5)
        pen.clip(pen.mask(dome), [(100, 60), (262, 60), (240, 230), (100, 230)], RED_D)
        pen.stroke(dome, 4.6, INK, taper=0.15)
        pen.poly([(136, 200), (424, 200), (422, 226), (138, 226)], RED_D, smooth=False, jit=0.4)
        pen.stroke([(136, 200), (424, 200), (422, 226), (138, 226), (136, 200)], 4, INK, smooth=False, taper=0.03)
        pen.stroke([(252, 212), (280, 196), (308, 212)], 5, INK, taper=0.1)
        R('cphones')
        band = [(110, 300), (118, 214), (196, 132), (280, 116), (364, 132), (442, 214), (450, 296)]
        pen.capsule([(112, 296), (112, 330)], [26, 30], INK, 3.0)
        pen.stroke([(108, 346), (122, 428), (196, 466), (244, 446)], 6, INK, taper=0.05)
        pen.disc(248, 444, 10, INK)
    if kind == 'cop':
        R('pcap')
        crown = [(104, 210), (128, 130), (200, 96), (280, 88), (360, 96), (432, 130), (456, 210)]
        pen.poly(crown, GOLD, jit=0.5)
        pen.clip(pen.mask(crown), [(80, 60), (250, 60), (230, 230), (80, 230)], GOLD_D)
        pen.stroke(crown, 4.8, INK, taper=0.15)
        band = [(126, 196), (434, 196), (430, 232), (130, 232)]
        pen.poly(band, RED, smooth=False, jit=0.4)
        pen.stroke(band + [band[0]], 4, INK, smooth=False, taper=0.03)
        visor = [(118, 228), (280, 216), (442, 228), (456, 252), (280, 264), (104, 252)]
        pen.poly(visor, INK, smooth=False, jit=0.4)
        pen.stroke([(150, 240), (280, 232), (410, 240)], 3, PALE_D, taper=0.3)
        pen.poly(ellipse_pts(280, 152, 28, 32, 16), PALE, jit=0.3)
        pen.poly(ellipse_pts(280, 152, 16, 20, 12), GOLD, jit=0.3)
        pen.stroke(ellipse_pts(280, 152, 28, 32, 18), 3.4, INK, closed=True)
        R('pstache')
        for sgn in (-1, 1):
            half = [(280, 362), (280 + sgn * 50, 352), (280 + sgn * 96, 368), (280 + sgn * 120, 350), (280 + sgn * 112, 384), (280 + sgn * 70, 396), (280, 388)]
            pen.poly(half, INK, jit=0.4)
    if kind == 'cbi':
        R('cbihair')
        hair = [(148, 214), (142, 150), (198, 104), (290, 90), (380, 104), (424, 150), (418, 214), (360, 170), (300, 158), (232, 176), (180, 196)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        pen.stroke([(232, 104), (218, 172)], 3, PALE_D, taper=0.3)
        for k in range(6):
            pen.tick(250 + k * 26, 124, -0.4, 22, 2, PALE_D)
        R('cbiglass')
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke([(cx - 40, cy - 20), (cx + 40, cy - 20), (cx + 38, cy + 22), (cx - 38, cy + 22), (cx - 40, cy - 20)], 4, INK, smooth=False, taper=0.03)
        pen.stroke([(264, 278), (296, 278)], 4, INK)
        pen.poly([(240, 376), (280, 368), (320, 376), (314, 384), (280, 378), (246, 384)], INK, smooth=False, jit=0.3)
    if kind == 'dev':
        R('devhair')
        hair = [(150, 206), (140, 150), (196, 108), (280, 98), (364, 108), (420, 150), (410, 206), (352, 176), (280, 166), (208, 178)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        pen.poly(ellipse_pts(280, 72, 38, 38, 16), INK, jit=0.4)
        pen.stroke(ellipse_pts(280, 104, 34, 10, 12), 7, RED, closed=True)
        for k in range(6):
            pen.tick(200 + k * 30, 120, -1.2 + k * 0.15, 14, 2, PALE_D)
        R('devglasses')
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke(ellipse_pts(cx, cy, 46, 42, 24), 6, INK, closed=True, press=0.15)
            pen.stroke([(cx - 30, cy - 22), (cx - 10, cy - 32)], 3, PALE, taper=0.3)
        pen.stroke([(268, 280), (292, 280)], 5, INK)
        pen.disc(112, 312, 10, PALE)
        pen.disc(448, 312, 10, PALE)
    if kind == 'hacker':
        R('mask')
        mcol = COB_DD
        for poly in ([(60, 100), (500, 100), (500, 236), (60, 236)], [(60, 324), (500, 324), (500, 384), (60, 384)],
                     [(60, 446), (500, 446), (500, 580), (60, 580)], [(60, 384), (216, 384), (216, 446), (60, 446)],
                     [(344, 384), (500, 384), (500, 446), (344, 446)]):
            pen.clip(hm, poly, mcol)
        for k in range(60):
            x, y = pen.rng.uniform(120, 440), pen.rng.uniform(110, 520)
            if not (236 < y < 324) and not (384 < y < 446 and 216 < x < 344):
                pen.tick(x, y, np.pi / 2, 7, 1.6, COB)
        dome = [(120, 214), (130, 150), (190, 100), (280, 82), (370, 100), (430, 150), (440, 214)]
        pen.poly(dome, COB_D, jit=0.5)
        pen.stroke(dome, 4.6, INK, taper=0.15)
        pen.poly([(112, 206), (448, 206), (444, 240), (116, 240)], GOLD_D, smooth=False, jit=0.4)
        pen.stroke([(112, 206), (448, 206), (444, 240), (116, 240), (112, 206)], 4.2, INK, smooth=False, taper=0.03)
        pen.stroke([(150, 224), (410, 224)], 3, GOLD, taper=0.1)
    if kind == 'chief':
        R('chair')
        hair = [(140, 206), (128, 150), (190, 98), (280, 82), (380, 98), (432, 150), (420, 206), (352, 172), (260, 160), (190, 180)]
        pen.poly(hair, PALE_D, smooth=False, jit=0.4)
        pen.stroke(hair + [hair[0]], 4.2, INK, smooth=False, taper=0.03)
        for k in range(8):
            pen.tick(180 + k * 28, 120 - (k % 2) * 10, -1.2 + k * 0.12, 16, 2, INK)
        pen.stroke([(444, 300), (466, 360), (440, 440), (404, 520)], 4, INK, taper=0.1)
        pen.disc(448, 312, 8, INK)
        pen.stroke([(280, 470 + dj), (280, 494 + dj)], 3, INKR, taper=0.3)
    if kind == 'ceo':
        R('ceohair')
        hair = [(146, 206), (138, 150), (190, 104), (280, 88), (380, 104), (424, 150), (416, 206), (360, 172), (300, 160), (250, 176), (190, 176)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        pen.stroke([(250, 110), (238, 170)], 3, PALE_D, taper=0.3)
        for k in range(6):
            pen.tick(190 + k * 34, 126, -1.3 + k * 0.1, 14, 2, PALE_D)
        pen.stroke([(270, 478 + dj), (290, 478 + dj)], 3, INKR, taper=0.3)
    if kind == 'manager':
        R('mhair')
        for k in range(10):
            a = np.pi * (1.05 + k * 0.1)
            pen.disc(280 + 170 * np.cos(a), 220 + 130 * np.sin(a), 24, INK)
        for sgn in (-1, 1):
            for k in range(4):
                pen.disc(280 + sgn * 168, 250 + k * 26, 18, INK)
        R('beard')
        jaw = [(118, 350), (122, 424), (160, 466), (220, 494), (280, 504), (340, 494), (400, 466), (438, 424), (442, 350)]
        pen.stroke(jaw, 46, INK, taper=0.05, press=0.1, wob=0.3)
        pen.poly([(236, 466 + dj * .5), (324, 466 + dj * .5), (310, 500 + dj * .7), (250, 500 + dj * .7)], INK, smooth=False, jit=0.3) if e['mouth'] == 'line' else None
        for k in range(10):
            pen.tick(150 + k * 28, 470 + (k % 3) * 6, 1.4, 9, 1.8, PALE_D)
        R('mglasses')
        for (cx, cy) in ((222, 284), (338, 284)):
            lens = [(cx - 44, cy - 28), (cx + 44, cy - 28), (cx + 44, cy + 30), (cx - 44, cy + 30)]
            pen.stroke(lens + [lens[0]], 9, INK, smooth=False, taper=0.03)
            pen.stroke([(cx - 30, cy - 14), (cx - 8, cy - 14)], 3, PALE, taper=0.3)
        pen.stroke([(266, 276), (294, 276)], 7, INK)
    if kind == 'engineer':
        R('beanie')
        dome = [(124, 214), (136, 150), (190, 96), (280, 76), (370, 96), (424, 150), (436, 214)]
        pen.poly(dome, COB_D, jit=0.6)
        pen.stroke(dome, 4.6, INK, taper=0.15)
        for k in range(8):
            pen.stroke([(150 + k * 36, 210), (156 + k * 34, 110)], 2.2, COB_DD, taper=0.2)
        brim = [(116, 208), (444, 208), (440, 244), (120, 244)]
        pen.poly(brim, COB, smooth=False, jit=0.5)
        pen.stroke(brim + [brim[0]], 4.4, INK, smooth=False, taper=0.03)
        pen.ticks_along([(130, 226), (280, 232), (430, 226)], 12, 8, 1.57, 2, COB_DD, 0.12)
        pen.disc(280, 74, 22, RED)
        pen.stroke(ellipse_pts(280, 74, 22, 22, 12), 3.6, INK, closed=True)
        R('bagsx')
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke([(cx - 24, cy + 40), (cx, cy + 46), (cx + 24, cy + 40)], 3, INKR, taper=0.3)
    if kind == 'tech':
        R('thair')
        hair = [(140, 214), (130, 164), (180, 112), (280, 96), (380, 112), (430, 164), (420, 214), (360, 176), (280, 166), (200, 176)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        for k in range(7):
            pen.tick(190 + k * 30, 130 - (k % 2) * 8, -1.2 + k * 0.1, 14, 2, PALE_D)
        R('tstache')
        pen.poly([(226, 374), (280, 368), (334, 374), (322, 388), (280, 380), (238, 388)], INK, smooth=False, jit=0.3)
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke(ellipse_pts(cx, cy, 40, 34, 20), 4, INK, closed=True, press=0.15)
        pen.stroke([(262, 280), (298, 280)], 4, INK)
    if kind == 'foreman':
        R('hat')
        dome = [(120, 212), (128, 140), (186, 84), (280, 62), (374, 84), (432, 140), (440, 212)]
        pen.poly(dome, GOLD, jit=0.6)
        dm = pen.mask(dome)
        pen.clip(dm, [(100, 60), (258, 60), (232, 130), (250, 230), (100, 230)], GOLD_D)
        pen.stroke(dome, 4.8, INK, taper=0.15)
        pen.stroke([(280, 64), (270, 140), (268, 210)], 8, GOLD_D, taper=0.05)
        pen.stroke([(280, 64), (270, 140), (268, 210)], 3, INK, taper=0.05)
        brim = [(104, 204), (280, 190), (456, 204), (470, 232), (280, 246), (90, 232)]
        pen.poly(brim, GOLD, smooth=False, jit=0.4)
        pen.stroke(brim + [brim[0]], 4.6, INK, smooth=False, taper=0.03)
        for sgn in (-1, 1):
            pen.poly([(280 + sgn * 160, 240), (280 + sgn * 172, 320), (280 + sgn * 150, 380), (280 + sgn * 140, 300)], INK, smooth=False, jit=0.4)
    if kind == 'caller':
        R('hair')
        hair = [(140, 206), (116, 146), (146, 86), (226, 44), (332, 38), (414, 84), (444, 152), (424, 208), (366, 176), (282, 152), (200, 176)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        for k in range(8):
            pen.tick(190 + k * 30, 120 - (k % 3) * 14, -1.3 + k * 0.08, 22, 2.2, PALE_D)
        R('goatee')
        pen.poly([(250, 466 + dj), (310, 466 + dj), (298, 516 + dj), (280, 530 + dj), (262, 516 + dj)], INK, smooth=False, jit=0.4)
        R('shades')
        for (cx, cy) in ((222, 284), (338, 284)):
            lens = [(cx - 46, cy - 26), (cx + 46, cy - 26), (cx + 42, cy + 32), (cx - 42, cy + 32)]
            pen.poly(lens, hexc('2a1038'), jit=0.3)
            pen.stroke(lens + [lens[0]], 5, INK, smooth=False, closed=False, taper=0.03)
            pen.stroke([(cx - 32, cy - 12), (cx - 10, cy - 12)], 3.4, PALE, taper=0.3)
            pen.stroke([(cx - 24, cy + 2), (cx - 12, cy + 2)], 2.6, PALE, taper=0.3)
        pen.stroke([(266, 270), (280, 264), (294, 270)], 5, INK)
        pen.stroke([(176, 276), (126, 262)], 4, INK, taper=0.2)
        pen.stroke([(384, 276), (434, 262)], 4, INK, taper=0.2)
        R('headset')
        band = [(104, 300), (112, 200), (200, 110), (280, 92), (360, 110), (440, 190), (452, 296)]
        pen.stroke(band, 14, INK, taper=0.05, press=0.1)
        pen.stroke(band, 8, GOLD, taper=0.05, press=0.1)
        pen.capsule([(104, 296), (104, 330)], [28, 32], GOLD, 3.8)
        pen.stroke([(100, 346), (112, 424), (190, 462), (240, 440)], 6, INK, taper=0.05)
        pen.disc(244, 438, 11, INK)
    if kind == 'agent':
        R('tuft')
        pen.poly([(238, 152), (258, 100), (280, 140), (304, 96), (326, 152)], INK, smooth=False, jit=0.4)
        for sgn in (-1, 1):
            pen.poly([(280 + sgn * 168, 232), (280 + sgn * 178, 300), (280 + sgn * 150, 332), (280 + sgn * 146, 262)], INK, smooth=False, jit=0.4)
        R('headset')
        band = [(110, 300), (118, 214), (196, 132), (280, 116), (364, 132), (442, 214), (450, 296)]
        pen.stroke(band, 14, INK, taper=0.05, press=0.1)
        pen.stroke(band, 8, PALE, taper=0.05, press=0.1)
        pen.capsule([(112, 296), (112, 330)], [28, 32], COB, 3.8)
        pen.stroke([(108, 346), (122, 428), (196, 466), (244, 446)], 6, INK, taper=0.05)
        pen.disc(248, 444, 11, INK)
    if kind == 'guest':
        R('guesthair')
        for sgn in (-1, 1):
            pen.poly([(280 + sgn * 160, 214), (280 + sgn * 172, 292), (280 + sgn * 156, 420), (280 + sgn * 130, 408), (280 + sgn * 132, 300)], INK, smooth=False, jit=0.4)
            for k in range(5):
                pen.tick(280 + sgn * 156, 260 + k * 30, 0, 12, 2, PALE_D)
        R('visor')
        for k in range(7):
            pen.disc(168 + k * 38, 178, 20, INK)
        brim = [(120, 196), (280, 180), (440, 196), (504, 226), (280, 242), (56, 226)]
        pen.poly(brim, PALE, smooth=False, jit=0.4)
        pen.stroke(brim + [brim[0]], 4.6, INK, smooth=False, taper=0.03)
        pen.stroke([(118, 196), (280, 182), (442, 196)], 18, RED, taper=0.05, press=0.1)
        pen.stroke([(118, 196), (280, 182), (442, 196)], 4, INK, taper=0.05)
        for sx in (-1, 1):
            pen.poly(ellipse_pts(280 + sx * 48, 164, 30, 20, 14), INK, jit=0.3)
        pen.stroke([(250, 162), (310, 162)], 4, INK)
    if kind == 'analyst':
        R('hair')
        hair = [(150, 196), (126, 150), (170, 158), (176, 96), (214, 138), (238, 74), (270, 132), (306, 66), (330, 130),
                (372, 90), (380, 146), (430, 130), (414, 196), (330, 176), (240, 178)]
        pen.poly(hair, INK, smooth=False, jit=0.4)
        for k in range(9):
            pen.tick(170 + k * 28, 150 - (k % 3) * 18, -1.2 + k * 0.1, 18, 2.0, PALE_D)
        R('phones')
        band = [(98, 312), (104, 214), (190, 120), (280, 98), (370, 120), (456, 214), (462, 312)]
        pen.stroke(band, 18, INK, taper=0.05, press=0.1)
        pen.stroke(band, 11, COB, taper=0.05, press=0.1)
        for cxp in (98, 462):
            pen.capsule([(cxp, 296), (cxp, 330)], [30, 34], COB_D, 3.8)
            pen.stroke(ellipse_pts(cxp, 313, 20, 30, 12), 3.2, GOLD, closed=True)
        R('glasses')
        for (cx, cy) in ((222, 284), (338, 284)):
            pen.stroke(ellipse_pts(cx, cy, 44, 40, 24), 5.2, INK, closed=True, press=0.15)
        pen.stroke([(266, 280), (280, 274), (294, 280)], 4.4, INK)
        pen.stroke([(178, 280), (130, 270)], 4.0, INK, taper=0.2)
        pen.stroke([(382, 280), (430, 270)], 4.0, INK, taper=0.2)
        pen.stroke([(196, 262), (214, 252)], 3.0, PALE, taper=0.3)
        pen.stroke([(316, 262), (334, 252)], 3.0, PALE, taper=0.3)
    AX.front(pen, kind, dj, e, R)
    return pen.img


if __name__ == '__main__':
    pass
if False:
    import time
    sheet = Image.new('RGB', (5 * 300, 340), (46, 68, 181))
    for i, nme in enumerate(EXPR):
        t = time.time()
        im = draw_head(nme)
        print(nme, round(time.time() - t, 1), 's')
        im.save(f'/home/claude/head_{nme}.png')
        sm = im.resize((300, int(300 * HH / HW)), Image.LANCZOS)
        bg = Image.new('RGBA', sm.size, (46, 68, 181, 255))
        bg.alpha_composite(sm)
        sheet.paste(bg.convert('RGB'), (i * 300, 0))
    sheet.save('/home/claude/heads_sheet.png')
