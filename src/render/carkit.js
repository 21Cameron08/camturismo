// Turns an exported car into a handful of draw calls and dresses it in a look (paint, second colour, rims, livery).
import * as THREE from 'three'
import { drop, glb, json, once } from '../core/assets.js'
import { mat, G } from './mat.js'
import { lean, measure } from '../sim/stance.js'
import { FX_F, FX_V, FX_VM, cook } from './finish.js'
import { SPARE, rulesOf } from '../data/paint.js'

// Palette entry: colour (linear), roughness, metalness
const P = (r, g, b, ro, me = 0) => [r, g, b, ro, me]
const PAL = {
  Trim: P(.018, .018, .02, .55), Gloss: P(.006, .006, .008, .06), Carbon: P(.02, .021, .024, .22, .2), Chrome: P(.80, .80, .82, .05, 1), Metal: P(.30, .31, .33, .34, 1),
  Rubber: P(.012, .012, .013, .82), Rim: P(.60, .61, .63, .22, 1), Rim2: P(.05, .05, .055, .4, .8), Disc: P(.33, .32, .31, .28, 1), Caliper: P(.6, .04, .02, .22), Interior: P(.024, .023, .024, .78),
  Seat: P(.10, .06, .035, .55), Gap: P(.002, .002, .002, .9), Liner: P(.008, .008, .008, .95), Accent: P(.8, .25, .02, .28), Wood: P(.16, .055, .02, .18), Cone: P(.62, .33, .11, .6), Cream: P(.90, .84, .70, .3),
  White: P(.85, .85, .83, .25), Suit: P(.12, .13, .16, .8), Helmet: P(.85, .85, .83, .12), Curtain: P(.16, .02, .05, .85), Brass: P(.75, .50, .18, .18, 1), Mesh: P(.012, .012, .013, .5, .3), Skin: P(.5, .5, .5, .5), Cut: P(.5, .5, .5, .5),
}
export const SOLID = Object.keys(PAL), SOLIDX = [...SOLID, ...SPARE]; const LAMPS = ['Head', 'Tail', 'Amber', 'Drl', 'Reverse', 'Glow']
const LAMP_COL = [[1, .93, .80], [1, .015, .008], [1, .30, .02], [.82, .92, 1], [.95, .95, .92], [.30, .50, 1]]
const kindOf = n => n === 'Paint' ? 'paint' : n === 'Paint2' ? 'paint2' : n === 'Glass' ? 'glass' : n === 'Lens' ? 'lens' : n === 'RedLens' ? 'red' : n === 'Plate' ? 'plate' : LAMPS.includes(n) ? 'lamp' : 'solid'

function* packing(prims) { // merge primitives into one plain float geometry, stopping for breath every few thousand corners
  let nv = 0, ni = 0; for (const { g } of prims) { nv += g.attributes.position.count; ni += g.index.count }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), info = new Float32Array(nv * 2), idx = new Uint32Array(ni); let v = 0, k = 0; const p = new THREE.Vector3(), n = new THREE.Vector3(), N = new THREE.Matrix3()
  for (const { g, m, id } of prims) {
    const A = g.attributes; N.getNormalMatrix(m)
    for (let i = 0; i < A.position.count; i++) {
      if (!(i & 4095)) yield
      p.fromBufferAttribute(A.position, i).applyMatrix4(m).toArray(pos, (v + i) * 3); n.fromBufferAttribute(A.normal, i).applyMatrix3(N).normalize().toArray(nor, (v + i) * 3)
      if (A.uv) { uv[(v + i) * 2] = A.uv.getX(i); uv[(v + i) * 2 + 1] = A.uv.getY(i) } info[(v + i) * 2] = id; info[(v + i) * 2 + 1] = A.color ? A.color.getX(i) : 1
    }
    for (let i = 0; i < g.index.count; i++) idx[k + i] = g.index.getX(i) + v
    v += A.position.count; k += g.index.count
  }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(pos, 3)); o.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); o.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); o.setAttribute('info', new THREE.BufferAttribute(info, 2)); o.setIndex(new THREE.BufferAttribute(idx, 1)); return o
}
const pack = prims => { const g = packing(prims); let r; do r = g.next(); while (!r.done); return r.value }
// the same, a few milliseconds at a time, for somebody who is walking about meanwhile
const packSlowly = async prims => { const g = packing(prims); let r, t = performance.now(); do { if (performance.now() - t > 3) { await new Promise(f => setTimeout(f)); t = performance.now() } r = g.next() } while (!r.done); return r.value }
export const loadKit = (id, low = false, slowly = false) => once(`kit:${id}:${low}`, async () => {
  const [scene, meta] = await Promise.all([glb(id + (low ? '.low' : '') + '.glb'), json(id + '.json')]); const nodes = {}
  scene.traverse(o => {
    if (!o.isMesh) return; const name = /^(body|driver|wheel_|caliper_|popup_|spin_|roof_)/.test(o.name) ? o.name : o.parent.name, nk = name.replace(/_\d+$/, '')
    const kind = kindOf(o.material.name), id2 = kind === 'lamp' ? LAMPS.indexOf(o.material.name) : Math.max(0, SOLID.indexOf(o.material.name));
    ((nodes[nk] ||= {})[kind] ||= []).push({ g: o.geometry, m: o.matrixWorld, id: id2 })
  })
  const out = {}; for (const n in nodes) { out[n] = {}; for (const k in nodes[n]) out[n][k] = slowly ? await packSlowly(nodes[n][k]) : pack(nodes[n][k]) }
  return { id, meta, nodes: out, low }
})
// give the memory of a car back. Whoever still shows it keeps it; it is fetched again when it is wanted again
export function dropKit(kit) { const f = kit.id + (kit.low ? '.low' : '') + '.glb'; drop(`kit:${kit.id}:${kit.low}`); drop('glb:' + f); for (const n in kit.nodes) for (const k in kit.nodes[n]) kit.nodes[n][k].dispose(); if (kit.apart) for (const n in kit.apart) kit.apart[n].solid?.dispose() }

