// Vehicle dynamics: single track model with real load transfer, combined slip and drivetrain,
// plus quiet assists (self-aligning steer, yaw damping) that keep it friendlier than a simulator.
const G = 9.81, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a }
const slipCurve = (x, fall) => { x = Math.abs(x); return x < 1 ? x * (1.5 - .5 * x * x) : 1 - fall * (1 - Math.exp(-(x - 1) * 1.1)) }

export class Vehicle {
  constructor(spec, track, opt = {}) {
    this.spec = spec; this.track = track; this.opt = opt
    this.q = { i: -1 }; this.qf = { i: -1 }
    this.x = this.y = this.z = 0; this.yaw = 0; this.vx = this.vz = this.vy = 0; this.r = 0
    this.steer = 0; this.throttle = 0; this.brake = 0; this.hand = 0
    this.gear = 1; this.ratio = spec.gears[0]; this.rpm = spec.idle; this.shiftT = 0; this.boost = 0; this.spool = .15; this.manual = false
    this.pitch = 0; this.roll = 0; this.pitchV = 0; this.rollV = 0; this.heave = 0; this.heaveV = 0
    this.speed = 0; this.vf = 0; this.vl = 0; this.slipF = 0; this.slipR = 0; this.spin = 0; this.lockF = 0; this.ax = 0; this.ay = 0
    this.seal = spec.fan ? 1 : 0; this.surface = 0; this.wheelRot = [0, 0]; this.air = false; this.hit = 0; this.hitSide = 0; this.offroad = false; this.beta = 0; this.wet = 1 - (1 - (opt.wet || 1)) * (1 - Math.max(spec.wade, opt.snow ? spec.snow ?? (spec.awd ? .4 : 0) : 0)); this.local = opt.local && track.rainK ? opt.local * (1 - spec.wade) : 0 // driven front wheels win back part of what snow takes; local: a shower over one part of the lap
    this.mods = { power: 1, grip: 1 }; this.dist = 0; this.scrape = 0; this.delta = 0; this.draft = 0; this.trail = 0; this.calm = 0
  }
  place(s, d, v = 0) {
    const p = this.track.at(s, d); this.x = p.x; this.z = p.z; this.yaw = Math.atan2(p.tx, p.tz); this.vx = p.tx * v; this.vz = p.tz * v
    this.q.i = p.i; this.track.locate(this.x, this.z, this.q); this.y = this.track.height(this.q); this.vy = 0; this.r = 0; this.gear = 1; this.speed = v; this.calm = 0; this.boost = this.spec.steam || this.spec.spring || this.spec.volt ? 1 : 0
  }
  torqueAt(n) { // normalised rpm -> normalised torque
    const c = this.spec.curve; const u = clamp(n, 0, 1) * (c.length - 1), i = Math.min(c.length - 2, Math.floor(u)); return lerp(c[i], c[i + 1], u - i)
  }
  step(dt, inp) {
    const S = this.spec, T = this.track, m = S.mass, L = S.wb
    // ---- controls: keyboards ramp, sticks follow almost directly
    const analog = inp.analog, sp = Math.max(0, this.speed)
    const rate = analog ? 11 : (Math.abs(inp.steer) < .05 || Math.sign(inp.steer) !== Math.sign(this.steer) ? 6.2 : 3.4)
    this.steer += clamp(inp.steer - this.steer, -rate * dt, rate * dt)
    this.throttle += clamp(inp.throttle - this.throttle, -9 * dt, (analog ? 12 : 5.5) * dt)
    this.brake += clamp(inp.brake - this.brake, -12 * dt, (analog ? 14 : 7) * dt); this.hand = inp.hand || 0
    const sy = Math.sin(this.yaw), cy = Math.cos(this.yaw)
    let vf = this.vx * sy + this.vz * cy, vl = this.vx * cy - this.vz * sy // forward (sin,cos), left (cos,-sin)
    T.locate(this.x, this.z, this.q); const q = this.q
    const surf = T.surface(q); this.surface = surf
    const gy = T.height(q)
    // ---- vertical: follow the road, leave it over crests
    const along = this.vx * q.tx + this.vz * q.tz, across = this.vx * q.tz - this.vz * q.tx
    const gv = q.dy * along + q.bank * across
    if (this.y > gy + .02 || (this.vy > gv + .9 && along > 20)) {
      this.vy -= G * dt; this.y += this.vy * dt; this.air = this.y > gy + .05
      if (this.y <= gy) { const imp = gv - this.vy; this.heaveV -= clamp(imp * .5, 0, 2.2); this.y = gy; this.vy = gv; this.air = false; this.land = imp }
    } else { this.y = gy; this.vy = gv; this.air = false }
    const load = this.air ? 0 : clamp(1 + q.ky * along * along / G, .25, 1.7)
    // ---- loads
    const v2 = vf * vf, down = S.down * v2
    const W = m * G * load, tr = clamp(m * this.ax * S.cgh / L, -W * .32, W * .32)
    const surfs = surf === 0 ? 1 : surf === 1 ? .78 : .30
    if (S.fan) { const to = this.air ? 0 : surfs; this.seal += (to - this.seal) * Math.min(1, dt * (to > this.seal ? 3.6 : 4.2)) } // a fan holds the car down at any speed, as long as there is a road under the skirt
    const pull = S.fan * this.seal, held = 1 + pull / (m * G)
    const Nf = Math.max(W * S.front - tr + down * S.aeroF + pull * S.fanF, m * .4), Nr = Math.max(W * (1 - S.front) + tr + down * (1 - S.aeroF) + pull * (1 - S.fanF), m * .4)
    const surfMu = surf === 0 ? 1 : surf === 1 ? .96 : T.paved ? .8 : T.env === 'hall' ? .88 : S.offroad
    const mu = S.grip * this.mods.grip * this.wet * surfMu * (this.local ? 1 - this.local * T.rainK[this.q.i] : 1)
    // ---- steering: limited to what the front tyres can use at this speed, eased by countersteer assist
    const beta = sp > 4 ? Math.atan2(vl, Math.abs(vf)) : 0; this.beta = beta
    const need = Math.atan(L * mu * held * G * 1.12 / Math.max(v2, 30)), dmax = Math.min(S.lock, need + S.peakF * .92)
    const drift = clamp((Math.abs(beta) - .07) / .22, 0, 1), assist = this.opt.ai ? 1 : S.selfSteer
    let delta = -this.steer * dmax + 0
    // positive delta = steer left (yaw +). front wheels trail toward the direction of travel in a slide
    delta = delta + beta * drift * assist
    // the front tyres are never asked for much more than their peak: full lock stays useful instead of scrubbing
    const vA = Math.atan2(vl + L * (1 - S.front) * this.r, Math.max(Math.abs(vf), 3)), win = S.peakF * (this.opt.ai ? 1.02 : 1.16) + clamp(1 - sp / 9, 0, 1) * .5
    if (vf > 0) delta = clamp(delta, vA - win, vA + win)
    if (S.wander && !this.air) { const u = this.dist; delta += S.wander * clamp((sp - 18) / 30, 0, 1) * (1 - clamp(Math.abs(this.ay) / 4.5, 0, 1)) * (Math.sin(u * .071) + .6 * Math.sin(u * .163 + 1.3) + .35 * Math.sin(u * .39 + .5)) } // very light cars follow the creases in the road, until a corner leans on them
    if (S.keep && !this.opt.ai && !this.air && vf > 9) { // near the edge of the road the steering makes a suggestion. Whoever steers on regardless is let go, and nothing more is said about it
      const on = q.d + across * .75, sg = Math.sign(on), k = Math.abs(q.d) > q.w + 1.4 ? 0 : clamp((Math.abs(on) - q.w + .75) / 1.5, 0, 1) * (1 - .85 * clamp(-this.steer * sg * 1.4, 0, 1)); this.nudge = k; delta -= sg * k * S.keep * dmax }
    delta = clamp(delta, -S.lock, S.lock); this.delta = delta
    // ---- drivetrain
    let Fx = 0, FxF = 0, FxR = 0; const wheelV = Math.max(Math.abs(vf), .5)
    this.shiftT = Math.max(0, this.shiftT - dt)
    const thr = this.throttle, rev = this.gear < 0
    if (S.jet) {
      const target = .16 + .84 * thr; this.spool += (target - this.spool) * dt * (target > this.spool ? S.spoolUp : S.spoolDown)
      Fx = S.thrust * this.mods.power * Math.pow(clamp((this.spool - .16) / .84, 0, 1), 1.5) * (1 + sp * .0016)
      this.rpm = lerp(S.idle, S.redline, this.spool); this.jetF = Fx
      const crawl = thr > .02 && !rev ? S.crawl * thr * clamp(1 - sp / S.crawlV, 0, 1) : 0; FxR = crawl // wheel motors get it off the line
      if (rev) { FxR = -m * 3 * thr * clamp(1 - Math.abs(vf) / 7, 0, 1); Fx = 0 }
      this.autoShift(dt, 0, inp)
    } else {
      const wR = S.r, even = S.cvt && !rev; let turn = this.rpm
      if (even) { // no steps: the engine goes to the note it likes, and the gearbox fits that to the road. Up to walking pace, and when little is asked, the motors see to it alone
        const wh = Math.abs(vf) / wR * 9.549 * S.final, off = thr < .05 || thr < .30 && sp < 13 || sp < 2.2 && thr < .55, want = off ? 0 : S.cvt * S.redline * (.30 + .70 * thr) * (.93 + .07 * clamp(sp / 42, 0, 1))
        this.rpm += clamp(Math.max(want, off ? 0 : wh * S.tall) - this.rpm, -7000 * dt, 7600 * dt); turn = Math.max(this.rpm, 1700); this.ratio = clamp(turn / Math.max(wh, 1), S.tall, S.gears[0])
      }
      const ratio = (rev ? -S.gears[0] * 1.05 : even ? this.ratio : S.gears[this.gear - 1]) * S.final
      let rpmW = Math.abs(vf) / wR * Math.abs(ratio) * 9.549 * (1 + this.spin * .55)
      const launch = S.idle + (S.launch - S.idle) * thr; const rpmT = Math.max(rpmW, this.gear === 1 || rev ? launch : S.idle * .9)
      if (!even) { this.rpm += (clamp(rpmT, S.idle, S.redline * 1.02) - this.rpm) * Math.min(1, dt * (this.shiftT > 0 ? 9 : 22)); turn = this.rpm }
      let tq = this.torqueAt(turn / S.redline) * S.torque * this.mods.power
      if (S.turbo) { const tb = thr * clamp((this.rpm / S.redline - .28) / .3, 0, 1); this.boost += (tb - this.boost) * dt * (tb > this.boost ? S.turboUp : 5); tq *= 1 - S.turbo + S.turbo * this.boost }
      if (S.steam) { // full regulator empties the boiler, any pause refills it
        this.boost = clamp(this.boost + (thr > .08 ? S.fill * .3 - S.use / this.mods.power * thr * (.4 + .6 * clamp(this.rpm / S.redline, 0, 1)) : S.fill * (1 + .5 * this.brake)) * dt, 0, 1); tq *= 1 - S.steam * (1 - this.boost) }
      if (S.spring) { // a mainspring pulls hardest when full; using it lets it down, the brakes wind it up again
        this.boost = clamp(this.boost + ((thr < .08 ? S.coast : 0) + S.wind * this.brake * clamp(sp / 24, 0, 1.4) - S.use / Math.sqrt(this.mods.power) * thr * (.4 + .6 * clamp(this.rpm / S.redline, 0, 1))) * dt, 0, 1); tq *= 1 - S.spring * (1 - this.boost) }
      if (S.volt) { // a battery gives everything it has while it is cool; work warms it, a pause cools it, and the brakes pay back what they take
        this.boost = clamp(this.boost + ((thr < .08 ? S.cool : 0) + S.regen * this.brake * clamp(sp / 28, 0, 1.3) - S.use / Math.sqrt(this.mods.power) * thr * (.3 + .7 * clamp(this.rpm / S.redline / S.base, 0, 1))) * dt, 0, 1); tq *= 1 - S.volt * clamp(1 - this.boost / S.knee, 0, 1) }
      if (S.nose) tq *= 1 + S.nose * this.trail // on the scent of something
      if (S.hybrid) tq += S.hybrid * clamp(1.25 - this.rpm / S.redline, .1, 1) * thr
      const cut = this.rpm > S.redline ? .0 : 1, eng = this.shiftT > 0 ? 0 : 1
      let Fd = tq * thr * ratio / wR * .9 * cut * eng
      if (thr < .05 && !rev && Math.abs(vf) > 2) Fd -= S.engBrake * m * (even ? .5 : this.rpm / S.redline) * eng // lift-off drag. A hybrid puts it back in the battery, and it is the same at any speed
      FxF = Fd * S.awd; FxR = Fd * (1 - S.awd)
      this.autoShift(dt, rpmW, inp)
    }
    // ---- brakes
    const bF = S.brake * m * this.brake; const sgn = Math.abs(vf) < .3 ? 0 : Math.sign(vf)
    let BF = bF * S.bias, BR = bF * (1 - S.bias)
    const maxF = mu * Nf, maxR = mu * Nr
    this.lockF = clamp(BF / maxF - 1, 0, 1); const capR = maxR * .7; if (BR > capR) { BF += BR - capR; BR = capR } // brake distribution keeps the tail behind you
    BF = Math.min(BF, maxF * .95)
    if (this.hand) { BR = maxR * .62; FxR *= .2 }
    // ---- traction limit with a soft shoulder: extra throttle becomes wheelspin, not acceleration
    const tc = this.opt.tc ?? .55, hold = maxR * S.traction // slicks push harder than they corner
    const over = Math.max(Math.abs(FxR) / (hold * 1.02) - 1, Math.abs(FxF) / (maxF * 1.02) - 1, 0)
    this.spin += (clamp(over * (1 - tc * .6), 0, 1.4) - this.spin) * Math.min(1, dt * 10)
    FxR = clamp(FxR, -hold, hold) * (1 - .10 * clamp(this.spin, 0, 1)); FxF = clamp(FxF, -maxF, maxF) * (1 - .10 * clamp(this.spin, 0, 1))
    const longF = FxF - sgn * BF, longR = FxR - sgn * BR
    // ---- lateral
    const a = L * (1 - S.front), b = L * S.front, vfs = Math.max(Math.abs(vf), 3.0)
    const alF = Math.atan2(vl + a * this.r, vfs) - delta * (vf < 0 ? -1 : 1), alR = Math.atan2(vl - b * this.r, vfs)
    this.slipF = alF / S.peakF; this.slipR = alR / S.peakR
    const useF = Math.sqrt(Math.max(1 - (longF / maxF) ** 2, .2)), useR = Math.sqrt(Math.max(1 - (longR / (sgn * longR > 0 ? hold : maxR)) ** 2 * S.powerOver, .16)) * (this.hand ? .42 : 1)
    let FyF = -Math.sign(alF) * maxF * slipCurve(this.slipF, S.fall) * useF
    let FyR = -Math.sign(alR) * maxR * slipCurve(this.slipR, S.fall * .8) * useR * S.rearGrip
    if (this.air) { FyF = FyR = 0; FxF = FxR = 0; BF = BR = 0 }
    // ---- resistances
    if (S.ruhe) this.calm = clamp(this.calm + (this.brake > .05 || surf === 2 ? -2.6 : sp > 36 && !this.air ? .36 : -.30) * dt, 0, 1) // above 130 with the brakes left alone it lets itself down, and everybody in the back goes to sleep
    const dragC = S.drag * (1 - this.draft) * (1 - S.ruhe * this.calm), roll = m * G * (.012 + (surf === 2 ? (T.paved ? .02 : T.env === 'hall' ? .015 : S.offDrag) : 0))
    const cosD = Math.cos(delta), sinD = Math.sin(delta), lF = this.air ? 0 : longF, lR = this.air ? 0 : longR
    let Ff = Fx + lF * cosD - FyF * sinD + lR - dragC * vf * Math.abs(vf) - (Math.abs(vf) > .2 ? Math.sign(vf) * roll : vf * roll)
    let Fl = FyF * cosD + lF * sinD + FyR
    // gravity along the slope and bank
    if (!this.air) Ff -= m * G * q.dy * (sy * q.tx + cy * q.tz)
    if (!this.air) { const g = -m * G * q.bank, lx = q.tz, lz = -q.tx; Ff += g * (lx * sy + lz * cy); Fl += g * (lx * cy - lz * sy) }
    // ---- integrate
    const Iz = m * S.iz * L * L
    let Mz = a * (FyF * cosD + lF * sinD) - b * FyR
    if (S.vector && thr > .1) Mz += -this.steer * S.vector * m * clamp(sp / 15, 0, 1) // torque vectoring cars rotate on power
    const rDes = clamp(vf * delta / L / (1 + S.under * v2), -mu * held * G / Math.max(sp, 6) * 1.15, mu * held * G / Math.max(sp, 6) * 1.15)
    if (!this.air) Mz += (rDes - this.r) * Iz * S.stab * (this.hand ? .25 : 1)
    const axF = Ff / m, ayL = Fl / m
    this.ax += (axF - this.ax) * Math.min(1, dt * 12); this.ay += (ayL - this.ay) * Math.min(1, dt * 12)
    vf += (axF + 0) * dt; vl += ayL * dt; this.r += Mz / Iz * dt; this.r *= 1 - .4 * dt
    if (sp < 4) { // low speed: roll without skating
      const k = clamp(1 - sp / 4, 0, 1), rk = vf * Math.tan(delta) / L; this.r = lerp(this.r, rk, Math.min(1, k * dt * 14)); vl = lerp(vl, rk * b, Math.min(1, k * dt * 14))
      if (this.brake > .2 && Math.abs(vf) < .6 && thr < .05) vf *= 1 - Math.min(1, 14 * dt)
    }
    this.vx = vf * sy + vl * cy; this.vz = vf * cy - vl * sy
    this.yaw = wrap(this.yaw + this.r * dt); this.x += this.vx * dt; this.z += this.vz * dt
    this.vf = vf; this.vl = vl; this.speed = Math.hypot(vf, vl); this.dist += this.speed * dt
    this.wheelRot[0] += vf / S.r * dt * (this.lockF > .5 ? .2 : 1); this.wheelRot[1] += (this.hand ? .1 : 1) * vf / S.r * dt * (1 + this.spin * 1.6)
    this.walls(dt); this.body(dt, surf, load)
    this.offroad = Math.abs(q.d) > q.w + 1.3
  }
  autoShift(dt, rpmW, inp) {
    const S = this.spec
    if (inp.reverse) { if (this.gear > 0 && this.speed < 2.5) { this.gear = -1; this.shiftT = .1 } return }
    if (this.gear < 0) { if (!inp.reverse) { this.gear = 1 } return }
    if (S.jet) return
    if (this.manual) {
      if (inp.up && this.gear < S.gears.length) { this.gear++; this.shiftT = S.shift; this.shifted = 1 }
      if (inp.down && this.gear > 1 && rpmW * S.gears[this.gear - 2] / S.gears[this.gear - 1] < S.redline * 1.05) { this.gear--; this.shiftT = S.shift * .7; this.shifted = -1 }
      return
    }
    if (this.shiftT > 0) return
    const rr = Math.abs(this.vf) / S.r * S.final * 9.549
    const at = rr * S.gears[this.gear - 1] / S.redline, spun = this.rpm > S.redline * .985 && at > .80 // wheelspin has run the engine up to the limiter: change up, or it will sit there
    if (this.gear < S.gears.length && (spun || at > (this.throttle > .6 ? S.shiftAt : S.shiftAt * .72))) { this.gear++; this.shiftT = S.shift; this.shifted = 1 }
    else if (this.gear > 1 && rr * S.gears[this.gear - 2] < S.redline * (this.throttle > .6 || this.brake > .2 ? .74 : .48)) { this.gear--; this.shiftT = S.shift * .7; this.shifted = -1 }
  }
  walls(dt) {
    const T = this.track, q = T.locate(this.x, this.z, this.q); this.hit *= Math.exp(-dt * 6); this.scrape *= Math.exp(-dt * 10)
    const hw = this.spec.width / 2, hl = this.spec.len / 2, sy = Math.sin(this.yaw), cy = Math.cos(this.yaw)
    const cosA = Math.abs(sy * q.tx + cy * q.tz), sinA = Math.abs(sy * q.tz - cy * q.tx), ext = hw * cosA + hl * sinA
    for (const [lim, sg] of [[q.bl, 1], [q.br, -1]]) {
      const pen = q.d * sg + ext * .94 - lim
      if (pen > 0) {
        const nx = q.tz * sg, nz = -q.tx * sg // outward
        this.x -= nx * pen; this.z -= nz * pen
        const vn = this.vx * nx + this.vz * nz
        if (vn > 0) {
          const tx = q.tx, tz = q.tz, vt = this.vx * tx + this.vz * tz
          const nvn = -vn * .18, nvt = vt * (1 - clamp(vn * .028, 0, .45)) * (1 - .35 * dt)
          this.vx = nvt * tx + nvn * nx; this.vz = nvt * tz + nvn * nz
          const ang = wrap(Math.atan2(tx * Math.sign(vt || 1), tz * Math.sign(vt || 1)) - this.yaw)
          if (Math.abs(ang) < 1.3) this.r += clamp(ang * 5, -2.5, 2.5) * clamp(vn * .12, .1, .9)
          if (vn > .8) { this.hit = Math.max(this.hit, clamp(vn / 12, 0, 1)); this.hitSide = sg; this.newHit = vn }
        }
        this.scrape = clamp(this.speed / 30, 0, 1); q.d -= sg * pen
      }
    }
  }
  body(dt, surf, load) { // visual suspension
    const S = this.spec, k = S.susK, c = S.susC
    const rough = surf === 2 ? .9 : surf === 1 ? .7 : .05, sp = Math.min(this.speed, 50) / 50, j = () => (Math.random() - .5)
    this.pitchV += ((-this.ax * S.pitchG - this.pitch) * k - this.pitchV * c + j() * rough * sp * 16) * dt; this.pitch += this.pitchV * dt
    this.rollV += ((this.ay * S.rollG - this.roll) * k - this.rollV * c + j() * rough * sp * 18) * dt; this.roll += this.rollV * dt
    this.heaveV += ((-(load - 1) * .05 - .015 * this.calm - this.heave) * k * 1.3 - this.heaveV * c + j() * rough * sp * 5) * dt; this.heave = clamp(this.heave + this.heaveV * dt, -.09, .09)
  }
}

