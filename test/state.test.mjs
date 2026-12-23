import test from 'node:test'; import assert from 'node:assert/strict'
import * as St from '../src/game/state.js'; import { Auction } from '../src/game/auction.js'; import { EDITIONS, IDS, LEGENDS, MODELS, edition } from '../src/data/cars.js'; import { BRANDS } from '../src/data/brands.js'; import { EVENTS, CALLS } from '../src/data/events.js'; import { SPECS } from '../src/data/specs.js'
const mem = () => { const m = {}; return { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = String(v) } } }
test('catalogue is complete: every car has a marque, a history and handling data', () => {
  assert.equal(IDS.length, 18); assert.equal(LEGENDS.length, 6)
  for (const m in MODELS) { const M = MODELS[m]; assert.ok(BRANDS[M.brand], m); assert.ok(SPECS[m], m); assert.ok(M.essay.join(' ').split(' ').length > 130, m + ' essay'); assert.ok(M.timeline.length >= 5 && M.look4.length === 3 && M.colours.length >= 5, m) }
  for (const id of IDS) { const e = edition(id); if (e.kind !== 'new') assert.ok(e.story.length === 3 && e.look, id); if (e.kind === 'legend') assert.equal(e.diary.length, 2, id) }
  for (const m in MODELS) assert.deepEqual(['legend', 'new', 'works'], IDS.filter(i => EDITIONS[i].model === m).map(i => EDITIONS[i].kind).sort(), m)
})
test('the inheritance buys a first car, and three different ones are within reach', () => {
  const S = St.fresh(1), can = Object.keys(MODELS).filter(m => St.priceNew(S, m) <= S.credits); assert.ok(can.length >= 3); const r = St.buyNew(S, can[0], 1); assert.ok(r.car); assert.equal(S.active, r.car.uid); assert.ok(S.credits >= 0); assert.ok(!St.admits(EVENTS[0], r.car), 'first car may enter the first race')
})
test('nothing can be bought without the money, and the last car cannot be sold', () => {
  const S = St.fresh(2); assert.equal(St.buyNew(S, 'tempesta'), null); assert.equal(St.buyNew(S, 'hachi.works8'), null, 'works cars need loyalty'); S.credits = 1e7; assert.equal(St.buyNew(S, 'hachi.news'), null, 'legends are never sold new'); const a = St.buyNew(S, 'hachi').car; assert.equal(St.sell(S, a.uid), 0); St.buyNew(S, 'keiler'); assert.ok(St.sell(S, a.uid) > 0); assert.ok(St.valueOf({ id: 'keiler', km: 0, cond: 1 }) < edition('keiler').price, 'no money from flipping')
})
test('used lot rotates, is cheaper than new and never profitable to flip', () => {
  const S = St.fresh(3), seen = new Set(); for (let d = 0; d < 120; d++) { for (const u of S.used) { seen.add(u.id); assert.ok(u.price < edition(u.id).price); assert.ok(St.valueOf({ ...u, paid: u.price, up: {} }) < u.price); assert.ok(u.cond >= .2 && u.cond <= 1) } St.nextDay(S) } assert.ok(seen.size >= 7, [...seen].join())
})
test('legends come round again until all six are home', () => {
  const S = St.fresh(4); S.credits = 5e7; let d = 0; while (S.owned.length < 6 && d++ < 200) { if (St.auctionOpen(S)) St.auctionDone(S, S.day % 3 !== 0, 1000); St.nextDay(S) } assert.equal(S.owned.length, 6); assert.equal(S.diary.length, 6); St.nextDay(S); assert.equal(S.auction, null)
})
test('auctions always end, and patience plus money wins', () => {
  for (let s = 1; s < 40; s++) { const a = new Auction(400000, 420000, s); let t = 0, ev; while (!a.over && t < 400) { ev = a.step(.1); t += .1; if (a.leader !== 'You' && a.t > 1.5) a.bid() } assert.ok(a.over); assert.equal(a.leader, 'You'); assert.ok(a.price > 150000 && a.price < 520000, 'price ' + a.price) }
  const b = new Auction(400000, 420000, 9); let t = 0; while (!b.over && t < 400) { b.step(.1); t += .1 } assert.ok(b.over && b.leader && b.leader !== 'You')
})
test('race results pay out, build loyalty and pass a day', () => {
  const S = St.fresh(5); const c = St.buyNew(S, 'hachi').car, before = S.credits, day = S.day; const r = St.finish(S, 'sunday', { pos: 1, field: 12, best: 101.2, km: 8, uid: c.uid }); assert.ok(S.credits > before + 7000); assert.equal(S.day, day + 1); assert.ok(S.loyalty.kazehaya > 100); assert.ok(r.record); assert.equal(c.wins, 1)
  const again = St.finish(S, 'sunday', { pos: 1, field: 12, best: 103, km: 8, uid: c.uid }); assert.ok(again.total < r.total, 'first win bonus only once'); assert.ok(!again.record); const call = St.finish(S, 'call.valtorre', { best: 69, km: 12, uid: null }); assert.equal(call.medal, 0); assert.ok(S.loyalty.valtorre >= 220)
})
test('every event can be entered by some car in the catalogue and tiers can be reached', () => {
  for (const e of EVENTS) assert.ok(IDS.some(id => !St.admits(e, { id, cond: 1, up: {} })), e.id); let n = 0; for (let t = 0; t < 4; t++) { assert.ok(n >= St.TIERS_E_need(t), 'tier ' + t); n += EVENTS.filter(e => e.tier === t).length } for (const c of CALLS) assert.ok(c.times[0] < c.times[1] && c.times[1] < c.times[2])
})
test('saves survive a round trip and damaged ones are refused', () => {
  const S = St.fresh(6), m = mem(); St.buyNew(S, 'seigusti', 2); assert.ok(St.save(S, m)); const L = St.load(m); assert.deepEqual(L.owned, S.owned); assert.equal(L.credits, S.credits); m.setItem(St.KEY, '{broken'); assert.equal(St.load(m), null); m.setItem(St.KEY, '{"v":1,"owned":[{"id":"nonsense","uid":4}]}'); assert.equal(St.load(m).owned.length, 0); assert.equal(St.load(mem()), null)
})

test('a save survives being carried as text, and nonsense is refused', () => {
  const S = St.fresh(5); St.buyNew(S, 'hachi', 2); const back = St.parse(JSON.stringify(S))
  assert.deepEqual(back.owned, S.owned); assert.equal(back.credits, S.credits); for (const bad of ['', 'hello', '{}', '[]', 'null', '{"v":1}']) assert.equal(St.parse(bad), null)
})
