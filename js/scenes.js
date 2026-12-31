// One class per stanza. A scene shows its first line, then each touch answers it and brings the next.
//
//   lines      how many lines of the poem it holds
//   said       how many of them are showing
//   ready      true once the scene can take another answer
//   respond()  she touched it: answers now, or as soon as the scene is ready
//   answer()   her touch counted: move the story on (or, when all is said, just play)

class Scene {
    constructor(stage, sound, tell) {
        this.stage = stage;
        this.sound = sound;
        this.tell = tell;            // tell(n): show the poem up to line n
        this.time = 0;
        this.since = 0;              // seconds since the last answer
        this.said = 1;
        this.finished = false;       // the closing gesture has happened
    }

    get wait() { return 1; }
    get ready() { return this.since > this.wait; }
    get allSaid() { return this.said >= this.lines; }

    start(alreadyRead) {
        this.time = this.since = 0;
        this.finished = !!alreadyRead;
        this.said = alreadyRead ? this.lines : 1;
        this.tell(this.said);
        this.begin();
    }

    begin() { }
    down() { }
    move() { }
    up() { }
    tick() { }

    update(dt) {
        this.time += dt;
        this.since += dt;
        this.tick(dt);
        if (this.queued && this.ready) this.respond();
    }

    /** Her touch, answered now, or kept until the last line has had its moment. */
    respond() {
        this.queued = !this.ready && !this.allSaid;
        if (!this.queued) this.answer();
    }

    /** Says the next line if there is one. Returns the number now showing. */
    sayNext() {
        this.since = 0;
        if (!this.allSaid) this.tell(++this.said);
        return this.said;
    }

    /** Every pose that blinks has a twin with only the eyes closed. */
    blink(pose, offset = 0) {
        return (this.time + offset) % 3.7 < .13 ? `${pose}_blink` : pose;
    }

    /** Every pose that wags has a twin with only the tail moved. */
    wag(pose) {
        return !this.stage.calm.matches && Math.sin(this.time * 9) > 0 ? `${pose}_wag` : pose;
    }

    /** The ghost paw that shows what to do. Each scene says where it goes at time t (0 to 1). */
    hint() { return null; }
}

// ---------- before the poem: one puppy, one star ----------

class TitleScene extends Scene {
    lines = 1;
    mood = "night";

    draw() {
        const { stage, time } = this;
        stage.place("hill-night");
        drawWishStar(stage, time, 0);
        stage.shadow(320, 199);
        stage.pose(time % 5 < 2 ? this.wag("puppy_back") : "puppy_back", 320, 199);
    }

    hint(t) { return { x: STAR.x, y: STAR.y, press: t > .3 && t < .6 }; }
}

const STAR = { x: 320, y: 96 };

function drawWishStar(stage, time, held) {
    const beat = stage.calm.matches ? 0 : Math.sin(time * 2);
    stage.glow(STAR.x, STAR.y, 15 + beat * 2 + held * 34, .4 + held * .5);
    stage.pose("star", STAR.x, STAR.y + 6);
    if (!stage.calm.matches && time % 2.4 < .3) stage.pose("spark", STAR.x + 9, STAR.y - 5);
}

// ---------- the finch becomes a kitten, inside a cloud (stanzas 2 and 6) ----------

const CHANGE = { grown: .12, full: .24, gone: .52 };     // seconds: the cloud covers the finch, has room for a kitten, is gone

/** The cloud is solid and hides them both, so neither is drawn until it breaks up. Everything stands on one x. */
function drawChange(stage, age, x, foot, kitten) {
    stage.shadow(x, foot, age < CHANGE.grown ? 14 : 34);
    if (age < CHANGE.grown) stage.pose("puff_big_1", x, foot);
    else if (age < CHANGE.full) stage.pose("puff_big_2", x, foot);
    else {
        stage.pose(kitten, x, foot);
        if (age < CHANGE.gone) stage.pose("puff_big_3", x, foot);
    }
}

// ---------- 1. "Tug on my sleeve" ----------

const SLEEVE = { light: "#A9DAD5", mid: "#5FB3B0", dark: "#33888A", edge: "#1F6468", ink: "#3A2238" };
// the glass he looks out of, as [x, y, width, height]: rain falls here and not over the bars or the curtains
const PANES = [[271, 35, 46, 48], [323, 35, 46, 48], [269, 88, 48, 73], [323, 88, 48, 73], [263, 95, 54, 45], [323, 95, 54, 45]];

class ShoulderScene extends Scene {
    lines = 4;
    mood = "day";

    begin() {
        this.pull = { x: 0, y: 0 };
        this.held = null;
        this.sun = this.finished ? 1 : 0;
        this.fly = this.finished ? 1 : 0;       // 0 beside his sleeve, 1 on his shoulder
        this.settled = this.finished;
        this.tugged = 0;
    }

    down(at) { this.held = at; }

    move(at) {
        if (!this.held) return;
        const dx = (at.x - this.held.x) * .55, dy = (at.y - this.held.y) * .55, far = Math.hypot(dx, dy);
        const limit = far > 15 ? 15 / far : 1;
        const before = Math.hypot(this.pull.x, this.pull.y);
        // not far down: the finch stands on the seat, and would slide off its edge
        this.pull = { x: clamp(dx * limit, -15, 4), y: clamp(dy * limit, -6, 3) };
        const now = Math.hypot(this.pull.x, this.pull.y);
        if (Math.floor(now / 4) > Math.floor(before / 4)) this.sound.knit(now / 15);
    }

    up() {
        if (!this.held) return;
        this.held = null;
        this.respond();
    }

