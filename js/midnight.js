// The poem stays closed until the clock hits twelve.

const OPENS_AT = Date.parse("2027-01-01T00:00:00+08:00");      // midnight in the Philippines

const CLOCK_FACE = {                                            // drawn by hand, so a 5 never looks like an 8
    0: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    1: ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    2: [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    3: [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    4: ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    5: ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    6: [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    7: ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    8: [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    9: [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ":": [".", ".", "#", ".", "#", ".", "."],
};

class Midnight {
    constructor(opensAt) {
        this.opensAt = opensAt;
        this.correction = 0;         // how far this phone's clock is off, in milliseconds
        // add ?early to the address to look before midnight
        this.early = new URLSearchParams(location.search).has("early");
    }

    /** Milliseconds to go. Zero once it is time, and from then on. */
    get left() {
        return this.early ? 0 : Math.max(0, this.opensAt - Date.now() - this.correction);
    }

    /** Asks the website what time it is, in case this phone's clock is wrong. Small differences are left alone. */
    async checkClock() {
        try {
            const asked = Date.now();
            const answer = await fetch(`art/icon.png?${asked}`, { method: "HEAD", cache: "no-store", signal: AbortSignal.timeout(2500) });
            const difference = Date.parse(answer.headers.get("date")) - (asked + Date.now()) / 2;
            if (Math.abs(difference) > 60000) this.correction = difference;
        } catch { /* offline, or opened as a file: this phone's own clock will do */ }
    }

    /** What is left as "04:16:09". It reaches 00:00:00 only when it is really time. */
    get clock() {
        const seconds = Math.ceil(this.left / 1000);
        return [seconds / 3600, seconds / 60 % 60, seconds % 60].map(part => String(Math.floor(part)).padStart(2, "0")).join(":");
    }

    /** The clock as one little pixel picture. */
    get picture() {
        let left = 0, squares = "";
        for (const sign of this.clock) {
            const rows = CLOCK_FACE[sign];
            rows.forEach((row, y) => [...row].forEach((pixel, x) => { if (pixel === "#") squares += `M${left + x} ${y}h1v1h-1z`; }));
            left += rows[0].length + 1;
        }
        return `<svg viewBox="0 0 ${left - 1} 7" shape-rendering="crispEdges"><path d="${squares}"/></svg>`;
    }

    /** The same for a screen reader, which should not hear every second. */
    get spoken() {
        const minutes = Math.ceil(this.left / 60000);
        return `${Math.floor(minutes / 60)} hours ${minutes % 60} minutes`;
    }
}
