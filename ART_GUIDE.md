# Drawings: new ones for every post

The engines give each post its own theme by themselves (design.py: colours, pattern, type, card shape, picture frame, voice,
music). Your job is the drawings. Nothing may be reused; the validator rejects a repeat.

## What to draw
Scenes that tell THIS story: the place, the thing attacked, the trick, the people (invented cartoon figures, never a likeness of
a real person), the fix. A viewer should get the idea without the words. No logos, brand marks, mascots or lettering.

## Make each post look different from the last
Open the previous two posts' art folders first, then pick another drawing style and viewpoint. Ideas: isometric room, paper
cut-out layers, neon line art, flat geometric poster, night city, cross-section diagram as a landscape, board game, comic
close-up, desk seen from above, underwater or space metaphor. Invent new characters: change face shape, body, hair, clothes.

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