    answer() {
        this.tugged = 1;
        this.sound.chirp();
        if (this.settled) {
            this.stage.toss("note", 342, 146, { sway: 14 });
            return;
        }
        if (this.allSaid) return;
        if (this.sayNext() === 4) {             // she could fly away. She lands on his shoulder.
            this.settled = true;
            this.sound.sparkle([523, 659, 784, 1047]);
        }
    }

    tick(dt) {
        this.tugged = Math.max(0, this.tugged - dt * 1.6);
        if (!this.held) {
            // with no drag (a tap, or the keyboard) the finch does the tugging herself
            const tugs = this.stage.calm.matches ? 3.14 : 9;         // one slow tug, or three quick ones
            const own = this.tugged > 0 && !this.settled ? Math.abs(Math.sin(this.tugged * tugs)) * 9 : 0;
            this.pull.x += (-own - this.pull.x) * Math.min(1, dt * 14);
            this.pull.y += (own * .3 - this.pull.y) * Math.min(1, dt * 14);
        }
        this.sun += (clamp((this.said - 1) / 3) - this.sun) * Math.min(1, dt * 1.3);
        if (this.settled) {
            this.fly = Math.min(1, this.fly + dt / 1.9);
            if (this.fly === 1) this.finished = true;
        }
    }

    draw() {
        const { stage, time, pull, fly } = this;
        stage.place("window-rain");
        stage.place("window-sun", this.sun);
        this.drawRain();

        const x = 324, foot = 189;
        const mood = this.settled ? (fly === 1 ? "puppy_tug_happy" : "puppy_tug")
            : this.said < 3 ? "puppy_tug_sad" : "puppy_tug";
        stage.shadow(x, foot);
        if (!fly) stage.shadow(x - 20 + pull.x, foot + pull.y, 14);
        stage.pose(mood, x, foot);
        this.drawSleeve(x, foot);
        this.drawFinch(x, foot);
    }

    /** His near sleeve. At rest it is simply his arm; pulled, it is knitted longer between shoulder and cuff. */
    drawSleeve(x, foot) {
        const { stage } = this, pullX = Math.round(this.pull.x), pullY = Math.round(this.pull.y);
        if (!pullX && !pullY) { stage.pose("puppy_arm", x, foot); return; }

        const shoulder = { x: x - 8, y: foot - 19 }, cuff = { x: x - 8 + pullX, y: foot - 12 + pullY };
        const alongX = cuff.x - shoulder.x, alongY = cuff.y - shoulder.y, squared = alongX ** 2 + alongY ** 2;
        const side = x - 12;                    // left of here the sleeve is off his body, so it needs the dark outline
        for (let py = Math.min(shoulder.y, cuff.y) - 6; py < Math.max(shoulder.y, cuff.y) + 6; py++) {
            for (let px = Math.min(shoulder.x, cuff.x) - 6; px < Math.max(shoulder.x, cuff.x) + 6; px++) {
                // how far this pixel is from the middle of the sleeve, and on which side of it
                const t = clamp(((px + .5 - shoulder.x) * alongX + (py + .5 - shoulder.y) * alongY) / squared);
                const dx = px + .5 - shoulder.x - alongX * t, dy = py + .5 - shoulder.y - alongY * t, far = Math.hypot(dx, dy);
                const light = (dx * .55 + dy * .83) / 4;                 // the light comes from the upper left
                if (far > 5) continue;
                if (far > 4) stage.dot(px, py, px < side ? SLEEVE.ink : SLEEVE.edge);
                else stage.dot(px, py, light < -.3 ? SLEEVE.light : light > .55 ? SLEEVE.dark : SLEEVE.mid);
            }
        }
        stage.pose("puppy_cuff", cuff.x, foot + pullY);
    }

    /** At his cuff, then up over his head through the open air, then home on his shoulder. */
    drawFinch(x, foot) {
        const { stage, time, pull, fly } = this;
        const singing = this.tugged > 0;
        if (!fly) {
            stage.pose(singing ? "finch_sing" : "finch", x - 20 + Math.round(pull.x), foot + Math.round(pull.y), { flip: true });
        } else if (fly < 1) {
            const at = this.flight(smooth(fly)), soon = this.flight(smooth(fly) + .02);
            stage.pose(Math.floor(time * 11) % 2 ? "finch_up" : "finch_down", x + at.x, foot + at.y, { flip: soon.x > at.x });
        } else {
            const hop = singing && !stage.calm.matches ? Math.abs(Math.sin(this.tugged * 9)) * 3 : 0;
            stage.pose(singing ? "finch_sing" : time % 6 > 4.5 ? "finch_sleep" : "finch", x + 12, foot - 23 - hop);
        }
    }

    /** Where she is at t (0 to 1), measured from his feet: a curve pulled up and out by its two middle points. */
    flight(t) {
        const a = (1 - t) ** 3, b = 3 * t * (1 - t) ** 2, c = 3 * t * t * (1 - t), d = t ** 3;
        return { x: a * -20 + b * -82 + c * 78 + d * 12, y: b * -108 + c * -108 + d * -23 };
    }

    drawRain() {
        const { stage } = this, wet = 1 - this.sun, pen = stage.pen;
        if (wet < .1) return;
        pen.save();
        pen.beginPath();
        for (const [x, y, w, h] of PANES) pen.rect(x - stage.left, y - stage.top, w, h);
        pen.clip();
        for (let i = 0; i < 40; i++) {
            const speed = stage.calm.matches ? 0 : 80 + (i * 7) % 5 * 12, fallen = i * 53 + this.time * speed;
            // each time a drop starts again at the top it picks another place, so no pattern shows
            const chance = Math.sin(i * 12.99 + Math.floor(fallen / 130) * 78.23) * 43758.55;
            stage.dot(263 + (chance - Math.floor(chance)) * 114, 31 + fallen % 130, "#E4F4F5", 1, 4, wet * .6);
        }
        pen.restore();
    }

