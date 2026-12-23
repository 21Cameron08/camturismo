// The gallery: showroom themes share one interface so new halls can be added to THEMES.
import * as THREE from 'three'
import { mat, G } from './mat.js'

const box = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o }
export const THEMES = {
  gallery: { name: 'White Gallery', wall: '#efeeea', floor: '#b9b7b1', ceil: '#f4f3f0', key: 1.55, env: .42, dark: 0, exposure: .95 },
  nocturne: { name: 'Night Opening', wall: '#23252b', floor: '#3b3d42', ceil: '#0e0f12', key: 2.4, env: .34, dark: 1, exposure: 1.0 },
}
const FLOOR = { key: 'floor', fHead: 'uniform sampler2D uMirror; uniform mat4 uMirrorM; uniform float uMirrorOn;',
  fColor: 'float fn = fbm(vWP.xz * .55) , fs = vn(vWP.xz * 38.); diffuseColor.rgb *= .90 + .16 * fn + .03 * fs; vec2 jg = abs(fract(vWP.xz / 4. + .5) - .5) * 4.; float jt = 1. - smoothstep(.0, .012 + length(fwidth(vWP.xz)) * .8, min(jg.x, jg.y)); diffuseColor.rgb *= 1. - .35 * jt;',
  fRough: 'roughnessFactor = .34 + .12 * fn;',
  fOut: `if (uMirrorOn > .5) { vec4 mp = uMirrorM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w; float fr = .035 + .55 * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 4.);
    vec3 m = textureLod(uMirror, mu, 1.2).rgb * .3 + textureLod(uMirror, mu + vec2(.003, .004) * (fs - .5), 2.6).rgb * .4 + textureLod(uMirror, mu, 4.2).rgb * .3; outgoingLight = mix(outgoingLight, m, fr * 1.5) ; }` }

