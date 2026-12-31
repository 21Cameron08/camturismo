// Turns catalogue data into something CarView can wear: number plates and painted schemes.
import { lookData, EDITIONS, PLATES } from '../data/cars.js'
import { livery } from './livery.js'
import { plate } from './signs.js'
import { fxOf } from '../game/paint.js'
const plates = new Map()
// wear: what the paint shop did to this one car, if anything
export function lookOf(id, paint, meta, wear) {
  const L = lookData(id, paint), m = EDITIONS[id].model, [style, text] = PLATES[m], k = style + (L.plate || text); if (!plates.has(k)) plates.set(k, plate(L.plate || text, style)); return { ...L, livery: L.livery && !wear?.plain ? livery(L.livery, { ...meta, id: m }) : null, plate: plates.get(k), ...(wear ? { fx: fxOf(id, wear) } : {}) }
}
