"""Daily news explainer Reel: rotating premium looks (premium.html); older looks stay available by name. One story is one JSON file.

  python3 news.py story.json --check
  python3 news.py story.json --stills out.jpg
  python3 news.py story.json --out video.mp4
"""
import base64, html, io, json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request, wave

HERE = os.path.dirname(os.path.abspath(__file__))
STORY_ENGINE = os.path.join(HERE, '..', '..', 'stories', 'engine')
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import design as DS

FPS, W, H, SR = 30, 1080, 1920, 24000
THEMES = ('green', 'tan', 'char', 'white', 'gold')
NEED = {'hook': ['headline', 'punch'], 'date': ['day', 'month'], 'cutouts': [], 'counter': ['value', 'label'],
        'dots': ['value', 'label'], 'map': ['marks'], 'network': ['word'], 'closer': ['line'], 'illustration': ['file']}
NEW_RULES_FROM = '2026-12-31'  # posts dated from here on must bring their own drawings
PREMIUM = ('gen', 'aurora', 'noir', 'ledger', 'emerald')  # 'gen' is a fresh theme per story (design.py); the rest only by name
LOOKS = PREMIUM + ('collage', 'terminal', 'frontpage', 'poster')  # the last four only when a story asks
VOICE = {'aurora': ('af_heart', 'en-us'), 'noir': ('bm_george', 'en-gb'), 'ledger': ('bf_emma', 'en-gb'), 'emerald': ('am_michael', 'en-us')}
# who opens a noir story; each story gets a different face
CAST = ('attacker', 'agent', 'caller', 'cbi', 'engineer')
# clay graphics, picked from words in the story
ART = (('mail', 'phish email mail message sms'), ('coin', 'bank rupee crore money fraud pay crypto coin fund'),
       ('padlock', 'ransomware encrypt password credential lock'), ('bug', 'flaw vulnerability bug zero-day exploit malware'),
       ('chip', 'chip semiconductor gpu processor hardware iphone phone device'), ('robot2', 'ai model agent gemini openai anthropic chatbot'),
       ('cloud_blue', 'cloud server outage aws azure'), ('key', 'key token secret login account access'),
       ('doc', 'data leak breach record document'), ('wall', 'firewall vpn network router gateway'),
       ('globe', 'global web internet browser government country'), ('flag', 'attacker hacker gang theft stolen'), ('shield', 'patch security protect'))
# music per look: tempo, pitch ratio
SOUND = {'collage': (92, 1.0), 'terminal': (112, 0.89), 'frontpage': (80, 1.19), 'poster': (124, 1.335),
         'aurora': (100, 1.12), 'noir': (84, 0.79), 'ledger': (108, 1.0), 'emerald': (76, 0.94)}


def pick_look(path, st):
    """Every story gets its own generated theme unless it names an older look."""
    return st.get('look') or 'gen'


def art_names(st):
    out = []
    for b in st.get('beats', []):
        sc = b.get('scene', {})
        out += [sc[k] for k in ('art_file', 'file') if k in sc and str(sc[k]).endswith('.svg')]
    return out


def art(st, one=False):
    """SVG of clay objects that match the story, on a 640x640 canvas."""
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'generator'))
    import build as B
    text = ' ' + ' '.join([st['title']] + [b['say'] for b in st['beats']]).lower()
    scores = sorted(((sum(len(re.findall(r'\b' + w, text)) for w in words.split()), -i, name)
                     for i, (name, words) in enumerate(ART)), reverse=True)
    picks = [n for hits, _, n in scores if hits][:3]
    for spare in ('shield', 'globe', 'key'):
        if len(picks) < 3 and spare not in picks:
            picks.append(spare)
    slots = ((320, 330, 1.25), (515, 500, .6), (125, 505, .55))
    if one:
        return B.defs() + B.OBJ[picks[0]](320, 340, 1.35)
    return B.defs() + ''.join(B.OBJ[n](x, y, k) for n, (x, y, k) in zip(picks, slots))


STATES = 'an ap ar as br ch ct dn dd dl ga gj hr hp jk jh ka kl ld mp mh mn ml mz nl or py pb rj sk tn tg tr up ut wb'.split()


