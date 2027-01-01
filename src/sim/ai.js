// Drives the same physics as the player: racing line, braking to a speed profile, simple racecraft.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v
export class Driver {
  constructor(car, skill = .92, seed = 1) {
    this.car = car; this.skill = skill; this.out = { steer: 0, throttle: 0, brake: 0, hand: 0, analog: true }
    this.off = 0; this.offT = 0; this.phase = seed * 1.7; this.t = 0; this.stuck = 0; this.p = {}; this.p2 = {}
    this.refresh()
  }
  refresh() {
    const S = this.car.spec, T = this.car.track, m = this.car.mods
    const h = this.held = 1 + S.fan / (S.mass * 9.81), g = S.grip * m.grip * this.car.wet * h
    const accel = S.exit || 8; this.v = T.profile(g * (.80 + .155 * this.skill), S.down / h, S.mass, Math.min(S.brake, g * 9.81) * (.58 + .22 * this.skill), accel, 110, T.env === 'alpine' ? 1.2 : T.env === 'ardenne' ? 1.6 : 0, this.car.local || 0)
  }
  step(dt, others = []) {
    const c = this.car, T = c.track, q = c.q, S = c.spec, v = Math.max(c.speed, 1), o = this.out; this.t += dt
    // ---- racecraft: look for slower cars ahead and pick a side
    let want = 0, slow = 1
    for (const b of others) {
      if (b === c) continue
      let ds = b.q.s - q.s; if (ds > T.L / 2) ds -= T.L; if (ds < -T.L / 2) ds += T.L
      const gapL = (S.len + b.spec.len) / 2
      if (ds > -gapL * 1.0 && ds < 10 + v * .55) {
        const dd = b.q.d - q.d, cl = v - b.speed, wid = (S.width + b.spec.width) / 2 + .55
        if (Math.abs(ds) < gapL * 1.05) { if (Math.abs(dd) < wid + .5) want += (dd > 0 ? -1 : 1) * (wid + .6 - Math.abs(dd)) * 1.3 } // alongside: give room
        else if (cl > -1.5 && Math.abs(dd) < wid) {
          const line = T.lineAt(b.q.s + 15), roomL = q.w - b.q.d, roomR = q.w + b.q.d; const side = Math.abs(roomL - roomR) > 2.4 ? (roomL > roomR ? 1 : -1) : (dd > 0 ? -1 : 1)
          want += (b.q.d + side * (wid + .5) - line) * clamp(1.25 - ds / (12 + v * .5), 0, 1)
          const gap = ds - gapL; if (gap < 2.5 + cl * .55 && Math.abs(dd) < wid - .4) slow = Math.min(slow, clamp(.35 + gap * .12, .2, 1))
        }
      }
    }
    if (this.give > 0) { const to = s => this.v[Math.floor((q.s + v * s) / T.ds) % T.n]; if (Math.abs(c.ay) < 3 && to(1.5) > v * .96 && to(3.2) > v * .9 && to(4.6) > v * .8) { this.give -= dt; want -= clamp(Math.min(T.lineAt(q.s + 12), T.lineAt(q.s + v * 1.2)) + q.w - S.width / 2 - 1.3, 0, 2.6); slow = Math.min(slow, .95) } } // somebody behind has asked, with their lamps: over to the right as soon as the road is straight, and no hard feelings
    this.off += (clamp(want, -5, 5) - this.off) * Math.min(1, dt * (Math.abs(want) > Math.abs(this.off) ? 2.6 : 1.1))
    const wob = Math.sin(this.t * .37 + this.phase) * (1 - this.skill) * 3.2
    // ---- steer: pure pursuit on the offset racing line
    const look = clamp(4.5 + v * .34 + S.wb, 7, 34), lim = q.w - S.width / 2 - .25
    const td = clamp(T.lineAt(q.s + look) + this.off + wob, -lim, lim), p = T.at(q.s + look, td, this.p)
    const dx = p.x - c.x, dz = p.z - c.z, sy = Math.sin(c.yaw), cy = Math.cos(c.yaw), lf = dx * sy + dz * cy, ll = dx * cy - dz * sy, L2 = lf * lf + ll * ll
    const kap = 2 * ll / Math.max(L2, 4); let delta = Math.atan(S.wb * kap) + (kap * v - c.r) * .10
    const need = Math.atan(S.wb * S.grip * this.held * 9.81 * 1.12 / Math.max(v * v, 30)), dmax = Math.min(S.lock, need + S.peakF * .92)
    o.steer = clamp(-delta / dmax, -1, 1)
    // ---- speed
    const i = Math.floor(q.s / T.ds), a = this.v[i % T.n], ahead = this.v[(i + Math.floor(2 + v * .12 / T.ds)) % T.n]
    const offl = Math.abs(q.d - T.rl[i % T.n]); let target = Math.min(a, ahead) * (1 - clamp(offl - 1.5, 0, 5) * .012) * slow * (this.pace || 1)
    if (q.w - Math.abs(q.d) < .2) target *= .93
    const e = target - v; o.brake = e < -1.0 ? clamp(-e * .22, 0, 1) : 0
    o.throttle = e > -.3 ? clamp(.25 + e * .35, 0, 1) : 0
    const run = Math.abs(q.d) - (q.w - S.width / 2 - .6); if (run > 0 && q.d * c.steer > 0 && !S.jet) o.throttle *= clamp(1 - run * .8, .2, 1)
    const slipR = Math.abs(c.slipR); if (slipR > .9) o.throttle *= clamp(1.75 - slipR * .8, .15, 1)
    if (Math.abs(c.beta) > .35) { o.throttle *= .4; o.brake *= .3 }
    // ---- recover when wedged
    o.reverse = false
    if (this.rev > 0) { this.rev -= dt; o.reverse = true; o.throttle = .7; o.brake = 0; o.steer = -o.steer }
    else if (this.go && v < 2) { this.stuck += dt; if (this.stuck > 2.2) { this.rev = 1.5; this.stuck = 0; this.fails = (this.fails || 0) + 1 } } else this.stuck = 0
    return o
  }
}
