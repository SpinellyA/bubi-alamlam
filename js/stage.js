// The stage: a small canvas where one pixel is one art pixel, enlarged by a whole number.
// Everything is placed in "place" coordinates (560 x 366) and the camera finds (320, 150).

const PLACE = { width: 560, height: 366, x: 320, y: 150 };
const PLACE_NAMES = ["hill-night", "hill-dawn", "window-rain", "window-sun", "playroom", "kitchen", "table",
    "sunset", "bedroom-night", "bedroom-dawn", "quilt", "dream"];

const clamp = (value, low = 0, high = 1) => Math.max(low, Math.min(high, value));
const ease = t => 1 - (1 - clamp(t)) ** 3;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;

class Stage {
    constructor(canvas) {
        this.canvas = canvas;
        this.pen = canvas.getContext("2d");
        this.pictures = {};
        this.bits = [];
        this.calm = matchMedia("(prefers-reduced-motion: reduce)");
        this.curtains = this.makeCurtains();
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

    place(name, alpha = 1, dx = 0, dy = 0) {
        if (alpha <= 0) return;
        this.pen.globalAlpha = Math.min(1, alpha);
        this.pen.drawImage(this.pictures[name], Math.round(dx) - this.left, Math.round(dy) - this.top);
        this.pen.globalAlpha = 1;
    }

    /** Draws a pose standing at (x, foot): x is its middle, foot its lowest row. */
    pose(name, x, foot, { flip = false, alpha = 1, squash = 1, lean = 0 } = {}) {
        if (alpha <= 0) return;
        const [sx, sy, w, h] = ATLAS[name], tall = Math.round(h * squash), pen = this.pen;
        pen.save();
        pen.globalAlpha = Math.min(1, alpha);
        pen.translate(Math.round(x - w / 2) - this.left, Math.round(foot - tall) - this.top);
        if (flip) { pen.translate(w, 0); pen.scale(-1, 1); }
        if (!lean) pen.drawImage(this.pictures.sprites, sx, sy, w, h, 0, 0, w, tall);
        else for (let row = 0; row < h; row++) {     // tipping over: each row slides a little further than the one below
            pen.drawImage(this.pictures.sprites, sx, sy + row, w, 1, Math.round(lean * (1 - row / h)), row, w, 1);
        }
        pen.restore();
    }

    dot(x, y, colour, w = 1, h = 1, alpha = 1) {
        this.pen.globalAlpha = clamp(alpha);
        this.pen.fillStyle = colour;
        this.pen.fillRect(Math.round(x) - this.left, Math.round(y) - this.top, w, h);
        this.pen.globalAlpha = 1;
    }

    /** A soft light built from flat rings, so it stays pixel art. */
    glow(x, y, radius, alpha, colour = "255, 217, 160") {
        const pen = this.pen;
        for (let ring = 4; ring > 0; ring--) {
            const r = Math.round(radius * ring / 4);
            pen.fillStyle = `rgba(${colour}, ${clamp(alpha) / 4})`;
            for (let row = -r; row <= r; row++) {
                const half = Math.round(Math.sqrt(r * r - row * row));
                pen.fillRect(Math.round(x) - half - this.left, Math.round(y) + row - this.top, half * 2, 1);
            }
        }
    }

    // ---------- little things that fly, fall and fade ----------

    toss(pose, x, y, { vx = 0, vy = -14, pull = 0, life = 1.2, sway = 0 } = {}) {
        if (this.bits.length < 90) this.bits.push({ pose, x, y, vx, vy, pull, life, sway, age: 0 });
    }

    burst(pose, x, y, count, speed = 30) {
        for (let i = 0; i < count; i++) {
            const angle = i / count * Math.PI * 2;
            this.toss(pose, x, y, { vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, life: .7 });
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
        const grid = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
        return Array.from({ length: 17 }, (_, level) => {
            const tile = document.createElement("canvas");
            tile.width = tile.height = 4;
            const pen = tile.getContext("2d");
            pen.fillStyle = "#f9c6d0";
            grid.forEach((order, i) => { if (order < level) pen.fillRect(i % 4, i >> 2, 1, 1); });
            return this.pen.createPattern(tile, "repeat");
        });
    }

    curtain(amount) {
        if (amount <= 0) return;
        this.pen.fillStyle = this.curtains[Math.round(clamp(amount) * 16)];
        this.pen.fillRect(0, 0, this.width, this.height);
    }
}
