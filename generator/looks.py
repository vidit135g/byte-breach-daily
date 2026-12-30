"""Each carousel gets its own generated theme (design.py). The four named looks remain only for stories.json files that ask."""
import base64, io, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import design as DS

ORDER = ('aurora', 'noir', 'ledger', 'emerald')
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'news', 'engine', 'fonts')


OWN = {}  # the generated theme of the edition being built


def pick(path, data):
    if data.get('look') in ORDER:
        return data['look']
    d = DS.spec('editions', path, data)
    OWN.update(d)
    LOOKS['gen'] = dict(dark=not d['light'], mute=_mix(d['ink'], d['bg'][1], .72), bg=tuple(d['bg']))
    return 'gen'


def _mix(a, b, k):
    x, y = DS.rgb(a), DS.rgb(b)
    return '#%02x%02x%02x' % tuple(int(x[i] * k + y[i] * (1 - k)) for i in range(3))


def _face(name, file, weight, style='normal'):
    b = base64.b64encode(open(os.path.join(FONTS, file), 'rb').read()).decode()
    return f'@font-face{{font-family:{name};font-weight:{weight};font-style:{style};src:url(data:font/woff2;base64,{b}) format("woff2")}}'


# mute, bg1, bg2, bg3 per look; dark looks reuse the builder's "night" text colours
LOOKS = {
    'aurora':  dict(dark=True,  mute='#a9b7e8', bg=('#1d2a6b', '#0f1438', '#080a1f')),
    'noir':    dict(dark=True,  mute='#c9a9a4', bg=('#4a1320', '#1c080e', '#090304')),
    'ledger':  dict(dark=False, mute='#6d5a4a', bg=('#fbf6ea', '#f3ead6', '#e9dcc0')),
    'emerald': dict(dark=True,  mute='#a8c9bb', bg=('#10493c', '#072a23', '#031613')),
}


def variables(look, accent):
    L = LOOKS[look]
    if look == 'gen':
        accent = OWN['accent']
    elif L['dark']:  # lift the topic colour so it reads on a dark ground
        r, g, b = (int(accent[i:i + 2], 16) for i in (1, 3, 5))
        accent = '#%02x%02x%02x' % tuple(int(c + (255 - c) * .45) for c in (r, g, b))
    if look == 'emerald':
        accent = '#e8c473'
    a, b1, b2, b3 = L['mute'], *L['bg']
    return f'--acc:{accent};--mute:{a};--b1:{b1};--b2:{b2};--b3:{b3}'


DARK = '''
.s .sa{background:rgba(255,255,255,.09)!important;color:#f6efe6}
.s .chk i{background:var(--acc);color:#14100e}
.s .arrow{border-color:#f6efe6}
.s.end h2,.s.end .lead{color:#f6efe6}.s.end h2 span{color:var(--mute)}
.s .tag b{color:#14100e}
.s .cta .pill{background:var(--acc);border-color:var(--acc);color:#14100e}
.s .art{filter:drop-shadow(0 26px 40px rgba(0,0,0,.45))}
'''


FACE = {'grotesk': ('space-grotesk-latin-700-normal', 700, 'normal'), 'serif': ('source-serif-4-latin-900-normal', 900, 'normal'),
        'archivo': ('archivo-black-latin-400-normal', 800, 'normal'), 'bebas': ('bebas-neue-latin-400-normal', 800, 'normal'),
        'playfair': ('playfair-display-latin-800-italic', 800, 'italic'), 'mono': ('jetbrains-mono-latin-800-normal', 800, 'normal')}
CLIP = {'panel': 'border-radius:44px', 'comic': 'border:5px solid #15120e;box-shadow:14px 14px 0 var(--acc)', 'circle': 'border-radius:50%',
        'arch': 'border-radius:250px 250px 24px 24px', 'hex': 'clip-path:polygon(25% 3%,75% 3%,100% 50%,75% 97%,25% 97%,0 50%)',
        'full': 'border-radius:0', 'blob': 'border-radius:58% 42% 55% 45%/48% 55% 45% 52%', 'slant': 'clip-path:polygon(0 8%,100% 0,100% 92%,0 100%)'}
WHY = {'glass': 'background:rgba(127,127,127,.14);border:1.5px solid var(--mute);border-radius:28px', 'outline': 'border:3px solid var(--acc);border-radius:12px',
       'shadow': 'background:var(--b1);border:3px solid var(--mute);box-shadow:12px 12px 0 var(--acc)', 'solid': 'background:var(--b2);border-top:10px solid var(--acc);border-radius:20px',
       'ticket': 'border:3px dashed var(--mute);border-radius:36px 8px 36px 8px'}


