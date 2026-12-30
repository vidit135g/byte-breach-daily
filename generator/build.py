"""Byte & Breach daily news carousel: python3 build.py stories.json outdir  -> slide_01.png ..."""
import json, sys, os, math, base64, asyncio, re
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = base64.b64encode(open(os.path.join(HERE, 'manrope.woff2'), 'rb').read()).decode()
INK, MUTE, ACC = '#2a1a12', '#8a6150', '#c2461c'


# ------------------------------------------------------------------ clay-style SVG objects
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import looks


def defs():
    return '''<defs>
<filter id="sh" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#5a3520" flood-opacity=".28"/></filter>
''' + ''.join(f'<radialGradient id="g{n}" cx="35%" cy="28%" r="80%"><stop offset="0" stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
              for n, (a, b, c) in {
                  'gold': ('#ffe6a3', '#f0b43c', '#b9771b'), 'steel': ('#ffffff', '#c9ccd6', '#7d8393'),
                  'red': ('#ff9f86', '#e0502f', '#9e2a14'), 'blue': ('#b9ccff', '#4b6be8', '#2337a3'),
                  'cream': ('#ffffff', '#f6ecdf', '#cdb79f'), 'brick': ('#f2a07e', '#c8623f', '#8a3a22'),
                  'ink': ('#6b6f80', '#2d3040', '#11131c'), 'green': ('#b6f0c3', '#3cb468', '#1d7040'),
                  'purple': ('#d8c6ff', '#8a63e8', '#4b2fa3'), 'pink': ('#ffd0dd', '#f28aa8', '#b8476a')}.items()) + '</defs>'


def shadow(cx, cy, rx, ry=None):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry or rx * .18}" fill="#5a3520" opacity=".22" filter="url(#sh)"/>'


def gloss(cx, cy, rx, ry, rot=-25, o=.55):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#fff" opacity="{o}" transform="rotate({rot} {cx} {cy})"/>'


def robot(x, y, s, col='blue', eye='#7ff0ff'):
    g = f'<g transform="translate({x} {y}) scale({s})">'
    g += shadow(0, 190, 150)
    g += f'<line x1="0" y1="-150" x2="0" y2="-95" stroke="#2d3040" stroke-width="12" stroke-linecap="round"/><circle cx="0" cy="-160" r="22" fill="url(#gred)"/>'
    g += f'<rect x="-150" y="-100" width="300" height="230" rx="80" fill="url(#g{col})" filter="url(#soft)"/>'
    g += '<rect x="-112" y="-55" width="224" height="130" rx="58" fill="#1c2030"/>'
    g += f'<ellipse cx="-50" cy="10" rx="24" ry="30" fill="{eye}"/><ellipse cx="50" cy="10" rx="24" ry="30" fill="{eye}"/>'
    g += f'<rect x="-170" y="-10" width="30" height="70" rx="14" fill="url(#g{col})"/><rect x="140" y="-10" width="30" height="70" rx="14" fill="url(#g{col})"/>'
    g += gloss(-80, -70, 50, 18)
    return g + '</g>'


def wall(x, y, s, crack=True):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 210, 230)
    for r in range(5):
        for c in range(4):
            bx = -230 + c * 120 + (60 if r % 2 else 0)
            by = -200 + r * 80
            if bx > 150:
                continue
            g += f'<rect x="{bx}" y="{by}" width="112" height="72" rx="14" fill="url(#gbrick)" filter="url(#soft)"/>'
            g += gloss(bx + 36, by + 18, 26, 8, -10, .35)
    if crack:
        g += '<path d="M10 -200 L-20 -120 L30 -60 L-10 20 L40 90 L0 200" stroke="#2a1a12" stroke-width="16" fill="none" stroke-linejoin="round"/>'
        g += '<path d="M10 -200 L-20 -120 L30 -60 L-10 20 L40 90 L0 200" stroke="#ffd36b" stroke-width="6" fill="none" stroke-linejoin="round"/>'
    g += '<g transform="translate(150 -170) rotate(12)"><circle r="78" fill="url(#gred)" filter="url(#soft)"/>' + gloss(-24, -30, 30, 12) + \
         '<text y="16" text-anchor="middle" font-size="58" font-weight="800" fill="#fff" font-family="M">10.0</text></g>'
    return g + '</g>'


