// Where on a car a part is, so that the camera can go and look at it: the middle of it, how far it spreads, and which way it faces.
import { apart, SOLIDX } from './carkit.js'
const KIND = { Paint: 'paint', Paint2: 'paint2', Glass: 'glass', PaintW: 'rim' }
export function spotOf(kit, mats) {
  const memo = kit.spots ||= new Map(), key = mats.join(); if (memo.has(key)) return memo.get(key); const nodes = apart(kit), T = [], ids = new Set(mats.map(m => SOLIDX.indexOf(m)).filter(i => i >= 0)), F = kit.meta.axles.find(a => a.kit === 'F'), R = kit.meta.axles.find(a => a.kit === 'R')
  const take = (g, at, ok) => { const P = g.attributes.position.array, N = g.attributes.normal.array, I = g.index.array, info = g.attributes.info.array; for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3; if (ok && !ok(info[I[t] * 2])) continue
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], ar = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) / 2; if (ar) T.push([(P[a] + P[b] + P[c]) / 3 + at[0], (P[a + 1] + P[b + 1] + P[c + 1]) / 3 + at[1], (P[a + 2] + P[b + 2] + P[c + 2]) / 3 + at[2], ar, N[a], N[a + 1], N[a + 2]]) } }
  for (const n in nodes) {
    if (n === 'driver') continue; const wheel = /^(wheel|caliper)_([FR])/.exec(n), ax = wheel && (wheel[2] === 'F' ? F : R), at = ax ? [ax.y, ax.r, ax.x] : [0, 0, 0]
    for (const m of mats) { const k = KIND[m]; if (k === 'rim') { if (wheel) for (const q of ['paint', 'paint2']) if (nodes[n][q]) take(nodes[n][q], at) } else if (k && nodes[n][k] && !(wheel && k !== 'glass')) take(nodes[n][k], at) } if (ids.size && nodes[n].solid) take(nodes[n].solid, at, i => ids.has(i))
  }
  if (!T.length) { memo.set(key, null); return null }
  // the left half stands for both; what sits on one side only is looked at on that side
  const L = T.filter(t => t[0] >= -.02), side = L.reduce((a, t) => a + t[3], 0) > T.reduce((a, t) => a + t[3], 0) * .35 ? 1 : -1, half = side > 0 ? L : T.filter(t => t[0] < .02); let H = half, A = 0; const all = half.reduce((a, t) => a + t[3], 0)
  // small things in several places (hubs, tyre letters, an exhaust and a lamp ring): go to the place that has the most of it, the front one if they are equal
  { const m = [0, 1, 2].map(j => half.reduce((a, t) => a + t[j] * t[3], 0) / all), far = Math.sqrt(half.reduce((a, t) => a + t[3] * ((t[0] - m[0]) ** 2 + (t[1] - m[1]) ** 2 + (t[2] - m[2]) ** 2), 0) / all)
    if (far > .72 && all < 1.7) { const cell = new Map(); for (const t of half) { const k = Math.round(t[1] / .5) * 100 + Math.round(t[2] / .5); let q = cell.get(k); if (!q) cell.set(k, q = [0, 0, 0, 0]); q[3] += t[3]; for (let j = 0; j < 3; j++) q[j] += t[j] * t[3] } let best = null, bs = 0; for (const q of cell.values()) { const c = q.slice(0, 3).map(v => v / q[3]); let w = 0; for (const t of half) if ((t[1] - c[1]) ** 2 + (t[2] - c[2]) ** 2 < .2) w += t[3]; w *= 1 + .08 * c[2]; if (w > bs) { bs = w; best = c } } H = half.filter(t => (t[1] - best[1]) ** 2 + (t[2] - best[2]) ** 2 < .2) } } const c = [0, 0, 0], n = [0, 0, 0]; for (const t of H) { A += t[3]; for (let j = 0; j < 3; j++) { c[j] += t[j] * t[3]; n[j] += t[4 + j] * t[3] } } for (let j = 0; j < 3; j++) { c[j] /= A; n[j] /= A }
  let s = 0; for (const t of H) s += t[3] * ((t[0] - c[0]) ** 2 + (t[1] - c[1]) ** 2 + (t[2] - c[2]) ** 2); const o = { c, r: Math.sqrt(s / A), n, side, area: A }; memo.set(key, o); return o
}
