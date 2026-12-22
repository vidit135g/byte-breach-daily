from kit import *
from art_set import sh, rect, BW, BH


def new_layer(seed):
    return Pen(BW, BH, ss=2, seed=seed)


def fill_all(pen, col):
    pen.poly(sh(rect(-150, -200, 1230, 2120)), col, smooth=False, jit=0)
    return pen.mask(sh(rect(-150, -200, 1230, 2120)), smooth=False)


def desk_generic(top, front, seed):
    pen = new_layer(seed)
    pen.poly(sh(rect(-150, 1190, 1230, 1392)), top, smooth=False, jit=0)
    dm = pen.mask(sh(rect(-150, 1190, 1230, 1392)), smooth=False)
    pen.clip(dm, sh([(-150, 1190), (640, 1190), (420, 1392), (-150, 1392)]), tuple(min(255, int(c * 1.14)) for c in top[:3]) + (255,))
    for k in range(30):
        pen.tick(pen.rng.uniform(0, BW), 1290 + 200 + pen.rng.uniform(-90, 90), 0.0, pen.rng.uniform(18, 40), 2.0, tuple(int(c * .7) for c in top[:3]) + (255,))
    pen.poly(sh(rect(-150, 1392, 1230, 2120)), front, smooth=False, jit=0)
    fm = pen.mask(sh(rect(-150, 1392, 1230, 2120)), smooth=False)
    pen.clip(fm, sh([(-150, 1392), (420, 1392), (260, 2120), (-150, 2120)]), tuple(int(c * 1.12) for c in front[:3]) + (255,))
    for x in range(-60, 1230, 230):
        pen.stroke(sh([(x, 1392), (x + 3, 1750), (x - 2, 2120)]), 3.4, INK, taper=0.02, wob=0.8)
    pen.stroke(sh([(-150, 1392), (1230, 1392)]), 6, INK, taper=0.02)
    pen.stroke(sh([(-150, 1190), (1230, 1190)]), 5, INK, taper=0.02)
    return pen
