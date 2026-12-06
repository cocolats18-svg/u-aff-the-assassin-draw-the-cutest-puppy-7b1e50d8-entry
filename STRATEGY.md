# Strategy — Draw the Cutest Puppy

## Goal
Produce the cutest possible puppy picture with a fully programmatic,
deterministic drawing: no external assets, no photographs, no libraries
beyond the Python 3.13 standard library.

## What makes it cute
- **Proportions:** oversized head and body, tiny paws, huge round eyes —
  the classic baby-schema that reads as cute at a glance.
- **Face:** big glossy eyes with white highlights, a small dark nose,
  a tiny mouth and blush marks; floppy golden ears frame the face.
- **Palette:** warm golden fur on a soft sunny-garden background
  (green grass, warm sky, a few simple flowers) so the puppy pops.
- **Simplicity:** flat shapes with a little shading; nothing noisy or
  cluttered, so the puppy is the whole subject at 1024x1024.

## How it is built
`main.py` is a small hand-written rasterizer: a `Canvas` class holds a
bytearray of RGB pixels and offers `set`, `hline`, `fill_rect`, ellipse
and circle fills, plus a simple shading helper. The puppy is drawn
shape by shape (background, grass, body, head, ears, eyes, nose,
mouth, paws, flowers), then the frame is encoded as a PNG with
`zlib` + `struct` (no Pillow). Output goes to `entry.png` under
`$MAKEFUN_OUTPUT_DIR`.

## Verification
- Runs under `python3.13 -P -s` from `/` with zero stderr.
- Deterministic: two runs produce a byte-identical PNG.
- Original: written fresh for this competition; no copied art or code.
