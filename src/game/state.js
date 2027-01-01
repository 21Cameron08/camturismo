// The save file and every rule about money, cars and loyalty. No rendering in here, so it can be tested on its own.
import { EDITIONS, IDS, LEGENDS, MODELS, edition, rate } from '../data/cars.js'
import { BRANDS, TIERS, tierOf } from '../data/brands.js'
import { EVENTS, EV, SHARE, TIERS_E, isCall } from '../data/events.js'
import { PAST } from '../data/stories.js'
import { known, repairPaint } from './paint.js'

export const KEY = 'cam-turismo.v1'
export const rng = seed => { let s = (Math.imul(seed | 0, 2654435761) ^ 0x9e3779b9) >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }
const pick = (r, a) => a[Math.floor(r() * a.length)], round = (v, n = 100) => Math.round(v / n) * n
export const SETTINGS = { style: 'museum', home: 'garage', theme: 'gallery', quality: 'auto', difficulty: 1, tc: .55, master: .8, engine: .9, sfx: 1, music: .55, units: 'kmh', manual: false, rumble: true, camera: 0, line: false, roof: false, mobile: false, steer: 'tilt', tilt: 'normal', full: true }
// these belong to the machine in your hands, so a save carried over from another one leaves them alone
export const OWN = ['mobile', 'steer', 'tilt', 'full']
export const DIFF = [{ name: 'Relaxed', pace: .90, pay: .85 }, { name: 'Standard', pace: .955, pay: 1 }, { name: 'Serious', pace: 1, pay: 1.2 }]
export const fresh = (seed = (Math.random() * 1e9) | 0) => {
  const S = { v: 1, seed, credits: 32000, day: 1, uid: 1, owned: [], active: 0, loyalty: Object.fromEntries(Object.keys(BRANDS).map(b => [b, 0])), events: {}, used: [], auction: null, sold: {}, diary: [], catalogue: {}, swatches: {}, mixes: [], intro: false, epilogue: false, stats: { races: 0, wins: 0, podiums: 0, km: 0, earned: 0, visitors: 0 }, records: {}, news: [], settings: { ...SETTINGS } }
  for (let i = 0; i < 5; i++) S.used.push(usedCar(S, i)); S.auction = nextLot(S, 3); return S
}

