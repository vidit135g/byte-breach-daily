#!/usr/bin/env python3
"""Publish an edition as an Instagram carousel (Instagram API, unified login / system-user token). Stdlib only.

env: IG_USER_ID, IG_TOKEN  (required unless DRY_RUN=1)
     GITHUB_REPOSITORY, GITHUB_SHA  (image URLs are raw.githubusercontent.com/<repo>/<sha>/...)
     EDITION=YYYY-MM-DD (default: today in IST), DRY_RUN=1, IG_API_VERSION (default: unversioned), IG_API_HOST (default https://graph.facebook.com)
Exit codes: 0 posted/skipped-already-posted, 2 no edition for today, 1 any failure.
"""
import os, sys, json, time, datetime, subprocess, urllib.request, urllib.parse, urllib.error

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
VER = os.environ.get("IG_API_VERSION", "").strip()
HOST = os.environ.get("IG_API_HOST", "https://graph.facebook.com").rstrip("/")  # unified-login / system-user tokens use graph.facebook.com
API = HOST + (f"/{VER}" if VER else "")
TOKEN = os.environ.get("IG_TOKEN", "")
UID = os.environ.get("IG_USER_ID", "")
DRY = os.environ.get("DRY_RUN", "") in ("1", "true", "True")


def die(msg, code=1):
    print("ERROR:", msg.replace(TOKEN, "***") if TOKEN else msg, file=sys.stderr)
    sys.exit(code)


def call(method, path, params):
    params = dict(params, access_token=TOKEN)
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""),
                                 data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {e.read().decode()[:600]}")


def wait_ready(cid, label):
    for _ in range(30):
        st = call("GET", cid, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"{label} container failed: {st}")
        time.sleep(4)
    raise RuntimeError(f"{label} container not ready after 2 minutes")


def main():
    date = os.environ.get("EDITION") or datetime.datetime.now(IST).strftime("%Y-%m-%d")
    folder = f"editions/{date}"
    if not os.path.isfile(f"{folder}/manifest.json"):
        die(f"No edition found for {date}. The daily build did not run or failed.", 2)
    if os.path.isfile(f"{folder}/posted.json"):
        print(f"{date} already posted, nothing to do.")
        return
    m = json.load(open(f"{folder}/manifest.json"))
    slides, cap = m["slides"], m["caption"]
    assert 3 <= len(slides) <= 10, "carousel needs 3-10 slides"
    assert len(cap) <= 2200 and cap.count("#") <= 30, "caption too long or too many hashtags"
    for s in slides:
        p = f"{folder}/{s}"
        assert os.path.isfile(p) and os.path.getsize(p) < 8 * 1024 * 1024, f"bad slide {p}"

    repo = os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()  # the checked-out commit holds the slides
    base = f"https://raw.githubusercontent.com/{repo}/{sha}/{folder}"
    print(f"Edition {date}: {len(slides)} slides, caption {len(cap)} chars")
    if DRY:
        for s in slides:
            print("  would upload", f"{base}/{s}")
        print("DRY RUN: nothing posted.")
        return
    if not (TOKEN and UID):
        die("IG_TOKEN and IG_USER_ID must be set")

    kids = []
    for s in slides:
        for attempt in range(3):
            try:
                r = call("POST", f"{UID}/media", {"image_url": f"{base}/{s}", "is_carousel_item": "true"})
                break
            except RuntimeError as e:
                if attempt == 2:
                    raise
                print("  retrying", s, "-", str(e)[:120])
                time.sleep(8)
        kids.append(r["id"])
    for cid, s in zip(kids, slides):
        wait_ready(cid, s)
    car = call("POST", f"{UID}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": cap})["id"]
    wait_ready(car, "carousel")
    media = call("POST", f"{UID}/media_publish", {"creation_id": car})["id"]
    link = call("GET", media, {"fields": "permalink"}).get("permalink", "")
    json.dump({"media_id": media, "permalink": link,
               "posted_at": datetime.datetime.now(IST).isoformat(timespec="seconds")},
              open(f"{folder}/posted.json", "w"), indent=2)
    print("POSTED:", link or media)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        die(str(e))
