"""Security story Reel engine (version 1 'final' look): flat hand-inked cartoon, calm
characters, yellow chunked captions, whip cuts. A story is one JSON file.

  python3 engine.py story.json --check            validate only
  python3 engine.py story.json --stills out.jpg   one still per shot, for review
  python3 engine.py story.json --out video.mp4    full 1080x1920 render
"""
import json, math, os, re, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

from kit import *
import art_cast as AC
import art_body as AB
from art_set import sh, rect, circle, text, BW, BH, OX, OY
from art_mgm import new_layer, desk_generic
from render import L, blit, ik
import themes as TH

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(HERE, '..', 'fonts', 'Poppins-Bold.ttf')
ID = (540, 960, 1.0)
INKC = (23, 11, 8, 255)
CREAM = (246, 240, 226, 255)
YEL = (255, 222, 40, 255)
REDC = (222, 62, 52, 255)
PINK = (238, 168, 200, 255)
GREEN = (80, 170, 100, 255)
NAVY = (40, 38, 68, 255)

ROOMS = ('lair', 'office', 'slate')
CHARS = tuple(AB.KIND)
EXPRS = ('smug', 'focus', 'startle', 'smirk', 'smile', 'grin', 'cackle', 'shock')
POSES = ('rest', 'folded', 'up', 'point')
SCREENS = ('none', 'skull', 'code', 'lock', 'warning')
ICONS = ('lock', 'key', 'server', 'pump', 'vault', 'mail', 'phone', 'shield', 'globe', 'usb')
RAINS = ('none', 'money', 'cards', 'coins')


def F(size):
    return ImageFont.truetype(FONT, max(8, int(size * (1.25 if FONT.endswith('bebas.ttf') else 1))))


def fit(txt, size, maxw):
    f = F(size)
    w = f.getlength(txt)
    return F(size * maxw / w) if w > maxw else f


