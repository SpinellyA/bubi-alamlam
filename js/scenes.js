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

    blink(pose, closed, offset = 0) {
        return (this.time + offset) % 3.7 < .13 ? closed : pose;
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
        stage.pose(Math.sin(time * 5) > 0 && time % 5 < 2 ? "puppy_back_wag" : "puppy_back", 320, 199);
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

// ---------- 1. "Tug on my sleeve" ----------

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
        this.pull = { x: clamp(dx * limit, -15, 4), y: clamp(dy * limit, -6, 9) };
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
            this.stage.toss("note", 334, 150, { sway: 14 });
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
            const own = this.tugged > 0 && !this.settled ? Math.abs(Math.sin(this.tugged * 9)) * 9 : 0;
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
        stage.pose(mood, x, foot);

        // his sleeve, which stretches: shoulder to paw, drawn as a run of knitted rows
        const from = { x: x - 9, y: foot - 22 }, paw = { x: x - 10 + pull.x, y: foot - 7 + pull.y };
        const sleeve = (grow, colour) => {
            for (let i = 0; i <= 18; i++) {
                const t = i / 18;
                stage.dot(mix(from.x, paw.x, t) - 3 - grow, mix(from.y, paw.y, t) - 2 - grow, colour(i), 7 + grow * 2, 4 + grow * 2);
            }
        };
        sleeve(1, () => "#1F6468");
        sleeve(0, i => i > 15 ? "#A9DAD5" : i % 4 < 2 ? "#5FB3B0" : "#7CC4C0");
        stage.dot(paw.x - 4, paw.y + 2, "#1F6468", 9, 5);
        stage.dot(paw.x - 3, paw.y + 2, "#FFEFE6", 7, 4);

        // the finch: at his cuff, then in a loop through the open air, then home
        let bird = "finch", bx = paw.x - 9, by = paw.y + 5, flip = true;
        if (this.tugged > 0 && !this.settled) bird = "finch_sing";
        if (fly > 0 && fly < 1) {
            const t = smooth(fly), loop = Math.sin(t * Math.PI);
            bx = mix(x - 28, x + 15, t) - loop * 26;
            by = mix(foot - 1, foot - 24, t) - loop * 66;
            bird = Math.floor(time * 11) % 2 ? "finch_up" : "finch_down";
            flip = t > .4;
        } else if (fly === 1) {
            bx = x + 15;
            by = foot - 24;
            flip = false;
            if (this.tugged > 0) { bird = "finch_sing"; by -= Math.abs(Math.sin(this.tugged * 9)) * 3; }
            else if (time % 6 > 4.5) bird = "finch_sleep";
        }
        stage.pose(bird, bx, by, { flip });
    }

    drawRain() {
        const { stage } = this, wet = 1 - this.sun;
        if (wet < .1) return;
        for (let i = 0; i < 34; i++) {
            const x = 268 + (i * 37) % 104, speed = stage.calm.matches ? 0 : 70 + (i % 5) * 12;
            const y = 36 + (i * 53 + this.time * speed) % 118;
            if (x > 316 && x < 324) continue;
            stage.dot(x, y, "#E4F4F5", 1, 4, wet * .6);
        }
    }

    hint(t) { return { x: 302 - smooth(t) * 14, y: 184 + smooth(t) * 7, press: t > .1 && t < .85 }; }
}

// ---------- 2. "would you be my kitty?" ----------

class MeowScene extends Scene {
    lines = 4;
    mood = "day";
    get wait() { return 1.25; }

    begin() {
        this.isKitty = this.finished;
        this.act = "";
        this.actAge = 9;
        this.tries = 0;
        this.replied = true;
        this.near = this.finished ? 1 : 0;
    }

    down() { this.respond(); }

