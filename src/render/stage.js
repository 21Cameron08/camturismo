// Renderer, planar reflections, bloom and the final grade.
import * as THREE from 'three'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js'
import { G } from './mat.js'; import { RUNGS } from './pace.js'

export const QUALITY = {
  high: { name: 'High', px: 1.5, msaa: 4, shadow: 2048, mirror: .5, bloom: true, trees: 1, crowd: 1 },
  medium: { name: 'Medium', px: 1, msaa: 4, shadow: 1536, mirror: .33, bloom: true, trees: .8, crowd: .7 },
  low: { name: 'Low', px: .75, msaa: 0, shadow: 1024, mirror: 0, bloom: false, trees: .5, crowd: .35 },
}
export class Stage {
  constructor(canvas, quality = 'high') {
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); r.toneMapping = THREE.NoToneMapping
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false
    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .35, .6, 1); this.pmrem = new THREE.PMREMGenerator(r)
    this.final = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tex: { value: null }, uExp: { value: 1 }, uTone: { value: 0 }, uVig: { value: .25 }, uBlur: { value: 0 }, uC: { value: new THREE.Vector2(.5, .5) }, uSat: { value: 1 }, uFade: { value: 1 }, uLift: { value: new THREE.Color(0, 0, 0) }, uTime: G.uTime, uGrain: { value: .012 } },
      vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 v; uniform sampler2D tex; uniform float uExp,uVig,uBlur,uSat,uFade,uTime,uGrain; uniform int uTone; uniform vec2 uC; uniform vec3 uLift;
        vec3 neutral(vec3 c){ float s=.8-.04, d=.15; float x=min(c.r,min(c.g,c.b)); float o=x<.08?x-6.25*x*x:.04; c-=o; float p=max(c.r,max(c.g,c.b)); if(p<s) return c; float dd=1.-s; float np=1.-dd*dd/(p+dd-s); c*=np/p; float g=1.-1./(d*(p-np)+1.); return mix(c,vec3(np),g); }
        vec3 film(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=a*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(b*x,0.,1.); }
        float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
        void main(){ vec2 d=v-uC; vec3 c; float r=smoothstep(.12,.75,length(d*vec2(1.,.8)));
          if(uBlur>.002&&r>.01){ c=vec3(0.); float j=h(v*917.+uTime); for(int i=0;i<8;i++){ float t=(float(i)+j)/8.; c+=min(texture2D(tex,v-d*t*uBlur*r).rgb,vec3(6.)); } c/=8.; } else c=texture2D(tex,v).rgb;
          c*=uExp; c=uTone==0?neutral(c):film(c*1.7); c+=uLift*(1.-c); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,uSat);
          vec2 q=v-.5; c*=1.-uVig*smoothstep(.25,1.1,dot(q,q)*2.4); c*=uFade; c=mix(c*12.92,1.055*pow(max(c,vec3(.0031308)),vec3(1./2.4))-.055,step(.0031308,c)); c+=(h(v*1013.+fract(uTime))-.5)*uGrain; gl_FragColor=vec4(c,1.); }` })
    this.quad = new FullScreenQuad(this.final); this.mirrorCam = new THREE.PerspectiveCamera(); this.setQuality(quality)
  }
  setQuality(q, px = q) { const s = QUALITY[px] || QUALITY.high; this.quality = q; this.px = px; this.q = { ...(QUALITY[q] || QUALITY.high), px: s.px, msaa: s.msaa }; this.at = 0; this.resize(true) }
  // automatic picture quality (pace.js): fewer pixels and samples, without rebuilding the world. Step 0 is the full picture
  step(i) { if (this.at === i) return; this.at = i; this.resize(true) }
  resize(force) {
    const w = innerWidth, h = innerHeight, dpr = Math.min(devicePixelRatio || 1, 2) * (this.q.px >= 1.5 ? 1 : this.q.px), R = RUNGS[this.at || 0], k = Math.min(dpr, this.q.px, Math.sqrt(3.7e6 / (w * h))) * R.k
    if (!force && this.w === w && this.h === h) return; this.w = w; this.h = h
    this.renderer.setPixelRatio(k); this.renderer.setSize(w, h, false); const W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k)); this.W = W; this.H = H
    this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: Math.min(this.q.msaa, R.msaa) }); this.bloom.setSize(W / 2, H / 2)
    this.mrt?.dispose(); const m = Math.max(.25, this.q.mirror); this.mrt = new THREE.WebGLRenderTarget(Math.round(W * m), Math.round(H * m), { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, samples: 0 }); G.uMirror.value = this.mrt.texture; this.dirty = true
  }
  grade(o) { const u = this.final.uniforms; for (const k in o) { if (k === 'bloom') Object.assign(this.bloom, o.bloom); else if (u[k].value?.isColor) u[k].value.set(...o[k]); else u[k].value = o[k] } }
  // Reflect the scene in the plane y = height (optionally tilted by a unit normal)
  mirror(scene, cam, height, n = new THREE.Vector3(0, 1, 0), hide = []) {
    if (!this.q.mirror) { G.uMirrorOn.value = 0; return }
    const c = this.mirrorCam, p = new THREE.Vector3(0, height, 0); if (this.mp) p.copy(this.mp)
    c.copy(cam, false); cam.updateMatrixWorld(); const refl = (v, isDir) => { const q = isDir ? v.clone() : v.clone().sub(p); q.addScaledVector(n, -2 * q.dot(n)); return isDir ? q : q.add(p) }
    const pos = refl(cam.position), dir = refl(new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), true), up = refl(new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), true)
    c.position.copy(pos); c.up.copy(up); c.lookAt(pos.clone().add(dir)); c.updateMatrixWorld(); c.projectionMatrix.copy(cam.projectionMatrix)
    const plane = new THREE.Plane().setFromNormalAndCoplanarPoint(n, p); plane.applyMatrix4(c.matrixWorldInverse); const cp = new THREE.Vector4(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant), pm = c.projectionMatrix, e = pm.elements // oblique near plane
    const q = new THREE.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1; e[14] = cp.w
    c.projectionMatrixInverse.copy(pm).invert(); G.uMirrorM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(pm).multiply(c.matrixWorldInverse); G.uMirrorOn.value = 0
    const vis = hide.map(o => o.visible); hide.forEach(o => { o.visible = false }); const sh = this.renderer.shadowMap; const au = sh.autoUpdate; sh.autoUpdate = false
    this.renderer.setRenderTarget(this.mrt); this.renderer.clear(); this.renderer.render(scene, c); this.renderer.setRenderTarget(null); sh.autoUpdate = au
    hide.forEach((o, i) => { o.visible = vis[i] }); G.uMirrorOn.value = 1
  }
  render(scene, cam) {
    const r = this.renderer; r.info.reset(); r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam)
    if (this.q.bloom && this.bloom.strength > 0) this.bloom.render(r, null, this.rt, 0, false)
    r.setRenderTarget(null); this.final.uniforms.tex.value = this.rt.texture; this.quad.render(r)
  }
}
