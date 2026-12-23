// A circuit you can look at: sky, light, ground, scenery, city.
import * as THREE from 'three'
import { glb, json, once } from '../core/assets.js'
import { mat, G, NOISE } from './mat.js'
import { neonAtlas, adAtlas, banner, fonts } from './signs.js'
import { Track } from '../sim/track.js'

export const loadTrack = id => once('track:' + id, async () => new Track(await json(id + '.track.json')))
export const WEATHER = {
  // sun elevation and azimuth in degrees, colours, light levels
  golden: { el: 17, az: 222, sun: [1, .74, .45], sunI: 4.4, zenith: [.12, .25, .52], horizon: [.66, .62, .56], amb: 1.0, haze: .00095, glow: .75, cloud: .45, exp: .92, night: 0 },
  mist: { el: 21, az: 120, sun: [1, .88, .72], sunI: 2.6, zenith: [.36, .47, .60], horizon: [.72, .76, .78], amb: 1.25, haze: .0036, glow: .65, cloud: .6, exp: .95, night: 0 },
  noon: { el: 48, az: 200, sun: [1, .95, .86], sunI: 4.2, zenith: [.09, .24, .58], horizon: [.58, .70, .84], amb: 1.1, haze: .0008, glow: .3, cloud: .5, exp: .88, night: 0 },
  neon: { el: 62, az: 30, sun: [.42, .52, .85], sunI: .55, zenith: [.006, .009, .024], horizon: [.050, .036, .070], amb: .75, haze: .0016, glow: 0, cloud: .5, exp: 1.12, night: 1, wet: 1 },
  dry_night: { el: 62, az: 30, sun: [.42, .52, .85], sunI: .6, zenith: [.005, .008, .022], horizon: [.036, .034, .062], amb: .75, haze: .0009, glow: 0, cloud: .2, exp: 1.15, night: 1, wet: .15 },
}
const SKY = `vec3 skyCol(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHorizon,uZenith,pow(1.-exp(-h*3.4),.85)); float s=max(dot(d,uSun),0.);
  c+=uSunCol*(pow(s,900.)*18.+pow(s,60.)*.35+pow(s,7.)*.22)*(1.-uNight); return c; }`
const dome = cloud => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...G, uCloud: { value: cloud } }, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
  fragmentShader: `varying vec3 vD; uniform vec3 uSun,uSunCol,uHorizon,uZenith; uniform float uNight,uTime,uCloud; ${NOISE} ${SKY}
  void main(){ vec3 d=normalize(vD); vec3 c=skyCol(d);
    if(d.y>.01){ vec2 p=d.xz/(d.y+.12)*1.25+vec2(uTime*.004,0.); float n=fbm(p*1.3)+.35*fbm(p*4.7); float m=smoothstep(.62-uCloud*.32,.98,n)*smoothstep(.01,.20,d.y); float n2=fbm((p+uSun.xz*.09)*1.3)+.35*fbm(p*4.7+uSun.xz*.4); float lit=clamp(.62+(n-n2)*2.6,0.,1.);
      vec3 cl=mix(mix(uHorizon,uZenith,.35)*.8,uSunCol*1.05+uHorizon*.25,lit); cl=mix(cl,vec3(.030,.024,.044),uNight); c=mix(c,cl,m*mix(.82,.9,uNight)); }
    if(uNight>.5){ float a=atan(d.z,d.x); vec2 sp=d.xz/(d.y+.3)*170.; float sh=h21(floor(sp)); float st=step(.9975,sh)*smoothstep(.42,.05,length(fract(sp)-.5))*smoothstep(.10,.5,d.y); c+=st*(.12+.5*h21(floor(sp)+9.)); // far skyline
      for(int k=0;k<2;k++){ float fk=float(k); float q=a*(70.+fk*46.)+fk*17.; float id=floor(q); float hh=(.022+.075*pow(h21(vec2(id,3.+fk)),2.6))*(1.-fk*.30); if(d.y<hh&&d.y>-.02){ vec2 w=vec2(fract(q)*7.,d.y*620.); float on=step(.74,h21(floor(w)+id*7.)); vec2 f=fract(w); float wi=step(.25,f.x)*step(.35,f.y); c=mix(vec3(.012,.012,.024),vec3(1.,.72,.42)*mix(.5,1.,h21(vec2(id,9.))),on*wi*.42); if(hh-d.y<.0016&&h21(vec2(id,5.))>.72) c=vec3(1.4,.05,.03); break; } }
      vec3 mn=normalize(vec3(.45,.42,-.6)); c+=vec3(.9,.92,.85)*smoothstep(.99955,.9997,dot(d,mn))*1.3+vec3(.05,.055,.07)*pow(max(dot(d,mn),0.),90.); }
    gl_FragColor=vec4(c,1.); }` })

const col = a => new THREE.Color(...a), clamp = (v, a, b) => Math.min(b, Math.max(a, v))
const plainGeo = (g, m) => { const o = new THREE.BufferGeometry(); for (const k in g.attributes) { const a = g.attributes[k], n = a.itemSize, f = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) f[i * n + c] = a.getComponent(i, c); o.setAttribute(k, new THREE.BufferAttribute(f, n)) } o.setIndex(g.index.clone()); return o.applyMatrix4(m) }