def generated():
    d = OWN
    buf = io.BytesIO()
    DS.background(d, 1080, 1350).convert('RGB').save(buf, 'JPEG', quality=92)
    bg = base64.b64encode(buf.getvalue()).decode()
    c = f'.s{{background:url(data:image/jpeg;base64,{bg}) center/cover!important}}'
    c += f'.s .why{{{WHY[d["card"]]};padding:20px 22px;width:590px}}.s .why p{{max-width:450px}}'
    if d['font'] in FACE:
        file, weight, style = FACE[d['font']]
        c += _face('OwnFace', file + '.woff2', weight, style)
        c += '.s .big,.s h2,.s .brand,.s.end h2,.s.cover .center p,.s.cover .center .big{font-family:OwnFace,M,sans-serif}'
    c += f'.s .drawn{{position:absolute;right:26px;bottom:120px;width:350px;height:350px;overflow:hidden;z-index:1;{CLIP[d["frame"]]}}}'
    c += '.s.flip .drawn{right:auto;left:40px}.s .drawn svg{width:100%;height:100%}'
    c += f'.s.cover .drawn{{left:250px;right:auto;bottom:auto;top:150px;width:580px;height:580px}}.s.cover .center{{top:770px}}.s.cover .center .big{{font-size:120px;margin:8px 0}}.s.cover .sub{{top:1100px;font-size:36px}}'
    if d['align'] == 'left':
        c += '.s.cover .center,.s.cover .sub{text-align:left;left:72px;right:72px}'
    return c


def css(look):
    c = ''
    if look == 'gen':
        c = generated()
    elif look == 'aurora':
        c = '''
.s::before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 88% 16%,rgba(96,140,255,.55),transparent 34%),radial-gradient(circle at 6% 82%,rgba(190,90,255,.42),transparent 36%),radial-gradient(circle at 92% 92%,rgba(40,220,200,.3),transparent 30%)}
.s .why{background:rgba(255,255,255,.08);border:1.5px solid rgba(255,255,255,.22);border-radius:28px;padding:22px 26px 22px 20px;width:600px}
.s .why p{max-width:470px}
.s .pill{border-color:rgba(255,255,255,.3)}
'''
    elif look == 'noir':
        c = _face('G', 'space-grotesk-latin-700-normal.woff2', 700) + '''
.s::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,200,120,.17),transparent 75%);clip-path:polygon(40% 0,62% 0,100% 100%,4% 100%)}
.s .big,.s h2,.s .brand,.s .tag,.s.end h2{font-family:G,sans-serif}
.s .big{text-transform:uppercase;letter-spacing:-.02em}
.s .pill{border-radius:10px}
.s .why{border-left:8px solid var(--acc);padding-left:24px}.s .why .ic{display:none}
.s.cover .center{text-align:left;left:72px;top:250px;right:72px}
.s.cover .center .big{font-size:170px;line-height:.9}
.s.cover .sub{text-align:left;left:72px;top:900px;right:520px}
'''
    elif look == 'ledger':
        c = _face('S', 'source-serif-4-latin-900-normal.woff2', 900) + _face('S', 'source-serif-4-latin-600-normal.woff2', 600) + '''
.s::before{content:"";position:absolute;left:44px;right:44px;top:110px;height:0;border-top:5px solid #2b1d14}
.s .brand,.s .big,.s h2,.s.end h2,.s.cover .center p,.s.cover .sub{font-family:S,serif}
.s .date{font-family:S,serif}
.s .pill{border-radius:0;background:#2b1d14;border-color:#2b1d14;color:#fbf6ea}
.s .why{background:#fffdf6;border:3px solid #2b1d14;box-shadow:12px 12px 0 var(--acc);padding:20px;width:590px}
.s .why p{max-width:450px}
.s .disc{position:absolute;right:30px;bottom:110px;width:430px;height:430px;border-radius:50%;background:var(--acc);opacity:.17}
.s.flip .disc{right:auto;left:30px}
.s.cover .center{top:280px}.s.cover .sub{top:860px}.s.cover .center .big{border-top:3px solid #2b1d14;border-bottom:3px solid #2b1d14;margin:30px 72px;padding:24px 0}
'''
    else:
        c = _face('C', 'playfair-display-latin-800-italic.woff2', 800, 'italic') + '''
.s::before{content:"";position:absolute;inset:30px;border:2px solid rgba(232,196,115,.55);border-radius:34px}
.s .big,.s.end h2,.s.cover .center .big{font-family:C,serif;font-style:italic;letter-spacing:-.01em;color:var(--acc)}
.s .pill{border-color:var(--acc)}
.s .disc{position:absolute;right:42px;bottom:118px;width:420px;height:420px;border-radius:50%;border:3px solid var(--acc);box-shadow:0 0 0 14px rgba(232,196,115,.1)}
.s.flip .disc{right:auto;left:42px}
.s.cover .center{top:580px}.s.cover .sub{top:1060px}
'''
    return c + (DARK if LOOKS[look]['dark'] else '')
