"""Each story Reel gets its own theme (design.py): background, type, colours, picture frame, title layout, cast colouring."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import design as DS

HERE = os.path.dirname(__file__)
W, H = 1080, 1920

FILES = {'grotesk': 'grotesk', 'serif': 'serif', 'archivo': 'archivo', 'bebas': 'bebas', 'playfair': 'playfair', 'mono': 'mono', 'manrope': 'grotesk'}
THEMES = {}
N = [0]  # story number, drives the cast


def make(path, story):
    """This story's own theme, from design.py."""
    d = DS.spec('stories', path, story)
    bg = [DS.rgb(c) for c in d['bg']]
    ac = DS.rgb(d['accent'])
    deep = bg[1] if not d['light'] else tuple(int(v * .5) for v in DS.rgb(d['accent2']))
    THEMES['own'] = dict(design=d, font=FILES[d['font']], accent=ac, second=DS.rgb(d['accent2']) if not d['light'] else (255, 214, 150),
                         card=deep if max(deep) < 190 else (70, 60, 80), grade=deep, frame=d['frame'], clay=d['n'] % 2 == 0,
                         low_title=d['low_title'])
    N[0] = d['n']
    return 'own'


def font_path(t):
    return os.path.join(HERE, 'fonts', THEMES[t]['font'] + '.ttf')


def background(t):
    return DS.background(THEMES[t]['design'])


def grade(t, wall):
    """Pull a room towards the theme colour so the same room reads differently in each look."""
    a = np.asarray(wall.convert('RGBA'), np.float32)
    lum = a[..., :3] @ np.array([.3, .59, .11], np.float32)
    tint = np.array(THEMES[t]['grade'], np.float32)
    duo = np.clip(tint * 0.55 + lum[..., None] * 0.95, 0, 255)
    a[..., :3] = a[..., :3] * 0.45 + duo * 0.55
    return Image.fromarray(a.astype(np.uint8))


def frame_mask(kind, w, h):
    mask = Image.new('L', (w * 2, h * 2), 0)
    d = ImageDraw.Draw(mask)
    W2, H2 = w * 2 - 1, h * 2 - 1
    if kind == 'circle':
        d.ellipse([0, 0, W2, H2], fill=255)
    elif kind == 'arch':
        d.ellipse([0, 0, W2, W2], fill=255)
        d.rectangle([0, w, W2, H2], fill=255)
    elif kind == 'hex':
        d.polygon([(W2 * .2, 0), (W2 * .8, 0), (W2, H2 * .5), (W2 * .8, H2), (W2 * .2, H2), (0, H2 * .5)], fill=255)
    elif kind == 'slant':
        d.polygon([(0, H2 * .07), (W2, 0), (W2, H2 * .93), (0, H2)], fill=255)
    elif kind == 'blob':
        d.rounded_rectangle([0, 0, W2, H2], 420, fill=255)
        d.rectangle([W2 // 2, H2 // 2, W2, H2], fill=255)
    else:
        d.rounded_rectangle([0, 0, W2, H2], 90 if kind == 'panel' else 6, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    return mask


def clip_art(t, pic):
    """A drawing cut to the theme's frame shape, with an accent edge."""
    kind = THEMES[t]['frame']
    kind = 'panel' if kind == 'full' else kind
    if kind == 'circle':
        side = min(pic.size)
        pic = pic.crop(((pic.width - side) // 2, (pic.height - side) // 2, (pic.width + side) // 2, (pic.height + side) // 2))
    w, h = pic.width + 24, pic.height + 24
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.paste(Image.new('RGBA', (w, h), THEMES[t]['accent'] + (255,)), (0, 0), frame_mask(kind, w, h))
    inner = frame_mask(kind, pic.width, pic.height)
    out.paste(pic, (12, 12), ImageChops.multiply(inner, pic.getchannel('A')))
    return out


def frame_scene(t, scene):
    """Show the character scene as the theme's kind of picture: panel, comic cell, circle, arch or full frame."""
    kind = THEMES[t]['frame']
    if kind == 'full':
        return scene
    ac = THEMES[t]['accent']
    box, at = {'circle': ((80, 400, 1000, 1320), (80, 430)), 'arch': ((110, 380, 970, 1380), (110, 390))}.get(
        kind, ((60, 420, 1020, 1420), (60, 400)))
    crop = scene.convert('RGBA').crop(box)
    w, h = crop.size
    mask = frame_mask(kind, w, h)
    out = background(t)
    pad = 12
    big = mask.resize((w + 24, h + 24), Image.LANCZOS)
    pad = 12
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    off = 26 if kind == 'comic' else 0
    shadow.paste((0, 0, 0, 200 if kind == 'comic' else 150), (at[0] - pad + off, at[1] - pad + off + 8), big)
    if kind != 'comic':
        shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    out.alpha_composite(shadow)
    out.paste((23, 11, 8, 255) if kind == 'comic' else ac + (255,), (at[0] - pad, at[1] - pad), big)
    out.paste(crop, at, mask)
    return out


def clay(name, size):
    p = os.path.join(HERE, 'clay', name + '.png')
    return Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS) if os.path.exists(p) else None


def drawing(path, width):
    """Rasterise a drawing made for this story."""
    import cairosvg
    png = cairosvg.svg2png(url=path, output_width=width)
    return Image.open(__import__('io').BytesIO(png)).convert('RGBA')
