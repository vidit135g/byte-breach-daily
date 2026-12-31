"""A theme for every post, and the checks that keep each post's drawings new.

Every content file gets a number (its place in date order). The number sets the hue (golden-angle steps), the background
pattern, the type, the card shape and the picture frame. The cycles have different lengths, so no two posts share a
combination and neighbours differ in all of them. A file may override any key with a "design" block.
"""
import colorsys, glob, hashlib, math, os, random, re
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
PATTERNS = ('orbs', 'grid', 'halftone', 'rings', 'stripes', 'waves', 'rays', 'skyline', 'hexes', 'shards', 'contours', 'circuit', 'stars')
FONTS = ('grotesk', 'serif', 'archivo', 'bebas', 'playfair', 'mono', 'manrope')
CARDS = ('glass', 'outline', 'shadow', 'solid', 'ticket')
FRAMES = ('panel', 'comic', 'circle', 'arch', 'hex', 'full', 'blob', 'slant')
OFFSET = {'news': 0, 'stories': 4, 'editions': 9}


def number(kind, path):
    """Place of this file in its queue. Dates lead the names, so later posts never renumber earlier ones."""
    path = os.path.abspath(path)
    if kind == 'editions':
        key, names = os.path.basename(os.path.dirname(path)), sorted(os.listdir(os.path.join(ROOT, 'editions')))
    else:
        key, names = os.path.basename(path), sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, kind, 'queue', '*.json')))
    return names.index(key) if key in names else int(hashlib.sha1(key.encode()).hexdigest()[:6], 16)


def _hex(h, s, v):
    return '#%02x%02x%02x' % tuple(int(c * 255) for c in colorsys.hsv_to_rgb((h % 360) / 360, s, v))


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


# Hand-picked and owner approved (31 Dec 2026). Do not go back to generating colours: it produced muddy, clashing posts.
# (background top, middle, bottom, accent, second accent, text, light page)
LOOKS = (
    (('#1c1c22', '#141418', '#0e0e11'), '#ff5a2f', '#f3f0e9', '#f3f0e9', False),
    (('#f7f4ed', '#f3f0e9', '#e9e4d8'), '#c7330c', '#2447c6', '#121216', True),
    (('#16244a', '#101a38', '#0a1128'), '#ffc247', '#cfe0ff', '#f4f6fb', False),
    (('#f3f6f0', '#e9efe5', '#dce5d7'), '#0e6b4f', '#b4541e', '#10201a', True),
    (('#2747d8', '#1f36a8', '#172774'), '#ffe066', '#dde5ff', '#ffffff', False),
    (('#2a1533', '#1f0f27', '#14091a'), '#ff8a70', '#ebdcf2', '#faf5fc', False),
)


def spec(kind, path, data=None):
    n = number(kind, path) + OFFSET[kind]
    bg, accent, accent2, ink, light = LOOKS[n % len(LOOKS)]
    d = dict(n=n, light=light, pattern=('rings', 'contours', 'orbs')[n % 3], font=('grotesk', 'manrope')[n % 2],
             card=('solid', 'outline', 'glass')[n % 3], frame=('panel', 'arch', 'circle', 'full')[n % 4],
             align='left', low_title=bool(n % 2), bg=list(bg), accent=accent, accent2=accent2, ink=ink)
    d.update((data or {}).get('design', {}))
    d['on'] = '#ffffff' if d['light'] else '#0d0b12'
    return d