    answer() {
        if (!this.isKitty) {                    // her answer to the question is yes
            this.isKitty = true;
            this.play("puff");
            this.sound.puff();
            for (let i = 0; i < 9; i++) {
                const a = i / 9 * Math.PI * 2;
                this.stage.toss("puff", 350 + Math.cos(a) * 9, 174 + Math.sin(a) * 12, { vx: Math.cos(a) * 20, vy: Math.sin(a) * 15, life: .8 });
            }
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
        this.stage.toss("note", 334, 146, { vx: 5, sway: 10 });
        if (!this.allSaid) this.sayNext();
    }

    play(act) { this.act = act; this.actAge = 0; }

    tick(dt) {
        this.actAge += dt;
        if (this.act === "meow" && !this.replied && this.actAge > .55) {
            this.replied = true;
            this.sound.puppyMeow(this.tries++);
            this.stage.toss("note", 312, 140, { vx: -8, sway: 10 });
        }
        const close = this.act === "snif" || this.allSaid;
        this.near += ((close ? 1 : 0) - this.near) * Math.min(1, dt * 6);
        if (this.act === "snif" && this.actAge < 1.7 && Math.random() < dt * 13) {
            const side = Math.random() < .5 ? -1 : 1;
            this.stage.toss("sniff", 322 + side * 5, 143, { vx: side * 16, vy: -22, life: .6 });
        }
    }

    draw() {
        const { stage, act, actAge, time } = this;
        stage.place("playroom");
        const foot = 197;
        // snifsnifs: noses squashed together, both sniffing as hard as they can. Gigil!
        const gigil = act === "snif" && actAge < 1.8;
        const shake = gigil && !stage.calm.matches ? Math.floor(actAge * 17) % 2 : 0;
        const hisX = 297 + this.near * 5 + (gigil ? 4 + shake * 2 : 0);
        const herX = 346 - this.near * 5 - (gigil ? 4 + (1 - shake) * 2 : 0);

        let his = this.blink("puppy_right", "puppy_right_happy"), hisHop = 0;
        if (act === "meow" && actAge > .55 && actAge < 1.1) {
            his = this.tries <= 1 ? "puppy_wonky" : "puppy_meow";
            hisHop = actAge < .7 ? 2 : 0;
        } else if (gigil) his = "puppy_sniff";
        else if (this.allSaid) his = Math.sin(time * 9) > 0 ? "puppy_right_wag" : "puppy_right";

        let her = this.blink("kitten_left", "kitten_left_happy", 1.4), herHop = 0;
        if (act === "meow" && actAge < .5) { her = "kitten_meow"; herHop = actAge < .15 ? 2 : 0; }
        else if (gigil) her = "kitten_sniff";
        else if (act === "meow" && actAge > .7 && actAge < 1.5) her = "kitten_left_happy";

        stage.pose(his, hisX, foot - hisHop - shake);
        if (this.isKitty) {
            const pop = act === "puff" ? mix(.6, 1, ease(actAge * 4)) : 1;
            stage.pose(her, herX, foot - herHop - (gigil ? 1 - shake : 0), { squash: pop });
        } else {
            const bounce = stage.calm.matches ? 0 : Math.max(0, Math.sin(time * 4)) * 3 * (time % 3 < 1.5);
            stage.pose(time % 3 < .4 ? "finch_sing" : "finch", 340, 196 - bounce);
        }
    }

    hint(t) { return { x: this.isKitty ? 348 : 342, y: this.isKitty ? 176 : 192, press: t > .3 && t < .55 }; }
}

// ---------- 3. "Is it selfish of me to kiss them?" ----------

class KissScene extends Scene {
    lines = 4;
    mood = "day";
    get wait() { return 1.4; }

    begin() {
        this.gap = 1;                           // 1 apart, 0 touching
        this.held = null;
        this.closing = 0;
        this.kissed = 9;
        this.bowl = this.finished ? 1 : 0;
        this.slurp = 9;
    }

    down(at) { this.held = { x: at.x, gap: this.gap }; this.moved = 0; }

    move(at) {
        if (!this.held) return;
        this.moved = Math.max(this.moved, Math.abs(at.x - this.held.x));
        // dragging either way across them brings her closer
        this.gap = clamp(this.held.gap - Math.abs(at.x - this.held.x) / 30, this.nearest, 1);
    }

    up() {
        if (!this.held) return;
        this.held = null;
        this.respond();
    }

