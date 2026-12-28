// The two buildings you can walk through: the museum and the Turismo garage. Their light is worked out beforehand in Blender,
// one map for every group of lamps, so a room can be lit, dimmed or closed and still costs next to nothing to draw.
import * as THREE from 'three'
import { bytes, glb, json, once } from '../core/assets.js'
import { mat } from './mat.js'

const picture = async name => { const t = new THREE.Texture(await createImageBitmap(new Blob([await bytes(name)], { type: 'image/webp' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })); t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t }
export const loadBuilding = name => once('building:' + name, async () => {
  const [scene, info] = await Promise.all([glb(name + '.glb'), json(name + '.json')]), parts = {}, light = {}
  scene.traverse(o => { if (!o.isMesh) return; const n = info.light[o.name] || !o.parent?.name ? o.name : o.parent.name; const g = o.geometry.clone().applyMatrix4(o.matrixWorld); (parts[n.replace(/_\d+$/, '')] ||= {})[o.material.name] = g })
  await Promise.all(Object.keys(info.light).map(async k => { light[k] = await Promise.all((info.light[k].length > 3 ? 'ab' : 'a').split('').map(c => picture(`${name}_${k}${c}.webp`))) }))
  return { name, info, parts, light }
})

const NOTHING = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); NOTHING.needsUpdate = true
const LIGHT = `uniform sampler2D uLmA, uLmB; uniform vec3 uLc[4]; varying vec2 vLm;
vec3 lit(){ vec3 a = texture2D(uLmA, vLm).rgb; float b = texture2D(uLmB, vLm).r; a *= a; return uLc[0] * a.r + uLc[1] * a.g + uLc[2] * a.b + uLc[3] * b * b; }`
// what each surface is made of
const FACE = {
  Wall: 'diffuseColor.rgb *= .985 + .03 * fbm(vWP.zy * 1.7 + vWP.xx) ; float sk = smoothstep(.115, .12, vWP.y); diffuseColor.rgb *= mix(.80, 1., sk) * mix(1., .55, smoothstep(.0045 + fwidth(vWP.y), .0, abs(vWP.y - .1175)));',
  Ceil: 'diffuseColor.rgb *= .985 + .02 * vn(vWP.xz * .8);',
  Feature: 'diffuseColor.rgb *= .96 + .06 * fbm(vWP.zy * vec2(1.3, 3.)); diffuseColor.rgb *= mix(.45, 1., smoothstep(.115, .12, vWP.y));',
  Stone: 'diffuseColor.rgb *= .93 + .10 * fbm(vWP.xz * 2.1) + .04 * (vn(vWP.xz * 60.) - .5);',
}
const MIRROR = 'uniform sampler2D uMirror; uniform mat4 uMirrorM; uniform float uMirrorOn;'
// polished stone: large slabs, a fine joint, and the room standing on its head in it
const SLAB = `vec2 fw = vWP.xz / 1.6; vec2 fc = floor(fw); float fr0 = h21(fc + 17.), fn = fbm(vWP.xz * .62 + fr0 * 9.), fs = vn(vWP.xz * 42.); diffuseColor.rgb *= (.90 + .13 * fn + .035 * fs) * (.965 + .06 * fr0);
  vec2 jg = abs(fract(fw + .5) - .5) * 1.6; vec2 jf = fwidth(vWP.xz) * .75; float jt = max(1. - smoothstep(.0014, .0032 + jf.x, jg.x), 1. - smoothstep(.0014, .0032 + jf.y, jg.y)); jt *= 1. - smoothstep(.004, .10, max(jf.x, jf.y)); diffuseColor.rgb *= 1. - .34 * jt;`
const SHINE = (a, b, p) => `if (uMirrorOn > .5) { vec4 mp = uMirrorM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w; vec3 vd = normalize(cameraPosition - vWP); float fr = ${a} + ${b} * pow(1. - saturate(vd.y), ${p}); vec2 jt2 = vec2(fs - .5, vn(vWP.xz * 42. + 9.) - .5) * .004;
  vec3 m = textureLod(uMirror, mu + jt2 * .4, .8).rgb * .4 + textureLod(uMirror, mu + jt2, 2.4).rgb * .35 + textureLod(uMirror, mu, 4.2).rgb * .25; outgoingLight = outgoingLight * (1. - fr * .6) + min(m, vec3(3.)) * fr; }`

// One material for one surface in one room. All of the same kind share a program
export function face(kind, colour, room, extra = {}) {
  const floor = /Floor/.test(kind), light = extra.swap || 'lit()'; return mat(THREE.MeshBasicMaterial, { color: colour, side: THREE.FrontSide, ...extra.params }, { key: 'house' + kind + (extra.key || ''), uniforms: { ...room.u, ...extra.uniforms }, vHead: 'varying vec2 vLm;', vMain: 'vLm = uv;', fHead: LIGHT + (floor ? MIRROR : '') + (extra.head || ''),
    fColor: (floor ? extra.slab || SLAB : FACE[kind] || '') + (extra.colour || ''), fOut: `outgoingLight = diffuseColor.rgb * ${light} ${extra.lit || ''};` + (floor ? extra.shine || SHINE('.030', '.50', '4.') : '') }, false)
}
// The light of one room. set(levels, colours): how far up each group of lamps is
export class Light {
  constructor(b, part) { const [a, c] = b.light[part] || []; this.top = b.info.light[part] || [1, 1, 1, 1]; this.u = { uLmA: { value: a || NOTHING }, uLmB: { value: c || NOTHING }, uLc: { value: [0, 1, 2, 3].map(() => new THREE.Vector3()) } } }
  set(i, level, c = [1, 1, 1]) { const k = level * (this.top[i] ?? 0); this.u.uLc.value[i].set(c[0] * k, c[1] * k, c[2] * k) }
}
export const plain = (c, r = .6, m = 0, p = {}) => mat(THREE.MeshStandardMaterial, { color: c, roughness: r, metalness: m, ...p }, { key: 'housePlain', noise: false }, false)
export const glow = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) })
// lettering, drawn once and hung on a wall
export function sign(w, h, px, draw) { const c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext('2d'); draw(g, c.width, c.height); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t }

// Which rooms can be seen from where the camera stands: through a doorway, and through the next one behind it.
// cells: { id: { doors: [{ to, p: [four corners], open }] } }
const M4 = new THREE.Matrix4(), V4 = new THREE.Vector4()
export function seen(cells, from, cam) {
  const out = new Set([from]); M4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)
  const look = (id, box, trail) => { for (const d of cells[id].doors) {
    if (trail.includes(d.to) || !cells[d.to] || d.open === 0) continue; let x0 = 9, x1 = -9, y0 = 9, y1 = -9, behind = 0
    for (const p of d.p) { V4.set(p[0], p[1], p[2], 1).applyMatrix4(M4); if (V4.w < .05) { behind++; continue } const x = V4.x / V4.w, y = V4.y / V4.w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
    if (behind === d.p.length) continue; let b = behind ? box : [Math.max(box[0], x0), Math.min(box[1], x1), Math.max(box[2], y0), Math.min(box[3], y1)]; if (b[0] >= b[1] || b[2] >= b[3]) continue; out.add(d.to); look(d.to, b, [...trail, d.to])
  } }; look(from, [-1.02, 1.02, -1.02, 1.02], [from]); return out
}