// A car from the paint shop needs some pieces told apart that share a material by accident: the glass of a mirror and the chrome round it. Everything but
// the numbers of the materials is shared with the car as it was, and a car in its own colours never comes here
export function apart(kit) {
  if (kit.apart) return kit.apart; const out = {}, all = rulesOf(kit.id)
  for (const n in kit.nodes) {
    const g = kit.nodes[n].solid, rules = g ? all.filter(r => r.node.test(n)) : []; out[n] = kit.nodes[n]; if (!rules.length) continue
    const P = g.attributes.position.array, was = g.attributes.info.array, I = g.index.array, info = was.slice(), boxed = new Set(rules.filter(r => r.box).map(r => SOLID.indexOf(r.from))), N = was.length / 2
    for (const r of rules) if (!r.box) { const a = SOLID.indexOf(r.from), b = SOLIDX.indexOf(r.to); for (let i = 0; i < N; i++) if (was[i * 2] === a) info[i * 2] = b }
    if (boxed.size) { // loose pieces, by the corners they share
      const up = new Int32Array(N), f = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i }; for (let i = 0; i < N; i++) up[i] = i; for (let t = 0; t < I.length; t += 3) if (boxed.has(was[I[t] * 2])) { const a = f(I[t]); up[f(I[t + 1])] = a; up[f(I[t + 2])] = f(a) }
      const C = new Map(); for (let i = 0; i < N; i++) if (boxed.has(was[i * 2])) { const k = f(i); let q = C.get(k); if (!q) C.set(k, q = [9, -9, 9, -9, 9, -9]); for (let j = 0; j < 3; j++) { const v = P[i * 3 + j]; if (v < q[j * 2]) q[j * 2] = v; if (v > q[j * 2 + 1]) q[j * 2 + 1] = v } }
      const to = new Map(); for (const [k, q] of C) { const x0 = q[0] <= 0 && q[1] >= 0 ? 0 : Math.min(Math.abs(q[0]), Math.abs(q[1])), x1 = Math.max(Math.abs(q[0]), Math.abs(q[1])), a = was[k * 2], r = rules.find(r => r.box && SOLID.indexOf(r.from) === a && x0 >= r.box[0] && x1 <= r.box[1] && q[2] >= r.box[2] && q[3] <= r.box[3] && q[4] >= r.box[4] && q[5] <= r.box[5]); if (r) to.set(k, SOLIDX.indexOf(r.to)) }
      for (let i = 0; i < N; i++) if (boxed.has(was[i * 2])) { const b = to.get(f(i)); if (b != null) info[i * 2] = b }
    }
    const o = new THREE.BufferGeometry(); for (const k in g.attributes) o.setAttribute(k, k === 'info' ? new THREE.BufferAttribute(info, 2) : g.attributes[k]); o.setIndex(g.index); out[n] = { ...kit.nodes[n], solid: o }
  }
  return kit.apart = out
}
const AO_F = `float cAO = mix(vInfo.y, 1., uCab); reflectedLight.indirectDiffuse *= cAO * uAmb; reflectedLight.indirectSpecular *= mix(cAO * cAO, 1., .15) * mix(uAmb, 1., .4); reflectedLight.directDiffuse *= mix(cAO, 1., .55) * uSunK; reflectedLight.directSpecular *= uSunK;
#ifdef USE_CLEARCOAT
clearcoatSpecularIndirect *= mix(cAO * cAO, 1., .12) * mix(uAmb, 1., .4); clearcoatSpecularDirect *= uSunK;
#endif
`
const INFO_V = `attribute vec2 info; varying vec2 vInfo;`, INFO_F = `varying vec2 vInfo; uniform float uCab;`
// light falling on a car from street lamps and signs, given per car
const GLOW_F = `reflectedLight.directDiffuse += diffuseColor.rgb * uTop * max(0., (inverseTransformDirection(normal, viewMatrix)).y * .5 + .5) * .32;`
const LAMPS_F = (coat) => `{ vec3 Rw = inverseTransformDirection(reflect(-geometryViewDir, normal), viewMatrix); vec3 sum = vec3(0.);
  for (int i = 0; i < 6; i++) { vec3 lv = uLampP[i].xyz - vWP; float t = dot(lv, Rw); if (t > 0. && uLampP[i].w > 0.) { vec3 off = lv - Rw * t; off.xz *= .75; float r2 = dot(off, off); float rr = ${coat ? '.16' : '(.3 + roughnessFactor * 2.)'}; sum += uLampC[i] * exp(-r2 / rr) * uLampP[i].w; } }
  ${coat ? 'clearcoatSpecularIndirect += sum * (.10 + .9 * pow(1. - saturate(dot(normal, geometryViewDir)), 4.));' : 'reflectedLight.indirectSpecular += sum * mix(.05, 1., metalnessFactor) * (1. - roughnessFactor);'} }`

