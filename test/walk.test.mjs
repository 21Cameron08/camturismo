// The museum and the garage on foot: where everything stands, and whether you can get to it.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'
import * as Plan from '../src/game/plan.js'; import * as St from '../src/game/state.js'
import { EDITIONS, IDS, LEGENDS, edition } from '../src/data/cars.js'; import { BRANDS } from '../src/data/brands.js'; import { KEEPSAKES, ABSENT } from '../src/data/keepsakes.js'; import { LETTER, EPILOGUE } from '../src/data/stories.js'
const read = f => JSON.parse(fs.readFileSync(new URL(`../public/assets/${f}`, import.meta.url))), INFO = { museum: read('museum.json'), garage: read('garage.json') }, META = {}; const meta = id => META[EDITIONS[id].model] ||= read(EDITIONS[id].model + '.json'), R = .34
const save = ids => { const S = St.fresh(3); for (const id of ids) { S.owned.push({ id, paint: 0, uid: S.uid++, up: { power: 0, tyres: 0, weight: 0 }, km: 1, cond: 1, wins: 0 }); S.catalogue[id] ||= 1 } S.active = S.owned[0]?.uid || 0; return S }
const SETS = { one: ['hachi'], eight: IDS.slice(0, 8), 'long ones': ['approach', 'uberlaufer', 'fly', 'waldmann', 'homestead', 'poules'], legends: LEGENDS, everything: IDS, 'three of one': ['hachi', 'hachi', 'keiler', 'hachi'] }
const cars = P => P.slots.filter(s => s.uid != null).map(s => { const p = Plan.stand(P, s, meta(s.id)); return { x: p.cx, z: p.cz, yaw: p.yaw, l: p.l, w: p.w, s } })
const corners = c => [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => [c.x + Math.sin(c.yaw) * c.l * a + Math.cos(c.yaw) * c.w * b, c.z + Math.cos(c.yaw) * c.l * a - Math.sin(c.yaw) * c.w * b])
const apart = (a, b) => { for (const q of [a, b]) for (const k of [q.yaw, q.yaw + Math.PI / 2]) { const d = [Math.sin(k), Math.cos(k)], on = c => corners(c).map(p => p[0] * d[0] + p[1] * d[1]), A = on(a), B = on(b); if (Math.max(...A) < Math.min(...B) || Math.max(...B) < Math.min(...A)) return true } return false }