def validate(st, path=''):
    err = [f'missing "{k}"' for k in ('id', 'title', 'caption', 'sources', 'beats') if not st.get(k)]
    if len(st.get('sources', [])) < 2:
        err.append('need at least 2 sources')
    if len(st.get('caption', '')) > 2200 or st.get('caption', '').count('#') > 30:
        err.append('caption too long or too many hashtags')
    beats = st.get('beats', [])
    if st.get('look') and st['look'] not in LOOKS:
        err.append(f'look must be one of {LOOKS}')
    words = sum(len(b.get('say', '').split()) for b in beats)
    if not 90 <= words <= 190:
        err.append(f'narration is {words} words; keep 90-190')
    for i, b in enumerate(beats):
        sc = b.get('scene', {})
        t = sc.get('type')
        if t not in NEED or not b.get('say'):
            err.append(f'beat {i}: needs "say" and a known scene type')
            continue
        err += [f'beat {i}: {t} needs "{k}"' for k in NEED[t] if k not in sc]
        if sc.get('theme', 'char') not in THEMES:
            err.append(f'beat {i}: theme must be one of {THEMES}')
        err += [f'beat {i}: unknown state code {m.get("state")}' for m in sc.get('marks', []) if m.get('state') not in STATES]
        if len(sc.get('tags', [])) > 3 or len(sc.get('photos', [])) > 2:
            err.append(f'beat {i}: at most 3 tags and 2 photos')
    if beats and (beats[0]['scene'].get('type') != 'hook' or beats[-1]['scene'].get('type') != 'closer'):
        err.append('first scene must be "hook" and last "closer"')
    if path and os.path.basename(path)[:10] >= NEW_RULES_FROM:
        if st.get('look'):
            err.append('leave "look" out: each story gets its own theme')
        if not beats or not beats[0].get('scene', {}).get('art_file'):
            err.append('the hook needs "art_file": a new drawing made for this story')
        err += DS.check_art(path, art_names(st), 3)
    return err


# ---------- openly licensed photos from Wikimedia Commons ----------
def commons(name):
    """Return (data URL, credit) for a freely licensed Commons file, or (None, None)."""
    ua = {'User-Agent': 'ByteBreachDaily/1.0 (https://github.com/vidit135g/byte-breach-daily)'}
    try:
        q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': 'File:' + name, 'prop': 'imageinfo',
                                    'iiprop': 'url|extmetadata', 'iiurlwidth': 1600})
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=ua), timeout=40))
        info = next(iter(r['query']['pages'].values()))['imageinfo'][0]
        meta = info['extmetadata']
        lic = meta.get('LicenseShortName', {}).get('value', '')
        if not re.match(r'(?i)(cc0|cc[ -]by|public domain|pd|godl)', lic) or re.search(r'(?i)\b(nc|nd)\b', lic):
            print(f'  photo "{name}" skipped: licence {lic!r}')
            return None, None
        data = urllib.request.urlopen(urllib.request.Request(info.get('thumburl') or info['url'], headers=ua), timeout=60).read()
        im = Image.open(io.BytesIO(data)).convert('RGB')
        im.thumbnail((1600, 1600))
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=88)
        author = html.unescape(re.sub(r'<[^>]+>', '', meta.get('Artist', {}).get('value', ''))).strip()[:40] or 'Wikimedia Commons'
        return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), html.escape(f'Photo: {author}, {lic}')
    except Exception as e:
        print(f'  photo "{name}" not available: {str(e)[:120]}')
        return None, None


def character(sc):
    """Still frame of one of our own story-reel characters, for the lower half of the opener."""
    sys.path.insert(0, STORY_ENGINE)
    import engine as E
    wall, desk = E.room(sc.get('room', 'office'))
    im = wall.copy()
    E.character(im, desk, sc.get('who', 'analyst'), sc.get('mood', 'grin'), sc.get('pose', 'folded'))
    buf = io.BytesIO()
    im.convert('RGB').crop((0, 380, 1080, 1212)).save(buf, 'JPEG', quality=90)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


