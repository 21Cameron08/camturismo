// Track surface shared by physics, AI and rendering. World: x east, y up, z south (plan y = -z).
const lerp = (a, b, t) => a + (b - a) * t
export class Track {
  constructor(d) {
    Object.assign(this, { n: d.n, L: d.length, ds: d.ds, name: d.name, env: d.env, corners: d.corners, sectors: d.sectors, kerbs: d.kerbs, data: d })
    const n = d.n, F = () => new Float32Array(n)
    this.x = Float32Array.from(d.x); this.z = Float32Array.from(d.y, v => -v); this.y = Float32Array.from(d.z)
    this.w = Float32Array.from(d.w); this.bl = Float32Array.from(d.bl); this.br = Float32Array.from(d.br)
    this.bank = Float32Array.from(d.bank); this.rl = Float32Array.from(d.rl); this.rk = Float32Array.from(d.rk)
    this.tx = F(); this.tz = F(); this.dy = F(); this.ky = F(); this.kerbMask = new Uint8Array(n)
    for (let i = 0; i < n; i++) {
      const a = (i + n - 1) % n, b = (i + 1) % n, dx = this.x[b] - this.x[a], dz = this.z[b] - this.z[a], l = Math.hypot(dx, dz)
      this.tx[i] = dx / l; this.tz[i] = dz / l
      this.dy[i] = (this.y[b] - this.y[a]) / (2 * this.ds); this.ky[i] = (this.y[b] - 2 * this.y[i] + this.y[a]) / (this.ds * this.ds)
    }
    const ky = this.ky.slice() // smooth vertical curvature: crests go light, dips load up
    for (let i = 0; i < n; i++) { let s = 0; for (let k = -6; k <= 6; k++) s += ky[(i + k + n) % n]; this.ky[i] = s / 13 }
    for (const [a, b, side] of d.kerbs) for (let i = a; i !== b; i = (i + 1) % n) this.kerbMask[i] |= side ? 2 : 1
  }
  idx(i) { return ((i % this.n) + this.n) % this.n }
  // Locate a point. q is a reusable result with hint index q.i
  locate(px, pz, q) {
    const n = this.n; let best = 1e18, bi = q.i | 0
    const test = i => { const k = this.idx(i), dx = px - this.x[k], dz = pz - this.z[k], d = dx * dx + dz * dz; if (d < best) { best = d; bi = k } }
    if (q.i == null || q.i < 0) for (let i = 0; i < n; i += 4) test(i)
    const c = bi; for (let k = -10; k <= 10; k++) test(c + k)
    // project on the tangent for a continuous arc position
    const dx = px - this.x[bi], dz = pz - this.z[bi]; let along = dx * this.tx[bi] + dz * this.tz[bi]
    let i0 = bi, f = along / this.ds
    if (f < 0) { i0 = this.idx(bi - 1); f += 1 }
    f = Math.min(1, Math.max(0, f)); const i1 = (i0 + 1) % n
    const tx = lerp(this.tx[i0], this.tx[i1], f), tz = lerp(this.tz[i0], this.tz[i1], f), tl = Math.hypot(tx, tz) || 1
    const cx = lerp(this.x[i0], this.x[i1], f), cz = lerp(this.z[i0], this.z[i1], f)
    q.i = bi; q.i0 = i0; q.i1 = i1; q.f = f; q.s = (i0 + f) * this.ds; q.tx = tx / tl; q.tz = tz / tl
    q.d = (px - cx) * q.tz - (pz - cz) * q.tx // left positive: left = (tz, -tx)
    q.w = lerp(this.w[i0], this.w[i1], f); q.bl = lerp(this.bl[i0], this.bl[i1], f); q.br = lerp(this.br[i0], this.br[i1], f)
    q.bank = lerp(this.bank[i0], this.bank[i1], f); q.dy = lerp(this.dy[i0], this.dy[i1], f); q.ky = lerp(this.ky[i0], this.ky[i1], f)
    q.yc = lerp(this.y[i0], this.y[i1], f); q.kerb = this.kerbMask[bi]
    return q
  }
  height(q, d = q.d) {
    const w = q.w, dc = Math.max(-w, Math.min(w, d)), over = Math.max(Math.abs(d) - w, 0)
    let y = q.yc + q.bank * dc - .035 * over
    if (over > 0 && over < 1.15 && (q.kerb & (d > 0 ? 1 : 2))) y += .05 * Math.min(1, over / .3)
    return y
  }
  surface(q, d = q.d) { // 0 road 1 kerb 2 grass/verge
    const over = Math.abs(d) - q.w
    if (over <= 0) return 0
    if (over < 1.15 && (q.kerb & (d > 0 ? 1 : 2))) return 1
    return 2
  }
  at(s, d, out = {}) { // world position of (s, d)
    const n = this.n; let u = s / this.ds; u = ((u % n) + n) % n; const i0 = Math.floor(u), i1 = (i0 + 1) % n, f = u - i0
    const tx = lerp(this.tx[i0], this.tx[i1], f), tz = lerp(this.tz[i0], this.tz[i1], f)
    out.x = lerp(this.x[i0], this.x[i1], f) + tz * d; out.z = lerp(this.z[i0], this.z[i1], f) - tx * d
    out.y = lerp(this.y[i0], this.y[i1], f) + lerp(this.bank[i0], this.bank[i1], f) * d; out.tx = tx; out.tz = tz; out.i = i0
    return out
  }
  lineAt(s) { const u = ((s / this.ds % this.n) + this.n) % this.n, i = Math.floor(u); return lerp(this.rl[i], this.rl[(i + 1) % this.n], u - i) }
  // Speed the car can carry at every sample: lateral grip, then braking and drive limits
  profile(grip, down, mass, brake, accel, vmax) {
    const n = this.n, v = new Float32Array(n)
    for (let i = 0; i < n; i++) {
      const k = Math.abs(this.rk[i]) + 1e-5, g = 9.81 * (1 + Math.max(-.5, Math.min(.6, this.ky[i] * 90)) * .25)
      const den = k - grip * down / mass; v[i] = Math.min(vmax, den > 1e-5 ? Math.sqrt(grip * g / den) : vmax)
    }
    for (let p = 0; p < 2; p++) for (let i = n - 1; i >= 0; i--) { // braking shares the tyre with cornering
      const j = (i + 1) % n, v2 = v[j] * v[j], lat = Math.min(1, v2 * Math.abs(this.rk[j]) / (grip * (9.81 + down * v2 / mass)))
      v[i] = Math.min(v[i], Math.sqrt(v2 + 2 * brake * Math.sqrt(Math.max(.04, 1 - lat * lat)) * this.ds))
    }
    for (let p = 0; p < 2; p++) for (let i = 0; i < n; i++) { // and so does power on the way out
      const j = (i + 1) % n, v2 = v[i] * v[i], lat = Math.min(1, v2 * Math.abs(this.rk[i]) / (grip * (9.81 + down * v2 / mass)))
      v[j] = Math.min(v[j], Math.sqrt(v2 + 2 * accel * Math.sqrt(Math.max(.02, 1 - lat * lat)) * this.ds))
    }
    return v
  }
}
