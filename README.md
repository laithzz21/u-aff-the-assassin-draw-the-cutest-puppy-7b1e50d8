# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/laithzz21/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/laithzz21/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A single original puppy portrait, drawn entirely by code: a cream puppy
with a caramel eye patch and long floppy ears sits facing the viewer, huge
glossy eyes with double highlights and tiny lashes, rosy blush cheeks, a
small pink tongue under a gentle smile, a mint collar with a golden heart
tag, a pink bow on one ear, and a curled tail. The warm peach backdrop
carries faint paw prints, floating hearts and sparkles.

## How it works

`main.py` uses only the Python standard library and reads no image assets.
It builds an RGB pixel buffer and paints it with small shape primitives —
anti-aliased ellipses (optionally rotated, for the ears and bow), thick
capsule line segments (lashes, toe lines), elliptical arcs (brows, smile,
collar, tail) and an implicit-curve heart — alpha-blended in painter's
order over a peach gradient with a soft central glow. The finished
1024x1024 buffer is encoded as a PNG by hand with `zlib`/`struct`, then
verified (signature, IHDR dimensions, 8-bit RGB, IEND trailer, 1 MiB cap)
and read back after writing to catch a truncated write. Output is
deterministic: repeated runs produce byte-identical files.

The image is written to `$MAKEFUN_OUTPUT` when that variable is set, else
to `/output/entry.png` when `/output` exists, else `./output/entry.png`.
The program never writes beside itself, so it works with the repo mounted
read-only. The `entry.png` in this repo is the program's own output.

## Run

```sh
python3 main.py
```
