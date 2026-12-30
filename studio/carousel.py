"""Premium carousels: python3 carousel.py  -> out/<name>/slide_NN.jpg"""
import base64, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'generator'))
import build
from playwright.sync_api import sync_playwright

F = os.path.join(HERE, '..', 'news', 'engine', 'fonts')
def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
def img(n): return 'data:image/jpeg;base64,' + b64(f'{HERE}/assets/{n}.jpg')

CSS = f'''@font-face{{font-family:M;src:url(data:font/woff2;base64,{b64(HERE+'/../generator/manrope.woff2')});font-weight:200 800}}
@font-face{{font-family:S;src:url(data:font/woff2;base64,{b64(F+'/source-serif-4-latin-900-normal.woff2')});font-weight:900}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1350px;overflow:hidden;font-family:M;position:relative;color:#fff}}
.a{{position:absolute}}.orb{{position:absolute;border-radius:50%;filter:blur(90px)}}
.k{{position:absolute;left:84px;top:80px;font-size:24px;font-weight:800;letter-spacing:.24em}}
.n{{position:absolute;right:84px;top:80px;font-size:24px;font-weight:700;opacity:.5}}
h1{{position:absolute;left:84px;font-size:82px;line-height:1.04;font-weight:800;letter-spacing:-.035em}}
p.s{{position:absolute;left:84px;font-size:33px;line-height:1.45;font-weight:500;opacity:.78}}
.shade{{position:absolute;left:0;bottom:0;width:1080px;height:200px;background:linear-gradient(transparent,rgba(5,7,20,.96) 75%)}}
.foot{{position:absolute;left:84px;right:84px;bottom:56px;display:flex;justify-content:space-between;font-size:23px;font-weight:700;opacity:.55}}
.glass{{position:absolute;background:linear-gradient(145deg,rgba(255,255,255,.13),rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.18);border-radius:36px;box-shadow:0 40px 80px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.25)}}
.phone{{position:absolute;width:520px;height:1130px;border-radius:74px;padding:15px;background:linear-gradient(135deg,#8d93a8,#1b1e2b 18%,#0b0d14 80%,#5b6178);box-shadow:-40px 60px 110px rgba(0,0,0,.65),0 0 0 2px #000}}
.phone img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:60px}}'''

def svg(objs): return f'<svg class="a" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">{build.defs()}{objs}</svg>'
def O(n, x, y, k): return build.OBJ[n](x, y, k)

def frame(k, i, n, body, bg, accent, foot):
    return (f'<style>{CSS} body{{background:{bg}}} .k{{color:{accent}}} em{{font-style:normal;color:{accent}}}</style>{body}'
            f'<div class="shade"></div><div class="k">{k}</div><div class="n">{i} / {n}</div><div class="foot"><span>@theabsolutecorporation</span><span>{foot}</span></div>')

def secureaware():
    bg = 'radial-gradient(120% 90% at 85% 10%,#2a3f9e 0%,#111a46 42%,#070a1a 100%)'
    orbs = '<div class="orb" style="width:520px;height:520px;left:-200px;top:800px;background:#3b5bff;opacity:.35"></div><div class="orb" style="width:380px;height:380px;right:-80px;top:380px;background:#21d4c4;opacity:.22"></div>'
    def ph(n, x, y, r, s=1): return f'<div class="phone" style="left:{x}px;top:{y}px;transform:perspective(1800px) rotateY(-13deg) rotate({r}deg) scale({s})"><img src="{img(n)}"></div>'
    def page(h, s, n, tag):
        return (orbs + f'<h1 style="top:150px;width:900px">{h}</h1><p class="s" style="top:440px;width:430px">{s}</p>'
                + ph(n, 505, 520, 4, .92) + f'<div class="glass" style="left:84px;top:920px;padding:28px 36px;font-size:30px;font-weight:800">{tag}</div>')
    slides = [
        orbs + ph('scr1', 505, 640, 7) + svg(O('shield', 230, 990, .95)) + '<h1 style="top:160px;font-size:118px">Pause.<br>Check.<br><em>Then act.</em></h1><p class="s" style="top:570px;width:420px">SecureAware helps you spot a scam before it costs you.</p>',
        page('Practise the scam <em>before</em> it&rsquo;s real.', 'Fictional scenarios. Two decisions each. See what follows from your choice.', 'scr4', 'UPI &middot; OTP &middot; KYC'),
        page('Something happened? <em>Start here.</em>', 'Clear next steps, and the official India reporting channels.', 'scr3', 'Helpline 1930'),
        page('News with a <em>paper trail.</em>', 'Updates show their source. Official advisories stay separate from reported news.', 'scr2', 'English &amp; &#2361;&#2367;&#2306;&#2342;&#2368;'),
        orbs + f'<img class="a" src="{img("icon")}" style="left:420px;top:250px;width:240px;height:240px;border-radius:56px;box-shadow:0 30px 70px rgba(0,0,0,.6)">'
        + '<h1 style="top:560px;left:0;width:1080px;text-align:center">SecureAware</h1><p class="s" style="top:690px;left:0;width:1080px;text-align:center">Free on Google Play &middot; Android</p>'
        + '<div class="glass" style="left:230px;top:820px;width:620px;padding:34px;text-align:center;font-size:36px;font-weight:800">Search &ldquo;SecureAware&rdquo;<br><span style="font-size:27px;opacity:.7;font-weight:600">Send it to someone who answers unknown calls.</span></div>'
        + '<p class="s" style="top:1140px;left:0;width:1080px;text-align:center;font-size:23px;opacity:.5">Independent app. Not affiliated with any government.</p>']
    return [frame('SECUREAWARE', i + 1, len(slides), s, bg, '#7fe7d4', 'Swipe &rarr;' if i < len(slides) - 1 else 'Free on Google Play') for i, s in enumerate(slides)]

