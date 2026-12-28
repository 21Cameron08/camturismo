// Seats, stands, cases and the one thing in every room that explains the house it belongs to. Modelled in blender/halls/furniture.py.
import * as THREE from 'three'
import { glb, once } from '../core/assets.js'
import { mat } from './mat.js'
const PLAIN = { key: 'thing', noise: false }
const FINISH = {
  Matte: { roughness: .86 }, Satin: { roughness: .46 }, Gloss: { roughness: .10 }, Cloth: { roughness: .95 }, Metal: { roughness: .22, metalness: 1 }, Rough: { roughness: .48, metalness: .85 }, Tint: { roughness: .16, metalness: 1 },
}
export function finishes() {
  const M = {}; for (const k in FINISH) M[k] = mat(THREE.MeshStandardMaterial, { vertexColors: true, ...FINISH[k] }, PLAIN, false)
  M.Glass = new THREE.MeshPhysicalMaterial({ color: '#dfeeea', roughness: .03, transparent: true, opacity: .10, depthWrite: false }); M.Lit = new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(2.2, 2.2, 2.2) }); return M
}
export const loadThings = (file = 'furniture.glb') => once('things:' + file, async () => {
  const s = await glb(file), T = {}; s.traverse(o => { if (!o.isMesh) return; const n = o.parent && o.parent !== s && o.parent.name && !/^(Scene|)$/.test(o.parent.name) ? o.parent.name : o.name.replace(/_\d+$/, ''); (T[n] ||= []).push({ g: o.geometry, k: o.material.name, m: o.matrixWorld.clone() }) }); return T
})
const S = new THREE.Vector3(), dyed = (M, c) => M['Tint' + c] ||= mat(THREE.MeshStandardMaterial, { vertexColors: true, ...FINISH.Tint, color: new THREE.Color(c) }, PLAIN, false)
// one of something. tint: what the cups are made of
export function thing(T, M, name, tint) { const g = new THREE.Group(); g.name = name; for (const { g: geo, k, m } of T[name] || []) { let q = M[k] || M.Matte; if (k === 'Tint' && tint) q = dyed(M, tint); const o = new THREE.Mesh(geo, q); o.applyMatrix4(m); if (k === 'Glass') o.renderOrder = 5; g.add(o) } return g }
// many of the same, drawn in one go. at: [{ x, y, z, r }]
export function many(T, M, name, at, tint) { const out = new THREE.Group(), w = new THREE.Matrix4(); for (const { g: geo, k, m } of T[name] || []) { const o = new THREE.InstancedMesh(geo, k === 'Tint' && tint ? dyed(M, tint) : M[k] || M.Matte, at.length); at.forEach((p, i) => { w.makeRotationY(p.r || 0); if (p.s) w.scale(S.setScalar(p.s)); w.setPosition(p.x, p.y || 0, p.z).multiply(m); o.setMatrixAt(i, w) }); o.computeBoundingSphere(); out.add(o) } return out }
