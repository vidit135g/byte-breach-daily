# Drawings: new ones for every post

The engines give each post its own theme by themselves (design.py: colours, pattern, type, card shape, picture frame, voice,
music). Your job is the drawings. Nothing may be reused; the validator rejects a repeat.

## Quality bar (owner, 31 Dec 2026): vary the posts, never at the cost of colour and type
The approved reference is the 31 Dec redesign: clean, bold, flat, with a few colours that belong together.
- VARY from post to post: the palette (chosen by the engine), the scene, viewpoint, composition and the CHARACTERS.
  Cartoon people and creatures are welcome and wanted: give them distinct faces, hair, clothes and poses, keep a small
  cast growing over time (bring one back now and then in a new situation) and add new ones.
- Keep it clean: large clear shapes, one focal point, breathing space. No muddy or clashing colours, pastel skies, tiny
  props or clutter. Do not invent colours or fonts.
- For reels, write the story JSON first, then run `python3 design.py news <file>` (or `stories <file>`) and draw ONLY with
  those colours plus #121216, #F3F0E9, #34343C and #CFC8B8. For the carousel follow generator/STYLE_GUIDE.md.

## What to draw
Scenes that tell THIS story: the place, the thing attacked, the trick, the people (invented cartoon figures, never a likeness of
a real person), the fix. A viewer should get the idea without the words. No logos, brand marks, mascots or lettering.

## Make each post look different from the last
Open the previous two posts' art folders first. Keep the flat style; change the idea, subject and composition.

## File rules
- SVG with `viewBox="0 0 900 900"`, one scene per file, its own full background, at least 25 shapes (60+ looks much better).
- Shapes, paths and gradients only: no text, images, scripts, filters, `<style>` or outside links.
- Colours as hex (`#1a2b3c`) with `opacity` attributes. Never `hsl()`, `var()` or other CSS colour functions: they render black.
- Keep the subject near the middle: frames may be circles, arches or hexagons and crop the corners.
- No violence, gore, weapons pointed at people, or how-to detail.

## Where they go
- News: `news/art/<story-id>/*.svg`. Hook scene gets `"art_file": "../art/<story-id>/hook.svg"`; add `{"type": "illustration",
  "file": "../art/<story-id>/x.svg", "title": "...", "note": "..."}` scenes; the closer may take `art_file` too. At least 3.
- Stories: `stories/art/<story-id>/*.svg`, used by `{"type": "art", "file": "../art/<story-id>/x.svg", "title": "..."}`. At least 3.
  Use them in place of repeated `character` scenes.
- Carousel: `editions/<date>/art/*.svg`; `cover.art_file: "art/cover.svg"` and every story's `"art": "art/s1.svg"`.

Render the stills and look at every frame. Redraw anything that is unclear, cramped or looks like an earlier post.
