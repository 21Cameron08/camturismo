// Development viewer: dev.html?car=hachi&v=f34 , ?track=kiefernring&s=200&cam=chase
import '@fontsource-variable/bodoni-moda'; import '@fontsource-variable/archivo'
import * as THREE from 'three'
import { Stage } from './render/stage.js'; import { Museum } from './render/museum.js'; import { CarView, loadKit } from './render/carkit.js'; import { G } from './render/mat.js'
const Q = new URLSearchParams(location.search), stage = new Stage(document.querySelector('canvas'), Q.get('q') || 'high'), cam = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, .1, 3000)
const VIEWS = { f34: [4.6, 1.5, 6.2, .55], f34L: [-4.6, 1.5, 6.2, .55], r34: [4.4, 1.7, -6.0, .6], side: [8.2, 1.0, 0, .6], front: [0, 1.0, 8, .6], rear: [0, 1.2, -8, .6], hi: [4.5, 5, 6, .4], nose: [1.9, .9, 3.6, .55], tail: [1.6, 1.1, -3.7, .6], wheel: [2.7, .5, 2.4, .4], cabin: [1.6, 1.9, .9, .8] }
window.shot = async o => {
  if (o.car) {
    await document.fonts.ready; const m = window.mus ||= new Museum(stage, o.theme || 'gallery'); if (m.theme !== (o.theme || 'gallery')) m.build(o.theme || 'gallery')
    const kit = await loadKit(o.car, !!o.low), look = o.look || (await import('./render/look.js')).lookOf(o.ed || o.car, o.paint || 0, kit.meta)
    const v = new CarView(kit, look, { driver: !!o.driver }); v.lights({ drl: 1.5, head: o.head || 0, tail: o.tail || 0 }); v.popups(o.pop || 0); m.show(v); m.dress(o.dress || { colour: '#7a1f24', title: o.car, sub: 'Cam Turismo' })
    const p = VIEWS[o.v || 'f34']; const k = kit.meta.len / 4.4 * (o.zoom || 1); cam.position.set(p[0] * k, p[1] * (o.zoom || 1) + .14, p[2] * k); cam.lookAt(0, p[3] + .14, (o.v === 'nose' || o.v === 'wheel') ? kit.meta.len * .28 : o.v === 'tail' ? -kit.meta.len * .3 : 0); if (o.eye) { cam.position.set(...o.eye); cam.lookAt(...o.aim) } cam.updateProjectionMatrix()
    stage.grade({ uTone: 0, uExp: m.T.exposure, bloom: { strength: .10, radius: .5, threshold: 1.5 } }); m.update(0, cam); stage.render(m.scene, cam); m.update(0, cam); stage.render(m.scene, cam); return stage.renderer.info.render
  }
  return (await import('./devtrack.js')).shot(stage, cam, o)
}
window.ready = true
// Cut-out photographs for the catalogue: rendered on white and on black, difference gives the transparency
window.thumb = async (ed, paint = 0, W = 460, H = 260) => {
  const { lookOf } = await import('./render/look.js'), { EDITIONS } = await import('./data/cars.js'); const m = window.mus ||= new Museum(stage, 'gallery'), kit = await loadKit(EDITIONS[ed].model), v = new CarView(kit, lookOf(ed, paint, kit.meta), {}); v.lights({ drl: 1 }); v.popups(0); m.show(v); m.scene.traverse(o => { if (o.isMesh) o.visible = false }); v.group.traverse(o => { if (o.isMesh) o.visible = true }); m.blob.visible = true
  const M = kit.meta, a = .62, r = 30, c = new THREE.PerspectiveCamera(10, W / H, 1, 100); c.position.set(Math.sin(a) * r, 5.2, Math.cos(a) * r); const span = Math.max(M.len * .92 + M.w * .5, M.h * 2.0 * W / H * .62); c.fov = 2 * Math.atan(span / 2 / (W / H) * .96 / r) * 180 / Math.PI; c.lookAt(0, M.h * .47 + .08, M.mid || 0); c.updateProjectionMatrix(); c.updateMatrixWorld()
  stage.grade({ uTone: 0, uExp: 1, uVig: 0, uGrain: 0, uBlur: 0, bloom: { strength: 0 } }); G.uMirrorOn.value = 0; const grab = bg => { m.scene.background = new THREE.Color(bg); stage.render(m.scene, c); const k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(stage.renderer.domElement, 0, 0, W, H); return [k, g, g.getImageData(0, 0, W, H)] }
  const [, , w] = grab('#ffffff'), [k, g, b] = grab('#000000'), o = g.createImageData(W, H); for (let i = 0; i < w.data.length; i += 4) { const px = (i / 4) % W, py = (i / 4 / W) | 0, ed = Math.min(1, px / 26, (W - 1 - px) / 26, (H - 1 - py) / 16), al = 255 - Math.max(0, ((w.data[i] - b.data[i]) + (w.data[i + 1] - b.data[i + 1]) + (w.data[i + 2] - b.data[i + 2])) / 3) * 255 / 243 - 9, f = al > 2 ? 255 / al : 0; for (let j = 0; j < 3; j++) o.data[i + j] = Math.min(255, b.data[i + j] * f); o.data[i + 3] = Math.max(0, Math.min(255, al)) * (al < 150 ? ed : 1) } g.putImageData(o, 0, 0); return k.toDataURL('image/webp', .84)
}
window.poster = (W, H) => { const k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(stage.renderer.domElement, 0, 0, W, H); return k.toDataURL('image/webp', .82) }