    hint(t) { return { x: 314 - smooth(t) * 16, y: 182 + smooth(t) * 3, press: t > .1 && t < .85 }; }
}

// ---------- 2. "would you be my kitty?" ----------

class MeowScene extends Scene {
    lines = 4;
    mood = "day";
    get wait() { return 1.25; }

    static apart = 49;
    static close = 42;                          // side by side, after the snifsnifs
    static squish = 29;                         // cheek squashed against cheek

    begin() {
        this.isKitty = this.finished;
        this.act = "";
        this.actAge = 9;
        this.tries = 0;
        this.replied = true;
        this.gap = this.finished ? MeowScene.close : MeowScene.apart;
    }

    down() { this.respond(); }

    answer() {
        if (!this.isKitty) {                    // her answer to the question is yes
            this.isKitty = true;
            this.play("puff");
            this.sound.puff();
            this.sayNext();
            return;
        }
        if (this.said === 3 || this.allSaid) {
            if (this.act === "snif" && this.actAge < .5) return;
            this.sayNext();
            this.play("snif");
            this.finished = true;
            this.sound.snif();
            return;
        }
        if (this.actAge < .9 && this.act === "meow") return;
        this.play("meow");
        this.replied = false;
        this.sound.meow();
        this.stage.toss("note", 322, 154, { vx: 2, sway: 5 });
        if (!this.allSaid) this.sayNext();
    }

    play(act) { this.act = act; this.actAge = 0; }

    tick(dt) {
        this.actAge += dt;
        if (this.act === "meow" && !this.replied && this.actAge > .55) {
            this.replied = true;
            this.sound.puppyMeow(this.tries++);
            this.stage.toss("note", 321, 154, { vx: -2, sway: 5 });
        }
        const goal = this.sniffing ? MeowScene.squish : this.allSaid ? MeowScene.close : MeowScene.apart;
        this.gap = toward(this.gap, goal, dt * 60);
        if (this.sniffing && this.gap === MeowScene.squish && Math.random() < dt * 11) {
            const side = Math.random() < .5 ? -1 : 1;           // little puffs over their heads
            this.stage.toss("sniff", 322 + side * 5, 143, { vx: side * 16, vy: -22, life: .6 });
        }
    }

    get sniffing() { return this.act === "snif" && this.actAge < 1.9; }

    draw() {
        const { stage, act, actAge, time } = this, foot = 197;
        stage.place("playroom");
        // snifsnifs: faces squashed together, both sniffing as hard as they can. Gigil!
        // They shake as one and nod in turns, so they never come apart.
        const gigil = this.sniffing && !stage.calm.matches && this.gap === MeowScene.squish;
        const beat = gigil ? Math.floor(actAge * 17) % 4 : 0;
        const middle = 322 + (gigil ? (beat < 2 ? 1 : -1) : 0), nod = beat % 2;
        const hisX = middle - Math.floor(this.gap / 2), herX = hisX + Math.round(this.gap);

        const hisHop = act === "meow" && actAge > .55 && actAge < .7 ? 2 : 0;
        stage.shadow(hisX, foot);
        stage.pose(this.hisPose, hisX, foot - hisHop - nod);
        if (!this.isKitty) this.drawAskedFinch(herX, foot);
        else if (act === "puff" && actAge < CHANGE.gone) drawChange(stage, actAge, herX, foot, "kitten_left_happy");
        else {
            stage.shadow(herX, foot);
            stage.pose(this.herPose, herX, foot - (gigil ? 1 - nod : act === "meow" && actAge < .15 ? 2 : 0));
        }
    }

    get hisPose() {
        const { act, actAge } = this;
        if (act === "meow" && actAge > .55 && actAge < 1.1) return this.tries <= 1 ? "puppy_wonky" : "puppy_meow";
        if (this.sniffing) return "puppy_sniff";
        return this.allSaid ? this.wag("puppy_right_happy") : this.blink("puppy_right");
    }

    get herPose() {
        const { act, actAge } = this;
        if (act === "meow" && actAge < .5) return "kitten_meow";
        if (this.sniffing) return "kitten_sniff";
        if (act === "meow" && actAge > .7 && actAge < 1.5 || act === "puff" && actAge < 1) return "kitten_left_happy";
        return this.blink("kitten_left", 1.4);
    }

    /** She is still a finch, standing just where the kitten will be. */
    drawAskedFinch(x, foot) {
        const { stage, time } = this;
        const bounce = !stage.calm.matches && time % 3 < 1.5 ? Math.max(0, Math.sin(time * 4)) * 3 : 0;
        stage.shadow(x, foot, 14);
        stage.pose(time % 3 < .4 ? "finch_sing" : "finch", x, foot - bounce);
    }

    hint(t) { return { x: 347, y: this.isKitty ? 176 : 192, press: t > .3 && t < .55 }; }
}

// ---------- 3. "Is it selfish of me to kiss them?" ----------

const LEAN = .35;                        // how near she comes when she only leans in

class KissScene extends Scene {
    lines = 4;
    mood = "day";
    get wait() { return 1.4; }

    begin() {
        this.gap = 1;                           // 1 apart, 0 lips touching
        this.held = null;
        this.goal = null;                       // the gap this answer is heading for; null when nothing is going on
        this.stay = 0;                          // seconds left there before they sit back
        this.kissed = 9;                        // seconds since the last kiss ended
        this.bowl = this.finished ? 1 : 0;      // 0 off to the side, 1 in front of her
        this.slurp = 9;                         // seconds since she started on her noodles
    }

