// Where everything stands in the two buildings. No drawing in here, so it can be tested on its own.
// The museum gives every marque a room, in the order in which its first car came home, and the arms of the building grow to hold them.
// The garage gives every car a bay, in the order in which it was bought, and adds a section when the last one is full.
import { EDITIONS, IDS, MODELS, edition } from '../data/cars.js'
import { BRANDS } from '../data/brands.js'

export const KINDS = ['new', 'works', 'legend']
const rad = d => d * Math.PI / 180, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), order = Object.keys(BRANDS)
export const range = b => Object.keys(MODELS).filter(m => MODELS[m].brand === b)
export const wants = b => IDS.filter(i => edition(i).brand === b)
// marques in the order they moved in; the rest wait behind them
export function rooms(S) { const L = []; for (const id of Object.keys(S.catalogue)) { const b = EDITIONS[id] && edition(id).brand; if (b && !L.includes(b)) L.push(b) } return { open: L, all: [...L, ...order.filter(b => !L.includes(b))] } }
// which of several copies is on show: the one chosen, else the one being driven, else the first
export function onShow(S, id) { const L = S.owned.filter(c => c.id === id); return L.find(c => c.uid === S.show?.[id]) || L.find(c => c.uid === S.active) || L[0] || null }

// ---- the museum. info: the measurements the building was modelled to (museum.json)
export function museum(S, info) {
  const { open, all } = rooms(S), n = Math.min(Math.ceil(all.length / 2) * 2, (Math.floor(open.length / 4) + 1) * 4), arms = [Math.ceil(n / 4), Math.floor(n / 4)], Z0 = info.HZ + info.WALL
  const R = []
  for (let i = 0; i < Math.min(n, all.length); i++) {
    const b = all[i], s = i % 4 < 2 ? 1 : -1, side = i % 2 ? -1 : 1, bay = Math.floor(i / 4), k = s * side, models = range(b), x0 = k * (info.AX + info.WALL), z0 = s * (Z0 + (bay + .5) * info.AP) // k: which way the room runs, +x or -x
    const at = (u, v) => [x0 + k * u, z0 + k * v], D = info.IN + info.STEP * models.length + info.OUT
    const slots = models.flatMap((m, j) => KINDS.map((kind, q) => {
      const id = q ? Object.keys(EDITIONS).find(e => EDITIONS[e].model === m && EDITIONS[e].kind === kind) : m, P = info.slots[q], u = P.x + info.STEP * j, a = rad(P.a), f = [-Math.cos(a) * k, -P.side * Math.sin(a) * k], c = onShow(S, id)
      return { id, kind, model: m, uid: c?.uid ?? null, copies: S.owned.filter(o => o.id === id).length, u, v: P.z, side: P.side, a, yaw: Math.atan2(f[0], f[1]), at: at(u, P.z), room: i, cell: 'r' + i }
    }))
    R.push({ i, brand: b, name: BRANDS[b].wing, open: i < open.length, k, s, bay, n: models.length, D, x0, z0, at, slots, cell: 'r' + i, door: [k * info.AX, z0] })
  }
  const areas = [{ cell: 'hall', x0: -info.HX, x1: info.HX, z0: -info.HZ, z1: info.HZ }]
  for (const [q, s] of [1, -1].entries()) if (arms[q]) { const a = s * (info.HZ - .6), b = s * (Z0 + arms[q] * info.AP); areas.push({ cell: 'arm' + s, s, x0: -info.AX, x1: info.AX, z0: Math.min(a, b), z1: Math.max(a, b) }) }
  for (const r of R) if (r.open) { const a = r.k * (info.AX - .6), b = r.k * (info.AX + info.WALL + .6), c = r.x0, d = r.x0 + r.k * r.D; areas.push({ cell: 'door' + r.i, x0: Math.min(a, b), x1: Math.max(a, b), z0: r.z0 - info.DW, z1: r.z0 + info.DW, along: 'x' }, { cell: r.cell, x0: Math.min(c, d), x1: Math.max(c, d), z0: r.z0 - info.RZ, z1: r.z0 + info.RZ }) }
  return { kind: 'museum', rooms: R, slots: R.flatMap(r => r.slots), arms, areas, info, waiting: all.length - R.length, opened: open.length, total: all.length }
}
// a car of this size in this place: long ones stand a little nearer the middle of the room, all of them clear of the wall
export function stand(P, slot, meta) {
  if (P.kind === 'garage') return park(P, slot, meta)
  const info = P.info, a = slot.a, l = meta.len / 2, w = meta.w / 2; let v = slot.v; if (slot.kind !== 'legend') v = slot.side * Math.min(4.9, info.RZ - .38 - (l * Math.sin(a) + w * Math.cos(a)))
  const [x, z] = P.rooms[slot.room].at(slot.u, v), fx = Math.sin(slot.yaw), fz = Math.cos(slot.yaw), m = meta.mid || 0; return { x: x - fx * m, z: z - fz * m, y: slot.kind === 'legend' ? .15 : 0, yaw: slot.yaw, cx: x, cz: z, l, w }
}

