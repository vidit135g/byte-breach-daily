# Byte & Breach daily carousel

Daily security/tech/AI news carousel for @theabsolutecorporation.

**Flow:** Claude (scheduled task, ~07:00 IST) researches + verifies news -> writes `editions/<date>/stories.json`
-> `python3 generator/make_edition.py ...` renders JPEG slides, caption and manifest -> pushes to `main`.
GitHub Action `post.yml` (08:05 IST) publishes that day's edition to Instagram and commits `posted.json`.

**Secrets (Settings > Secrets and variables > Actions):**
- `IG_USER_ID`  Instagram professional account ID
- `IG_TOKEN`    system-user access token from the Meta app (never expires, so no refresh job is needed)

**Kill switch:** Settings > Secrets and variables > Actions > Variables > `POSTING_ENABLED` = `false` stops all posting.
Re-enable by deleting the variable or setting it to `true`.

**Manual test:** Actions > "Post daily carousel" > Run workflow (tick "dry run" to validate without posting).

Repo must stay **public**: Instagram fetches the slide images from raw.githubusercontent.com.

## Security story Reels
Claude (scheduled task, every 2 days) writes `stories/queue/<date>-<id>.json`; `story.yml` renders it and posts it as a Reel at 18:35 IST.
Delete `stories/PAUSED` to start posting; add it back to stop. See `stories/STORY_GUIDE.md`.
