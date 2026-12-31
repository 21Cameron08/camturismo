// Keyboard and controller, for driving and for menus. Touch and tilt join in when mobile mode is on.
import { touch, touchDrive, release } from './touch.js'
const down = new Set(), hits = new Set(), listeners = new Set()
export const KEYS = {
  throttle: ['ArrowUp', 'KeyW'], brake: ['ArrowDown', 'KeyS'], left: ['ArrowLeft', 'KeyA'], right: ['ArrowRight', 'KeyD'], hand: ['Space'], up: ['KeyE'], downshift: ['KeyQ'], camera: ['KeyC'], look: ['KeyB'], horn: ['KeyH'], reset: ['KeyR'], lights: ['KeyL'], pause: ['Escape', 'KeyP'],
}
export const input = { device: 'keyboard', pad: null, deadzone: .10, rumble: true, sens: 1 }
const NAV = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Enter: 'ok', Space: 'ok', Escape: 'back', Backspace: 'back', KeyQ: 'prev', KeyE: 'next', KeyM: 'plan', KeyH: 'horn' }
const emit = (a, e) => { for (const f of [...listeners].reverse()) if (f(a, e) === true) return true }
export const onNav = f => { listeners.add(f); return () => listeners.delete(f) }
addEventListener('keydown', e => { if (/INPUT|TEXTAREA/.test(e.target.tagName)) return; if (!e.repeat) { down.add(e.code); hits.add(e.code) } input.device = 'keyboard'; const a = NAV[e.code]; if (a && emit(a, e)) e.preventDefault(); else if (/^Arrow|Space/.test(e.code)) e.preventDefault() })
addEventListener('keyup', e => down.delete(e.code)); addEventListener('blur', () => down.clear()); addEventListener('pointerdown', () => { if (touch.on) input.device = 'touch' })
const held = k => KEYS[k].some(c => down.has(c)), hit = k => KEYS[k].some(c => hits.has(c))
// standard mapping: 0 A/X  1 B/O  2 X/square  3 Y/triangle  4 LB  5 RB  6 LT  7 RT  9 start  10/11 sticks  12-15 dpad
let prev = [], rep = {}
export function pollPad() {
  const p = [...(navigator.getGamepads?.() || [])].find(g => g && g.connected && g.buttons.length > 9) || null; input.pad = p; if (!p) { prev = []; return null }
  const b = p.buttons.map(x => x.value), was = prev; const edge = i => b[i] > .5 && !(was[i] > .5); prev = b
  if (b.some(v => v > .3) || p.axes.some(a => Math.abs(a) > .4)) input.device = 'controller'
  const now = performance.now(), dir = b[12] > .5 || p.axes[1] < -.6 ? 'up' : b[13] > .5 || p.axes[1] > .6 ? 'down' : b[14] > .5 || p.axes[0] < -.6 ? 'left' : b[15] > .5 || p.axes[0] > .6 ? 'right' : null
  const nav = []; if (dir) { if (rep.d !== dir) { rep = { d: dir, t: now + 380 }; nav.push(dir) } else if (now > rep.t) { rep.t = now + 110; nav.push(dir) } } else rep = {}
  if (edge(0)) nav.push('ok'); if (edge(1)) nav.push('back'); if (edge(4)) nav.push('prev'); if (edge(5)) nav.push('next'); if (edge(9)) nav.push('start'); if (edge(3)) nav.push('alt'); if (edge(2)) nav.push('horn')
  return { b, p, edge, nav }
}
export function menuPad() { const s = pollPad(); if (s) for (const a of s.nav) emit(a === 'start' ? 'ok' : a, null) }
const D = { steer: 0, throttle: 0, brake: 0, hand: 0, analog: false, up: false, down: false, camera: false, look: 0, horn: false, reset: false, pause: false, lights: false }
export function drive() {
  const s = pollPad(); D.steer = (held('right') ? 1 : 0) - (held('left') ? 1 : 0); D.throttle = held('throttle') ? 1 : 0; D.brake = held('brake') ? 1 : 0; D.hand = held('hand') ? 1 : 0; D.analog = false
  D.up = hit('up'); D.down = hit('downshift'); D.camera = hit('camera'); D.look = held('look') ? 1 : 0; D.horn = held('horn'); D.reset = hit('reset'); D.pause = hit('pause'); D.lights = hit('lights')
  if (touch.on && input.device !== 'controller') touchDrive(D)
  if (s) {
    const { b, p, edge } = s; let x = p.axes[0] || 0; const dz = input.deadzone; x = Math.abs(x) < dz ? 0 : (x - Math.sign(x) * dz) / (1 - dz); if (b[14] > .5) x = -1; if (b[15] > .5) x = 1
    if (x || b[7] > .04 || b[6] > .04) { D.analog = true; if (x) D.steer = Math.sign(x) * Math.pow(Math.abs(x), 1.55) * input.sens; D.throttle = Math.max(D.throttle, b[7]); D.brake = Math.max(D.brake, b[6]) } if (input.device === 'controller') D.analog = true
    D.hand = Math.max(D.hand, b[0] > .5 ? 1 : 0); D.up ||= edge(5) || edge(2) && false; D.down ||= edge(4); D.camera ||= edge(3); D.look = Math.max(D.look, b[11] > .5 || p.axes[3] > .7 ? 1 : 0); D.horn ||= b[10] > .5 || b[2] > .5; D.reset ||= edge(8); D.pause ||= edge(9)
  }
  hits.clear(); return D
}
// on foot: W and S walk, A and D step aside, the arrows walk and turn; left stick and right stick on a controller
export function stroll(o) {
  const on = c => down.has(c) ? 1 : 0, p = input.pad; o.f = Math.max(on('KeyW'), on('ArrowUp')) - Math.max(on('KeyS'), on('ArrowDown')); o.s = on('KeyD') - on('KeyA'); o.t = on('ArrowRight') - on('ArrowLeft'); o.u = 0; o.run = !!(on('ShiftLeft') || on('ShiftRight'))
  if (p) { const ax = i => { const v = p.axes[i] || 0, d = Math.max(.12, input.deadzone); return Math.abs(v) < d ? 0 : (v - Math.sign(v) * d) / (1 - d) }; o.f -= ax(1); o.s += ax(0); const t = ax(2), u = ax(3); o.t += Math.sign(t) * Math.pow(Math.abs(t), 1.5); o.u -= Math.sign(u) * Math.pow(Math.abs(u), 1.5); o.run ||= (p.buttons[7]?.value || 0) > .4 || (p.buttons[6]?.value || 0) > .4 || p.buttons[10]?.value > .5 }
}
// round the stand in the paint shop: A and D or the right stick turn the car, W and S or the same stick look over it
export function turn() { const on = c => down.has(c) ? 1 : 0, p = input.pad, ax = i => { const v = p?.axes[i] || 0; return Math.abs(v) < .16 ? 0 : v }; return { x: on('KeyD') - on('KeyA') + ax(2), y: on('KeyW') - on('KeyS') - ax(3) } }
export const flush = () => { hits.clear(); down.clear(); if (touch.on) release() }
let rumT = 0
export function rumble(strong, weak, ms = 60) { const a = input.pad?.vibrationActuator; if (!a || !input.rumble) return; const n = performance.now(); if (n < rumT) return; rumT = n + ms * .7; a.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: Math.min(1, strong), weakMagnitude: Math.min(1, weak) }).catch(() => {}) }
