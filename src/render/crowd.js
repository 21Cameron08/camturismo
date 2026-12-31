// Other visitors. They come in by the front door, go from car to car, stand in front of one for a while, and get out of your way.
// More of them come the more there is to see. Modelled in blender/halls/people.py; the walking happens in the shader.
import * as THREE from 'three'
import { glb, once } from '../core/assets.js'
import { mat } from './mat.js'
import * as Plan from '../game/plan.js'
const { min, max, abs, hypot, sin, cos, atan2, PI, sqrt, floor } = Math, clamp = (v, a, b) => min(b, max(a, v)), wrap = a => atan2(sin(a), cos(a))
export const loadPeople = () => once('people', async () => { const s = await glb('people.glb'), P = {}; s.updateMatrixWorld(true); s.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone(); for (const q of ['position', 'normal']) { const u = g.attributes[q], f = new Float32Array(u.count * 3); for (let i = 0; i < u.count; i++) { f[i * 3] = u.getX(i); f[i * 3 + 1] = u.getY(i); f[i * 3 + 2] = u.getZ(i) } g.setAttribute(q, new THREE.BufferAttribute(f, 3)) } g.applyMatrix4(o.matrixWorld); const a = q => g.attributes[q]; g.setAttribute('aLeg', a('uv')); g.setAttribute('aArm', a('uv1')); g.deleteAttribute('uv'); g.deleteAttribute('uv1'); P[o.name] = { g, k: SIZE[o.name] || 1 } }); return P })
const SIZE = { coat: 1, dress: .95, jumper: 1.02, child: .70, elder: .97, bag: .98 }, KINDS = Object.keys(SIZE)
const DYES = { coat: ['#8a6f4e', '#23262e', '#6d2b22', '#9b978c'], dress: ['#7c2f38', '#2d4a56', '#c9a24a', '#39405a'], jumper: ['#d8d2c2', '#355a4a', '#8f3b22', '#2b3350'], child: ['#d9a51f', '#c23b2b', '#3f7a9c', '#e6e0d2'], elder: ['#5c5344', '#3d4638', '#6a6d72', '#54382a'], bag: ['#34383f', '#7a8a7a', '#b06a3a', '#e0dcd0'] }

// p: where in the stride, a: how much of one; the rest is a skeleton in six lines
const VERT = {
  vHead: `attribute vec2 aLeg, aArm; attribute vec4 aStep; vec3 cw(vec3 v, float c, float s){ return vec3(v.x, c * v.y - s * v.z, s * v.y + c * v.z); }
    void gait(inout vec3 v, inout vec3 n){ float k = aStep.z, a = aStep.y, p = aStep.x; float w = aLeg.x * 2. - 1., s = sign(w), q = p + (s < 0. ? 3.14159 : 0.); vec3 K = vec3(0., .49 * k, .008 * k), H = vec3(0., .92 * k, 0.);
      float kn = -a * (.10 + .95 * pow(max(0., sin(q + 1.9)), 2.)) * aLeg.y; v = cw(v - K, cos(kn), sin(-kn)) + K; n = cw(n, cos(kn), sin(-kn)); float th = -a * (.44 * sin(q) + .05) * abs(w); v = cw(v - H, cos(th), sin(th)) + H; n = cw(n, cos(th), sin(th));
      float m = aArm.x * 2. - 1., r = p + (m < 0. ? 0. : 3.14159); vec3 E = vec3(0., 1.13 * k, -.02 * k), S = vec3(0., 1.41 * k, -.01 * k); float el = -(.10 * aStep.w + a * .28 * (1. + sin(r)) * aStep.w) * aArm.y; v = cw(v - E, cos(el), sin(el)) + E; n = cw(n, cos(el), sin(el)); float ar = -a * .40 * sin(r) * abs(m) * aStep.w; v = cw(v - S, cos(ar), sin(ar)) + S; n = cw(n, cos(ar), sin(ar)); }`,
  vNormal: 'vec3 gv = position; gait(gv, objectNormal);', vMain: 'transformed = gv; transformed.y += aStep.y * .022 * (abs(cos(aStep.x)) - .6) * aStep.z;',
  fHead: 'varying vec3 vDye;', key: 'visitor', noise: false,
}
export function cloth() {
  // corner colours with alpha .5 take the dye, everything else keeps its own colour
  return mat(THREE.MeshStandardMaterial, { vertexColors: true, roughness: .88 }, { ...VERT, vHead: 'varying vec3 vDye; attribute vec3 aDye;' + VERT.vHead, vMain: VERT.vMain + ' vDye = color.a < .75 ? aDye : vec3(1.);', fColor: 'diffuseColor.rgb *= vDye; diffuseColor.a = 1.;', key: 'visitor' }, false)
}