for (const kind of ['museum', 'garage']) for (const [name, ids] of Object.entries(SETS)) test(`${kind}, ${name}: cars stand clear of the walls and of each other, and can all be walked up to`, () => {
  const S = save(ids), P = Plan[kind](S, INFO[kind]), C = cars(P); assert.equal(C.length, kind === 'garage' ? ids.length : new Set(ids).size)
  for (const c of C) { for (const [x, z] of corners(c)) { const q = Plan.within(P, x, z, .15); assert.ok(Math.hypot(q[0] - x, q[1] - z) < 1e-6, `${c.s.id} is in the wall at ${x.toFixed(1)}, ${z.toFixed(1)}`) } }
  for (let i = 0; i < C.length; i++) for (let j = i + 1; j < C.length; j++) if (Math.hypot(C[i].x - C[j].x, C[i].z - C[j].z) < 12) assert.ok(apart(C[i], C[j]), `${C[i].s.id} and ${C[j].s.id} touch`)
  for (const c of C) { const l = Plan.lookout(P, c.s, meta(c.s.id)), q = Plan.step(P, C, l.x, l.z, l.x, l.z, R), d = Math.hypot(q[0] - c.x, q[1] - c.z); assert.ok(d > 2.2 && d < 9.5, `${c.s.id} is looked at from ${d.toFixed(1)} m`) }
})
test('on foot from the entrance to every car, without passing through a wall or a car', () => {
  for (const [kind, ids] of [['museum', IDS], ['museum', IDS.slice(0, 8)], ['garage', IDS.slice(0, 24)]]) {
    const P = Plan[kind](save(ids), INFO[kind]), C = cars(P), from = kind === 'museum' ? [INFO.museum.HX - 1.7, 0] : [INFO.garage.VIEW[0] + 1.2, INFO.garage.VIEW[1] + 1.6]
    for (const c of C) {
      const l = Plan.lookout(P, c.s, meta(c.s.id)), to = Plan.step(P, C, l.x, l.z, l.x, l.z, R), L = Plan.route(P, from, to); assert.ok(Math.hypot(to[0] - l.x, to[1] - l.z) < .3, `the spot in front of ${c.s.id} is taken`); let [x, z] = from, k = 1, n = 0
      while (k < L.length && n++ < 9000) { const dx = L[k][0] - x, dz = L[k][1] - z, d = Math.hypot(dx, dz); if (d < (k === L.length - 1 ? .25 : .6)) { k++; continue } const q = Plan.step(P, C, x, z, x + dx / d * .1, z + dz / d * .1, R); assert.ok(Plan.areaAt(P, q[0], q[1]), 'outside the building'); if (Math.hypot(q[0] - x, q[1] - z) < .004) { const s = Plan.step(P, C, x, z, x + dz / d * .3, z - dx / d * .3, R); [x, z] = s } else [x, z] = q }
      assert.ok(k >= L.length, `${kind}: never got to ${c.s.id}, stuck at ${x.toFixed(1)}, ${z.toFixed(1)} on the way to ${to.map(v => v.toFixed(1))}`)
    }
  }
})
test('every exhibit has its place, every marque a room and something to remember it by', () => {
  const P = Plan.museum(save(IDS), INFO.museum), things = fs.readFileSync(new URL('../public/assets/furniture.glb', import.meta.url)).toString('latin1'); assert.deepEqual(P.slots.map(s => s.id).sort(), [...IDS].sort()); assert.equal(P.rooms.length, Object.keys(BRANDS).length); assert.ok(P.rooms.every(r => r.open))
  for (const r of P.rooms) { assert.ok(INFO.museum.light['room' + r.n], `no room was built for ${r.n} models (${r.brand})`); assert.ok(KEEPSAKES[r.brand]?.length === 2, `no keepsake for ${r.brand}`); assert.ok(things.includes(`"${r.brand}`), `no model of the keepsake of ${r.brand}`) }
  for (const k of Plan.KINDS) assert.ok(ABSENT[k][0] && ABSENT[k][1]('X').length > 9)
})
test('the museum grows as cars come home, and nothing that was open closes', () => {
  const S = save([]), seen = []; for (const id of IDS) { const c = { id, paint: 0, uid: S.uid++, up: { power: 0, tyres: 0, weight: 0 }, km: 1, cond: 1, wins: 0 }; S.owned.push(c); S.catalogue[id] = S.day; const P = Plan.museum(S, INFO.museum), open = P.rooms.filter(r => r.open).map(r => r.brand); assert.deepEqual(open.slice(0, seen.length), seen, 'rooms keep their place'); assert.ok(open.includes(edition(id).brand)); assert.ok(P.slots.some(s => s.uid === c.uid), `${id} is not on show`); seen.splice(0, 99, ...open) }
  S.owned = S.owned.filter(c => c.id !== 'hachi'); const P = Plan.museum(S, INFO.museum); assert.equal(P.rooms.filter(r => r.open).length, seen.length, 'selling a car does not shut a room'); assert.equal(P.slots.find(s => s.id === 'hachi').uid, null)
})
test('of several copies one is on show, and it can be another one', () => {
  const S = save(['hachi', 'hachi', 'keiler']); S.active = 3; assert.equal(Plan.onShow(S, 'hachi').uid, 1); S.active = 2; assert.equal(Plan.onShow(S, 'hachi').uid, 2); S.show = { hachi: 1 }; assert.equal(Plan.onShow(S, 'hachi').uid, 1); S.owned.shift(); assert.equal(Plan.onShow(S, 'hachi').uid, 2, 'the chosen one was sold'); assert.equal(Plan.onShow(S, 'wren'), null)
})
test('a save from before the museum could be walked keeps everything and works in both buildings', () => {
  const S = save(['hachi', 'yon', 'hellbender.stunt']); delete S.show; const back = St.parse(JSON.stringify(S)) || St.repair(JSON.parse(JSON.stringify(S))); assert.deepEqual(back.owned.map(c => c.id), ['hachi', 'yon', 'hellbender.stunt']); assert.equal(back.credits, S.credits); assert.equal(Plan.museum(back, INFO.museum).slots.filter(s => s.uid != null).length, 3); assert.equal(Plan.garage(back, INFO.garage).cars, 3)
})
test('the letters count the cars that are in the game', () => {
  const T = [...LETTER.body, ...EPILOGUE].join(' '), n = LEGENDS.length, W = n => St.word(n); assert.ok(new RegExp(`${W(n)} of the ones I sold`, 'i').test(T), 'the letter'); assert.ok(new RegExp(`All ${W(n)} are home`, 'i').test(T), 'the epilogue'); const ord = { 33: 'thirty-fourth', 34: 'thirty-fifth', 35: 'thirty-sixth', 36: 'thirty-seventh' }[n]; if (ord) assert.ok(T.includes(ord), 'the one that is still out')
})
