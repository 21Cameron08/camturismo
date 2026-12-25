// Before the lights go out, everything that can be seen on this circuit is prepared once, behind the loading page:
// shaders are built, shapes and pictures handed to the graphics card. Otherwise it would happen corner by corner, as small stops in the first lap.
import * as THREE from 'three'
// Forests and crowds cast their shadows with materials of their own. Sharing one with single objects makes three.js look its shader up again at every change from one to the other
const MANY = new THREE.MeshDepthMaterial(), MANY_C = new THREE.MeshDepthMaterial()
const HOT = new WeakSet(), BATCH = 350e3, wait = () => new Promise(r => setTimeout(r))
const size = o => { const g = o.geometry; return g ? (g.index ? g.index.count : g.attributes.position?.count || 0) / 3 * (o.isInstancedMesh ? o.count : 1) : 0 }
export async function warm(stage, world, cam, onStep = () => {}) {
  const r = stage.renderer, scene = world.scene, was = [], L = [], rt = stage.rt
  scene.traverse(o => { if (o.isLight || o === scene) return; if (o.isInstancedMesh) o.customDepthMaterial ??= o.instanceColor ? MANY_C : MANY; was.push([o, o.visible, o.frustumCulled]); const d = o.isMesh || o.isPoints || o.isSprite || o.isLine; if (d && !HOT.has(o)) L.push(o) })
  try {
    // graphics drivers build shaders side by side when they are asked for all of them at once
    r.setRenderTarget(rt); const ready = r.compileAsync(scene, cam); r.setRenderTarget(null); await ready; onStep(.3)
    world.warming = true; rt.scissorTest = true; rt.scissor.set(0, 0, 2, 2) // drawn in full, shown in four pixels
    for (const [o] of was) { o.frustumCulled = false; o.visible = !(o.isMesh || o.isPoints || o.isSprite || o.isLine) }
    for (let i = 0; i < L.length;) { const now = []; let n = 0; while (i < L.length && (!now.length || n < BATCH)) { n += size(L[i]); now.push(L[i++]) } for (const o of now) o.visible = true; r.setRenderTarget(rt); r.render(scene, cam); r.setRenderTarget(null); for (const o of now) { o.visible = false; HOT.add(o) } onStep(.3 + .7 * i / L.length); await wait() }
  } finally { world.warming = false; rt.scissorTest = false; rt.scissor.set(0, 0, rt.width, rt.height); r.setRenderTarget(null); for (const [o, v, f] of was) { o.visible = v; o.frustumCulled = f } }
}
