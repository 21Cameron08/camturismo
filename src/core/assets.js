// Assets come from files next to the page, or from inside the page itself in the single-file offline build.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
const embedded = id => typeof document === 'undefined' ? null : document.getElementById('ct:' + id)
export async function bytes(name) {
  const el = embedded(name)
  if (el) { const s = atob(el.textContent.trim()), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u.buffer }
  const r = await fetch(new URL('assets/' + name, document.baseURI)); if (!r.ok) throw new Error('Missing asset ' + name); return r.arrayBuffer()
}
export const json = async name => JSON.parse(new TextDecoder().decode(await bytes(name)))
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const cache = new Map()
export const once = (key, fn) => { if (!cache.has(key)) cache.set(key, fn().catch(e => { cache.delete(key); throw e })); return cache.get(key) }
export const glb = name => once('glb:' + name, async () => { const g = await loader.parseAsync(await bytes(name), ''); g.scene.updateMatrixWorld(true); return g.scene })
// let go of something that can be fetched again
export const drop = key => cache.delete(key)