# ---------------------------------------------------------------- flat drawing (2x, downsampled)
class Flat:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def rr(self, box, r, fill, w=6, outline=INKC):
        self.d.rounded_rectangle([v * 2 for v in box], r * 2, fill=fill, outline=outline, width=w * 2)

    def poly(self, pts, fill, w=6):
        p = [(x * 2, y * 2) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if w:
            self.d.line(p + [p[0], p[1]], fill=INKC, width=w * 2, joint='curve')

    def el(self, box, fill, w=6, outline=INKC):
        self.d.ellipse([v * 2 for v in box], fill=fill, outline=outline if w else None, width=w * 2)

    def line(self, pts, fill=INKC, w=6):
        self.d.line([(x * 2, y * 2) for x, y in pts], fill=fill, width=w * 2, joint='curve')

    def text(self, xy, s, size, fill, maxw=None, anchor='mm', stroke=0):
        size *= 2
        f = fit(s, size, maxw * 2) if maxw else F(size)
        self.d.text((xy[0] * 2, xy[1] * 2), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke * 2, stroke_fill=INKC)

    def out(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def rays(cx, cy, c1, c2, n=18):
    f = Flat(W, H)
    f.d.rectangle([0, 0, W * 2, H * 2], fill=c1)
    for i in range(n):
        a0 = i * 2 * math.pi / n + 0.1
        a1 = a0 + math.pi / n
        f.d.polygon([(cx * 2, cy * 2), ((cx + 3000 * math.cos(a0)) * 2, (cy + 3000 * math.sin(a0)) * 2),
                     ((cx + 3000 * math.cos(a1)) * 2, (cy + 3000 * math.sin(a1)) * 2)], fill=c2)
    return f.out()


RAY = {'purple': ((43, 34, 68, 255), (62, 50, 96, 255)), 'slate': ((47, 44, 68, 255), (68, 64, 94, 255)),
       'green': ((40, 36, 62, 255), (186, 230, 72, 255)), 'red': ((74, 24, 34, 255), (128, 36, 46, 255)),
       'blue': ((26, 34, 82, 255), (42, 56, 124, 255))}


THEME = 'own'
_bgs = {}


def bg(tone=None, cy=900):
    if THEME not in _bgs:
        _bgs[THEME] = TH.background(THEME)
    return _bgs[THEME]


def set_theme(name):
    global THEME, FONT, YEL, PINK
    THEME = name
    FONT = TH.font_path(name)
    YEL = TH.THEMES[name]['accent'] + (255,)
    PINK = TH.THEMES[name]['second'] + (255,)
    _rooms.clear()


# ---------------------------------------------------------------- rooms (ink style, cached)
_rooms = {}


def room(kind):
    if kind in _rooms:
        return _rooms[kind]
    p = new_layer({'lair': 5, 'office': 9, 'slate': 13}[kind])
    wall = {'lair': (44, 36, 92, 255), 'office': (48, 52, 118, 255), 'slate': (84, 76, 112, 255)}[kind]
    p.poly(sh(rect(-150, -200, 1230, 2120)), wall, smooth=False, jit=0)
    dark = tuple(int(c * .82) for c in wall[:3]) + (255,)
    for x in range(-110, 1230, 150):
        p.stroke(sh([(x, -100), (x + 4, 600), (x - 3, 1190)]), 4, dark, taper=0.02, wob=1.0)

    def bx(x0, y0, x1, y1, col, w=6):
        p.poly(sh(rect(x0, y0, x1, y1)), col, smooth=False, jit=0.6)
        p.stroke(sh(rect(x0, y0, x1, y1) + [(x0, y0)]), w, INK, smooth=False, taper=0.04, wob=0.6)

    rs = np.random.RandomState(4)
    if kind == 'lair':
        bx(50, 230, 340, 520, (150, 40, 44, 255))
        p.poly(sh(circle(195, 350, 66)), CREAM, jit=0.4)
        bx(160, 390, 230, 450, CREAM, 4)
        for dx in (-28, 28):
            p.disc(195 + dx + OX, 345 + OY, 19, INK)
        for x0, y0 in ((70, 700), (760, 620)):
            bx(x0, y0, x0 + 300, y0 + 230, (22, 20, 44, 255))
            for i in range(8):
                col = [PINK, YEL, (170, 180, 250, 255)][i % 3]
                p.stroke(sh([(x0 + 26, y0 + 30 + i * 24), (x0 + 26 + rs.uniform(60, 240), y0 + 30 + i * 24)]), 6, col, taper=0.1)
    elif kind == 'office':
        bx(40, 190, 360, 640, (22, 26, 62, 255), 9)
        p.disc(190 + OX, 340 + OY, 62, (226, 220, 244, 255))
        p.disc(168 + OX, 322 + OY, 12, (196, 190, 220, 255))
        p.stroke(sh([(200, 190), (200, 640)]), 8, INK)
        p.stroke(sh([(40, 415), (360, 415)]), 8, INK)
        bx(640, 260, 900, 450, CREAM)
        for i in range(4):
            p.stroke(sh([(672, 300 + i * 30), (868, 300 + i * 30)]), 5, (120, 110, 140, 255))
        p.disc(770 + OX, 420 + OY, 18, (232, 180, 60, 255))
        p.poly(sh(circle(985, 560, 70)), CREAM, jit=0.3)
        p.stroke(sh([(985, 515), (985, 560), (1022, 574)]), 7, INK, smooth=False)
        bx(820, 800, 1110, 826, (176, 100, 60, 255))
        x = 840
        for i in range(9):
            h = rs.uniform(80, 150)
            w = rs.uniform(20, 34)
            bx(x, 800 - h, x + w, 800, [(200, 70, 60, 255), (232, 180, 60, 255), (90, 110, 220, 255)][i % 3], 4)
            x += w + 3
    else:
        bx(70, 250, 560, 660, CREAM, 9)
        for i in range(3):
            p.stroke(sh([(150 + i * 165, 270), (150 + i * 165, 640)]), 4, (170, 160, 180, 255))
        cols = [(232, 180, 60, 255), (238, 140, 160, 255), (120, 190, 130, 255)]
        for i in range(8):
            x, y = 100 + rs.randint(0, 3) * 160, 290 + rs.randint(0, 4) * 90
            bx(x, y, x + 96, y + 66, cols[i % 3], 4)
        bx(720, 180, 1040, 620, (30, 30, 66, 255), 9)
        for i in range(70):
            p.disc(rs.uniform(730, 1030) + OX, rs.uniform(190, 610) + OY, 3, (210, 205, 240, 255))
    dk = desk_generic((196, 120, 70, 255), (128, 68, 52, 255), 21)
    im = p.img.copy()
    im.alpha_composite(dk.img if kind == '__' else Image.new('RGBA', p.img.size, (0, 0, 0, 0)))
    wallim = im.resize((BW, BH), Image.LANCZOS).crop((OX, OY, OX + W, OY + H))
    deskim = dk.img.resize((BW, BH), Image.LANCZOS).crop((OX, OY, OX + W, OY + H))
    _rooms[kind] = (TH.grade(THEME, wallim), TH.grade(THEME, deskim))
    return _rooms[kind]


# ---------------------------------------------------------------- character (static, calm)
SKINS = (('ee826a', 'c4524b', 'f9ab92'), ('c8784e', '9e5234', 'e49a6c'), ('9a6141', '733f2c', 'bd8260'), ('f0a582', 'cc7359', 'fcc9ab'))


def character(scene_im, deskim, kind, expr, pose):
    """The cast changes with the look: skin tone per role, and the villain swaps between hoodie and mask."""
    import art_extra as AX
    n = TH.N[0]
    if kind == 'attacker' and n % 2:
        kind = 'hacker'
    tone = [hexc(c) for c in SKINS[(n + CHARS.index(kind)) % len(SKINS)]]
    mods = (AB, AC, AX)
    keep = [(m.SAL, m.SAL_D, m.SAL_L) for m in mods]
    for m in mods:
        m.SAL, m.SAL_D, m.SAL_L = tone
    try:
        _character(scene_im, deskim, kind, expr, pose)
    finally:
        for m, k in zip(mods, keep):
            m.SAL, m.SAL_D, m.SAL_L = k


def _character(scene_im, deskim, kind, expr, pose):
    """torso + head behind the desk, arms resting on it. Nothing here animates."""
    nx, ny = 540, 800
    tor = L(AB.draw_torso(kind=kind), 2, AB.TPIV)
    blit(scene_im, tor, nx, ny, cam=ID)
    head = L(AC.draw_head(expr, kind=kind), 3, AC.HPIV)
    blit(scene_im, head, nx, ny + 45, cam=ID)
    scene_im.alpha_composite(deskim)
    targets = {'rest': [(318, 1232, 'relax', 12), (762, 1232, 'relax', -12)],
               'folded': [(498, 1150, 'relax', 55), (582, 1150, 'relax', -55)],
               'up': [(175, 800, 'open', 165), (905, 800, 'open', -165)],
               'point': [(330, 1232, 'relax', 12), (890, 930, 'point', 130)]}[pose]
    for side, (hx, hy, var, hrot) in zip(('L', 'R'), targets):
        sx = nx + AB.SHOULDER[side][0] - AB.TPIV[0] + (26 if side == 'L' else -26)
        sy = ny + AB.SHOULDER[side][1] - AB.TPIV[1]
        lit = side == 'R'
        a, b = 190, 205
        th1, th2, E = ik((sx, sy), (hx, hy), a, b, 540)
        ua = L(AB.draw_upper(lit, kind=kind), 3, AB.UPIV)
        fa = L(AB.draw_forearm(lit, kind=kind), 3, AB.FPIV)
        hand = AB.draw_hand(var, lit)
        hd = L(hand, 3, AB.HPIVc, mirror=side == 'R')
        blit(scene_im, ua, sx, sy, th1, 1.14, cam=ID)
        blit(scene_im, fa, E[0], E[1], th2, 1.12, cam=ID)
        wx, wy = E[0] + b * math.sin(math.radians(th2)), E[1] + b * math.cos(math.radians(th2))
        blit(scene_im, hd, wx, wy, hrot, 0.66, cam=ID)


# ---------------------------------------------------------------- props
def monitor(screen):
    f = Flat(360, 300)
    f.poly([(150, 240), (210, 240), (230, 290), (130, 290)], (90, 80, 110, 255))
    f.rr((10, 10, 350, 240), 18, (54, 46, 76, 255))
    f.rr((30, 30, 330, 220), 8, (190, 52, 48, 255) if screen in ('skull', 'warning') else (30, 34, 72, 255), 4)
    if screen == 'skull':
        f.el((130, 56, 230, 150), CREAM, 4)
        f.rr((152, 134, 208, 178), 6, CREAM, 4)
        for x in (156, 204):
            f.el((x - 15, 92, x + 15, 122), INKC, 0)
    elif screen == 'warning':
        f.poly([(180, 56), (260, 190), (100, 190)], YEL)
        f.text((180, 146), '!', 80, INKC)
    elif screen == 'lock':
        f.el((145, 58, 215, 138), None, 14, CREAM)
        f.rr((128, 102, 232, 190), 10, YEL)
    else:
        rs = np.random.RandomState(2)
        for i in range(8):
            f.line([(48, 52 + i * 20), (48 + rs.uniform(60, 250), 52 + i * 20)], [PINK, YEL, (170, 180, 250, 255)][i % 3], 7)
    return f.out()


def sprite(kind):
    if kind == 'money':
        f = Flat(150, 80)
        f.rr((4, 4, 146, 76), 8, (130, 190, 110, 255), 5)
        f.el((55, 20, 95, 60), (184, 224, 150, 255), 4)
        f.text((75, 40), '$', 30, INKC)
    elif kind == 'cards':
        f = Flat(140, 92)
        f.rr((4, 4, 136, 88), 10, YEL, 5)
        f.rr((18, 26, 46, 48), 4, CREAM, 3)
        f.line([(18, 66), (120, 66)], INKC, 7)
    else:
        f = Flat(96, 96)
        f.el((4, 4, 92, 92), (240, 186, 56, 255), 5)
        f.text((48, 48), 'B', 50, INKC)
    return f.out()


def icon_art(name):
    f = Flat(700, 700)
    d = (70, 72, 108, 255)
    if name == 'lock':
        f.el((220, 90, 480, 390), None, 46, CREAM)
        f.rr((160, 300, 540, 610), 34, YEL, 9)
        f.el((318, 400, 382, 464), INKC, 0)
        f.rr((336, 440, 364, 530), 8, INKC, 2)
    elif name == 'key':
        f.el((80, 240, 300, 460), YEL, 9)
        f.el((150, 310, 230, 390), NAVY, 6)
        f.poly([(290, 322), (620, 322), (620, 450), (560, 450), (560, 385), (510, 385), (510, 430), (450, 430), (450, 385), (290, 385)], YEL, 8)
    elif name == 'server':
        for i in range(4):
            y = 80 + i * 140
            f.rr((130, y, 570, y + 120), 18, d, 8)
            for k in range(3):
                f.el((170 + k * 52, y + 44, 202 + k * 52, y + 76), [GREEN, YEL, REDC][(i + k) % 3], 4)
            f.line([(380, y + 60), (530, y + 60)], CREAM, 12)
    elif name == 'pump':
        f.rr((170, 100, 450, 600), 30, REDC, 9)
        f.rr((210, 150, 410, 290), 14, CREAM, 7)
        f.text((310, 220), 'FUEL', 56, INKC)
        f.line([(450, 260), (540, 300), (540, 500), (590, 500), (590, 210)], INKC, 34)
        f.line([(450, 260), (540, 300), (540, 500), (590, 500), (590, 210)], (90, 90, 120, 255), 18)
        f.rr((130, 590, 490, 650), 14, d, 8)
    elif name == 'vault':
        f.el((90, 90, 610, 610), CREAM, 10)
        f.el((150, 150, 550, 550), d, 8)
        for i in range(8):
            a = i * math.pi / 4
            f.line([(350, 350), (350 + 130 * math.cos(a), 350 + 130 * math.sin(a))], YEL, 16)
        f.el((310, 310, 390, 390), REDC, 8)
    elif name == 'mail':
        f.rr((80, 180, 620, 540), 24, CREAM, 9)
        f.line([(90, 195), (350, 390), (610, 195)], INKC, 12)
        f.el((520, 110, 660, 250), REDC, 8)
        f.text((590, 180), '!', 90, CREAM)
    elif name == 'phone':
        f.rr((200, 60, 500, 640), 48, d, 10)
        f.rr((225, 110, 475, 570), 16, (30, 34, 72, 255), 5)
        f.el((300, 280, 400, 380), GREEN, 6)
        f.text((350, 450), 'CALL', 54, CREAM)
    elif name == 'shield':
        f.poly([(350, 60), (590, 150), (560, 430), (350, 640), (140, 430), (110, 150)], (90, 120, 230, 255), 10)
        f.line([(240, 340), (320, 420), (470, 260)], CREAM, 40)
    elif name == 'globe':
        f.el((100, 100, 600, 600), (90, 120, 230, 255), 10)
        f.el((240, 100, 460, 600), None, 8, CREAM)
        for y in (240, 350, 460):
            f.line([(120, y), (580, y)], CREAM, 8)
    else:  # usb
        f.rr((250, 90, 450, 230), 8, CREAM, 8)
        for x in (290, 370):
            f.rr((x, 130, x + 40, 170), 4, INKC, 2)
        f.rr((210, 220, 490, 610), 40, REDC, 9)
        f.el((310, 450, 390, 530), CREAM, 6)
    return f.out()


def headline(lines, y, size=104, fill=CREAM):
    f = Flat(W, 200 + 130 * len(lines))
    for i, s in enumerate(lines):
        f.text((W / 2, 70 + i * size * 1.2), s, size, fill, maxw=960, stroke=8)
    return (f.out(), (0, y))


def pill(txt, fill=CREAM, w=820, h=112, mark=None):
    f = Flat(w, h)
    f.rr((4, 4, w - 4, h - 4), h // 2 - 6, fill, 6)
    f.text((60 if mark is not None else w / 2, h / 2), txt, 50, INKC, maxw=w - (210 if mark is not None else 90),
           anchor='lm' if mark is not None else 'mm')
    if mark is True:
        f.line([(w - 112, h / 2), (w - 90, h / 2 + 20), (w - 56, h / 2 - 24)], GREEN, 14)
    elif mark is False:
        f.line([(w - 104, h / 2 - 22), (w - 60, h / 2 + 22)], REDC, 14)
        f.line([(w - 60, h / 2 - 22), (w - 104, h / 2 + 22)], REDC, 14)
    return f.out()


def stamp_art(word):
    f = Flat(900, 280)
    f.rr((20, 40, 880, 240), 26, (246, 240, 226, 235), 0)
    f.rr((20, 40, 880, 240), 26, None, 16, REDC)
    f.text((450, 140), word, 130, REDC, maxw=800)
    return f.out().rotate(9, resample=Image.BICUBIC, expand=True)


# ---------------------------------------------------------------- shots
class Shot:
    """base: static full frame. items: (rgba, centre_xy, appear_seconds, kind)."""

    def __init__(self, base):
        self.base = base.convert('RGB')
        self.items = []
        self.rain = None
        self.counter = None

    def add(self, im, xy, at=0.0, kind='pop'):
        self.items.append((im, xy, at, kind))


def build(sc, dur, tone):
    t = sc['type']
    if t == 'character':
        wall, desk = room(sc.get('room', 'lair'))
        im = wall.copy()
        character(im, desk, sc.get('who', 'hacker'), sc.get('mood', 'smirk'), sc.get('pose', 'rest'))
        if sc.get('screen', 'none') != 'none':
            m = monitor(sc['screen']).resize((300, 250), Image.LANCZOS)
            im.alpha_composite(m, (80 if sc.get('pose') == 'point' else 690, 960))
        s = Shot(TH.frame_scene(THEME, im))
        if sc.get('sign'):
            h, _ = headline([sc['sign']], 0, 120, PINK)
            s.add(h, (540, 250), 0.25)
        if sc.get('rain', 'none') != 'none':
            s.rain = sprite(sc['rain'])
        return s
    s = Shot(bg())
    look = TH.THEMES[THEME]
    if t in ('title', 'icon'):
        name = sc.get('icon', 'lock')
        size = 660 if t == 'title' else 620
        ic = (TH.clay(name, size) if look['clay'] else None) or icon_art(name).resize((size - 40, size - 40), Image.LANCZOS)
        low = look['low_title']
        s.add(ic, (540, 700 if low else (900 if t == 'title' else 870)), 0.0)
        lines = sc.get('lines') or ([sc['label']] if sc.get('label') else [])
        if lines:
            h, _ = headline(lines, 0, 128 if t == 'title' else 104)
            y = (1140 if low else 180) + h.height // 2 if t == 'title' else (1240 if low else 390)
            s.add(h, (540, y), 0.15 if t == 'title' else 0.3)
    elif t == 'art':
        pic = TH.drawing(sc['_path'], 940)
        if pic.height > 1040:
            pic = pic.resize((int(pic.width * 1040 / pic.height), 1040), Image.LANCZOS)
        framed = Image.new('RGBA', (pic.width + 20, pic.height + 20), TH.THEMES[THEME]['accent'] + (255,))
        framed.paste(pic, (10, 10), pic)
        low = look['low_title']
        s.add(framed, (540, 700 if low and sc.get('title') else 880), 0.0)
        if sc.get('title'):
            h, _ = headline([sc['title']], 0, 96)
            s.add(h, (540, 1340 if low else 250), 0.25)
    elif t == 'card':
        lines = sc['lines']
        hh = 190 + 92 * len(lines) + (130 if sc.get('button') else 30)
        f = Flat(880, hh)
        f.rr((6, 6, 874, hh - 6), 30, CREAM, 8)
        f.rr((6, 6, 874, 120), 30, look['card'] + (255,), 8)
        for i, c in enumerate((REDC, YEL, GREEN)):
            f.el((44 + i * 50, 46, 80 + i * 50, 82), c, 4)
        f.text((520, 64), sc['title'], 44, CREAM, maxw=620)
        for i, ln in enumerate(lines):
            y = 160 + i * 92
            hot = sc.get('highlight') == i
            f.rr((46, y, 834, y + 74), 12, YEL if hot else (255, 255, 250, 255), 4)
            f.text((74, y + 37), ln, 38, INKC, maxw=730, anchor='lm')
        if sc.get('button'):
            f.rr((250, hh - 124, 630, hh - 40), 42, (186, 230, 72, 255), 6)
            f.text((440, hh - 82), sc['button'], 40, INKC, maxw=340)
        s.add(f.out(), (540, 800), 0.0)
    elif t == 'checklist':
        h, _ = headline([sc['title']], 0, 84)
        s.add(h, (540, 390), 0.0)
        items = sc['items']
        for i, it in enumerate(items):
            s.add(pill(it['text'], mark=bool(it.get('ok'))), (540, 590 + i * 156), 0.25 + i * min(0.8, dur / (len(items) + 1.5)))
    elif t == 'counter':
        s.counter = (int(sc['value']), sc.get('prefix', ''), sc.get('suffix', ''))
        h, _ = headline([sc['label']], 0, 70)
        s.add(h, (540, 1045), 0.3)
        for i, p in enumerate(sc.get('pills', [])):
            s.add(pill(p, YEL, 600), (540, 1190 + i * 136), 0.8 + i * 0.45)
        if sc.get('rain', 'none') != 'none':
            s.rain = sprite(sc['rain'])
    elif t == 'bars':
        h, _ = headline([sc['title']], 0, 76)
        s.add(h, (540, 340), 0.0)
        items = sc['items']
        top = max(float(i['value']) for i in items)
        n = len(items)
        bw = min(260, 760 // n)
        for i, it in enumerate(items):
            bh = int(80 + 620 * float(it['value']) / top)
            f = Flat(bw, bh + 200)
            f.rr((20, 110, bw - 20, 110 + bh), 16, [REDC, YEL, (90, 120, 230, 255)][i % 3], 7)
            f.text((bw / 2, 62), it['display'], 54, CREAM, maxw=bw - 6, stroke=5)
            f.text((bw / 2, bh + 156), it['label'], 40, CREAM, maxw=bw - 6, stroke=4)
            s.add(f.out(), (540 + (i - (n - 1) / 2) * (bw + 30), 1270 - (bh + 200) / 2), 0.2 + i * 0.5, 'rise')
    elif t == 'stamp':
        f = Flat(760, 760)
        f.rr((60, 30, 700, 730), 28, CREAM, 8)
        f.text((380, 130), sc['title'], 56, INKC, maxw=560)
        for i in range(7):
            f.line([(120, 230 + i * 60), (640 - (i % 3) * 70, 230 + i * 60)], (150, 140, 165, 255), 14)
        s.add(f.out(), (540, 810), 0.0)
        s.add(stamp_art(sc['word']), (540, 880), min(1.0, dur * 0.4), 'slam')
    elif t == 'calendar':
        f = Flat(640, 680)
        f.rr((20, 60, 620, 660), 40, CREAM, 9)
        f.rr((20, 60, 620, 220), 40, REDC, 9)
        for x in (160, 480):
            f.rr((x - 18, 16, x + 18, 110), 16, (90, 90, 120, 255), 6)
        f.text((320, 142), sc['month'], 84, CREAM, maxw=520)
        f.text((320, 400), str(sc['day']), 230, INKC, maxw=520)
        f.text((320, 590), str(sc['year']), 72, (100, 96, 130, 255))
        s.add(f.out(), (540, 800), 0.0)
        if sc.get('note'):
            s.add(pill(sc['note'], YEL), (540, 1240), 0.6)
    elif t == 'alarm':
        f = Flat(700, 700)
        f.poly([(350, 90), (470, 140), (520, 300), (530, 450), (610, 540), (90, 540), (170, 450), (180, 300), (230, 140)], YEL, 10)
        f.el((290, 560, 410, 650), YEL, 9)
        f.el((322, 40, 378, 100), YEL, 9)
        for sx in (-1, 1):
            for r in (300, 340):
                f.line([(350 + sx * r, 180), (350 + sx * (r + 6), 260), (350 + sx * r, 340)], CREAM, 14)
        s.add(f.out(), (540, 760), 0.0, 'ring')
        h, _ = headline([sc['text']], 0, 100)
        s.add(h, (540, 1230), 0.3)
    elif t == 'outro':
        h, _ = headline(['SECURITY', 'DISASTERS'], 0, 130, YEL)
        s.add(h, (540, 470), 0.0)
        h2, _ = headline(['TRUE STORIES,', 'TOLD IN CARTOONS'], 0, 64)
        s.add(h2, (540, 830), 0.35)
        for i, who in enumerate(('hacker', 'contractor', 'ceo', 'analyst')):
            hd = AC.draw_head('smile', kind=who)
            hd = hd.resize((hd.width // 3, hd.height // 3), Image.LANCZOS)
            hd = hd.resize((330, int(330 * hd.height / hd.width)), Image.LANCZOS)
            s.add(hd, (150 + i * 260, 1090), 0.6 + i * 0.12)
        s.add(pill('FOLLOW FOR MORE', (186, 230, 72, 255), 700, 130), (540, 1400), 1.1)
    return s


# ---------------------------------------------------------------- narration and captions
def tts(beats, model, voices):
    from kokoro_onnx import Kokoro
    k = Kokoro(model, voices)
    out, rate = [], 24000
    for b in beats:
        a, rate = k.create(b['say'], voice='am_michael', speed=1.08, lang='en-us')
        out.append(np.asarray(a, np.float32))
    return out, rate


def chunks(sentence):
    words, out, cur = sentence.split(), [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or len(' '.join(cur)) >= 13 or re.search(r'[.,?!:;]$', w):
            out.append(' '.join(cur))
            cur = []
    if cur:
        out.append(' '.join(cur))
    return out


def caption_art(txt):
    words = txt.upper().strip('.,:;').split()
    lines = [' '.join(words)]
    size = 112
    if F(size).getlength(lines[0]) > 900 and len(words) > 1:
        mid = (len(words) + 1) // 2
        lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
    for ln in lines:
        size = min(size, int(size * 920 / max(920, F(size).getlength(ln))))
    im = Image.new('RGBA', (W, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 170 - len(lines) * size * 0.56
    for ln in lines:
        d.text((W / 2, y), ln, font=F(size), fill=YEL, anchor='ma', stroke_width=11, stroke_fill=INKC)
        y += size * 1.08
    return im


# ---------------------------------------------------------------- compositing
def over(frame, rgba, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Alpha-composite an RGBA uint8 array (cx, cy = centre) onto an RGB frame in place."""
    h, w = rgba.shape[:2]
    if scale != 1.0 or rot:
        c, s = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
        nw, nh = int((w * c + h * s) * scale) + 2, int((w * s + h * c) * scale) + 2
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        M[0, 2] += nw / 2 - w / 2
        M[1, 2] += nh / 2 - h / 2
        rgba = cv2.warpAffine(rgba, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        h, w = nh, nw
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    a0, b0 = max(0, x0), max(0, y0)
    a1, b1 = min(W, x0 + w), min(H, y0 + h)
    if a1 <= a0 or b1 <= b0:
        return
    src = rgba[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    al = src[..., 3:4].astype(np.uint16)
    if alpha < 1:
        al = (al * int(alpha * 256)) >> 8
    dst = frame[b0:b1, a0:a1]
    dst[:] = ((src[..., :3].astype(np.uint16) * al + dst.astype(np.uint16) * (255 - al) + 127) // 255).astype(np.uint8)


def pop(t):
    return 0.0 if t <= 0 else 1 - math.exp(-14 * t) * math.cos(17 * t)


class Film:
    def __init__(self, story, audio_secs):
        self.fps = FPS
        tone = story.get('tone', 'purple')
        beats = story['beats']
        self.shots, self.starts, self.caps = [], [], []
        t = 0.0
        for b, dur in zip(beats, audio_secs):
            seg = dur + 0.16
            scenes = b['scenes']
            for i, sc in enumerate(scenes):
                self.starts.append(t + seg * i / len(scenes))
                self.shots.append((sc, seg / len(scenes)))
            cs = chunks(b['say'])
            total = sum(len(c) + 3 for c in cs)
            u = t
            for c in cs:
                d = dur * (len(c) + 3) / total
                self.caps.append((u, u + d, np.array(caption_art(c))))
                u += d
            t += seg
        self.total = t + 1.2
        self.tone = tone
        self._built = {}
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        v = ((1 - 0.30 * np.clip(r - 0.35, 0, 1) ** 1.6) * 255).astype(np.uint8)
        self.vig = cv2.merge([v, v, v])
        rs = np.random.RandomState(1)
        self.grain = []
        for _ in range(6):
            g = rs.normal(0, 3.0, (H // 2, W // 2)).astype(np.float32)
            g = np.repeat(np.repeat(g, 2, 0), 2, 1)
            g = cv2.merge([g, g, g])
            self.grain.append((np.clip(g, 0, 255).astype(np.uint8), np.clip(-g, 0, 255).astype(np.uint8)))

    def shot(self, i):
        if i not in self._built:
            sc, dur = self.shots[i]
            s = build(sc, dur, self.tone)
            self._built = {i: (s, np.array(s.base), [(np.array(im.convert('RGBA')), xy, at, k) for im, xy, at, k in s.items],
                               np.array(s.rain) if s.rain is not None else None)}
        return self._built[i]

    def frame(self, f):
        t = f / FPS
        i = max(0, int(np.searchsorted(self.starts, t + 1e-6, side='right')) - 1)
        s, base, items, rain = self.shot(i)
        st = t - self.starts[i]
        dur = self.shots[i][1]
        fr = base.copy()
        if rain is not None:
            rs = np.random.RandomState(31 + i)
            for k in range(18):
                x = rs.uniform(0, W)
                y = (rs.uniform(0, H + 300) + rs.uniform(500, 900) * st) % (H + 300) - 150
                over(fr, rain, x + 20 * math.sin(t * 2 + k), y, rs.uniform(.6, 1.0), rs.uniform(-60, 60) + rs.uniform(-90, 90) * st)
        for im, (x, y), at, kind in items:
            a = st - at
            if a < 0:
                continue
            sc, rot, dy = 1.0, 0.0, 0.0
            if kind == 'pop' and a < 0.5:
                sc = 0.6 + 0.4 * pop(a)
            elif kind == 'slam' and a < 0.25:
                sc = 2.2 - 1.2 * (a / 0.25)
            elif kind == 'rise' and a < 0.6:
                dy = 260 * (1 - min(1, a / 0.5)) ** 3
            elif kind == 'ring':
                rot = 9 * math.sin(a * 16) * math.exp(-a * 0.8)
            over(fr, im, x, y + dy, sc, rot, min(1.0, 0.3 + a * 8))
        if s.counter:
            val, pre, suf = s.counter
            u = min(1.0, st / min(1.4, dur * 0.6))
            txt = f'{pre}{int(round(val * (1 - (1 - u) ** 3))):,}{suf}'
            full = f'{pre}{val:,}{suf}'
            font = fit(full, 190, 980)
            lay = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((W / 2, 160), txt, font=font, fill=YEL, anchor='mm', stroke_width=12, stroke_fill=INKC)
            over(fr, np.array(lay), 540, 720)
        # gentle camera push; characters themselves never move
        z = 1.0 + 0.045 * min(1.0, st / max(dur, 0.1))
        M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
        fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # whip pan across cuts
        amt = 0.0
        for c in self.starts[1:]:
            d = (t - c) * FPS
            if -3 <= d < 3:
                amt = 1 - abs(d + 0.5) / 3.5
        if amt > 0:
            fr = cv2.blur(fr, (int(20 + 140 * amt) | 1, 1))
        fr = cv2.multiply(fr, self.vig, scale=1 / 255)
        p, n = self.grain[f % 6]
        fr = cv2.subtract(cv2.add(fr, p), n)
        for a, b, cap in self.caps if self.shots[i][0]['type'] != 'outro' else ():
            if a <= t < b:
                k = t - a
                over(fr, cap, 540, 1545, 1 + 0.12 * math.exp(-k * 16), 0, min(1.0, 0.4 + k * 12))
                break
        return fr


# ---------------------------------------------------------------- audio
def soundtrack(audio, rate, starts, total):
    mix = np.zeros(int(total * rate) + rate, np.float32)
    t = 0.0
    for a in audio:
        i = int(t * rate)
        mix[i:i + len(a)] += a
        t += len(a) / rate + 0.16
    rs = np.random.RandomState(5)
    n = int(0.22 * rate)
    noise = np.convolve(rs.normal(0, 1, n), np.ones(9) / 9, 'same')
    whoosh = (noise * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.09).astype(np.float32)
    for c in starts[1:]:
        i = max(0, int((c - 0.11) * rate))
        mix[i:i + n] += whoosh[:len(mix) - i]
    return mix[:int(total * rate)]


# ---------------------------------------------------------------- validation
NEED = {'character': [], 'title': ['lines'], 'icon': ['icon'], 'card': ['title', 'lines'], 'checklist': ['title', 'items'],
        'counter': ['value', 'label'], 'bars': ['title', 'items'], 'stamp': ['title', 'word'],
        'calendar': ['month', 'day', 'year'], 'alarm': ['text'], 'art': ['file'], 'outro': []}
NEW_RULES_FROM = '2026-12-31'


def validate(st, path=''):
    err = []
    for k in ('id', 'title', 'caption', 'sources', 'beats'):
        if not st.get(k):
            err.append(f'missing "{k}"')
    if not re.fullmatch(r'[a-z0-9-]+', st.get('id', '')):
        err.append('"id" must be lowercase-hyphen')
    if len(st.get('sources', [])) < 2:
        err.append('need at least 2 sources')
    if len(st.get('caption', '')) > 2200 or st.get('caption', '').count('#') > 30:
        err.append('caption too long or too many hashtags')
    beats = st.get('beats', [])
    words = sum(len(b.get('say', '').split()) for b in beats)
    if not 110 <= words <= 230:
        err.append(f'narration is {words} words; keep 110-230 (about 45-90 seconds)')
    if re.search(r'[^\x00-\x7f\u2018\u2019\u201c\u201d\u2013\u2014\u2026]', ' '.join(b.get('say', '') for b in beats)):
        err.append('narration must be plain English')
    enums = {'room': ROOMS, 'who': CHARS, 'mood': EXPRS, 'pose': POSES, 'screen': SCREENS, 'icon': ICONS, 'rain': RAINS,
             'tone': tuple(RAY)}
    for i, b in enumerate(beats):
        if not b.get('say') or not b.get('scenes'):
            err.append(f'beat {i}: needs "say" and "scenes"')
            continue
        for sc in b['scenes']:
            t = sc.get('type')
            if t not in NEED:
                err.append(f'beat {i}: unknown scene type {t!r}')
                continue
            err += [f'beat {i}: {t} needs "{k}"' for k in NEED[t] if k not in sc]
            err += [f'beat {i}: {k} must be one of {v}' for k, v in enums.items() if k in sc and sc[k] not in v]
            if t == 'card' and len(sc.get('lines', [])) > 6:
                err.append(f'beat {i}: card takes at most 6 lines')
            if t in ('checklist', 'bars') and len(sc.get('items', [])) > 4:
                err.append(f'beat {i}: at most 4 items')
    if beats and beats[-1].get('scenes', [{}])[-1].get('type') != 'outro':
        err.append('last scene must be "outro"')
    if path and os.path.basename(path)[:10] >= NEW_RULES_FROM:
        if st.get('theme'):
            err.append('leave "theme" out: each story gets its own')
        names = [sc['file'] for b in beats for sc in b.get('scenes', []) if sc.get('type') == 'art' and sc.get('file')]
        err += TH.DS.check_art(path, names, 3)
    return err


def main():
    path, mode = sys.argv[1], sys.argv[2]
    st = json.load(open(path))
    look = TH.make(path, st)
    for b in st['beats']:
        for sc in b['scenes']:
            if sc.get('type') == 'art':
                sc['_path'] = TH.DS.art_path(path, sc['file'])
    set_theme(look)
    err = validate(st, path)
    if err:
        print('INVALID:\n  ' + '\n  '.join(err))
        sys.exit(1)
    if mode == '--check':
        print('ok')
        return
    models = os.environ.get('TTS_DIR', '/home/claude/tts')
    have = os.path.exists(os.path.join(models, 'kokoro-v1.0.onnx'))
    if have:
        audio, rate = tts(st['beats'], os.path.join(models, 'kokoro-v1.0.onnx'), os.path.join(models, 'voices-v1.0.bin'))
        secs = [len(a) / rate for a in audio]
    else:
        if mode == '--out':
            sys.exit('TTS model not found; set TTS_DIR')
        secs = [len(b['say'].split()) / 2.9 for b in st['beats']]
    film = Film(st, secs)
    print(f'{len(film.shots)} shots, {film.total:.1f}s, theme: {look}')
    if mode == '--stills':
        tiles = []
        for i, (s0, (sc, dur)) in enumerate(zip(film.starts, film.shots)):
            tiles.append(cv2.resize(film.frame(int((s0 + dur * 0.82) * FPS)), (360, 640), interpolation=cv2.INTER_AREA))
        while len(tiles) % 5:
            tiles.append(np.zeros((640, 360, 3), np.uint8))
        rows = [np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]
        Image.fromarray(np.vstack(rows)).save(sys.argv[3], quality=88)
        return
    out = sys.argv[3]
    mix = soundtrack(audio, rate, film.starts, film.total)
    wav = tempfile.mktemp(suffix='.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '24',
                           '-maxrate', '8M', '-bufsize', '16M', '-g', '60', '-pix_fmt', 'yuv420p',
                           '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k',
                           '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    for f in range(int(film.total * FPS)):
        ff.stdin.write(film.frame(f).tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg failed')
    os.remove(wav)
    print('wrote', out)


if __name__ == '__main__':
    main()