    /** The first time she only leans in: he is still asking. */
    get nearest() { return this.said === 1 ? .35 : 0; }

    answer() {
        if (this.closing > 0) return;
        this.closing = 1.1;
        this.landed = false;
    }

    land() {
        this.landed = true;
        if (this.said === 1) { this.sound.knit(1); this.sayNext(); return; }
        if (this.said === 3) {                  // noodles, obviously
            this.slurp = 0;
            this.sound.slurp();
            this.sayNext();
            this.finished = true;
            return;
        }
        this.kissed = 0;
        this.sound.kiss();
        this.stage.toss("heart", 321, 138, { vy: -15, life: 1.7, sway: 9 });
        if (!this.allSaid) this.sayNext();
    }

    tick(dt) {
        this.kissed += dt;
        this.slurp += dt;
        const noodles = this.said === 3;        // she is busy with her bowl, so no leaning in
        if (this.closing > 0) {
            this.closing -= dt;
            this.gap += ((noodles ? 1 : this.nearest) - this.gap) * Math.min(1, dt * 11);
            if (!this.landed && this.closing < .8) this.land();
        } else if (!this.held) this.gap += ((this.allSaid ? .55 : 1) - this.gap) * Math.min(1, dt * 4);
        this.bowl += ((this.said >= 4 ? 1 : 0) - this.bowl) * Math.min(1, dt * 5);
    }

    draw() {
        const { stage, gap, time } = this;
        stage.place("kitchen");
        const touching = gap < .12 || this.kissed < .5;
        const smiling = this.said >= 3;
        let his = touching ? "puppy_kiss" : this.kissed < 2 ? "puppy_right_happy" : this.blink("puppy_right", "puppy_right_happy");
        let her = touching ? "kitten_kiss" : smiling ? "kitten_left_happy" : this.blink("kitten_left", "kitten_kiss", 1.2);
        if (this.slurp < 2.6) her = this.slurp < 2 ? "kitten_noodle_left" : "kitten_left_happy";
        else if (this.allSaid && !touching && time % 5 < 1.4) her = "kitten_noodle_left";

        stage.pose(his, 303 - gap * 7, 208);
        stage.pose(her, 338 + gap * 11, 208 - (this.slurp < 1.6 ? Math.floor(this.slurp * 8) % 2 : 0));
        stage.place("table");
        stage.pose("bread", 318 - this.bowl * 30, 205);
        this.steam(318 - this.bowl * 30, 178, .5);
        if (this.bowl > .02) {
            const x = 349 + (1 - this.bowl) * 60;
            stage.pose("ramen", x, 207);
            this.steam(x - 2, 180, 1);
        }
    }

    steam(x, y, strength) {
        for (let i = 0; i < 3; i++) for (let j = 0; j < 9; j++) {
            const drift = this.stage.calm.matches ? 0 : this.time * 3;
            this.stage.dot(x - 6 + i * 6 + Math.sin(j * .7 + drift + i * 2) * 1.6, y - j * 1.6 - (i % 2) * 3, "#FFFFFF", 1, 2,
                strength * .8 * (1 - j / 9));
        }
    }

    hint(t) { return { x: 366 - smooth(t) * 24, y: 184, press: t > .1 && t < .85 }; }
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
        stage.glow(320, 126, 66 + open * 22, .22 + open * .5, "255, 241, 214");
        const breathe = stage.calm.matches ? 0 : Math.round(Math.sin(time * 1.6) * .8);
        const foot = 201 + breathe;
        let face = open < .3 ? "face_shy" : open < .8 ? "face_peek" : "face_shine";
        if (open >= .3 && time % 4.3 < .12) face = "face_shy";
        stage.pose(face, 320, foot);
        stage.pose("veil", 320, foot + 1 - Math.round((1 - ease(this.veil)) * 12), { alpha: this.veil });

