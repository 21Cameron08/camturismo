// The paint shop's rules: who is let in, what it costs, what is remembered. No rendering in here, so it can be tested on its own.
import { EDITIONS, MODELS } from '../data/cars.js'
import { FINISHES, PARTS, SCHEMES, finishesFor, partOf } from '../data/paint.js'

// cars as the works sells them. Works editions and Legends stay exactly as they are
export const paintable = car => EDITIONS[car?.id]?.kind === 'new'
const model = car => EDITIONS[car.id].model, list = car => MODELS[model(car)].price, round = v => Math.max(100, Math.round(v / 100) * 100)

// ---- prices. The body goes by the finish, and never costs less than the shop's floor; everything else is a small share of the car
export const BODY = { solid: [.40, 25000], flake: [.55, 35000], deep: [.80, 50000], stuff: [1.20, 75000] }
const TIMES = { solid: 1, flake: 1.25, deep: 1.6, stuff: 2 }
export const STOCK = { gloss: 'solid', satin: 'solid', matte: 'solid', metal: 'flake', pearl: 'flake', candy: 'deep', chrome: 'stuff' } // the finishes a dealership delivers, by the same rule
export const bodyPrice = (car, cls) => round(Math.max(BODY[cls][1], list(car) * BODY[cls][0]))
export function partPrice(car, key, f) { const p = partOf(model(car), key); if (key === 'body') return bodyPrice(car, FINISHES[f].cls); return round(list(car) * Math.min(.20, Math.max(.05, p.share * (p.at === 'glass' ? 1 : TIMES[FINISHES[f].cls])))) }

