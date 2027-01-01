// Tyre smoke, spray, dust, rain, flames and lamp glows for a whole field of cars.
import * as THREE from 'three'
import { G } from './mat.js'
import { Glows } from './world.js'
import { Snowfall } from './alpine.js'
import { LeafFall } from './ardenne.js'

export class Smoke { // camera-facing soft puffs, oldest reused first
  constructor(n = 260, lift = 0) { // lift: puffs of snow stand on the road instead of being cut by it
    this.n = n; this.k = 0; this.p = Array.from({ length: n }, () => ({ life: 0 })); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); this.b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('ip', this.a); g.setAttribute('ic', this.b)
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uL: { value: lift } }, vertexShader: 'attribute vec4 ip; attribute vec4 ic; varying vec2 v; varying vec4 c; varying float r; varying float h; uniform float uL; void main(){ v=position.xy; c=ic; r=fract(ip.x*3.1+ip.z*1.7); vec4 m=viewMatrix*vec4(ip.xyz,1.); float a=r*6.28; vec2 q=vec2(position.x*cos(a)-position.y*sin(a),position.x*sin(a)+position.y*cos(a)); h=q.y; m.xy+=q*ip.w; m.y+=uL*ip.w; gl_Position=projectionMatrix*m; }',
      fragmentShader: 'varying vec2 v; varying vec4 c; varying float r; varying float h; uniform float uL; void main(){ float d=length(v); float n=sin(v.x*5.+r*20.)*sin(v.y*4.3+r*31.)*.16; float a=smoothstep(1.,.1,d+n)*c.a; if(uL>0.) a*=smoothstep(-.70,.05,h); if(a<.004) discard; gl_FragColor=vec4(c.rgb*(1.+.25*v.y),a); }' })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 6
  }
  add(x, y, z, vx, vy, vz, size, grow, life, r, g, b, a) { const o = this.p[this.k++ % this.n]; Object.assign(o, { x, y, z, vx, vy, vz, size, grow, life, T: life, r, g, b, a }) }
  update(dt) { this.p.forEach((o, i) => { if (o.life <= 0) { this.a.setXYZW(i, 0, -99, 0, 0); return } o.life -= dt; const k = Math.max(0, o.life / o.T), d = Math.exp(-dt * 1.7); o.vx *= d; o.vz *= d; o.vy *= d; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; o.size += o.grow * dt; this.a.setXYZW(i, o.x, o.y, o.z, o.size); this.b.setXYZW(i, o.r, o.g, o.b, o.a * k * Math.min(1, (1 - k) * 9)) }); this.a.needsUpdate = this.b.needsUpdate = true }
}
export class Rain { // streaks in a box that follows the camera
  constructor(n = 1500) { const p = new Float32Array(n * 6), e = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = Math.random(), y = Math.random(), z = Math.random(); p.set([x, y, z, x, y, z], i * 6); e.set([0, 1], i * 2) } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('e', new THREE.BufferAttribute(e, 1)); this.v = { value: new THREE.Vector3() }; this.k = { value: 1 } // k: how hard it is raining here
    this.mesh = new THREE.LineSegments(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: G.uTime, uV: this.v, uK: this.k }, vertexShader: 'attribute float e; uniform float uTime; uniform vec3 uV; varying float a; void main(){ vec3 B=vec3(26.,14.,26.); vec3 w=position*B; w.y-=uTime*13.; vec3 o=cameraPosition-B*.5; vec3 q=mod(w-o,B)+o; q+=(vec3(.02,1.,.01)*13.-uV*-.0)*.028*e+uV*.014*e; float d=distance(q,cameraPosition); a=smoothstep(13.,5.,d)*smoothstep(.4,2.,d)*.16*(1.-.7*e); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }', fragmentShader: 'varying float a; uniform float uK; void main(){ gl_FragColor=vec4(vec3(.62,.68,.9)*a*uK,1.); }' })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7 }
}
export class Flame { // turbine exhaust: nested additive cones with shock diamonds
  constructor() { const g = new THREE.CylinderGeometry(.05, .30, 1, 20, 12, true).rotateX(-Math.PI / 2).translate(0, 0, -.5); this.u = { uK: { value: 0 }, uTime: G.uTime }; this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: this.u, vertexShader: 'uniform float uK,uTime; varying float z; varying vec3 n; varying vec3 e; void main(){ z=-position.z; vec3 p=position; p.xy*=1.+.10*sin(uTime*60.+z*9.)*z; p.z*=.5+uK*3.6*(1.+.08*sin(uTime*47.)); vec4 m=modelViewMatrix*vec4(p,1.); n=normalize(normalMatrix*vec3(normal.xy,0.)); e=normalize(-m.xyz); gl_Position=projectionMatrix*m; }',
    fragmentShader: 'uniform float uK; varying float z; varying vec3 n; varying vec3 e; void main(){ float f=abs(dot(n,e)); float d=.6+.4*sin(z*26.); vec3 c=mix(vec3(.45,.62,1.8),vec3(2.2,.75,.18),smoothstep(.1,.8,z)); float a=pow(f,1.6)*(1.-z)*uK*d; gl_FragColor=vec4(c*a*1.6,1.); }' })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7 }
}
export class Fx {
  constructor(world, cars, wet) {
    this.w = world; this.cars = cars; this.wet = wet; const s = world.scene; this.group = new THREE.Group(); s.add(this.group); this.smoke = new Smoke((world.stage.q.bloom ? 300 : 140) + (cars.some(c => c.view.meta.chimney) ? 160 : 0), world.alpine ? .55 : 0); this.glow = new Glows(cars.length * 5 + 1, true); this.group.add(this.smoke.mesh, this.glow.mesh); if (wet && !world.town) { /* in Presque it has just stopped */ this.rain = new Rain(world.stage.q.bloom ? 1700 : 700); this.group.add(this.rain.mesh) } if (world.W.snow) { this.rain = new Snowfall(world.stage.q.bloom ? 5200 : 2000, world.W.fly); this.group.add(this.rain.mesh) }
    if (world.ardenne) { this.leaves = new LeafFall(world.stage.q.bloom ? 1500 : 500, world.track.data.woods); this.group.add(this.leaves.mesh) }
    if (world.noMirror) world.noMirror.push(this.group); else world.noMirror = [this.group]
    for (const c of cars) if (c.v.spec.jet) { c.flame = new Flame(); const e = c.view.meta.exhaust?.[0] || [-3.2, 0, .8]; c.flame.mesh.position.set(e[1], e[2], e[0]); c.flame.mesh.scale.z = .1; c.view.body.add(c.flame.mesh) }
    if (world.city || world.W.lights === 3) { this.beam = world.city || world.W.night ? 260 : 120; const l = this.spot = new THREE.SpotLight('#ffeccd', this.beam, 70, .52, .7, 1.7); l.castShadow = false; this.group.add(l, l.target) }
    const n = world.W.night; this.snow = world.W.fly; this.col = this.snow || (n ? [.16, .15, .20] : [.62, .60, .57])
  }
  gun(c, snow) { // flash, a ball of smoke, and whatever the woods had been holding
    const s = c.view.spins.find(s => s.kind === 'aim'), v = c.v, p = s.h.localToWorld(new THREE.Vector3(...s.tip)), a = v.yaw + s.a, x = Math.sin(a), z = Math.cos(a), j = () => Math.random() - .5, g = this.w.W.night ? .20 : .62; this.flash = 1; this.muzzle = [s, 1]
    for (let i = 0; i < 12; i++) { const f = 3 + i * 1.1; this.smoke.add(p.x + x * i * .07, p.y, p.z + z * i * .07, v.vx * .8 + x * f + j() * 1.6, .5 + j() * 1.4, v.vz * .8 + z * f + j() * 1.6, .16, 1.5, 1.3, g, g, g * 1.02, .42) }
    if (snow) { const T = this.w.track, q = {}, s0 = v.q.s + 26 + v.speed * .5; for (let k = 0; k < 9; k++) { const sd = k % 2 ? 1 : -1, w = T.at(s0 + k * 6 + j() * 5, (10 + Math.random() * 5) * sd, q), h = 6.5 + Math.random() * 3; for (let i = 0; i < 7; i++) this.smoke.add(w.x + j() * 2.6, w.y + h - i * .9, w.z + j() * 2.6, j() * .8, -7.5 + i * .7, j() * .8, .75, 1.9, 1.9 + Math.random() * .8, 1.02, 1.05, 1.10, .92) } } // nine trees let go of what they were holding
  }
  soak(v) { return !this.wet ? 0 : this.w.track.rainK ? this.w.track.rainK[v.q.i] : 1 } // the road may be wet here and dry round the corner
  update(dt, me) {
    const W = this.w, dark = W.W.night && !W.hall, night = W.W.night || (W.W.lights === 3 ? .55 : 0), snow = this.snow, skid = W.skid
    this.cars.forEach((c, ci) => {
      const v = c.v, soak = this.soak(v), s = Math.sin(v.yaw), k = Math.cos(v.yaw), S = v.spec, hw = S.width / 2 - .16, rb = S.wb * S.front, near = c === me || Math.hypot(v.x - me.v.x, v.z - me.v.z) < 90
      const slide = v.air ? 0 : Math.max((Math.abs(v.slipR) - 1.05) * .9, v.spin * .9 - .12, v.hand && v.speed > 4 ? .6 : 0, (Math.abs(v.slipF) - 1.25) * .5), lock = v.lockF > .35 && v.speed > 6 ? .6 : 0
      if (near) for (const sd of [1, -1]) { // back wheels
        const x = v.x - s * rb + k * hw * sd, z = v.z - k * rb - s * hw * sd, road = v.surface < 2; if (road) skid.add(ci * 4 + (sd > 0 ? 0 : 1), x, W.track.touch(x, z, v.q.i), z, k, -s, .19, v.speed > 3 && slide > .1 ? Math.min(.62, slide * .8) * (soak > .5 ? .3 : snow ? .75 : 1) : 0); else skid.add(ci * 4 + (sd > 0 ? 0 : 1), x, snow ? W.track.touch(x, z, v.q.i) : 0, z, k, -s, .24, snow && v.speed > 1 && !v.air ? .42 : 0)
        c.em = (c.em || 0) + dt * (road ? (slide > .22 && v.speed > 2 ? 26 * Math.min(1, slide) : 0) : Math.min(1, v.speed / 12) * 22)
        if ((soak > .3 || snow) && road && v.speed > 14) c.sp = (c.sp || 0) + dt * Math.min(1, v.speed / 45) * 15
        const j = () => Math.random() - .5
        if (c.em > 1) { c.em = 0; const [r, g, b] = road || snow ? this.col : W.city ? [.12, .12, .13] : [.30, .24, .15]; this.smoke.add(x + j() * .2, v.y + .15, z + j() * .2, v.vx * .28 + j(), .5 + Math.random() * .5, v.vz * .28 + j(), .28, road || snow ? 1.7 : 1.3, road ? 1.3 : snow ? 1.1 : .8, r, g, b, road ? (soak > .5 ? .12 : snow ? .42 : .30) * Math.min(1, .3 + slide) : snow ? .55 : .34) }
        if (c.sp > 1) { c.sp = 0; this.smoke.add(x - s * .8, v.y + .25, z - k * .8, v.vx * .62 + j(), .7, v.vz * .62 + j(), .35, 2.3, snow ? .85 : .55, ...(snow || (night ? [.20, .20, .27] : W.W.night ? [.20, .20, .27] : [.46, .48, .51])), snow ? .16 : .10) }
      }
      if (near && lock) for (const sd of [1, -1]) { const x = v.x + s * (S.wb - rb) + k * hw * sd, z = v.z + k * (S.wb - rb) - s * hw * sd; skid.add(ci * 4 + (sd > 0 ? 2 : 3), x, W.track.touch(x, z, v.q.i), z, k, -s, .17, .4) } else { skid.add(ci * 4 + 2, 0, 0, 0, 0, 0, 0, 0); skid.add(ci * 4 + 3, 0, 0, 0, 0, 0, 0, 0) }
      // lamps
      const m = c.view.meta, tl = m.tail?.[0] || [-2, .6, .7], hl = m.head?.[0] || [2, .6, .7], br = v.brake > .05 && !c.locked ? 1 : 0, at = (x, y, h) => [v.x + s * x + k * y, v.y + h, v.z + k * x - s * y]
      const own = c === me && this.inside, cm = this.w.stageCam, dx = cm.position.x - v.x, dz = cm.position.z - v.z, dl = Math.hypot(dx, dz) || 1, face = (dx * s + dz * k) / dl; for (const [i, sd] of [[0, 1], [1, -1]]) { const p = at(tl[0], tl[1] * sd, tl[2]), h = at(hl[0], hl[1] * sd, hl[2]), rk = Math.max(0, -face), fk = Math.max(0, face); this.glow.set(ci * 5 + i, ...p, [1, .05, .03], .62 + br * .30, rk * (dark ? .22 + br * .42 : night ? .14 + br * .22 : br * .16)); this.glow.set(ci * 5 + 2 + i, ...h, [1, .93, .8], dark ? 1.7 : night ? 1.05 : .8, own ? 0 : Math.pow(fk, 3) * (dark ? (W.town ? .75 : 1.2) : night ? .38 : .12)) }
      c.fire = Math.max(0, (c.fire || 0) - dt * 9); const ex = m.exhaust?.[0]; if (ex && !S.jet && !S.steam && !S.ruhe) { const p = at(ex[0] - .1, ex[1], ex[2]); this.glow.set(ci * 5 + 4, ...p, [1, .5, .14], .22 + c.fire * .28, own ? 0 : c.fire * 1.5) } else this.glow.set(ci * 5 + 4, 0, -99, 0, [0, 0, 0], .01, 0)
      if (m.fan && near) { // whatever was lying on the road leaves by the back
        const cut = v.surface === 2 && !W.city && !W.hall && !snow; if ((snow || soak > .3 || cut) && v.speed > 2 && !v.air) c.fn = (c.fn || 0) + dt * (c === me ? 30 : 12)
        if (c.fn > 1) { c.fn = 0; const j = () => Math.random() - .5, p = at(m.fan[0], j() * .24, m.fan[2] + j() * .2); this.smoke.add(...p, v.vx * .60 - s * 4 + j() * 1.4, 1.5 + Math.random() * 1.3, v.vz * .60 - k * 4 + j() * 1.4, cut ? .10 : .20, cut ? 1.1 : 2.4, cut ? .7 : .8, ...(cut ? (night ? [.08, .10, .04] : [.26, .33, .13]) : snow || (night ? [.34, .34, .44] : [.62, .64, .67])), cut ? .60 : snow ? .32 : .24) }
      }
      if (S.volt && near) { // a warm battery lets off a little steam at the back; the brakes, taking hold, let off some more
        const k = Math.max(0, (.62 - v.boost) / .62), p0 = m.spins?.[0]?.pivot; c.vp = Math.min(2, (c.vp || 0) + dt * k * (c === me ? 15 : 8))
        if (c.vp > 1 && p0) { c.vp -= 1; const j = () => Math.random() - .5, p = at(p0[0], p0[1], p0[2] + .08), g = night ? .34 : .92; this.smoke.add(p[0] + j() * .04, p[1], p[2] + j() * .04, v.vx * .84 + j() * .4, 1.7 + Math.random() * .7, v.vz * .84 + j() * .4, .06, 1.0, .40, g, g, g, .10 + .16 * k) }
      }
      if (m.chimney && near) { // wood smoke from the stack, white steam from the cylinders
        const w = v.throttle, mine = c === me, j = () => Math.random() - .5; c.ch = Math.min(2, (c.ch || 0) + dt * (mine ? 9 : 5) * (.5 + w) * (1 + Math.min(40, v.speed) / (mine ? 11 : 22))); c.st = (c.st || 0) + dt * w * (4 + v.rpm / S.redline * 16)
        if (c.ch > 1) { c.ch -= 1; const p = at(m.chimney[0], m.chimney[1], m.chimney[2]), g = night ? .22 : .56; this.smoke.add(p[0] + j() * .1, p[1], p[2] + j() * .1, v.vx * .35 + j() * .6, 1.7 + Math.random() * .8, v.vz * .35 + j() * .6, .17, 1.45, mine ? 1.15 : .95, g, g * .98, g * .97, (mine ? .30 : .30) * (.5 + .5 * w)) }
        if (c.st > 1) { c.st = 0; const sd = Math.random() < .5 ? 1 : -1, p = at(ex[0], ex[1] * sd, ex[2]), g = night ? .34 : .90; this.smoke.add(...p, v.vx * .7 + k * sd * 2.2 + j(), .5, v.vz * .7 - s * sd * 2.2 + j(), .13, 2.0, .6, g, g, g, .26) }
      }
      if (c.flame) { const k = Math.max(0, (v.spool - .2) / .8); c.flame.u.uK.value = k * (c === me ? .7 : 1); c.flame.mesh.scale.z = c === me ? .5 : .85 }
    })
    const gi = this.cars.length * 5; if (this.flash > .02) { const s = this.muzzle[0], p = s.h.localToWorld(new THREE.Vector3(...s.tip)); this.glow.set(gi, p.x, p.y, p.z, [1, .66, .26], .9 + this.flash * 1.1, this.flash * 2.6); this.flash *= Math.exp(-dt * 16) } else this.glow.set(gi, 0, -99, 0, [0, 0, 0], .01, 0)
    this.smoke.update(dt); this.glow.done(); skid.flush()
    if (this.spot) { const v = me.v, s = Math.sin(v.yaw), k = Math.cos(v.yaw), h = me.view.meta.head?.[0] || [2, .6, .7]; this.spot.position.set(v.x + s * h[0], v.y + h[2] + .25, v.z + k * h[0]); this.spot.target.position.set(v.x + s * 22, v.y + v.q.dy * 22 - .1, v.z + k * 22); let g = 26; for (const c of this.cars) if (c !== me) { const dx = c.v.x - v.x, dz = c.v.z - v.z, f = dx * s + dz * k; if (f > 2 && Math.abs(dx * k - dz * s) < 1.5 + f * .3) g = Math.min(g, f) } this.dip = (this.dip ?? 26) + (g - (this.dip ?? 26)) * (1 - Math.exp(-dt * 6)); this.spot.intensity = this.beam * Math.min(1, .10 + this.dip / 28) } // dipped behind another car
    if (this.leaves) this.leaves.update(dt, me.v.q.s)
    if (this.rain) { if (this.rain.k) { const q = W.track.rainK ? W.mood?.rain || 0 : 1; this.rain.k.value = q * (W.W.night ? 1 : 1.7); this.rain.mesh.visible = q > .02 } this.rain.v.value.set(me.v.vx, 0, me.v.vz); const g = W.track.data.gallery; if (this.rain.f && g) this.rain.f.value += ((me.v.q.i > g[0] && me.v.q.i < g[1] + 2 ? .12 : 1) - this.rain.f.value) * Math.min(1, dt * 7) }
  }
  dispose() { this.w.scene.remove(this.group); this.w.noMirror = null; for (const c of this.cars) if (c.flame) c.view.body.remove(c.flame.mesh) }
}
