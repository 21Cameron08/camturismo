// The Turismo studio: a dark stage, a glossy floor, and one band of light on the horizon in the colour of the marque.
import { shadeTexture } from './carkit.js'
import * as THREE from 'three'
import { mat } from './mat.js'

const box = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o }
// the light on the backdrop at height y, a radians away from straight behind the car
const GLOW = 'vec3 backdrop(float a, float y, vec3 c){ float w=exp(-a*a*2.6); return vec3(.010,.011,.013)+vec3(.018,.019,.022)*exp(-y*.16)+c*w*(.30*exp(-y*1.0)+.11*exp(-y*.33))+mix(c,vec3(1.),.45)*exp(-a*a*9.)*1.1*exp(-y*y/.012); }'
const FLOOR = glow => ({ uniforms: { uGlow: glow }, key: 'studiofloor', fHead: 'uniform sampler2D uMirror; uniform mat4 uMirrorM; uniform float uMirrorOn; uniform vec3 uGlow;' + GLOW,
  fColor: 'float fd = length(vWP.xz); float fn = fbm(vWP.xz * .7); diffuseColor.rgb *= (.80 + .28 * fn) * mix(1.25, .28, smoothstep(1.5, 13., fd));', fRough: 'roughnessFactor = .36 + .10 * fn;',
  fOut: `outgoingLight = outgoingLight / (1. + 9. * dot(outgoingLight, vec3(.333))) * smoothstep(9., 2.2, length(vWP.xz)); if (uMirrorOn > .5) { vec4 mp = uMirrorM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w; float fr = .11 + .62 * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.2); vec2 jt = (vec2(vn(vWP.xz * 90.), vn(vWP.xz * 90. + 40.)) - .5) * .005;
    vec3 m = textureLod(uMirror, mu + jt * .4, .6).rgb * .45 + textureLod(uMirror, mu + jt, 2.2).rgb * .35 + textureLod(uMirror, mu, 4.).rgb * .2; outgoingLight += m * fr; } else { vec3 rd = normalize(vWP - cameraPosition); float b = dot(vWP.xz, rd.xz), k = dot(rd.xz, rd.xz), t = (-b + sqrt(max(b * b + k * (576. - dot(vWP.xz, vWP.xz)), 0.))) / k; vec2 h = vWP.xz + rd.xz * t; outgoingLight += backdrop(atan(h.x, -h.y), -rd.y * t + .25, uGlow) * (.11 + .62 * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.2)); }` })
// dark marques still need a colour that can be seen as light
export function glowOf(hex) { const c = new THREE.Color(hex), h = {}; c.getHSL(h); return c.setHSL(h.h, h.s < .12 ? h.s : Math.min(.95, h.s * 1.15 + .12), Math.min(.62, Math.max(.46, h.l))) }

export class Studio {
  constructor(stage) { this.stage = stage; this.theme = 'studio'; this.T = { name: 'Turismo', dark: 1, exposure: 1.0, env: .62 }; this.scene = new THREE.Scene(); this.build() }
  build() {
    const s = this.scene; s.clear(); s.background = new THREE.Color('#050607'); this.glow = { value: new THREE.Color('#8fa0b0') }
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(90, 90).rotateX(-Math.PI / 2), mat(THREE.MeshStandardMaterial, { color: '#2b2d31', envMapIntensity: .22 }, FLOOR(this.glow), false)); this.floor.receiveShadow = true; s.add(this.floor)
    // the backdrop curves round; the light rises from the line where it meets the floor
    this.back = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 18, 96, 1, true).translate(0, 7, 0), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { c: this.glow }, vertexShader: 'varying vec3 p; void main(){ p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: 'varying vec3 p; uniform vec3 c; float h(vec2 q){ return fract(sin(dot(q,vec2(12.98,78.23)))*43758.5); } ' + GLOW + ' void main(){ vec3 k=backdrop(atan(p.x,-p.z),max(p.y,0.),c); gl_FragColor=vec4(k+(h(gl_FragCoord.xy)-.5)*.0035,1.); }' })); s.add(this.back)
    this.spin = new THREE.Group(); s.add(this.spin)
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: shadeTexture(), transparent: true, depthWrite: false, opacity: 1, polygonOffset: true, polygonOffsetFactor: -2 })); this.blob.position.y = .004; this.spin.add(this.blob)
    const key = this.key = new THREE.DirectionalLight('#fff4e4', 2.5); key.position.set(3.5, 9, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 24 }); key.shadow.radius = 6; key.shadow.bias = -.0009; key.shadow.normalBias = .035; s.add(key, key.target)
    this.rims = [-1, 1].map(x => { const l = new THREE.DirectionalLight('#ffffff', 1.5); l.position.set(x * 8, 2.6, -7); s.add(l); return l }); s.add(new THREE.HemisphereLight('#dfe6ee', '#1a1b1e', .34))
    this.env()
  }
  env() { // one long softbox overhead, two strips at the sides, the coloured horizon behind
    const e = new THREE.Scene(), bm = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })
    e.add(new THREE.Mesh(new THREE.BoxGeometry(40, 14, 40), new THREE.MeshBasicMaterial({ color: '#0b0c0e', side: THREE.BackSide }))); e.children[0].position.y = 5
    e.add(box(3.4, .05, 15, bm('#fff8ee', 11), -1.2, 7.4, 0), box(.7, .05, 17, bm('#eaf1ff', 9), 5.2, 6.4, 0), box(.7, .05, 17, bm('#eaf1ff', 7), -7, 6.2, 0), box(.1, 1.1, 14, bm('#ffffff', 2.8), 17, 3.2, 1), box(.1, 1.1, 14, bm('#e8efff', 2.2), -17, 3.2, 1), box(12, 1.6, .1, bm('#ffffff', 1.3), 0, 4.4, 18), box(26, .9, .1, new THREE.MeshBasicMaterial({ color: this.glow.value.clone().multiplyScalar(3.4) }), 0, .6, -18), box(40, .1, 40, bm('#101113'), 0, -1, 0))
    this.scene.environment?.dispose?.(); this.scene.environment = this.stage.pmrem.fromScene(e, .010, .1, 60).texture; this.scene.environmentIntensity = this.T.env
  }
  dress({ colour }) { const c = glowOf(colour); if (this.glow.value.equals(c)) return; this.glow.value.copy(c); for (const l of this.rims) l.color.copy(c).lerp(new THREE.Color('#ffffff'), .35); this.env() }
  show(view) { if (this.view) this.spin.remove(this.view.group); this.view = view; if (view) { this.spin.add(view.group); view.group.position.set(0, 0, 0); const m = view.meta; this.blob.scale.set(m.w * 1.75, 1, m.len * 1.27); this.blob.position.z = m.mid } }
  update(dt, cam) { this.stage.mirror(this.scene, cam, 0, undefined, [this.floor, this.blob]) }
}
