// Flying-lap harness: node test/lap.mjs [track] [cars...]
import fs from 'node:fs'
import { Track } from '../src/sim/track.js'; import { Vehicle } from '../src/sim/vehicle.js'; import { Driver } from '../src/sim/ai.js'; import { SPECS } from '../src/data/specs.js'; import { grips } from '../src/game/field.js'
const load = n => new Track(JSON.parse(fs.readFileSync(new URL(`../public/assets/${n}.track.json`, import.meta.url))))
export function lap(T, spec, skill = .97, mods = {}, wet = 1, laps = 1) {
  const g = grips(T.env), c = new Vehicle(spec, T, { ...g, wet: g.wet * wet, ai: true }); Object.assign(c.mods, mods); c.place(T.L - 5, 0); const d = new Driver(c, skill); d.go = true
  const dt = 1 / 120; let t = 0, crossed = 0, last = c.q.s, t0 = 0, vmax = 0, off = 0, hits = 0, z100 = 0, maxB = 0; const out = []
  while (t < 260 * (laps + 1)) {
    c.newHit = 0; c.step(dt, d.step(dt)); t += dt; vmax = Math.max(vmax, c.speed); if (c.offroad) off += dt; if (c.newHit > 1) hits++; if (!z100 && c.speed > 27.8) z100 = t; maxB = Math.max(maxB, Math.abs(c.beta))
    if (last > T.L * .8 && c.q.s < T.L * .2) { crossed++; if (crossed > 1) out.push(t - t0); t0 = t; if (crossed > laps + 1) break }
    last = c.q.s
  }
  return { lap: out.at(-1), vmax: vmax * 3.6, off, hits, z100, maxB: maxB * 57.3, x: c.x }
}
if (process.argv[1].endsWith('lap.mjs')) {
  const names = process.argv[2] ? [process.argv[2]] : ['kiefernring', 'yorugawa', 'sannita', 'stillwald', 'tharwan', 'vaufagne', 'presque']; const cars = process.argv.slice(3).length ? process.argv.slice(3) : Object.keys(SPECS)
  for (const n of names) { const T = load(n); for (const c of cars) { const r = lap(T, SPECS[c]); console.log(n.padEnd(12), c.padEnd(11), 'lap', r.lap?.toFixed(1), 'vmax', r.vmax.toFixed(0), '0-100', r.z100.toFixed(1), 'off', r.off.toFixed(1), 'hits', r.hits, 'slide', r.maxB.toFixed(0)) } }
}