def controller(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 150, 230)
    body = 'M-200 -40 C-200 -110 -140 -120 -90 -110 L90 -110 C140 -120 200 -110 200 -40 L230 90 C240 150 170 170 130 120 L90 70 L-90 70 L-130 120 C-170 170 -240 150 -230 90 Z'
    g += f'<path d="{body}" fill="url(#gink)" filter="url(#soft)"/>'
    g += '<rect x="-150" y="-40" width="26" height="80" rx="8" fill="#e9ecf5"/><rect x="-177" y="-13" width="80" height="26" rx="8" fill="#e9ecf5"/>'
    for (bx, by, c) in ((130, -45, 'red'), (170, -5, 'gold'), (90, -5, 'blue'), (130, 35, 'green')):
        g += f'<circle cx="{bx}" cy="{by}" r="20" fill="url(#g{c})"/>'
    g += gloss(-120, -85, 60, 14, -5, .35)
    for k in range(6):                       # spilling data blocks
        g += f'<rect x="{-40 + k * 34}" y="{-170 - (k % 3) * 46}" width="36" height="36" rx="8" fill="url(#g{"gold" if k % 2 else "cream"})" transform="rotate({k * 14 - 30} {-22 + k * 34} {-152 - (k % 3) * 46})"/>'
    return g + '</g>'


def star(cx, cy, r, fill='gold', rot=0, broken=False):
    pts = ' '.join(f'{cx + (r if k % 2 == 0 else r * .45) * math.sin(math.pi * k / 5)},{cy - (r if k % 2 == 0 else r * .45) * math.cos(math.pi * k / 5)}' for k in range(10))
    s = f'<g transform="rotate({rot} {cx} {cy})"><polygon points="{pts}" fill="url(#g{fill})" stroke-linejoin="round" filter="url(#soft)"/>'
    if broken:
        s += f'<path d="M{cx - 4} {cy - r} L{cx + 10} {cy - 20} L{cx - 12} {cy + 4} L{cx + 6} {cy + r * .6}" stroke="#f4ede4" stroke-width="12" fill="none"/>'
    return s + gloss(cx - r * .25, cy - r * .3, r * .22, r * .1, -20, .5) + '</g>'


def reviews(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 200, 220)
    g += '<path d="M-150 -60 L150 -60 L180 190 L-180 190 Z" fill="url(#gcream)" filter="url(#soft)"/>'
    g += '<path d="M-70 -60 C-70 -150 70 -150 70 -60" stroke="#8a6150" stroke-width="20" fill="none" stroke-linecap="round"/>'
    for k in range(5):
        g += star(-120 + k * 60, 60, 30, 'gold' if k < 4 else 'red', 0, broken=(k == 4))
    g += '<rect x="-90" y="110" width="180" height="20" rx="10" fill="#d9c4ad"/>'
    return g + '</g>'


def puzzle(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 190, 200)
    d = ('M-140 -140 L-40 -140 C-40 -200 40 -200 40 -140 L140 -140 L140 -40 C200 -40 200 40 140 40 L140 140 '
         'L40 140 C40 80 -40 80 -40 140 L-140 140 L-140 40 C-80 40 -80 -40 -140 -40 Z')
    g += f'<path d="{d}" fill="url(#gpurple)" filter="url(#soft)"/>' + gloss(-80, -100, 46, 16)
    g += '<g transform="translate(60 40)"><ellipse rx="46" ry="58" fill="url(#gink)"/><circle cy="-62" r="26" fill="url(#gink)"/>'
    for sgn in (-1, 1):
        for k in range(3):
            g += f'<line x1="{sgn * 40}" y1="{-20 + k * 30}" x2="{sgn * 80}" y2="{-34 + k * 34}" stroke="#2d3040" stroke-width="9" stroke-linecap="round"/>'
    g += '<line x1="-12" y1="-84" x2="-30" y2="-114" stroke="#2d3040" stroke-width="7" stroke-linecap="round"/><line x1="12" y1="-84" x2="30" y2="-114" stroke="#2d3040" stroke-width="7" stroke-linecap="round"/>'
    g += '<circle cx="-10" cy="-66" r="7" fill="#ff5a4a"/><circle cx="10" cy="-66" r="7" fill="#ff5a4a"/></g>'
    return g + '</g>'