// ---- the garage. info: garage.json
export function garage(S, info) {
  const N = info.PER * 2, L = S.owned, sections = Math.max(1, Math.ceil(L.length / N)), slots = []
  for (let i = 0; i < sections * N; i++) { const sec = Math.floor(i / N), q = i % N, side = q % 2 ? 1 : -1, row = Math.floor(q / 2), c = L[i], z = info.Z0 + sec * info.SP + info.EDGE + (row + .5) * info.BAY, t = rad(info.TURN), yaw = side > 0 ? -Math.PI / 2 - t : Math.PI / 2 + t; slots.push({ i, id: c?.id ?? null, uid: c?.uid ?? null, sec, row, side, at: [side * info.BX, z], yaw, lane: !(c && c.uid === S.active), cell: c && c.uid === S.active ? 'front' : 's' + sec, bay: 's' + sec, out: !!c && c.uid === S.active }) }
  const areas = [{ cell: 'front', x0: -info.FX, x1: info.FX, z0: info.F0, z1: info.Z0 }, { cell: 'lane', x0: -info.W, x1: info.W, z0: info.Z0 - .6, z1: info.Z0 + sections * info.SP }]
  return { kind: 'garage', slots, sections, per: N, cars: L.length, areas, info }
}
// the car in use stands on the round pad at the front, all the others in their bays
export function park(P, slot, meta) {
  const info = P.info, l = meta.len / 2, w = meta.w / 2, m = meta.mid || 0; if (slot.out) return { x: info.PAD[0] - Math.sin(info.PYAW) * m, z: info.PAD[1] - Math.cos(info.PYAW) * m, y: info.PY, yaw: info.PYAW, cx: info.PAD[0], cz: info.PAD[1], l, w }
  const a = rad(info.TURN), x = slot.side * (info.W - .55 - (l * Math.cos(a) + w * Math.sin(a))), z = slot.at[1], fx = Math.sin(slot.yaw), fz = Math.cos(slot.yaw); return { x: x - fx * m, z: z - fz * m, y: 0, yaw: slot.yaw, cx: x, cz: z, l, w }
}