# ---------- audio ----------
def narrate(beats, look='collage'):
    models = os.environ.get('TTS_DIR', '/home/claude/tts')
    path = os.path.join(models, 'kokoro-v1.0.onnx')
    if not os.path.exists(path):
        return None
    from kokoro_onnx import Kokoro
    k = Kokoro(path, os.path.join(models, 'voices-v1.0.bin'))
    voice, lang = VOICE.get(look, ('am_michael', 'en-us'))
    return [np.asarray(k.create(b['say'], voice=voice, speed=1.06, lang=lang)[0], np.float32) for b in beats]


def music(total, look='collage'):
    """Original ambient pulse, generated here so there is nothing to license."""
    n = int(total * SR)
    t = np.arange(n) / SR
    bpm, pitch = SOUND[look]
    beat = 60 / bpm
    chords = [(110.0, 130.81, 164.81), (87.31, 130.81, 174.61), (98.0, 146.83, 196.0), (82.41, 123.47, 164.81)]
    chords = [tuple(f * pitch for f in c) for c in chords]
    out = np.zeros(n, np.float32)
    bar = beat * 4
    for i in range(int(total / bar) + 1):
        a, b = int(i * bar * SR), min(n, int((i + 1) * bar * SR))
        if a >= n:
            break
        x = t[a:b] - i * bar
        env = np.minimum(1, x / 0.7) * np.minimum(1, (bar - x) / 0.5).clip(0, 1)
        for f in chords[i % 4]:
            out[a:b] += (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.003 * x)) * env * 0.035
    step = beat / 2
    for i in range(int(total / step)):
        a = int(i * step * SR)
        m = min(n - a, int(0.3 * SR))
        x = np.arange(m) / SR
        if i % 4 == 0:  # soft kick
            out[a:a + m] += (np.sin(2 * np.pi * (48 * x + 30 * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * 14) * 0.22).astype(np.float32)
        note = chords[(i // 8) % 4][i % 3] * 4
        out[a:a + m] += (np.sin(2 * np.pi * note * x) * np.exp(-x * 16) * 0.035).astype(np.float32)
    fade = np.minimum(1, np.minimum(t / 0.8, (total - t) / 1.5)).clip(0, 1)
    return (out * fade).astype(np.float32)


def mixdown(audio, starts, total, look='collage'):
    voice = np.zeros(int(total * SR), np.float32)
    rs = np.random.RandomState(5)
    n = int(0.26 * SR)
    swish = (np.convolve(rs.normal(0, 1, n), np.ones(12) / 12, 'same') * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.12).astype(np.float32)
    for a, s in zip(audio, starts):
        i = int((s + 0.12) * SR)
        voice[i:i + len(a)] += a[:len(voice) - i]
    for s in starts[1:]:
        i = max(0, int((s - 0.05) * SR))
        voice[i:i + n] += swish[:len(voice) - i]
    speaking = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(SR // 5) / (SR // 5), 'same')
    return np.clip(voice + music(total, look) * (1 - 0.55 * np.clip(speaking * 3, 0, 1)), -1, 1)


def timeline(st, audio):
    scenes, t = [], 0.0
    for i, b in enumerate(st['beats']):
        secs = len(audio[i]) / SR if audio else len(b['say'].split()) / 2.7
        dur = secs + 0.4
        if b['scene']['type'] == 'closer':
            dur = max(dur + 1.6, 4.8)
        words = b.get('show', b['say']).split()
        total = sum(len(w) + 2 for w in words)
        u, timed = 0.12, []
        for w in words:
            timed.append([w, round(u, 3)])
            u += secs * (len(w) + 2) / total
        scenes.append({'scene': json.loads(json.dumps(b['scene'])), 'start': t, 'dur': dur, 'words': timed})
        t += dur
    return scenes, t


def prepare(scenes, look='collage', st=None, path=''):
    graphic = art(st) if look in PREMIUM else None
    single = art(st, one=True) if look == 'emerald' else None
    for s in scenes:
        sc, credits = s['scene'], []
        for key, out in (('art_file', 'custom'), ('file', 'custom')):
            if str(sc.get(key, '')).endswith('.svg'):
                sc[out] = re.sub(r'<\?xml[^>]*>', '', open(DS.art_path(path, sc[key]), encoding='utf-8').read())
        if sc['type'] == 'hook':
            want = sc.get('character') or {}
            if look == 'collage':
                sc['character'] = character(want)
            elif look == 'noir':  # a different face from story to story
                who = CAST[sum(map(ord, os.path.basename(path))) % len(CAST)]
                sc['character'] = character({'who': who, 'mood': want.get('mood', 'focus'), 'pose': 'folded', 'room': 'lair' if who == 'attacker' else 'slate'})
            else:
                sc['character'] = None
            if sc.get('photo'):
                sc['photo_url'], c = commons(sc['photo'])
                credits.append(c)
        if look in PREMIUM:
            sc['art'], sc['art_one'] = graphic, single
        for p in sc.get('photos', []):
            if p.get('file'):
                p['url'], c = commons(p['file'])
                credits.append(c)
        s['credit'] = ' | '.join(c for c in credits if c)


def grain():
    p = os.path.join(HERE, 'grain.png')
    if not os.path.exists(p):
        rs = np.random.RandomState(2)
        Image.fromarray(np.clip(rs.normal(128, 34, (512, 512)), 0, 255).astype(np.uint8)).save(p)


def main():
    path, mode = sys.argv[1], sys.argv[2]
    st = json.load(open(path))
    err = validate(st, path)
    if err:
        print('INVALID:\n  ' + '\n  '.join(err))
        sys.exit(1)
    if mode == '--check':
        print('ok')
        return
    look = pick_look(path, st)
    design = None
    if look == 'gen':
        design = DS.spec('news', path, st)
        n = design['n']
        VOICE['gen'] = (('af_heart', 'en-us'), ('bm_george', 'en-gb'), ('am_michael', 'en-us'), ('bf_emma', 'en-gb'), ('af_bella', 'en-us'),
                        ('am_adam', 'en-us'), ('bf_isabella', 'en-gb'))[n % 7]
        SOUND['gen'] = (72 + (n * 17) % 60, 2 ** (((n * 5) % 12 - 6) / 12))
        buf = io.BytesIO()
        DS.background(design).convert('RGB').save(buf, 'JPEG', quality=92)
        design['bg_url'] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
        print('theme:', {k: design[k] for k in ('pattern', 'font', 'card', 'frame', 'accent', 'light')})
    audio = narrate(st['beats'], look)
    if mode == '--out' and audio is None:
        sys.exit('TTS model not found; set TTS_DIR')
    scenes, total = timeline(st, audio)
    prepare(scenes, look, st, path)
    grain()
    india = open(os.path.join(HERE, 'india.svg')).read()
    india = india[india.index('<path'):india.rindex('</svg>')]
    print(f'{len(scenes)} scenes, {total:.1f}s, look: {look}')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--allow-file-access-from-files', '--font-render-hinting=none'])
        pg = br.new_page(viewport={'width': W, 'height': H})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto('file://' + os.path.join(HERE, 'premium.html' if look in PREMIUM else 'news.html' if look == 'collage' else 'looks.html'))
        pg.evaluate('s => { window.INDIA = s }', india)
        pg.evaluate('s => window.setup(s)', {'scenes': scenes, 'look': look, 'design': design})
        if errors:
            sys.exit('page error: ' + errors[0])

        def shot(t, q=90):
            pg.evaluate('t => window.render(t)', t)
            return pg.screenshot(type='jpeg', quality=q)

        if mode == '--stills':
            tiles = [np.array(Image.open(io.BytesIO(shot(s['start'] + s['dur'] * 0.88))).resize((360, 640))) for s in scenes]
            while len(tiles) % 4:
                tiles.append(np.zeros((640, 360, 3), np.uint8))
            Image.fromarray(np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)])).save(sys.argv[3], quality=88)
            return
        wav = tempfile.mktemp(suffix='.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mixdown(audio, [s['start'] for s in scenes], total, look) * 32767).astype(np.int16).tobytes())
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-i', wav,
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '8M', '-bufsize', '16M',
                               '-g', '60', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                               '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', sys.argv[3]],
                              stdin=subprocess.PIPE)
        for f in range(int(total * FPS)):
            ff.stdin.write(shot(f / FPS))
        ff.stdin.close()
        if ff.wait():
            sys.exit('ffmpeg failed')
        os.remove(wav)
        print('wrote', sys.argv[3])


if __name__ == '__main__':
    main()