export const FINISH = { gloss: [.42, 0, 1, .03], candy: [.36, .97, .24, .03], metal: [.38, .62, 1, .03], pearl: [.34, .45, 1, .02], matte: [.62, .1, 0, .3], satin: [.4, .5, .35, .25], chrome: [.06, 1, 1, .02] }
const lin = c => new THREE.Color(c)
// what a part is as it leaves the works: its colour, and the finish on the shop's list that comes closest
export function factory(look, id, slot) {
  if (slot === 'Glass') return { c: '#7d8a8c', d: .25 }; if (slot === 'PaintW') slot = id === 'seigusti' ? 'Paint2' : 'Paint'
  if (slot === 'Paint') return { f: look.finish || 'gloss', c: look.paint, ...(look.pearl ? { c2: look.pearl } : {}) }; if (slot === 'Paint2') return { f: look.finish2 || 'gloss', c: look.paint2 || '#111114', ...(look.pearl2 ? { c2: look.pearl2 } : {}) }
  const from = SPARE.includes(slot) ? rulesOf(id).find(r => r.to === slot)?.from : slot, q = [look.pal?.[from]].flat(), b = PAL[from] || PAL.Trim, ro = q[1] ?? b[3], me = q[2] ?? b[4], c = q[0] ? '#' + lin(q[0]).getHexString() : '#' + new THREE.Color(b[0], b[1], b[2]).getHexString()
  return { f: from === 'Carbon' ? 'carbon' : from === 'Wood' ? 'wood' : me > .6 ? (ro < .12 ? 'chrome' : ro < .4 ? 'metal' : 'satin') : ro < .2 ? 'gloss' : ro < .5 ? 'satin' : 'matte', c }
}
// Soft dark patch under a car: a blurred rounded box, computed so every browser draws the same one
let shadeT, streakT; const streaks = () => { // light smeared round a circle
  if (streakT) return streakT; const N = 256, d = new Uint8Array(N * N * 4), h = i => { const x = Math.sin(i * 127.1) * 43758.5; return x - Math.floor(x) }; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = Math.atan2(y - N / 2 + .5, x - N / 2 + .5), r = Math.hypot(x - N / 2 + .5, y - N / 2 + .5) / (N / 2), u = (a / (2 * Math.PI) + .5 + r * .06) * 11, k = Math.floor(u), f = u - k, m = (.5 + .5 * Math.cos(f * 2 * Math.PI)) ** 2, i = (y * N + x) * 4, c = 60 + 150 * m * (.6 + .4 * h(k)); d[i] = d[i + 1] = d[i + 2] = c; d[i + 3] = 40 + 120 * m }
  streakT = new THREE.DataTexture(d, N, N); streakT.colorSpace = THREE.SRGBColorSpace; streakT.magFilter = streakT.minFilter = THREE.LinearFilter; streakT.needsUpdate = true; return streakT
}
export function shadeTexture() {
  if (shadeT) return shadeT; const W = 64, H = 128, d = new Uint8Array(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const px = Math.abs(x + .5 - W / 2) - 7, py = Math.abs(y + .5 - H / 2) - 39, q = Math.hypot(Math.max(px, 0), Math.max(py, 0)) + Math.min(Math.max(px, py), 0), t = Math.min(1, Math.max(0, 1 - q / 23)); d[(y * W + x) * 4 + 3] = 255 * t * t * (3 - 2 * t) }
  shadeT = new THREE.DataTexture(d, W, H, THREE.RGBAFormat); shadeT.magFilter = shadeT.minFilter = THREE.LinearFilter; shadeT.needsUpdate = true; return shadeT
}
const fitOf = kit => kit.fit ||= (() => { const T = []; for (const g of Object.values(kit.nodes.body)) { const P = g.attributes.position, I = g.index, n = I ? I.count : P.count, at = k => { const i = I ? I.getX(k) : k; return [P.getX(i), P.getY(i), P.getZ(i)] }; for (let k = 0; k < n; k += 3) T.push([...at(k), ...at(k + 1), ...at(k + 2)]) } return measure(T, kit.meta.axles) })()

