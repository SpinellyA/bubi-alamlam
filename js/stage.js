// The stage: a small canvas where one pixel is one art pixel, enlarged by a whole number.
// Everything is placed in "place" coordinates (560 x 366) and the camera finds (320, 150).

const PLACE = { width: 560, height: 366, x: 320, y: 150 };
const PLACE_NAMES = ["hill-night", "hill-dawn", "window-rain", "window-sun", "playroom", "kitchen", "table",
    "sunset", "bedroom-night", "bedroom-dawn", "quilt", "quilt-made", "dream"];

const clamp = (value, low = 0, high = 1) => Math.max(low, Math.min(high, value));
const ease = t => 1 - (1 - clamp(t)) ** 3;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
/** One step from value towards goal. Unlike easing, it really arrives. */
const toward = (value, goal, step) => value + clamp(goal - value, -step, step);

/** The order in which a 4 x 4 tile fills up, pixel by pixel. Every dither here uses it. */
const DITHER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

class Stage {
    constructor(canvas) {
        this.canvas = canvas;
        this.pen = canvas.getContext("2d");
        this.pictures = {};
        this.bits = [];
        this.calm = matchMedia("(prefers-reduced-motion: reduce)");
        this.curtains = this.makeCurtains();
        this.film = document.createElement("canvas").getContext("2d");   // where dissolve() paints first
        this.glows = new Map();
        this.fit();
        addEventListener("resize", () => this.fit());
    }

    load() {
        const names = ["sprites", ...PLACE_NAMES];
        return Promise.all(names.map(name => new Promise((done, failed) => {
            const picture = new Image();
            picture.onload = done;
            let tries = 0;
            picture.onerror = () => {               // a weak signal should not cost her the poem
                if (++tries > 4) failed(new Error(`Could not load art/${name}.png`));
                else setTimeout(() => { picture.src = `art/${name}.png?again=${tries}`; }, 600 * tries);
            };
            picture.src = `art/${name}.png`;
            this.pictures[name] = picture;
        })));
    }

    /** Picks a whole-number zoom and points the camera, for this screen. */
    fit() {
        const w = innerWidth, h = innerHeight, wide = w >= h;
        const zoom = wide ? Math.min(Math.floor(w / 300), Math.floor(h / 180)) : Math.floor(w / 120);
        this.zoom = Math.max(2, zoom, Math.ceil(w / PLACE.width), Math.ceil(h / PLACE.height));
        this.width = this.canvas.width = Math.ceil(w / this.zoom);
        this.height = this.canvas.height = Math.ceil(h / this.zoom);
        this.canvas.style.width = `${this.width * this.zoom}px`;
        this.canvas.style.height = `${this.height * this.zoom}px`;
        this.pen.imageSmoothingEnabled = false;
        this.film.canvas.width = this.width;
        this.film.canvas.height = this.height;
        this.film.imageSmoothingEnabled = false;

        const across = wide ? .68 : .5, down = wide ? .56 : .33;
        this.left = Math.round(clamp(PLACE.x - this.width * across, 0, PLACE.width - this.width));
        // on a short phone, look lower so the longest stanza still fits under the picture
        const roomForWords = wide ? 0 : Math.min(86, 213 - (h - 282) / this.zoom);
        this.top = Math.round(clamp(Math.max(PLACE.y - this.height * down, roomForWords), 0, PLACE.height - this.height));
        document.documentElement.style.setProperty("--text-top", `${(213 - this.top) * this.zoom}px`);
    }

    /** From a point on the screen to a point in the place. */
    where(event) {
        return { x: event.clientX / this.zoom + this.left, y: event.clientY / this.zoom + this.top };
    }

    place(name, alpha = 1) {
        if (alpha <= 0) return;
        this.pen.globalAlpha = Math.min(1, alpha);
        this.pen.drawImage(this.pictures[name], -this.left, -this.top);
        this.pen.globalAlpha = 1;
    }

    /** Only the rows of a place from `from` up to `to`, moved down by dy. */
    placeRows(name, from, to = PLACE.height, dy = 0) {
        this.pen.drawImage(this.pictures[name], 0, from, PLACE.width, to - from,
            -this.left, from + dy - this.top, PLACE.width, to - from);
    }

    /** Draws a pose standing at (x, foot): x is its middle, foot its lowest row. */
    pose(name, x, foot, { flip = false, alpha = 1, lean = 0 } = {}) {
        if (alpha <= 0) return;
        const [sx, sy, w, h] = ATLAS[name], pen = this.pen;
        pen.save();
        pen.globalAlpha = Math.min(1, alpha);
        pen.translate(Math.round(x - w / 2) - this.left, Math.round(foot) - h - this.top);
        if (flip) { pen.translate(w, 0); pen.scale(-1, 1); }
        if (!lean) pen.drawImage(this.pictures.sprites, sx, sy, w, h, 0, 0, w, h);
        else for (let row = 0; row < h; row++) {     // tipping over: each row slides a little further than the one below
            pen.drawImage(this.pictures.sprites, sx, sy + row, w, 1, Math.round(lean * (1 - row / h)), row, w, 1);
        }
        pen.restore();
    }

