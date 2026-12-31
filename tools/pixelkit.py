"""Small tools for drawing pixel art one pixel at a time. Needs Pillow.

    from pixelkit import Layer, curve, dither, preview, save

    page = Layer(400, 100)
    hut = Layer(400, 100)
    hut.rect(40, 60, 20, 20, "#C4614F")
    hut.outline("#16283B")
    hut.onto(page)
    save(page, "hut.png")
    preview("hut.png", "look.png", background="#CDE3F3")

Run it directly to enlarge a picture for a look:

    python pixelkit.py picture.png look.png "#132840" [scale] [left right]
"""

import math
import sys

from PIL import Image

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def rgba(colour, alpha=255):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5)) + (alpha,)


def dither(x, y):
    """A threshold between 0 and 1 for this pixel: draw it where your amount is above this."""
    return (BAYER[int(y) % 4][int(x) % 4] + .5) / 16


def curve(base, *waves, width):
    """A wavy line that meets itself at both edges. Each wave: (height, whole turns, shift)."""
    return lambda x: round(base + sum(
        size * math.sin(2 * math.pi * turns * x / width + shift) for size, turns, shift in waves))


class Layer:
    """A see-through picture. Tiling ones wrap around sideways."""

    def __init__(self, width, height, tiles=True):
        self.width, self.height, self.tiles = width, height, tiles
        self.image = Image.new("RGBA", (width, height))
        self.pixels = self.image.load()

    def _spot(self, x, y):
        x, y = int(x), int(y)
        if self.tiles:
            x %= self.width
        return (x, y) if 0 <= x < self.width and 0 <= y < self.height else None

    def dot(self, x, y, colour, alpha=255):
        spot = self._spot(x, y)
        if spot:
            self.pixels[spot] = rgba(colour, alpha)

    def get(self, x, y):
        spot = self._spot(x, y)
        return self.pixels[spot] if spot else (0, 0, 0, 0)

    def rect(self, x, y, w, h, colour):
        for i in range(int(w)):
            for j in range(int(h)):
                self.dot(x + i, y + j, colour)

    def disc(self, x, y, r, colour):
        reach = int(r) + 1
        for i in range(-reach, reach + 1):
            for j in range(-reach, reach + 1):
                if i * i + j * j <= r * r:
                    self.dot(x + i, y + j, colour)

    def ground(self, line, colour, top):
        """Fills from a curve() down to the bottom, with two pixels of `top` along its edge."""
        for x in range(self.width):
            for y in range(line(x), self.height):
                self.dot(x, y, top if y < line(x) + 2 else colour)

    def glow(self, x, y, r, colour, strength=110):
        """A dithered pool of light, flattened as it would lie on the ground."""
        for i in range(-r, r + 1):
            for j in range(-r // 2, r // 2 + 1):
                d = math.hypot(i / r, j / (r / 2))
                if d < 1 and (1 - d) * 1.3 > dither(x + i, y + j):
                    self.dot(x + i, y + j, colour, strength)

    def outline(self, colour):
        """One pixel all the way round whatever has been drawn."""
        beside = ((1, 0), (-1, 0), (0, 1), (0, -1))
        edge = [(x, y) for x in range(self.width) for y in range(self.height)
                if not self.pixels[x, y][3] and any(self.get(x + i, y + j)[3] for i, j in beside)]
        for x, y in edge:
            self.dot(x, y, colour)

    def onto(self, page):
        page.image.alpha_composite(self.image)


def save(layer, path):
    """A palette PNG, which is a fraction of the size."""
    layer.image.quantize(255, method=Image.Quantize.FASTOCTREE).save(path, optimize=True)


def preview(path, out, background="#CDE3F3", scale=2, left=0, right=None):
    """The picture on a plain background, enlarged, to look at."""
    art = Image.open(path).convert("RGBA")
    look = Image.new("RGBA", art.size, rgba(background))
    look.alpha_composite(art)
    look = look.crop((left, 0, right or art.width, art.height))
    look.resize((look.width * scale, look.height * scale), Image.Resampling.NEAREST).save(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    given = sys.argv[3:]
    preview(sys.argv[1], sys.argv[2],
            given[0] if given else "#CDE3F3",
            int(given[1]) if len(given) > 1 else 2,
            int(given[2]) if len(given) > 2 else 0,
            int(given[3]) if len(given) > 3 else None)
