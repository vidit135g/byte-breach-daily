# Daily news Reels: how to write one story

Two Reels a day. The writer runs at 12:44 and 20:44 IST; its push makes GitHub render and post at once (`.github/workflows/news.yml`).
GitHub's own cron there is only a late backup. The writer only adds story files. It never calls Instagram, and never touches workflows, secrets or `publisher/`.

## File
`news/queue/YYYY-MM-DD-<slot>-<short-id>.json`: date is today (IST); slot 1 = lunchtime, 2 = evening.
Copy the shape of `news/queue/2026-12-23-2-chip-era.json`.
Fields: `id`, `title`, `caption`, `sources` (2+ URLs you opened), `beats`.

## Choosing
- Breaking or biggest news of the last 24 hours: security, tech, AI, or major India tech/science.
- Never repeat a story already in `news/queue/`, `news/posted/` or `news/LEDGER.md`. No two Reels a day on one topic.
- Skip: unconfirmed rumour, party politics and elections, communal or religious matters, deaths, violence,
  suicide, crimes against people, anything naming a private individual, stock or investment advice.

## Facts
- Open the primary source (government release, vendor advisory, company statement) and one more.
- Every number, name and date must appear in a source you opened. News write-ups can be wrong; the primary wins.
- Say "claims" or "reported" for anything not confirmed by the party concerned.
- No how-to detail for attacks.

## Script
- 90-190 words, 8-12 beats, English. First beat `hook`, last `closer`.
- `say` is what is spoken (numbers in words). `show` is optional caption text with digits.
- Short headline (under 40 characters) and punch line (under 40).

## Scenes (`scene.type`)
- `hook`: headline, punch, optional photo
- `date`: day, month
- `cutouts`: tags [{small?, text, style?: paper|dark|yellow}] (max 3, short), optional photos [{file, label}] (max 2)
- `counter`: value, decimals, prefix, suffix, kicker, label
- `dots`: value (whole number up to 800), label
- `map`: title, marks [{state, label}] (state codes as in `news.py`)
- `network`: word (one short word)
- `closer`: line, tag
Themes: green, tan, char, white, gold. Vary scene types and themes from one Reel to the next.

## Photos
`photo` / `file` is the exact file name on Wikimedia Commons, without "File:". Open its Commons page first.
Objects, places and buildings only, licence CC0, CC BY, CC BY-SA or public domain. No people, logos or screenshots.
Leave it out when unsure: a drawing is used instead.

## Caption
2-4 short paragraphs, a "Source:" line naming the publishers, "Follow @theabsolutecorporation", 5-10 hashtags.
When a `map` scene is used add: "Map: svg-maps.com, CC BY 4.0."

## Looks
Four premium looks take turns by queue order: `aurora`, `noir`, `ledger`, `emerald`. Each has its own colours, type, layout,
narrator voice and music. Leave `look` out of the story; set it only when the owner asks. The graphics are picked from words in the
title and narration, so name the thing plainly (bank, phishing, flaw, cloud, AI model, chip). In `noir` the opening face changes per story.
The older looks (`collage`, `terminal`, `frontpage`, `poster`) run only if a story names one. Do not add a `character` unless the owner asks.
Keep tag texts short (under 20 characters). Check the stills in whichever look the story gets.

## Before pushing
1. `python3 news/engine/news.py <file> --check`
2. `python3 news/engine/news.py <file> --stills /tmp/s.jpg`, look at it, fix overlap or clipped text.
   (needs `pip install --break-system-packages -r news/requirements.txt`; photos may not load locally)
3. Add one line to `news/LEDGER.md`, commit with a message that ends with " [post-now]" (this publishes it), push to main.
