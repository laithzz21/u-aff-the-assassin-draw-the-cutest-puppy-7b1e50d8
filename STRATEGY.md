# Strategy: Draw the Cutest Puppy

## Aim
The image is judged on cuteness at first glance, then craft,
originality, and theme fit, in that order. So the whole design
serves one instant reaction: an oversized, round puppy face
filling the frame, readable even as a small thumbnail.

## Composition and colour
- A cream puppy head sits large and centred, with floppy ears
  framing the face and a caramel patch over one eye to give
  the character a memorable, asymmetric identity.
- Huge glossy eyes are the focal point; small highlights make
  them look wet and alive rather than flat.
- Pink blush, a small pink tongue, a mint collar with a heart
  tag, and a pink bow add the classic "cute" signals without
  cluttering the silhouette.
- The warm peach background keeps contrast soft: it separates
  the cream fur while staying in the same gentle palette.

## Procedural drawing
Everything is drawn by `main.py` using only the Python standard
library — no image assets, no external packages. Shapes are
built from layered ellipses, circles, and polygons, painted
back to front (background, ears, head, patch, features,
accessories), with simple shading and highlights added as
translucent overlays. The PNG is encoded directly in code.

## Meeting the gate
- Output is exactly 1024x1024 pixels, as required.
- The finished `entry.png` is about 127 KB, well under the
  1 MiB limit, because flat shapes compress efficiently.
- Drawing uses fixed geometry with no randomness, time, or
  environment input, so repeated runs produce byte-identical
  output and exit cleanly.
