// Development viewer: dev.html?car=hachi&v=f34 , ?track=kiefernring&s=200&cam=chase
import '@fontsource-variable/bodoni-moda'; import '@fontsource-variable/archivo'
import * as THREE from 'three'
import { Stage } from './render/stage.js'; import { Museum } from './render/museum.js'; import { CarView, loadKit } from './render/carkit.js'; import { G } from './render/mat.js'
const Q = new URLSearchParams(location.search), stage = new Stage(document.querySelector('canvas'), Q.get('q') || 'high'), cam = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, .1, 3000)
const VIEWS = { f34: [4.6, 1.5, 6.2, .55], f34L: [-4.6, 1.5, 6.2, .55], r34: [4.4, 1.7, -6.0, .6], side: [8.2, 1.0, 0, .6], front: [0, 1.0, 8, .6], rear: [0, 1.2, -8, .6], hi: [4.5, 5, 6, .4], nose: [1.9, .9, 3.6, .55], tail: [1.6, 1.1, -3.7, .6], wheel: [2.7, .5, 2.4, .4], cabin: [1.6, 1.9, .9, .8] }
window.shot = async o => {
  if (o.car) {
    await document.fonts.ready; const m = window.mus ||= new Museum(stage, o.theme || 'gallery'); if (m.theme !== (o.theme || 'gallery')) m.build(o.theme || 'gallery')
    const kit = await loadKit(o.car, !!o.low), look = (await import('./data/cars.js').catch(() => ({}))).lookFor?.(o.car, o.variant || 0, o.look) || o.look || {}
    const v = new CarView(kit, look, { driver: !!o.driver }); v.lights({ drl: 1.5, head: o.head || 0, tail: o.tail || 0 }); v.popups(o.pop || 0); m.show(v); m.dress(o.dress || { colour: '#7a1f24', title: o.car, sub: 'Cam Turismo' })
    const p = VIEWS[o.v || 'f34']; const k = kit.meta.len / 4.4 * (o.zoom || 1); cam.position.set(p[0] * k, p[1] * (o.zoom || 1) + .14, p[2] * k); cam.lookAt(0, p[3] + .14, (o.v === 'nose' || o.v === 'wheel') ? kit.meta.len * .28 : o.v === 'tail' ? -kit.meta.len * .3 : 0); cam.updateProjectionMatrix()
    stage.grade({ uTone: 0, uExp: m.T.exposure, bloom: { strength: .10, radius: .5, threshold: 1.5 } }); m.update(0, cam); stage.render(m.scene, cam); m.update(0, cam); stage.render(m.scene, cam); return stage.renderer.info.render
  }
  return (await import('./devtrack.js')).shot(stage, cam, o)
}
window.ready = true