export class CarView {
  constructor(kit, look = {}, opt = {}) {
    this.kit = kit; this.meta = kit.meta; this.group = new THREE.Group(); this.body = new THREE.Group(); this.group.add(this.body); this.wheels = []; this.opt = opt
    this.u = { uCab: { value: 0 }, uPal: { value: (look.fx ? SOLIDX : SOLID).map(n => new THREE.Vector4(...(PAL[n] || PAL.Trim).slice(0, 4))) }, uMet: { value: (look.fx ? SOLIDX : SOLID).map(n => (PAL[n] || PAL.Trim)[4]) }, uLamp: { value: new Float32Array(6).fill(.08) }, uGlowC: { value: new THREE.Vector3(...(kit.meta.glow || LAMP_COL[5])) }, uTop: { value: new THREE.Color(0, 0, 0) }, uAmb: { value: 1 }, uSunK: { value: 1 }, uLampP: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uLampC: { value: Array.from({ length: 6 }, () => new THREE.Color(0, 0, 0)) }, uHeat: { value: 0 } }
    this.fx = !!look.fx; this.nodes = this.fx ? apart(kit) : kit.nodes; this.makeMaterials(); this.build(); this.setLook(look)
  }
  makeMaterials() {
    const U = this.u, lamps = 'uniform vec4 uLampP[6]; uniform vec3 uLampC[6]; uniform vec3 uTop; uniform float uAmb, uSunK;' // uAmb and uSunK: how much of the room's light, and of the sun, reaches this car
    const mk = () => { const u = { ...U, uLiv: { value: null }, uLivOn: { value: 0 }, uFlop: { value: new THREE.Color(0, 0, 0) }, uFlopA: { value: 0 } }; const m = mat(THREE.MeshPhysicalMaterial, { roughness: .4, metalness: 0, clearcoat: 1, clearcoatRoughness: .03 }, {
      key: 'paint', noise: false, uniforms: u, vHead: INFO_V + 'varying vec2 vLuv;', vMain: 'vInfo = info; vLuv = uv;', fHead: INFO_F + lamps + 'varying vec2 vLuv; uniform sampler2D uLiv; uniform float uLivOn; uniform vec3 uFlop; uniform float uFlopA; float livA;',
      fColor: `livA = 0.; if (uLivOn > .5) { vec4 lv = texture2D(uLiv, vLuv); livA = lv.a; } diffuseColor.rgb = mix(diffuseColor.rgb, uLivOn > .5 ? texture2D(uLiv, vLuv).rgb / max(livA, .001) : diffuseColor.rgb, livA);`,
      fMetal: 'metalnessFactor *= 1. - livA;', fNormal: 'float flp = pow(1. - saturate(dot(normal, normalize(vViewPosition))), 1.6); diffuseColor.rgb = mix(diffuseColor.rgb, uFlop, flp * uFlopA * (1. - livA));', fAO: AO_F + GLOW_F + '\n#ifdef USE_CLEARCOAT\n' + LAMPS_F(true) + '\n#endif', fOut: 'outgoingLight = min(outgoingLight, vec3(2.6));' }); m.userData.u = u; return m }
    // a car from the paint shop wears its own two materials (finish.js); everybody else's are left exactly as they are
    const FXU = 'uniform vec4 uFxA, uFx2; uniform vec3 uFx3;', mkFx = () => { const u = { ...U, uLiv: { value: null }, uLivOn: { value: 0 }, uFlop: { value: new THREE.Color(0, 0, 0) }, uFlopA: { value: 0 }, uFxA: { value: new THREE.Vector4() }, uFx2: { value: new THREE.Vector4() }, uFx3: { value: new THREE.Vector3() } }; const m = mat(THREE.MeshPhysicalMaterial, { roughness: .4, metalness: 0, clearcoat: 1, clearcoatRoughness: .03 }, {
      key: 'paintfx', uniforms: u, vHead: INFO_V + 'varying vec2 vLuv;' + FX_V, vMain: 'vInfo = info; vLuv = uv;' + FX_VM, fHead: INFO_F + lamps + 'varying vec2 vLuv; uniform sampler2D uLiv; uniform float uLivOn; uniform vec3 uFlop; uniform float uFlopA; float livA;' + FXU + FX_F,
      fColor: `livA = 0.; vec3 lvC = vec3(0.); if (uLivOn > .5) { vec4 lv = texture2D(uLiv, vLuv); livA = lv.a; lvC = lv.rgb / max(livA, .001); }`,
      fNormal: 'float flp = pow(1. - saturate(dot(normal, normalize(vViewPosition))), 1.6); diffuseColor.rgb = mix(diffuseColor.rgb, uFlop, flp * uFlopA); { vec3 n0 = normal; float r0 = roughnessFactor; fxShade(int(uFx2.w + .5), uFxA, uFx2.rgb, uFx3, vInfo.y, diffuseColor.rgb, roughnessFactor, metalnessFactor, normal); diffuseColor.rgb = mix(diffuseColor.rgb, lvC, livA); metalnessFactor *= 1. - livA; roughnessFactor = mix(roughnessFactor, r0, livA); normal = normalize(mix(normal, n0, livA)); }',
      fEmis: '#ifdef USE_CLEARCOAT\nclearcoatNormal = fxCoatN;\n#endif', fAO: AO_F + GLOW_F + '\n#ifdef USE_CLEARCOAT\n' + LAMPS_F(true) + '\n#endif', fOut: 'outgoingLight = min(outgoingLight, vec3(2.6));' }); m.userData.u = u; return m }
    this.paint = this.fx ? mkFx() : mk(); this.paint2 = this.fx ? mkFx() : mk(); if (this.fx) this.paintW = mkFx() // wheels in the colour of the body can be told otherwise
    const plain = U => mat(THREE.MeshStandardMaterial, {}, { key: 'solid', noise: false, uniforms: U, vHead: INFO_V + `uniform vec4 uPal[${SOLID.length}]; uniform float uMet[${SOLID.length}]; varying vec4 vPal; varying float vMet; varying float vDisc;`, vMain: `vInfo = info; int pi = int(info.x + .5); vPal = uPal[pi]; vMet = uMet[pi]; vDisc = abs(info.x - ${SOLID.indexOf('Disc')}.) < .5 ? 1. : 0.;`,
      fHead: INFO_F + lamps + 'varying vec4 vPal; varying float vMet; varying float vDisc; uniform float uHeat;', fColor: 'diffuseColor.rgb = vPal.rgb;', fRough: 'roughnessFactor = vPal.a;', fMetal: 'metalnessFactor = vMet;', fEmis: 'totalEmissiveRadiance += vDisc * vec3(1.6, .22, .03) * uHeat;', fAO: AO_F + GLOW_F + LAMPS_F(false), fOut: 'outgoingLight = min(outgoingLight, vec3(3.));' })
    if (this.fx) { // the smaller parts, each with a recipe of its own
      const n = SOLIDX.length, v4 = () => ({ value: Array.from({ length: n }, () => new THREE.Vector4()) }), u = this.sfx = { ...U, uSxA: v4(), uSx2: v4(), uSx3: v4() }
      this.solid = mat(THREE.MeshPhysicalMaterial, { clearcoat: 1, clearcoatRoughness: .03 }, { key: 'solidfx', uniforms: u, vHead: INFO_V + `uniform vec4 uPal[${n}]; uniform float uMet[${n}]; varying vec4 vPal; varying float vMet; varying float vDisc; varying float vIx;` + FX_V, vMain: `vInfo = info; int pi = int(info.x + .5); vIx = info.x; vPal = uPal[pi]; vMet = uMet[pi]; vDisc = abs(info.x - ${SOLID.indexOf('Disc')}.) < .5 ? 1. : 0.;` + FX_VM,
        fHead: INFO_F + lamps + `varying vec4 vPal; varying float vMet; varying float vDisc; varying float vIx; uniform float uHeat; uniform vec4 uSxA[${n}], uSx2[${n}], uSx3[${n}]; int sxi;` + FX_F, fColor: 'diffuseColor.rgb = vPal.rgb; sxi = int(vIx + .5);', fRough: 'roughnessFactor = vPal.a;', fMetal: 'metalnessFactor = vMet;',
        fNormal: 'fxCoat = uSx3[sxi].w; fxCoatR = abs(uSxA[sxi].w); { vec4 fa = uSxA[sxi]; fa.w = fa.w < 0. ? -fa.w : 0.; if (fa.w > 0.) fxCoatR = .02; fxShade(int(uSx2[sxi].w + .5), fa, uSx2[sxi].rgb, uSx3[sxi].rgb, vInfo.y, diffuseColor.rgb, roughnessFactor, metalnessFactor, normal); }',
        fEmis: 'totalEmissiveRadiance += vDisc * vec3(1.6, .22, .03) * uHeat;\n#ifdef USE_CLEARCOAT\nclearcoatNormal = fxCoatN;\n#endif', fLit: '#ifdef USE_CLEARCOAT\nmaterial.clearcoat = fxCoat; material.clearcoatRoughness = max(fxCoatR, .0525);\n#endif',
        fAO: AO_F + GLOW_F + '{ vec3 ir = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) / max(diffuseColor.rgb, vec3(.01)); reflectedLight.indirectDiffuse += ir * fxSheen; }' + LAMPS_F(false), fOut: 'outgoingLight = min(outgoingLight, vec3(3.));' })
      this.dressU = { ...U, uPal: { value: SOLID.map(() => new THREE.Vector4()) }, uMet: { value: SOLID.map(() => 0) } }; this.dress = plain(this.dressU) // whoever drives it keeps their own overalls
    } else this.solid = plain(U)
    this.lamp = mat(THREE.MeshStandardMaterial, { roughness: .18 }, { key: 'lamp', noise: false, uniforms: U, vHead: INFO_V + 'uniform float uLamp[6]; uniform vec3 uGlowC; varying float vLm; varying vec3 vLc;', vMain: `vInfo = info; int li = int(info.x + .5); vLm = uLamp[li]; vLc = li == 0 ? vec3(${LAMP_COL[0]}) : li == 1 ? vec3(${LAMP_COL[1]}) : li == 2 ? vec3(${LAMP_COL[2]}) : li == 3 ? vec3(${LAMP_COL[3]}) : li == 4 ? vec3(${LAMP_COL[4]}) : uGlowC;`,
      fHead: INFO_F + 'varying float vLm; varying vec3 vLc;', fColor: 'diffuseColor.rgb = mix(vLc, vec3(.8), .12) * .55;', fEmis: 'totalEmissiveRadiance += vLc * vLm;' })
    // far panes first, then near ones: two materials that stay as they are. One double-sided material would be rebuilt by three.js twice a frame, for every car
    const pane = side => mat(THREE.MeshPhysicalMaterial, { color: 0x0c1213, roughness: .03, metalness: 0, transparent: true, opacity: .42, side, depthWrite: false, specularIntensity: 1, ior: 1.6 }, { key: 'glass', noise: false, uniforms: U, vHead: INFO_V, vMain: 'vInfo = info;', fHead: INFO_F + lamps, fAO: LAMPS_F(false),
      fOut: 'outgoingLight = min(outgoingLight, vec3(3.)); float gs = max(max(outgoingLight.r, outgoingLight.g), outgoingLight.b); diffuseColor.a = clamp(diffuseColor.a + gs * .55 + .35 * pow(1. - abs(dot(normal, normalize(vViewPosition))), 4.), 0., .97);' }); this.glass = pane(THREE.FrontSide); this.glassB = pane(THREE.BackSide)
    this.lens = mat(THREE.MeshPhysicalMaterial, { color: 0xffffff, roughness: .02, transparent: true, opacity: .10, depthWrite: false, ior: 1.5 }, { key: 'lens', noise: false, uniforms: U, fOut: 'outgoingLight = min(outgoingLight, vec3(3.)); float gs = max(max(outgoingLight.r, outgoingLight.g), outgoingLight.b); float up = smoothstep(.55, .9, inverseTransformDirection(normal, viewMatrix).y); diffuseColor.a = clamp(diffuseColor.a * (1. - .6 * up) + gs * mix(.5, .07, up), 0., mix(.9, .42, up));' }) // lamp glass glints; a pane facing the ceiling stays clear enough to see the works underneath
    this.red = mat(THREE.MeshPhysicalMaterial, { color: 0x7a0000, roughness: .06, transparent: true, opacity: .72, depthWrite: false }, { key: 'red', noise: false, uniforms: U })
    this.plateM = mat(THREE.MeshStandardMaterial, { roughness: .35 }, { key: 'plate', noise: false, uniforms: U })
    this.mats = { paint: this.paint, paint2: this.paint2, solid: this.solid, lamp: this.lamp, glass: this.glass, glassB: this.glassB, lens: this.lens, red: this.red, plate: this.plateM }; if (this.fx) { this.mats.paintW = this.paintW; this.mats.dress = this.dress }
  }
  windows(on) { this.glass.visible = this.glassB.visible = on }
  // what only the driver sees: the surround of the windscreen, the marks on a dial. Seen from outside, the car is exactly as it was
  inside(on) {
    if (on && !this.trim && this.meta.inside) {
      const g = pack(this.meta.inside.map(({ m, r, p }) => { const P = p.map(([x, y, z]) => new THREE.Vector3(y, z, x)), ring = P[0].distanceTo(P[P.length - 1]) < 1e-4; if (ring) P.pop(); return { g: new THREE.TubeGeometry(P.length > 2 ? new THREE.CatmullRomCurve3(P, ring) : new THREE.LineCurve3(...P), P.length > 2 ? P.length * 3 : 1, r, P.length > 2 ? 10 : 6, ring), m: new THREE.Matrix4(), id: SOLID.indexOf(m) } }))
      for (let i = 1, a = g.attributes.info.array; i < a.length; i += 2) a[i] = .1; this.trim = new THREE.Mesh(g, this.solid); this.body.add(this.trim) // as dark as what is round it
    }
    if (this.trim) this.trim.visible = on
  }
  // slim: the same part from the light model. The full one is what you look at. Light bodywork stands in for it in wet roads and polished floors, light wheels cast the shadow of the full ones: neither can be told apart.
  // (Bodywork casts its own shadow, and wheels are reflected as they are: those two do show.)
  mesh(geos, parent, slim, body = true, own = null) {
    for (const k in geos) {
      if (k === 'glass') { const b = new THREE.Mesh(geos[k], this.glassB); b.renderOrder = 3; parent.add(b); if (slim?.[k] && body) this.full.push(b) }
      const put = g => { const m = new THREE.Mesh(g, own?.[k] || this.mats[k]); m.castShadow = !['glass', 'lens', 'red', 'lamp', 'plate'].includes(k); m.receiveShadow = k !== 'glass' && k !== 'lens'; if (k === 'glass') m.renderOrder = 3; if (k === 'lens' || k === 'red') m.renderOrder = 4; parent.add(m); return m }, m = put(geos[k])
      if (!slim?.[k]) continue; if (!body && !m.castShadow) continue; const l = put(slim[k]); l.visible = false; if (!body) { m.castShadow = false; this.cast.push(l) } else { l.castShadow = false; this.full.push(m); this.slim.push(l); if (k === 'glass') { const b = new THREE.Mesh(slim[k], this.glassB); b.renderOrder = 2.9; b.visible = false; parent.add(b); this.slim.push(b) } }
    }
    return parent
  }
  build() {
    const { meta } = this.kit, nodes = this.nodes, lo = (this.fx && this.opt.slim ? apart(this.opt.slim) : this.opt.slim?.nodes) || {}, own = this.fx ? { solid: this.dress } : null, rim = this.fx ? { paint: this.paintW, paint2: this.paintW } : null; this.cast = []; this.full = []; this.slim = []; this.mesh(nodes.body, this.body, lo.body)
    if (nodes.driver) { this.driver = this.mesh(nodes.driver, new THREE.Group(), lo.driver, true, own); this.body.add(this.driver); this.driver.visible = !!this.opt.driver || !!this.meta.sitter } // a Grand Prix car is shown with its overalls in
    if (nodes.roof_up) { this.roofs = ['roof_down', 'roof_up'].map(n => { const g = this.mesh(nodes[n], new THREE.Group(), lo[n]); this.body.add(g); return g }); this.top(false) } // a canvas roof, folded and raised: one of the two is on show
    const [px, py, pz, up = .82, stow = 0] = meta.pop || [1.66, .525, .66, .82, .82]; this.popA = [up, stow] // where the lamps hinge, how far they rise, how far they sink out of sight
    for (const s of ['L', 'R']) if (nodes['popup_' + s]) { // lamps hinge at their rear edge
      const h = new THREE.Group(), g = this.mesh(nodes['popup_' + s], new THREE.Group(), lo['popup_' + s]), pv = [s === 'L' ? py : -py, pz, px]; h.position.set(...pv); g.position.set(-pv[0], -pv[1], -pv[2]); h.add(g); this.body.add(h); (this.pop ||= []).push(h)
    }
    for (const a of meta.axles) for (const s of [1, -1]) {
      const hub = new THREE.Group(), spin = this.mesh(nodes['wheel_' + a.kit], new THREE.Group(), lo['wheel_' + a.kit], false, rim), cal = nodes['caliper_' + a.kit] && this.mesh(nodes['caliper_' + a.kit], new THREE.Group(), lo['caliper_' + a.kit], false)
      hub.position.set(a.y * s, a.r, a.x); const turn = new THREE.Group(); turn.rotation.y = s > 0 ? 0 : Math.PI; hub.add(turn); turn.add(spin); if (cal) turn.add(cal)
      this.group.add(hub); this.wheels.push({ hub, spin, s, a })
    }
    for (const s of meta.spins || []) if (nodes[s.node]) { // wheels of a movement, and the key: each turns about its own arbor
      const h = new THREE.Group(), g = this.mesh(nodes[s.node], new THREE.Group()), p = [s.pivot[1], s.pivot[2], s.pivot[0]]; h.position.set(...p); g.position.set(-p[0], -p[1], -p[2]); h.add(g); this.body.add(h); (this.spins ||= []).push({ h, ...s })
    }
    this.popT = 0
  }
  setLook(L) {
    this.look = L; const set = (m, c, fin, pearl) => { const f = FINISH[fin || 'gloss'], u = m.userData.u; m.color.copy(lin(c)); m.roughness = f[0]; m.metalness = f[1]; m.clearcoat = f[2]; m.clearcoatRoughness = f[3]; u.uFlop.value.copy(lin(pearl || c)); u.uFlopA.value = pearl ? .85 : 0; if (this.fx) m.clearcoat = Math.max(1e-4, f[2]); else m.needsUpdate = true } // one program for every finish: nothing to rebuild while a slider moves
    set(this.paint, L.paint || '#cc1111', L.finish, L.pearl); set(this.paint2, L.paint2 || '#111114', L.finish2 || 'gloss', L.pearl2); const rim2 = !!this.kit.nodes.wheel_F?.paint2, coats = this.fx ? [this.paint, this.paint2, this.paintW] : [this.paint, this.paint2]
    if (this.fx) rim2 ? set(this.paintW, L.paint2 || '#111114', L.finish2 || 'gloss', L.pearl2) : set(this.paintW, L.paint || '#cc1111', L.finish, L.pearl)
    for (const n of SOLID) { const p = [...PAL[n]], c = L.pal?.[n]; if (c) { const q = Array.isArray(c) ? c : [c]; const k = lin(q[0]); p[0] = k.r; p[1] = k.g; p[2] = k.b; if (q[1] != null) p[3] = q[1]; if (q[2] != null) p[4] = q[2] } const i = SOLID.indexOf(n); this.u.uPal.value[i].set(p[0], p[1], p[2], p[3]); this.u.uMet.value[i] = p[4]; if (this.fx) { this.dressU.uPal.value[i].set(p[0], p[1], p[2], p[3]); this.dressU.uMet.value[i] = p[4] } }
    if (this.fx) for (const r of rulesOf(this.kit.id)) { const a = SOLID.indexOf(r.from), b = SOLIDX.indexOf(r.to); this.u.uPal.value[b].copy(this.u.uPal.value[a]); this.u.uMet.value[b] = this.u.uMet.value[a] }
    for (const m of coats) { m.userData.u.uLiv.value = L.livery || null; m.userData.u.uLivOn.value = L.livery ? 1 : 0 }
    if (L.tan) for (const m of rim2 ? coats.slice(1) : [this.paint2]) m.userData.u.uLivOn.value = 0 // the scheme stops at the tan points
    if (this.fx) this.setFinish(L.fx || {})
    if (!this.fx || this.plateM.map !== (L.plate || null)) { this.plateM.map = L.plate || null; this.plateM.needsUpdate = true }
  }
  // recipes from the paint shop, by the name of the part. A part without one is as the factory made it
  setFinish(fx) {
    for (const [n, m] of [['Paint', this.paint], ['Paint2', this.paint2], ['PaintW', this.paintW]]) { const u = m.userData.u, r = fx[n] || (n === 'PaintW' ? fx[this.kit.nodes.wheel_F?.paint2 ? 'Paint2' : 'Paint'] : null); if (!r) { u.uFx2.value.w = 0; continue } const q = cook(r); m.color.copy(q.c); m.roughness = q.ro; m.metalness = q.me; m.clearcoat = Math.max(1e-4, q.co); m.clearcoatRoughness = q.cr; u.uFlopA.value = 0; u.uFxA.value.set(...q.A); u.uFx2.value.set(q.c2.r, q.c2.g, q.c2.b, q.k); u.uFx3.value.set(q.c3.r, q.c3.g, q.c3.b) }
    for (const [i, n] of SOLIDX.entries()) { const r = fx[n], A = this.sfx.uSxA.value[i], B = this.sfx.uSx2.value[i], C = this.sfx.uSx3.value[i]; if (!r) { A.set(0, 0, 0, .1); B.set(0, 0, 0, 0); C.set(0, 0, 0, 0); continue } const q = cook(r); this.u.uPal.value[i].set(q.c.r, q.c.g, q.c.b, q.ro); this.u.uMet.value[i] = q.me; A.set(q.A[0], q.A[1], q.A[2], q.A[3] > 0 ? -q.A[3] : q.cr); B.set(q.c2.r, q.c2.g, q.c2.b, q.k); C.set(q.c3.r, q.c3.g, q.c3.b, q.co) }
    const g = fx.Glass; for (const m of [this.glass, this.glassB]) { m.color.set(g ? g.c : 0x0c1213); if (g) m.color.multiplyScalar(.35); m.opacity = g ? .16 + .76 * (g.d ?? .35) : .42 }
  }
  lights({ head = 0, tail = 0, brake = 0, rev = 0, amber = 0, drl = 0, glow = 0, heat = 0 }) { const l = this.u.uLamp.value; l[0] = .06 + head; l[1] = .05 + tail + brake; l[2] = .04 + amber; l[3] = .08 + drl; l[4] = .05 + rev; l[5] = this.meta.glow ? 1.15 : .05 + glow; this.u.uHeat.value = heat }
  shade(k) { const m = this.meta; const o = this.sh ||= new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: shadeTexture(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); o.material.opacity = k; o.scale.set(m.w * 1.62, 1, m.len * 1.2); o.position.set(0, .012, m.mid || 0); o.renderOrder = 1; this.group.add(o) }
  // the room it stands in, for its paint to reflect
  env(t, k = 1) { for (const n in this.mats) { this.mats[n].envMap = t; this.mats[n].envMapIntensity = k } }
  // seen in a reflection, or not
  mirrored(on) { for (const m of this.full) m.visible = !on; for (const m of this.slim) m.visible = on }
  top(up) { this.roofs?.forEach((g, i) => { g.visible = !!up === !!i }) }
  popups(t) { if (this.pop) for (const h of this.pop) h.rotation.x = (1 - t) * this.popA[1] - t * this.popA[0] }
  // the balance keeps its own time, the train follows the road wheels, the key follows the spring
  // the gun on a roof looks where the car is going to be, and sits back when it has spoken
  // a weathervane swings into the wind of its own passage; a rocking chair rolls on its runners when the porch under it speeds up or slows down
  // a fan at speed is a blur with blades in it: the blades turn slowly enough to be seen, a disc of streaks does the rest
  turn(t, roll, wound, v) { if (this.spins) for (const s of this.spins) {
    if (s.kind === 'fan') {
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), on = v ? 1 : .22; s.t = t; s.w ??= on; s.w += (on - s.w) * Math.min(1, dt * 1.4); s.h.rotation.z += s.w * 9 * dt
      if (v && !s.blur) { s.blur = new THREE.Mesh(new THREE.RingGeometry(s.r[0], s.r[1], 64), new THREE.MeshStandardMaterial({ map: streaks(), transparent: true, depthWrite: false, roughness: .45, metalness: .5 })); s.blur.position.set(s.pivot[1], s.pivot[2], s.pivot[0] - .060); s.blur.rotation.y = Math.PI; this.body.add(s.blur) }
      if (s.blur) { s.blur.rotation.z += (13 + 6 * (1 - (v?.seal ?? 1))) * dt; s.blur.material.opacity = .62 * s.w } continue
    }
    if (s.kind === 'aim') {
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), p = s.pivot; s.t = t; s.a ??= 0; this.kick = Math.max(0, (this.kick || 0) - dt * 2.2); const q = this.kick * this.kick, to = v ? Math.max(-.75, Math.min(.75, (v.r || 0) * s.k + (v.speed < 1 ? Math.sin(t * .5) * .16 : 0))) : 0
      s.a += (to - s.a) * (1 - Math.exp(-dt * 3.2)); s.h.rotation.set(-q * .11, s.a, 0, 'YXZ'); s.h.position.set(p[1] - Math.sin(s.a) * q * .13, p[2], p[0] - Math.cos(s.a) * q * .13); s.tip = [s.muzzle[1] - p[1], s.muzzle[2] - p[2], s.muzzle[0] - p[0]]; continue
    }
    if (s.kind === 'valve') { // the weight on the steam valve: still when cool, restless when warm, dancing when hot
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), hot = v ? 1 - (v.boost ?? 1) : .30, e = hot * hot, p = s.pivot; s.t = t; s.n = (s.n || 0) + dt * (5 + 26 * hot); s.h.position.y = p[2] + Math.abs(Math.sin(s.n)) * (.0006 + .012 * e); s.h.rotation.set(Math.sin(s.n * 1.31) * .20 * e, (s.a = (s.a || 0) + dt * 7 * e), Math.cos(s.n * .87) * .20 * e); continue
    }
    if (s.kind === 'ear') { // blown back by speed, thrown outwards in a bend, never quite still
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), air = v ? Math.min(1, v.speed / 48) ** 1.4 : 0; s.t = t; s.a ??= 0; s.w ??= 0; s.b ??= 0; s.o ??= 0
      const back = v ? 1.02 * air + Math.sin(t * 21 + s.side * 1.2) * .10 * air + Math.max(-.12, Math.min(.12, v.ax * .012)) : Math.sin(t * .8 + s.side) * .012, out = v ? .03 + .15 * air + Math.min(.30, Math.max(0, -s.side * v.ay) * .032) + Math.sin(t * 17 + s.side * 2) * .05 * air : 0
      s.w += ((back - s.a) * 62 - s.w * 6.5) * dt; s.a += s.w * dt; s.o += ((out - s.b) * 62 - s.o * 6.5) * dt; s.b = Math.max(0, s.b + s.o * dt); s.h.rotation.set(s.a, 0, s.side * s.b, 'ZYX'); continue
    }
    if (s.kind === 'tail') { // wags: slowly when nothing is happening, faster on a scent, and with all its might after a good result
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), on = v ? v.trail || 0 : 0, g = this.glad || 0; s.t = t; s.k = (s.k ?? .9) + ((v ? 1.3 + 1.9 * on + 2.4 * g : .85) - (s.k ?? .9)) * Math.min(1, dt * 3); s.n = (s.n || 0) + dt * s.k * 6.283; s.b ??= 0
      const wide = v ? .15 + .15 * on + .22 * g : .20 * (.25 + .75 * Math.max(0, Math.sin(t * .45)) ** .5), lean = v ? Math.max(-.22, Math.min(.22, v.ay * .020)) : 0; s.b += (lean - s.b) * Math.min(1, dt * 5); s.h.rotation.set(v ? -Math.min(.16, v.speed * .0032) : 0, 0, Math.sin(s.n) * wide + s.b); continue
    }
    if (s.kind === 'nod') { // a piglet with its head on a spring, looking out of the back window: it agrees with the road, and when the car has gone quiet the head sinks and stays down
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), z = v ? v.calm || 0 : 0; s.t = t; s.a ??= 0; s.w ??= 0; s.z ??= 0; s.z += ((z > .92 ? 1 : 0) - s.z) * (1 - Math.exp(-dt * (z > .92 ? 1.1 : 9)))
      const go = v ? v.ax * 1.5 + (v.surface ? Math.sin(t * 27) * 9 : 0) + Math.sin(t * 9.5) * 2.4 * Math.min(1, v.speed / 16) + Math.sin(t * 2.1) * .5 : Math.sin(t * 5.6) * 3.2 * Math.max(0, Math.sin(t * .42)) ** 3
      s.w += (go * (1 - .93 * s.z) - (s.a - .46 * s.z) * 42 - s.w * (1.7 + 8 * s.z)) * dt; s.a = Math.max(-.42, Math.min(.56, s.a + s.w * dt)); s.h.rotation.x = -s.a; continue
    }
    if (s.kind === 'hang') { // a coat hanger on its rail, a tag on its cord: left behind when the car goes, first to arrive when it stops, and never quite still in the wind
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), q = 9.81 / s.k, air = v ? Math.min(1, v.speed / 45) ** 2 : 0, n = Math.sin(t * 13 + s.side) * .6 + Math.sin(t * 21.7) * .4; s.t = t; s.a ??= 0; s.w ??= 0; s.b ??= 0; s.o ??= 0
      const ax = v ? v.ax / s.k + air * q * (.30 + .16 * n) : Math.sin(t * .8) * q * .012, ay = v ? (s.side > 0 ? -.35 : -1) * v.ay / s.k : 0
      s.w += (ax - q * Math.sin(s.a) - s.w * 2.2) * dt; s.a = Math.max(-1.25, Math.min(1.25, s.a + s.w * dt)); s.o += (ay - q * Math.sin(s.b) - s.o * 2.6) * dt; s.b = Math.max(-.9, Math.min(.9, s.b + s.o * dt))
      s.side > 0 ? s.h.rotation.set(s.a, s.b * .8, 0, 'YXZ') : s.h.rotation.set(s.a, 0, s.b); continue // the hanger turns on its hook, the tag swings
    }
    if (s.kind === 'vane' || s.kind === 'rock') {
      const dt = Math.min(.05, Math.max(0, t - (s.t ?? t))), vane = s.kind === 'vane'; s.t = t; s.a ??= vane ? .7 : 0; s.w ??= 0
      if (vane) { const gx = 1.9 + Math.sin(t * .37) * 1.1, gz = 1.2 + Math.sin(t * .53 + 2) * 1.6, x = (v ? v.vx : 0) + gx, z = (v ? v.vz : 0) + gz, k = Math.hypot(x, z); let e = Math.atan2(x, z) - (v ? v.yaw : 0) - s.a; e = Math.atan2(Math.sin(e), Math.cos(e)); s.w += (e * Math.min(70, 1 + k * 1.6) - s.w * (.9 + k * .10) + (v ? Math.sin(t * 13) * Math.min(4, k * .10) : 0)) * dt; s.a += s.w * dt; s.h.rotation.y = s.a }
      else { const f = v ? -v.ax * .85 + (v.surface ? Math.sin(t * 31) * 3 : 0) + Math.sin(t * 2.6) * .25 : Math.sin(t * 2.9) * .55; s.w += (f - s.a * 9.5 - s.w * .75) * dt; s.a += s.w * dt; if (Math.abs(s.a) > .52) { s.a = Math.sign(s.a) * .52; s.w *= -.25 } s.h.rotation.x = s.a; s.h.position.z = s.pivot[0] + s.a * .4 }
      continue
    }
    s.h.rotation[s.axis === 'x' ? 'z' : 'y'] = s.kind === 'balance' ? Math.sin(t * Math.PI * 5) * 2.2 : s.kind === 'key' ? wound * Math.PI * 14 : roll * s.k * .07 } }
  // pose from the simulation: v has x,z,yaw,pitch,roll,heave,delta,wheelRot; st (sim/stance.js) says where the body and every wheel stand
  pose(v, st) {
    this.group.position.set(v.x, st.y, v.z); this.group.rotation.set(-st.sl, v.yaw, st.bk, 'YXZ'); lean(v, this.meta.axles, st, this.fit ||= fitOf(this.kit)); this.body.position.y = st.heave; this.body.rotation.set(st.pitch, 0, st.roll)
    this.wheels.forEach((w, i) => { w.hub.position.y = w.a.r + st.up[i]; w.hub.rotation.y = w.a.steer ? v.delta : 0; w.spin.rotation.x = (w.a.kit === 'F' ? v.wheelRot[0] : v.wheelRot[1]) * w.s })
  }
  dispose() { this.trim?.geometry.dispose(); for (const k in this.mats) this.mats[k].dispose() }
}
