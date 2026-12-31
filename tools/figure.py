"""Shared brushes: shapes, colours, and Figure, a picture made of outlined parts."""

import math

from pixelkit import Layer

INK = "#3A2238"
CREAM = ("#FFF9F4", "#FFEFE6", "#EBCDC4")
KNIT = ("#A9DAD5", "#5FB3B0", "#33888A")
PINK = ("#FFC9D3", "#F29DB3", "#C9688A")
BLUSH = "#F5A3B4"


def ball(layer, cx, cy, rx, ry, tones):
    """An oval lit from the upper left, in three tones."""
    light, mid, dark = tones
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            if nx * nx + ny * ny <= 1:
                away = math.hypot(nx + .28, ny + .42)      # distance from where the light lands
                layer.dot(x, y, light if away < .62 else dark if away > 1.22 else mid)


def poly(layer, points, colour):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside, j = False, len(points) - 1
            for i, (xi, yi) in enumerate(points):
                xj, yj = points[j]
                if (yi > y + .5) != (yj > y + .5) and x + .5 < (xj - xi) * (y + .5 - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                layer.dot(x, y, colour)


def grid(layer, x, y, rows, colours):
    for j, row in enumerate(rows):
        for i, key in enumerate(row):
            if key in colours:
                layer.dot(x + i, y + j, colours[key])


class Figure:
    """A picture made of parts. Each part gets its own outline before it is laid down."""

    def __init__(self, width=64, height=64):
        self.page = Layer(width, height, tiles=False)

    def part(self, draw, outline=INK):
        layer = Layer(self.page.width, self.page.height, tiles=False)
        draw(layer)
        if outline:
            layer.outline(outline)
        layer.onto(self.page)

    @property
    def image(self):
        return self.page.image
