import test from 'node:test'; import assert from 'node:assert/strict'
import * as St from '../src/game/state.js'; import { Auction } from '../src/game/auction.js'; import { EDITIONS, IDS, LEGENDS, MODELS, edition } from '../src/data/cars.js'; import { BRANDS } from '../src/data/brands.js'; import { EVENTS, CALLS } from '../src/data/events.js'; import { SPECS } from '../src/data/specs.js'; import fs from 'node:fs'; import { Track } from '../src/sim/track.js'; import { Vehicle } from '../src/sim/vehicle.js'; import { Driver } from '../src/sim/ai.js'
const mem = () => { const m = {}; return { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = String(v) } } }
test('catalogue is complete: every car has a marque, a history and handling data', () => {
  assert.equal(IDS.length, 105); assert.equal(LEGENDS.length, 35)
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
test('legends come round again until all thirty-five are home', () => {
  const S = St.fresh(4); S.credits = 5e7; let d = 0; while (S.owned.length < 35 && d++ < 800) { if (St.auctionOpen(S)) St.auctionDone(S, S.day % 3 !== 0, 1000); St.nextDay(S) } assert.equal(S.owned.length, 35); assert.equal(S.diary.length, 35); St.nextDay(S); assert.equal(S.auction, null)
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

test('a museum from before the new marques opens with every door', () => {
  const S = St.fresh(8); St.buyNew(S, 'hachi'); S.epilogue = true; for (const b of ['cocotte', 'kometa', 'kiuas', 'corrigan', 'hemvik', 'aubrecht']) delete S.loyalty[b]; S.loyalty.kazehaya = 300
  const L = St.parse(JSON.stringify(S)); assert.deepEqual(Object.keys(L.loyalty).sort(), Object.keys(BRANDS).sort()); assert.equal(L.loyalty.kazehaya, 300); assert.equal(L.loyalty.kiuas, 0); assert.equal(L.epilogue, false, 'three legends are out again')
})
test('the ice cream run moved to the coast: the medal stays, the old stopwatch time goes', () => { const S = St.fresh(3); S.events['call.dolcevia'] = { best: 99, wins: 0, runs: 2, medal: 1, time: 95.2 }; const T = St.parse(JSON.stringify(S)); assert.equal(T.events['call.dolcevia'].medal, 1); assert.equal(T.events['call.dolcevia'].time, undefined); S.events['call.dolcevia'].time = 126.4; assert.equal(St.parse(JSON.stringify(S)).events['call.dolcevia'].time, 126.4) })
test('steam: a long straight empties the boiler and a lift fills it', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/yorugawa.track.json', import.meta.url)))), v = new Vehicle(SPECS.loyly, T); v.place(100, 0); assert.equal(v.boost, 1); const I = { throttle: 1, brake: 0, steer: 0, hand: 0 }
  for (let i = 0; i < 120 * 6; i++) v.step(1 / 120, I); const low = v.boost; assert.ok(low < .75 && v.speed > 25, `${low} ${v.speed}`); for (let i = 0; i < 120 * 2; i++) v.step(1 / 120, { ...I, throttle: 0 }); assert.ok(v.boost > low + .2 && v.gear === 1)
})
test('clockwork: the spring runs down on the throttle, coasting hardly helps, braking winds it', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/yorugawa.track.json', import.meta.url)))), v = new Vehicle(SPECS.huitjours, T), I = { throttle: 1, brake: 0, steer: 0, hand: 0 }, go = (s, o) => { for (let i = 0; i < 120 * s; i++) v.step(1 / 120, { ...I, ...o }) }; v.place(100, 0); assert.equal(v.boost, 1)
  go(6, {}); const low = v.boost; assert.ok(low < .55 && v.speed > 25, `${low} ${v.speed}`); go(.8, { throttle: 0 }); const coast = v.boost - low; go(.8, { throttle: 0, brake: 1 }); assert.ok(v.boost - low - coast > coast * 3, 'braking beats coasting'); assert.equal(v.gear, 1)
})
test('electric: first off the line, then it warms and fades, and the brakes bring it back', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/yorugawa.track.json', import.meta.url)))), I = { throttle: 1, brake: 0, steer: 0, hand: 0 }, run = id => { const v = new Vehicle(SPECS[id], T); v.place(100, 0); for (let i = 0; i < 240; i++) v.step(1 / 120, I); return v.dist }
  const boon = run('boon'); for (const id in SPECS) if (id !== 'boon') assert.ok(run(id) < boon, `${id} gets away faster`)
  const v = new Vehicle(SPECS.boon, T), go = (s, o) => { for (let i = 0; i < 120 * s; i++) v.step(1 / 120, { ...I, ...o }) }; v.place(100, 0); assert.equal(v.boost, 1); go(6, {}); const low = v.boost; assert.ok(low < .55 && v.speed > 35, `${low} ${v.speed}`)
  go(.8, { throttle: 0 }); const coast = v.boost - low; go(.8, { throttle: 0, brake: 1 }); assert.ok(coast > .03 && v.boost - low - coast > coast * 2, 'braking beats coasting'); assert.equal(v.gear, 1)
  const pull = b => { v.place(100, 0, 30); v.boost = b; const a = v.speed; go(.5, {}); return v.speed - a }; assert.ok(pull(.05) < pull(1) * .7, 'a hot battery pulls less'); go(4, { throttle: 0, brake: 1 }); assert.ok(v.boost > .9)
})
test('a save survives being carried as text, and nonsense is refused', () => {
  const S = St.fresh(5); St.buyNew(S, 'hachi', 2); const back = St.parse(JSON.stringify(S))
  assert.deepEqual(back.owned, S.owned); assert.equal(back.credits, S.credits); for (const bad of ['', 'hello', '{}', '[]', 'null', '{"v":1}']) assert.equal(St.parse(bad), null)
})
test('a house may sell two cars: both are for sale, share their loyalty and offer their works car', () => {
  const two = Object.keys(BRANDS).filter(b => Object.keys(MODELS).filter(m => MODELS[m].brand === b).length > 1); assert.deepEqual(two.sort(), ['corrigan', 'dolcevia', 'hemvik', 'holloway', 'kazehaya', 'kometa', 'mortimer', 'tremblayross', 'valtorre', 'vossberg']); const S = St.fresh(11); S.credits = 1e7; for (const m of ['hachi', 'yon']) assert.ok(St.buyNew(S, m)); assert.ok(S.loyalty.kazehaya > 200); S.loyalty.kazehaya = 1e5; assert.ok(St.canOrder(S, 'yon.brigade') && St.canOrder(S, 'hachi.works8'))
})
test('every model turns up on the used lot sooner or later, and says who had it before', () => {
  const S = St.fresh(3), seen = new Set(); S.credits = 1e6; for (S.day = 1; S.day < 1500; S.day++) for (let k = 0; k < 5; k++) { const u = St.usedCar(S, k); assert.ok(u.past, u.id); seen.add(EDITIONS[u.id].model) } assert.deepEqual([...seen].sort(), Object.keys(MODELS).sort())
})
test('entry lists: by model and by year', () => {
  const ev = id => EVENTS.find(e => e.id === id), car = id => ({ id, cond: 1, up: {} }); assert.equal(St.admits(ev('gate'), car('yon')), null); assert.equal(St.admits(ev('gate'), car('hachi')), 'Yons only'); assert.equal(St.admits(ev('loadbay'), car('homestead')), null); assert.ok(St.admits(ev('loadbay'), car('hachi'))); assert.equal(St.admits(ev('concorso'), car('notturno')), null); assert.equal(St.admits(ev('concorso'), car('hachi')), 'Built before 1970 only'); assert.equal(St.admits(ev('concerto'), car('notturno')), 'Tempestas only'); assert.equal(St.admits(ev('corner74'), car('yon')), null)
})
test('cabbages are paid for by the head', () => {
  const pay = n => { const S = St.fresh(5), c = St.buyNew(S, 'yon').car; return St.finish(S, 'gate', { pos: 6, field: 12, best: 130, km: 8, uid: c.uid, load: n }).total }; assert.equal(pay(24) - pay(0), 600); assert.equal(pay(undefined), pay(0))
})
test('the drawer under the desk stays shut without the code, and pays out exactly what is asked', () => {
  const S = St.fresh(8), was = S.credits; for (const t of ['', ' ', 'cam', 'CAM', '2108', 'password', 'undefined', null]) assert.ok(!St.secret(S, t), String(t)); assert.equal(St.gift(S, '5000'), 0); assert.equal(S.credits, was)
  S.settings.dev = true; assert.equal(St.gift(S, '5000'), 5000); assert.equal(St.gift(S, ' Cr 1,250,000 '), 1250000); assert.equal(S.credits, was + 1255000); for (const t of ['', 'x', '-5', '1e9', 'NaN', '12 cars']) assert.equal(St.gift(S, t), 0, t)
  St.gift(S, '9'.repeat(30)); assert.equal(S.credits, St.PURSE); assert.equal(St.gift(S, '1'), 0); const R = St.parse(JSON.stringify(S)); assert.equal(R.credits, St.PURSE); assert.ok(R.settings.dev, 'stays open in the save'); assert.ok(!St.parse(JSON.stringify(St.fresh(9))).settings.dev)
})
test('no gearbox sits on the limiter with the wheels spinning: every edition, tuned or not, reaches 100', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url))))
  for (const id of IDS) for (const up of [{ power: 0, tyres: 0, weight: 0 }, { power: 3, tyres: 0, weight: 0 }]) for (const tc of [0, .55]) {
    const m = EDITIONS[id].model, S = SPECS[m]; if (S.jet || S.gears.length < 2) continue; const t = St.tuneOf({ id, cond: 1, up }), v = new Vehicle({ ...S, mass: S.mass * t.mass }, T, { tc }); Object.assign(v.mods, { power: t.power, grip: t.grip }); v.place(T.L - 5, 0); let s = 0
    while (v.speed < 27.8 && s < 12) { v.step(1 / 120, { throttle: 1, brake: 0, steer: 0, hand: 0 }); s += 1 / 120 } assert.ok(s < (S.hp < 100 || S.hp / S.mass < .1 ? 11.5 : 9), `${id} ${JSON.stringify(up)} tc ${tc}: ${s.toFixed(1)} s, gear ${v.gear}`)
  }
})
test('a canvas roof and tall tyres: the rain takes less grip from the car that was built for it', () => {
  const T = { }, wet = m => new Vehicle(SPECS[m], T, { wet: .92 }).wet; assert.equal(wet('hachi'), .92); assert.ok(wet('bache') > .96 && wet('bache') < 1); assert.equal(new Vehicle(SPECS.bache, T, {}).wet, 1)
})
test('the Waldmann follows by scent: more pull behind another car, most of all behind a boar, and none in front', async () => {
  const { draft } = await import('../src/game/field.js'), T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url))))
  const scent = (ahead, gap) => { const mk = (id, s) => { const v = new Vehicle(SPECS[id], T); v.place(s, 0); return { v, prog: s } }, a = mk('waldmann', 200), c = [a]; if (ahead) c.push(mk(ahead, 200 + gap)); for (let i = 0; i < 90; i++) draft(c, T); return a.v.trail }
  assert.equal(scent(null), 0); assert.ok(scent('hachi', -25) < .01, 'behind it there is nothing to follow'); assert.ok(scent('hachi', 90) < .01); assert.ok(scent('hachi', 25) > .5); assert.ok(scent('bache', 25) > scent('hachi', 25) + .3, 'a boar is better')
  const run = k => { const v = new Vehicle(SPECS.waldmann, T); v.place(100, 0); for (let i = 0; i < 960; i++) { v.trail = k; v.step(1 / 120, { steer: 0, throttle: 1, brake: 0 }) } return v.speed }; assert.ok(run(1) > run(0) + 1.5, `${run(1)} ${run(0)}`); assert.equal(Object.values(SPECS).filter(s => s.nose).length, 1)
})
test('the Nästan wanders on a fast straight, but not slowly, not in a corner, and never far', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url)))), only = Object.keys(SPECS).filter(m => SPECS[m].wander); assert.deepEqual(only, ['nastan'])
  const steer = (speed, st, w) => { const v = new Vehicle({ ...SPECS.nastan, wander: w }, T); v.place(200, 0, speed); let far = 0; for (let i = 0; i < 240; i++) { v.dist = i * speed / 120; v.vx = speed; v.step(1 / 120, { steer: st, throttle: .4, brake: 0 }); far = Math.max(far, Math.abs(v.delta)) } return far }, W = SPECS.nastan.wander
  assert.ok(steer(44, 0, W) > steer(44, 0, 0) + .001, 'it goes looking for something'); assert.ok(steer(44, 0, W) < .02, 'and never far'); assert.ok(Math.abs(steer(12, 0, W) - steer(12, 0, 0)) < 1e-4, 'steady in the village')
})
test('the San has no gears: it finds a note and stays on it, and below walking pace the engine is not running', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url)))), S = SPECS.san, v = new Vehicle(S, T, {}), note = []; assert.deepEqual(Object.keys(SPECS).filter(m => SPECS[m].cvt), ['san'])
  v.place(T.L - 400, 0); for (let i = 0; i < 24; i++) v.step(1 / 120, { steer: 0, throttle: .4, brake: 0 }); assert.ok(v.speed > .3 && v.rpm < 1, 'it sets off on its motors'); for (let i = 0; i < 1100; i++) { v.step(1 / 120, { steer: 0, throttle: 1, brake: 0 }); if (i > 240) note.push(v.rpm) }
  assert.ok(Math.max(...note) - Math.min(...note) < 260, 'one note'); assert.ok(v.speed > 28 && v.gear === 1 && v.rpm < S.redline); for (let i = 0; i < 240; i++) v.step(1 / 120, { steer: 0, throttle: 0, brake: 0 }); assert.ok(v.rpm < 1, 'lift, and it is quiet')
})
test('above 130, with the brakes left alone, the Rotte goes quiet: it runs further, lies lower, and one touch of the brakes wakes it', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url)))); assert.deepEqual(Object.keys(SPECS).filter(m => SPECS[m].ruhe), ['rotte'])
  const go = (o, v0, n) => { const v = new Vehicle({ ...SPECS.rotte, ...o }, T, {}); v.place(40, T.lineAt(40), v0); const d = new Driver(v, .9, 2); d.go = true; for (let i = 0; i < n; i++) v.step(1 / 120, { ...d.step(1 / 120), throttle: 1, brake: 0 }); return v }
  assert.equal(go({}, 30, 100).calm, 0, 'not below 130'); const a = go({}, 46, 420), b = go({ ruhe: 0 }, 46, 420); assert.ok(a.calm > .95, 'asleep ' + a.calm); assert.equal(b.calm, 0); assert.ok(a.speed > b.speed + .4, `${a.speed} over ${b.speed}`); assert.ok(a.heave < b.heave - .008, 'lower')
  for (let i = 0; i < 50; i++) a.step(1 / 120, { steer: 0, throttle: 0, brake: .5 }); assert.ok(a.calm < .4, 'awake again'); a.place(T.L - 420, 0); assert.equal(a.calm, 0)
})
test('whoever is asked moves over to the right, once, and stays on the road', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/yorugawa.track.json', import.meta.url)))), run = give => { const v = new Vehicle(SPECS.lagom, T, { ai: true }); v.place(2600, T.lineAt(2600), 30); const d = new Driver(v, .88, 2); d.go = true; for (let i = 0; i < 120; i++) v.step(1 / 120, d.step(1 / 120)); d.give = give; let m = 9, w = -9; for (let i = 0; i < 360; i++) { v.step(1 / 120, d.step(1 / 120)); m = Math.min(m, v.q.d); w = Math.max(w, Math.abs(v.q.d) - v.q.w) } return [m, w, d.give] }
  const a = run(0), b = run(3.4); assert.ok(b[0] < a[0] - .8, `${b[0]} against ${a[0]}`); assert.ok(b[1] < 0, 'on the road'); assert.ok(run(1)[2] <= 0)
})
test('near the edge of the road the San makes a suggestion, once: to the player, not to the field, and not to anybody who steers on', () => {
  const T = new Track(JSON.parse(fs.readFileSync(new URL('../public/assets/kiefernring.track.json', import.meta.url)))); assert.deepEqual(Object.keys(SPECS).filter(m => SPECS[m].keep), ['san'])
  const far = (o, keep = SPECS.san.keep, ang = .14, steer = 0) => { const v = new Vehicle({ ...SPECS.san, keep }, T, o); v.place(T.L - 330, 0, 30); v.yaw += ang; v.vx = Math.sin(v.yaw) * 30; v.vz = Math.cos(v.yaw) * 30; let m = 0; for (let i = 0; i < 420; i++) { v.step(1 / 120, { steer, throttle: .35, brake: 0, analog: true }); m = Math.max(m, Math.abs(v.q.d)) } return m }
  assert.ok(far({}, 0) > 9, 'without it the car leaves'); assert.ok(far({}) < 7, 'with it, it does not'); assert.equal(far({ ai: true }), far({ ai: true }, 0)); assert.ok(far({}, undefined, .07, .9) > 11, 'whoever insists is let go')
})
test('snow and grass take less from the Bonjour than from anything else on ordinary tyres', () => {
  const share = m => SPECS[m].offroad; for (const m of ['hachi', 'standard', 'lagom', 'waldmann', 'nastan']) assert.ok(share('bonjour') > share(m) + .1 && SPECS.bonjour.snow > (SPECS[m].snow || 0), m); assert.ok(SPECS.bonjour.offDrag < SPECS.standard.offDrag)
})
test('cars and houses are counted, never typed in by hand', async () => {
  assert.deepEqual([1, 4, 13, 18, 20, 31, 99].map(St.word), ['one', 'four', 'thirteen', 'eighteen', 'twenty', 'thirty-one', 'ninety-nine'])
  const { EPILOGUE } = await import('../src/data/stories.js'); assert.ok(EPILOGUE[0].includes(St.word(LEGENDS.length)), 'the last letter knows how many legends there are')
  const fs = await import('node:fs'); for (const f of ['app', 'turismo']) { const s = fs.readFileSync(new URL(`../src/ui/${f}.js`, import.meta.url), 'utf8'); assert.doesNotMatch(s, /\b(two|three|four|five|twelve|sixteen|eighteen|twenty|thirty[a-z-]*)'? *(\}|:)? *(marques|houses|cars|are home|that belonged)/i, f + '.js has a count typed in') }
})
