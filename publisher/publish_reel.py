#!/usr/bin/env python3
"""Render-then-post for security story Reels. Stdlib only.

  publish_reel.py next            print the next queued story to post (empty if nothing is due)
  publish_reel.py next-news       same for news/queue (2 a day, stale items are skipped)
  publish_reel.py post S.json V.mp4   upload V.mp4 as a Reel and write <root>/posted/<name>.json

env for post: IG_USER_ID, IG_TOKEN, GITHUB_REPOSITORY
"""
import datetime, glob, json, os, subprocess, sys, tempfile, time, shutil, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from publish import call, die, HOST, VER, TOKEN, UID, IST

MIN_GAP_HOURS = 40  # never more than one story every two days
# GitHub cron runs hours late. It is only a backup, so it waits longer than a push and cannot take the next push's turn.
if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
    MIN_GAP_HOURS = 60


def next_story():
    done = sorted(glob.glob("stories/posted/*.json"))
    now = datetime.datetime.now(IST)
    for p in done:
        t = datetime.datetime.fromisoformat(json.load(open(p))["posted_at"])
        if (now - t).total_seconds() < MIN_GAP_HOURS * 3600:
            return ""
    names = {os.path.basename(p) for p in done}
    for p in sorted(glob.glob("stories/queue/*.json")):
        if os.path.basename(p) not in names:
            return p
    return ""


NEWS_PER_DAY, NEWS_GAP_HOURS, NEWS_MAX_AGE_DAYS = 2, 5, 1


def next_news():
    done = glob.glob("news/posted/*.json")
    now = datetime.datetime.now(IST)
    times = [datetime.datetime.fromisoformat(json.load(open(p))["posted_at"]) for p in done]
    if any((now - t).total_seconds() < NEWS_GAP_HOURS * 3600 for t in times):
        return ""
    if sum(t.astimezone(IST).date() == now.date() for t in times) >= NEWS_PER_DAY:
        return ""
    names = {os.path.basename(p) for p in done}
    for p in sorted(glob.glob("news/queue/*.json")):
        name = os.path.basename(p)
        age = (now.date() - datetime.date.fromisoformat(name[:10])).days
        if name not in names and 0 <= age <= NEWS_MAX_AGE_DAYS:
            return p
    return ""


def wait_ready(cid):
    for _ in range(90):
        st = call("GET", cid, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container failed: {st}")
        time.sleep(10)
    raise RuntimeError("video not processed after 15 minutes")


def resumable(video, caption):
    """Send the bytes straight to Meta."""
    r = call("POST", f"{UID}/media", {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
                                      "share_to_feed": "true", "thumb_offset": "1500"})
    url = r.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VER + '/' if VER else ''}{r['id']}"
    data = open(video, "rb").read()
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(len(data))})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            resp.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"upload -> HTTP {e.code}: {e.read().decode()[:600]}")
    return r["id"]


def hosted(video, caption):
    """Fallback: put the file on a throwaway 'media' branch and let Instagram fetch it."""
    repo = os.environ["GITHUB_REPOSITORY"]
    origin = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
    header = subprocess.run(["git", "config", "--get", "http.https://github.com/.extraheader"],
                            capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as d:
        def git(*a):
            subprocess.run(["git", "-C", d, *a], check=True, stdout=subprocess.DEVNULL)
        git("init", "-q")
        shutil.copy(video, os.path.join(d, "reel.mp4"))
        git("config", "user.name", "byte-breach-bot")
        git("config", "user.email", "bot@users.noreply.github.com")
        if header:
            git("config", "http.https://github.com/.extraheader", header)
        git("add", "reel.mp4")
        git("commit", "-qm", "reel")
        git("push", "-qf", f"https://github.com/{repo}", "HEAD:media")
        sha = subprocess.check_output(["git", "-C", d, "rev-parse", "HEAD"], text=True).strip()
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/reel.mp4"
    return call("POST", f"{UID}/media", {"media_type": "REELS", "video_url": url, "caption": caption,
                                         "share_to_feed": "true", "thumb_offset": "1500"})["id"]


def post(story_path, video):
    if not (TOKEN and UID):
        die("IG_TOKEN and IG_USER_ID must be set")
    caption = json.load(open(story_path))["caption"]
    try:
        cid = resumable(video, caption)
        wait_ready(cid)
    except RuntimeError as e:
        print("direct upload not accepted, using hosted file:", str(e)[:300].replace(TOKEN, "***"))
        cid = hosted(video, caption)
        wait_ready(cid)
    media = call("POST", f"{UID}/media_publish", {"creation_id": cid})["id"]
    folder = os.path.join(os.path.dirname(os.path.dirname(story_path)) or "stories", "posted")
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, os.path.basename(story_path))
    info = {"media_id": media, "posted_at": datetime.datetime.now(IST).isoformat(timespec="seconds")}
    json.dump(info, open(out, "w"))
    try:
        info["permalink"] = call("GET", media, {"fields": "permalink"}).get("permalink", "")
        json.dump(info, open(out, "w"), indent=2)
    except Exception:
        pass
    print("POSTED:", info.get("permalink") or media)


if __name__ == "__main__":
    try:
        if sys.argv[1] == "next":
            print(next_story())
        elif sys.argv[1] == "next-news":
            print(next_news())
        else:
            post(sys.argv[2], sys.argv[3])
    except SystemExit:
        raise
    except Exception as e:
        die(str(e))
