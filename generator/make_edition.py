#!/usr/bin/env python3
"""Turn editions/<date>/stories.json into slide JPEGs + caption.txt + manifest.json.
Usage: python3 generator/make_edition.py editions/2026-12-22/stories.json
"""
import json, sys, os, re, html, glob, shutil, subprocess, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = "@theabsolutecorporation"
REQ_STORY = ["tag", "pill", "head", "big", "body", "why", "src", "art"]
import importlib.util
_sp = importlib.util.spec_from_file_location("bb_build", os.path.join(HERE, "build.py")); _b = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_b)
ARTS = set(_b.ART) | set(_b.OBJ)
THEMES = set(_b.THEMES)


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


SRC = ''


def validate(d):
    st = d.get("stories", [])
    assert 3 <= len(st) <= 8, f"need 3-8 stories, got {len(st)}"
    for i, s in enumerate(st, 1):
        miss = [k for k in REQ_STORY if k not in s]
        assert not miss, f"story {i} missing {miss}"
        parts = s["art"].split("+") if isinstance(s["art"], str) else s["art"]
        assert str(s["art"]).endswith(".svg") or 1 <= len(parts) <= 4 and all(a in ARTS for a in parts), f"story {i}: unknown art {s['art']!r}; use 1-4 of {sorted(ARTS)} joined by +"
        assert s.get("theme", "default") in THEMES, f"story {i}: unknown theme {s.get('theme')!r}; use one of {sorted(THEMES)}"
        assert s.get("layout", "right") in ("right", "flip"), f"story {i}: layout must be right or flip"
        assert s["src"].count(",") >= 1, f"story {i}: needs 2+ sources in 'src' (comma separated)"
    if os.path.basename(os.path.dirname(SRC))[:10] >= "2026-12-31":
        names = [x for x in [d.get("cover", {}).get("art_file")] + [s["art"] for s in st] if str(x).endswith(".svg")]
        assert d.get("cover", {}).get("art_file"), "cover.art_file required: a new drawing for this carousel"
        assert not d.get("look"), "leave look out: each carousel gets its own theme"
        err = _b.looks.DS.check_art(SRC, names, 1 + len(st))
        assert not err, "; ".join(err)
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
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), path, tmp], check=True)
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
    json.dump({"slides": names, "caption": cap, "stories": [plain(s["head"]) for s in d["stories"]]},
              open(f"{out}/manifest.json", "w"), indent=2, ensure_ascii=False)
    print(f"edition ready: {len(names)} slides, caption {len(cap)} chars")


if __name__ == "__main__":
    main(sys.argv[1])
