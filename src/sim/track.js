// Track surface shared by physics, AI and rendering. World: x east, y up, z south (plan y = -z).
const lerp = (a, b, t) => a + (b - a) * t
// The drawn land beside the road as triangles, so that a car in the grass stands on the grass
export class Land {
  constructor(T, pos, index) {
    this.C = 8; this.g = new Map(); const near = new Set(), C = this.C, key = (a, b) => a * 65536 + b, m = index ? index.count : pos.count, I = k => index ? index.getX(k) : k; this.t = []
    for (let i = 0; i < T.n; i++) for (let d = -T.br[i] - 2; d <= T.bl[i] + 4; d += 4) near.add(key(Math.floor((T.x[i] + T.tz[i] * d) / C) + 32768, Math.floor((T.z[i] - T.tx[i] * d) / C) + 32768))
    for (let k = 0; k < m; k += 3) {
      const a = I(k), b = I(k + 1), c = I(k + 2), v = [pos.getX(a), pos.getY(a), pos.getZ(a), pos.getX(b), pos.getY(b), pos.getZ(b), pos.getX(c), pos.getY(c), pos.getZ(c)], X = [v[0], v[3], v[6]], Z = [v[2], v[5], v[8]]; let id = -1
      const x0 = Math.floor(Math.min(...X) / C), x1 = Math.floor(Math.max(...X) / C), z0 = Math.floor(Math.min(...Z) / C), z1 = Math.floor(Math.max(...Z) / C); if ((x1 - x0) * (z1 - z0) > 400) continue
      for (let p = x0; p <= x1; p++) for (let q = z0; q <= z1; q++) { const h = key(p + 32768, q + 32768); if (!near.has(h)) continue; if (id < 0) { id = this.t.length; this.t.push(v) } const l = this.g.get(h); if (l) l.push(id); else this.g.set(h, [id]) }
    }
  }
  at(x, z, y) { // the highest ground here that is not far above y, or -Infinity
    const l = this.g.get((Math.floor(x / this.C) + 32768) * 65536 + Math.floor(z / this.C) + 32768); let best = -Infinity; if (!l) return best
    for (const k of l) {
      const t = this.t[k], a = t[5] - t[8], b = t[6] - t[3], c = t[0] - t[6], e = t[2] - t[8], D = a * c + b * e; if (Math.abs(D) < 1e-9) continue
      const p = x - t[6], q = z - t[8], u = (a * p + b * q) / D, v = (c * q - e * p) / D; if (u < -1e-6 || v < -1e-6 || u + v > 1.000001) continue
      const h = u * t[1] + v * t[4] + (1 - u - v) * t[7]; if (h > best && h < y + 1) best = h
    }
    return best
  }
}
export class Track {
  constructor(d) {
    Object.assign(this, { n: d.n, L: d.length, ds: d.ds, name: d.name, env: d.env, corners: d.corners, sectors: d.sectors, kerbs: d.kerbs, data: d, paved: d.env === 'city' || d.env === 'town' })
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
    if (d.rain) { // where it can rain while the rest of the lap is dry: 0 to 1, with soft ends
      const [a, b] = d.rain, K = this.rainK = F(), R = 14; for (let i = 0; i < n; i++) { const p = ((i - a) % n + n) % n, L = ((b - a) % n + n) % n; K[i] = Math.max(0, Math.min(1, (p + R) / (2 * R), (L + R - p) / (2 * R))); if (p > L + R) K[i] = Math.max(0, Math.min(1, (p - n + R) / (2 * R))) } }
    const ky = this.ky.slice() // smooth vertical curvature: crests go light, dips load up
    for (let i = 0; i < n; i++) { let s = 0; for (let k = -6; k <= 6; k++) s += ky[(i + k + n) % n]; this.ky[i] = s / 13 }
    for (const [a, b, side] of d.kerbs) for (let i = a; i !== b; i = (i + 1) % n) this.kerbMask[i] |= side ? 2 : 1
    // the kerbs as they are drawn (kerb_mesh in blender/tracks/common.py): a rounded section that swells from nothing at either end
    this.kerbT = [F(), F()]; const kw = d.env === 'city' || d.env === 'town' ? .9 : 1.15; this.kerbP = [[-.12, 0], [.10, .035], [.75, .055], [kw, .015], [kw + .1, -.06]]
    for (const [a, b, side] of d.kerbs) { const m = ((b - a) % n + n) % n; for (let j = 0; j <= m; j++) { const i = (a + j) % n; this.kerbT[side ? 1 : 0][i] = Math.max(this.kerbT[side ? 1 : 0][i], Math.min(1, j / 3, (m - j) / 3)) } }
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
  // Height of the ground as it is drawn, at any point near sample i. Exact in tight bends and on kerbs; only the wheels one sees stand on it, the handling uses height()
  touch(px, pz, i) {
    const n = this.n, X = this.x, Z = this.z, TX = this.tx, TZ = this.tz; i = this.idx(i); let j = i + 1 === n ? 0 : i + 1, a, b, k = 0
    while ((a = (px - X[i]) * TX[i] + (pz - Z[i]) * TZ[i]) < 0 && k++ < 24) { j = i; i = i ? i - 1 : n - 1 }
    while ((b = (px - X[j]) * TX[j] + (pz - Z[j]) * TZ[j]) >= 0 && k++ < 48) { i = j; j = j + 1 === n ? 0 : j + 1; a = (px - X[i]) * TX[i] + (pz - Z[i]) * TZ[i] }
    const f = Math.min(1, Math.max(0, a / (a - b || 1))), nx = lerp(TZ[i], TZ[j], f), nz = -lerp(TX[i], TX[j], f), d = ((px - lerp(X[i], X[j], f)) * nx + (pz - lerp(Z[i], Z[j], f)) * nz) / (nx * nx + nz * nz)
    const w = lerp(this.w[i], this.w[j], f), over = Math.abs(d) - w; let y = lerp(this.y[i], this.y[j], f) + lerp(this.bank[i], this.bank[j], f) * (over > 0 ? (d > 0 ? w : -w) : d) - .035 * Math.max(over, 0)
    if (over > -.12) { const K = this.kerbT[d > 0 ? 0 : 1], t = lerp(K[i], K[j], f), P = this.kerbP; if (t > .01) { const u = over > 0 ? over / t : over; for (let c = 1; c < 5; c++) if (u < P[c][0]) { y += Math.max(0, lerp(P[c - 1][1], P[c][1], (u - P[c - 1][0]) / (P[c][0] - P[c - 1][0])) * t); break } } }
    if (over > 0 && this.land) { const h = this.land.at(px, pz, y); if (over > 1.3 ? h > y - .25 : h > y + .004) return h } // right beside the road the bank may already stand higher than the verge ought to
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
  profile(grip, down, mass, brake, accel, vmax, hill = 0, local = 0) { // hill: how much of the slope to allow for when braking. local: grip lost where it is raining
    const n = this.n, v = new Float32Array(n), K = this.rainK, wk = i => local && K ? 1 - local * K[i] : 1
    for (let i = 0; i < n; i++) {
      const k = Math.abs(this.rk[i]) + 1e-5, g = 9.81 * (1 + Math.max(-.5, Math.min(.6, this.ky[i] * 90)) * .25)
      const gr = grip * wk(i), den = k - gr * down / mass; v[i] = Math.min(vmax, den > 1e-5 ? Math.sqrt(gr * g / den) : vmax)
    }
    for (let p = 0; p < 2; p++) for (let i = n - 1; i >= 0; i--) { // braking shares the tyre with cornering
      const j = (i + 1) % n, v2 = v[j] * v[j], lat = Math.min(1, v2 * Math.abs(this.rk[j]) / (grip * wk(j) * (9.81 + down * v2 / mass)))
      v[i] = Math.min(v[i], Math.sqrt(v2 + 2 * Math.max(1, brake * wk(j) + hill * 9.81 * (this.y[j] - this.y[i]) / this.ds) * Math.sqrt(Math.max(.04, 1 - lat * lat)) * this.ds))
    }
    for (let p = 0; p < 2; p++) for (let i = 0; i < n; i++) { // and so does power on the way out
      const j = (i + 1) % n, v2 = v[i] * v[i], lat = Math.min(1, v2 * Math.abs(this.rk[i]) / (grip * wk(i) * (9.81 + down * v2 / mass)))
      v[j] = Math.min(v[j], Math.sqrt(v2 + 2 * accel * wk(i) * Math.sqrt(Math.max(.02, 1 - lat * lat)) * this.ds))
    }
    return v
  }
}