        const apart = 21 + ease(open) * 27, drop = open * open * 50;
        const twitch = !this.held && open < .1 && time % 3 < .3 ? 1 : 0;
        stage.pose("big_paw", 320 - apart - twitch, foot + 2 + drop);
        stage.pose("big_paw", 320 + apart + twitch, foot + 2 + drop, { flip: true });
        // the blanket hides the bottom of her paws
        const y = 200 - stage.top;
        stage.pen.drawImage(stage.pictures.sunset, 0, 200, PLACE.width, 166, -stage.left, y, PLACE.width, 166);
    }

    hint(t) { return { x: 326 + smooth(t) * 32, y: 166 + smooth(t) * 14, press: t > .1 && t < .85 }; }
}

// ---------- 5. "Let's eep and go to dreamland" ----------

const CATCH = 1.5;                       // seconds from her first wobble to his arms

class DreamScene extends Scene {
    lines = 6;
    mood = "night";

    /** Hugging, spinning and catching each get to finish before the next line. */
    get wait() { return { 4: 3.9, 5: 2.4 }[this.said] || 1.2; }

    begin() {
        this.night = this.said - 1;             // 0 in bed, 1 dreaming, 2 awake, 3 up on the bed
        this.wound = 0;                         // how far she has wound towards the next line, 0 to 1
        this.held = null;
        this.spin = 0;
        this.spinSpeed = 0;
        this.hug = 0;                           // seconds of hughug left before the spinspin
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
        this.turned = 0;
    }

    move(at) {
        if (!this.held) return;
        const angle = this.angle(at);
        let turn = angle - this.held.angle;
        if (turn > Math.PI) turn -= Math.PI * 2;
        if (turn < -Math.PI) turn += Math.PI * 2;
        const slide = Math.hypot(at.x - this.held.x, at.y - this.held.y);
        // near the middle an angle jumps about, so count distance there instead
        const near = Math.hypot(at.x - 320, at.y - 140) < 12;
        const amount = near ? slide / 60 : Math.max(Math.abs(turn), slide / 90);
        this.held = { ...at, angle };
        this.turned += amount;
        this.wound = Math.min(1, this.wound + amount / 4.4);
        // once they are spinning, her circles keep them going
        if (this.spinSpeed > 0) this.spinSpeed = Math.min(9, this.spinSpeed + amount * 2);
    }

    up() {
        if (!this.held) return;
        this.held = null;
        if (this.turned < .25 || this.wound >= 1) this.respond();
    }

    answer() {
        this.wound = 0;
        if (this.allSaid) {                     // again, again
            if (this.spinSpeed || this.hug > 0 || this.dizzy < 2.2) return;
            this.startSpin();
            return;
        }
        const now = this.sayNext();
        if (now === 4) this.startSpin();
        else if (now === 5) this.getDizzy();
        else this.sound.sparkle({ 2: [440, 330], 3: [392, 523, 659], 6: [659, 523] }[now]);
    }

    startSpin() {
        this.dizzy = -1;
        this.hug = 1;
        this.sound.sparkle([392, 494], .1);
        this.stage.toss("heart", 321, 124, { vy: -14, life: 1.6, sway: 8 });
    }

    getDizzy() {
        this.hug = this.spinSpeed = 0;
        this.dizzy = 0;
        this.sound.dizzy();
    }

    tick(dt) {
        if (this.held && this.wound >= 1 && this.ready && !this.allSaid) this.answer();
        const goal = this.said - 1 + this.wound * .4;          // winding already hints at what comes next
        this.night += clamp(goal - this.night, -dt * .9, dt * .9);

        if (this.hug > 0) {
            this.hug -= dt;
            if (this.hug <= 0) {
                this.spin = 0;
                this.spinSpeed = this.stage.calm.matches ? 3 : 9;
                this.sound.sparkle([523, 587, 659, 784, 880, 1047], .1);
            }
        } else if (this.spinSpeed > 0) {
            this.spin += this.spinSpeed * dt;
            this.spinSpeed = Math.max(0, this.spinSpeed - dt * 3.2);
            if (!this.spinSpeed && this.allSaid) this.getDizzy();
        }
        if (this.dizzy >= 0) {
            const before = this.dizzy;
            this.dizzy += dt;
            if (before < CATCH && this.dizzy >= CATCH) {
                this.sound.caught();
                this.stage.toss("heart", 328, 122, { vy: -13, life: 1.7, sway: 8 });
            }
        }
        this.birdLoop = Math.max(0, this.birdLoop - dt);

        // alamlam: he says it as they fall asleep, and it drifts over to her
        const before = this.time - dt;
        if (this.said === 1) for (const moment of [1, 1.7, 2.4]) if (before < moment && this.time >= moment) {
            this.stage.toss("heart", 302, 150, { vx: 17, vy: -13, life: 1.9, sway: 7 });
            if (moment === 1) this.sound.sparkle([523, 659, 784], .2, .06);
        }
        if (this.allSaid && this.since > 2.5) this.finished = true;
    }