// ---- moving about in either of them
const inside = (a, x, z, r) => { const ax = a.along === 'x' ? 0 : r, az = r; return x >= a.x0 + ax && x <= a.x1 - ax && z >= a.z0 + az && z <= a.z1 - az }
export const areaAt = (P, x, z) => P.areas.find(a => x >= a.x0 && x <= a.x1 && z >= a.z0 && z <= a.z1) || null
// the nearest spot where somebody as wide as r can stand, as far as the walls are concerned
export function within(P, x, z, r) {
  let best = null, bd = 1e9; for (const a of P.areas) { if (inside(a, x, z, r)) return [x, z]; const ax = a.along === 'x' ? 0 : r, q = clamp(x, a.x0 + ax, a.x1 - ax), w = clamp(z, a.z0 + r, a.z1 - r), d = (q - x) ** 2 + (w - z) ** 2; if (d < bd) { bd = d; best = [q, w] } } return best
}
// things in the way: { x, z, r } round, or { x, z, yaw, l, w } a box l half long ahead and w half wide
export function push(o, x, z, r) {
  if (o.r != null) { const dx = x - o.x, dz = z - o.z, d = Math.hypot(dx, dz), k = o.r + r; if (d >= k) return null; return d < 1e-4 ? [x + k, z] : [o.x + dx / d * k, o.z + dz / d * k] }
  const s = Math.sin(o.yaw), c = Math.cos(o.yaw), dx = x - o.x, dz = z - o.z, f = dx * s + dz * c, q = dx * c - dz * s, u = clamp(f, -o.l, o.l), v = clamp(q, -o.w, o.w); let ef = f - u, eq = q - v; const d = Math.hypot(ef, eq); if (d >= r) return null
  let nf = f, nq = q; if (d > 1e-5) { nf = u + ef / d * r; nq = v + eq / d * r } else { const a = o.l + r - Math.abs(f), b = o.w + r - Math.abs(q); if (a < b) nf = Math.sign(f || 1) * (o.l + r); else nq = Math.sign(q || 1) * (o.w + r) } // in the middle of it: out by the short way
  return [o.x + nf * s + nq * c, o.z + nf * c - nq * s]
}
// one step from a to b, along walls and round things rather than through them
export function step(P, things, x, z, nx, nz, r) {
  let q = within(P, nx, nz, r); for (let i = 0; i < 4; i++) { let hit = false; for (const o of things) { const p = push(o, q[0], q[1], r); if (p) { q = within(P, p[0], p[1], r); hit = true } } if (!hit) return q }
  for (const o of things) if (push(o, q[0], q[1], r - .02)) return [x, z]; return q
}
// a good place to look at a slot from, and the spot to look at
export function lookout(P, slot, meta = { len: 4.3, w: 1.75, h: 1.3 }) {
  const s = stand(P, slot, meta), big = Math.max(0, meta.len - 4.4) * .5 + Math.max(0, (meta.h || 1.3) - 1.8) * .8
  if (P.kind === 'garage') { const I = P.info; if (slot.out) return { x: I.VIEW[0], z: I.VIEW[1], tx: s.cx, tz: s.cz }; return { x: slot.side * -Math.min(1.15, .9 + big), z: s.cz + 1.9 + big * .5, tx: s.cx, tz: s.cz } }
  const R = P.rooms[slot.room], [x, z] = slot.kind === 'legend' ? R.at(slot.u - 2.8 - big * .35, -.75) : R.at(slot.u - 2.4 - big * .5, .62 - slot.side * big * .4); return { x, z, tx: s.cx, tz: s.cz }
}
// the way from one place to another through the doors, as corners to walk round
export function route(P, a, b) {
  const I = P.info; if (P.kind === 'garage') { const f = q => q[1] < I.Z0; if (f(a) !== f(b)) return [a, [0, I.Z0 - .8], [0, I.Z0 + 1], b]; return f(a) || Math.abs(a[1] - b[1]) < 7 ? [a, b] : [a, [0, a[1] + Math.sign(b[1] - a[1]) * 2.4], [0, b[1] - Math.sign(b[1] - a[1]) * 2.4], b] }
  const room = q => P.rooms.find(r => r.open && inside({ x0: Math.min(r.x0, r.x0 + r.k * r.D), x1: Math.max(r.x0, r.x0 + r.k * r.D), z0: r.z0 - I.RZ, z1: r.z0 + I.RZ }, q[0], q[1], 0)), A = room(a), B = room(b); if (A && A === B) return [a, b]
  const out = [a]; if (A) { out.push(A.at(1.6, 0), [A.k * 2.2, A.z0]) } const from = out[out.length - 1], z1 = B ? B.z0 : b[1], round = z => Math.abs(z) < I.HZ
  if (!A && round(a[1]) || !B && round(b[1]) || (A ? A.s : Math.sign(a[1])) !== (B ? B.s : Math.sign(b[1]))) { // past the plinth in the middle of the hall, on the side that is nearer
    const k = (from[0] + (B ? B.k : b[0])) >= 0 ? 1 : -1, za = from[1], sa = Math.sign(za) || 1; if (Math.abs(za) > I.HZ) out.push([k * 1.6, sa * (I.HZ + .5)]); if (Math.min(za, z1) < 2 && Math.max(za, z1) > -2) out.push([k * 4.7, clamp(za, -3, 3)], [k * 4.7, clamp(z1, -3, 3)]); if (Math.abs(z1) > I.HZ) out.push([k * 1.6, Math.sign(z1) * (I.HZ + .5)])
  }
  if (B) out.push([B.k * 2.2, B.z0], B.at(1.6, 0)); out.push(b); return out
}
