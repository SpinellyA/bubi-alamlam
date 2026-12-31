// Runs the show: which scene is on, her touches and keys, the way forward, and what she has read.

const SCENES = [
    ["title", TitleScene, "Title"],
    ["shoulder", ShoulderScene, "Tug on my sleeve"],
    ["meow", MeowScene, "Teach me how to meow"],
    ["kiss", KissScene, "Soft like bread"],
    ["peek", PeekScene, "Peek at me"],
    ["dream", DreamScene, "Go to dreamland"],
    ["wish", WishScene, "It will come true"],
];

const STAR_ICON = [
    "....O....",
    "...OxO...",
    "...OxO...",
    "OOOxxxOOO",
    ".OxxxxxO.",
    "..OxxxO..",
    ".OxxxxxO.",
    ".OxOOOxO.",
    ".OO...OO.",
];
const TURN_AFTER = 7;             // seconds to enjoy a finished stanza before the page turns by itself

class Poem {
    constructor() {
        this.stage = new Stage(document.getElementById("stage"));
        this.sound = new Sound();
        this.read = new Set(this.recall("read") || []);
        this.stage.poemRead = this.read.has(SCENES.length - 1);
        this.stanzas = [...document.querySelectorAll(".stanza")];
        this.next = document.getElementById("next");
        this.back = document.getElementById("back");
        this.idle = 0;
        this.rest = 0;               // seconds since a finished stanza was last touched
        this.auto = this.recall("auto") !== false;
        this.change = null;          // while the picture dissolves: { to, alreadyRead, age, swapped }
        this.makeStars();
        this.listen();
    }

    async start() {
        await this.stage.load();
        this.show(0);
        let last = performance.now();
        const frame = now => {
            this.update(Math.min(.05, (now - last) / 1000));
            last = now;
            requestAnimationFrame(frame);
        };
        requestAnimationFrame(frame);
    }

    // ---------- moving between stanzas ----------

    /** Going back shows the whole stanza at once; anywhere else, it plays from its first line. */
    go(index, alreadyRead = false) {
        if (this.change || index < 0 || index >= SCENES.length) return;
        document.body.classList.remove("hush");
        this.pointer = null;
        this.change = { to: index, alreadyRead, age: 0, swapped: false };
        this.stanzas[this.index].classList.remove("here");
    }

    goBack() { this.go(this.index - 1, this.read.has(this.index - 1)); }

    show(index, alreadyRead = false) {
        const [name, SceneClass] = SCENES[index];
        this.index = index;
        this.idle = this.rest = 0;
        this.lingering = alreadyRead;   // she came back to look, so the page stays put
        this.stage.bits = [];
        document.body.dataset.scene = name;
        const lines = [...this.stanzas[index].querySelectorAll("p")];
        lines.forEach(line => line.classList.remove("said"));
        const tell = count => lines.forEach((line, i) => line.classList.toggle("said", i < count));
        this.scene = new SceneClass(this.stage, this.sound, tell);
        this.scene.start(alreadyRead);
        this.sound.mood = this.scene.mood;
        this.stanzas[index].classList.add("here");
        this.back.disabled = index === 0;
        this.next.disabled = index === SCENES.length - 1;
        this.next.setAttribute("aria-label", index === 0 ? "Begin" : "Next stanza");
        this.next.classList.toggle("ready", false);
        this.markStars();
    }

    /** Turns the page once she has had time with a finished stanza. The last one stays. */
    turnPage(dt) {
        const waiting = this.auto && !this.lingering && !this.change && this.pointer == null
            && this.index > 0 && this.index < SCENES.length - 1 && this.scene.finished;
        this.rest = waiting ? this.rest + dt : 0;
        const turning = Math.floor(clamp(this.rest / TURN_AFTER) * 8) / 8;
        if (turning !== this.turning) this.next.style.setProperty("--turning", this.turning = turning);
        if (this.rest >= TURN_AFTER) this.go(this.index + 1);
    }

    // ---------- the six stars along the bottom ----------

    makeStars() {
        const list = document.getElementById("stars");
        const squares = key => STAR_ICON.flatMap((row, y) => [...row].map((pixel, x) => pixel === key ? `M${x} ${y}h1v1h-1z` : "")).join("");
        this.stars = SCENES.slice(1).map(([, , label], i) => {
            const item = document.createElement("li"), button = document.createElement("button");
            button.setAttribute("aria-label", `Stanza ${i + 1}: ${label}`);
            button.innerHTML = `<svg viewBox="0 0 9 9" shape-rendering="crispEdges"><path class="edge" d="${squares("O")}"/><path class="fill" d="${squares("x")}"/></svg>`;
            button.onclick = () => this.go(i + 1);
            item.append(button);
            list.append(item);
            return button;
        });
    }

    markStars() {
        this.stars.forEach((star, i) => {
            star.classList.toggle("lit", this.read.has(i + 1));
            if (i + 1 === this.index) star.setAttribute("aria-current", "step");
            else star.removeAttribute("aria-current");
        });
    }