export class Crowd {
  constructor(house, P, people, n) {
    this.house = house; this.P = P; this.all = []; this.g = new THREE.Group(); this.sets = {}; this.m = cloth(); this.seed = 7; house.scene.add(this.g)
    for (const k of KINDS) { const most = Math.ceil(n / KINDS.length) + 1, g = new THREE.InstancedBufferGeometry(); const src = people[k].g; g.index = src.index; for (const a in src.attributes) g.setAttribute(a, src.attributes[a]); const st = new THREE.InstancedBufferAttribute(new Float32Array(most * 4), 4).setUsage(THREE.DynamicDrawUsage), dy = new THREE.InstancedBufferAttribute(new Float32Array(most * 3), 3).setUsage(THREE.DynamicDrawUsage); g.setAttribute('aStep', st); g.setAttribute('aDye', dy); const o = new THREE.InstancedMesh(g, this.m, most); o.frustumCulled = false; o.count = 0; this.g.add(o); this.sets[k] = { o, st, dy, k: people[k].k } }
    // a soft round shadow under everybody
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), q = x.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, 'rgba(0,0,0,.62)'); q.addColorStop(.45, 'rgba(0,0,0,.30)'); q.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = q; x.fillRect(0, 0, 64, 64)
    this.sh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.05, .85).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: house.dark ? .9 : .62 }), n + 1); this.sh.frustumCulled = false; this.sh.renderOrder = 1; this.g.add(this.sh)
    for (let i = 0; i < n; i++) { const k = KINDS[(i * 5 + 0) % KINDS.length], d = DYES[k]; this.all.push({ i, k, dye: new THREE.Color(d[floor(i / KINDS.length + i) % d.length]), size: people[k].k * (1 + .035 * (this.rnd() - .5)), x: 0, z: 0, yaw: this.rnd() * 6, v: 0, p: this.rnd() * 6, wait: 0, way: null, pace: (k === 'child' ? 1.25 : k === 'elder' ? .85 : 1.05) * (.9 + .2 * this.rnd()), cell: '' }) }
  }
  rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647 }
  // somewhere to stand and look: in front of a car, beside where others already are
  view(s) {
    const { P } = this, p = s.pose, R = P.rooms[s.room], leg = s.kind === 'legend', a = (this.rnd() - .5) * 1.5 + (leg ? .5 : -.35) * R.k * 0, r = (p ? max(p.l, p.w) : 2.2) + .9 + this.rnd() * 1.1, cx = p?.cx ?? s.at[0], cz = p?.cz ?? s.at[1]; const mx = R.at(s.u, 0), bx = atan2(mx[0] - cx, mx[1] - cz) + a, q = Plan.step(P, this.solid_, cx + sin(bx) * r, cz + cos(bx) * r, cx + sin(bx) * r, cz + cos(bx) * r, .3); return { x: q[0], z: q[1], face: atan2(cx - q[0], cz - q[1]) }
  }
  // what there is to look at from here without going through a shut door
  // and two to a car is company: rooms with more than that are left for later
  choice(v, me, first) {
    const { P, house } = this, R = P.rooms, here = R.find(r => r.cell === v.cell), full = r => r.slots.filter(s => s.uid != null); let to = null; const room = r => this.all.filter(o => o !== v && (o.way && o.goal?.s ? o.goal.s.room === r.i : o.cell === r.cell)).length < full(r).length * 2
    if (here && (this.rnd() < .72 && room(here) || !(here.t > .95)) && !first) { const L = full(here); to = L[floor(this.rnd() * L.length)] }
    if (!to) { const open = R.filter(r => r.open && r !== here && (first || r.t > .95) && full(r).length && room(r) && (first || hypot(r.door[0] - v.x, r.z0 - v.z) < 34)); if (open.length && this.rnd() < .85) { const r = open[floor(this.rnd() * open.length)], L = full(r); to = L[floor(this.rnd() * L.length)] } }
    if (to) return { ...this.view(to), s: to }
    // else about the arms and the hall: at a door, on the way, or round the plinth
    if (here) { const p = here.at(2 + this.rnd() * 5, (this.rnd() - .5) * 3); return { x: p[0], z: p[1], face: this.rnd() * 6 } }
    const A = P.areas.filter(a => a.cell === 'hall' || /^arm/.test(a.cell)), a = A[floor(this.rnd() * A.length)]; if (a.cell === 'hall') { const t = this.rnd() * 6.28, r = 3.9 + this.rnd() * 1.6; return { x: cos(t) * r, z: sin(t) * r, face: atan2(-cos(t), -sin(t)) } }
    const near = R.filter(r => r.s === a.s), r = near[floor(this.rnd() * near.length)]; if (!r) return { x: 0, z: 6, face: PI }; return { x: r.k * (1.4 + this.rnd()), z: r.z0 + (this.rnd() - .5) * 3.4, face: r.k > 0 ? PI / 2 : -PI / 2 }
  }
  // everybody somewhere sensible, as if they had been here all along
  settle(me, slots) {
    this.slots = slots; this.fix(); const R = this.P.rooms, act = R.filter(r => r.near && r.open); for (const v of this.all) { let q = null; const here = R.find(r => r.cell === me.cell), pool = here && v.i % 3 !== 2 && v.i < here.slots.filter(s => s.uid != null).length * 3 ? [here] : act.length ? act : R.filter(r => r.open); if (pool.length && (v.i % 4 !== 3 || here)) { const L = pool[floor(this.rnd() * pool.length)].slots.filter(s => s.uid != null); if (L.length) q = this.view(L[floor(this.rnd() * L.length)]) } q ||= this.choice({ x: me.x, z: me.z, cell: 'hall' }, me); this.place(v, q); for (let i = 0; i < 8 && (hypot(v.x - me.x, v.z - me.z) < 3.2 || this.blocks(v, me) || this.all.some(o => o !== v && o.i < v.i && hypot(o.x - v.x, o.z - v.z) < .8)); i++) this.place(v, this.choice(v, me)) }
  }
  // in the way of what you are looking at
  blocks(v, me) { const x = v.x - me.x, z = v.z - me.z, d = hypot(x, z); return d < 6.5 && abs(wrap(atan2(x, z) - atan2(-sin(me.yaw), -cos(me.yaw)))) < .20 + .32 / max(d, .7) }
  place(v, q) { v.x = q.x; v.z = q.z; v.yaw = q.face; v.face = q.face; v.v = 0; v.a = 0; v.way = null; v.wait = 3 + this.rnd() * 16; v.cell = this.house.cellAt(v.x, v.z) }
  fix() { this.solid_ = [...this.house.things]; for (const s of this.slots) if (s.pose && s.uid != null) this.solid_.push({ x: s.pose.cx, z: s.pose.cz, yaw: s.pose.yaw, l: s.pose.l, w: s.pose.w }) }
  // somebody has sounded a horn. People look
  hear(s) { const p = s.pose; if (p) for (const v of this.all) if (v.cell === s.cell && this.rnd() < .8) { v.way = null; v.face = atan2(p.cx - v.x, p.cz - v.z); v.wait = 2.5 + this.rnd() * 4 } }
  solid(me) { const L = []; for (const v of this.all) if (abs(v.x - me.x) < 2 && abs(v.z - me.z) < 2) L.push({ x: v.x, z: v.z, r: .20 }); return L }
  update(dt, me, vis, slots) {
    this.slots = slots; this.t = (this.t || 0) + dt; if (!this.fixed || this.t - this.fixed > .5) { this.fixed = this.t; this.fix() }
    for (const v of this.all) {
      const far = hypot(v.x - me.x, v.z - me.z), seen = vis?.has(v.cell); // those out of sight and far behind come back to where the visitor is
      if (!seen && far > 40) { v.lost = (v.lost || 0) + dt; if (v.lost > 4 + v.i % 5) { v.lost = 0; const L = this.P.rooms.filter(r => r.open && r.near && !vis?.has(r.cell)); if (L.length) { const r = L[floor(this.rnd() * L.length)], F = r.slots.filter(s => s.uid != null); if (F.length) this.place(v, this.view(F[floor(this.rnd() * F.length)])) } } }
      if (!v.way) { v.wait -= dt; if (far < .85 && v.wait > .4) v.wait = .4; if (v.wait > 1.4 && me.still > .5 && this.blocks(v, me)) v.wait = .3 + this.rnd() /* excuse me */; const d = wrap(v.face - v.yaw); v.yaw += d * (1 - Math.exp(-dt * 3)); v.v = 0; if (v.wait <= 0) { let q = this.choice(v, me); for (let i = 0; i < 6 && this.blocks(q, me); i++) q = this.choice(v, me); v.goal = q; v.way = Plan.route(this.P, [v.x, v.z], [q.x, q.z]).slice(1); v.stuck = 0; v.life = 0 } }
      else {
        const g = v.way[0], dx = g[0] - v.x, dz = g[1] - v.z, d = hypot(dx, dz), last = v.way.length === 1; v.life += dt; if (d < (last ? .12 : .55)) { v.way.shift(); if (!v.way.length) { v.way = null; v.face = v.goal.face; v.wait = 6 + this.rnd() * 15 } }
        else {
          // round one another, and round you: a little to the right, slower when somebody is straight ahead
          let ax = dx / d, az = dz / d, slow = 1; const near = (x, z, r) => { const ox = x - v.x, oz = z - v.z, o = hypot(ox, oz); if (o > r || o < 1e-3) return; const f = (ox * ax + oz * az) / o; if (f > .2) { const w = (1 - o / r) * f; ax += -az * w * 1.5; az += dx / d * w * 1.5; if (f > .75) slow = min(slow, clamp((o - .55) / 1.0, .12, 1)) } }; for (const o of this.all) if (o !== v) near(o.x, o.z, 1.5); near(me.x, me.z, 2.1)
          const h = hypot(ax, az) || 1, want = v.pace * slow * min(1, last ? d * 1.6 + .25 : 1), to = atan2(ax / h, az / h); v.yaw += wrap(to - v.yaw) * (1 - Math.exp(-dt * 5)); v.v += (want - v.v) * (1 - Math.exp(-dt * 5)); const q = Plan.step(this.P, this.solid_, v.x, v.z, v.x + sin(v.yaw) * v.v * dt, v.z + cos(v.yaw) * v.v * dt, .24), m = hypot(q[0] - v.x, q[1] - v.z); v.x = q[0]; v.z = q[1]; v.cell = this.house.cellAt(v.x, v.z); v.p += m * 3.95 / v.size
          v.stuck = m < v.v * dt * .35 ? v.stuck + dt : max(0, v.stuck - dt); if (v.stuck > 1.6 || v.life > 60) { v.way = null; v.face = v.yaw; v.wait = .6 + this.rnd() * 3 }
          const door = this.P.rooms.find(r => abs(v.x - r.door[0]) < .9 && abs(v.z - r.z0) < 1.6 && r.open); if (door) door.held = .6 // nobody has a door shut on them
        }
      }
      v.a = (v.a || 0) + (clamp(v.v / 1.05, 0, 1.1) - (v.a || 0)) * (1 - Math.exp(-dt * 7))
    }
  }
  draw(vis) {
    const n = {}; let sh = 0; const m = Crowd.m ||= new THREE.Matrix4(), q = new THREE.Vector3(); for (const v of this.all) {
      if (vis && !vis.has(v.cell)) continue; const S = this.sets[v.k], i = n[v.k] = (n[v.k] ?? -1) + 1; if (i >= S.o.instanceMatrix.count) continue; const k = v.size / S.k; m.makeRotationY(v.yaw).scale(q.set(k, k, k)).setPosition(v.x, 0, v.z); S.o.setMatrixAt(i, m); S.st.setXYZW(i, v.p, v.a || 0, S.k, v.k === 'jumper' || v.k === 'elder' ? .12 : 1); const l = this.house.lightAt?.(v) ?? 1; S.dy.setXYZ(i, v.dye.r, v.dye.g, v.dye.b); v.l = l
      m.makeRotationY(v.yaw).setPosition(v.x, .012, v.z); this.sh.setMatrixAt(sh++, m)
    }
    for (const k of KINDS) { const S = this.sets[k], c = min((n[k] ?? -1) + 1, S.o.instanceMatrix.count); S.o.count = c; S.o.visible = c > 0; if (c) { S.o.instanceMatrix.needsUpdate = S.st.needsUpdate = S.dy.needsUpdate = true } } this.sh.count = sh; this.sh.visible = sh > 0; this.sh.instanceMatrix.needsUpdate = true
  }
  dispose() { for (const k of KINDS) { const o = this.sets[k].o; o.removeFromParent(); o.dispose(); o.geometry.dispose() } this.m.dispose(); this.sh.material.map.dispose(); this.sh.dispose() }
}