def shield(x, y, s, col='blue', lock=True):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 230, 190)
    d = 'M0 -210 C70 -170 140 -160 190 -160 C190 40 140 160 0 220 C-140 160 -190 40 -190 -160 C-140 -160 -70 -170 0 -210 Z'
    g += f'<path d="{d}" fill="url(#g{col})" filter="url(#soft)"/>'
    g += '<path d="M0 -170 C55 -140 110 -130 150 -128 C150 30 110 125 0 175 Z" fill="#fff" opacity=".14"/>'
    if lock:
        g += '<path d="M-50 -10 L-50 -50 C-50 -110 50 -110 50 -50 L50 -10" stroke="#f4ede4" stroke-width="22" fill="none"/>'
        g += '<rect x="-80" y="-14" width="160" height="130" rx="26" fill="url(#ggold)"/><circle cy="40" r="16" fill="#6b3d12"/><rect x="-6" y="40" width="12" height="40" rx="6" fill="#6b3d12"/>'
    g += gloss(-90, -120, 50, 18)
    for (sx, sy, r) in ((210, -170, 26), (250, -90, 14)):
        g += f'<path d="M{sx} {sy - r} Q{sx} {sy} {sx + r} {sy} Q{sx} {sy} {sx} {sy + r} Q{sx} {sy} {sx - r} {sy} Q{sx} {sy} {sx} {sy - r} Z" fill="#f0b43c"/>'
    return g + '</g>'


def padlock(x, y, s, rot=0):
    g = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">' + shadow(0, 150, 120)
    g += '<path d="M-60 -20 L-60 -70 C-60 -150 60 -150 60 -70 L60 -40" stroke="url(#gsteel)" stroke-width="30" fill="none" stroke-linecap="round"/>'
    g += '<rect x="-100" y="-30" width="200" height="170" rx="36" fill="url(#gred)" filter="url(#soft)"/><circle cy="40" r="20" fill="#6b1d0e"/>' + gloss(-50, 0, 36, 14)
    return g + '</g>'


def bug(x, y, s, col='red'):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 170, 140)
    for sg in (-1, 1):
        for k, yy in enumerate((-40, 20, 80)):
            g += f'<path d="M{sg*100} {yy} L{sg*190} {yy-30+k*30} L{sg*220} {yy+10+k*30}" stroke="#2d3040" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        g += f'<path d="M{sg*30} -150 Q{sg*90} -230 {sg*140} -250" stroke="#2d3040" stroke-width="10" fill="none" stroke-linecap="round"/>'
    g += f'<ellipse cy="40" rx="130" ry="165" fill="url(#g{col})" filter="url(#soft)"/><circle cy="-130" r="68" fill="url(#gink)"/>'
    g += '<line x1="0" y1="-110" x2="0" y2="205" stroke="#2a1a12" stroke-width="8" opacity=".6"/>'
    for (cx, cy, r) in ((-55, -10, 26), (55, 30, 26), (-45, 100, 22), (50, -50, 18)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2a1a12" opacity=".8"/>'
    g += '<circle cx="-24" cy="-140" r="10" fill="#fff"/><circle cx="24" cy="-140" r="10" fill="#fff"/>' + gloss(-50, -40, 30, 12)
    return g + '</g>'


def cloud(x, y, s, col='cream'):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 150, 200)
    g += f'<g fill="url(#g{col})" filter="url(#soft)"><circle cx="-110" cy="30" r="80"/><circle cx="-20" cy="-30" r="110"/><circle cx="100" cy="10" r="90"/><rect x="-190" y="30" width="380" height="80" rx="40"/></g>'
    g += gloss(-60, -60, 50, 18, -20, .6)
    return g + '</g>'


