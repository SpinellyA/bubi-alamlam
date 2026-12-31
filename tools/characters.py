"""Draws the puppy, the kitten and the finch, and packs every pose into one sheet.

    python tools/characters.py <folder with the CC0 food sprites>

Writes art/sprites.png and js/atlas.js (where each pose sits on the sheet).
Without the food folder it reuses the food already on the sheet.

Each character is drawn in its own file: puppy.py, kitten.py, finch.py, props.py.
"""

import json
import sys
from pathlib import Path

from PIL import Image

import finch
import kitten
import props
import puppy

ROOT = Path(__file__).resolve().parent.parent
FOOD = {"bread": "65_loafbread", "ramen": "87_ramen"}


def food(folder):
    if folder:
        return {name: Image.open(next(Path(folder).rglob(f"{file}.png"))).convert("RGBA") for name, file in FOOD.items()}
    old = json.loads((ROOT / "js/atlas.js").read_text().split("=", 1)[1].rstrip(";\n"))
    sheet = Image.open(ROOT / "art/sprites.png").convert("RGBA")
    return {name: sheet.crop((x, y, x + w, y + h)) for name in FOOD for x, y, w, h in [old[name]]}


def main():
    pictures = {**puppy.poses(), **kitten.poses(), **finch.poses(), **props.poses(), **food(sys.argv[1] if len(sys.argv) > 1 else None)}
    width, x, y, row, atlas = 512, 0, 0, 0, {}
    ordered = sorted(pictures.items(), key=lambda item: -item[1].height)
    for name, picture in ordered:
        if x + picture.width > width:
            x, y, row = 0, y + row, 0
        atlas[name] = [x, y, picture.width, picture.height]
        x, row = x + picture.width, max(row, picture.height)
    sheet = Image.new("RGBA", (width, y + row))
    for name, picture in ordered:
        sheet.paste(picture, tuple(atlas[name][:2]))
    sheet.save(ROOT / "art/sprites.png", optimize=True)
    (ROOT / "js/atlas.js").write_text("// Made by tools/characters.py: [x, y, width, height] of each pose.\nconst ATLAS = "
                                      + json.dumps(atlas) + ";\n")
    print(sheet.size, len(atlas), "poses")


if __name__ == "__main__":
    main()
