# SPDX-License-Identifier: MIT
"""Draw the cutest puppy, procedurally, as a 1024x1024 PNG.

Every pixel is computed here from shapes (ellipses, capsules, a heart
curve) with soft anti-aliased edges; no image assets are read.  The PNG
container is encoded by hand with zlib/struct from the standard library.
"""

import math
import os
import struct
import sys
import zlib

SIZE = 1024
MAX_BYTES = 1024 * 1024

# Palette: warm cream fur, caramel ears, rose accents, mint collar.
CREAM = (255, 243, 222)
CREAM_LIGHT = (255, 250, 238)
CARAMEL = (198, 128, 74)
CARAMEL_DARK = (160, 94, 52)
COCOA = (74, 44, 34)
NOSE = (92, 52, 48)
ROSE = (244, 143, 160)
ROSE_DEEP = (232, 105, 135)
BLUSH = (250, 170, 165)
MINT = (94, 196, 178)
GOLD = (250, 196, 84)
WHITE = (255, 255, 255)


class Canvas:
    """An RGB pixel buffer with alpha-blended shape primitives."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)

    def blend(self, x, y, colour, alpha):
        if alpha <= 0.0 or not (0 <= x < self.width and 0 <= y < self.height):
            return
        if alpha > 1.0:
            alpha = 1.0
        i = (y * self.width + x) * 3
        keep = 1.0 - alpha
        self.pixels[i] = int(colour[0] * alpha + self.pixels[i] * keep)
        self.pixels[i + 1] = int(colour[1] * alpha + self.pixels[i + 1] * keep)
        self.pixels[i + 2] = int(colour[2] * alpha + self.pixels[i + 2] * keep)

    def background(self):
        """Vertical peach-to-cream gradient with a soft central glow."""
        for y in range(self.height):
            t = y / (self.height - 1)
            base = (
                int(255 - 18 * t),
                int(224 - 34 * t),
                int(196 - 30 * t),
            )
            row = y * self.width * 3
            for x in range(self.width):
                dx = (x - 512) / 620.0
                dy = (y - 440) / 620.0
                glow = max(0.0, 1.0 - (dx * dx + dy * dy))
                lift = int(26 * glow * glow)
                i = row + x * 3
                self.pixels[i] = min(255, base[0] + lift)
                self.pixels[i + 1] = min(255, base[1] + lift)
                self.pixels[i + 2] = min(255, base[2] + lift)

    def ellipse(self, cx, cy, rx, ry, colour, alpha=1.0, angle=0.0):
        """Filled ellipse, optionally rotated, with a 2px soft edge."""
        reach = max(rx, ry) + 3
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        x0, x1 = max(0, int(cx - reach)), min(self.width - 1, int(cx + reach))
        y0, y1 = max(0, int(cy - reach)), min(self.height - 1, int(cy + reach))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx, dy = x - cx, y - cy
                u = (dx * cos_a + dy * sin_a) / rx
                v = (-dx * sin_a + dy * cos_a) / ry
                d = math.sqrt(u * u + v * v)
                edge = (1.0 - d) * min(rx, ry)
                cover = max(0.0, min(1.0, 0.5 + edge / 2.0))
                if cover:
                    self.blend(x, y, colour, alpha * cover)

    def circle(self, cx, cy, r, colour, alpha=1.0):
        self.ellipse(cx, cy, r, r, colour, alpha)

    def capsule(self, ax, ay, bx, by, radius, colour, alpha=1.0):
        """Thick rounded line segment (distance to segment <= radius)."""
        x0 = max(0, int(min(ax, bx) - radius - 3))
        x1 = min(self.width - 1, int(max(ax, bx) + radius + 3))
        y0 = max(0, int(min(ay, by) - radius - 3))
        y1 = min(self.height - 1, int(max(ay, by) + radius + 3))
        vx, vy = bx - ax, by - ay
        length_sq = vx * vx + vy * vy or 1.0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length_sq))
                dx, dy = x - (ax + t * vx), y - (ay + t * vy)
                dist = math.sqrt(dx * dx + dy * dy)
                cover = max(0.0, min(1.0, 0.5 + (radius - dist) / 2.0))
                if cover:
                    self.blend(x, y, colour, alpha * cover)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, radius, colour, alpha=1.0):
        """Elliptical arc drawn as many short capsules."""
        steps = 48
        prev = None
        for i in range(steps + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            point = (cx + rx * math.cos(ang), cy + ry * math.sin(ang))
            if prev is not None:
                self.capsule(prev[0], prev[1], point[0], point[1], radius, colour, alpha)
            prev = point

    def heart(self, cx, cy, scale, colour, alpha=1.0):
        """Heart from the implicit curve (x^2+y^2-1)^3 <= x^2 y^3."""
        reach = int(1.35 * scale) + 3
        for y in range(max(0, int(cy - reach)), min(self.height - 1, int(cy + reach)) + 1):
            for x in range(max(0, int(cx - reach)), min(self.width - 1, int(cx + reach)) + 1):
                u = (x - cx) / scale
                v = -(y - cy) / scale
                f = (u * u + v * v - 1.0) ** 3 - u * u * v ** 3
                cover = max(0.0, min(1.0, 0.5 - f * scale / 1.6))
                if cover:
                    self.blend(x, y, colour, alpha * cover)

    def sparkle(self, cx, cy, arm, colour, alpha=0.9):
        """Four-point star: two slim crossing ellipses, pointed by taper."""
        self.ellipse(cx, cy, arm, max(4.0, arm * 0.16), colour, alpha)
        self.ellipse(cx, cy, max(4.0, arm * 0.16), arm, colour, alpha)
        self.circle(cx, cy, 6, colour, alpha)


def draw_puppy(c):
    c.background()

    # Faint paw prints and hearts floating in the backdrop.
    for px, py, s, a in ((150, 180, 34, 0.16), (880, 240, 28, 0.14), (120, 760, 26, 0.12)):
        c.ellipse(px, py + s * 0.45, s * 0.95, s * 0.75, CARAMEL, a)
        for ox, oy in ((-0.95, -0.55), (-0.34, -0.95), (0.34, -0.95), (0.95, -0.55)):
            c.ellipse(px + ox * s, py + oy * s, s * 0.34, s * 0.46, CARAMEL, a)
    for hx, hy, hs, ha in ((195, 415, 34, 0.8), (838, 462, 42, 0.85), (775, 128, 30, 0.75), (252, 118, 26, 0.7)):
        c.heart(hx, hy, hs, ROSE_DEEP, ha)
    for sx, sy, sa in ((330, 150, 26), (700, 300, 20), (160, 580, 18), (885, 650, 24)):
        c.sparkle(sx, sy, sa, WHITE, 0.85)

    # Soft ground shadow the puppy sits on.
    c.ellipse(512, 905, 330, 62, (214, 150, 110), 0.45)
    c.ellipse(512, 898, 260, 46, (196, 128, 88), 0.35)

    # Tail curling out to the right, behind the body.
    c.arc(745, 800, 105, 80, -70, 150, 34, CARAMEL)
    c.circle(672, 738, 36, CREAM_LIGHT)

    # Chubby little body.
    c.ellipse(512, 800, 215, 165, CREAM)
    c.ellipse(512, 830, 140, 112, CREAM_LIGHT)

    # Floppy ears behind the head, angled outward, darker inner ear.
    c.ellipse(238, 455, 105, 215, CARAMEL, angle=0.32)
    c.ellipse(786, 455, 105, 215, CARAMEL, angle=-0.32)
    c.ellipse(258, 470, 62, 155, CARAMEL_DARK, alpha=0.55, angle=0.32)
    c.ellipse(766, 470, 62, 155, CARAMEL_DARK, alpha=0.55, angle=-0.32)

    # The big round head — the cuteness anchor, with a soft drop shadow
    # so the cream fur lifts off the pale backdrop.
    c.ellipse(520, 458, 308, 284, (206, 142, 102), alpha=0.35)
    c.ellipse(512, 445, 305, 282, CREAM)
    # Caramel patch sweeping over the puppy's left eye, one flat tone so
    # it reads as a deliberate marking rather than a translucent overlay.
    c.ellipse(658, 332, 148, 126, (228, 170, 112), angle=-0.35)
    c.ellipse(430, 285, 150, 82, CREAM_LIGHT, alpha=0.35, angle=-0.2)

    # Rosy blush cheeks.
    c.ellipse(318, 585, 62, 36, BLUSH, alpha=0.75, angle=0.15)
    c.ellipse(706, 585, 62, 36, BLUSH, alpha=0.75, angle=-0.15)

    # Huge glossy eyes with double highlights and tiny lashes.
    for ex in (392, 632):
        c.ellipse(ex, 478, 56, 68, COCOA)
        c.ellipse(ex, 492, 44, 52, (52, 30, 26))
        c.circle(ex - 18, 452, 17, WHITE)
        c.circle(ex + 16, 500, 9, WHITE, alpha=0.9)
        side = -1 if ex < 512 else 1
        for i, tilt in enumerate((-0.5, -0.15, 0.2)):
            lx = ex + side * (46 + i * 4)
            ly = 430 + i * 16
            c.capsule(lx, ly, lx + side * 26, ly - 14 + tilt * 20, 6, COCOA)
    # Gentle raised brows.
    c.arc(392, 408, 52, 30, 200, 330, 7, CARAMEL_DARK, alpha=0.8)
    c.arc(632, 408, 52, 30, 210, 340, 7, CARAMEL_DARK, alpha=0.8)

    # Muzzle, nose, smile and a small happy tongue.
    c.ellipse(512, 612, 132, 92, CREAM_LIGHT)
    c.ellipse(512, 566, 52, 38, NOSE)
    c.ellipse(494, 552, 18, 11, WHITE, alpha=0.55, angle=-0.4)
    c.capsule(512, 600, 512, 622, 6, NOSE)
    c.arc(478, 612, 36, 30, 15, 150, 7, NOSE)
    c.arc(546, 612, 36, 30, 30, 165, 7, NOSE)
    c.ellipse(512, 668, 40, 46, ROSE)
    c.ellipse(512, 656, 40, 30, ROSE_DEEP, alpha=0.35)
    c.capsule(512, 640, 512, 692, 5, ROSE_DEEP, alpha=0.7)

    # Mint collar with a golden heart tag, tucked under the chin.
    c.arc(512, 700, 178, 92, 18, 162, 30, MINT)
    c.circle(512, 792, 34, GOLD)
    c.circle(512, 792, 27, (252, 210, 110))
    c.heart(512, 790, 15, ROSE_DEEP)

    # Front paws with toe lines, planted either side of the belly.
    for px in (352, 672):
        c.ellipse(px, 918, 96, 56, CREAM)
        c.ellipse(px, 906, 78, 42, CREAM_LIGHT, alpha=0.7)
        for off in (-34, 0, 34):
            c.capsule(px + off, 892, px + off, 922, 5, CARAMEL, alpha=0.65)

    # A pink bow perched on the right ear.
    c.ellipse(742, 238, 58, 38, ROSE_DEEP, angle=0.55)
    c.ellipse(842, 238, 58, 38, ROSE_DEEP, angle=-0.55)
    c.ellipse(750, 232, 36, 22, ROSE, angle=0.55)
    c.ellipse(834, 232, 36, 22, ROSE, angle=-0.55)
    c.circle(792, 244, 24, ROSE_DEEP)
    c.circle(792, 244, 15, ROSE)

    return c


def encode_png(canvas):
    """Serialise the RGB buffer as a PNG (filter 0 rows, zlib IDAT)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def output_path():
    """$MAKEFUN_OUTPUT wins; else /output when present; else ./output."""
    env = os.environ.get("MAKEFUN_OUTPUT")
    if env:
        return env
    if os.path.isdir("/output"):
        return os.path.join("/output", "entry.png")
    return os.path.join(".", "output", "entry.png")