    finish() {
        this.next.classList.add("ready");
        if (this.read.has(this.index)) return;
        this.read.add(this.index);
        this.stage.poemRead = this.read.has(SCENES.length - 1);
        this.markStars();
        this.keep("read", [...this.read]);
    }

    keep(name, value) {
        try { localStorage.setItem(`poem-${name}`, JSON.stringify(value)); } catch { /* private browsing */ }
    }

    recall(name) {
        try { return JSON.parse(localStorage.getItem(`poem-${name}`)); } catch { return null; }
    }

    // ---------- her touch, and the keyboard ----------

    listen() {
        const canvas = this.stage.canvas;
        canvas.addEventListener("pointerdown", event => {
            this.sound.wake();
            if (this.change || this.pointer != null) return;
            this.pointer = event.pointerId;
            this.rest = 0;
            canvas.setPointerCapture(event.pointerId);
            this.idle = 0;
            if (this.index === 0) this.begin();
            else this.scene.down(this.stage.where(event));
        });
        canvas.addEventListener("pointermove", event => {
            if (event.pointerId === this.pointer && !this.change) this.scene.move(this.stage.where(event));
        });
        const release = event => {
            if (event.pointerId !== this.pointer) return;
            this.pointer = null;
            this.idle = 0;
            if (!this.change) this.scene.up();
        };
        canvas.addEventListener("pointerup", release);
        canvas.addEventListener("pointercancel", release);
        canvas.addEventListener("contextmenu", event => event.preventDefault());

        this.next.onclick = () => this.index === 0 ? this.begin() : this.go(this.index + 1);
        this.back.onclick = () => this.goBack();
        const speaker = document.getElementById("sound");
        speaker.onclick = () => speaker.setAttribute("aria-pressed", this.sound.toggle());

        // after a mouse or finger press, give the keys back to the poem
        addEventListener("click", event => { if (event.detail) event.target.closest?.("button")?.blur(); });
        const turner = document.getElementById("auto");
        turner.setAttribute("aria-pressed", this.auto);
        turner.onclick = () => {
            this.auto = !this.auto;
            turner.setAttribute("aria-pressed", this.auto);
            this.keep("auto", this.auto);
        };

        addEventListener("keydown", event => {
            this.rest = 0;
            if (event.ctrlKey || event.metaKey || event.altKey) return;
            const onButton = event.target.closest?.("button");
            if (event.key === "PageDown" || event.key === "ArrowRight") return this.go(this.index + 1);
            if (event.key === "PageUp" || event.key === "ArrowLeft") return this.goBack();
            if (event.repeat || onButton && event.key !== "ArrowDown") return;
            if (![" ", "Enter", "ArrowDown", "m", "M"].includes(event.key)) return;
            event.preventDefault();
            this.sound.wake();
            this.idle = 0;
            if (this.change) return;
            if (this.index === 0) this.begin();
            else if (this.index === 6 && !this.scene.granted) this.scene.down();
            else this.scene.respond();
        });
        addEventListener("keyup", () => { if (this.index === 6 && this.pointer == null) this.scene.up(); });
        document.addEventListener("visibilitychange", () => {
            if (document.hidden) this.sound.context?.suspend();
            else this.sound.context?.resume();
        });
    }

    begin() {
        this.sound.wake();
        this.sound.sparkle([784, 988, 1175], .12);
        this.go(1);
    }

    // ---------- every frame ----------

    update(dt) {
        const { stage, scene, change } = this;
        scene.update(dt);
        stage.updateBits(dt);
        this.sound.mood = scene.mood;
        this.sound.music();
        if (this.index > 0 && scene.finished) this.finish();
        this.turnPage(dt);

        // if she only watches, the poem goes on by itself, slowly
        this.idle += this.pointer == null ? dt : 0;
        if (this.index > 0 && this.idle > 12 && !scene.finished && !change) {
            this.idle = 6;
            scene.respond();
        }

        scene.draw();
        stage.drawBits();
        this.drawHint();

        if (change) {
            const half = stage.calm.matches ? .15 : .42;
            change.age += dt;
            if (!change.swapped && change.age >= half) { change.swapped = true; this.show(change.to, change.alreadyRead); }
            stage.curtain(change.swapped ? 2 - change.age / half : change.age / half);
            if (change.age >= half * 2) this.change = null;
        }
    }

    drawHint() {
        const { scene, stage, idle } = this;
        if (this.change || this.pointer != null || scene.granted || this.index > 0 && scene.allSaid || idle < 2) return;
        const t = (idle - 2) % 2.6 / 1.9;
        if (t > 1) return;
        const at = scene.hint(stage.calm.matches ? .5 : t);
        if (at) stage.pose("hint", at.x + 4, at.y + (at.press ? 11 : 14), { alpha: Math.min(1, t * 6, (1 - t) * 6) });
    }
}

const poem = new Poem();
poem.start();