export class World {
  static async make(stage, id, weather, onStep = () => {}) {
    onStep(.1, 'Surveying the circuit'); await fonts(); const [track, scene, props] = await Promise.all([loadTrack(id), glb(id + '.track.glb'), glb('props.glb')]); const w = new World(stage, id, track, scene, props)
    onStep(.45, 'Planting trees'); await new Promise(r => setTimeout(r)); w.setWeather(weather || (track.env === 'city' ? 'neon' : 'golden')); w.build(); onStep(.8, 'Opening the gates'); await new Promise(r => setTimeout(r)); return w
  }
  constructor(stage, id, track, gltf, props) {
    this.stage = stage; this.id = id; this.track = track; this.city = track.env === 'city'; this.scene = new THREE.Scene(); this.src = {}; gltf.traverse(o => { if (o.isMesh) this.src[o.name] = o.geometry })
    this.props = {}; props.traverse(o => { if (!o.isMesh) return; const n = Object.keys(track.data.inst).concat(['x']).includes(o.name) || /_lo$/.test(o.name) || !o.parent || !o.parent.name || o.parent.name === 'Scene' ? o.name : o.parent.name; (this.props[n.replace(/_\d$/, m => o.name === n ? m : '')] ||= []).push({ geo: plainGeo(o.geometry, o.matrixWorld), mat: o.material.name }) })
    this.cells = []; this.V = new THREE.Vector3()
  }
  setWeather(name) {
    const W = this.W = WEATHER[name], e = W.el * Math.PI / 180, a = W.az * Math.PI / 180; this.weather = name
    G.uSun.value.set(Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)); G.uSunCol.value.copy(col(W.sun)); G.uZenith.value.copy(col(W.zenith)); G.uHorizon.value.copy(col(W.horizon)); G.uHaze.value.set(W.haze, 0, this.city ? 70 : 45, W.glow); G.uNight.value = W.night; G.uWet.value = W.wet || 0
  }
  build() {
    const s = this.scene, W = this.W, T = this.track, D = T.data
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), dome(W.cloud)); this.sky.frustumCulled = false; this.sky.renderOrder = -10; s.add(this.sky); s.environment = this.env(); s.environmentIntensity = this.city ? 1 : .9
    const sun = this.sun = new THREE.DirectionalLight(col(W.sun), W.sunI); sun.castShadow = true; const R = 58; Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 320 }); sun.shadow.mapSize.setScalar(this.stage.q.shadow); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05; sun.shadow.intensity = this.city ? .8 : 1; s.add(sun, sun.target)
    s.add(new THREE.HemisphereLight(this.city ? new THREE.Color(.13, .12, .24) : col(W.zenith).lerp(col(W.horizon), .5), this.city ? new THREE.Color(.05, .045, .06) : new THREE.Color(.16, .17, .09), W.amb * (this.city ? 1.3 : .75)))
    this.uShade = { value: null }; this.uB = { value: new THREE.Vector4() }; this.uSC = { value: new THREE.Vector3() }
    if (this.city) { this.lampGrid(); this.buildCity() } else { this.bakeShade(); this.buildForest() }
    this.instances(); this.skid = new Skids(this); s.add(this.skid.mesh)
  }
  env() {
    const e = new THREE.Scene(); e.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 24), dome(this.W.cloud))); const add = (w, h, d, c, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(...c) })); m.position.set(x, y, z); e.add(m); m.lookAt(0, y, 0) }
    const gnd = new THREE.Mesh(new THREE.CircleGeometry(49, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: this.city ? new THREE.Color(.018, .017, .026) : new THREE.Color(.085, .092, .055) })); gnd.position.y = -1.6; e.add(gnd)
    let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647
    if (this.city) for (let i = 0; i < 46; i++) { const a = rnd() * 6.283, d = 14 + rnd() * 22, k = rnd(), c = k < .3 ? [3, .4, 1.2] : k < .55 ? [.3, 1.8, 2.8] : k < .8 ? [3, 1.7, .7] : [2.2, 2.2, 2.6]; add(.5 + rnd() * 2.6, 1 + rnd() * 7, .3, c.map(v => v * (.35 + rnd() * .9)), Math.cos(a) * d, 1 + rnd() * 11, Math.sin(a) * d) }
    else for (let i = 0; i < 90; i++) { const a = i / 90 * 6.283 + rnd() * .05, h = 5 + rnd() * 7, k = .5 + rnd() * .7; add(3.2, h, .3, [.022 * k, .040 * k, .022 * k], Math.cos(a) * 34, h / 2 - 2, Math.sin(a) * 34) }
    return this.stage.pmrem.fromScene(e, .008, .1, 100).texture
  }
  // Long tree shadows for the whole circuit in one map; real shadows take over near the cars
  bakeShade() {
    const T = this.track, b = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < T.n; i++) { b[0] = Math.min(b[0], T.x[i]); b[1] = Math.min(b[1], T.z[i]); b[2] = Math.max(b[2], T.x[i]); b[3] = Math.max(b[3], T.z[i]) }
    const pad = 60, sx = b[2] - b[0] + pad * 2, sz = b[3] - b[1] + pad * 2, S = Math.max(sx, sz), N = 2048, k = N / S, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, N, N)
    const sun = G.uSun.value, L = 1 / Math.tan(Math.asin(sun.y)), hx = -sun.x / Math.hypot(sun.x, sun.z), hz = -sun.z / Math.hypot(sun.x, sun.z); this.uB.value.set(b[0] - pad, b[1] - pad, 1 / S, 1 / S); g.fillStyle = 'rgba(0,0,0,.62)'; g.filter = 'blur(1.2px)'; g.beginPath()
    const H = { spruce0: [15, 2.9], spruce1: [18, 3.2], spruce2: [12, 2.6], birch0: [11, 3], birch1: [9, 3], grandstand: [10, 12], pitbuilding: [9, 18] }
    for (const n in H) for (const [x, y, , , sc] of T.data.inst[n] || []) { const h = H[n][0] * sc * L, r = H[n][1] * sc * .8, px = (x - b[0] + pad) * k, pz = (-y - b[1] + pad) * k, nx = -hz * r * k, nz = hx * r * k; g.moveTo(px + nx, pz + nz); g.lineTo(px + hx * h * k, pz + hz * h * k); g.lineTo(px - nx, pz - nz); g.lineTo(px - hx * r * k, pz - hz * r * k); g.closePath() }
    g.fill('nonzero'); const t = this.uShade.value = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.anisotropy = 4
  }
  get shadeU() { return { uShade: this.uShade, uB: this.uB, uSC: this.uSC, ...this.uLit } }
  buildForest() {
    const s = this.scene, U = this.shadeU, sh = 'uniform sampler2D uShade; uniform vec4 uB; uniform vec3 uSC;', AO = 'float bk = texture2D(uShade, (vWP.xz - uB.xy) * uB.zw).r; float nr = smoothstep(42., 54., distance(vWP.xz, uSC.xz)); reflectedLight.directDiffuse *= mix(1., bk, nr); reflectedLight.directSpecular *= mix(1., bk, nr); reflectedLight.indirectDiffuse *= .72 + .28 * bk;'
    const add = (name, m, recv = true, cast = false) => { if (!this.src[name]) return; const o = new THREE.Mesh(this.src[name], m); o.receiveShadow = recv; o.castShadow = cast; s.add(o); return o }
    add('Terrain', mat(THREE.MeshStandardMaterial, { vertexColors: true, roughness: 1, envMapIntensity: .35 }, { key: 'terrain', uniforms: U, fHead: sh,
      fColor: `float cd = distance(vWP, cameraPosition); float n1 = fbm(vWP.xz * .11), n2 = fbm(vWP.xz * 1.7), n3 = vn(vWP.xz * vec2(23., 21.)) * .6 + vn(vWP.xz * vec2(61., 57.)) * .4; float nk = 1. - smoothstep(12., 90., cd);
        vec3 base = diffuseColor.rgb; float green = smoothstep(.0, .05, base.g - max(base.r, base.b)); vec3 dry = vec3(.20, .155, .07), lush = vec3(.055, .105, .022); base = mix(base, mix(lush, dry, smoothstep(.40, .72, n1)), .38 * green); diffuseColor.rgb = base * (.62 + .55 * n2 + (.55 * n3 - .25) * nk) * (.80 + .4 * n1);`,
      fNormal: 'normal = normalize(normal + (viewMatrix * vec4(vn(vWP.xz * 14.) - .5, 0., vn(vWP.xz * 14. + 9.) - .5, 0.)).xyz * .55 * (1. - smoothstep(10., 70., distance(vWP, cameraPosition))));', fAO: AO }))
    add('Road', this.roadMat(U, sh, AO)); const vc = (key, o, p = {}) => mat(THREE.MeshStandardMaterial, { vertexColors: true, ...o }, { key, uniforms: U, fHead: sh, fAO: AO, ...p })
    add('Kerb', vc('kerb', { roughness: .62 }, { fColor: 'diffuseColor.rgb *= .72 + .35 * fbm(vWP.xz * 2.1); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.03), .35 * smoothstep(.5, .8, fbm(vWP.xz * .9)));' }), true)
    add('Rail', vc('rail', { roughness: .42, metalness: .55, side: THREE.DoubleSide }, { fColor: 'diffuseColor.rgb *= .78 + .3 * fbm(vWP.xy * 1.4 + vWP.zz);' }), true, true)
    add('Fence', this.fenceMat(U)); add('Dark', new THREE.MeshStandardMaterial({ color: 0x0c0c0d, roughness: .9 })); add('Ads', mat(THREE.MeshStandardMaterial, { map: adAtlas(), roughness: .5, side: THREE.DoubleSide }, { key: 'ads', uniforms: U, fHead: sh, fAO: AO }))
  }
  fenceMat(U) {
    return mat(THREE.MeshStandardMaterial, { color: 0x8a8f92, metalness: .6, roughness: .5, side: THREE.DoubleSide, transparent: true, depthWrite: false }, { key: 'fence', uniforms: U, vHead: 'attribute vec2 uv2x;', fColor: `vec2 fp = vec2(vWP.x + vWP.z, vWP.y); float dc = distance(vWP, cameraPosition); vec2 fq = abs(fract(vec2(fp.x + fp.y, fp.x - fp.y) * 7.) - .5); float fw = fwidth(fp.y) * 7. + .02; float ln = max(smoothstep(.5 - .07 - fw, .5, fq.x), smoothstep(.5 - .07 - fw, .5, fq.y)); diffuseColor.a = mix(ln * .85, .16, smoothstep(10., 34., dc));` })
  }
  roadMat(U, sh, AO) {
    const T = this.track, city = this.city, head = sh + `varying vec2 vRd; uniform float uLen; ${city ? 'uniform sampler2D uMirror; uniform mat4 uMirrorM; uniform float uMirrorOn, uMirrorY;' : ''}`
    return mat(THREE.MeshStandardMaterial, { vertexColors: true, roughness: .9, envMapIntensity: city ? (this.stage.q.mirror ? .08 : .6) : .5 }, { key: 'road' + city, uniforms: { ...U, uLen: { value: T.L } }, vHead: 'varying vec2 vRd;' + (city ? 'attribute vec3 lit; varying vec3 vLit;' : ''), vMain: 'vRd = vec2(uv.x, 1. - uv.y);' + (city ? 'vLit = lit;' : ''), fHead: head + (city ? 'varying vec3 vLit;' : ''),
      fColor: `float cd = distance(vWP, cameraPosition); vec2 rd = vRd; float rub = vColor.r, eg = vColor.g; float near = 1. - smoothstep(8., 60., cd);
        float ag = vn(rd * 46.) * .55 + vn(rd * 97.) * .45; float big = fbm(rd * vec2(.30, .11)); float bl = fbm(rd * vec2(.33, .19) + 11.); vec3 tar = ${city ? 'vec3(.040, .041, .046)' : 'vec3(.088, .086, .083)'}; tar *= .74 + .40 * bl + .22 * big; tar *= 1. + (ag - .5) * .85 * near;
        float pt = step(.80, h21(floor(rd * vec2(.28, .045)) + 3.)); tar *= 1. - .16 * pt; float seam = 1. - smoothstep(.01, .03 + fwidth(rd.x), abs(rd.x + .12 * sin(rd.y * .05))); tar *= 1. - .35 * seam;
        tar = mix(tar, vec3(.030, .029, .030), rub * ${city ? '.42' : '.50'} * (.86 + .22 * vn(rd * vec2(2.2, .06)))); diffuseColor.rgb = tar; float paint = 0.;
        float edm = eg > .8 ? abs(rd.x) / eg * (1. - eg) : 9.; float ew = fwidth(rd.x); paint = max(paint, smoothstep(.16 - ew, .16 + ew, edm) * (1. - smoothstep(.30 - ew, .30 + ew, edm)));
        ${city ? 'float ds2 = step(.5, fract(rd.y / 9.)); paint = max(paint, ds2 * (1. - smoothstep(.06, .07 + ew, abs(abs(rd.x) - 2.6))) * step(60., rd.y) * step(rd.y, uLen - 160.));' : ''}
        float sb = uLen - rd.y; if (rd.y < 1.1) { vec2 q = floor(vec2(rd.x / .55, rd.y / .55)); paint = max(paint, mod(q.x + q.y, 2.) < .5 ? 1. : 0.); if (mod(q.x + q.y, 2.) > .5) diffuseColor.rgb = vec3(.02); }
        if (sb < 118. && sb > 3.) { float k = floor((sb - 6.) / 9.); float lz = fract((sb - 6.) / 9.) * 9.; float sd = mod(k, 2.) < .5 ? 1. : -1.; float lx = rd.x - sd * 2.9; if (k >= 0. && abs(lx) < 1.35) { float fr = max(step(lz, .13), step(1.22, abs(lx)) * step(lz, 1.3)); paint = max(paint, fr); } }
        float wear = smoothstep(.28, .62, fbm(rd * 2.3) + .22); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .62, .60), paint * wear * .85);`,
      fRough: city ? `float pud = smoothstep(.40, .66, fbm(rd * vec2(.34, .10) + 4.) + .16 * smoothstep(.5, 1., eg)); float wetk = uWet; roughnessFactor = mix(.82, mix(.34, .05, pud), wetk); diffuseColor.rgb *= mix(1., mix(.62, .38, pud), wetk);` : 'roughnessFactor = mix(.93, .70, rub) - paint * .2;',
      fNormal: `normal = normalize(normal + (viewMatrix * vec4(ag - .5, 0., vn(rd * 46. + 5.) - .5, 0.)).xyz * ${city ? '.10 * (1. - pud)' : '.28'} * near);`, fAO: city ? 'reflectedLight.directDiffuse += diffuseColor.rgb * vLit;' : AO,
      fOut: city ? `if (uMirrorOn > .5) { vec4 mp = uMirrorM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w; float ds = distance(vWP, cameraPosition); float hy = abs(vWP.y - uMirrorY); float ok = (1. - smoothstep(.6, 3.2, hy)) * smoothstep(0., .02, mu.x) * smoothstep(1., .98, mu.x); vec2 jt = vec2((vn(rd * 9.) - .5) * .006, (vn(rd * 7. + 3.) - .5) * .02) * mix(1., .25, pud);
        float fr = .05 + .85 * pow(1. - saturate(dot(normalize(vNormal), normalize(vViewPosition))), 4.); float lod = mix(3.6, .8, pud); vec3 m = vec3(0.); for (int i = 0; i < 4; i++) m += min(textureLod(uMirror, mu + jt + vec2(0., (float(i) - 1.) * mix(.035, .003, pud)), lod).rgb, vec3(5.)); outgoingLight = mix(outgoingLight, outgoingLight * (1. - fr) + m * .25, clamp(fr * ok * uWet * mix(.75, 1.15, pud), 0., 1.)); }` : '' })
  }
  // Street light, shop fronts and signs splash onto everything near them (computed once per vertex)
  lampGrid() {
    const D = this.track.data, L = this.lampsL = [], P = (x, y, z, c, r) => L.push({ x, y: z, z: -y, c, r }), H = new THREE.Color(), neon = [[1, .16, .12], [1, .75, .35], [1, .7, .15], [1, .12, .55], [.9, .7, .35], [.15, .45, 1], [1, .25, .15], [.2, .9, .45], [1, .85, .8], [1, .55, .25], [.25, .9, 1], [1, .5, .12], [.2, 1, .5], [.6, .75, 1], [1, .35, .65], [1, .6, .2]]
    for (const [x, y, z, k] of D.lights) P(x, y, z, k === 0 ? [1.9, 1.12, .52] : k === 1 ? [1.15, 1.35, 1.6] : [2.0, 1.0, .3], k === 2 ? 11 : 17)
    this.lampN = L.length; for (const [x, y, z, , w, h, i, k] of D.signs) if (k < 2) P(x, y, z, neon[i].map(v => v * (k ? .55 : .9)), 9); for (const [x, y, z, , , st] of D.shops) P(x, y, z + 1.6, [[1, .82, .55], [.8, .95, 1], [1, .7, .45], [1, .9, .75]][st % 4].map(v => v * .75), 7)
    this.grid = new Map(); const cs = this.cs = 18; L.forEach((l, i) => { const k = Math.floor(l.x / cs) + ',' + Math.floor(l.z / cs); (this.grid.get(k) || this.grid.set(k, []).get(k)).push(i) })
  }
  near(x, z, fn) { const cs = this.cs, a = Math.floor(x / cs), b = Math.floor(z / cs); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const g = this.grid.get((a + i) + ',' + (b + j)); if (g) for (const k of g) fn(this.lampsL[k], k) } }
  litGeo(g) {
    const p = g.attributes.position, nr = g.attributes.normal, o = new Float32Array(p.count * 3); const nn = new THREE.Vector3()
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); nn.fromBufferAttribute(nr, i); let r = 0, q = 0, b = 0
      this.near(x, z, l => { const dx = l.x - x, dy = l.y - y, dz = l.z - z, d2 = dx * dx + dy * dy + dz * dz, R = l.r; if (d2 > R * R * 1.6) return; const d = Math.sqrt(d2), nl = Math.max((dx * nn.x + dy * nn.y + dz * nn.z) / d, 0) * .85 + .15; const f = nl * Math.exp(-d2 / (R * R) * 2.2) * 1.6 * (dy > -1 ? 1 : .2); r += l.c[0] * f; q += l.c[1] * f; b += l.c[2] * f })
      o[i * 3] = r; o[i * 3 + 1] = q; o[i * 3 + 2] = b }
    g.setAttribute('lit', new THREE.BufferAttribute(o, 3)); return g
  }
  buildCity() {
    const s = this.scene, D = this.track.data, LIT = { vHead: 'attribute vec3 lit; varying vec3 vLit;', vMain: 'vLit = lit;', fHead: 'varying vec3 vLit;', fAO: 'reflectedLight.directDiffuse += diffuseColor.rgb * vLit;' }
    const add = (name, m, lit = true, cast = false) => { if (!this.src[name]) return; const g = this.src[name]; if (lit && !g.attributes.lit) this.litGeo(g); const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.castShadow = cast; s.add(o); return o }
    const M = (key, o, p = {}) => mat(THREE.MeshStandardMaterial, { vertexColors: true, ...o }, { key, ...LIT, ...p })
    add('Ground', M('cityground', { roughness: .8, envMapIntensity: .6 }, { fColor: 'vec2 sl = abs(fract(vWP.xz / .6) - .5); float jn = 1. - smoothstep(.0, .06 + fwidth(vWP.x) * 2., .5 - max(sl.x, sl.y)); diffuseColor.rgb *= (.75 + .4 * fbm(vWP.xz * .7)) * (1. - .3 * jn);', fRough: 'roughnessFactor = mix(.85, .30 + .4 * fbm(vWP.xz * .4), uWet);' }))
    this.road = add('Road', this.roadMat({ uB: this.uB }, '', '')); add('Kerb', M('citykerb', { roughness: .5 }, { fColor: 'diffuseColor.rgb *= .7 + .4 * fbm(vWP.xz * 2.);', fRough: 'roughnessFactor = mix(.7, .3, uWet);' })); add('Matte', M('citymatte', { roughness: .72, side: THREE.DoubleSide }, { fColor: 'diffuseColor.rgb *= .72 + .4 * fbm(vWP.xz * .5 + vWP.yy * .7);' }), true, false)
    this.emit = add('Emit', mat(THREE.MeshBasicMaterial, { vertexColors: true, side: THREE.DoubleSide }, { key: 'cityemit', noise: false, fColor: 'diffuseColor.rgb *= 2.4;' }), false)
    add('Arrow', mat(THREE.MeshBasicMaterial, { vertexColors: true, side: THREE.DoubleSide }, { key: 'arrow', noise: false, vHead: 'varying vec2 vA;', vMain: 'vA = uv;', fHead: 'varying vec2 vA;', fColor: 'float ax = fract(vA.x * 2. - uTime * .9); float ch = step(.0, .5 - abs(ax - .25 - abs(vA.y - .5) * .5) * 2.4 - .18); diffuseColor.rgb *= mix(.05, 2.6, ch);' }), false)
    add('Water', mat(THREE.MeshStandardMaterial, { color: 0x02040a, roughness: .12, envMapIntensity: 1.2 }, { key: 'water', fNormal: 'vec2 wq = vWP.xz * .16; float wt = uTime * .5; float wa = vn(wq + wt * .4) + .5 * vn(wq * 2.7 - wt); float wb = vn(wq + 31. - wt * .3) + .5 * vn(wq * 2.3 + wt + 7.); normal = normalize(normal + (viewMatrix * vec4(wa - .75, 0., wb - .75, 0.)).xyz * .22 * (1. - smoothstep(200., 900., distance(vWP, cameraPosition)) * .7));',
      fOut: 'float la = vWP.x * .05; vec3 lc = mix(vec3(1., .55, .22), vec3(.9, .2, .5), h21(vec2(floor(la), 2.))); float lk = pow(.5 + .5 * sin(fract(la) * 6.283), 9.) * step(.45, h21(vec2(floor(la), 5.))); outgoingLight += lc * lk * smoothstep(.45, .95, vn(vWP.xz * vec2(.5, .9) + uTime * .7)) * .22;' }), false)
    this.buildings(D); this.signs(D); this.lampHalos(D)
  }
  buildings(D) {
    const B = D.buildings, g = new THREE.BoxGeometry(1, 1, 1).translate(0, .5, 0), im = new THREE.InstancedMesh(g, mat(THREE.MeshStandardMaterial, { roughness: .75, envMapIntensity: .5 }, { key: 'bld', vHead: 'attribute vec4 dim; varying vec3 vL; varying vec4 vDim; varying vec3 vNl;', vMain: 'vL = vec3(position.x * dim.x, position.y * dim.y, position.z * dim.z); vDim = dim; vNl = normal;', fHead: 'varying vec3 vL; varying vec4 vDim; varying vec3 vNl;',
      fColor: `float sd = floor(vDim.w / 10.); float sty = floor(mod(vDim.w, 10.)); vec2 wu = abs(vNl.x) > .5 ? vec2(vL.z + vDim.z * .5, vL.y) : vec2(vL.x + vDim.x * .5, vL.y); float topf = step(.5, vNl.y); float W = abs(vNl.x) > .5 ? vDim.z : vDim.x; float cw = sty < 2. ? 2.2 : sty < 4. ? 3.4 : 1.5; cw = W / max(floor(W / cw), 1.); float fh = 3.3;
        vec2 cell = floor(wu / vec2(cw, fh)), f = fract(wu / vec2(cw, fh)); float ww = sty < 2. ? .30 : sty < 4. ? .42 : .47, wh = sty < 2. ? .28 : sty < 4. ? .34 : .40; float win = step(abs(f.x - .5), ww) * step(abs(f.y - .52), wh) * (1. - topf) * step(1., cell.y); float rnd = h21(cell + sd * 3.7), fl = h21(vec2(cell.y, sd + abs(vNl.x) * 5.));
        float on = step(sty < 2. ? .60 : sty < 4. ? .66 : .74 - .5 * step(.72, fl), rnd); vec3 fac = mix(vec3(.10, .10, .115), vec3(.17, .15, .14), h21(vec2(sd, 1.))) * (.8 + .4 * fbm(wu * .3)); float led = step(.93, fract(wu.y / fh)) * step(.6, h21(vec2(sd, 8.))); vec3 wc = mix(vec3(1., .66, .34), vec3(.75, .88, 1.), step(.62, h21(vec2(sd * 1.3, cell.y * .13 + rnd * .2))));
        float cur = .35 + .65 * step(f.y, .30 + .55 * h21(cell.yx + sd)); float ddb = 1. - .7 * smoothstep(120., 520., distance(vWP, cameraPosition)); vec3 bem = wc * on * win * cur * (.16 + .75 * h21(cell * 1.7 + sd)) * mix(.5, 1., ddb); float grd = exp(-max(vL.y - 1.2, 0.) / 5.5); bem += fac * vec3(1.5, .95, .55) * grd * .55 * (1. - win); diffuseColor.rgb = mix(fac, vec3(.012, .015, .02), win); if (topf > .5) diffuseColor.rgb = vec3(.035);
        float rim = step(vDim.y - .45, vL.y) * (1. - topf) * step(.55, h21(vec2(sd, 4.))); bem += rim * mix(vec3(1.2, .12, .5), vec3(.1, .8, 1.3), step(.5, h21(vec2(sd, 6.)))) * 1.3;`,
      fRough: 'roughnessFactor = mix(.8, .12, win);', fEmis: 'totalEmissiveRadiance += bem;' }), B.length)
    const dim = new Float32Array(B.length * 4), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), m = new THREE.Matrix4(); B.forEach(([x, y, z, a, w, d, h, st], i) => { m.compose(new THREE.Vector3(x, z, -y), q.setFromAxisAngle(Y, a), new THREE.Vector3(w, h, d)); im.setMatrixAt(i, m); dim.set([w, h, d, ((i * 37) % 997) * 10 + st + .5], i * 4) })
    g.setAttribute('dim', new THREE.InstancedBufferAttribute(dim, 4)); im.computeBoundingSphere(); this.scene.add(im); this.bld = im
  }
  signs(D) {
    const { tex, uv } = neonAtlas(), P = [], U = [], C = [], I = [], v = new THREE.Vector3(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), quad = (x, y, z, a, w, h, u, k, off = .0) => { q.setFromAxisAngle(Y, a); const b = P.length / 3; for (const [sx, sy] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { v.set(sx * w, sy * h, off).applyQuaternion(q); P.push(x + v.x, z + v.y, -y + v.z); U.push(sx < 0 ? u[0] : u[2], sy < 0 ? u[1] : u[3]); C.push(k, k, k) } I.push(b, b + 1, b + 2, b, b + 2, b + 3) }
    for (const [x, y, z, a, w, h, i, k] of D.signs) { const u = uv[k][i % uv[k].length], b = [1.2, 1.0, 1.05, .9][k]; quad(x, y, z, a, w, h, u, b, .06); if (k !== 1) quad(x, y, z, a + Math.PI, w, h, k === 3 ? [0, 0, .0001, .0001] : u, b, .06) }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); this.scene.add(new THREE.Mesh(g, mat(THREE.MeshBasicMaterial, { map: tex, vertexColors: true }, { key: 'neon', noise: false })))
    // shop fronts: lit glass, goods, shutters
    const n = D.shops.length, sg = new THREE.PlaneGeometry(1, 1), im = new THREE.InstancedMesh(sg, mat(THREE.MeshBasicMaterial, {}, { key: 'shop', vHead: 'attribute vec2 sh; varying vec2 vS; varying vec2 vSh;', vMain: 'vS = uv; vSh = sh;', fHead: 'varying vec2 vS; varying vec2 vSh;', fColor: `vec2 p = vec2(vS.x * vSh.x, vS.y * 3.7); float st = floor(vSh.y + .5); vec3 warm = st < 2. ? vec3(1., .80, .52) : st < 4. ? vec3(.85, .95, 1.) : st < 6. ? vec3(1., .66, .40) : vec3(1., .9, .78); float bay = p.x / 2.3; vec2 f = vec2(fract(bay), p.y); float fr = step(.03, f.x) * step(f.x, .97) * step(.25, p.y) * step(p.y, 3.0);
        float shut = step(.70, h21(vec2(floor(bay), st * 3. + vSh.x))); vec3 c = warm * (.55 + .5 * smoothstep(0., 3., p.y)); float shelf = step(.5, h21(floor(vec2(p.x * 3.2, p.y * 2.6)) + st)); c *= mix(1., .35 + .5 * h21(floor(vec2(p.x * 3.2, p.y * 2.6)) + 4.), shelf * step(p.y, 2.2)); c = mix(c, vec3(.05, .055, .065) * (1. + .5 * step(.5, fract(p.y * 5.))), shut); c = mix(vec3(.03, .03, .035), c, fr); float aw = step(3.05, p.y); c = mix(c, warm * .10, aw); diffuseColor.rgb = c * 1.05;` }), n), sh = new Float32Array(n * 2), m = new THREE.Matrix4()
    D.shops.forEach(([x, y, z, a, w, st], i) => { q.setFromAxisAngle(Y, a); m.compose(new THREE.Vector3(x, z + 1.85, -y).add(new THREE.Vector3(0, 0, .04).applyQuaternion(q)), q, new THREE.Vector3(w, 3.7, 1)); im.setMatrixAt(i, m); sh.set([w, st], i * 2) }); sg.setAttribute('sh', new THREE.InstancedBufferAttribute(sh, 2)); im.computeBoundingSphere(); this.scene.add(im)
  }
  lampHalos(D) { this.halo = new Glows(D.lights.filter(l => l[3] < 2).length); D.lights.filter(l => l[3] < 2).forEach(([x, y, z, k], i) => this.halo.set(i, x, z, -y, k ? [.55, .72, 1] : [1, .60, .26], 3.4, .55)); this.halo.done(); this.scene.add(this.halo.mesh) }
  // Scenery in 150 m cells so whole blocks can be skipped or swapped for simple versions
  instances() {
    const T = this.track, D = T.data.inst, U = this.shadeU, city = this.city, CS = 150, near = new Map(), Q = this.stage.q; const Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), m = new THREE.Matrix4(), c = new THREE.Color()
    const lit = city ? { vHead: 'attribute vec3 ilit; varying vec3 vLit;', vMain: 'vLit = ilit * exp(-max(transformed.y - 3., 0.) * .12);', fHead: 'varying vec3 vLit;', fAO: 'reflectedLight.directDiffuse += diffuseColor.rgb * vLit;' } : {}
    const S = (key, o = {}, p = {}) => mat(THREE.MeshLambertMaterial, { vertexColors: true, ...o }, { key: key + city, uniforms: U, ...lit, ...p, vHead: (lit.vHead || '') + (p.vHead || ''), vMain: (p.vMain || '') + (lit.vMain || '') }), Mt = this.pm = {
      Matte: S('pMatte'), Bark: S('pBark'), Glassy: mat(THREE.MeshStandardMaterial, { vertexColors: true, roughness: .08, metalness: .3 }, { key: 'pGlass', noise: false }), Banner: mat(THREE.MeshStandardMaterial, { map: this.bannerT ||= banner(city ? 'Yorugawa Loop' : 'Kiefernring'), roughness: .6, emissive: 0xffffff, emissiveMap: this.bannerT, emissiveIntensity: city ? 1.1 : 0 }, { key: 'pBan' + city, noise: false }),
      Lit: mat(THREE.MeshBasicMaterial, { vertexColors: true }, { key: 'pLit', noise: false, fColor: `diffuseColor.rgb *= ${city ? '1.3' : '.20'};` }), Emit: mat(THREE.MeshBasicMaterial, { vertexColors: true }, { key: 'pEmit', noise: false, fColor: 'diffuseColor.rgb *= mix(1., 3., uNight);' }),
      Crowd: S('pCrowd', {}, { vHead: 'varying float vPh;', vMain: `float ph = fract(sin(dot(instanceMatrix[3].xz, vec2(12.98, 78.2))) * 43758.5); transformed.y += abs(sin(uTime * (3. + ph * 3.) + ph * 40.)) * .10 * step(.45, ph); transformed.x += sin(uTime * 2. + ph * 30.) * .03;` }),
      Foliage: S('pFol', { side: THREE.DoubleSide }, { vNormal: 'objectNormal = normalize(vec3(position.x, max(length(position.xz) * .9, .2), position.z));', vMain: 'float wh = max(transformed.y, 0.); float wt = uTime * 1.3 + instanceMatrix[3].x * .11 + instanceMatrix[3].z * .13; transformed.x += sin(wt) * wh * wh * .00055; transformed.z += cos(wt * .83) * wh * wh * .0004; vFy = position.y; vFr = length(position.xz); vCI = fract(instanceMatrix[3].x * .37 + instanceMatrix[3].z * .71);', vHead: 'varying float vFy; varying float vFr; varying float vCI;', fHead: 'varying float vFy; varying float vFr; varying float vCI;',
        fColor: `float dcm = distance(vWP, cameraPosition); float fn = vn(vec2(atan(vWP.z * .7 + vWP.y, vWP.x * .9) * 40., vFy * 7.)); float nd = (vn(vWP.xy * 9.) + vn(vWP.zy * 9. + 7.)) * .28 + (vn(vWP.xy * 24. + 3.) + vn(vWP.zy * 24.)) * .22; if (dcm < 130. && nd < .36 * (1. - smoothstep(60., 130., dcm))) discard; diffuseColor.rgb *= (.55 + .95 * nd) * mix(vec3(.85, .95, .80), vec3(1.25, 1.12, .75), vCI);`,
        fAO: 'vec3 vdw = normalize(vWP - cameraPosition); float tr = pow(max(dot(vdw, uSun), 0.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * uSunCol * tr * 1.6 * (1. - uNight);' }) }
    const CR = [[.75, .16, .13], [.12, .22, .48], [.85, .83, .78], [.10, .10, .12], [.88, .62, .12], [.16, .40, .28], [.52, .20, .42], [.35, .52, .70], [.93, .42, .20], [.55, .55, .56]]
    const post = new THREE.BoxGeometry(.13, 1.0, .10).translate(0, .42, 0), fpost = new THREE.CylinderGeometry(.045, .045, 4.2, 5).translate(0, 2.0, 0); for (const g of [post, fpost]) { g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(.32), 3)) } this.props.post = [{ geo: post, mat: 'Matte' }]; this.props.fpost = [{ geo: fpost, mat: 'Matte' }]
    const RNG = {}; const spec = n => /^spruce|^birch/.test(n) ? { lo: true, cast: true, far: 1e9, hi: 110 } : n === 'bush' ? { far: 260, cast: true } : /^person/.test(n) ? { far: 230 } : /^rock/.test(n) ? { far: 320, cast: true } : /^(post|fpost|tyres)$/.test(n) ? { far: 200, cast: n !== 'fpost' } : /^vend|^kei/.test(n) ? { far: 260, cast: true } : { far: 1e9, cast: true }
    for (const n in D) {
      const ps = this.props[n]; if (!ps) { console.warn('no prop', n); continue } const sp = spec(n), cells = new Map(); let list = D[n]; const keep = /^person/.test(n) ? Q.crowd : /^bush/.test(n) ? Q.trees : 1; if (keep < 1) list = list.filter((_, i) => (i * .618) % 1 < keep)
      for (const e of list) { const k = Math.floor(e[0] / CS) + ',' + Math.floor(e[1] / CS); (cells.get(k) || cells.set(k, []).get(k)).push(e) }
      for (const [k, L] of cells) {
        const mk = (parts, cast) => parts.map(p => {
          const im = new THREE.InstancedMesh(city ? p.geo.clone() : p.geo, Mt[p.mat] || Mt.Matte, L.length); im.castShadow = cast && p.mat !== 'Emit'; im.receiveShadow = p.mat !== 'Emit' && p.mat !== 'Lit'; let il = city ? new Float32Array(L.length * 3) : null
          L.forEach(([x, y, z, a, sc, t], i) => { im.setMatrixAt(i, m.compose(this.V.set(x, z, -y), q.setFromAxisAngle(Y, a), new THREE.Vector3(sc, sc, sc))); if (p.mat === 'Crowd') { const r = CR[(i * 7 + n.charCodeAt(6) * 3) % CR.length]; im.setColorAt(i, c.setRGB(r[0] * 1.6 + .1, r[1] * 1.6 + .1, r[2] * 1.6 + .1)) } else if (t !== 1) im.setColorAt(i, c.setScalar(t))
            if (il) { let R = .05, Gg = .045, Bb = .07; this.near(x, -y, l => { const d2 = (l.x - x) ** 2 + (l.z + y) ** 2 + (l.y - z - 1.5) ** 2; const f = Math.exp(-d2 / (l.r * l.r) * 2.2) * .9; R += l.c[0] * f; Gg += l.c[1] * f; Bb += l.c[2] * f }); il.set([R, Gg, Bb], i * 3) } })
          if (il) im.geometry.setAttribute('ilit', new THREE.InstancedBufferAttribute(il, 3)); im.computeBoundingSphere(); this.scene.add(im); return im })
        const hi = mk(ps, !!sp.cast), lo = sp.lo && this.props[n + '_lo'] ? mk(this.props[n + '_lo'], false) : null, bs = hi[0].boundingSphere; this.cells.push({ hi, lo, x: bs.center.x, z: bs.center.z, r: Math.min(bs.radius, 120), sp })
      }
    }
  }
  // focus: where the player's car is
  update(dt, cam, focus) {
    G.uTime.value += dt; const f = focus || cam.position, cp = cam.position, R = 58, tex = 2 * R / this.sun.shadow.mapSize.x, dir = G.uSun.value
    // snap the shadow frustum to texels so edges hold still
    const fw = cam.getWorldDirection(this.V).setY(0).normalize(), cx = f.x + fw.x * 26, cz = f.z + fw.z * 26, sx = Math.round(cx / (tex * 8)) * tex * 8, sz = Math.round(cz / (tex * 8)) * tex * 8, cy = Math.round(f.y / 2) * 2
    this.sun.target.position.set(sx, cy, sz); this.sun.position.set(sx + dir.x * 160, cy + dir.y * 160, sz + dir.z * 160); this.uSC.value.set(sx, cy, sz)
    for (const c of this.cells) { const d = Math.hypot(c.x - cp.x, c.z - cp.z) - c.r, on = d < c.sp.far, hi = !c.lo || d < c.sp.hi; for (const h of c.hi) h.visible = on && hi; if (c.lo) for (const l of c.lo) l.visible = on && !hi }
    if (this.halo) this.halo.face(cam)
    if (this.city && this.stage.q.mirror) { const q = this.mq ||= { i: -1 }; const T = this.track; T.locate(f.x, f.z, q); const y = T.height(q); G.uMirrorY.value = y; const n = new THREE.Vector3(-q.tx * q.dy - q.tz * q.bank, 1, -q.tz * q.dy + q.tx * q.bank).normalize(); this.stage.mp = new THREE.Vector3(f.x, y, f.z); this.stage.mirror(this.scene, cam, y, n, [this.road, this.skid.mesh, ...(this.noMirror || [])]) }
    else G.uMirrorOn.value = 0
  }
  // light for one car: general wash plus the six nearest fittings for moving highlights
  lightCar(view, x, y, z) {
    if (!this.city) return; const u = view.u; let r = 0, g = 0, b = 0; const best = []; this.near(x, z, (l, k) => { const d2 = (l.x - x) ** 2 + (l.z - z) ** 2 + (l.y - y) ** 2, f = Math.exp(-d2 / (l.r * l.r) * 1.8); r += l.c[0] * f; g += l.c[1] * f; b += l.c[2] * f; best.push([d2, l]) }); u.uTop.value.setRGB(r, g, b); best.sort((a, c) => a[0] - c[0])
    for (let i = 0; i < 6; i++) { const e = best[i]; if (e) { u.uLampP.value[i].set(e[1].x, e[1].y, e[1].z, Math.exp(-e[0] / 500)); u.uLampC.value[i].setRGB(e[1].c[0] * 2.2, e[1].c[1] * 2.2, e[1].c[2] * 2.2) } else u.uLampP.value[i].w = 0 }
  }
  dispose() { this.scene.traverse(o => { if (o.isInstancedMesh) o.dispose() }); this.scene.environment?.dispose() }
}

