"""The daily carousel layout: off-white, ink and one accent. python3 clean.py editions/D/stories.json  prints that edition's colours."""
import asyncio, base64, datetime, json, os, re, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
INK, PAPER, SOFT, DIM, CLAY = '#121216', '#F3F0E9', '#E4DFD3', '#34343C', '#CFC8B8'
# accent (fills), accent as small text on paper, text colour on the accent cover. Hand-picked: do not generate these.
PALETTES = [('#FF4B1F', '#C7330C', INK), ('#2F5BFF', '#1F45D6', '#FFFFFF'), ('#12A170', '#0B7A54', INK),
            ('#FFB100', '#8F5E00', INK), ('#E8355B', '#BE1D43', '#FFFFFF')]


def palette(path):
    day = os.path.basename(os.path.dirname(os.path.abspath(path)))[:10]
    try:
        n = datetime.date.fromisoformat(day).toordinal() - datetime.date(2026, 12, 31).toordinal()
    except ValueError:
        n = 0
    return PALETTES[n % len(PALETTES)]


def art_colours(path):
    return [INK, PAPER, SOFT, DIM, CLAY, palette(path)[0]]


def _b64(p):
    return base64.b64encode(open(os.path.join(HERE, p), 'rb').read()).decode()


def pages(d, path):
    hot, hot_text, on_hot = palette(path)
    st, n = d['stories'], len(d['stories'])
    base = os.path.dirname(os.path.abspath(path))

    def head(x):
        return f'<div class="top"><span>BYTE &amp; BREACH</span><span>{x}</span></div>'

    def art(name):
        s = open(os.path.join(base, name), encoding='utf-8').read()
        tag = '_' + re.sub(r'\W', '', name)
        s = re.sub(r'url\(#([\w-]+)\)', rf'url(#\1{tag})', re.sub(r'\bid="([\w-]+)"', rf'id="\1{tag}"', s))
        return re.sub(r'<\?xml[^>]*>', '', s).replace('<svg', '<svg preserveAspectRatio="xMidYMid slice"', 1)

    size = 560 if n <= 4 else 440 if n <= 6 else 340
    out = [f'<section class="cover">{head(d["date"])}<div class="num" style="font-size:{size}px">{n}</div><h1>{d["cover"]["headline"]}</h1>'
           f'<ul>{"".join(f"<li>{t}</li>" for t in d["cover"]["teasers"])}</ul><div class="swipe">Swipe →</div></section>']
    for i, s in enumerate(st, 1):
        out.append(f'<section>{head(f"{i} / {n}")}<div class="art">{art(s["art"])}</div><div class="tag">{s["tag"]}</div><h2>{s["title"]}</h2>'
                   f'<p class="body">{s["body"]}</p><div class="do"><b>Do this</b><span>{s["do"]}</span></div><div class="src">{s["src"].replace(", ", " · ")}</div></section>')
    e = d['end']
    out.append(f'<section class="end">{head(d["date"])}<h1>{e["headline"]} <em>{e["accent"]}</em></h1><ol>{"".join(f"<li>{c}</li>" for c in e["checks"])}</ol>'
               f'<div class="follow">Follow @theabsolutecorporation</div><div class="src">SecureAware, our free scam-safety app, is on Google Play.</div></section>')
    css = f'''@font-face{{font-family:G;src:url(data:font/woff2;base64,{_b64("../news/engine/fonts/space-grotesk-latin-700-normal.woff2")})}}
@font-face{{font-family:M;font-weight:200 800;src:url(data:font/woff2;base64,{_b64("manrope.woff2")})}}
*{{margin:0;padding:0;box-sizing:border-box}}
section{{width:1080px;height:1350px;position:relative;overflow:hidden;background:{PAPER};color:{INK};font-family:M;padding:64px 72px}}
.top{{display:flex;justify-content:space-between;font:700 24px G;letter-spacing:.14em;margin-bottom:40px}}
.art svg{{display:block;width:936px;height:560px;border-radius:36px}}
.tag{{font:700 24px G;letter-spacing:.14em;text-transform:uppercase;color:{hot_text};margin:44px 0 16px}}
h2{{font:700 68px/1.04 G;letter-spacing:-.025em;margin-bottom:26px;text-wrap:balance}}
.body{{font:500 32px/1.45 M;color:#3b3a40}}
.do{{position:absolute;left:72px;right:72px;bottom:112px;border-top:3px solid {INK};padding-top:24px;display:flex;gap:28px;align-items:baseline;font:700 30px M}}
.do b{{font:700 22px G;letter-spacing:.14em;text-transform:uppercase;color:{hot_text};white-space:nowrap}}
.src{{position:absolute;left:72px;bottom:52px;font:600 21px M;color:#6d6a63}}
.cover{{background:{hot};color:{on_hot}}}
.num{{font-family:G;line-height:.82;letter-spacing:-.06em;margin:30px 0 30px -18px}}
h1{{font:700 104px/1 G;letter-spacing:-.035em;text-wrap:balance}}
.cover ul{{position:absolute;left:72px;right:72px;bottom:130px;list-style:none;display:grid;grid-template-columns:1fr 1fr;column-gap:40px}}
.cover li{{font:700 28px M;border-top:3px solid {on_hot};padding:18px 0 14px}}
.swipe{{position:absolute;right:72px;bottom:52px;font:700 28px G}}
.end{{background:{INK};color:{PAPER}}}
.end h1{{font-size:132px;margin-top:50px}} .end em{{font-style:normal;color:{hot}}}
.end ol{{margin-top:64px;list-style:none;counter-reset:n}}
.end li{{counter-increment:n;font:700 38px M;border-top:2px solid #3a3a42;padding:26px 0;display:flex;gap:32px}}
.end li:before{{content:"0" counter(n);font-family:G;color:{hot}}}
.follow{{position:absolute;left:72px;bottom:104px;font:700 36px G;color:{hot}}}
.end .src{{color:#a9a69d}}'''
    return f'<!DOCTYPE html><meta charset="utf-8"><style>{css}</style>' + ''.join(out)


FIT = '''() => [...document.querySelectorAll("section")].flatMap((s, i) => {
  const box = q => s.querySelector(q)?.getBoundingClientRect(), bad = [];
  const hit = (a, b) => box(a) && box(b) && box(a).bottom > box(b).top - 12;
  if (hit(".body", ".do")) bad.push("body text runs into Do this; shorten title or body");
  if (hit("h1", "ul")) bad.push("cover headline runs into teasers; shorten it");
  if (hit("ol", ".follow")) bad.push("end list too long");
  return bad.map(m => `slide ${i + 1}: ${m}`);
})'''


async def _render(html, out):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        await pg.set_content(html)
        await pg.evaluate('document.fonts.ready')
        bad = await pg.evaluate(FIT)
        assert not bad, '; '.join(bad)
        for k, el in enumerate(await pg.query_selector_all('section')):
            await el.screenshot(path=f'{out}/slide_{k + 1:02d}.png')
        await b.close()


def render(path, out):
    html = pages(json.load(open(path)), path)
    open(f'{out}/carousel.html', 'w').write(html)
    asyncio.run(_render(html, out))


if __name__ == '__main__':
    print('art colours:', ', '.join(art_colours(sys.argv[1])), '(last one is the accent)')
