// How a car stands on the road. The handling treats the car as one point; what one sees is a body on springs with
// each tyre resting on its own patch of ground: up on a kerb, down on the verge, over a crest or through a dip.
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => v < a ? a : v > b ? b : v
export const BUMP = .055, DROOP = .07 // how far a wheel may rise into its arch or hang below it, metres
// st keeps: y, sl, bk (body plane), up[] (each wheel above that plane; axle by axle, left then right)
export function stand(T, v, axles, st, dt) {
  const n = axles.length * 2, up = st.up ||= new Float32Array(n), g = st.g ||= new Float32Array(n * 3), first = !dt || st.y == null, e = first ? 1 : 1 - Math.exp(-dt * 26)
  const s = Math.sin(v.yaw), k = Math.cos(v.yaw), hint = v.q.i, lift = v.air ? Math.max(0, v.y - T.height(v.q) - .05) : 0
  let bk = st.bk || 0, sl = st.sl || 0; const cb = Math.cos(bk), cs = Math.cos(sl); if (st.o == null) st.o = 0
  for (let a = 0, i = 0; a < axles.length; a++) for (let sd = 1; sd > -2; sd -= 2) for (let o = -1; o < 2; o++, i++) { // inner edge, middle and outer edge of every tyre
    const A = axles[a], lx = (A.y * sd + o * A.w * .5) * cb, lz = A.x * cs; g[i] = T.touch(v.x + lx * k + lz * s, v.z - lx * s + lz * k, hint)
  }
  // the plane the body wants: the best fit through the tyres
  let m = 0, mz = 0; for (let a = 0; a < axles.length; a++) { m += g[a * 6 + 1] + g[a * 6 + 4]; mz += axles[a].x * 2 } m /= n; mz /= n
  let xx = 0, xg = 0, zz = 0, zg = 0; for (let a = 0; a < axles.length; a++) { const A = axles[a], L = g[a * 6 + 1], R = g[a * 6 + 4], z = A.x - mz; xx += 2 * A.y * A.y; xg += A.y * (L - R); zz += 2 * z * z; zg += z * (L + R - 2 * m) }
  let tb = Math.atan(xg / xx), ts = Math.atan(zg / zz)
  if (lift > 0) { ts = clamp(v.vy / Math.max(v.speed, 8), -.2, .2); tb = bk; sl = lerp(sl, ts, first ? 1 : .04) } else { sl = lerp(sl, ts, e); bk = lerp(bk, tb, e) }
  // kerbs and dips reach the body through the springs; the road itself does not lag
  const hc = T.touch(v.x, v.z, hint), want = m - mz * Math.tan(sl) - hc; st.o = lerp(st.o, want, e); let y = hc + st.o + lift
  const tb1 = Math.tan(bk), ts1 = Math.tan(sl); let push = 0
  for (let i = 0; i < n; i++) {
    const A = axles[i >> 1], sd = i & 1 ? -1 : 1, h = A.w * .5 * tb1, c = Math.max(g[i * 3] + h, g[i * 3 + 1], g[i * 3 + 2] - h) - A.y * sd * tb1 - A.x * ts1 - y
    up[i] = c; if (c - BUMP > push) push = c - BUMP
  }
  y += push; for (let i = 0; i < n; i++) up[i] = Math.max(up[i] - push, -DROOP)
  st.y = y; st.sl = sl; st.bk = bk; return st
}

// What a body allows, read once from its own mesh (triangles as [x left, y up, z forward]): how far each axle may rise before the tyre
// would show through the wing, and the lowest points of the body, which must stay off the road however it leans.
export function measure(tris, axles) {
  const travel = axles.map(a => {
    const x0 = a.y - a.w * .5, x1 = a.y + a.w * .5, z0 = a.x - a.r, z1 = a.x + a.r, N = []; let room = 1
    for (const t of tris) if ((t[1] > a.r || t[4] > a.r || t[7] > a.r) && Math.max(t[0], t[3], t[6]) > x0 && Math.min(t[0], t[3], t[6]) < x1 && Math.max(t[2], t[5], t[8]) > z0 && Math.min(t[2], t[5], t[8]) < z1) N.push(t)
    for (const o of [0, .25, .46]) for (let k = -5; k < 6; k++) {
      const x = a.y + o * a.w, z = a.x + k * a.r * .15, top = a.r + Math.sqrt(a.r * a.r - (z - a.x) ** 2); let hi = -9
      for (const t of N) { const e = t[5] - t[8], b = t[6] - t[3], c = t[0] - t[6], d = t[2] - t[8], D = e * c + b * d; if (Math.abs(D) < 1e-10) continue; const u = (e * (x - t[6]) + b * (z - t[8])) / D, v = (c * (z - t[8]) - d * (x - t[6])) / D; if (u < 0 || v < 0 || u + v > 1) continue; const y = u * t[1] + v * t[4] + (1 - u - v) * t[7]; if (y > top - .06) hi = Math.max(hi, y - top) }
      if (hi > -9) room = Math.min(room, hi)
    }
    return clamp(room, .08, .16)
  })
  const low = new Set(), C = new Map() // lowest corner in every few centimetres of underside, then the ones that matter when it leans
  for (const t of tris) for (let k = 0; k < 9; k += 3) if (t[k + 1] < .5) { const c = Math.round(t[k] / .05) * 1000 + Math.round(t[k + 2] / .05), o = C.get(c); if (!o || t[k + 1] < o[1]) C.set(c, [t[k], t[k + 1], t[k + 2]]) }
  const P = [...C.values()]
  for (let r = -4; r < 5; r++) for (let q = -3; q < 4; q++) { let best = null, m = 9; for (const p of P) { const h = p[1] + p[0] * r * .06 - p[2] * q * .04; if (h < m) { m = h; best = p } } if (best) low.add(best) }
  return { travel, low: [...low] }
}
// Suspension stops: the lean asked for by the springs, faded out as a tyre nears its wing or the body nears the road
export function lean(v, axles, st, fit) {
  let q = 0; const at = (x, z) => v.heave + x * v.roll - z * v.pitch
  axles.forEach((a, i) => { for (let k = 0; k < 2; k++) q = Math.max(q, -at(k ? -a.y : a.y, a.x) / Math.max(fit.travel[i] - st.up[i * 2 + k], .02)) })
  for (const p of fit.low) q = Math.max(q, -at(p[0], p[2]) / (p[1] - Math.min(.015, p[1] * .5)))
  const f = q > .6 ? (.6 + .4 * Math.tanh((q - .6) / .4)) / q : 1; st.roll = v.roll * f; st.pitch = v.pitch * f; st.heave = v.heave * f; return st
}