def key(x, y, s, col='gold'):
    g = f'<g transform="translate({x} {y}) rotate(-35) scale({s})">' + shadow(0, 150, 150)
    g += f'<circle cx="-110" r="90" fill="url(#g{col})" filter="url(#soft)"/><circle cx="-110" r="36" fill="#f6ecdf"/>'
    g += f'<rect x="-30" y="-24" width="300" height="48" rx="22" fill="url(#g{col})"/><rect x="190" y="10" width="34" height="80" rx="12" fill="url(#g{col})"/><rect x="130" y="10" width="34" height="60" rx="12" fill="url(#g{col})"/>'
    g += gloss(-130, -40, 40, 14)
    return g + '</g>'


def chip(x, y, s, col='purple'):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 190, 170)
    for k in range(5):
        o = -100 + k * 50
        g += f'<rect x="{o-10}" y="-190" width="20" height="60" rx="8" fill="url(#gsteel)"/><rect x="{o-10}" y="130" width="20" height="60" rx="8" fill="url(#gsteel)"/>'
        g += f'<rect x="-190" y="{o-10}" width="60" height="20" rx="8" fill="url(#gsteel)"/><rect x="130" y="{o-10}" width="60" height="20" rx="8" fill="url(#gsteel)"/>'
    g += f'<rect x="-140" y="-140" width="280" height="280" rx="48" fill="url(#g{col})" filter="url(#soft)"/><rect x="-80" y="-80" width="160" height="160" rx="28" fill="#1c2030"/>'
    g += '<text y="24" text-anchor="middle" font-size="84" font-weight="800" fill="#7ff0ff" font-family="M">AI</text>' + gloss(-80, -100, 40, 14)
    return g + '</g>'


def mail(x, y, s, col='cream'):
    g = f'<g transform="translate({x} {y}) rotate(-8) scale({s})">' + shadow(0, 150, 200)
    g += f'<rect x="-200" y="-120" width="400" height="260" rx="34" fill="url(#g{col})" filter="url(#soft)"/>'
    g += '<path d="M-190 -105 L0 40 L190 -105" stroke="#8a6150" stroke-width="12" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    g += '<g transform="translate(150 -120)"><circle r="56" fill="url(#gred)" filter="url(#soft)"/><text y="20" text-anchor="middle" font-size="64" font-weight="800" fill="#fff" font-family="M">!</text></g>'
    return g + '</g>'


def globe(x, y, s, col='blue'):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 200, 170)
    g += f'<circle r="170" fill="url(#g{col})" filter="url(#soft)"/>'
    g += '<g fill="none" stroke="#fff" stroke-width="7" opacity=".55"><ellipse rx="170" ry="60"/><ellipse rx="70" ry="170"/><line x1="-170" x2="170"/><line y1="-170" y2="170"/></g>'
    g += '<circle cx="80" cy="-70" r="14" fill="#ffd36b"/><circle cx="-60" cy="60" r="14" fill="#ffd36b"/><circle cx="20" cy="110" r="14" fill="#ffd36b"/>' + gloss(-70, -90, 50, 18)
    return g + '</g>'


def doc(x, y, s, col='cream'):
    g = f'<g transform="translate({x} {y}) rotate(6) scale({s})">' + shadow(0, 210, 160)
    g += f'<rect x="-140" y="-190" width="280" height="380" rx="30" fill="url(#g{col})" filter="url(#soft)"/>'
    for k, w in enumerate((200, 160, 200, 120, 180)):
        g += f'<rect x="-100" y="{-130+k*46}" width="{w}" height="18" rx="9" fill="#8a6150" opacity=".35"/>'
    g += '<g transform="translate(70 130) rotate(-12)"><circle r="62" fill="url(#ggold)" filter="url(#soft)"/><text y="20" text-anchor="middle" font-size="60" font-weight="800" fill="#6b3d12" font-family="M">&#167;</text></g>'
    return g + '</g>'


def coin(x, y, s, col='gold'):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 150, 140)
    g += f'<circle r="130" fill="url(#g{col})" filter="url(#soft)"/><circle r="98" fill="none" stroke="#fff" stroke-width="8" opacity=".5"/>'
    g += '<text y="34" text-anchor="middle" font-size="110" font-weight="800" fill="#7a4a10" font-family="M">$</text>' + gloss(-50, -60, 40, 14)
    return g + '</g>'