// ---- recipes. { f finish, c c2 c3 colours, s z a d sliders 0 to 1, n name }. Tinted glass has only a colour and a depth
const HEX = /^#[0-9a-f]{6}$/i, num = (v, d) => { v = +v; return Number.isFinite(v) ? Math.round(Math.min(1, Math.max(0, v)) * 100) / 100 : d }
export const NAME = 26 // letters in a name
export const tidy = n => String(n ?? '').replace(/[\u0000-\u001f\u007f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, NAME)
// only what the finish uses, only what makes sense: a save can be typed in by anybody
export function recipe(at, r) {
  if (!r || typeof r !== 'object' || !HEX.test(r.c)) return null; const o = {}, n = tidy(r.n)
  if (at === 'glass') { o.c = r.c.toLowerCase(); o.d = num(r.d, .35) } else {
    const F = Object.hasOwn(FINISHES, r.f) ? FINISHES[r.f] : null; if (!F || !finishesFor(at).includes(r.f)) return null; o.f = r.f; o.c = r.c.toLowerCase()
    F.wells?.forEach((_, i) => { const k = 'c' + (i + 2); o[k] = HEX.test(r[k]) ? r[k].toLowerCase() : o.c }); for (const [k] of F.sliders) o[k] = num(r[k], { s: .5, z: .35, a: .5, d: .3 }[k])
  }
  if (n) o.n = n; return o
}
const same = (a, b) => { const q = r => r ? JSON.stringify({ ...r, n: undefined }) : ''; return q(a) === q(b) }
export function clean(car) { // what a car wears, checked part by part. Nothing left: nothing kept
  const w = car.wear; if (!paintable(car)) { delete car.wear; delete car.was; return car }
  const n = MODELS[model(car)].colours.length; if (!Number.isInteger(car.paint) || car.paint < 0 || car.paint >= n) car.paint = Math.abs(car.paint | 0) % n; if (car.was !== undefined && (!Number.isInteger(car.was) || car.was < 0 || car.was >= n || car.was === car.paint)) delete car.was
  const parts = {}; for (const p of PARTS[model(car)]) { const r = w && recipe(p.at, w.parts?.[p.key]); if (r) parts[p.key] = r } const plain = !!w?.plain && SCHEMES.has(model(car))
  if (Object.keys(parts).length || plain) car.wear = { parts, ...(plain ? { plain: 1 } : {}) }; else delete car.wear; return car
}

// ---- a draft is what is on the stand; the car itself is not touched until the bill is paid
export const draftOf = car => ({ paint: car.paint, parts: structuredClone(car.wear?.parts || {}), plain: !!car.wear?.plain })
export const wearOf = d => Object.keys(d.parts).length || d.plain ? { parts: d.parts, ...(d.plain ? { plain: 1 } : {}) } : undefined
export const home = car => car.was ?? car.paint // the colour it was delivered in
export function bill(car, d) {
  const L = [], C = MODELS[model(car)].colours, now = car.wear?.parts || {}
  if (d.paint !== car.paint) L.push({ key: 'scheme', name: C[d.paint].name, cost: d.paint === home(car) ? 0 : bodyPrice(car, STOCK[C[d.paint].finish || 'gloss']) })
  for (const p of PARTS[model(car)]) { const a = now[p.key], b = d.parts[p.key]; if (same(a, b)) { if (b && a.n !== b.n) L.push({ key: p.key, name: p.name, note: 'New name', cost: 0 }); continue } L.push({ key: p.key, name: p.name, note: b ? undefined : 'As built', cost: b ? partPrice(car, p.key, b.f) : 0 }) }
  if (!!d.plain !== !!car.wear?.plain) L.push({ key: 'plain', name: 'Painted scheme', note: d.plain ? 'Left off' : 'Put back', cost: 0 })
  return { lines: L, total: L.reduce((a, l) => a + l.cost, 0) }
}
export const MIXES = 40 // the shop keeps your last forty
export function confirm(S, uid, d) {
  const car = S.owned.find(c => c.uid === uid); if (!paintable(car)) return null; const b = bill(car, d); if (!b.lines.length || S.credits < b.total) return null; S.credits -= b.total
  const was = home(car); car.paint = d.paint; if (was === car.paint) delete car.was; else car.was = was; car.wear = structuredClone(wearOf(d)); clean(car); known(S, car)
  for (const l of b.lines) { const r = car.wear?.parts[l.key]; if (r?.n && r.f) S.mixes = [r, ...S.mixes.filter(m => !(same(m, r) || m.n === r.n))].slice(0, MIXES) } return b
}

// ---- swatches: a dealership's colour is yours to use once you have owned a car wearing it. A special edition's never is
export const known = (S, car) => { if (paintable(car)) S.swatches[car.id + ':' + car.paint] ||= S.day }
export const swatches = S => Object.keys(S.swatches).map(k => { const [id, i] = k.split(':'), c = MODELS[id].colours[+i], f = c.finish || 'gloss'; return { id, i: +i, name: c.name, car: MODELS[id].name, r: { f, c: c.paint, ...(c.pearl ? { c2: c.pearl } : {}), n: c.name } } })
export const ALL = Object.values(MODELS).reduce((a, m) => a + m.colours.length, 0)
export function repairPaint(S) { // for saves from before the shop, and for whatever somebody pasted
  const ok = k => { const [id, i, more] = String(k).split(':'); return more === undefined && Object.hasOwn(MODELS, id) && EDITIONS[id]?.kind === 'new' && /^\d+$/.test(i) && +i < MODELS[id].colours.length }
  S.swatches = Object.fromEntries(Object.entries(S.swatches && typeof S.swatches === 'object' ? S.swatches : {}).filter(([k]) => ok(k)).map(([k, d]) => [k, +d || 1])); S.mixes = (Array.isArray(S.mixes) ? S.mixes : []).map(m => recipe('both', m)).filter(m => m?.n).slice(0, MIXES)
  for (const c of S.owned) { clean(c); known(S, c); if (c.was !== undefined) known(S, { id: c.id, paint: c.was }) } return S
}

// ---- what the car then looks like
const slots = (m, parts) => { const o = {}; for (const p of PARTS[m]) if (parts[p.key]) for (const k of p.mats) o[k] = parts[p.key]; return o }
export const fxOf = (id, wear) => slots(EDITIONS[id].model, wear?.parts || {})
export const sign = car => car?.wear ? JSON.stringify([car.id, car.paint, car.wear]) : '' // two cars with the same sign look the same
// the name on the card: your own, or the dealership's
export const coat = car => car.wear?.parts.body?.n || (car.wear?.parts.body ? 'A colour of your own' : MODELS[model(car)].colours[car.paint % MODELS[model(car)].colours.length].name)