def phishing():
    bg = 'radial-gradient(90% 70% at 80% 85%,#123a2e 0%,#0a1512 45%,#050807 100%)'
    gold = '#e9c46a'
    lines = '<svg class="a" width="1080" height="1350" style="opacity:.16">' + ''.join(f'<circle cx="900" cy="1120" r="{r}" fill="none" stroke="{gold}"/>' for r in range(120, 1200, 90)) + '</svg>'
    def serif(t, top, size=104): return f'<h1 style="top:{top}px;font-family:S;font-weight:900;font-size:{size}px;width:920px">{t}</h1>'
    def card(y, num, head, sub):
        return (f'<div class="glass" style="left:84px;top:{y}px;width:912px;height:320px"></div>'
                f'<div class="a" style="left:130px;top:{y+40}px;font-family:S;font-size:120px;color:{gold};line-height:1">{num}</div>'
                f'<div class="a" style="left:270px;top:{y+52}px;width:680px;font-size:46px;font-weight:800;line-height:1.14">{head}</div>'
                f'<div class="a" style="left:270px;top:{y+180}px;width:680px;font-size:29px;line-height:1.4;opacity:.72">{sub}</div>')
    def two(title, a, b, obj): return lines + serif(title, 150, 76) + card(360, *a) + card(712, *b) + svg(O(obj, 890, 1140, .5))
    slides = [
        lines + serif('The scam now sounds like <em>someone you know.</em>', 170, 102) + svg(O('mail', 300, 1040, 1.0) + O('robot2', 750, 1010, 1.1) + O('key', 545, 1160, .55))
        + '<p class="s" style="top:640px;width:820px">CERT-In has warned about AI-powered phishing: fake messages, voices and video. Six habits that help.</p>',
        two('Check before you <em>pay.</em>', ('1', 'Confirm money requests another way', 'Call back on a number you already have, not the one that messaged you.'),
            ('2', 'Don&rsquo;t trust a voice or face alone', 'AI can generate voice calls and deepfake video.'), 'mail'),
        two('Slow the <em>pressure.</em>', ('3', 'Treat urgency as a warning', '&ldquo;Right now&rdquo; is how you get pushed past your own judgement.'),
            ('4', 'Never share OTP, password or PIN', 'Not on a call, not in a chat, not on a link.'), 'padlock'),
        two('Protect and <em>report.</em>', ('5', 'Keep work data private', 'Nothing confidential to unverified people or AI services.'),
            ('6', 'Report anything suspicious', 'At work, tell IT security. Money lost in India? Call 1930.'), 'shield_green'),
        lines + serif('Forward this to your <em>family group.</em>', 230, 112) + svg(O('shield', 540, 820, 1.15))
        + '<p class="s" style="top:1150px;left:90px;width:900px;text-align:center;font-size:24px;z-index:3">Source: CERT-In advisory &ldquo;AI-Powered Phishing&rdquo;, as reported by The420 and others.</p>']
    return [frame('SCAM WATCH', i + 1, len(slides), s, bg, gold, 'Swipe &rarr;' if i < len(slides) - 1 else 'Save &amp; share') for i, s in enumerate(slides)]

