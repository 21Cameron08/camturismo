// The auction room: open outcry with rivals who have budgets, habits and opinions.
import { BIDDERS } from '../data/stories.js'
import { rng } from './state.js'
const nice = v => { const p = Math.pow(10, Math.max(3, Math.floor(Math.log10(v)) - 1)); return Math.round(v / p * 2) / 2 * p }
export class Auction {
  constructor(price, estimate, seed, { friend = false } = {}) {
    const r = this.r = rng(seed); this.estimate = estimate; this.price = nice(estimate * .42); this.leader = null; this.t = 0; this.over = false; this.said = 0; this.log = []
    const L = BIDDERS.map((b, i) => [r(), i]).sort((a, b) => a[0] - b[0]).slice(0, 4)
    this.rivals = L.map(([, i], k) => ({ name: BIDDERS[i][0], note: BIDDERS[i][1], max: price * (k === 0 ? .84 + .24 * r() : .52 + .34 * r()) * (friend ? .92 : 1), eager: .5 + r() * .5, next: 1 + r() * 2.5 }))
  }
  get step_() { return Math.max(1000, nice(this.estimate * (this.price < this.estimate * .8 ? .05 : .035))) }
  get ask() { return this.leader === null ? this.price : this.price + this.step_ }
  bid(who = 'You') { if (this.over || this.leader === who) return false; this.price = this.ask; this.leader = who; this.t = 0; this.said = 0; this.log.unshift([who, this.price]); for (const v of this.rivals) v.next = .7 + this.r() * 3.6 / v.eager * (this.price > v.max * .85 ? 1.35 : 1); return true }
  // returns 'bid' | 'once' | 'twice' | 'sold' | null
  step(dt) {
    if (this.over) return null; this.t += dt
    for (const v of this.rivals) { if (v.out || v.name === this.leader) continue; if (this.ask > v.max) { v.out = true; continue } if (this.t > v.next) { this.bid(v.name); return 'bid' } }
    if (this.t > 3.6 && this.said === 0) { this.said = 1; return 'once' } if (this.t > 5.6 && this.said === 1) { this.said = 2; return 'twice' } if (this.t > 7.8 && this.said === 2) { this.over = true; return 'sold' } return null
  }
}
