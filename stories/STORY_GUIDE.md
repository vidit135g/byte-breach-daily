# Security story Reels: how to write one

One story = one JSON file in `stories/queue/YYYY-MM-DD-<id>.json`. Copy the structure of the Colonial Pipeline file.
The engine draws everything; you only write the story. Do not change the engine or the look.

## Look
Flat hand-inked cartoon. Characters stay still: never add face movement, lip sync or gestures.
Five looks take turns by queue order, set by the engine: gold (spotlight, framed panel), blueprint (grid, full frame),
paper (cream comic page), sunset (city skyline, round portrait), mint (rings, arched window). Each has its own background,
type, colours, picture frame, title layout and cast colouring. Leave `theme` and `tone` choices to the engine
(`theme` is only for when the owner asks). Vary `who`, `room`, `pose` and scene types from the last two stories.

## Story rules
- Plain English only. No Hindi or Hinglish.
- A real, well documented security incident not listed in LEDGER.md.
- At least 2 reliable independent sources (court or regulator filings, official statements, major outlets).
  Every number, date and name in narration or on screen must be in them. If sources differ, use the cautious figure or say "about".
- No invented quotes or thoughts. No jokes about victims. Do not name private individuals or junior staff as culprits.
- How it was breached only at headline level: no commands, tools usage or steps someone could follow.
- 120-200 words, 11-14 beats. Structure: hook, stakes, the weak point, the attacker, the moment, the damage,
  the aftermath, the one-line lesson ("The fix? ..."), then "Follow for more security disasters." with an outro scene.

## Format
Top level: id, title, tone (purple|slate|blue|red), caption (hook, 2 lines of facts, lesson, "Follow @theabsolutecorporation",
about 8 hashtags), sources (URLs), beats: [{ "say": sentence, "scenes": [scene] }].

## Scenes
- title {icon, lines[2]}           - icon {icon, label, tone}
- character {room, who, mood, pose, screen, sign, rain}
  room: lair office slate | who: see art_body.KIND (hacker attacker contractor analyst agent caller guest manager engineer tech foreman dev chief ceo courier cop)
  mood: smug focus startle smirk smile grin cackle shock | pose: rest folded up point | screen: none skull code lock warning
- card {title, lines[<=6], highlight, button}
- checklist {title, items[<=4]{text, ok}}
- counter {value (integer), prefix, suffix, label, pills[], rain}
- bars {title, items[<=4]{label, value, display}}
- stamp {title, word}              - calendar {month, day, year, note}
- alarm {text}                     - outro {}
icons: lock key server pump vault mail phone shield globe usb | rain: none money cards coins
Use a character scene at least twice and never the same scene type twice in a row. Keep on-screen text short.

## Check before pushing
    python3 stories/engine/engine.py <file> --check
    python3 stories/engine/engine.py <file> --stills /tmp/stills.jpg   # then look at the image