    down(at) { this.held = { x: at.x, gap: this.gap }; }

    move(at) {
        if (!this.held || this.goal !== null) return;
        // dragging either way across them brings her closer
        this.gap = clamp(this.held.gap - Math.abs(at.x - this.held.x) / 30, this.nearest, 1);
    }

    up() {
        if (!this.held) return;
        this.held = null;
        this.respond();
    }

    /** The first time she only leans in: he is still asking. And she sits up straight for noodles. */
    get nearest() { return { 1: LEAN, 3: 1 }[this.said] ?? 0; }

    /** The goal is kept from here to the end: the line changes on the way, and must not move it. */
    answer() {
        if (this.goal !== null) return;
        this.goal = this.nearest;
        this.landed = false;
    }

    land() {
        this.landed = true;
        this.stay = .8;
        if (this.goal === LEAN) this.sound.knit(1);
        else if (this.goal === 0) {
            this.sound.kiss();
            this.stage.toss("heart", 321, 138, { vy: -15, life: 1.7, sway: 9 });
        } else {                                // noodles, obviously
            this.slurp = 0;
            this.sound.slurp();
            this.finished = true;
        }
        if (!this.allSaid) this.sayNext();
    }

    tick(dt) {
        this.kissed += dt;
        this.slurp += dt;
        if (this.goal !== null) {
            this.gap = toward(this.gap, this.goal, dt * 4);
            if (!this.landed && this.gap === this.goal) this.land();
            else if (this.landed && (this.stay -= dt) <= 0) {
                if (this.goal === 0) this.kissed = 0;
                this.goal = null;
            }
        } else if (!this.held) this.gap = toward(this.gap, 1, dt * 3);

        // the bowl is why she is smiling, so it comes as soon as the kiss is over
        const served = this.said > 3 || this.said === 3 && this.goal === null;
        if (served) this.bowl = toward(this.bowl, 1, dt / .6);
    }

    draw() {
        const { stage, gap } = this;
        stage.place("kitchen");
        const bowlX = 358 + Math.round((1 - ease(this.bowl)) * 50);
        if (this.bowl) this.steam(bowlX + 9, 180);
        stage.pose(this.hisPose, 304 - Math.round(gap * 8), 208);
        stage.pose(this.herPose, 339 + Math.round(gap * 10), 208);
        stage.place("table");
        stage.shadow(311, 204, 20);
        stage.pose("bread", 318, 208);
        if (this.bowl) stage.pose("ramen", bowlX, 207);
    }

    /** They pucker up a little before they meet, and let go a little after. */
    get puckered() { return this.gap < .2; }

    get hisPose() {
        if (this.puckered) return "puppy_kiss";
        return this.kissed < 2 || this.slurp < 3 ? "puppy_right_happy" : this.blink("puppy_right");
    }

    get herPose() {
        if (this.puckered) return "kitten_kiss";
        const eating = this.gap === 1 && (this.slurp < 2.4 || this.allSaid && this.time % 6 < 1.6);
        if (eating) return Math.floor(this.slurp * 2.5) % 2 ? "kitten_noodle_left_2" : "kitten_noodle_left";
        return this.said >= 3 ? "kitten_left_happy" : this.blink("kitten_left", 1.2);
    }

    steam(x, y) {
        const drift = this.stage.calm.matches ? 0 : this.time * 3;
        for (let wisp = 0; wisp < 3; wisp++) for (let j = 0; j < 9; j++) {
            this.stage.dot(x - 6 + wisp * 6 + Math.sin(j * .7 + drift + wisp * 2) * 1.6, y - j * 2 - (wisp % 2) * 3, "#FFFFFF", 1, 2,
                .8 * (1 - j / 9));
        }
    }

    hint(t) { return { x: 366 - smooth(t) * 24, y: this.said === 3 ? 166 : 184, press: t > .1 && t < .85 }; }
}

// ---------- 4. "Please peek at me through your fingers" ----------

class PeekScene extends Scene {
    lines = 5;
    mood = "awe";
    get wait() { return .9; }

    begin() {
        this.open = this.finished ? 1 : 0;      // how far her paws have come down
        this.goal = this.open;
        this.held = null;
        this.veil = this.finished ? 1 : 0;
    }

    static steps = [0, .22, .45, .7, 1];

    /** Where her paws are at each of those steps: how far from the middle, and how far down. */
    static paws = [
        { apart: 21, drop: 0 },                 // hiding
        { apart: 27, drop: 0 },                 // eyes covered, but there is that smile
        { apart: 21, drop: 0 },                 // peeking through her fingers
        { apart: 32, drop: 28 },                // eyes clear, paws on her cheeks
        { apart: 44, drop: 72 },                // down behind the blanket
    ];

    /** Her paws anywhere between two steps. */
    get paws() {
        const { steps, paws } = PeekScene;
        const next = Math.max(1, steps.findIndex(step => step >= this.open)), from = paws[next - 1], to = paws[next];
        const t = smooth((this.open - steps[next - 1]) / (steps[next] - steps[next - 1]));
        return { apart: Math.round(mix(from.apart, to.apart, t)), drop: Math.round(mix(from.drop, to.drop, t)) };
    }

    down(at) { this.held = { x: at.x, y: at.y, open: this.open }; this.moved = 0; }

    move(at) {
        if (!this.held) return;
        const far = Math.max(Math.abs(at.x - this.held.x), Math.abs(at.y - this.held.y));
        this.moved = Math.max(this.moved, far);
        if (this.allSaid) {                     // afterwards she can hide and peek as she likes
            this.open = this.goal = clamp(1 - far / 50);
            return;
        }
        this.open = Math.max(this.open, clamp(this.held.open + far / 62));
        this.goal = Math.max(this.goal, this.open);
    }

