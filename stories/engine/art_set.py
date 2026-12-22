import numpy as np
from PIL import ImageFont
from kit import *

OX, OY = 150, 200
BW, BH = 1380, 2320
FONT = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'fonts', 'Poppins-Bold.ttf')


def sh(p):
    return [(x + OX, y + OY) for x, y in p]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(pen, pts, fill, w=4.4):
    pen.poly(sh(pts), fill, smooth=False, jit=0.5)
    pen.stroke(sh(pts + [pts[0]]), w, INK, smooth=False, taper=0.05, press=0.25, wob=0.5)


def circle(cx, cy, r, n=22):
    return [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def text(pen, xy, s, size, fill, anchor='la', stroke=0):
    f = ImageFont.truetype(FONT, int(size * pen.ss))
    pen.d.text((xy[0] * pen.ss, xy[1] * pen.ss), s, font=f, fill=fill, anchor=anchor,
               stroke_width=int(stroke * pen.ss), stroke_fill=INK)
