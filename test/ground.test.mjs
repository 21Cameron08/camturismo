// Every car on every track, driven cleanly and then badly: no tyre may go into the ground as it is drawn, and no body into the road.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer'
import { Track, Land } from '../src/sim/track.js'; import { Vehicle } from '../src/sim/vehicle.js'; import { Driver } from '../src/sim/ai.js'; import { stand, lean, measure } from '../src/sim/stance.js'; import { SPECS } from '../src/data/specs.js'
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), at = f => new URL('../public/assets/' + f, import.meta.url), json = f => JSON.parse(fs.readFileSync(at(f)))
const soup = (doc, want) => { // triangles of the wanted nodes, nine numbers each
  const out = {}; const walk = (n, name) => { const m = n.getMesh(), W = n.getWorldMatrix(); if (m) for (const p of m.listPrimitives()) { const P = p.getAttribute('POSITION'), I = p.getIndices(), v = [], T = out[name] ||= []; for (let i = 0; i < P.getCount(); i++) { const [x, y, z] = P.getElement(i, []); v.push([W[0] * x + W[4] * y + W[8] * z + W[12], W[1] * x + W[5] * y + W[9] * z + W[13], W[2] * x + W[6] * y + W[10] * z + W[14]]) } for (let i = 0; i < I.getCount(); i += 3) T.push([...v[I.getScalar(i)], ...v[I.getScalar(i + 1)], ...v[I.getScalar(i + 2)]]) } n.listChildren().forEach(c => walk(c, name)) }
  for (const n of doc.getRoot().listNodes()) if (want.includes(n.getName())) walk(n, n.getName()); return out
}
const land = (T, tris) => { const V = tris.flat(); return new Land(T, { count: V.length / 3, getX: i => V[i * 3], getY: i => V[i * 3 + 1], getZ: i => V[i * 3 + 2] }, null) }
const cars = Object.fromEntries(await Promise.all(Object.keys(SPECS).map(async id => { const axles = json(id + '.json').axles; return [id, { axles, fit: measure(soup(await io.readBinary(new Uint8Array(fs.readFileSync(at(id + '.low.glb')))), ['body']).body, axles) }] })))
for (const id of ['kiefernring', 'yorugawa', 'sannita', 'stillwald', 'tharwan', 'vaufagne', 'presque']) test('tyres stay on top of the ground at ' + id, async () => {
  const T = new Track(json(id + '.track.json')), G = soup(await io.readBinary(new Uint8Array(fs.readFileSync(at(id + '.track.glb')))), ['Road', 'Kerb', 'Terrain', 'Stone', 'Matte', 'Timber', 'Apron']); if (G.Terrain) T.land = land(T, G.Terrain); const drawn = land(T, Object.values(G).flat()), q = { i: -1 }
  // the ground beside the road reaches the wall everywhere: no holes to fall into
  for (let i = 0; i < T.n; i++) for (const sg of [1, -1]) for (let d = T.w[i] + .15, b = sg > 0 ? T.bl[i] : T.br[i]; d < b - .2; d += .5) { const x = T.x[i] + T.tz[i] * d * sg, z = T.z[i] - T.tx[i] * d * sg, y = T.touch(x, z, i), e = y - drawn.at(x, z, y); assert.ok(e < .25, `hole ${e.toFixed(2)} m deep at ${(i * T.ds).toFixed(0)} m, ${(d * sg).toFixed(1)} m off the middle`) }
  for (const car in cars) {
    const { axles, fit } = cars[car], v = new Vehicle(SPECS[car], T, { ai: true }), D = new Driver(v, .95, 3), st = {}; v.place(20 + T.L * (Object.keys(cars).indexOf(car) % 5) / 5, 0, 15); D.go = true; stand(T, v, axles, st, 0); let deep = 0, low = 0, n = 0
    for (let f = 0; f < 45 * 60; f++) {
      const t = f / 60, bad = t > 20; for (let h = 0; h < 2; h++) { const i = { ...D.step(1 / 120) }; if (bad) { i.steer = Math.max(-1, Math.min(1, i.steer + (Math.sin(t * .9) * .55 + Math.sin(t * 2.3) * .35) * (t % 11 < 7 ? 1 : .2))); if (t % 13 < .7) i.hand = 1; if (v.speed < 3) { i.throttle = 1; i.brake = 0 } } v.step(1 / 120, i) }
      stand(T, v, axles, st, 1 / 60); lean(v, axles, st, fit); if (v.air || f % 2) continue; n++
      const s = Math.sin(v.yaw), k = Math.cos(v.yaw), cb = Math.cos(st.bk), sb = Math.sin(st.bk), cs = Math.cos(st.sl), ss = Math.sin(st.sl), put = (x, y, z) => { const X = x * cb - y * sb, Y = x * sb + y * cb; return [v.x + X * k + (z * cs - Y * ss) * s, st.y + Y * cs + z * ss, v.z - X * s + (z * cs - Y * ss) * k] }
      axles.forEach((a, i) => { for (const sd of [1, -1]) for (const o of [-.5, 0, .5]) { const [x, y, z] = put(a.y * sd + o * a.w, st.up[i * 2 + (sd > 0 ? 0 : 1)], a.x); T.locate(x, z, (q.i = v.q.i, q)); if (q.d > q.bl - .05 || q.d < .05 - q.br) continue; const g = drawn.at(x, z, y); if (g > y - 1) deep = Math.max(deep, g - y) } })
      if (!bad) for (const p of fit.low) { const h = p[1] + st.heave + p[0] * st.roll - p[2] * st.pitch; if (h < 0) low++ }
    }
    assert.ok(deep < .02, `${car} at ${id}: a tyre ${(deep * 100).toFixed(1)} cm into the ground`); assert.equal(low, 0, `${car} at ${id}: the body leans into the road`)
  }
})
