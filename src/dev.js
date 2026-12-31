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
    if (o.fx) look.fx = o.fx; const v = new CarView(kit, look, { driver: !!o.driver }); window.cv = v; if (o.win === 0) v.windows(false); v.lights({ drl: 1.5, head: o.head || 0, tail: o.tail || 0 }); v.popups(o.pop || 0); m.show(v); m.dress(o.dress || { colour: '#7a1f24', title: o.car, sub: 'Cam Turismo' })
    const p = VIEWS[o.v || 'f34']; const k = kit.meta.len / 4.4 * (o.zoom || 1); cam.position.set(p[0] * k, p[1] * (o.zoom || 1) + .14, p[2] * k); cam.lookAt(0, p[3] + .14, (o.v === 'nose' || o.v === 'wheel') ? kit.meta.len * .28 : o.v === 'tail' ? -kit.meta.len * .3 : 0); if (o.eye) { cam.position.set(...o.eye); cam.lookAt(...o.aim) } cam.updateProjectionMatrix()
    stage.grade({ uTone: 0, uExp: m.T.exposure, bloom: { strength: .10, radius: .5, threshold: 1.5 } }); m.update(0, cam); stage.render(m.scene, cam); m.update(0, cam); stage.render(m.scene, cam); return stage.renderer.info.render
  }
  return (await import('./devtrack.js')).shot(stage, cam, o)
}
window.again = () => { const m = window.mus; m.update(0, cam); stage.render(m.scene, cam) }
window.ready = true
// Cut-out photographs for the catalogue: rendered on white and on black, difference gives the transparency
window.thumb = async (ed, paint = 0, W = 460, H = 260) => {
  const { lookOf } = await import('./render/look.js'), { EDITIONS } = await import('./data/cars.js'); const m = window.mus ||= new Museum(stage, 'gallery'), kit = await loadKit(EDITIONS[ed].model), v = new CarView(kit, lookOf(ed, paint, kit.meta), {}); v.lights({ drl: 1 }); v.popups(0); m.show(v); m.scene.traverse(o => { if (o.isMesh) o.visible = false }); v.group.traverse(o => { if (o.isMesh) o.visible = true }); m.blob.visible = true
  const M = kit.meta, a = .62, r = 30, c = new THREE.PerspectiveCamera(10, W / H, 1, 100); c.position.set(Math.sin(a) * r, 5.2, Math.cos(a) * r); const span = Math.max(M.len * .92 + M.w * .5, M.h * 2.0 * W / H * .62); c.fov = 2 * Math.atan(span / 2 / (W / H) * .96 / r) * 180 / Math.PI; c.lookAt(0, M.h * .47 + .08, M.mid || 0); c.updateProjectionMatrix(); c.updateMatrixWorld()
  stage.grade({ uTone: 0, uExp: 1, uVig: 0, uGrain: 0, uBlur: 0, bloom: { strength: 0 } }); G.uMirrorOn.value = 0; const grab = bg => { m.scene.background = new THREE.Color(bg); stage.render(m.scene, c); const k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(stage.renderer.domElement, 0, 0, W, H); return [k, g, g.getImageData(0, 0, W, H)] }
  const [, , w] = grab('#ffffff'), [k, g, b] = grab('#000000'), o = g.createImageData(W, H); for (let i = 0; i < w.data.length; i += 4) { const px = (i / 4) % W, py = (i / 4 / W) | 0, ed = Math.min(1, px / 26, (W - 1 - px) / 26, (H - 1 - py) / 16), al = 255 - Math.max(0, ((w.data[i] - b.data[i]) + (w.data[i + 1] - b.data[i + 1]) + (w.data[i + 2] - b.data[i + 2])) / 3) * 255 / 243 - 9, f = al > 2 ? 255 / al : 0; for (let j = 0; j < 3; j++) o.data[i + j] = Math.min(255, b.data[i + j] * f); o.data[i + 3] = Math.max(0, Math.min(255, al)) * (al < 150 ? ed : 1) } g.putImageData(o, 0, 0); return k.toDataURL('image/webp', .84)
}
window.poster = (W, H) => { const k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(stage.renderer.domElement, 0, 0, W, H); return k.toDataURL('image/webp', .82) }
// walking about: window.stroll({ kind, own: [ids] | 'all', theme, at: id, eye: [x, z, yaw, pitch], keys }) puts you in front of a car, or anywhere
window.stroll = async o => {
  await (await import('./render/signs.js')).fonts(); const St = await import('./game/state.js'), { Walk } = await import('./game/walk.js'), { IDS } = await import('./data/cars.js'), k = JSON.stringify([o.kind, o.own, o.theme, o.set])
  if (window.wk?.k !== k) { window.wk?.dispose(); const S = St.fresh(7); S.settings.theme = o.theme || 'gallery'; Object.assign(S.settings, o.set); for (const id of o.own === 'all' ? IDS : o.own) { S.owned.push({ id, paint: 0, uid: S.uid++, up: { power: 0, tyres: 0, weight: 0 }, km: 100, cond: 1, wins: 0 }); S.catalogue[id] ||= 1 } S.active = o.active || 1; if (o.done) S.epilogue = true; if (o.won) (await import('./data/events.js')).EVENTS.slice(0, o.won).forEach((e, i) => { S.events[e.id] = { best: 1 + i * 7 % 3 } }); window.wk = await Walk.load(stage, o.kind || 'museum', S, {}); window.wk.k = k; window.wk.S_ = S }
  const w = window.wk; if (o.at) { const s = w.slots.find(q => q.id === o.at); w.put(await w.lookout(s)) } if (o.eye) w.put({ x: o.eye[0], z: o.eye[1], yaw: o.eye[2] || 0, pitch: o.eye[3] || 0 }); w.house.settle(w.me, w.slots); w.want = w.shift = o.shift || 0
  for (let i = 0; i < 300; i++) { w.tick(.05); await new Promise(r => setTimeout(r, 4)); const L = w.slots.filter(s => s.uid != null && s.near); if (i > 40 && L.every(s => w.fleet.settled(s)) && L.every(s => !s.fine || w.fleet.on.get(s)?.full)) break } if (o.sit) { const s = w.slots.find(q => q.id === o.sit); await w.sit(s); if (o.gaze) [w.sy, w.sp] = o.gaze } else w.stand()
  if (o.high) w.me.y = o.high; w.grade(); w.draw(0); w.draw(0); w.me.y = 1.62; return { cell: w.me.cell, near: w.near?.id, vis: [...w.vis], calls: stage.renderer.info.render.calls, tris: stage.renderer.info.render.triangles }
}
// a sheet of furniture: window.things([[name, turn], ...], file)
window.things = async (L, file, o = {}) => {
  const F = await import('./render/furniture.js'), T = await F.loadThings(file), M = F.finishes(), { THEMES } = await import('./render/museum.js'), sc = new THREE.Scene(), m = window.mus ||= new Museum(stage, 'gallery'); sc.background = new THREE.Color('#d8d7d3'); sc.environment = m.scene.environment; sc.environmentIntensity = .42; const key = new THREE.DirectionalLight('#fff6e8', 1.15); key.position.set(3.5, 9, 6.5); const rim = new THREE.DirectionalLight('#dfe9ff', .6); rim.position.set(-6, 6, -4); sc.add(key, rim, new THREE.HemisphereLight('#ffffff', '#b8b2a6', .42)); const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#b9b7b1', roughness: .9 })); sc.add(fl)
  const [name, turn = .5, near = 1, up = .3, at] = L, g = F.thing(T, M, name, o.tint); sc.add(g); const b = new THREE.Box3().setFromObject(g), c = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2; if (at) c.set(...at); const cam = new THREE.PerspectiveCamera(28, innerWidth / innerHeight, .05, 100), d = r / Math.tan(14 * Math.PI / 180) * .92 * near; cam.position.set(c.x + Math.sin(turn) * d * Math.cos(up), c.y + Math.sin(up) * d, c.z + Math.cos(turn) * d * Math.cos(up)); cam.lookAt(c); G.uMirrorOn.value = 0
  stage.grade({ uTone: 0, uExp: .95, uVig: .1, bloom: { strength: .05, radius: .45, threshold: 1.8 } }); stage.render(sc, cam); return Object.keys(T).length
}
// everybody, in stride: window.people(phase, amount, turn)
window.people = async (ph = 0, am = 0, turn = .5, near = 1) => {
  const C = await import('./render/crowd.js'), P = await C.loadPeople(), sc = new THREE.Scene(), m = window.mus ||= new Museum(stage, 'gallery'); sc.background = new THREE.Color('#d8d7d3'); sc.environment = m.scene.environment; sc.environmentIntensity = .42; const key = new THREE.DirectionalLight('#fff6e8', 1.15); key.position.set(3.5, 9, 6.5); sc.add(key, new THREE.HemisphereLight('#ffffff', '#b8b2a6', .42))
  const c = new C.Crowd({ scene: sc, things: [], dark: false, cellAt: () => '' }, { rooms: [], areas: [] }, P, 12); c.all.forEach((v, i) => { v.x = (i % 6 - 2.5) * .95; v.z = i < 6 ? 0 : -2.2; v.yaw = turn; v.p = ph + i * .5; v.a = am }); c.draw(null)
  const cam = new THREE.PerspectiveCamera(26, innerWidth / innerHeight, .05, 100); cam.position.set(0, 1.55, 9.5 * near); cam.lookAt(0, .86, 0); G.uMirrorOn.value = 0; stage.grade({ uTone: 0, uExp: .95, uVig: .1, bloom: { strength: .05, radius: .45, threshold: 1.8 } }); stage.render(sc, cam)
}
