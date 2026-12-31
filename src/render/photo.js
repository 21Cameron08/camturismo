// The catalogue photograph of a car that has been to the paint shop. Same place, same light and same lens as the pictures of all the others (see window.thumb in dev.js),
// but taken here and now, off screen: once in front of white and once in front of black, and the difference gives the transparency.
import * as THREE from 'three'
import { Museum, THEMES } from './museum.js'
import { CarView, shadeTexture } from './carkit.js'
import { G } from './mat.js'
const W = 460, H = 260, K = 2
export class Photo {
  constructor(stage) {
    this.stage = stage; const s = this.scene = new THREE.Scene(), T = THEMES.gallery; this.T = T; s.environment = Museum.prototype.makeEnv.call(this); s.environmentIntensity = T.env
    const key = new THREE.DirectionalLight('#fff6e8', T.key); key.position.set(4.5, 9, 6.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 24 }); key.shadow.radius = 5; key.shadow.bias = -.0009; key.shadow.normalBias = .035; key.shadow.intensity = .75; const rim = new THREE.DirectionalLight('#dfe9ff', T.key * .55); rim.position.set(-7, 6, -5); s.add(key, key.target, rim, new THREE.HemisphereLight('#ffffff', '#b8b2a6', .42)); this.key = key
    this.at = new THREE.Group(); this.at.position.y = .14; s.add(this.at); this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: shadeTexture(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.position.y = .004; this.at.add(this.blob)
    this.rt = new THREE.WebGLRenderTarget(W * K, H * K, { type: THREE.HalfFloatType, samples: 4 }); this.out = new THREE.WebGLRenderTarget(W * K, H * K, { depthBuffer: false })
  }
  take(kit, look) {
    const { stage, scene, rt, out } = this, r = stage.renderer, M = kit.meta, v = new CarView(kit, look, {}); v.lights({ drl: 1 }); v.popups(0); this.at.add(v.group); this.blob.scale.set(M.w * 1.75, 1, M.len * 1.27); this.blob.position.z = M.mid
    const a = .62, d = 30, c = new THREE.PerspectiveCamera(10, W / H, 1, 100), span = Math.max(M.len * .92 + M.w * .5, M.h * 2 * W / H * .62); c.position.set(Math.sin(a) * d, 5.2, Math.cos(a) * d); c.fov = 2 * Math.atan(span / 2 / (W / H) * .96 / d) * 180 / Math.PI; c.lookAt(0, M.h * .47 + .08, M.mid || 0); c.updateProjectionMatrix(); c.updateMatrixWorld()
    const u = stage.final.uniforms, keep = ['tex', 'uExp', 'uTone', 'uVig', 'uBlur', 'uSat', 'uFade', 'uGrain'].map(k => [k, u[k].value]), lift = u.uLift.value.clone(), on = G.uMirrorOn.value, shots = []
    try {
      Object.assign(u.uExp, { value: 1 }); u.uTone.value = 0; u.uVig.value = 0; u.uGrain.value = 0; u.uBlur.value = 0; u.uSat.value = 1; u.uFade.value = 1; u.uLift.value.set(0, 0, 0); u.tex.value = rt.texture; G.uMirrorOn.value = 0
      for (const bg of ['#ffffff', '#000000']) { scene.background = new THREE.Color(bg); r.setRenderTarget(rt); r.clear(); r.render(scene, c); r.setRenderTarget(out); stage.quad.render(r); const px = new Uint8Array(W * K * H * K * 4); r.readRenderTargetPixels(out, 0, 0, W * K, H * K, px); shots.push(this.small(px)) }
    } finally { r.setRenderTarget(null); for (const [k, x] of keep) u[k].value = x; u.uLift.value.copy(lift); G.uMirrorOn.value = on; this.at.remove(v.group); v.dispose() }
    const [w, b] = shots, k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d'), o = g.createImageData(W, H)
    for (let i = 0; i < w.length; i += 4) { const px = (i / 4) % W, py = (i / 4 / W) | 0, ed = Math.min(1, px / 26, (W - 1 - px) / 26, (H - 1 - py) / 16), al = 255 - Math.max(0, ((w[i] - b[i]) + (w[i + 1] - b[i + 1]) + (w[i + 2] - b[i + 2])) / 3) * 255 / 243 - 9, f = al > 2 ? 255 / al : 0; for (let j = 0; j < 3; j++) o.data[i + j] = Math.min(255, b[i + j] * f); o.data[i + 3] = Math.max(0, Math.min(255, al)) * (al < 150 ? ed : 1) }
    g.putImageData(o, 0, 0); return k.toDataURL('image/webp', .84)
  }
  small(px) { // the card hands it over upside down and twice as large
    const o = new Float32Array(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; for (let q = 0; q < K; q++) for (let p = 0; p < K; p++) { const j = ((H * K - 1 - y * K - q) * W * K + x * K + p) * 4; for (let n = 0; n < 4; n++) o[i + n] += px[j + n] / (K * K) } } return o
  }
}
// ---- the album: one picture per car that wears something of its own. Kept in the browser next to the save, but never at its expense
const KEY = 'cam-turismo.album', LIMIT = 1.6e6
export class Album {
  constructor() { try { this.L = JSON.parse(localStorage.getItem(KEY)) || {} } catch { this.L = {} } if (typeof this.L !== 'object' || Array.isArray(this.L)) this.L = {} }
  get(uid, sign) { const p = this.L[uid]; return p && p[0] === sign && /^data:image\//.test(p[1]) ? p[1] : null }
  put(uid, sign, url, own) {
    delete this.L[uid]; this.L[uid] = [sign, url]; for (const k of Object.keys(this.L)) if (!own.has(+k)) delete this.L[k]
    const keep = {}; let n = 0; for (const [k, p] of Object.entries(this.L).reverse()) { n += p[0].length + p[1].length; if (n > LIMIT) break; keep[k] = p } try { localStorage.setItem(KEY, JSON.stringify(keep)) } catch { this.clear() }
  }
  clear() { try { localStorage.removeItem(KEY) } catch { } } // no room: the save itself comes first
}