    draw() {
        const { stage, time, night } = this;
        const dream = smooth((night - .25) * 1.6) * (1 - smooth((night - 1.15) * 1.7));
        stage.place("bedroom-night");
        stage.place("bedroom-dawn", smooth((night - 1.1) * 1.4));

        if (this.said >= 4) this.drawUp();
        else {
            const cuddle = Math.round(ease((time - .4) / 1.2) * 8);          // heads together
            const awake = night > 1.7;
            const her = this.since < 1.3 ? "kitten_head_sleep" : this.since < 2.1 ? "kitten_head_wake" : this.blink("kitten_head_smile", "kitten_head_wake");
            stage.pose(awake && this.since > .9 ? "puppy_head_wake" : "puppy_head_sleep", 293 + cuddle, 187);
            stage.pose(awake ? her : "kitten_head_sleep", 347 - cuddle, 185);
            stage.place("quilt", 1, 0, Math.sin(time * 1.4) > 0 ? 0 : 1);
        }
        if (this.stage.poemRead) this.drawBird();

        if (dream > 0) {
            const float = stage.calm.matches ? 0 : Math.sin(time * 1.3) * 3, sway = Math.sin(time * .9) * 2;
            stage.place("dream", dream);
            stage.glow(388, 78, 30, dream * .4);
            stage.glow(388, 78, 13, dream * 3, "255, 246, 241");
            stage.pose("puppy_head_sleep", 299 + sway, 183 + float, { alpha: dream });
            stage.pose("kitten_head_sleep", 338 + sway, 182 + float, { alpha: dream });
            stage.pose("cloud_bed", 320 + sway, 180 + float, { alpha: dream });
        }
    }

    drawUp() {
        const { stage } = this, base = 178;
        stage.place("quilt");
        if (this.dizzy >= 0) this.drawCatch(base);
        else if (this.spinSpeed > 0) this.drawSpin(base);
        else {                                      // hughug: a squeeze, and another squeeze
            const squeeze = this.hug > 0 && !stage.calm.matches ? Math.round(Math.abs(Math.sin(this.hug * Math.PI * 2)) * 4) : 0;
            stage.pose("puppy_right_happy", 308 + squeeze / 2, base);
            stage.pose("kitten_hug", 334 - squeeze, base);
        }
    }

    /** spinspin: he hugs her, her feet leave the bed, and round they go. */
    drawSpin(base) {
        const { stage } = this;
        const turn = this.spin * 1.4, across = Math.cos(turn), depth = Math.sin(turn);
        const lift = Math.min(8, this.spinSpeed * 4), sideways = Math.abs(across) > .5;
        const him = () => stage.pose(sideways ? "puppy_right_happy" : depth > 0 ? "puppy_back_wag" : "puppy_happy",
            320 - across * 12, base + depth * 2, { flip: sideways && across < 0 });
        const her = () => stage.pose(sideways ? "kitten_hug" : depth > 0 ? "kitten_happy" : "kitten_back",
            320 + across * 14, base - depth * 2 - lift, { flip: sideways && across < 0 });
        if (depth > 0) { her(); him(); } else { him(); her(); }
    }

