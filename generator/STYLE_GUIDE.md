# Dynamic story styling (per story, in stories.json)

Four looks (aurora, noir, ledger, emerald) take turns by edition date, set by the builder; leave `look` out of stories.json unless the owner asks. Look at every slide before pushing. Everything below changes with the news.

- `theme`: breach | vuln | ai | policy | privacy | gaming | cloud | money | night | default
  (palette: accent colour, background gradient). Pick by topic; use `night` for dark/ransomware/underground stories; vary across a carousel.
- `art`: 1-4 clay objects joined by `+`, first is the hero. Objects:
  robot robot2 wall controller reviews puzzle shield shield_green padlock bug cloud cloud_blue key chip mail globe doc coin flag star star_broken
  Examples: ransomware `padlock+flag+coin`, phishing `mail+key+bug`, AI `chip+robot2`, cloud `cloud_blue+key`, regulation `doc+globe`, game leak `controller+star_broken`.
- `layout`: `right` (art bottom right) or `flip` (art bottom left, text right). Alternate them between slides.
- `cover.objs`: up to 6 object names for the cover; `cover.theme`: palette for the cover.
