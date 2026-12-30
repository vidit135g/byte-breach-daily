"""Five looks for the story Reels. They take turns by queue order, so neighbouring Reels never match."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(__file__)
W, H = 1080, 1920

THEMES = {
    'gold':      dict(font='bebas',   accent=(255, 196, 76),  second=(255, 232, 170), top=(10, 12, 28),   bot=(30, 26, 52),
                      card=(52, 46, 80),   grade=(34, 28, 66),   frame='panel',  clay=True,  low_title=False),
    'blueprint': dict(font='grotesk', accent=(72, 224, 255),  second=(180, 240, 255), top=(9, 36, 82),    bot=(12, 58, 120),
                      card=(20, 70, 130),  grade=(14, 74, 140),  frame='full',   clay=False, low_title=True),
    'paper':     dict(font='serif',   accent=(255, 92, 66),   second=(255, 190, 90),  top=(243, 233, 212), bot=(228, 212, 184),
                      card=(70, 54, 60),   grade=(150, 100, 70), frame='comic',  clay=True,  low_title=True),
    'sunset':    dict(font='archivo', accent=(255, 224, 96),  second=(255, 160, 180), top=(52, 22, 92),   bot=(238, 106, 66),
                      card=(120, 50, 100), grade=(130, 44, 90),  frame='circle', clay=False, low_title=False),
    'mint':      dict(font='grotesk', accent=(110, 240, 180), second=(200, 255, 225), top=(4, 34, 38),    bot=(8, 62, 62),
                      card=(18, 88, 84),   grade=(8, 80, 76),    frame='arch',   clay=True,  low_title=False),
}
ORDER = ('gold', 'blueprint', 'paper', 'sunset', 'mint')


def font_path(t):
    return os.path.join(HERE, 'fonts', THEMES[t]['font'] + '.ttf')


def background(t):
    c = THEMES[t]
    y = np.linspace(0, 1, H)[:, None, None]
    a = (np.array(c['top'], np.float32) * (1 - y) + np.array(c['bot'], np.float32) * y)
    im = Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ac = c['accent']
    if t == 'gold':
        d.polygon([(400, -20), (680, -20), (1060, 1920), (20, 1920)], fill=(255, 226, 160, 30))
        lay = lay.filter(ImageFilter.GaussianBlur(30))
        d = ImageDraw.Draw(lay)
        rs = np.random.RandomState(3)
        for _ in range(70):
            x, yy, r = rs.randint(0, W), rs.randint(0, H), rs.randint(2, 6)
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=ac + (int(rs.randint(40, 110)),))
    elif t == 'blueprint':
        for x in range(0, W, 60):
            d.line([(x, 0), (x, H)], fill=(255, 255, 255, 46 if x % 300 == 0 else 20), width=2)
        for yy in range(0, H, 60):
            d.line([(0, yy), (W, yy)], fill=(255, 255, 255, 46 if yy % 300 == 0 else 20), width=2)
        for r in (240, 380):
            d.arc([900 - r, 260 - r, 900 + r, 260 + r], 0, 360, fill=ac + (60,), width=3)
    elif t == 'paper':
        for yy in range(0, H, 26):
            for x in range((yy // 26 % 2) * 13, W, 26):
                r = 1 + 5 * max(0, (yy / H - .45)) + 3 * max(0, (.18 - yy / H)) * 3
                d.ellipse([x - r, yy - r, x + r, yy + r], fill=(120, 80, 50, 60))
        d.rectangle([34, 34, W - 34, H - 34], outline=(60, 40, 34, 150), width=5)
    elif t == 'sunset':
        d.ellipse([190, 720, 890, 1420], fill=(255, 206, 120, 110))
        rs = np.random.RandomState(8)
        x = -10
        while x < W:
            bw, bh = rs.randint(90, 180), rs.randint(220, 560)
            d.rectangle([x, H - bh, x + bw, H], fill=(36, 14, 58, 235))
            for wy in range(H - bh + 26, H - 30, 46):
                for wx in range(x + 16, x + bw - 24, 36):
                    if rs.rand() < .3:
                        d.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 214, 120, 170))
            x += bw + 6
    else:
        for r in range(160, 1500, 130):
            d.ellipse([540 - r, 900 - r, 540 + r, 900 + r], outline=ac + (38,), width=5)
    im.alpha_composite(lay)
    return im


def grade(t, wall):
    """Pull a room towards the theme colour so the same room reads differently in each look."""
    a = np.asarray(wall.convert('RGBA'), np.float32)
    lum = a[..., :3] @ np.array([.3, .59, .11], np.float32)
    tint = np.array(THEMES[t]['grade'], np.float32)
    duo = np.clip(tint * 0.55 + lum[..., None] * 0.95, 0, 255)
    a[..., :3] = a[..., :3] * 0.45 + duo * 0.55
    return Image.fromarray(a.astype(np.uint8))


def frame_scene(t, scene):
    """Show the character scene as the theme's kind of picture: panel, comic cell, circle, arch or full frame."""
    kind = THEMES[t]['frame']
    if kind == 'full':
        return scene
    ac = THEMES[t]['accent']
    box, at = {'panel': ((60, 420, 1020, 1420), (60, 400)), 'comic': ((60, 420, 1020, 1420), (60, 400)),
               'circle': ((80, 400, 1000, 1320), (80, 430)), 'arch': ((110, 380, 970, 1380), (110, 390))}[kind]
    crop = scene.convert('RGBA').crop(box)
    w, h = crop.size
    mask = Image.new('L', (w * 2, h * 2), 0)
    d = ImageDraw.Draw(mask)
    if kind == 'circle':
        d.ellipse([0, 0, w * 2 - 1, h * 2 - 1], fill=255)
    elif kind == 'arch':
        d.ellipse([0, 0, w * 2 - 1, w * 2 - 1], fill=255)
        d.rectangle([0, w, w * 2 - 1, h * 2 - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 90 if kind == 'panel' else 6, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    out = background(t)
    pad = 12
    big = mask.resize((w + pad * 2, h + pad * 2), Image.LANCZOS)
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
