import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'
import * as St from '../src/game/state.js'
import { lean, wheel, FULL, touch, touchDrive, setTouch, ask, level, tilting, release } from '../src/core/touch.js'
const read = f => fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8'), blank = () => ({ steer: 0, throttle: 0, brake: 0, hand: 0, look: 0, analog: false, horn: false, camera: false, reset: false, pause: false, up: false, down: false })
// A real phone, turned by hand: rotate it in the room, then read off beta and gamma the way the standard defines them
const mul = (A, B) => A.map(r => B[0].map((_, j) => r.reduce((s, v, k) => s + v * B[k][j], 0))), rot = (ax, d) => { const a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return { x: [[1, 0, 0], [0, c, -s], [0, s, c]], y: [[c, 0, s], [0, 1, 0], [-s, 0, c]], z: [[c, -s, 0], [s, c, 0], [0, 0, 1]] }[ax] }
const hold = (turn, back, sideways, heading = 0) => { // screen facing you (you look along +y), leaned back, turned clockwise as you see it; sideways is how far the phone itself is turned round to the left
  const R = mul(rot('z', heading), mul(rot('x', 90 - back), mul(rot('z', -turn), rot('z', sideways)))), D = 180 / Math.PI, [a, b, c] = R[2] // the standard's matrix has -cosB sinG, sinB, cosB cosG in its last row
  let beta = Math.asin(Math.max(-1, Math.min(1, b))) * D, gamma = Math.atan2(-a, c) * D; if (gamma >= 90 || gamma < -90) { beta = (beta >= 0 ? 180 : -180) - beta; gamma += gamma < 0 ? 180 : -180 } return [beta, gamma]
}
test('mobile mode is off for new players and for every save from before it existed', () => {
  assert.equal(St.fresh(1).settings.mobile, false); const old = St.fresh(2); St.buyNew(old, 'hachi'); for (const k of St.OWN) delete old.settings[k]; const S = St.parse(JSON.stringify(old)); assert.equal(S.settings.mobile, false); assert.deepEqual(S.owned, old.owned); assert.equal(S.credits, old.credits)
})
test('nothing looks at the device to decide: only the setting turns it on', () => {
  const all = ['src/core/touch.js', 'src/ui/pads.js', 'src/ui/app.js', 'src/main.js', 'src/core/input.js', 'src/ui/hud.js'].map(read).join('\n'); assert.doesNotMatch(all, /userAgent|maxTouchPoints|ontouchstart|pointer: ?coarse/); assert.doesNotMatch(all, /mobile\s*=\s*true/)
})
test('turning the phone to the right steers right, by the same angle, however it is held', () => {
  for (const [side, angle] of [[90, 90], [-90, 270], [-90, -90], [0, 0]]) for (const heading of [0, 70, 200]) for (const back of [0, 20, 40]) for (const turn of [-30, -12, 0, 12, 30]) { const [b, g] = hold(turn, back, side, heading), d = lean(b, g, angle); assert.ok(Math.abs(d) <= Math.abs(turn) + .01 && Math.abs(d) >= Math.abs(turn) * .8 - .01, `${side} ${heading} ${back} ${turn}: ${d}`); assert.ok(turn === 0 ? Math.abs(d) < .01 : Math.sign(d) === Math.sign(turn), `${side} ${back} ${turn}: ${d}`) }
})
test('no jump anywhere while the phone is turned from side to side', () => {
  for (const back of [0, 1, 30, 70]) { let was = null; for (let t = -44; t <= 44; t += .5) { const [b, g] = hold(t, back, 90), d = lean(b, g, 90); if (was != null) assert.ok(d - was > 0 && d - was < 1.1, `${back} ${t} ${d - was}`); was = d } }
})
test('the steering rests in the middle, is fine near it and reaches full lock', () => { for (const k in FULL) { assert.equal(wheel(1, FULL[k]), 0); assert.ok(wheel(5, FULL[k]) < .25); assert.equal(wheel(FULL[k], FULL[k]), 1); assert.equal(wheel(-60, FULL[k]), -1) } assert.ok(wheel(10, FULL.quick) > wheel(10, FULL.normal) && wheel(10, FULL.normal) > wheel(10, FULL.gentle)) })
test('thumbs, tilt and the small buttons arrive as the same numbers a controller gives', () => {
  setTouch({ mobile: true, steer: 'tilt', tilt: 'normal' }); touch.state = 'live'; touch.deg = 25; let D = blank(); touchDrive(D); assert.equal(D.steer, 1); assert.equal(D.analog, true); level(); D = blank(); touchDrive(D); assert.equal(D.steer, 0); touch.level = 0; touch.deg = -25; D = blank(); touchDrive(D); assert.equal(D.steer, -1)
  touch.held.add('go'); for (let i = 0; i < 12; i++) { const t = performance.now(); while (performance.now() - t < 30); touchDrive(D = blank()) } assert.equal(D.throttle, 1); assert.equal(D.brake, 0); touch.held.delete('go'); touchDrive(D = blank()); assert.equal(D.throttle, 0)
  touch.hits.add('camera'); touchDrive(D = blank()); assert.equal(D.camera, true); touchDrive(D = blank()); assert.equal(D.camera, false); touch.held.add('hand').add('horn').add('look'); touchDrive(D = blank()); assert.deepEqual([D.hand, D.horn, D.look], [1, true, 1]); release()
  touch.state = 'none'; touch.deg = 25; assert.equal(tilting(), false); touch.held.add('left'); touchDrive(D = blank()); assert.equal(D.steer, -1); touch.held.add('right'); touchDrive(D = blank()); assert.equal(D.steer, 0); setTouch({ mobile: false }); assert.deepEqual([touch.on, touch.state, touch.held.size], [false, 'off', 0])
})
test('an iPhone is asked once, from a tap, and only in mobile mode', async () => {
  let n = 0, say = 'granted'; const W = globalThis, keep = [W.DeviceOrientationEvent, W.addEventListener, W.removeEventListener], heard = []; W.DeviceOrientationEvent = { requestPermission: async () => { n++; return say } }; W.addEventListener = (t, f) => heard.push(f); W.removeEventListener = () => {}
  try {
    setTouch({ mobile: false }); ask(); assert.equal(n, 0); setTouch({ mobile: true }); assert.equal(n, 0); ask(); ask(); await 0; await 0; assert.equal(n, 1); assert.equal(touch.state, 'wait'); heard[0]({ beta: null, gamma: null }); assert.equal(touch.state, 'wait'); heard[0]({ beta: 0, gamma: -70 }); assert.equal(tilting(), true); ask(); assert.equal(n, 1)
    setTouch({ mobile: false }); say = 'denied'; setTouch({ mobile: true }); ask(); await 0; await 0; assert.equal(touch.state, 'no'); ask(); assert.equal(n, 2); ask(true); assert.equal(n, 3); await 0
  } finally { setTouch({ mobile: false }); [W.DeviceOrientationEvent, W.addEventListener, W.removeEventListener] = keep }
})
test('nothing in the mobile stylesheet can reach a computer', () => {
  const css = read('src/ui/mobile.css').replace(/\/\*[\s\S]*?\*\//g, '').replace(/@media[^{]*\{/g, ''), shared = read('src/ui/style.css') + read('src/ui/turismo.css')
  for (const block of css.split(/\{[^{}]*\}/)) for (const sel of block.split(/,(?![^(]*\))/).map(s => s.replace(/[}\s]+/g, ' ').trim()).filter(Boolean)) { if (sel.includes('[data-mobile]')) continue; const own = /^\.([\w-]+)/.exec(sel)?.[1]; assert.ok(['pads', 'lvl', 'ph', 'hud'].includes(own) && (own !== 'hud' || sel.includes('.pads')), `"${sel}" is not kept to mobile mode`); if (own !== 'hud') assert.ok(!shared.includes('.' + own + '{') && !shared.includes('.' + own + ' '), own) }
})
