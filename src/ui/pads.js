// What the thumbs get in a race. Only made in mobile mode.
import { touch, tilting, release } from '../core/touch.js'
import { input } from '../core/input.js'
const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`
export const ICON = {
  pause: svg('<path d="M8 5v14M16 5v14"/>'), camera: svg('<path d="M3 7h12v10H3zM15 11l6-4v10l-6-4"/>'), horn: svg('<path d="M4 10h4l7-5v14l-7-5H4zM18.5 9c1 1 1.5 2 1.5 3s-.5 2-1.5 3"/>'),
  look: svg('<path d="M3 7.5c6-2 12-2 18 0v6c-6 2-12 2-18 0zM12 15v5"/>'), reset: svg('<path d="M5 12a7 7 0 1 0 2.3-5.2M7 3v4h4"/>'), hand: svg('<circle cx="12" cy="12" r="6.5"/><path d="M10.5 15.5v-7h2a2 2 0 0 1 0 4h-2M3.8 6.5a10 10 0 0 0 0 11M20.2 6.5a10 10 0 0 1 0 11"/>'),
  left: svg('<path d="M15 5l-7 7 7 7"/>'), right: svg('<path d="M9 5l7 7-7 7"/>'), up: svg('<path d="M12 6v12M6 12h12"/>'), down: svg('<path d="M6 12h12"/>'),
}
export const NAME = { pause: 'Pause', camera: 'Camera', horn: 'Horn', look: 'Look back', reset: 'Back to the road', hand: 'Handbrake', left: 'Left', right: 'Right', up: 'Gear up', down: 'Gear down' }
const TAP = new Set(['pause', 'camera', 'reset', 'up', 'down'])
export class Pads {
  constructor(hud, race) {
    const b = (k, cls = '') => `<div role="button" aria-label="${NAME[k]}" class="plac key ${cls}" data-pad="${k}">${ICON[k]}</div>`, foot = (k, name) => `<div role="button" aria-label="${name}" class="plac ped ${k}" data-pad="${k}"><u></u><u></u><u></u><b>${name}</b></div>`
    const el = this.el = document.createElement('div'); el.className = 'pads'; el.innerHTML = `<div class="tops">${b('camera')}${b('pause')}</div><div class="mini">${b('horn')}${b('look')}${b('reset')}</div><div class="arrows">${b('left', 'arr')}${b('right', 'arr')}</div>${foot('brake', 'Brake')}${foot('go', 'Accelerate')}${b('hand', 'hand')}<div class="gears">${b('down')}${b('up')}</div>`
    this.r = race; hud.append(el); release(); if (input.device !== 'controller') input.device = 'touch'; this.by = new Map(); this.rs = this.key('reset')
    const stop = e => { if (e.cancelable) e.preventDefault() }, off = e => { const k = this.by.get(e.pointerId); if (!k) return; this.by.delete(e.pointerId); if (![...this.by.values()].includes(k)) { touch.held.delete(k); this.key(k)?.classList.remove('in') } }
    el.addEventListener('pointerdown', e => { const t = e.target.closest('[data-pad]'); if (!t || race.paused) return; const k = t.dataset.pad; e.preventDefault(); try { t.setPointerCapture(e.pointerId) } catch { /* gone already */ } this.by.set(e.pointerId, k); t.classList.add('in'); if (TAP.has(k)) touch.hits.add(k); else touch.held.add(k) })
    el.addEventListener('pointermove', e => { const k = this.by.get(e.pointerId); if (k !== 'left' && k !== 'right') return; const q = el.querySelector('.arrows').getBoundingClientRect(), to = e.clientX < (q.left + q.right) / 2 ? 'left' : 'right'; if (to === k) return; this.by.set(e.pointerId, to); touch.held.delete(k); touch.held.add(to); this.key(k).classList.remove('in'); this.key(to).classList.add('in') }) // a thumb slides from one arrow to the other
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, off); el.addEventListener('contextmenu', stop); el.addEventListener('touchstart', stop, { passive: false })
  }
  key(k) { return this.el.querySelector(`[data-pad="${k}"]`) }
  drop() { this.by.clear(); release(); for (const e of this.el.querySelectorAll('.in')) e.classList.remove('in') }
  update(R) {
    const c = this.el.classList, t = tilting(), v = R.me.v; c.toggle('tilts', t); c.toggle('gearbox', !!v.manual); c.toggle('away', input.device === 'controller')
    this.lost = R.state === 'race' && (R.wrong > .8 || (v.surface === 2 && v.speed < 5)) ? (this.lost || 0) + 1 : 0; this.rs.classList.toggle('hint', this.lost > 50)
    if (!t && !this.told && R.state === 'grid') { this.told = 1; if (touch.by === 'tilt') return 'No tilt, so the arrows steer' } if (t && !this.told && R.state === 'grid') { this.told = 1; return 'Hold it like a steering wheel' }
  }
}