    up() {
        const tapped = this.held && this.moved < 5;
        this.held = null;
        if (this.allSaid) this.goal = 1;
        else if (tapped || this.openEnough) this.respond();
        else this.goal = PeekScene.steps[this.said - 1];     // never closes behind a line already read
    }

    get openEnough() { return !this.allSaid && this.open >= PeekScene.steps[this.said] - .02; }

    answer() {
        if (this.allSaid) return;
        this.goal = PeekScene.steps[this.said];
        this.reveal();
    }

    reveal() {
        const now = this.sayNext();
        this.goal = Math.max(this.goal, PeekScene.steps[now - 1]);
        if (now === 5) {
            this.finished = true;
            this.goal = 1;
            this.sound.sparkle([523, 659, 784, 988, 1175, 1568], .16, .11);
        } else this.sound.sparkle([[392, 494], [440, 587], [523, 659]][now - 2]);
    }

    tick(dt) {
        if (this.held && this.openEnough && this.ready) this.reveal();
        if (!this.held || !this.allSaid && this.goal > this.open) this.open += (this.goal - this.open) * Math.min(1, dt * 4);
        this.veil += ((this.finished ? 1 : 0) - this.veil) * Math.min(1, dt * .9);
        if (this.finished && !this.stage.calm.matches && Math.random() < dt * 5)
            this.stage.toss("spark", 262 + Math.random() * 116, 60 + Math.random() * 90, { vy: 5, life: 1.6, sway: 6 });
    }

    draw() {
        const { stage, open, time } = this;
        stage.place("sunset");
        stage.glow(276, 141, 66 + open * 22, .2 + open * .4, "255, 241, 214");
        const breathe = stage.calm.matches ? 0 : Math.round(Math.sin(time * 1.6) * .8);
        const foot = 201 + breathe;
        const peeking = open >= .36, shining = open >= .85, blinking = time % 4.3 < .12;
        stage.pose(!peeking ? "face_shy" : shining ? (blinking ? "face_shine_blink" : "face_shine")
            : blinking ? "face_shy" : "face_peek", 320, foot);
        stage.pose("veil", 320, foot + 1 - Math.round((1 - ease(this.veil)) * 12), { alpha: this.veil });

        const { apart, drop } = this.paws;
        const paw = peeking && open < .58 ? "big_paw_spread" : "big_paw";
        const twitch = !stage.calm.matches && !this.held && open < .1 && time % 3 < .3 ? 1 : 0;
        for (const side of [-1, 1]) stage.pose(paw, 320 + side * (apart + twitch), foot + 3 + drop);
        stage.placeRows("sunset", 200);         // the blanket hides whatever is lower down
    }

    hint(t) { return { x: 326 + smooth(t) * 32, y: 166 + smooth(t) * 14, press: t > .1 && t < .85 }; }
}

// ---------- 5. "Let's eep and go to dreamland" ----------

const CATCH = 1.5;                       // seconds from her first wobble to his arms
const BED = 178;                         // where feet stand on the made bed
const RISE = .5;                         // seconds to hop out from under the quilt
const FULL_TURN = Math.PI * 2;

class DreamScene extends Scene {
    lines = 6;
    mood = "night";

    /** Hugging, spinning and catching each get to finish before the next line. */
    get wait() { return { 4: 3.9, 5: 2.4 }[this.said] || 1.2; }
    get ready() { return super.ready && !this.spinning; }
    get spinning() { return this.hug > 0 || this.turn < this.turnGoal; }

    begin() {
        this.night = this.said - 1;             // 0 in bed, 1 dreaming, 2 awake, 3 up on the bed
        this.wound = 0;                         // how far she has wound towards the next line, 0 to 1
        this.held = null;
        this.rise = this.finished ? 1 : 0;      // 0 under the quilt, 1 up on the bed
        this.hug = 0;                           // seconds of hughug left before the spinspin
        this.turn = this.turnGoal = 0;          // how far round they are: 0 has him on the left, half a turn on the right
        this.turnSpeed = 0;
        this.middle = 320;                      // the point they turn round
        this.reach = 17;                        // how far each of them is from it; 12 in each other's arms
        this.extra = 0;                         // her circles during the spin, on their way to one more turn
        this.dizzy = this.finished ? 9 : -1;    // seconds since she got dizzy; -1 is not yet
        this.birdLoop = 0;
    }

    angle(at) { return Math.atan2(at.y - 140, at.x - 320); }

    down(at) {
        if (this.finished && this.stage.poemRead && Math.hypot(at.x - 372, at.y - 100) < 14) {
            this.birdLoop = 2.4;                // the finch is still here. She never flew away.
            this.sound.chirp();
            return;
        }
        this.held = { ...at, angle: this.angle(at) };
        this.counted = false;                   // has this touch brought its line yet?
    }

    move(at) {
        if (!this.held) return;
        const angle = this.angle(at);
        let turn = angle - this.held.angle;
        if (turn > Math.PI) turn -= FULL_TURN;
        if (turn < -Math.PI) turn += FULL_TURN;
        const slide = Math.hypot(at.x - this.held.x, at.y - this.held.y);
        // near the middle an angle jumps about, so count distance there instead
        const near = Math.hypot(at.x - 320, at.y - 140) < 12;
        const amount = near ? slide / 60 : Math.max(Math.abs(turn), slide / 90);
        this.held = { ...at, angle };
        this.wound = Math.min(1, this.wound + amount / 4.4);
        this.keepSpinning(amount);
    }

