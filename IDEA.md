# Idea — "Wasn't Me!"

One-frame gag: a big orange cat sits squarely on a keyboard, both front
paws still planted on the keys, staring straight at the viewer with huge
innocent eyes while the monitor behind it glows with the gibberish it just
typed. A speech bubble insists "WASN'T ME!"

## Composition (1024x1024, close-up)

- **Monitor** fills the top two-thirds: dark bezel, deep-teal screen,
  glowing green/cyan gibberish lines (`asdfjkl;`, `qwertyuiop`,
  `zxcvbnm,,,,`, `pppppppp!!!!`, `ctrl+z ctrl+z`) so the "crime" is
  legible even before you notice the cat.
- **Cat** is the hero, centered and oversized: head overlaps the screen's
  lower edge, body sits in front of the desk line. Orange fur with darker
  stripes, white muzzle/chest, pink nose, tall triangle ears — a silhouette
  that reads as "cat" at 64px.
- **Expression** carries the joke: enormous white eyes with pupils locked
  on the viewer, raised brows, tiny "o" mouth, pink blush, blue sweat
  drops and a yellow "!" for the caught-in-the-act beat.
- **Keyboard** is a wide trapezoid across the bottom with a chunky key
  grid; both front paws press highlighted keys (red/green glow under the
  pads, toe lines) — the paw-on-keys evidence contradicts the denial.
- **Speech bubble** top-right, overlapping the monitor bezel, bold black
  "WASN'T ME!" with a tail pointing at the cat's head. One short line of
  text only, so it stays a picture, not a caption.
- **Tail** curls up on the right with stripes, balancing the bubble.

## Thumbnail readability

- Three value masses: dark room/screen, bright orange cat, pale keyboard
  and bubble. Nothing important is thin or low-contrast.
- Face is ~45% of frame width; eyes are the largest white shapes after the
  bubble. Gibberish lines are thick glowing bars of text, readable as
  "typed nonsense" even when individual letters blur.
- Palette is deliberately poster-like: navy, teal, neon green, orange,
  cream — high saturation separation between cat, screen, and keys.

## Rendering

Pure Python stdlib: shapes are rasterized into an RGB buffer at 2x and
box-downsampled for anti-aliased edges, then encoded as PNG by hand
(zlib + struct). A tiny built-in 5x7 bitmap font draws the gibberish and
the speech bubble, so no font files or PIL are needed in the judge env.

## Revision note

After the first render, check: (1) eyes/muzzle read as innocent, not
scary; (2) paws visibly ON keys; (3) bubble text not clipped; (4) cat
silhouette separates from the screen. Adjust sizes/positions once based
on that look before finalizing.