def verify_png(data):
    """Check the encoded bytes really are a SIZE x SIZE truecolour PNG."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("missing PNG signature")
    if data[12:16] != b"IHDR":
        raise ValueError("first chunk is not IHDR")
    width, height, depth, colour_type = struct.unpack(">IIBB", data[16:26])
    if (width, height) != (SIZE, SIZE):
        raise ValueError(f"IHDR says {width}x{height}, expected {SIZE}x{SIZE}")
    if depth != 8 or colour_type != 2:
        raise ValueError(f"expected 8-bit RGB, got depth={depth} type={colour_type}")
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("missing IEND trailer")


def main():
    canvas = draw_puppy(Canvas(SIZE, SIZE))
    if len(canvas.pixels) != SIZE * SIZE * 3:
        print("pixel buffer has the wrong length", file=sys.stderr)
        return 1
    data = encode_png(canvas)
    try:
        verify_png(data)
    except ValueError as problem:
        print(f"encoded PNG failed verification: {problem}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"entry.png would be {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    path = output_path()
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    # Read the file back so a truncated or corrupted write is caught here
    # rather than at judging time.
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print(f"read-back of {path} does not match the encoded PNG", file=sys.stderr)
        return 1
    print(f"wrote {path} ({len(data)} bytes, {SIZE}x{SIZE})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
