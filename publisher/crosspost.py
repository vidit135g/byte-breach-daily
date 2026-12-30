#!/usr/bin/env python3
"""Copy posts already published on Instagram to the LinkedIn company page through Buffer. Stdlib only.

env: BUFFER_API_KEY (no key = do nothing), IG_TOKEN (to fetch reel video URLs), GITHUB_REPOSITORY
  crosspost.py          post anything new
  crosspost.py check    only show the connected LinkedIn channel and what would be posted
Markers: linkedin/sent/<kind>-<name>.json mean Buffer accepted the post; a failed item is retried on the next run.
"""
import datetime, glob, json, os, subprocess, sys, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from publish import call, IST

KEY = os.environ.get("BUFFER_API_KEY", "").strip()
# Everything posted before this was already uploaded to LinkedIn by hand.
START = datetime.datetime(2026, 12, 30, 11, 45, tzinfo=IST)
MAX_AGE_HOURS = 36  # never dump a backlog onto the page
LIMIT = 3000


def gql(query, variables=None):
    req = urllib.request.Request("https://api.buffer.com",
                                 data=json.dumps({"query": query, "variables": variables or {}}).encode(),
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                                          "User-Agent": "byte-breach-crosspost"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Buffer HTTP {e.code}: {e.read().decode()[:600]}")
    if out.get("errors"):
        raise RuntimeError(f"Buffer: {json.dumps(out['errors'])[:600]}")
    return out["data"]


def channel():
    found = []
    for org in gql("query { account { organizations { id } } }")["account"]["organizations"]:
        q = 'query { channels(input: {organizationId: %s}) { id name service type } }' % json.dumps(org["id"])
        found += [c for c in gql(q)["channels"] if c["service"] == "linkedin"]
    pages = [c for c in found if str(c.get("type", "")).lower() == "page"]
    if len(pages) != 1:  # never guess: a wrong guess could post to a personal profile
        raise RuntimeError(f"need exactly one LinkedIn company page in Buffer, found {[(c['name'], c.get('type')) for c in found]}")
    return pages[0]


def pending():
    now = datetime.datetime.now(IST)
    markers = [("carousel", os.path.basename(os.path.dirname(p)), p) for p in glob.glob("editions/*/posted.json")]
    for kind, root in (("news", "news"), ("story", "stories"), ("extra", "extra")):
        markers += [(kind, os.path.basename(p)[:-5], p) for p in glob.glob(f"{root}/posted/*.json")]
    out = []
    for kind, name, path in markers:
        info = json.load(open(path))
        t = datetime.datetime.fromisoformat(info["posted_at"])
        if t >= START and (now - t).total_seconds() < MAX_AGE_HOURS * 3600 \
                and not os.path.exists(f"linkedin/sent/{kind}-{name}.json"):
            out.append((t, kind, name, info))
    return sorted(out, key=lambda x: x[0])


def content(kind, name, info):
    if kind == "carousel":
        m = json.load(open(f"editions/{name}/manifest.json"))
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        base = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{sha}/editions/{name}"
        return m["caption"], [{"image": {"url": f"{base}/{s}"}} for s in m["slides"]]
    root = {"news": "news", "story": "stories", "extra": "extra"}[kind]
    text = json.load(open(f"{root}/queue/{name}.json"))["caption"]
    url = call("GET", info["media_id"], {"fields": "media_url"}).get("media_url")
    if not url:
        raise RuntimeError("Instagram returned no video URL for this reel")
    return text, [{"video": {"url": url}}]


def create(channel_id, text, assets):
    q = ("mutation($input: CreatePostInput!) { createPost(input: $input) { __typename "
         "... on PostActionSuccess { post { id status } } ... on MutationError { message } } }")
    inp = {"channelId": channel_id, "text": text[:LIMIT], "schedulingType": "automatic",
           "mode": "shareNow", "assets": assets}
    try:
        res = gql(q, {"input": inp})["createPost"]
    except RuntimeError as e:
        if "needsApproval" not in str(e):
            raise
        res = gql(q, {"input": dict(inp, needsApproval=False)})["createPost"]
    if "post" not in res:
        raise RuntimeError(res.get("message") or str(res))
    return res["post"]


def main():
    check = sys.argv[1:] == ["check"]
    if not KEY:
        print("BUFFER_API_KEY not set: LinkedIn copying is off.")
        return 0
    try:
        c = channel()
    except Exception as e:
        print(f"::error::{str(e)[:400]}")
        return 1
    items = pending()
    print(f"LinkedIn page: {c['name']}. Waiting: {[f'{k} {n}' for _, k, n, _ in items]}")
    if check:
        print(f"::notice::LinkedIn connection OK: {c['name']}")
        return 0
    failed = 0
    for _, kind, name, info in items:
        mark = f"linkedin/sent/{kind}-{name}.json"
        try:
            text, assets = content(kind, name, info)
            post = create(c["id"], text, assets)
            json.dump({"buffer_post_id": post["id"], "status": post.get("status")}, open(mark, "w"))
            print(f"SENT {kind} {name}")
        except Exception as e:  # no marker, so the next run tries again
            failed = 1
            print(f"::error::LinkedIn copy failed for {kind} {name}: {str(e)[:400]}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