    /** The dithered shadow under something standing at (x, foot). It falls to the lower right. */
    shadow(x, foot, width = 34) {
        const middle = Math.round(x) + 4, ground = Math.round(foot), half = width / 2;
        for (let row = -3; row <= 2; row++) {
            const reach = Math.round(half * Math.sqrt(1 - ((row + .5) / 3) ** 2));
            for (let across = -reach; across < reach; across++) {
                const rim = Math.abs(row) > 1 || Math.abs(across) > reach - 4;       // soft edge, solid middle
                if (!rim || (middle + across + ground + row) % 2 === 0) this.dot(middle + across, ground + row, "#3A2238", 1, 1, .24);
            }
        }
    }

    dot(x, y, colour, w = 1, h = 1, alpha = 1) {
        this.pen.globalAlpha = clamp(alpha);
        this.pen.fillStyle = colour;
        this.pen.fillRect(Math.round(x) - this.left, Math.round(y) - this.top, w, h);
        this.pen.globalAlpha = 1;
    }

    /** A soft light in four flat steps. The steps melt into each other pixel by pixel, so it stays pixel art. */
    glow(x, y, radius, alpha, colour = "255, 217, 160") {
        const r = Math.round(radius), key = `${r} ${colour}`;
        if (!this.glows.has(key)) this.glows.set(key, this.makeGlow(r, colour));
        this.pen.globalAlpha = clamp(alpha);
        this.pen.drawImage(this.glows.get(key), Math.round(x) - r - this.left, Math.round(y) - r - this.top);
        this.pen.globalAlpha = 1;
    }

    /** Painted once for each size and colour, then kept: it is far too many dots for every frame. */
    makeGlow(r, colour) {
        const picture = document.createElement("canvas"), pen = picture.getContext("2d");
        picture.width = picture.height = r * 2;
        for (let y = 0; y < r * 2; y++) for (let x = 0; x < r * 2; x++) {
            const light = (1 - Math.hypot(x + .5 - r, y + .5 - r) / r) * 4;
            if (light <= 0) continue;
            const order = (DITHER[y % 4 * 4 + x % 4] + .5) / 16;
            const step = Math.floor(light) + (light % 1 > .3 + order * .7 ? 1 : 0);
            pen.fillStyle = `rgba(${colour}, ${step / 4})`;
            if (step) pen.fillRect(x, y, 1, 1);
        }
        return picture;
    }

    // ---------- little things that fly, fall and fade ----------

    toss(pose, x, y, { vx = 0, vy = -14, pull = 0, life = 1.2, sway = 0 } = {}) {
        if (this.bits.length < 90) this.bits.push({ pose, x, y, vx, vy, pull, life, sway, age: 0 });
    }

    /** A ring of them flying outwards, starting `distance` from the middle. */
    burst(pose, x, y, count, speed, distance = 6) {
        for (let i = 0; i < count; i++) {
            const angle = i / count * Math.PI * 2;
            const across = Math.cos(angle), down = Math.sin(angle);
            this.toss(pose, x + across * distance, y + down * distance, { vx: across * speed, vy: down * speed, life: .7 });
        }
    }

    updateBits(dt) {
        for (const bit of this.bits) {
            bit.age += dt;
            bit.vy += bit.pull * dt;
            bit.x += (bit.vx + Math.sin(bit.age * 4) * bit.sway) * dt;
            bit.y += bit.vy * dt;
        }
        this.bits = this.bits.filter(bit => bit.age < bit.life);
    }

    drawBits() {
        for (const bit of this.bits) this.pose(bit.pose, bit.x, bit.y, { alpha: (1 - bit.age / bit.life) * 2.5 });
    }

    // ---------- the change of scene: the picture dissolves pixel by pixel ----------

    makeCurtains() {
        return Array.from({ length: 17 }, (_, level) => {
            const tile = document.createElement("canvas");
            tile.width = tile.height = 4;
            const pen = tile.getContext("2d");
            pen.fillStyle = "#f9c6d0";
            DITHER.forEach((order, i) => { if (order < level) pen.fillRect(i % 4, i >> 2, 1, 1); });
            return this.pen.createPattern(tile, "repeat");
        });
    }

    curtain(amount) {
        if (amount <= 0) return;
        this.pen.fillStyle = this.curtains[Math.round(clamp(amount) * 16)];
        this.pen.fillRect(0, 0, this.width, this.height);
    }

    /** Shows whatever `paint` draws through the same dither: 0 none of its pixels, 1 all of them. */
    dissolve(amount, paint) {
        if (amount <= 0) return;
        if (amount >= 1) { paint(); return; }
        const page = this.pen, film = this.film;
        film.clearRect(0, 0, this.width, this.height);
        this.pen = film;                        // everything `paint` draws lands on the film instead
        paint();
        this.pen = page;
        film.globalCompositeOperation = "destination-in";    // keep only the pixels the dither covers
        film.fillStyle = this.curtains[Math.round(amount * 16)];
        film.fillRect(0, 0, this.width, this.height);
        film.globalCompositeOperation = "source-over";
        page.drawImage(film.canvas, 0, 0);
    }
}
