// A clumsy keyboard player: on/off keys, 130 ms reaction, brakes late. Checks that every car stays drivable for people.
import fs from 'node:fs'
import { Track } from '../src/sim/track.js'; import { Vehicle } from '../src/sim/vehicle.js'; import { Driver } from '../src/sim/ai.js'; import { SPECS } from '../src/data/specs.js'; import { grips } from '../src/game/field.js'
export function keys(T, spec, { react = .13, brakeAt = .9, tc = .55 } = {}) {
  const c = new Vehicle(spec, T, { tc, ...grips(T.env) }); c.place(T.L - 5, 0); const d = new Driver(c, .9); d.go = true
  const dt = 1 / 120, hist = []; let t = 0, off = 0, hits = 0, spins = 0, spun = false, crossed = 0, t0 = 0, out = [], last = c.q.s
  const cur = { steer: 0, throttle: 0, brake: 0, hand: 0, analog: false }
  while (t < 420) {
    const o = d.step(dt); hist.push({ ...o }); const h = hist.length > react / dt ? hist.shift() : o
    cur.steer = Math.abs(h.steer - c.steer) < .10 && Math.abs(h.steer) > .06 ? Math.sign(h.steer) * (Math.abs(c.steer) < Math.abs(h.steer) ? 1 : 0) : (h.steer > c.steer + .08 ? 1 : h.steer < c.steer - .08 ? -1 : 0)
    cur.brake = h.brake > .25 ? brakeAt : 0; cur.throttle = cur.brake ? 0 : h.throttle > .35 ? 1 : 0; cur.reverse = h.reverse
    c.newHit = 0; c.step(dt, cur); t += dt; if (c.offroad) off += dt; if (c.newHit > 1.5) hits++
    if (Math.abs(c.beta) > .9 && c.speed > 5) { if (!spun) spins++; spun = true } else if (Math.abs(c.beta) < .2) spun = false
    if (!Number.isFinite(c.x)) return { nan: true }
    if (last > T.L * .8 && c.q.s < T.L * .2) { crossed++; if (crossed > 1) out.push(t - t0); t0 = t; if (crossed > 2) break }
    last = c.q.s
  }
  return { lap: out.at(-1), off, hits, spins }
}
if (process.argv[1].endsWith('keys.mjs')) for (const n of process.argv[2] ? [process.argv[2]] : ['kiefernring', 'yorugawa', 'sannita', 'stillwald', 'tharwan', 'vaufagne', 'presque']) {
  const T = new Track(JSON.parse(fs.readFileSync(new URL(`../public/assets/${n}.track.json`, import.meta.url))))
  for (const c of process.argv.length > 3 ? process.argv.slice(3) : Object.keys(SPECS)) { const r = keys(T, SPECS[c]); console.log(n.padEnd(12), c.padEnd(11), 'lap', r.lap?.toFixed(1), 'off', r.off?.toFixed(1), 'hits', r.hits, 'spins', r.spins, r.nan ? 'NaN' : '') }
}
