// Mobile mode: the phone is the wheel, two pedals under the thumbs, a few small buttons.
// Nothing in here runs until the switch in Settings is on. The game never looks at what kind of device it is on.
const RAD = Math.PI / 180, W = globalThis
export const FULL = { gentle: 34, normal: 25, quick: 17 } // degrees of tilt for the whole steering lock
export const touch = { on: false, by: 'tilt', tilt: 'normal', state: 'off', deg: 0, level: 0, held: new Set(), hits: new Set(), go: 0, stop: 0, at: 0 }
// How far the phone is turned like a steering wheel, in degrees, right is positive. beta and gamma are the browser's,
// angle is how the picture is turned on the phone. Works upright, leaned back, flat on a table and either way round.
export function lean(beta, gamma, angle = 0) {
  const b = beta * RAD, g = gamma * RAD, a = angle * RAD, x = -Math.cos(b) * Math.sin(g), y = Math.sin(b), z = Math.cos(b) * Math.cos(g) // where up is, seen from the phone
  return Math.atan2(y * Math.sin(a) - x * Math.cos(a), Math.hypot(x * Math.sin(a) + y * Math.cos(a), z * .6)) / RAD
}
// a little rest in the middle, fine near it, full lock at the end
export function wheel(deg, full = FULL.normal) { const a = Math.abs(deg); return a <= 1.5 ? 0 : Math.sign(deg) * Math.pow(Math.min(1, (a - 1.5) / (full - 1.5)), 1.3) }
export const tilting = () => touch.on && touch.by === 'tilt' && touch.state === 'live'
const turned = () => W.screen?.orientation?.angle ?? W.orientation ?? 0
let timer = 0
function felt(e) { if (e.beta == null || e.gamma == null) return; const d = lean(e.beta, e.gamma, turned()); touch.deg = touch.state === 'live' ? touch.deg + (d - touch.deg) * .55 : d; touch.state = 'live' }
function listen() { if (touch.state === 'live') return; W.removeEventListener('deviceorientation', felt); W.addEventListener('deviceorientation', felt); touch.state = 'wait'; clearTimeout(timer); timer = setTimeout(() => { if (touch.state === 'wait') touch.state = 'none' }, 1500) }
// An iPhone wants to be asked, and only from a tap. Everything else simply starts to report.
export function ask(again) {
  const D = W.DeviceOrientationEvent; if (!touch.on || touch.by !== 'tilt') return; if (!D) { touch.state = 'none'; return }
  if (!D.requestPermission) { if (touch.state === 'off' || again) listen(); return }
  if (touch.state !== 'off' && !(again && touch.state !== 'live')) return
  touch.state = 'asked'; D.requestPermission().then(r => { if (r === 'granted') listen(); else touch.state = 'no' }, () => { touch.state = 'off' })
}
export function setTouch(s) {
  Object.assign(touch, { on: !!s?.mobile, by: s?.steer || 'tilt', tilt: s?.tilt || 'normal' })
  if (!touch.on) { W.removeEventListener?.('deviceorientation', felt); clearTimeout(timer); touch.state = 'off'; touch.level = 0; release(); return }
  if (!W.DeviceOrientationEvent?.requestPermission) ask()
}
// whatever way you are sitting or lying, this is straight ahead
export const level = () => { touch.level = touch.deg }
export function release() { touch.held.clear(); touch.hits.clear(); touch.go = touch.stop = 0 }
// fingers into the same few numbers the keyboard and the controller give
export function touchDrive(D) {
  const H = touch.held, P = touch.hits, now = performance.now(), dt = Math.min(.05, (now - touch.at) / 1000), foot = (v, want, up) => want > v ? Math.min(want, v + up * dt) : want; touch.at = now
  touch.go = foot(touch.go, H.has('go') ? 1 : 0, 6); touch.stop = foot(touch.stop, H.has('brake') ? 1 : 0, 8)
  if (tilting()) { D.steer = D.steer || wheel(touch.deg - touch.level, FULL[touch.tilt]); D.analog = true } else if (H.has('left') !== H.has('right')) D.steer = H.has('right') ? 1 : -1
  D.throttle = Math.max(D.throttle, touch.go); D.brake = Math.max(D.brake, touch.stop); if (H.has('hand')) D.hand = 1; if (H.has('look')) D.look = 1; if (H.has('horn')) D.horn = true
  for (const k of ['up', 'down', 'camera', 'reset', 'pause']) if (P.has(k)) D[k] = true; P.clear()
}
// ---- the whole screen, where the browser lets a page have it. Remembered, and only ever from a tap
export const canFill = () => !!W.document?.fullscreenEnabled
export async function fill(on = true) {
  if (!canFill()) return; const d = document
  try { if (!on) { if (d.fullscreenElement) await d.exitFullscreen(); return } if (!d.fullscreenElement) await d.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape') } catch { /* it would rather not */ }
}
