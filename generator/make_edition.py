#!/usr/bin/env python3
"""Turn editions/<date>/stories.json into slide JPEGs + caption.txt + manifest.json.
Usage: python3 generator/make_edition.py editions/2026-12-22/stories.json
"""
import json, sys, os, re, html, glob, shutil, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = "@theabsolutecorporation"
REQ_STORY = ["tag", "title", "body", "do", "src", "art"]
LIMITS = {"tag": 24, "title": 46, "body": 210, "do": 52}
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clean, design


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


SRC = ''


def validate(d):
    st = d.get("stories", [])
    assert 3 <= len(st) <= 8, f"need 3-8 stories, got {len(st)}"
    for i, s in enumerate(st, 1):
        miss = [k for k in REQ_STORY if k not in s]
        assert not miss, f"story {i} missing {miss}"
        long = [f"{k} over {m} characters" for k, m in LIMITS.items() if len(plain(s[k])) > m]
        assert not long, f"story {i}: {long}"
        assert str(s["art"]).endswith(".svg"), f"story {i}: art must be a new SVG file"
        assert s["src"].count(",") >= 1, f"story {i}: needs 2+ sources in 'src' (comma separated)"
    names = [s["art"] for s in st]
    err = design.check_art(SRC, names, len(st))
    assert not err, "; ".join(err)
    ok = {c.lower() for c in clean.art_colours(SRC)}
    for name in names:
        svg = open(design.art_path(SRC, name), encoding="utf-8").read()
        assert 'viewBox="0 0 936 560"' in svg, f"{name}: viewBox must be 0 0 936 560"
        off = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", svg)} - ok
        assert not off, f"{name}: off-palette colours {sorted(off)}; use only {sorted(ok)}"
    c, e = d.get("cover", {}), d.get("end", {})
    assert c.get("headline") and len(c.get("teasers", [])) == len(st), "cover.headline and one cover.teasers entry per story required"
    assert all(len(plain(t)) <= 28 for t in c["teasers"]), "cover.teasers: 28 characters at most"
    assert e.get("headline") and e.get("accent") and len(e.get("checks", [])) == 4, "end.headline, end.accent and 4 end.checks required"
    p = d.get("post", {})
    assert p.get("hook") and p.get("closer") and p.get("hashtags"), "post.hook/closer/hashtags required"
    assert len(p.get("lines", [])) == len(st), "post.lines must match number of stories"
    assert len(p["hashtags"]) <= 30, "max 30 hashtags"


def caption(d):
    p = d["post"]
    srcs = []
    for s in d["stories"]:
        for x in s["src"].split(","):
            x = x.strip()
            if x and x not in srcs:
                srcs.append(x)
    lines = "\n".join(f"{i:02d} {l}" for i, l in enumerate(p["lines"], 1))
    tags = " ".join("#" + h.lstrip("#") for h in p["hashtags"])
    cap = (f"{p['hook']}\n\n{lines}\n\n{p['closer']}\n\n"
           f"Follow {HANDLE} for daily security & AI news. No fluff, just the signal.\n\n"
           f"\U0001F4F1 Also try our SecureAware app (free on Google Play): sourced security news and scam-safety guides.\n\n"
           f"Sources: {', '.join(srcs)}\n\n{tags}")
    assert len(cap) <= 2200, f"caption is {len(cap)} chars (max 2200)"
    return cap


def main(path):
    d = json.load(open(path))
    global SRC
    SRC = os.path.abspath(path)
    validate(d)
    out = os.path.dirname(os.path.abspath(path))
    with tempfile.TemporaryDirectory() as tmp:
        clean.render(path, tmp)
        pngs = sorted(glob.glob(f"{tmp}/slide_*.png"))
        assert len(pngs) == len(d["stories"]) + 2, "unexpected slide count"
        for old in glob.glob(f"{out}/slide_*.jpg"):
            os.remove(old)
        names = []
        for k, p in enumerate(pngs, 1):
            im = Image.open(p).convert("RGB")
            assert im.size == (1080, 1350), im.size
            name = f"slide_{k:02d}.jpg"
            im.save(f"{out}/{name}", "JPEG", quality=92, subsampling=0)
            assert os.path.getsize(f"{out}/{name}") < 8 * 1024 * 1024
            names.append(name)
        shutil.copy(f"{tmp}/carousel.html", f"{out}/carousel.html")
    cap = caption(d)
    open(f"{out}/caption.txt", "w").write(cap)
    json.dump({"slides": names, "caption": cap, "stories": [plain(s["title"]) for s in d["stories"]]},
              open(f"{out}/manifest.json", "w"), indent=2, ensure_ascii=False)
    print(f"edition ready: {len(names)} slides, caption {len(cap)} chars")


if __name__ == "__main__":
    main(sys.argv[1])
