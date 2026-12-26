// Who is on the grid, in what, and how quick they are today. Shared by the game and the tests.
import { SPECS } from '../data/specs.js'
import { MODELS, EDITIONS, lookData } from '../data/cars.js'
import { DRIVERS } from '../data/events.js'
import { rng } from './state.js'
// what the road does to the tyres: rain takes a little, snow a little more, and driven front wheels win some of the snow back (see Vehicle)
export const grips = (env, weather) => ({ wet: env === 'alpine' ? .90 : weather === 'neon' || weather === 'secondshift' ? .92 : 1, snow: env === 'alpine', local: weather === 'averse' ? .10 : 0 })
export const tuned = (model, t) => ({ ...SPECS[model], mass: SPECS[model].mass * t.mass })
export function makeField(ev, n, seed, myCp = 0) {
  const r = rng(seed), F = ev.field, used = new Set(), out = [], M = [...F.m], shift = myCp ? Math.min(0, myCp - F.cp[1]) * .95 : 0 // a slow entry meets a slightly gentler field
  while (M.length > n) M.splice(Math.floor(r() * M.length), 1) // more entries than places: some stay at home, and not always the same ones
  for (let i = 0; i < n; i++) {
    const model = M[i % M.length], f = 1 - i / (n - 1), cp = Math.max(MODELS[model].cp * (ev.tier ? .94 : .87), F.cp[0] + (F.cp[1] - F.cp[0]) * f + shift), ratio = Math.min(1.28, cp / MODELS[model].cp)
    let d = DRIVERS.map((x, k) => [k, (x[1] === model ? 3 : 0) + r()]).filter(([k]) => !used.has(k)).sort((a, b) => b[1] - a[1])[0][0]; used.add(d); const D = DRIVERS[d], pool = MODELS[model].colours.length
    const special = Object.keys(EDITIONS).filter(k => EDITIONS[k].model === model && EDITIONS[k].kind === 'works'); const id = ev.tier >= 1 && r() < .22 ? special[0] : model
    out.push({ id, model, paint: Math.floor(r() * pool), driver: D[0], note: D[3], cp: Math.round(ratio * MODELS[model].cp), skill: Math.min(.98, F.skill[0] + (F.skill[1] - F.skill[0]) * f + D[2] * .5), mods: { power: Math.pow(ratio, 1.45), grip: Math.pow(ratio, 1.0) }, seed: r() * 9 })
  }
  // everyone within a second a lap of each other, order lightly shuffled
  return out.map(o => [o.cp / 100 + o.skill * 4 + r() * .9, o]).sort((a, b) => b[0] - a[0]).map(x => x[1])
}
export const slot = (T, k, len) => ({ s: T.L - (6 + 9 * k) - .3 - len / 2, d: k % 2 ? -2.9 : 2.9 })
export class Rules { // laps, order, gaps
  constructor(T, cars, laps, rolling = false) { this.T = T; this.cars = cars; this.laps = laps; this.t = 0; this.rolling = rolling; for (const c of cars) { c.prog = c.v.q.s - (c.v.q.s > T.L / 2 ? T.L : 0); c.ls = c.v.q.s; c.lap = 0; c.lapT0 = rolling ? null : 0; c.best = null; c.times = []; c.done = 0 } this.order() }
  step(dt) {
    this.t += dt; const L = this.T.L; let ev = null
    for (const c of this.cars) {
      let ds = c.v.q.s - c.ls; if (ds > L / 2) ds -= L; if (ds < -L / 2) ds += L; c.ls = c.v.q.s; const was = Math.floor(c.prog / L); c.prog += ds; const now = Math.floor(c.prog / L)
      if (now > was && now > (c.line ?? -1)) { c.line = now; const tx = this.t - Math.max(0, c.prog - now * L) / Math.max(5, c.v.speed); if (now === 0) { if (this.rolling) c.lapT0 = tx } else if (!c.done) { const lt = tx - c.lapT0; c.last = lt; c.times.push(lt); if (c.best == null || lt < c.best) { c.best = lt; c.newBest = true } else c.newBest = false; c.lapT0 = tx; if (now >= this.laps) c.done = tx; if (c.me) ev = c.done ? 'finish' : 'lap' } c.lap = now }
    }
    return ev
  }
  order() { this.rank = [...this.cars].sort((a, b) => (a.done && b.done) ? a.done - b.done : a.done ? -1 : b.done ? 1 : b.prog - a.prog); this.rank.forEach((c, i) => { c.pos = i + 1 }); return this.rank }
}
// still air behind the car in front, and, for those with a nose, its scent, which hangs about for longer
export function draft(cars, T) { for (const c of cars) { let f = 0, w = 0; const nose = c.v.spec.nose; for (const o of cars) if (o !== c) { let ds = o.prog - c.prog; ds -= Math.round(ds / T.L) * T.L; if (nose && ds > 3 && ds < 70 && Math.abs(o.v.q.d - c.v.q.d) < 4) w = Math.max(w, Math.min(1, (70 - ds) / 40) * (o.v.spec.boar ? 1 : .62)); if (ds > 3 && ds < 34 && Math.abs(o.v.q.d - c.v.q.d) < 1.7) f = Math.max(f, (1 - ds / 34) * .34 * (o.v.spec.tow || 1) * Math.min(1, c.v.speed / 35)) } c.v.draft += (f - c.v.draft) * .2; if (nose) c.v.trail += (w - c.v.trail) * (w > c.v.trail ? .10 : .035) } }
export const band = (c, me, T) => { const gap = (c.prog - me.prog) / Math.max(18, me.v.speed); return gap > 0 ? 1 - Math.min(1, gap / 9) * .035 : 1 + Math.min(1, -gap / 8) * .022 }
