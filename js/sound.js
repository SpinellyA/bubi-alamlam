// Every sound is made here, live, so there are no audio files. Nothing plays before her first touch.

class Sound {
    constructor() {
        this.on = true;
        this.context = null;
        this.noteAt = 0;
        this.step = 0;
        this.mood = "night";
    }

    /** Browsers only allow sound after a touch, so this is called from the first one. */
    wake() {
        if (!this.context) {
            const Context = window.AudioContext || window.webkitAudioContext;
            if (!Context) return;
            this.context = new Context();
            this.out = this.context.createGain();
            this.out.gain.value = this.on ? .5 : 0;
            this.out.connect(this.context.destination);
        }
        if (this.context.state === "suspended" && !document.hidden) this.context.resume();
    }

    toggle() {
        this.on = !this.on;
        this.wake();
        if (this.context) this.out.gain.setTargetAtTime(this.on ? .5 : 0, this.context.currentTime, .05);
        return this.on;
    }

    /** One note that slides through `pitches` and fades. */
    tone(pitches, length, { type = "sine", volume = .2, delay = 0, soft = 0 } = {}) {
        if (!this.context) return;
        const start = this.context.currentTime + delay;
        const voice = this.context.createOscillator();
        const gain = this.context.createGain();
        voice.type = type;
        voice.frequency.setValueAtTime(pitches[0], start);
        pitches.slice(1).forEach((pitch, i) =>
            voice.frequency.exponentialRampToValueAtTime(pitch, start + length * (i + 1) / (pitches.length - 1)));
        gain.gain.setValueAtTime(.0001, start);
        gain.gain.exponentialRampToValueAtTime(volume, start + Math.min(.02 + soft, length * .5));
        gain.gain.exponentialRampToValueAtTime(.0001, start + length);
        let last = voice;
        if (type !== "sine") {                       // take the edge off
            last = this.context.createBiquadFilter();
            last.type = "lowpass";
            last.frequency.value = 1500;
            voice.connect(last);
        }
        last.connect(gain).connect(this.out);
        voice.start(start);
        voice.stop(start + length + .05);
    }

    breath(length, delay, pitch, volume = .16) {
        if (!this.context) return;
        const start = this.context.currentTime + delay;
        const buffer = this.context.createBuffer(1, Math.ceil(this.context.sampleRate * length), this.context.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / data.length);
        const source = this.context.createBufferSource();
        const filter = this.context.createBiquadFilter();
        const gain = this.context.createGain();
        source.buffer = buffer;
        filter.type = "bandpass";
        filter.frequency.value = pitch;
        gain.gain.value = volume;
        source.connect(filter).connect(gain).connect(this.out);
        source.start(start);
    }

    chirp() { this.tone([2300, 3100, 2700], .1, { volume: .06 }); this.tone([2600, 3300], .08, { volume: .05, delay: .13 }); }
    meow() { this.tone([520, 860, 780, 480], .42, { type: "sawtooth", volume: .13, soft: .05 }); }

    /** His first try is dreadful. By the third he has nearly got it. */
    puppyMeow(tries) {
        const attempts = [[210, 190, 330, 150], [280, 520, 300, 260], [340, 570, 520, 320]];
        this.tone(attempts[Math.min(tries, 2)], .45, { type: "sawtooth", volume: .15, soft: .04 });
    }

    snif() { for (let i = 0; i < 9; i++) this.breath(.09, i * .17, i % 2 ? 2100 : 1500, .055); }
    kiss() { this.tone([500, 1150], .07, { volume: .2 }); this.sparkle([784, 988], .09); }
    knit(amount) { this.tone([300 + amount * 260, 340 + amount * 260], .05, { type: "triangle", volume: .07 }); }
    slurp() { this.breath(.35, 0, 1500, .2); this.tone([420, 900], .3, { volume: .07, delay: .05 }); }
    dizzy() { this.tone([620, 760, 560, 690, 480, 590, 380], 1.2, { volume: .08, soft: .05 }); }
    caught() { this.tone([240, 180], .14, { type: "triangle", volume: .2 }); this.sparkle([523, 659, 880], .1); }
    puff() { this.breath(.3, 0, 900, .2); this.sparkle([659, 880, 1175], .08); }

    sparkle(pitches, gap = .11, volume = .09) {
        pitches.forEach((pitch, i) => {
            this.tone([pitch, pitch], 1.1, { volume, delay: i * gap });
            this.tone([pitch * 2, pitch * 2], .5, { volume: volume * .3, delay: i * gap });
        });
    }

    chord() { [262, 330, 392, 494, 659].forEach((pitch, i) => this.tone([pitch, pitch], 5, { volume: .07, delay: i * .14, soft: 1 })); }

    /** A slow music box underneath. The mood picks its notes; "hush" is silence. */
    music() {
        if (!this.context || this.mood === "hush" || this.context.currentTime < this.noteAt) return;
        const tunes = {
            night: [392, 0, 587, 494, 0, 440, 0, 0, 330, 0, 494, 392, 0, 0, 0, 0],
            day: [523, 659, 0, 784, 659, 0, 587, 0, 440, 523, 0, 659, 587, 0, 0, 0],
            awe: [349, 440, 523, 659, 784, 659, 523, 440, 392, 494, 587, 784, 880, 784, 587, 494],
        };
        const bass = { night: [196, 165], day: [262, 220], awe: [175, 196] };
        const tune = tunes[this.mood], pitch = tune[this.step % 16];
        const volume = this.mood === "awe" ? .055 : .032;
        if (pitch) this.sparkle([pitch], 0, volume);
        if (this.step % 8 === 0) this.tone([bass[this.mood][this.step / 8 % 2]], 3, { volume: volume * 1.3, soft: .3 });
        this.step++;
        this.noteAt = this.context.currentTime + (this.mood === "awe" ? .3 : .42);
    }
}