def background(d, w=1080, h=1920):
    """One still layer: a three-stop gradient plus this post's own scattering of the pattern."""
    rs = random.Random(d['n'] * 7919 + 17)
    c = [rgb(x) for x in d['bg']]
    cy = rs.uniform(.12, .55)
    strip = Image.new('RGB', (1, h))
    for y in range(h):
        u = y / h
        a, b, k = (c[0], c[1], u / cy) if u < cy else (c[1], c[2], (u - cy) / (1 - cy))
        strip.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    im = strip.resize((w, h)).convert('RGBA')
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    ac, ac2, ink = rgb(d['accent']), rgb(d['accent2']), rgb(d['ink'])
    p, blur = d['pattern'], 0
    if p == 'orbs':
        for _ in range(7):
            x, y, r = rs.uniform(0, w), rs.uniform(0, h), rs.uniform(120, 420)
            g.ellipse([x - r, y - r, x + r, y + r], fill=rs.choice([ac, ac2]) + (rs.randint(45, 90),))
        blur = 70
    elif p == 'grid':
        s = rs.choice([60, 90, 120])
        for x in range(0, w, s):
            g.line([(x, 0), (x, h)], fill=ink + (26,), width=2)
        for y in range(0, h, s):
            g.line([(0, y), (w, y)], fill=ink + (26,), width=2)
        for _ in range(14):
            x, y = rs.randrange(0, w, s), rs.randrange(0, h, s)
            g.rectangle([x, y, x + s, y + s], fill=ac + (50,))
    elif p == 'halftone':
        s, ox, oy = 30, rs.uniform(0, w), rs.uniform(0, h)
        for y in range(0, h, s):
            for x in range((y // s % 2) * 15, w, s):
                r = max(0, 11 - math.hypot(x - ox, y - oy) / 110)
                if r > 1:
                    g.ellipse([x - r, y - r, x + r, y + r], fill=ac + (90,))
    elif p == 'rings':
        for _ in range(3):
            x, y = rs.uniform(-100, w + 100), rs.uniform(0, h)
            for r in range(80, 620, rs.choice([70, 100])):
                g.ellipse([x - r, y - r, x + r, y + r], outline=rs.choice([ac, ac2]) + (55,), width=5)
    elif p == 'stripes':
        s = rs.choice([110, 160, 230])
        for x in range(-h, w + h, s):
            g.polygon([(x, 0), (x + s * .4, 0), (x + s * .4 - h * .6, h), (x - h * .6, h)], fill=ac + (24,))
    elif p == 'waves':
        for k in range(16):
            y0, amp, f, ph = k * h / 15, rs.uniform(20, 80), rs.uniform(.004, .012), rs.uniform(0, 6)
            g.line([(x, y0 + amp * math.sin(x * f + ph)) for x in range(0, w + 20, 20)], fill=(ac if k % 3 else ac2) + (65,), width=6)
    elif p == 'rays':
        x, y, n = rs.uniform(150, w - 150), rs.uniform(200, h - 400), rs.randint(12, 26)
        for i in range(n):
            a = i * 2 * math.pi / n
            g.polygon([(x, y)] + [(x + 2600 * math.cos(a + k), y + 2600 * math.sin(a + k)) for k in (0, math.pi / n)], fill=ac + (26,))
    elif p == 'skyline':
        x = -20
        base = tuple(int(v * .6) for v in c[2])
        while x < w:
            bw, bh = rs.randint(80, 200), rs.randint(int(h * .08), int(h * .3))
            g.rectangle([x, h - bh, x + bw, h], fill=base + (230,))
            for wy in range(h - bh + 24, h - 30, 44):
                for wx in range(x + 14, x + bw - 22, 34):
                    if rs.random() < .28:
                        g.rectangle([wx, wy, wx + 14, wy + 18], fill=ac + (170,))
            x += bw + 8
        r = rs.uniform(90, 210)
        x, y = rs.uniform(150, w - 150), rs.uniform(150, h * .4)
        g.ellipse([x - r, y - r, x + r, y + r], fill=ac2 + (70,))
    elif p == 'hexes':
        s = rs.choice([70, 100])
        for j in range(int(h / (s * 1.5)) + 2):
            for i in range(int(w / (s * 1.73)) + 2):
                x, y = i * s * 1.732 + (j % 2) * s * .866, j * s * 1.5
                pts = [(x + s * math.cos(math.pi / 3 * k + math.pi / 6), y + s * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)]
                g.polygon(pts, outline=ink + (28,), fill=ac + (60,) if rs.random() < .08 else None)
    elif p == 'shards':
        for _ in range(26):
            x, y, r = rs.uniform(0, w), rs.uniform(0, h), rs.uniform(60, 300)
            g.polygon([(x + rs.uniform(-r, r), y + rs.uniform(-r, r)) for _ in range(3)], fill=rs.choice([ac, ac2]) + (rs.randint(18, 48),))
    elif p == 'contours':
        for _ in range(4):
            x, y, ph = rs.uniform(0, w), rs.uniform(0, h), rs.uniform(0, 6)
            for r in range(50, 520, 46):
                pts = [(x + r * (1 + .22 * math.sin(3 * a + ph) + .1 * math.sin(5 * a)) * math.cos(a),
                        y + r * (1 + .22 * math.sin(3 * a + ph) + .1 * math.sin(5 * a)) * math.sin(a))
                       for a in (i * math.pi / 40 for i in range(81))]
                g.line(pts, fill=ac + (45,), width=4)
    elif p == 'circuit':
        for _ in range(46):
            x, y = rs.randrange(0, w, 40), rs.randrange(0, h, 40)
            pts = [(x, y)]
            for k in range(3):
                x, y = (x + rs.choice([-1, 1]) * rs.randrange(80, 260, 40), y) if k % 2 == 0 else (x, y + rs.choice([-1, 1]) * rs.randrange(80, 260, 40))
                pts.append((x, y))
            g.line(pts, fill=ac + (48,), width=5)
            g.ellipse([x - 11, y - 11, x + 11, y + 11], outline=ac2 + (110,), width=5)
    else:  # stars
        for _ in range(170):
            x, y, r = rs.uniform(0, w), rs.uniform(0, h), rs.choice([2, 2, 3, 4, 9])
            if r == 9:
                g.polygon([(x, y - 22), (x + 5, y - 5), (x + 22, y), (x + 5, y + 5), (x, y + 22), (x - 5, y + 5), (x - 22, y), (x - 5, y - 5)], fill=ac + (130,))
            else:
                g.ellipse([x - r, y - r, x + r, y + r], fill=ink + (rs.randint(40, 120),))
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(lay)
    return im


# ---------------------------------------------------------------- hand-drawn art per post
def art_path(content_path, name):
    p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(content_path)), name))
    return p if p.startswith(ROOT + os.sep) else os.path.join(ROOT, 'missing')


