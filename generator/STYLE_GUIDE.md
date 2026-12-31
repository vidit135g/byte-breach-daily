# Daily carousel style (owner approved, 31 Dec 2026)

Vary the drawings and characters every day (see the quality bar in ART_GUIDE.md). One clean layout (generator/clean.py): off-white pages, ink text, ONE accent colour that changes by day from a
hand-picked list. Do not restyle it, add themes, or invent colours.

## stories.json
```json
{"date": "31 Dec 2026",
 "cover": {"headline": "cyber stories to read before midnight", "teasers": ["Gemini code copied", "..."]},
 "stories": [{"tag": "AI security", "title": "Gemini model code was copied", "body": "Two or three plain sentences.",
              "do": "Lock down test systems like live ones.", "src": "Reuters, The Hacker News", "art": "art/s1.svg"}],
 "end": {"headline": "Start the new year", "accent": "safer.", "checks": ["four", "short", "habits", "here"]},
 "post": {"hook": "", "lines": ["one per story"], "closer": "", "hashtags": []}}
```
- The cover shows the story count as a huge number, so the headline continues it ("4 ... cyber stories to read today").
- `title` is a complete, ordinary sentence a reader understands on its own. Never split it into big words. Max 46 characters.
- `body` max 210 characters, `do` max 52, `tag` max 24, each teaser max 28.

## Drawings (one per story, in editions/D/art/)
- Run `python3 generator/clean.py editions/D/stories.json` first: it prints the only hex colours you may use.
- `viewBox="0 0 936 560"`, dark (#121216) full background, at least 25 shapes.
- Flat poster style, characters welcome (skin, hair and clothes use the listed colours): one large, clear subject that fills about two thirds of the frame and says what happened.
  Big shapes, lots of space, the accent used on the one thing that matters. No tiny detail, gradients, pastel skies or clutter.
- A new idea for every story; never reuse a drawing. No text, logos or real people.