    /** She sways, she tips the wrong way, and he is already there. */
    drawCatch(base) {
        const { stage, dizzy } = this;
        const dash = smooth((dizzy - CATCH + .4) / .35), caught = dizzy >= CATCH;
        const sway = stage.calm.matches ? 0 : Math.sin(dizzy * 8) * 5 * (1 - clamp(dizzy / CATCH) * .5);
        const tip = smooth((dizzy - CATCH + .5) / .5) * 15;
        const lean = caught ? mix(15, 5, ease((dizzy - CATCH) * 2)) : sway * (1 - tip / 15) + tip;
        const herX = mix(334, 312, smooth(dizzy / .9));
        const hisX = mix(304, 341, dash), hop = Math.sin(dash * Math.PI) * 12;

        const settled = dizzy > CATCH + 1.3;
        const his = caught ? (settled ? this.blink("puppy_right_happy", "puppy_right") : "puppy_right_happy") : "puppy_right";
        stage.pose(his, hisX, base - hop, { flip: dash > .5 });
        stage.pose(settled ? "kitten_left_happy" : "kitten_dizzy", herX, base, { lean: settled ? 0 : lean, flip: settled });
        if (!settled) for (let i = 0; i < 3; i++) {  // stars round her head
            const a = (stage.calm.matches ? 0 : dizzy * 5) + i * 2.1;
            stage.pose("spark", herX + lean + Math.cos(a) * 17, base - 53 + Math.sin(a) * 4);
        }
    }
    drawBird() {
        const { stage, birdLoop } = this;
        if (!birdLoop) { stage.pose("finch_sleep", 374, 108); return; }
        const t = 1 - birdLoop / 2.4, a = t * Math.PI * 2;
        stage.pose(Math.floor(this.time * 11) % 2 ? "finch_up" : "finch_down",
            374 - Math.sin(a) * 26 - (1 - Math.cos(a)) * 22, 108 - (1 - Math.cos(a)) * 26, { flip: t > .5 });
    }

    hint(t) {
        const a = -Math.PI / 2 + t * Math.PI * 2;
        return { x: 320 + Math.cos(a) * 36, y: 136 + Math.sin(a) * 30, press: true };
    }
}

// ---------- 6. "if I wish hard enough" ----------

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
        document.body.classList.remove("hush");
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
            if (passed(2.5)) {
                this.stage.burst("puff", 341, 180, 8, 22);
                this.stage.burst("spark", 341, 176, 10, 38);
                this.sound.chirp();
            }
            if (passed(4.6)) { this.since = 0; this.said = 2; this.tell(2); this.sound.chord(); }
            if (passed(8.5)) {
                this.finished = true;
                this.mood = "night";
                document.body.classList.remove("hush");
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
        const wag = Math.sin(time * 9) > 0;

        if (!this.granted) {
            drawWishStar(stage, time, this.wish);
            stage.pose(this.wish > .5 && wag ? "puppy_back_wag" : "puppy_back", 320, 199);
            return;
        }

        const here = fall > 2.5, together = smooth((fall - 3) / 1.1);
        const hisX = mix(320, 302, smooth((fall - 1.4) / 1));
        if (!here) {
            stage.pose("puppy_back_wag", hisX, 199);
            // the star comes down, and on the way it is a finch
            const t = smooth((fall - .5) / 2), loop = Math.sin(t * Math.PI);
            const x = mix(STAR.x, 341, t) + loop * 34, y = mix(STAR.y, 182, t);
            stage.glow(x, y, mix(48, 20, t), .8);
            if (t < .35) stage.pose("star", x, y + 6);
            else stage.pose(Math.floor(time * 12) % 2 ? "finch_up" : "finch_down", x, y + 6, { flip: t < .5 });
            return;
        }
        stage.glow(322, 172, 46, .5 * (1 - smooth((fall - 2.5) / 3)));
        const hug = together * 4;
        const his = fall < 3.4 ? "puppy_right" : wag ? "puppy_right_wag" : "puppy_right_happy";
        stage.pose(his, hisX + hug * .5, 199);
        stage.pose(fall < 3.4 ? "kitten_left" : "kitten_left_happy", 342 - hug, 199, { squash: mix(.6, 1, ease((fall - 2.5) * 4)) });
    }

    hint(t) { return { x: STAR.x, y: STAR.y, press: t > .15 && t < .9 }; }
}