    /** Once they are spinning, each of her circles adds a turn. Not for ever: the next line is waiting. */
    keepSpinning(amount) {
        const left = this.turnGoal - this.turn;
        if (!this.turnSpeed || left > FULL_TURN * 2 || !this.allSaid && this.since > this.wait) return;
        this.extra += amount;
        if (this.extra < 4.4) return;
        this.extra = 0;
        this.turnGoal += FULL_TURN;
    }

    up() {
        if (!this.held) return;
        this.held = null;
        if (!this.counted) this.respond();      // big circle, small circle or tap: each brings one line
    }

    answer() {
        this.wound = 0;
        if (this.allSaid) {                     // again, again
            if (this.spinning || this.dizzy < CATCH + .8) return;
            this.reach = 13;
            this.middle = 335;                  // from where he caught her, half a turn round
            this.startSpin(FULL_TURN / 2);
            return;
        }
        const now = this.sayNext();
        if (now === 4) this.startSpin(0);
        else if (now === 5) this.getDizzy();
        else this.sound.sparkle({ 2: [440, 330], 3: [392, 523, 659], 6: [659, 523] }[now]);
    }

    startSpin(from) {
        this.dizzy = -1;
        this.hug = 1;
        this.extra = 0;
        this.turn = from;
        this.turnGoal = FULL_TURN * (this.stage.calm.matches ? 1 : 3);      // always ends as it began: a hug
        this.sound.sparkle([392, 494], .1);
    }

    getDizzy() {
        this.dizzy = 0;
        this.sound.dizzy();
    }

    tick(dt) {
        if (this.held && !this.counted && this.wound >= 1 && this.ready && !this.allSaid) {
            this.counted = true;
            this.answer();
        }
        const goal = this.said - 1 + this.wound * .4;          // winding already hints at what comes next
        this.night += clamp(goal - this.night, -dt * .9, dt * .9);

        if (this.said >= 4 && this.rise < 1) this.rise = Math.min(1, this.rise + dt / RISE);
        else if (this.hug > 0) this.tickHug(dt);
        else if (this.turn < this.turnGoal) this.tickSpin(dt);
        if (this.dizzy >= 0) {
            const before = this.dizzy;
            this.dizzy += dt;
            if (before < CATCH && this.dizzy >= CATCH) {
                this.sound.caught();
                this.stage.toss("heart", 336, 112, { vy: -13, life: 1.7, sway: 8 });
            }
        }
        this.birdLoop = Math.max(0, this.birdLoop - dt);

        // alamlam: he says it as they fall asleep, and it drifts over to her
        const before = this.time - dt;
        if (this.said === 1) for (const moment of [1, 1.7, 2.4]) if (before < moment && this.time >= moment) {
            this.stage.toss("heart", 316, 130, { vx: 12, vy: -13, life: 1.9, sway: 7 });
            if (moment === 1) this.sound.sparkle([523, 659, 784], .2, .06);
        }
        if (this.allSaid && this.since > 2.5) this.finished = true;
    }

    tickHug(dt) {
        if (this.hug === 1) this.stage.toss("heart", this.middle, 112, { vy: -14, life: 1.6, sway: 8 });
        this.hug = Math.max(0, this.hug - dt);
        this.middle = toward(this.middle, 320, dt * 40);
        this.reach = toward(this.reach, 12, dt * 40);
        if (!this.hug) this.sound.sparkle([523, 587, 659, 784, 880, 1047], .1);
    }

    /** Quick to start, then slower and slower, so they come to rest on a whole turn. */
    tickSpin(dt) {
        const fastest = this.stage.calm.matches ? 2 : 11, left = this.turnGoal - this.turn;
        this.turnSpeed = Math.min(this.turnSpeed + dt * 30, fastest, Math.max(1.2, left * 2.4));
        this.turn = Math.min(this.turnGoal, this.turn + this.turnSpeed * dt);
        if (this.turn < this.turnGoal) return;
        this.turnSpeed = 0;
        if (this.allSaid) this.getDizzy();
    }

    draw() {
        const { stage, night } = this;
        stage.place("bedroom-night");
        stage.place("bedroom-dawn", smooth((night - 1.1) * 1.4));
        if (stage.poemRead) this.drawBird();

        if (this.said < 4) this.drawAsleep();
        else if (this.rise < 1) this.drawRise();
        else {
            stage.place("quilt-made");
            if (this.dizzy >= 0) this.drawCatch();
            else this.drawPair();
        }
    }

    /** The same two heads all along. Only the bedroom dissolves into dreamland around them, and back. */
    drawAsleep() {
        const { stage, time, night, since } = this;
        const dream = smooth((night - .25) * 1.6) * (1 - smooth((night - 1.15) * 1.7));
        const still = stage.calm.matches, breath = !still && Math.sin(time * 1.4) <= 0 ? 1 : 0;
        const floatX = still ? 0 : Math.round(Math.sin(time * .9) * 2 * dream);
        const floatY = still ? 0 : Math.round(Math.sin(time * 1.3) * 3 * dream);
        const cuddle = ease((time - .4) / 1.2) * 8;                 // heads together
        const awake = night > 1.7;
        const his = awake && since > .9 ? "puppy_head_wake" : "puppy_head_sleep";
        const her = !awake || since < 1.3 ? "kitten_head_sleep"
            : since < 2.1 || time % 3.7 > .13 ? "kitten_head_wake" : "kitten_head_smile";

        stage.dissolve(dream, () => stage.place("dream"));
        stage.pose(his, Math.round(mix(293 + cuddle, 299, dream)) + floatX, Math.round(mix(187, 183, dream)) + floatY);
        stage.pose(her, Math.round(mix(347 - cuddle, 338, dream)) + floatX, Math.round(mix(185, 182, dream)) + floatY);
        stage.dissolve(1 - dream, () => {
            stage.placeRows("quilt", 0, 183, breath);               // it rises and falls with them; the hem stays put
            stage.placeRows("quilt", 183);
        });
        stage.dissolve(dream, () => stage.pose("cloud_bed", 320 + floatX, 184 + floatY));
    }

