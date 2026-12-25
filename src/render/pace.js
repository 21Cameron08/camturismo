// Automatic picture quality: hold 60 pictures a second by drawing slightly fewer pixels, in steps too small to notice one by one.
// A step has to prove itself. If fewer pixels do not make it faster (a screen that only shows 50 a second, a laptop saving its battery), the full picture is put back.
export const RUNGS = [ // k: share of the full width and height; msaa: samples per pixel for smooth edges; cost: roughly, next to the first
  { k: 1, msaa: 4, cost: 1 }, { k: .90, msaa: 4, cost: .81 }, { k: .82, msaa: 4, cost: .67 }, { k: .76, msaa: 2, cost: .50 }, { k: .68, msaa: 2, cost: .40 }, { k: .62, msaa: 0, cost: .29 }, { k: .54, msaa: 0, cost: .22 },
]
const N = 90, SLOW = 1 / 55.5, WANT = 1 / 64, REST = 20
export class Pace {
  constructor() { this.rung = 0; this.sure = 0; this.held = 0; this.key = null; this.seen = new Map(); this.heavy = false; this.clear(60) }
  clear(rest = REST) { this.long = 0; this.rest = rest; this.n = 0; this.sum = 0; this.sq = 0 }
  // each circuit, and the museum, finds its own step; a new one starts a step better than the last
  enter(key) { if (key === this.key) return this.clear(60); if (this.key != null) this.seen.set(this.key, this.rung); this.rung = this.seen.get(key) ?? Math.max(0, this.rung - 1); this.key = key; this.sure = this.rung; this.old = null; this.poor = 0; this.held = 0; this.clear(60) }
  // one picture took dt seconds. Returns true when the step has changed
  frame(dt) {
    dt = Math.min(dt, .5); if (dt >= .1) { if (++this.long < 8) return false } else this.long = 0 // one long stop says nothing about the machine, eight in a row do
    if (this.rest > 0) { this.rest--; return false }
    this.n++; this.sum += dt; this.sq += dt * dt; if (this.n < N && !(this.sum > 2.5 && this.n > 19)) return false
    const m = this.sum / this.n, spread = Math.sqrt(Math.max(0, this.sq / this.n - m * m)) / m; this.clear(0)
    if (this.old != null) { // did the last step help?
      if (m > this.old * .955) { if (++this.poor >= 2) { this.held = m; this.old = null; this.poor = 0; this.heavy ||= m > .022 && spread > .12; const was = this.rung; this.rung = this.sure; if (this.rung !== was) { this.clear(); return true } return false } }
      else { this.poor = 0; this.sure = this.rung; this.old = null }
    }
    if (m <= SLOW) { this.old = null; this.poor = 0; this.sure = this.rung; return false }
    if (this.held) { if (m < this.held * 1.25) return false; this.held = 0 }
    if (this.rung === RUNGS.length - 1) { this.heavy ||= m > .022; this.old = null; return false }
    const to = RUNGS[this.rung].cost * WANT / m; let r = this.rung + 1; while (r < this.rung + 2 && r < RUNGS.length - 1 && RUNGS[r].cost > to) r++
    this.old ??= m; this.rung = r; this.clear(); return true
  }
}