// ---- storage
// Browsers may refuse storage altogether; the game then simply lasts one sitting
const shelf = () => { try { return globalThis.localStorage } catch { return null } }
// ---- the drawer under the desk: only the fingerprint of the code is kept here
const print = t => { let a = 0xdeadbeef, b = 0x41c6ce57; for (const c of t) { const k = c.codePointAt(0); a = Math.imul(a ^ k, 2654435761); b = Math.imul(b ^ k, 1597334677) } a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909); b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909); return 4294967296 * (2097151 & b) + (a >>> 0) }
export const secret = (S, text) => print(String(text).trim()) === 6056402155992652 && (S.settings.dev = true)
export const PURSE = 999999999999 // the account book has twelve columns
export const gift = (S, text) => { const t = String(text).replace(/cr|[\s,'\u00a0]/gi, ''); if (!S.settings.dev || !/^\d+(\.\d*)?$/.test(t)) return 0; const n = Math.max(0, Math.min(Math.floor(+t), PURSE - S.credits)); S.credits += n; return n }
export const parse = text => { try { return repair(JSON.parse(text)) } catch { return null } }
export function load(store = shelf()) { try { const t = store?.getItem(KEY); if (t) return repair(JSON.parse(t)) } catch { /* unreadable save: start again */ } return null }
export function repair(S) { if (!S || S.v !== 1 || !Array.isArray(S.owned)) return null; const F = fresh(S.seed || 1); for (const k in F) if (S[k] === undefined) S[k] = F[k]; S.settings = { ...SETTINGS, ...S.settings }; S.loyalty = { ...F.loyalty, ...S.loyalty }; const melt = S.events['call.dolcevia']; if (melt?.time < 110) delete melt.time; /* set on the old circuit; the medal stays */ S.owned = S.owned.filter(c => EDITIONS[c.id]); repairPaint(S); if (S.epilogue && !LEGENDS.every(id => S.owned.some(c => c.id === id))) S.epilogue = false; if (S.owned.length && !S.owned.some(c => c.uid === S.active)) S.active = S.owned[0].uid; return S }
export function save(S, store = shelf()) { try { store?.setItem(KEY, JSON.stringify(S)); return true } catch { return false } }

// ---- cars
export const UP = {
  power: { name: 'Engine', steps: ['Ported and gas-flowed', 'Rebuilt, blueprinted', 'Rebuilt again, by someone angrier'], jet: ['Cleaned intake', 'Relined combustor', 'A second opinion from the RAF'], spring: ['One drop of fresh oil', 'A longer spring', 'A longer spring, against advice'], steam: ['Drier birch', 'Second boiler, behind the first', 'Safety valve, reconsidered'] },
  tyres: { name: 'Tyres', steps: ['Sports compound', 'Semi-slick', 'The good ones'] }, weight: { name: 'Weight', steps: ['Trim removed', 'Thin glass, thin panels', 'Everything not on the drawing'] },
}
export const tuneOf = car => { const e = edition(car.id), u = car.up || {}; return { power: e.tune.power * (1 + .08 * (u.power || 0)) * (.90 + .10 * (car.cond ?? 1)), grip: e.tune.grip * (1 + .035 * (u.tyres || 0)), mass: e.tune.mass * (1 - .04 * (u.weight || 0)) } }
export const cpOf = car => rate(MODELS[EDITIONS[car.id].model].cp, tuneOf(car))
export const upCost = (car, k) => { const n = car.up?.[k] || 0; return n >= 3 ? 0 : round(Math.min(edition(car.id).price, 420000) * { power: .10, tyres: .07, weight: .08 }[k] * (1 + n * .8)) }
export const serviceCost = car => round(edition(car.id).m.price * (1 - (car.cond ?? 1)) * .9)
export const valueOf = car => { const e = edition(car.id), u = car.up || {}; const base = e.kind === 'legend' ? e.price * .85 : e.price * (.56 - Math.min(.12, (car.km || 0) / 2e6)) * (.8 + .2 * (car.cond ?? 1)); return round(Math.min(base, (car.paid ?? base) * .92) + e.price * .04 * ((u.power || 0) + (u.tyres || 0) + (u.weight || 0))) }
export const active = S => S.owned.find(c => c.uid === S.active) || S.owned[0] || null
export const owns = (S, id) => S.owned.some(c => c.id === id)
export const collected = S => IDS.filter(id => S.catalogue[id])
export const tier = (S, brand) => tierOf(S.loyalty[brand] || 0)
export const DISCOUNT = [0, .03, .06, .10, .10]
export const priceNew = (S, id) => { const e = edition(id); return round(e.price * (1 - DISCOUNT[tier(S, e.brand)]), 100) }
export const canOrder = (S, id) => { const e = edition(id); return e.kind === 'new' || (e.kind === 'works' && tier(S, e.brand) >= 3) }
const add = (S, car) => { car.uid = S.uid++; car.up ||= { power: 0, tyres: 0, weight: 0 }; car.races = 0; car.wins = 0; car.got = S.day; S.owned.push(car); S.catalogue[car.id] ||= S.day; known(S, car); if (!S.owned.some(c => c.uid === S.active) || S.owned.length === 1) S.active = car.uid; const e = edition(car.id); if (e.kind === 'legend' && !S.diary.includes(car.id)) S.diary.push(car.id); return car }
export const loyal = (S, brand, pts) => { const a = tier(S, brand); S.loyalty[brand] = Math.round((S.loyalty[brand] || 0) + pts); const b = tier(S, brand); return b > a ? b : 0 }
export function buyNew(S, id, paint = 0) { const p = priceNew(S, id); if (!canOrder(S, id) || S.credits < p) return null; S.credits -= p; const car = add(S, { id, paint, km: 12, cond: 1, paid: p, how: 'new' }); return { car, tier: loyal(S, edition(id).brand, Math.min(500, 90 + p / 400)) } }
export function sell(S, uid) { const i = S.owned.findIndex(c => c.uid === uid); if (i < 0 || S.owned.length < 2) return 0; const v = valueOf(S.owned[i]), id = S.owned[i].id; S.owned.splice(i, 1); S.credits += v; if (S.active === uid) S.active = S.owned[0].uid; if (edition(id).kind === 'legend') S.sold[id] = S.day + 6; return v }
export function upgrade(S, uid, k) { const c = S.owned.find(c => c.uid === uid); if (!c) return false; const cost = upCost(c, k); if (!cost || S.credits < cost) return false; S.credits -= cost; c.up[k]++; return true }
export function service(S, uid) { const c = S.owned.find(c => c.uid === uid); if (!c) return false; const cost = serviceCost(c); if (cost <= 0 || S.credits < cost) return false; S.credits -= cost; c.cond = 1; return true }

// ---- the used lot: five bays, each car stays a few days
export function usedCar(S, slot) {
  const r = rng(S.seed + S.day * 131 + slot * 7919 + S.uid * 17), rich = S.credits + S.owned.reduce((a, c) => a + edition(c.id).price, 0); const w = { rotte: 4.6, san: 4.8, hachi: 4.6, poules: 4.2, hellbender: 4, seigusti: 4, approach: 2.4, wren: 4.2, lagom: 4.2, yon: 4.6, coppetta: 4.6, rook: 4.2, frischling: 4.4, follower: 4, bache: 4.2, cicada: 3.8, standard: 4.6, waldmann: 4.2, bonjour: 4.2, nastan: 4.4, uberlaufer: rich > 100000 ? 2.6 : .7, pardon: rich > 45000 ? 3 : 1.2, nana: rich > 45000 ? 3.2 : 1.2, fly: rich > 700000 ? 1.8 : .12, foehn: rich > 280000 ? 2.2 : .35, ciguena: rich > 170000 ? 2.4 : .45, boon: rich > 110000 ? 2.4 : .6, orbita: rich > 30000 ? 3.2 : 1.6, homestead: 3.2, notturno: rich > 130000 ? 2.4 : .5, huitjours: rich > 90000 ? 2.4 : .7, loyly: rich > 45000 ? 2.6 : 1.2, keiler: rich > 60000 ? 3 : 1, perihel: rich > 160000 ? 2.2 : .5, tempesta: rich > 400000 ? 2.2 : .5 }; for (const u of S.used || []) if (u) w[EDITIONS[u.id].model] *= .3
  let t = r() * Object.values(w).reduce((a, b) => a + b, 0), m = 'hachi'; for (const k in w) { t -= w[k]; if (t <= 0) { m = k; break } }
  const works = Object.keys(EDITIONS).find(k => EDITIONS[k].model === m && EDITIONS[k].kind === 'works'), id = r() < .07 ? works : m, e = edition(id), age = r(), km = Math.round((m === 'tempesta' || m === 'perihel' || m === 'huitjours' || m === 'notturno' || m === 'fly' || m === 'foehn' || m === 'ciguena' || m === 'boon' || m === 'uberlaufer' ? 400 + age * 21000 : 18000 + age * age * 290000) / 10) * 10, cond = +(1 - (.12 + .75 * age) * (.6 + .4 * r()) * .9).toFixed(2)
  return { id, paint: Math.floor(r() * e.m.colours.length), km, cond, price: round(e.price * (.80 - .30 * age - .06 * r()) * (.86 + .14 * cond)), past: pick(r, PAST[m]), until: S.day + 2 + Math.floor(r() * 4), key: S.day * 10 + slot }
}
export function buyUsed(S, key) { const i = S.used.findIndex(u => u && u.key === key); if (i < 0) return null; const u = S.used[i]; if (S.credits < u.price) return null; S.credits -= u.price; const car = add(S, { id: u.id, paint: u.paint, km: u.km, cond: u.cond, paid: u.price, how: 'used', past: u.past }); S.used[i] = null; return { car, tier: loyal(S, edition(u.id).brand, Math.min(300, 45 + u.price / 600)) } }

// ---- legends: one lot at a time, open for a few days
export function nextLot(S, delay = 2) { const free = LEGENDS.filter(id => !S.owned?.some(c => c.id === id) && !(S.sold?.[id] > S.day)); if (!free.length) return null; const r = rng(S.seed + S.day * 977 + 5), rich = S.credits + 1; free.sort((a, b) => EDITIONS[a].price - EDITIONS[b].price); const near = free.slice(0, 3), id = near[Math.floor(r() * near.length)]; return { id, opens: S.day + delay, closes: S.day + delay + 4, seed: Math.floor(r() * 1e9), estimate: round(EDITIONS[id].price * (.86 + .22 * r()), 1000), rich } }
export const auctionOpen = S => !!S.auction && S.day >= S.auction.opens && S.day <= S.auction.closes
export function auctionDone(S, won, price) { const a = S.auction; if (!a) return null; let car = null; if (won) { S.credits -= price; car = add(S, { id: a.id, paint: 0, km: 41000, cond: 1, paid: price, how: 'auction' }); loyal(S, edition(a.id).brand, 400) } else S.sold[a.id] = S.day + 6; S.auction = nextLot(S, 3); return car }

// ---- race days
// a number as a word, so that whatever counts cars and houses on the page counts them from the data
const ONES = ' one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' '), TENS = '  twenty thirty forty fifty sixty seventy eighty ninety'.split(' ')
export const word = n => n > 0 && n < 20 ? ONES[n] : n >= 20 && n < 100 ? TENS[n / 10 | 0] + (n % 10 ? '-' + ONES[n % 10] : '') : String(n), Word = n => word(n).replace(/^./, c => c.toUpperCase())
export const list = a => a.length < 3 ? a.join(' and ') : a.slice(0, -1).join(', ') + ' and ' + a.at(-1)
export const podiums = S => EVENTS.filter(e => S.events[e.id]?.best <= 3).length
export const tierOpen = (S, t) => podiums(S) >= TIERS_E[t].need
export function admits(ev, car) { // null when welcome, otherwise the reason
  const e = edition(car.id), O = ev.only; if (O?.models && !O.models.includes(e.model)) return O.models.length === 1 ? `${O.label} only` : `Not on the list: ${O.label.toLowerCase()}`; if (O?.before && e.m.year >= O.before) return `${O.label} only`; if (ev.only?.brand && e.brand !== ev.only.brand) return `${BRANDS[ev.only.brand].name} only`; if (ev.only?.brands && !ev.only.brands.includes(e.brand)) return `${list(ev.only.brands.map(b => BRANDS[b].short || BRANDS[b].name))} only`
  if (ev.cap && cpOf(car) > ev.cap) return `Over the ${ev.cap} CP limit`; return null
}
export function admissions(S) { let v = 40; const seen = new Set(); for (const c of S.owned) { if (seen.has(c.id)) continue; seen.add(c.id); const e = edition(c.id); v += Math.pow(e.price, .62) * (e.kind === 'legend' ? .85 : .42) } return Math.round(v) }
export function finish(S, evId, res) { // res: { pos, field, best, time, km, uid|null }
  const ev = EV[evId], D = DIFF[S.settings.difficulty] || DIFF[1], rec = S.events[evId] ||= { best: 99, wins: 0, runs: 0 }, out = { lines: [], tierUp: 0 }; rec.runs++; S.stats.races++; const car = S.owned.find(c => c.uid === res.uid); let prize = 0, brand
  if (isCall(ev)) { const m = res.best ? ev.times.findIndex(t => res.best <= t) : -1; out.medal = m; brand = MODELS[ev.car].brand; const was = rec.medal ?? 3; if (m >= 0) { prize = m < was ? ev.prize * [1, .6, .35][m] * (was < 3 ? .6 : 1) : ev.prize * .12; if (m < was) rec.medal = m } if (res.best && (!rec.time || res.best < rec.time)) rec.time = res.best; out.points = m < 0 ? 20 : m < was ? [220, 140, 80][m] : 40; prize = round(prize) ; out.lines.push([m < 0 ? 'No award today' : ['Gold', 'Silver', 'Bronze'][m] + ' award', prize]) }
  else {
    brand = edition(car.id).brand; prize = round(ev.prize * SHARE[Math.min(11, res.pos - 1)] * D.pay, 50); out.lines.push([`${ordinal(res.pos)} of ${res.field}`, prize]); if (res.pos === 1) { S.stats.wins++; car.wins++; if (!rec.wins) { const b = round(ev.prize * .8); out.lines.push(['First win, ' + ev.name, b]); prize += b } rec.wins++ } if (res.pos <= 3) S.stats.podiums++; rec.best = Math.min(rec.best, res.pos); car.races++; out.points = Math.round(50 + 14 * (res.field - res.pos) + (res.pos === 1 ? 40 : 0) + ev.tier * 25)
  }
  if (res.load != null) { const b = res.load * 25; out.lines.push([res.load === 24 ? 'All 24 cabbages, unbruised' : `Cabbages, ${res.load} of 24 fit for sale`, b]); prize += b }
  if (car) { car.km += Math.round(res.km); car.cond = +Math.max(.5, (car.cond ?? 1) - .006).toFixed(3) } S.stats.km += res.km; const vis = admissions(S), gate = round(vis * 6, 10); S.stats.visitors += vis; out.visitors = vis; out.lines.push([S.settings.style === 'turismo' ? `Sponsors, for a collection of ${collected(S).length}` : `Museum admissions, ${vis} visitors`, gate]); out.total = prize + gate; S.credits += out.total; S.stats.earned += out.total; out.brand = brand; out.tierUp = loyal(S, brand, out.points)
  if (res.best) { const T = S.records[ev.track] ||= {}; const k = isCall(ev) ? ev.car : car.id; if (!T[k] || res.best < T[k]) { T[k] = +res.best.toFixed(3); out.record = true } } out.opened = nextDay(S); return out
}
export function nextDay(S) { // time passes: the lot turns over, lots open and close
  const before = S.auction?.id, was = auctionOpen(S); S.day++; S.used = S.used.map((u, i) => (!u || u.until < S.day) ? usedCar(S, i) : u); const a = S.auction; if (a && S.day > a.closes) { S.sold[a.id] = S.day + 6; S.auction = nextLot(S, 3) } else if (!a) S.auction = nextLot(S, 2); return !was && auctionOpen(S) && S.auction.id === before
}
export const ordinal = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th')
export const cr = n => 'Cr ' + Math.round(n).toLocaleString('en-US')
export const clock = t => { if (t == null || !isFinite(t)) return '-:--.---'; const m = Math.floor(t / 60), s = t - m * 60; return m + ':' + (s < 10 ? '0' : '') + s.toFixed(3) }
export { TIERS }
export const TIERS_E_need = t => TIERS_E[t].need