    /** One hop: up from behind the quilt, then down on top of it. The bed is made while they are in the air. */
    drawRise() {
        const { stage, rise } = this, top = .6;
        const up = rise < top, hisX = Math.round(mix(301, 303, rise)), herX = Math.round(mix(339, 337, rise));
        const fall = clamp((rise - top) / (1 - top)) ** 2;
        const foot = Math.round(up ? mix(186, 152, ease(rise / top)) : mix(152, BED, fall));
        const both = () => {
            stage.pose("puppy_right_happy", hisX, foot);
            stage.pose("kitten_left_happy", herX, foot);
        };
        if (up) { both(); stage.place("quilt"); return; }
        stage.place("quilt-made");
        stage.shadow(hisX, BED, mix(16, 34, fall));
        stage.shadow(herX, BED, mix(16, 34, fall));
        both();
    }

    /** hughug, and spinspin: he holds her, her feet leave the bed, and round they go. */
    drawPair() {
        const { stage, turn, middle } = this;
        const across = Math.cos(turn), depth = Math.sin(turn);      // depth above 0: he is nearer to us
        const squeeze = this.hug && !stage.calm.matches ? Math.round(Math.abs(Math.sin(this.hug * FULL_TURN)) * 2) : 0;
        const lift = Math.min(8, Math.round(this.turnSpeed));
        const him = { x: Math.round(middle - across * (this.reach - squeeze)), foot: BED + Math.round(depth * 2) };
        const her = { x: Math.round(middle + across * (this.reach - squeeze)), foot: BED - Math.round(depth * 2) };
        stage.shadow(him.x, him.foot);
        stage.shadow(her.x, her.foot, 34 - lift);                   // hers stays on the bed as she goes up

        const drawHim = name => stage.pose(name, him.x, him.foot);
        const drawHer = name => stage.pose(name, her.x, her.foot - lift);
        if (Math.abs(across) > .7) {
            const left = across < 0 ? "_left" : "";
            drawHim(`puppy_hug${left}`);
            drawHer(left ? "kitten_hug_right" : "kitten_hug");
            drawHim(`puppy_hug_arm${left}`);
        } else if (depth > 0) {
            drawHer("kitten_happy");
            drawHim("puppy_back_wag");
        } else {
            drawHim("puppy_happy");
            drawHer("kitten_back");
        }
    }

    /** She sways and starts to tip. He leaps right over her head, and is already there. */
    drawCatch() {
        const { stage, dizzy } = this, still = stage.calm.matches;
        const caught = dizzy >= CATCH, settled = dizzy > CATCH + 1.3;
        const leap = clamp((dizzy - .8) / .6), over = leap > .5;
        const herX = Math.round(mix(332, 322, smooth(dizzy / .8)));
        // a small hop back gives her room; then he goes up steeply, so his face stays clear of her ears
        const back = clamp(dizzy / .25), hisX = Math.round(mix(mix(308, 287, back), 348, leap));
        const height = Math.sin(back * Math.PI) * 4 + Math.sqrt(Math.max(0, Math.sin(leap * Math.PI))) * 44;
        const tip = smooth((dizzy - 1) / .5);
        const sway = still ? 0 : Math.sin(dizzy * 8) * 5 * (1 - tip);
        const lean = settled ? 0 : caught ? mix(5, 2, ease((dizzy - CATCH) * 1.5)) : sway + tip * 8;

        stage.shadow(hisX, BED, 34 - height / 3);
        stage.shadow(herX, BED);
        stage.pose(leap === 1 ? "puppy_catch" : over ? "puppy_left_happy" : "puppy_right", hisX, BED - height);
        stage.pose(settled ? "kitten_caught_happy" : leap === 1 ? "kitten_caught_dizzy" : "kitten_dizzy", herX, BED, { lean });
        if (leap === 1) stage.pose("puppy_catch_arm", hisX, BED);
        if (!settled) for (let i = 0; i < 3; i++) {                 // stars round her head
            const a = (still ? 0 : dizzy * 5) + i * 2.1;
            stage.pose("spark", herX + lean + Math.cos(a) * 17, BED - 57 + Math.sin(a) * 4);
        }
    }

    drawBird() {
        const { stage, birdLoop } = this;
        if (!birdLoop) { stage.pose("finch_sleep", 374, 108); return; }
        const t = 1 - birdLoop / 2.4, a = t * FULL_TURN;
        stage.pose(Math.floor(this.time * 11) % 2 ? "finch_up" : "finch_down",
            374 - Math.sin(a) * 26 - (1 - Math.cos(a)) * 22, 108 - (1 - Math.cos(a)) * 26, { flip: t > .5 });
    }

    hint(t) {
        const a = -Math.PI / 2 + t * Math.PI * 2;
        return { x: 320 + Math.cos(a) * 36, y: 136 + Math.sin(a) * 30, press: true };
    }
}

// ---------- 6. "if I wish hard enough" ----------

const LANDED = 2.5;                      // seconds the star takes to reach the ground
const TOGETHER = 4.8;                    // just after the last line appears
const HER_X = 342;                       // finch, cloud and kitten, all on one spot

const POSTNOTE = 14;             // seconds after the wish is granted: the poem has been read, his note appears