def weekly():
    red = '#d5331f'; bg = '#f1ece2'
    css = '<style>body{color:#14120f!important} .shade{display:none}</style>'
    rule = lambda y, h=3: f'<div class="a" style="left:84px;top:{y}px;width:912px;height:{h}px;background:#14120f"></div>'
    def serif(t, top, size): return f'<h1 style="top:{top}px;font-family:S;font-weight:900;font-size:{size}px;width:920px">{t}</h1>'
    def item(y, place, head, did, todo):
        return (rule(y) + f'<div class="a" style="left:84px;top:{y+28}px;font-size:24px;font-weight:800;letter-spacing:.2em;color:{red}">{place}</div>'
                f'<div class="a" style="left:84px;top:{y+72}px;width:912px;font-family:S;font-weight:900;font-size:50px;line-height:1.1">{head}</div>'
                f'<div class="a" style="left:84px;top:{y+200}px;width:912px;font-size:29px;line-height:1.45;opacity:.75">{did}</div>'
                f'<div class="a" style="left:84px;top:{y+322}px;background:#14120f;color:#fff;font-size:28px;font-weight:700;padding:16px 26px;border-radius:12px">Do this: {todo}</div>')
    def two(a, b): return css + item(160, *a) + item(690, *b)
    big = lambda t, y: f'<div class="a" style="left:74px;top:{y}px;font-family:S;font-weight:900;font-size:215px;line-height:.98;letter-spacing:-.04em">{t}</div>'
    slides = [
        css + rule(160, 10) + big('The<br>week<br><em>in<br>breaches.</em>', 210) + rule(1130, 10) + '<div class="a" style="left:84px;top:1162px;font-size:32px;font-weight:700">India + world, and what you can do about each.</div>',
        two(('INDIA &middot; BANKING', 'Axis Bank reports a cyber incident', 'The bank says its early view is no disruption to banking or payments. Cause and data impact are not disclosed.', 'check alerts only in the official app'),
            ('INDIA &middot; BANKING', 'Bank of Maharashtra: about &#8377;92.5 crore moved', 'Reported as 1,113 transfers to 57 banks.', 'turn on transaction alerts, set low limits')),
        two(('GLOBAL &middot; NETWORKS', 'SonicWall flaw is being exploited', 'CVE-2026-152654 in SMA 1000 is on CISA&rsquo;s exploited list.', 'update to 12.4.3-04052, hide admin ports'),
            ('GLOBAL &middot; WEB', 'W3C breached through its own HTML checker', 'Hashed account passwords were copied. W3C reset every password.', 'patch self-hosted tools, rotate secrets')),
        two(('GLOBAL &middot; PHONES', 'Apple fixes an iPhone zero-day', 'Apple says it may have been used in targeted attacks.', 'update to iOS 27.3.1'),
            ('ASIA &middot; BANKING', 'Maybank took web banking offline', 'It also cut limits amid what it called cyber incidents.', 'never follow a bank link from a message')),
        css + rule(160, 10) + serif('Three habits worth <em>doing today.</em>', 230, 100) + '<div class="a" style="left:84px;top:640px;font-size:52px;font-weight:800;line-height:2">&#10003; Update today<br>&#10003; Unique passwords + 2FA<br>&#10003; Verify before you pay</div>' + rule(1090, 10) + '<div class="a" style="left:84px;top:1125px;width:912px;font-size:24px;line-height:1.5;opacity:.7">Sources: Reuters via SRN News, Deccan Herald, Outlook India, The Hacker News, SecurityWeek, CSO Online, 9to5Mac, Malay Mail, The Star. Details as of 30 Dec 2026.</div>']
    return [frame('WEEKLY DAMAGE REPORT', i + 1, len(slides), s, bg, red, 'Swipe &rarr;' if i < len(slides) - 1 else 'Save &amp; share') for i, s in enumerate(slides)]

if __name__ == '__main__':
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={'width': 1080, 'height': 1350})
        for name, pages in (('secureaware', secureaware()), ('phishing', phishing()), ('weekly', weekly())):
            os.makedirs(f'{HERE}/out/{name}', exist_ok=True)
            for i, h in enumerate(pages):
                pg.set_content('<meta charset="utf-8">' + h); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
                pg.screenshot(path=f'{HERE}/out/{name}/slide_{i+1:02d}.jpg', type='jpeg', quality=93)
    from PIL import Image
    rows = [[Image.open(f'{HERE}/out/{n}/slide_{i:02d}.jpg').resize((432, 540)) for i in range(1, 6)] for n in ('secureaware', 'phishing', 'weekly')]
    sheet = Image.new('RGB', (2160, 1620))
    for y, r in enumerate(rows):
        for x, im in enumerate(r): sheet.paste(im, (x * 432, y * 540))
    sheet.save('/tmp/now/car.jpg', quality=90)
