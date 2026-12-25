// The Turismo map: a small night model of the real circuits, their buildings and trees. node tools/worldmap.mjs
import fs from 'node:fs'
const A = new URL('../public/assets/', import.meta.url), rd = t => JSON.parse(fs.readFileSync(new URL(t + '.track.json', A)))
// where each circuit sits on the map: centre x, centre z, scale. The sea is towards the viewer (+z)
const PLACE = { sannita: [-10.25, 1.4, .0074], yorugawa: [10.9, 1.4, .0088], kiefernring: [.4, -8.4, .0098], stillwald: [-11.6, -8.7, .0070], tharwan: [11.3, -9.0, .0067], vaufagne: [-6.05, -3.45, .0048], presque: [7.95, -3.02, .0051] }, UP = 1.3, LIFT = .17
const X0 = -24, X1 = 24, Z0 = -19, Z1 = 9, W = 288, H = 168, cx = x => (x - X0) / (X1 - X0) * (W - 1), cz = z => (z - Z0) / (Z1 - Z0) * (H - 1)
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, lerp = (a, b, t) => a + (b - a) * t
const hsh = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s) }, vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = sm(0, 1, x - i), g = sm(0, 1, y - j); return lerp(lerp(hsh(i, j), hsh(i + 1, j), f), lerp(hsh(i, j + 1), hsh(i + 1, j + 1), f), g) }, fbm = (x, y) => vn(x, y) * .5 + vn(x * 2.1 + 9, y * 2.1) * .3 + vn(x * 4.3, y * 4.3 + 5) * .2
const COAST = [[-24, 3.1], [-19.6, 3.9], [-18.2, 4.25], [-15, 4.35], [-14, 3.75], [-7.4, 3.72], [-5.6, 4.3], [-3, 4.95], [3.6, 4.95], [6, 4.7], [16, 4.65], [19, 4.2], [24, 3.2]]
const coast = x => { let i = 0; while (i < COAST.length - 2 && x > COAST[i + 1][0]) i++; const [a, p] = COAST[i], [b, q] = COAST[i + 1]; return lerp(p, q, sm(0, 1, (x - a) / (b - a))) + (fbm(x * 1.7, 3) - .5) * .28 }
const num = new Float64Array(W * H), den = new Float64Array(W * H), SKIP = /person|skier|icehut|mast|gozzo|yacht|launch|beacon|gull|tank|pillar|pylon|crane|cont|gantry|ombra|lettino|kayak/
const out = { b: [X0, X1, Z0, Z1, W, H], place: PLACE, road: {}, hall: null, tree: [], city: [], house: [], brick: [], el: [], lamp: [] }
const r3 = v => Math.round(v * 1000) / 1000, r2 = v => Math.round(v * 100) / 100
for (const t in PLACE) {
  const d = rd(t), [ox, oz, s] = PLACE[t], P = (x, y, z = 0) => [ox + x * s, oz - y * s, LIFT + z * s * UP], put = (x, z, h, w) => { const i = Math.round(cx(x)), j = Math.round(cz(z)); if (i >= 0 && j >= 0 && i < W && j < H) { num[j * W + i] += h * w; den[j * W + i] += w } }
  if (t === 'tharwan') { // one flat floor under a roof, with the levels drawn taller than they are so that the crossings can be seen
    const h = out.hall = [ox - 416 * s, ox + 440 * s, oz - 286 * s, oz + 326 * s].map(r3), Q = i => [ox + d.x[i] * s, oz - d.y[i] * s, LIFT + .02 + Math.max(0, d.z[i]) * s * 3.6].map(r3); for (let x = h[0] - .3; x < h[1] + .3; x += .08) for (let z = h[2] - .3; z < h[3] + .3; z += .08) put(x, z, LIFT, 6); out.road[t] = []; for (let i = 0; i < d.n; i += 4) out.road[t].push(Q(i))
    for (let i = 0; i < 260; i++) { const x = lerp(h[0] - 2.2, h[1] + 1.2, hsh(i, 3)), z = lerp(h[2] - .6, h[3] + 1.5, hsh(i, 8)); if (x > h[0] - .22 && x < h[1] + .22 && z > h[2] - .2 && z < h[3] + .22) continue; if (fbm(x * 1.6, z * 1.6) > .50 || hsh(i, 5) < .12) out.tree.push([r2(x), r2(z), r2(.8 + hsh(i, 9) * .5), 6]) } continue }
  for (let i = 0; i < d.n; i++) { const [x, z, h] = P(d.x[i], d.y[i], d.z[i]); put(x, z, h, 6) } out.road[t] = []; for (let i = 0; i < d.n; i += 4) out.road[t].push(P(d.x[i], d.y[i], d.z[i]).map(r3))
  for (const k in d.inst) if (!SKIP.test(k)) for (const q of d.inst[k]) { const [x, z, h] = P(q[0], q[1], q[2]); put(x, z, h, 1) }
  const take = (re, keep, kind) => { let n = 0; for (const k in d.inst) if (re.test(k)) for (const q of d.inst[k]) if (hsh(n++, kind * 7 + 1) < keep) { const [x, z] = P(q[0], q[1]); out.tree.push([r2(x), r2(z), r2(q[4] || 1), kind]) } }
  if (t === 'kiefernring') { take(/spruce/, .27, 0); take(/birch/, .5, 1) } if (t === 'sannita') { take(/cypress/, .9, 2); take(/pine/, .5, 3); take(/olive|lemon/, .26, 4); for (const k in d.inst) if (/^casa/.test(k)) for (const q of d.inst[k]) { const [x, z] = P(q[0], q[1]); out.house.push([r3(x), r3(z), r2(q[3]), +k.slice(4)]) } }
  if (t === 'stillwald') { take(/tanne/, .07, 5); for (const k in d.inst) if (/^chalet/.test(k)) for (const q of d.inst[k]) { const [x, z] = P(q[0], q[1]); out.house.push([r3(x), r3(z), r2(q[3]), +k.slice(6)]) } }
  if (t === 'vaufagne') { take(/hetre|bouleau/, .11, 7); take(/spruce/, .10, 0); for (const k in d.inst) if (/^maison/.test(k)) for (const q of d.inst[k]) { const [x, z] = P(q[0], q[1]); if (hsh(q[0], q[1]) < .55) out.house.push([r3(x), r3(z), r2(q[3]), 7]) } }
  if (t === 'yorugawa') for (const b of d.buildings) { const [x, z] = P(b[0], b[1], b[2]); if (Math.hypot((x - 7.95) / 1.35, z + 3.8) < 2.15 && z < -2.0) continue; out.city.push([r3(x), r3(z), r3(b[4] * s), r3(b[5] * s), r3(b[6] * s * 1.15), r2(b[3]), b[7]]); put(x, z, LIFT + b[2] * s * UP, 1) }
}
{ // the lake city: every building near the circuit, the railway over Market Street, and the river, dug out so that the water shows
  const d = rd('presque'), [ox, oz, s] = PLACE.presque, P = (x, y) => [ox + x * s, oz - y * s], near = (x, y) => { let b = 1e9; for (let i = 0; i < d.n; i += 6) b = Math.min(b, Math.hypot(d.x[i] - x, d.y[i] - y)); return b }
  const add = (x, y, w, l, h, a, k) => { const [u, v] = P(x, y), m = near(x, y); if (v < -5.55 || m < 19 + Math.max(w, l) * .5 || Math.abs(x - 62) < 27 + w * .5 || m > 260 || (m > 120 && hsh(x, y) < (m - 120) / 170)) return; out.brick.push([r3(u), r3(v), r3(w * s), r3(l * s), r3(h * s), r2(a), k]) }
  for (const [x, y, , w, l, h, k] of d.buildings) add(x, y, w, l, h, 0, k); for (const k in d.block) for (const q of d.inst[k] || []) add(q[0], q[1], d.block[k][1], d.block[k][2], d.block[k][0] * (q[5] || 1), q[3], 5 + (hsh(q[0], q[1]) * 3 | 0))
  for (const [x, y] of d.el) { const [u, v] = P(x, y); if (u > 5.0 && v > -5.6) out.el.push([r3(u), r3(v)]) }
}
{ const [ox, oz, s] = PLACE.presque; out.river = [r3(ox + 62 * s), -5.75, r3(oz + .62)] }
const LAKE = (x, z, n) => sm(1.12, .80, Math.hypot((x - 8.5) / 2.5, (z + 5.95) / .50) + (n - .5) * .45)
const blur = (a, r) => { const t = new Float64Array(a.length); for (let j = 0; j < H; j++) { let s = 0; for (let i = -r; i < W; i++) { if (i + r < W) s += a[j * W + i + r]; if (i - r - 1 >= 0) s -= a[j * W + i - r - 1]; if (i >= 0) t[j * W + i] = s } } for (let i = 0; i < W; i++) { let s = 0; for (let j = -r; j < H; j++) { if (j + r < H) s += t[(j + r) * W + i]; if (j - r - 1 >= 0) s -= t[(j - r - 1) * W + i]; if (j >= 0) a[j * W + i] = s / ((2 * r + 1) ** 2) } } }
for (let k = 0; k < 3; k++) { blur(num, 2); blur(den, 2) }
const hgt = new Int16Array(W * H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
  const x = lerp(X0, X1, i / (W - 1)), z = lerp(Z0, Z1, j / (H - 1)), n = fbm(x * .42 + 20, z * .42 + 11), ridge = 1 - Math.abs(2 * vn(x * .30 + 4, z * .30) - 1), north = sm(-3, -15, z), side = sm(13, 22, Math.abs(x)); let base = .22 + (n * .55 + ridge * 1.5) * (north * 1.25 + side * .5) + n * .3 * sm(3.5, 6, Math.abs(x)) * .8 + (ridge * 2.6 + fbm(x * .9, z * .9) * 1.6) * sm(-4.5, -8.5, x) * sm(-11.3, -15, z) // the Alps
  const sand = sm(6.2, 8.2, x + (n - .5) * 1.6) * sm(-5.6, -6.9, z + (n - .5) * 1.0), dune = 1 - Math.abs(2 * vn(x * .55 + z * .35 + 31, z * 1.15 - x * .3) - 1); base = lerp(base, .16 + dune * dune * .55 + fbm(x * 2, z * 2) * .06 + sm(-12.5, -17, z) * dune * .7, sand)
  const e = .010; let h = (num[j * W + i] + base * e) / (den[j * W + i] + e); const c = sm(5.0, 3.6, Math.hypot(x / 1.18, z - 1.6)); h = lerp(h, .24, c); h = lerp(h, .17, sm(2.9, 2.0, Math.hypot((x - 8.1) / 1.15, z + 3.7))); h = lerp(Math.max(h, .13), -.5, LAKE(x, z, n)); h = lerp(h, -.7, sm(coast(x), coast(x) + .42, z)); hgt[j * W + i] = Math.round(h * 1000) }
out.h = Buffer.from(hgt.buffer).toString('base64')
fs.writeFileSync(new URL('worldmap.json', A), JSON.stringify(out)); console.log('worldmap.json', (JSON.stringify(out).length / 1024 | 0) + ' KB', 'trees', out.tree.length, 'city', out.city.length, 'houses', out.house.length)