export class Museum {
  constructor(stage, theme = 'gallery') {
    this.stage = stage; this.scene = new THREE.Scene(); this.lamps = []; this.build(theme)
  }
  build(theme) {
    const T = this.T = THEMES[theme]; this.theme = theme; const s = this.scene; s.clear()
    const M = (c, r = .9) => mat(THREE.MeshStandardMaterial, { color: c, roughness: r }, { key: 'plain', noise: false }, false)
    const W = (c, r = .92) => mat(THREE.MeshStandardMaterial, { color: c, roughness: r }, { key: 'wall', noise: false, fAO: `float wy = vWP.y; float wa = mix(.62, 1., smoothstep(-.1, 1.7, wy)) * mix(.80, 1., smoothstep(7.4, 5.2, wy)); wa *= mix(1., .62, smoothstep(-8.6, -11., vWP.z)); reflectedLight.indirectDiffuse *= wa; reflectedLight.directDiffuse *= wa;` }, false)
    const wall = this.wallM = W(T.wall), trim = M(T.dark ? '#111216' : '#d9d7d1'), ceil = M(T.ceil), black = M('#16171a', .5)
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), mat(THREE.MeshStandardMaterial, { color: T.floor, envMapIntensity: .55 }, FLOOR, false)); this.floor.receiveShadow = true; s.add(this.floor)
    // main hall 30 x 20 m, feature wall at z = -8.5, openings left and right lead to more galleries
    const H = 7.2, zb = -8.5
    this.feature = new THREE.Mesh(new THREE.PlaneGeometry(19, H), mat(THREE.MeshStandardMaterial, { color: '#8f1d1d', roughness: .88 }, { key: 'feature', fColor: 'diffuseColor.rgb *= .96 + .06 * fbm(vWP.xy * vec2(1.3, 3.));' }, false)); this.feature.position.set(0, H / 2, zb); this.feature.receiveShadow = true; s.add(this.feature)
    for (const sx of [-1, 1]) {
      s.add(box(.5, H, .7, wall, sx * 9.75, H / 2, zb), box(5.4, 2.2, .7, wall, sx * 12.7, H - 1.1, zb), box(1.2, H, .7, wall, sx * 16, H / 2, zb))
      s.add(box(.35, H, 24, wall, sx * 16.6, H / 2, 3.4)) // side walls
      const far = box(8, H, .3, wall, sx * 13, H / 2, zb - 9); far.receiveShadow = true; s.add(far, box(.3, H, 9, wall, sx * 9.4, H / 2, zb - 4.6), box(.3, H, 9, wall, sx * 16.8, H / 2, zb - 4.6))
    }
    s.add(box(34, H, .35, wall, 0, H / 2, 15.4)); s.add(box(19.5, .12, .05, trim, 0, .06, zb + .03))
    s.add(box(34, .3, 34, ceil, 0, H + .15, 0))
    const glow = this.glowM = new THREE.MeshBasicMaterial({ color: new THREE.Color(T.dark ? '#ffe6c4' : '#fffdf6').multiplyScalar(T.dark ? 3.2 : 1.8) })
    for (let k = -2; k <= 2; k++) { s.add(box(1.0, .05, 15, glow, k * 3.6, H - .02, 1)); s.add(box(1.14, .16, 15.2, black, k * 3.6, H + .02, 1)) }
    for (const sx of [-1, 1]) s.add(box(.8, .05, 6, glow, sx * 13, H - .02, zb - 4.6))
    // plinth with turntable
    const pm = M(T.dark ? '#34363b' : '#cfcdc7', .5); this.table = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(3.9, 3.9, .14, 128), pm); disc.position.y = .07; disc.receiveShadow = true; const lip = new THREE.Mesh(new THREE.TorusGeometry(3.9, .012, 8, 160).rotateX(Math.PI / 2), M('#8b8980', .4)); lip.position.y = .14
    this.disc = disc; this.table.add(disc, lip); s.add(this.table); this.spin = new THREE.Group(); this.spin.position.y = .14; this.table.add(this.spin)
    // contact shade under the exhibit
    const cv = document.createElement('canvas'); cv.width = 128; cv.height = 256; const g = cv.getContext('2d'); g.filter = 'blur(13px)'; g.fillStyle = '#000'; g.beginPath(); g.roundRect(28, 28, 72, 200, 22); g.fill()
    this.blobT = new THREE.CanvasTexture(cv); this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: this.blobT, transparent: true, depthWrite: false, opacity: 1, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.position.y = .004; this.spin.add(this.blob)
    // lettering on the wall
    this.wordC = document.createElement('canvas'); this.wordC.width = 2048; this.wordC.height = 776; this.wordT = new THREE.CanvasTexture(this.wordC); this.wordT.colorSpace = THREE.SRGBColorSpace; this.wordT.anisotropy = 8
    this.word = new THREE.Mesh(new THREE.PlaneGeometry(19, 7.2), mat(THREE.MeshStandardMaterial, { map: this.wordT, transparent: true, roughness: .7, depthWrite: false }, { key: 'word', noise: false }, false)); this.word.position.set(0, H / 2, zb + .012); s.add(this.word)
    // light
    const key = this.key = new THREE.DirectionalLight('#fff6e8', T.key); key.position.set(4.5, 9, 6.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 24 }); key.shadow.radius = 5; key.shadow.bias = -.0009; key.shadow.normalBias = .035; key.shadow.intensity = .75; s.add(key, key.target)
    const rim = new THREE.DirectionalLight('#dfe9ff', T.key * .55); rim.position.set(-7, 6, -5); s.add(rim); s.add(new THREE.HemisphereLight('#ffffff', '#b8b2a6', T.dark ? .10 : .42))
    s.environment = this.makeEnv(); s.environmentIntensity = T.env; s.background = new THREE.Color(T.dark ? '#08090b' : '#d8d7d3')
  }
  makeEnv() { // reflections: long soft boxes overhead, bright horizon, dark floor line for shape
    const e = new THREE.Scene(), D = this.T.dark, bm = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })
    e.add(new THREE.Mesh(new THREE.BoxGeometry(34, 9, 32), new THREE.MeshBasicMaterial({ color: D ? '#15171b' : '#6d6c69', side: THREE.BackSide }))); e.children[0].position.y = 2.4
    for (let k = -2; k <= 2; k++) e.add(box(1.1, .05, 17, bm(D ? '#ffe8cc' : '#fffaf0', D ? 14 : 15), k * 3.6, 6.4, 1)); e.add(box(34, .1, 32, bm(D ? '#0d0e10' : '#45433f'), 0, -1, 0)); e.add(box(19, 5, .1, bm(D ? '#1b1d22' : '#5a5956'), 0, 2, -9))
    e.add(box(.1, 3.2, 13, bm('#ffffff', D ? 2.5 : 3.6), 16, 3.2, 3), box(.1, 3.2, 13, bm('#eef4ff', D ? 2 : 2.6), -16, 3.2, 3), box(15, 4.6, .1, bm('#ffffff', D ? 1.2 : 1.9), 0, 2.4, 15))
    const t = this.stage.pmrem.fromScene(e, .012, .1, 60).texture; return t
  }
  // brand: colour + lettering for the wall behind the car
  dress({ colour, title = '', sub = '', ink = '#ffffff', year = '' }) {
    this.feature.material.color.set(colour); const c = this.wordC, g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'alphabetic'
    let fs = 330; g.font = `500 ${fs}px "Bodoni Moda Variable", "Bodoni 72", Didot, serif`; const w = g.measureText(title).width; if (w > 1500) { fs *= 1500 / w; g.font = `500 ${fs}px "Bodoni Moda Variable", "Bodoni 72", Didot, serif` }
    g.globalAlpha = .94; g.fillText(title, 1024, 375 + fs * .12); g.globalAlpha = .8; g.font = '500 30px "Archivo Variable", Helvetica, sans-serif'; g.letterSpacing = '9px'; g.fillText(sub.toUpperCase(), 1024, 375 + fs * .12 + 78); g.letterSpacing = '0px'; g.globalAlpha = 1; this.wordT.needsUpdate = true
  }
  show(view) { if (this.view) this.spin.remove(this.view.group); this.view = view; if (view) { this.spin.add(view.group); view.group.position.set(0, 0, 0); const m = view.meta; this.blob.scale.set(m.w * 1.75, 1, m.len * 1.27); this.blob.position.z = m.mid; const k = Math.max(1, (m.len / 2 + .45) / 3.9); this.disc.scale.set(k, 1, k); this.table.children[1].scale.set(k, 1, k) } }
  update(dt, cam) { this.stage.mirror(this.scene, cam, 0, undefined, [this.floor, this.blob]) }
}
