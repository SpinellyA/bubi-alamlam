# My Bubi Alamlam, Sumsum

An interactive poem. No backend: open `index.html`, or put this folder on any static host.

- `index.html` holds the poem's words, `style.css` the type and colours.
- `js/scenes.js` has one class per stanza. `js/stage.js` draws, `js/sound.js` makes every sound, `js/main.js` runs it.
- `tools/` draws the art (Python + Pillow). `python tools/characters.py` packs everyone: `puppy.py`, `kitten.py`, `finch.py`, `props.py`. `python tools/places.py [name]` paints the places.
  Only the pictures in `art/` are needed online; `tools/` can stay home.

The poem opens at midnight on January 1, 2027, Philippine time (`js/midnight.js`). Until then visitors see a countdown.
Add `?early` to the address to look sooner. Every push to `master` publishes the site (`.github/workflows/publish.yml`).

## Borrowed, with thanks

- Bread and ramen: Pixel Food by ghostpixxells, CC0, https://ghostpixxells.itch.io/pixelfood
- Klee One and Pixelify Sans, SIL Open Font License 1.1, via Fontsource
