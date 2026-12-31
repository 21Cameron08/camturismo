import test from 'node:test'; import assert from 'node:assert/strict'
import * as St from '../src/game/state.js'; import * as P from '../src/game/paint.js'
import { EDITIONS, IDS, MODELS } from '../src/data/cars.js'; import { FINISHES, PARTS, SCHEMES, SLIDE, START, finishesFor, partOf, family, christen } from '../src/data/paint.js'; import { VIEWS } from '../src/data/views.js'
const mem = () => { const m = {}; return { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = String(v) } } }
const rich = (id = 'hachi', paint = 1) => { const S = St.fresh(5); S.credits = 5e7; const c = St.buyNew(S, id, paint).car; return { S, c } }
const own = (S, id) => { const c = { id, uid: S.uid++, paint: 0, up: { power: 0, tyres: 0, weight: 0 }, km: 10, cond: 1, wins: 0, day: 1, paid: 1000 }; S.owned.push(c); return c }

test('every base car is in the catalogue, with a body, parts it can be seen from, and a place to stand for each', () => {
  assert.deepEqual(Object.keys(PARTS).sort(), Object.keys(MODELS).sort())
  for (const m in PARTS) { const L = PARTS[m], keys = L.map(p => p.key), mats = L.flatMap(p => p.mats); assert.equal(L[0].key, 'body', m); assert.equal(new Set(keys).size, keys.length, m + ' has a part twice'); assert.equal(new Set(mats).size, mats.length, m + ' sells the same metal twice'); assert.ok(L.length >= 8, m)
    for (const p of L) { assert.ok(p.name.length < 34 && finishesFor(p.at).length || p.at === 'glass', m + ' ' + p.key); if (p.key === 'body') continue; const v = VIEWS[m]?.[p.key]; assert.ok((v?.length === 6 || v?.length === 7 && v[6] === 1) && v.every(Number.isFinite), `${m} ${p.key} has no view: run tools/views.mjs`); assert.ok(v[5] >= 1 && v[5] <= 9.1 && Math.hypot(v[2], v[4]) < 5, `${m} ${p.key} is looked at from an odd place`) } }
})
test('only cars as the works sells them are painted. Works editions and Legends are not touched', () => {
  const { S } = rich(); for (const id of IDS) { const c = own(S, id), base = EDITIONS[id].kind === 'new', was = JSON.stringify(c); assert.equal(P.paintable(c), base, id); const d = P.draftOf(c); d.parts.body = { f: 'gloss', c: '#ff0000' }; const m = S.credits, b = P.confirm(S, c.uid, d); if (base) assert.ok(b && c.wear.parts.body && S.credits < m, id); else { assert.equal(b, null, id); assert.equal(JSON.stringify(c), was, id); assert.equal(S.credits, m) } }
  assert.equal(IDS.filter(id => P.paintable({ id })).length, 33)
})
test('prices: a respray goes by the car and by the finish, with a floor; a part is 5 to 20 per cent of the car', () => {
  for (const m in MODELS) { const c = { id: m, paint: 0 }, list = MODELS[m].price, near = (a, b) => assert.ok(Math.abs(a - b) <= 50, `${m}: ${a} is not ${b}`)
    near(P.partPrice(c, 'body', 'matte'), Math.max(25000, list * .40)); near(P.partPrice(c, 'body', 'pearl'), Math.max(35000, list * .55)); near(P.partPrice(c, 'body', 'shift'), Math.max(50000, list * .80)); near(P.partPrice(c, 'body', 'carbon'), Math.max(75000, list * 1.20))
    for (const p of PARTS[m]) if (p.key !== 'body') for (const f of p.at === 'glass' ? [undefined] : finishesFor(p.at)) { const v = P.partPrice(c, p.key, f); assert.ok(v >= list * .05 - 50 && v <= list * .20 + 50 && v >= 100, `${m} ${p.key} ${f} ${v}`) } }
  // the dealership's colours still matter: changing your mind afterwards costs more than half of the cars cost new
  const half = Object.values(MODELS).map(m => m.price).sort((a, b) => a - b)[16]; assert.ok(P.bodyPrice({ id: 'hachi' }, 'solid') >= 25000 && half < 40000)
})
test('nothing is paid until it is confirmed, and nothing is done without the money', () => {
  const { S, c } = rich(), m = S.credits, d = P.draftOf(c); d.parts.body = { f: 'candy', c: '#aa1122', d: .5, z: .3, a: .4 }; d.parts.wheels = { f: 'gloss', c: '#ffffff' }; assert.equal(S.credits, m); assert.equal(c.wear, undefined)
  const b = P.bill(c, d); assert.equal(b.lines.length, 2); assert.equal(b.total, P.partPrice(c, 'body', 'candy') + P.partPrice(c, 'wheels', 'gloss')); S.credits = b.total - 1; assert.equal(P.confirm(S, c.uid, d), null); assert.equal(c.wear, undefined); S.credits = b.total; assert.ok(P.confirm(S, c.uid, d)); assert.equal(S.credits, 0); assert.equal(c.wear.parts.body.f, 'candy')
  assert.equal(P.bill(c, P.draftOf(c)).lines.length, 0, 'what is on the car already is not billed again'); d.parts.body.c = '#000000'; assert.equal(c.wear.parts.body.c, '#aa1122', 'a draft is not the car')
})
test('back to how it was built is free, part by part and for the colour it was delivered in; another dealership colour is a full respray', () => {
  const { S, c } = rich('hachi', 1), d = P.draftOf(c); d.parts.body = { f: 'metal', c: '#123456' }; P.confirm(S, c.uid, d); let e = P.draftOf(c); delete e.parts.body; assert.equal(P.bill(c, e).total, 0); P.confirm(S, c.uid, e); assert.equal(c.wear, undefined)
  e = P.draftOf(c); e.paint = 2; const b = P.bill(c, e); assert.ok(b.total >= 25000); P.confirm(S, c.uid, e); assert.equal(c.paint, 2); assert.equal(c.was, 1); e = P.draftOf(c); e.paint = 3; assert.ok(P.bill(c, e).total >= 25000); P.confirm(S, c.uid, e); assert.equal(c.was, 1); e = P.draftOf(c); e.paint = 1; assert.equal(P.bill(c, e).total, 0); P.confirm(S, c.uid, e); assert.equal(c.was, undefined)
})
test('a name costs nothing to change, and is kept short and harmless', () => {
  const { S, c } = rich(), d = P.draftOf(c); d.parts.body = { f: 'gloss', c: '#445566', n: '  <b>Wet \n Pavement</b> of the long long long road ' }; P.confirm(S, c.uid, d); const n = c.wear.parts.body.n; assert.ok(n.length <= P.NAME && !/[<>\n]/.test(n)); assert.equal(P.coat(c), n); assert.equal(S.mixes[0].n, n)
  const e = P.draftOf(c); e.parts.body.n = 'Kitchen'; const b = P.bill(c, e); assert.equal(b.total, 0); assert.equal(b.lines.length, 1); P.confirm(S, c.uid, e); assert.equal(P.coat(c), 'Kitchen')
  for (let i = 0; i < 60; i++) { const q = P.draftOf(c); q.parts.wheels = { f: 'gloss', c: '#' + (i * 4001 + 65536).toString(16).padStart(6, '0'), n: 'Mix ' + i }; P.confirm(S, c.uid, q) } assert.equal(S.mixes.length, P.MIXES); assert.equal(S.mixes[0].n, 'Mix 59')
})
test('a dealership colour becomes a swatch once you have owned a car wearing it, and a special edition gives none', () => {
  assert.equal(P.ALL, 196); const { S, c } = rich('hachi', 2); const has = () => P.swatches(S).map(s => s.id + s.i); assert.deepEqual(has(), ['hachi2']); const b = St.buyNew(S, 'keiler', 0).car; assert.deepEqual(has().sort(), ['hachi2', 'keiler0']); const n = has().length; own(S, 'hachi.works8'); P.repairPaint(S); assert.equal(has().length, n)
  St.sell(S, b.uid); assert.equal(has().length, n, 'what you have owned stays yours'); for (const s of P.swatches(S)) assert.ok(P.recipe('body', s.r), s.name); assert.ok(c)
})
test('paint adds nothing when a car is sold, and changes nothing about how it drives', () => {
  const { S, c } = rich(), v = St.valueOf(c), d = P.draftOf(c), was = JSON.stringify([St.tuneOf(c), St.cpOf(c)])
  for (const p of PARTS.hachi) d.parts[p.key] = p.at === 'glass' ? { c: '#000000', d: 1 } : { f: finishesFor(p.at)[0], c: '#808080' }; assert.ok(P.confirm(S, c.uid, d)); assert.equal(Object.keys(c.wear.parts).length, PARTS.hachi.length); assert.equal(St.valueOf(c), v); assert.equal(JSON.stringify([St.tuneOf(c), St.cpOf(c)]), was)
})
test('a painted car survives saving, loading and being carried to another computer', () => {
  const { S, c } = rich('nastan', 0), d = P.draftOf(c); d.plain = true; d.parts.body = { f: 'wood', c: '#a8683a', c2: '#5a2c14', s: .8, z: .35, a: .5, n: 'Shed' }; d.parts.tint = { c: '#204060', d: .7 }; assert.ok(P.confirm(S, c.uid, d)); const M = mem(); St.save(S, M); const T = St.load(M), t = T.owned.find(q => q.uid === c.uid); assert.deepEqual(t.wear, c.wear); assert.equal(t.wear.plain, 1); assert.deepEqual(T.swatches, S.swatches); assert.deepEqual(T.mixes, S.mixes)
})
test('a save from before the shop, or a broken one, opens as it was and loses nothing', () => {
  const { S, c } = rich('hachi', 3); own(S, 'hachi.works8'); delete S.swatches; delete S.mixes; const M = mem(); St.save(S, M); const T = St.load(M); assert.equal(T.owned.length, 2); assert.equal(T.credits, S.credits); assert.deepEqual(Object.keys(T.swatches), ['hachi:3']); assert.deepEqual(T.mixes, [])
  const bad = [null, 5, 'x', { parts: null }, { parts: 7 }, { parts: { body: 3, wheels: { f: 'lava', c: '#fff' }, constructor: { f: 'gloss', c: '#ffffff' }, tint: { c: 'red' }, seats: { f: 'gloss', c: '#ffffff' } }, plain: 1 }, { parts: { body: { f: 'constructor', c: '#ffffff' } } }]
  for (const w of bad) { c.wear = w; P.clean(c); assert.equal(c.wear, undefined, JSON.stringify(w)) }
  c.wear = { parts: { body: { f: 'satin', c: '#ABCDEF', s: 99, junk: '<img>' }, wheels: { f: 'metal', c: '#101010', z: 'big' } } }; P.clean(c); assert.deepEqual(c.wear, { parts: { body: { f: 'satin', c: '#abcdef', s: 1 }, wheels: { f: 'metal', c: '#101010', z: SLIDE.z, a: SLIDE.a } } })
  c.was = 77; c.paint = -2; P.clean(c); assert.ok(c.paint >= 0 && c.paint < MODELS.hachi.colours.length && c.was === undefined); S.swatches = { 'hachi:1': 4, 'hachi:99': 1, 'toString:0': 1, 'hachi.works8:0': 1, x: 1 }; S.mixes = [{ f: 'gloss', c: '#123123', n: 'Fine' }, { f: 'gloss', c: '#123123' }, 9]; P.repairPaint(S); assert.ok(S.swatches['hachi:1'] === 4 && !S.swatches['hachi:99'] && !Object.keys(S.swatches).some(k => /toString|works/.test(k))); assert.equal(S.mixes.length, 1)
})
test('the painted schemes come off only where there is one', () => { for (const id in MODELS) { const c = { id, paint: 0, wear: { parts: {}, plain: 1 } }; P.clean(c); assert.equal(!!c.wear?.plain, SCHEMES.has(id), id) } })
test('every finish has a class, a note and somewhere to start, and every colour has a name to suggest', () => {
  for (const f in FINISHES) { const F = FINISHES[f]; assert.ok(P.BODY[F.cls] && F.note && F.name && START[f], f); for (const [k] of F.sliders) assert.ok(k in SLIDE, f + k) } for (let h = 0; h < 360; h += 7) for (const s of [.05, .3, .8]) for (const v of [.1, .5, .95]) { const n = christen(family(h, s, v), () => .999); assert.ok(n.length <= P.NAME && !/undefined/.test(n), n) }
  assert.ok(partOf('homestead', 'lace')); assert.equal(partOf('hachi', 'nothing'), undefined)
})