class WishScene extends Scene {
    lines = 2;
    mood = "night";
    get wait() { return 1.6; }

    begin() {
        this.wish = this.finished ? 1 : 0;
        this.holding = false;
        this.fall = this.finished ? 9 : 0;      // seconds since the wish was granted
        this.granted = this.finished;
        this.taps = 0;
        document.body.classList.remove("hush", "postnote");
    }

    down() {
        if (this.granted) {
            if (this.fall > 6) { this.stage.toss("heart", 321, 140, { vy: -13, life: 1.8, sway: 8 }); this.sound.kiss(); }
            return;
        }
        this.holding = true;
        this.heldFor = 0;
    }

    up() {
        // three taps make the same wish as one long hold
        if (this.holding && this.heldFor < .3) this.wish = Math.min(1, this.wish + .34);
        this.holding = false;
    }

    answer() {
        if (this.granted) this.down();
        else this.wish = Math.min(1, this.wish + .34);
    }

    tick(dt) {
        if (this.granted) {
            const before = this.fall;
            this.fall += dt;
            const passed = moment => before < moment && this.fall >= moment;
            if (passed(LANDED)) {
                this.sound.chirp();
            }
            if (passed(LANDED + CHANGE.full)) this.stage.burst("spark", HER_X, 170, 10, 30, 24);
            if (passed(4.6)) { this.since = 0; this.said = 2; this.tell(2); this.sound.chord(); }
            if (passed(8.5)) {
                this.finished = true;
                this.mood = "night";
                document.body.classList.remove("hush");
            }
            if (passed(POSTNOTE)) {
                document.body.classList.add("postnote");
                this.sound.sparkle([523, 659, 784, 1047], .16);
                this.stage.burst("heart", 321, 140, 6, 20);
            }
            return;
        }
        if (this.holding) {
            this.heldFor += dt;
            this.wish = Math.min(1, this.wish + dt / 2.8);
            if (!this.stage.calm.matches && Math.random() < dt * 16) {
                const a = Math.random() * Math.PI * 2;     // small lights gather to the star
                this.stage.toss("spark", STAR.x + Math.cos(a) * 60, STAR.y + Math.sin(a) * 44,
                    { vx: -Math.cos(a) * 60, vy: -Math.sin(a) * 44, life: .95 });
            }
            const step = Math.floor(this.wish * 8);
            if (step !== this.step) { this.step = step; this.sound.sparkle([[392, 440, 494, 587, 659, 784, 880, 988, 1175][step]], 0, .07); }
        }
        if (this.wish >= 1 && this.time > 1.6) {
            this.granted = true;
            this.holding = false;
            this.mood = "hush";
            document.body.classList.add("hush");
        }
    }

    draw() {
        const { stage, time, fall } = this;
        stage.place("hill-night");
        stage.place("hill-dawn", this.granted ? smooth((fall - 2.8) / 5) : 0);
        const foot = 199;

        if (!this.granted) {
            drawWishStar(stage, time, this.wish);
            stage.shadow(320, foot);
            stage.pose(this.wish > .5 ? this.wag("puppy_back") : "puppy_back", 320, foot);
            return;
        }

        const hisX = Math.round(mix(320, 302, smooth((fall - 1.4) / .9)));
        this.drawStarlight();
        stage.shadow(hisX, foot);
        if (fall < LANDED) {
            stage.pose(this.wag("puppy_back"), hisX, foot);
            this.drawFallingStar();
            return;
        }
        if (fall > TOGETHER) { this.drawTogether(foot); return; }
        stage.pose(fall < 3.4 ? "puppy_right" : this.wag("puppy_right_happy"), hisX, foot);
        drawChange(stage, fall - LANDED, HER_X, foot, fall < 3.4 ? "kitten_left" : "kitten_left_happy");
    }

    /** "It did, and it was you." They move closer, and he holds her. */
    drawTogether(foot) {
        const { stage } = this, near = smooth((this.fall - TOGETHER) / .7);
        const hisX = Math.round(mix(302, 310, near)), herX = Math.round(mix(HER_X, 334, near));
        stage.shadow(herX, foot);
        if (near < 1) {
            stage.pose("puppy_right_happy", hisX, foot);
            stage.pose("kitten_left_happy", herX, foot);
            return;
        }
        stage.pose("puppy_hug", hisX, foot);
        stage.pose("kitten_hug", herX, foot);
        stage.pose("puppy_hug_arm", hisX, foot);
    }

    /** Where the star is on its way down. Its curve swings out to the right, clear of his head. */
    get falling() {
        const t = smooth((this.fall - .5) / 2);
        return { t, x: mix(STAR.x, HER_X, t) + Math.sin(t * Math.PI) * 34, foot: mix(STAR.y + 6, 199, t) };
    }

    /** One light all the way: behind him, down with the star, then opening out round her as it fades. */
    drawStarlight() {
        const { t, x, foot } = this.falling, since = this.fall - LANDED;
        const radius = since < 0 ? mix(49, 24, t) : mix(24, 46, smooth(since / .8));
        this.stage.glow(x, foot - 6 - smooth(since / .8) * 20, radius, .85 * (1 - smooth(since / 3)));
    }

    /** The star comes down, and on the way it is a finch. */
    drawFallingStar() {
        const { t, x, foot } = this.falling;
        if (t < .35) this.stage.pose("star", x, foot);
        else this.stage.pose(Math.floor(this.time * 12) % 2 ? "finch_up" : "finch_down", x, foot, { flip: t < .5 });
    }

    hint(t) { return { x: STAR.x, y: STAR.y, press: t > .15 && t < .9 }; }
}