// Two-disc car to car contact with a mass weighted impulse
export function collide(a, b) {
  const dx = b.x - a.x, dz = b.z - a.z, R = (a.spec.len + b.spec.len) * .55; if (dx * dx + dz * dz > R * R || Math.abs(a.y - b.y) > 3) return 0
  let hitV = 0
  for (const fa of [-1, 0, 1]) for (const fb of [-1, 0, 1]) {
    const la = fa * (a.spec.len / 2 - a.spec.width / 2), lb = fb * (b.spec.len / 2 - b.spec.width / 2)
    const ax = a.x + Math.sin(a.yaw) * la, az = a.z + Math.cos(a.yaw) * la, bx = b.x + Math.sin(b.yaw) * lb, bz = b.z + Math.cos(b.yaw) * lb
    let nx = bx - ax, nz = bz - az; const d = Math.hypot(nx, nz) || 1e-4, pen = (a.spec.width + b.spec.width) * .485 - d
    if (pen <= 0) continue
    nx /= d; nz /= d; const im = 1 / a.spec.mass, jm = 1 / b.spec.mass, t = pen / (im + jm) * .5
    a.x -= nx * t * im; a.z -= nz * t * im; b.x += nx * t * jm; b.z += nz * t * jm
    const rel = (a.vx - b.vx) * nx + (a.vz - b.vz) * nz
    if (rel > 0) {
      const J = 1.18 * rel / (im + jm) * .6; a.vx -= J * im * nx; a.vz -= J * im * nz; b.vx += J * jm * nx; b.vz += J * jm * nz
      const ta = (Math.sin(a.yaw) * nz - Math.cos(a.yaw) * nx) * la, tb = (Math.sin(b.yaw) * nz - Math.cos(b.yaw) * nx) * lb
      a.r += clamp(ta * J * im * .10, -.5, .5); b.r -= clamp(tb * J * jm * .10, -.5, .5)
      hitV = Math.max(hitV, rel); a.hit = Math.max(a.hit, clamp(rel / 14, 0, 1)); b.hit = Math.max(b.hit, clamp(rel / 14, 0, 1))
    }
  }
  return hitV
}