def check_art(content_path, names, minimum):
    """Each post brings its own drawings: enough of them, detailed enough, and never one used before."""
    err, seen = [], set()
    others = {}
    for f in glob.glob(os.path.join(ROOT, '**', '*.svg'), recursive=True):
        others[os.path.abspath(f)] = hashlib.sha1(re.sub(rb'\s', b'', open(f, 'rb').read())).hexdigest()
    mine = [art_path(content_path, x) for x in names]
    if len(set(mine)) < minimum:
        err.append(f'draw at least {minimum} new SVG illustrations for this post (has {len(set(mine))})')
    for name, p in zip(names, mine):
        if not os.path.isfile(p):
            err.append(f'illustration not found: {name}')
            continue
        s = open(p, encoding='utf-8').read()
        if '<svg' not in s or 'viewBox' not in s:
            err.append(f'{name}: needs an <svg> with a viewBox')
        if re.search(r'<(script|image|foreignObject|text)\b|href\s*=\s*["\'](?!#)|url\((?!#)', s):
            err.append(f'{name}: shapes and gradients only (no script, text, images or outside links)')
        if re.search(r'(hsla?|hwb|lab|lch|oklab|oklch|var|color-mix|light-dark)\(|<(style|filter)\b', s, re.I):
            err.append(f'{name}: use hex colours and plain attributes (no hsl(), var(), <style> or filters; they render black)')
        if len(re.findall(r'<(path|circle|rect|ellipse|polygon|polyline|line)\b', s)) < 25:
            err.append(f'{name}: too plain; draw a real scene (at least 25 shapes)')
        if others.get(p) in [v for k, v in others.items() if k != p and k not in mine] or others.get(p) in seen:
            err.append(f'{name}: same drawing as an earlier one; draw a new one')
        seen.add(others.get(p))
    return err


if __name__ == '__main__':  # python3 design.py news|stories <content.json>: the colours to draw with
    import sys
    t = spec(sys.argv[1], sys.argv[2])
    print('background', t['bg'][1], ' text', t['ink'], ' accent', t['accent'], ' second accent', t['accent2'])