def skull_flag(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">' + shadow(0, 190, 150)
    g += '<rect x="-12" y="-210" width="24" height="400" rx="12" fill="url(#gsteel)"/>'
    g += '<path d="M12 -200 Q110 -240 200 -190 L200 -30 Q110 -80 12 -40 Z" fill="url(#gink)" filter="url(#soft)"/>'
    g += '<circle cx="105" cy="-120" r="30" fill="#f6ecdf"/><circle cx="95" cy="-126" r="6" fill="#11131c"/><circle cx="116" cy="-126" r="6" fill="#11131c"/>'
    return g + '</g>'


ART = {'robots': lambda: robot(380, 820, 1.25) + robot(140, 980, .55, 'purple') + robot(600, 1010, .5, 'green'),
       'wall': lambda: wall(420, 860, 1.25), 'controller': lambda: controller(400, 900, 1.25),
       'reviews': lambda: reviews(400, 860, 1.3), 'puzzle': lambda: puzzle(420, 870, 1.35),
       'shield': lambda: shield(420, 850, 1.3, 'blue')}


OBJ = {'robot': lambda x, y, k: robot(x, y, k), 'robot2': lambda x, y, k: robot(x, y, k, 'purple'), 'wall': lambda x, y, k: wall(x, y, k),
       'controller': lambda x, y, k: controller(x, y, k), 'reviews': lambda x, y, k: reviews(x, y, k), 'puzzle': lambda x, y, k: puzzle(x, y, k),
       'shield': lambda x, y, k: shield(x, y, k, 'blue'), 'shield_green': lambda x, y, k: shield(x, y, k, 'green', False),
       'padlock': lambda x, y, k: padlock(x, y, k), 'bug': lambda x, y, k: bug(x, y, k), 'cloud': lambda x, y, k: cloud(x, y, k),
       'cloud_blue': lambda x, y, k: cloud(x, y, k, 'blue'), 'key': lambda x, y, k: key(x, y, k), 'chip': lambda x, y, k: chip(x, y, k),
       'mail': lambda x, y, k: mail(x, y, k), 'globe': lambda x, y, k: globe(x, y, k), 'doc': lambda x, y, k: doc(x, y, k),
       'coin': lambda x, y, k: coin(x, y, k), 'flag': lambda x, y, k: skull_flag(x, y, k),
       'star': lambda x, y, k: star(x, y, 60 * k, 'gold', 12), 'star_broken': lambda x, y, k: star(x, y, 60 * k, 'gold', 12, True)}
# (x, y, scale) slots: first object is the hero, others orbit it
SLOTS = {1: [(400, 880, 1.3)], 2: [(360, 880, 1.1), (610, 1020, .55)], 3: [(380, 870, 1.0), (640, 1010, .5), (140, 1040, .45)],
         4: [(370, 860, .9), (630, 1000, .5), (130, 1040, .42), (610, 700, .4)]}


SRC = ''  # the stories.json being built


def drawn(name):
    body = open(looks.DS.art_path(SRC, name), encoding='utf-8').read()
    tag = '_' + re.sub(r'\W', '', name)  # gradient ids must not clash between drawings on one page
    body = re.sub(r'url\(#([\w-]+)\)', rf'url(#\1{tag})', re.sub(r'\bid="([\w-]+)"', rf'id="\1{tag}"', body))
    return '<div class="drawn">' + body.replace('<svg', '<svg preserveAspectRatio="xMidYMid slice"', 1) + '</div>'


def art_svg(kind):
    if isinstance(kind, str) and kind.endswith('.svg'):
        return drawn(kind)
    if isinstance(kind, str):
        kind = kind.split('+')
        if len(kind) == 1 and kind[0] in ART:
            return f'<svg class="art" viewBox="0 540 780 620" xmlns="http://www.w3.org/2000/svg">{defs()}{ART[kind[0]]()}</svg>'
    kind = kind[:4]
    body = ''.join(OBJ[k](*SLOTS[len(kind)][i]) for i, k in reversed(list(enumerate(kind))))
    return f'<svg class="art" viewBox="0 540 780 620" xmlns="http://www.w3.org/2000/svg">{defs()}{body}</svg>'


THEMES = {  # accent, mute, bg1, bg2, bg3, chip bg
    'default': ('#c2461c', '#8a6150', '#f6efe6', '#ead9c6', '#dcc2a8'),
    'breach': ('#b3261e', '#8a5048', '#fbeee9', '#f0d3c9', '#e2b4a6'),
    'vuln': ('#b86a00', '#86642e', '#fbf2dc', '#f2dfae', '#e4c47a'),
    'ai': ('#6a3fd1', '#6b5a8e', '#f3eefb', '#e1d6f4', '#c9b8ea'),
    'policy': ('#1f55c4', '#566a8f', '#edf2fb', '#d5e1f4', '#b6c9e8'),
    'privacy': ('#0e7c6b', '#4f7a72', '#ecf6f3', '#d0e8e1', '#aed3c8'),
    'gaming': ('#2a8a3e', '#5b7d5f', '#eef6ea', '#d8ebcf', '#b9d9a8'),
    'cloud': ('#1a73b8', '#527a99', '#eaf4fb', '#cfe5f4', '#a9cfe9'),
    'money': ('#9a6a00', '#80672e', '#fbf4df', '#f0e0a8', '#dcc272'),
    'night': ('#e8663c', '#b9a898', '#2b211c', '#1f1713', '#140e0b'),
}


# ------------------------------------------------------------------ slides
CSS = f'''@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONT}) format("woff2");font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#ccc}}
.s{{--acc:#c2461c;--mute:#8a6150;--b1:#f6efe6;--b2:#ead9c6;--b3:#dcc2a8;width:1080px;height:1350px;position:relative;overflow:hidden;font-family:M,sans-serif;color:{INK};
  background:radial-gradient(120% 90% at 30% 10%,var(--b1) 0%,var(--b2) 60%,var(--b3) 100%)}}
.s.light{{background:radial-gradient(110% 90% at 50% 40%,#fbf7f1 0%,#f3ebe0 70%,#e8dccd 100%)}}
.brand{{position:absolute;top:56px;left:72px;font-weight:800;font-size:26px;letter-spacing:.14em}}
.brand i{{font-style:normal;color:var(--acc)}}
.date{{position:absolute;top:58px;right:72px;font-size:24px;font-weight:600;color:var(--mute)}}
.pill{{display:inline-block;border:2.5px solid var(--mute);border-radius:999px;padding:10px 26px;font-size:30px;font-weight:600;color:{INK};background:rgba(255,255,255,.35)}}
.tag{{display:inline-flex;gap:12px;align-items:center;font-size:24px;font-weight:800;letter-spacing:.12em;color:var(--acc);margin-bottom:22px}}
.tag b{{background:var(--acc);color:#fff;border-radius:10px;padding:4px 12px;letter-spacing:.04em}}
.txt{{position:absolute;left:72px;top:150px;width:600px;z-index:2}}
h2{{font-size:56px;line-height:1.08;font-weight:600;color:var(--mute);margin-top:26px}}
h2 strong{{color:{INK};font-weight:800}}
.big{{font-size:118px;line-height:.95;font-weight:800;letter-spacing:-.03em;margin:14px 0 22px;color:{INK}}}
.body{{font-size:33px;line-height:1.38;font-weight:500;color:#3d2a20}}
.body b{{font-weight:800;color:{INK}}}
.why{{display:flex;gap:18px;align-items:flex-start;margin-top:30px}}
.why .ic{{flex:0 0 66px;height:66px;border-radius:50%;background:rgba(255,255,255,.45);border:2.5px solid var(--mute);display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800;color:var(--acc)}}
.why p{{max-width:500px;font-size:29px;line-height:1.3;font-weight:700;color:{INK}}}
.note{{font-size:22px;color:var(--mute);font-weight:600;margin-top:14px}}
.art{{position:absolute;right:10px;bottom:70px;width:500px;z-index:1}}
.flip .txt{{left:408px}}.flip .art{{right:auto;left:10px}}.flip .src{{left:auto;right:72px;text-align:right}}
.night{{color:#f6efe6}}.night h2 strong,.night .big,.night .body b,.night .why p,.night .pill{{color:#f6efe6}}.night .body{{color:#e6d9cb}}.night .pill{{background:rgba(255,255,255,.08)}}.night .why .ic{{background:rgba(255,255,255,.1)}}
.src{{position:absolute;left:72px;bottom:64px;font-size:22px;font-weight:600;color:var(--mute);z-index:3;max-width:560px}}
.handle{{position:absolute;right:72px;bottom:64px;font-size:22px;font-weight:700;color:var(--mute);z-index:3}}
.dots{{position:absolute;bottom:30px;left:0;right:0;display:flex;gap:10px;justify-content:center;z-index:3}}
.dots span{{width:11px;height:11px;border-radius:50%;background:var(--mute);opacity:.3}}
.dots span.on{{opacity:1;width:30px;border-radius:6px}}
.cover .center{{position:absolute;top:400px;left:0;right:0;text-align:center;z-index:3}}
.cover .center p{{font-size:52px;font-weight:500;line-height:1.2}}
.cover .center .big{{font-size:150px;margin:18px 0}}
.cover .sub{{position:absolute;top:1010px;left:0;right:0;text-align:center;font-size:44px;font-weight:500;line-height:1.2;z-index:3}}
.arrow{{display:inline-flex;margin-top:22px;width:84px;height:84px;border-radius:50%;border:3px solid {INK};align-items:center;justify-content:center;font-size:44px}}
.layer{{position:absolute;inset:0;z-index:1}}
.end h2{{text-align:center;font-size:72px;color:{INK};margin:0}}
.end h2 span{{color:var(--mute)}}
.end .lead{{text-align:center;font-size:34px;font-weight:500;margin-top:26px;color:#3d2a20}}
.checks{{position:absolute;top:640px;left:0;right:0;display:flex;justify-content:center;gap:28px;z-index:3}}
.chk{{width:220px;text-align:center}}
.chk i{{display:flex;margin:0 auto 18px;width:84px;height:84px;border-radius:50%;background:{INK};color:#fff;align-items:center;justify-content:center;font-size:42px;font-style:normal;font-weight:800}}
.chk p{{font-size:28px;font-weight:700;line-height:1.2}}
.cta{{position:absolute;bottom:90px;left:0;right:0;text-align:center;z-index:3}}
.cta .pill{{font-size:34px;background:{INK};color:#f6efe6;border-color:{INK};padding:18px 40px}}
'''


def dots(i, n):
    return '<div class="dots">' + ''.join(f'<span class="{"on" if k == i else ""}"></span>' for k in range(n)) + '</div>'


def cover(d, n):
    if d['cover'].get('objs'):
        sl = [(140, 260, .7), (930, 250, .55), (170, 1210, .6), (950, 1080, .6), (960, 1260, .45), (80, 760, .45)]
        if LOOK == 'noir':
            sl = [(800, 1090, 1.15), (960, 230, .45)]
        elif LOOK == 'emerald':
            sl = [(540, 350, .75), (130, 1210, .4), (950, 1210, .4)]
        elif LOOK == 'ledger':
            sl = [(250, 1180, .45), (540, 1190, .55), (830, 1180, .45)]
        objs = ''.join(OBJ[k](*sl[j]) for j, k in enumerate(d['cover']['objs'][:len(sl)]))
    else:
        objs = (padlock(140, 260, .75, -14) + robot(930, 250, .55, 'purple') + controller(170, 1210, .6) +
            star(950, 1080, 70, 'gold', 15) + shield(960, 1260, .45, 'blue') + puzzle(80, 760, .45))
    return f'''<section class="s cover{tone()}" style="{theme_style(d['cover'].get('theme', 'default'))}"><div class="brand">BYTE <i>&amp;</i> BREACH</div><div class="date">{d["date"]}</div>
{drawn(d['cover']['art_file']) if d['cover'].get('art_file') else f'<svg class="layer" viewBox="0 0 1080 1350">{defs()}{objs}</svg>'}
<div class="center"><p>{d["cover"]["pre"]}</p><div class="big">{d["cover"]["big"]}</div></div>
<div class="sub">{d["cover"]["sub"]}<br><span class="arrow">&rarr;</span></div>{dots(0, n)}</section>'''


LOOK = 'aurora'


def theme_style(name):
    return looks.variables(LOOK, THEMES.get(name, THEMES['default'])[0])


def tone():
    return ' night' if looks.LOOKS[LOOK]['dark'] else ''


def story(st, i, n):
    th = st.get('theme', 'default')
    cls = ('s ' + ('flip' if st.get('layout') == 'flip' else '') + tone()).strip()
    return f'''<section class="{cls}" style="{theme_style(th)}"><div class="brand" style="color:inherit">BYTE <i>&amp;</i> BREACH</div><div class="date">{i:02d} / {n - 2:02d}</div>
<div class="txt"><div class="tag"><b>{i:02d}</b>{st["tag"]}</div><span class="pill">{st["pill"]}</span>
<h2>{st["head"]}</h2><div class="big" style="font-size:{st.get("bigsize", 118)}px">{st["big"]}</div>
<div class="body">{st["body"]}</div>
<div class="why"><div class="ic">!</div><p>{st["why"]}</p></div>{f'<div class="note">{st["note"]}</div>' if st.get("note") else ''}</div>
<div class="disc"></div>{art_svg(st["art"])}<div class="src">Source: {st["src"]}</div>{dots(i, n)}</section>'''


def ending(d, n):
    e = d['end']
    arc = '<path d="M150 760 Q540 520 930 760" stroke="#8a6150" stroke-width="5" fill="none" stroke-dasharray="2 16" stroke-linecap="round"/>'
    return f'''<section class="s end{tone()}" style="{theme_style('default')}"><div class="brand">BYTE <i>&amp;</i> BREACH</div><div class="date">{d["date"]}</div>
<div class="sa" style="position:absolute;left:90px;right:90px;top:900px;height:220px;z-index:3;display:flex;align-items:center;gap:26px;background:rgba(255,255,255,.55);border:2.5px solid var(--mute);border-radius:40px;padding:0 40px 0 14px">
<svg width="190" height="200" viewBox="-230 -240 500 500" style="flex:0 0 190px">{defs()}{shield(0, 0, .9, 'blue')}</svg>
<div><div style="font-size:22px;font-weight:800;letter-spacing:.14em;color:var(--acc)">ALSO ON ANDROID</div><div style="font-size:46px;font-weight:800;line-height:1.15;margin:4px 0">SecureAware app</div><div style="font-size:26px;font-weight:600;line-height:1.3">Security news with sources, plus scam-safety guides in English &amp; Hindi. Free on Google Play.</div></div></div>
<div style="position:absolute;top:200px;left:60px;right:60px;z-index:3"><h2>{e["h1"]}<br><span>{e["h2"]}</span></h2><p class="lead">{e["lead"]}</p></div>
<div class="checks">{''.join(f'<div class="chk"><i>&#10003;</i><p>{c}</p></div>' for c in e["checks"])}</div>
<div class="cta"><span class="pill">{e["cta"]}</span></div>{dots(n - 1, n)}</section>'''


async def render(html, out, n):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        await pg.set_content(html)
        await pg.evaluate('document.fonts.ready')
        for k, el in enumerate(await pg.query_selector_all('section.s')):
            await el.screenshot(path=f'{out}/slide_{k + 1:02d}.png')
        await b.close()


if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    n = len(d['stories']) + 2
    SRC = os.path.abspath(sys.argv[1])
    LOOK = looks.pick(sys.argv[1], d)
    print('look', LOOK)
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{looks.css(LOOK)}</style></head><body>' + cover(d, n) + \
        ''.join(story(s, i + 1, n) for i, s in enumerate(d['stories'])) + ending(d, n) + '</body></html>'
    open(f'{out}/carousel.html', 'w').write(html)
    asyncio.run(render(html, out, n))
    print('ok', n, 'slides')