// Camera-facing additive glows (lamps, brake lights, headlights)
export class Glows {
  constructor(n) {
    this.n = n; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n
    this.p = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.c = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); g.setAttribute('ip', this.p); g.setAttribute('ic', this.c)
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec4 ip; attribute vec3 ic; varying vec2 v; varying vec3 c; void main(){ v=position.xy; vec4 m=viewMatrix*vec4(ip.xyz,1.); float d=-m.z; c=ic*exp(-d*.0016); m.xy+=position.xy*ip.w*(1.+d*.008); m.z+=min(.6,d*.2); gl_Position=projectionMatrix*m; }',
      fragmentShader: 'varying vec2 v; varying vec3 c; void main(){ float r=length(v); float a=exp(-r*r*5.)*.55+exp(-r*r*60.)*1.2; a*=smoothstep(1.,.7,r); gl_FragColor=vec4(c*a,1.); }' })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 8
  }
  set(i, x, y, z, c, size, k) { this.p.setXYZW(i, x, y, z, size); this.c.setXYZ(i, c[0] * k, c[1] * k, c[2] * k) }
  done() { this.p.needsUpdate = this.c.needsUpdate = true }
  face() {}
}
// Rubber laid down by sliding tyres: a ring buffer of quads
export class Skids {
  constructor(w, n = 2400) {
    this.n = n; this.k = 0; const g = new THREE.BufferGeometry(); this.pos = new Float32Array(n * 12); this.al = new Float32Array(n * 4); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('al', new THREE.BufferAttribute(this.al, 1).setUsage(THREE.DynamicDrawUsage))
    const I = new Uint32Array(n * 6); for (let i = 0; i < n; i++) I.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6); g.setIndex(new THREE.BufferAttribute(I, 1)); this.g = g; this.last = new Map()
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, vertexShader: 'attribute float al; varying float a; void main(){ a=al; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying float a; void main(){ gl_FragColor=vec4(.006,.006,.007,a); }' })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1
  }
  add(key, x, y, z, rx, rz, w, a) { // (rx,rz) = car right vector
    const L = this.last.get(key); if (a < .05) { this.last.delete(key); return } const c = { x, y, z, rx, rz, a }; if (L) { const d = Math.hypot(L.x - x, L.z - z); if (d < .35) return; if (d < 4) { const i = this.k++ % this.n, h = w / 2, e = .018; this.pos.set([L.x - L.rx * h, L.y + e, L.z - L.rz * h, L.x + L.rx * h, L.y + e, L.z + L.rz * h, x + rx * h, y + e, z + rz * h, x - rx * h, y + e, z - rz * h], i * 12); this.al.set([L.a, L.a, a, a], i * 4); this.dirty = true } } this.last.set(key, c)
  }
  flush() { if (this.dirty) { this.g.attributes.position.needsUpdate = this.g.attributes.al.needsUpdate = true; this.dirty = false } }
}
