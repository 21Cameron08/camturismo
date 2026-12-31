// Walking round your own cars: the museum, or the garage in the Turismo style. The buildings are in game/walk.js;
// here is what you see on top of them: what you are standing at, the panel for a car, the floor plan, and the fingers.
import * as St from '../game/state.js'
import * as A from '../core/audio.js'
import * as Plan from '../game/plan.js'
import { coat, paintable, sign } from '../game/paint.js'
import { Walk } from '../game/walk.js'
import { EDITIONS, edition } from '../data/cars.js'
import { BRANDS } from '../data/brands.js'
import { EVENTS } from '../data/events.js'
import { ABSENT } from '../data/keepsakes.js'
import { input, stroll } from '../core/input.js'
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), clamp = (v, a, b) => Math.min(b, Math.max(a, v))
const many = (n, a, b) => `${n < 13 ? St.word(n) : n} ${n === 1 ? a : b}`, Cap = t => t[0].toUpperCase() + t.slice(1), PACE = .80

export const Stroll = {
  // everything the building was laid out for. If any of it has changed, it is laid out again
  wkSign() { const S = this.S, g = this.tur; return JSON.stringify([g, S.settings.theme, S.settings.mobile, S.settings.roof, this.hall.stage.px, S.owned.map(c => [c.uid, c.paint, sign(c)]), g ? S.active : [...new Set(S.owned.map(c => c.id))].map(id => Plan.onShow(S, id).uid), Object.keys(S.catalogue).length, EVENTS.map(e => S.events[e.id]?.best || 0).join(''), S.epilogue]) },
  s_walk(uid) {
    const S = this.S; if (!S.owned.length) return this.go('wings'), null; this.tab = 'hall'; this.parent = ['hall']; const kind = this.tur ? 'garage' : 'museum', sign = this.wkSign(); let at = uid == null ? null : +uid
    if (at != null && !this.tur) { const c = S.owned.find(c => c.uid === at); at = c ? Plan.onShow(S, c.id).uid : null } // of several copies only one is on show
    if (this.wk && this.wkIs === sign) { this.walkIn(at); return this.walkPage() }
    const spot = at == null && this.wkAt?.kind === kind ? this.wkAt : null; this.endWalk(); this.wkWait = sign; this.hall.rest = true; setTimeout(() => this.openWalk(kind, sign, at, spot), 40)
    const n = St.collected(S).length, R = kind === 'museum' ? Plan.rooms(S).open.length : 0
    return `<section class="load"><div><h1>${kind === 'museum' ? 'The Museum' : 'The Garage'}</h1><p style="margin-top:16px;font-size:18px">${kind === 'museum' ? `${Cap(many(R, 'room is', 'rooms are'))} open, with ${many(n, 'car', 'cars')} in ${R === 1 ? 'it' : 'them'}.` : `${Cap(many(S.owned.length, 'car', 'cars'))} in.`}</p></div><div><p class="tip">${kind === 'museum' ? 'Every marque gets a room of its own on the day its first car comes home.' : 'The car you drive waits at the front. The rest are in their bays, in the order you bought them.'}</p><div class="bar"><i></i></div></div></section>`
  },
  async openWalk(kind, sign, at, spot) {
    const off = () => this.scr !== 'walk' || this.wkWait !== sign; if (off()) return
    try {
      const w = await Walk.load(this.hall.stage, kind, this.S, { at, spot, keep: () => this.hall.view?.kit }, k => { const b = this.root.querySelector('.load .bar i'); if (b) b.style.width = k * 100 + '%' }); if (off()) { w.dispose(); return }
      this.wk = w; this.wkIs = sign; this.walkIn(null); this.html(this.walkPage()); this.focus()
    } catch (e) { console.error(e); if (off()) return; this.go('hall'); this.toast('The doors are stuck. Please try again.') }
  },
  async walkIn(at) {
    const w = this.wk; this.hall.rest = false; this.hall.walk = w; w.grade(); this.hooks.pace?.('walk'); w.dim = 0; this.wkCell = this.wkNear = undefined; this.wkGo = { x: w.me.x, z: w.me.z, n: 0 }; this.stepAt = w.me.step
    if (at != null) { const s = w.slots.find(s => s.uid === at); if (s) { w.put(await w.lookout(s)); w.house.settle(w.me) } }
  },
  // out through the door, but the building stays as it is for a while
  walkOut() { const w = this.hall.walk; this.hall.rest = false; if (!w) return; w.stand(); w.trip = null; w.fade = 1; Object.assign(w.inp, { f: 0, s: 0, t: 0, u: 0 }); this.wkAt = { kind: w.kind, x: w.me.x, z: w.me.z, yaw: w.me.yaw, pitch: w.me.pitch }; this.hall.walk = null; this.hall.grade(); this.hooks.pace?.('hall'); this.wkOff = performance.now() },
  endWalk() { if (this.hall.walk) this.walkOut(); this.wkWait = null; this.wk?.dispose(); this.wk = null; this.wkIs = null },
  walkPage() {
    return `<main class="stroll"><div class="ground"></div><div class="ring" hidden><i></i></div><header class="where"><h2></h2><p></p></header><div class="ways"><button class="btn" data-do="plan">${this.tur ? 'All cars' : 'Floor plan'}${this.keyTag('plan')}</button><button class="btn" data-do="leave">Leave${this.keyTag('back')}</button></div><p class="how"></p><div class="foot"></div></main>`
  },
  // the key that does it, for whatever is in your hands
  held() { return this.mob && input.device === 'keyboard' ? 'touch' : input.device },
  keyTag(k) { const d = this.held(); return d === 'touch' ? '' : `<kbd>${(d === 'controller' ? { ok: 'A', back: 'B', plan: 'Y', horn: 'X' } : { ok: 'Enter', back: 'Esc', plan: 'M', horn: 'H' })[k]}</kbd>` },
  // ---- once for every picture
  walkTick(dt) {
    const w = this.hall.walk; if (!w || !this.root.querySelector('.stroll')) { if (this.wk && !this.hall.walk && performance.now() - this.wkOff > 9e4) this.endWalk(); return }
    w.dim = Math.min(1, (w.dim ?? 1) + dt * 1.8); const I = w.inp, side = this.modal?.classList.contains('aside'), tall = innerHeight > innerWidth; w.want = side && !tall ? .17 : 0; w.low = side && tall ? .20 : 0
    if (this.modal) Object.assign(I, { f: 0, s: 0, t: 0, u: 0, run: false }); else { stroll(I); const k = this.thumbAt; if (k) { I.f = clamp(I.f - k.y, -1, 1); I.s = clamp(I.s + k.x, -1, 1); I.run ||= k.far } }
    const n = Math.floor((w.me.step - this.stepAt) / PACE); if (n > 0) { this.stepAt = w.me.step; if (w.mode === 'walk' && !w.trip?.hop) { const h = w.kind === 'garage'; A.hiss(.045, h ? 620 : 980, .055, 'lowpass'); A.hiss(.012, h ? 2400 : 3400, .022) } }
    const dev = this.held(); if (dev !== this.wkDev) { this.wkDev = dev; const at = this.root.querySelector('.ways'); if (at) at.innerHTML = `<button class="btn" data-do="plan">${this.tur ? 'All cars' : 'Floor plan'}${this.keyTag('plan')}</button><button class="btn" data-do="leave">${w.mode === 'sit' ? 'Get out' : 'Leave'}${this.keyTag('back')}</button>`; this.wkNear = undefined; this.wkCell = undefined }
    if (w.me.cell !== this.wkCell) { this.wkCell = w.me.cell; const [a, b] = this.roomOf(w.me.cell), q = this.root.querySelector('.where'); q.querySelector('h2').textContent = a; q.querySelector('p').textContent = b }
    const page = this.root.querySelector('.stroll'); if (page.classList.contains('seated') !== (w.mode === 'sit')) page.classList.toggle('seated')
    const at = w.mode === 'sit' ? 'sit' : w.near && !(w.trip && !side) ? w.near : null; if (at !== this.wkNear) { this.wkNear = at; this.root.querySelector('.foot').innerHTML = this.caption(at, w) }
    const g = this.wkGo; if (!this.wkTaught) { g.n = Math.max(g.n, Math.hypot(w.me.x - g.x, w.me.z - g.z)); const h = this.root.querySelector('.how'); if (g.n > 5) { this.wkTaught = true; h.textContent = '' } else if (h.dataset.d !== dev) { h.dataset.d = dev; h.innerHTML = { touch: 'Left thumb walks, right thumb looks. Tap a car to go to it.', controller: 'Left stick walks, right stick looks. <kbd>LB</kbd><kbd>RB</kbd> take you to the next car.' }[dev] || '<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> or the arrows walk. Drag to look round. <kbd>Q</kbd><kbd>E</kbd> take you to the next car.' } }
    const p = this.root.querySelector('.ring'), t = this.thumbAt; if (p.hidden !== !t) p.hidden = !t; if (t) { p.style.transform = `translate(${t.cx}px,${t.cy}px)`; p.firstChild.style.transform = `translate(${t.x * 34}px,${t.y * 34}px)` }
  },
  roomOf(c) {
    const w = this.hall.walk, P = w.P; if (w.kind === 'garage') return c === 'front' ? ['The garage', Cap(many(P.cars, 'car', 'cars'))] : [`Section ${+c.slice(1) + 1}`, `Bays ${+c.slice(1) * P.per + 1} to ${(+c.slice(1) + 1) * P.per}`]
    if (c === 'hall') return ['The entrance hall', `${Cap(many(P.opened, 'room', 'rooms'))} open`]; if (c[0] === 'a') return [c[1] === '-' ? 'The north arm' : 'The south arm', 'Rooms on both sides']; const R = P.rooms[+c.slice(1)]; return [R.name, BRANDS[R.brand].full]
  },
  caption(s, w) {
    if (!s) return ''; const chip = (t, sub, act, word = '') => `<button class="plac cap" data-do="${act}"><b>${esc(t)}</b><span>${esc(sub)}</span>${word}</button>`
    if (s === 'sit') return `<div class="acts seat"><button class="btn main" data-do="beep">Sound the horn${this.keyTag('ok')}</button><button class="btn" data-do="leave">Get out${this.keyTag('back')}</button></div>`
    if (s.note) return chip(s.title, 'Read the card', 'closer', this.keyTag('ok')); const e = edition(s.id); if (!s.id) return ''; return chip(e.name, s.uid != null ? `${BRANDS[e.brand].full}, ${e.year}` : this.S.catalogue[s.id] ? 'Moved on' : ABSENT[e.kind][0], 'closer', this.keyTag('ok'))
  },
  // ---- keys and buttons while walking. With a panel open the usual ones work
  walkNav(a) {
    const w = this.hall.walk; if (!w) { if (a === 'back') { A.ui.back(); this.go('hall') } return true } const sat = w.mode === 'sit'
    if (a === 'back') this.on_leave(); else if (a === 'ok') { if (sat) this.on_beep(); else if (w.near) { A.ui.ok(); this.on_closer() } } else if (a === 'plan' || a === 'alt') { A.ui.ok(); this.on_plan() } else if (a === 'horn') this.on_beep()
    else if ((a === 'prev' || a === 'next') && !sat) { const s = w.beside(a === 'next' ? 1 : -1); if (s) w.go(s) } return true
  },
  on_leave() { const w = this.hall.walk; if (w?.mode === 'sit') { A.ui.back(); w.stand(); w.me.pitch = -.08; this.wkDev = null; return } A.ui.back(); this.go('hall') },
  on_beep() { const w = this.hall.walk, s = w?.near; if (!s?.id || s.uid == null) return; const m = EDITIONS[s.id].model, home = edition(s.id).kind === 'legend'; A.horn(m, m === 'bonjour' ? home ? 'bonne nuit' : 'bonjour' : home ? 'merci' : 'pardon'); w.house.crowd?.hear(s) },
  // a panel beside the car, which moves over for it
  aside(h, cls = '') { this.dialog(h, { cls: 'label card ' + cls }); const v = this.modal; v.classList.add('aside'); v.addEventListener('pointerdown', e => { if (e.target === v) { this.close(); this.focus() } }) },
  on_closer() {
    const w = this.hall.walk, s = w?.near, S = this.S; if (!s) return; const me = w.me; w.travel([[me.x, me.z], [me.x, me.z]], { x: me.x, z: me.z, yaw: Math.atan2(-((s.pose?.cx ?? s.at[0]) - me.x), -((s.pose?.cz ?? s.at[1]) - me.z)), pitch: s.note ? -.30 : -.10 })
    if (s.note) return this.aside(`<h1>${esc(s.title)}</h1><p class="by">${esc(s.sub)}</p><p class="lead">${esc(s.text)}</p><div class="acts"><button class="btn main" data-first data-do="close">Walk on</button></div>`, 'note')
    const e = edition(s.id), B = BRANDS[e.brand]; if (s.uid == null) { const A_ = ABSENT[e.kind], was = S.catalogue[s.id]; return this.aside(`<h1>${esc(e.name)}</h1><p class="by">${B.full}, ${e.year}</p><p class="lead">${was ? 'It stood here, and then it was sold. The place has been kept.' : A_[1](B.short || B.name)}</p><div class="acts"><button class="btn main" data-first data-do="close">Walk on</button>${was ? `<button class="btn" data-do="go|story|${s.id}|walk">Its history</button>` : ''}${e.kind === 'legend' ? '<button class="btn" data-do="go|auction">Auction room</button>' : `<button class="btn" data-do="go|brand|${e.brand}">Visit ${esc(B.short || B.name)}</button>`}</div>`, 'note') }
    const c = S.owned.find(o => o.uid === s.uid), sp = this.hooks.spec(c), on = c.uid === S.active, km = Math.round(c.km).toLocaleString('en-US')
    this.aside(`<h1${e.name.length > 13 ? ' class="long"' : ''}>${esc(e.name)}</h1><p class="by">${B.full}, ${e.year}</p><p class="lead">${esc(e.story ? e.story[0].split('. ')[0] + '.' : e.m.feel)}</p><dl class="num"><dt>Rating</dt><dd><b>${St.cpOf(c)} CP</b></dd><dt>${e.m.power ? 'Power' : 'Thrust'}</dt><dd>${sp.power}</dd><dt>Weight</dt><dd>${sp.mass} kg</dd><dt>0 to 100</dt><dd>${sp.z100} s</dd><dt>Distance</dt><dd>${km} km${c.wins ? `, ${c.wins} ${c.wins === 1 ? 'win' : 'wins'}` : ''}</dd>${c.wear ? `<dt>Paint</dt><dd>${esc(coat(c))}</dd>` : ''}</dl>
      <div class="acts">${on ? '<button class="btn main" data-first data-do="go|days">Go racing</button>' : `<button class="btn main" data-first data-do="takeout|${c.uid}">Drive this one</button>`}<button class="btn" data-do="getin">Sit in it</button><button class="btn" data-do="go|story|${c.id}|walk">Its history</button><button class="btn" data-do="go|shop|${c.uid}|walk">Workshop</button>${paintable(c) ? `<button class="btn" data-do="go|paint|${c.uid}">Paint shop</button>` : ''}<button class="btn" data-do="beep">Horn</button>${s.copies > 1 ? `<button class="btn" data-do="swap|${c.uid}">Show another</button>` : ''}<button class="btn" data-do="close">Walk on</button></div>`)
  },
  on_takeout(u) { this.S.active = +u; this.save(); if (this.tur) { this.go('walk', u); return } this.wkIs = this.wkSign(); this.on_closer(); this.toast('Fuelled and by the door') },
  on_swap(u) { const S = this.S, id = S.owned.find(c => c.uid === +u).id, L = S.owned.filter(c => c.id === id), n = L[(L.findIndex(c => c.uid === +u) + 1) % L.length]; (S.show ||= {})[id] = n.uid; this.save(); this.go('walk', n.uid) },
  async on_getin() { const w = this.hall.walk, s = w.near; this.close(); w.trip = null; const ok = await w.sit(s); if (!ok || this.scr !== 'walk') return; this.wkDev = null },
  // ---- the floor plan: go straight to a room, or to a car
  on_plan() {
    const w = this.hall.walk; if (!w) return; if (w.mode === 'sit') w.stand(); const P = w.P, S = this.S; if (w.kind === 'garage') { const at = w.near?.uid ?? P.slots.find(s => s.uid != null).uid; this.dialog(`<h2>All cars</h2><div class="cars">${P.slots.filter(s => s.uid != null).map(s => { const c = S.owned.find(o => o.uid === s.uid); return `<button data-do="to|${s.uid}" ${s.uid === at ? 'data-first' : ''} class="${s.out ? 'on' : ''}">${this.pic(c)}<span>${esc(edition(c.id).name)}</span></button>` }).join('')}</div><div class="acts"><button class="btn" data-do="close">Walk on</button></div>`, { cls: 'letter plan' }); return }
    const I = P.info, z0 = -I.HZ - I.WALL - P.arms[1] * I.AP, z1 = I.HZ + I.WALL + P.arms[0] * I.AP, D = Math.max(...P.rooms.map(r => r.D)), x1 = I.AX + I.WALL + D, W = z1 - z0, H = 2 * x1, up = innerHeight > innerWidth, pc = v => (v * 100).toFixed(2) + '%' // held upright, the plan is turned a quarter
    const box = (a, b, c, d) => up ? `top:${pc((z1 - Math.max(c, d)) / W)};height:${pc(Math.abs(d - c) / W)};left:${pc((x1 - Math.max(a, b)) / H)};width:${pc(Math.abs(b - a) / H)}` : `left:${pc((z1 - Math.max(c, d)) / W)};width:${pc(Math.abs(d - c) / W)};top:${pc((Math.min(a, b) + x1) / H)};height:${pc(Math.abs(b - a) / H)}`
    const here = w.me.cell, rooms = P.rooms.map(r => { const B = BRANDS[r.brand], n = r.slots.filter(s => s.uid != null).length, st = box(r.x0, r.x0 + r.k * r.D, r.z0 - I.AP / 2 + .5, r.z0 + I.AP / 2 - .5); return `<button class="rm ${r.k > 0 && !up ? 'dn' : ''} ${r.open ? '' : 'shut'} ${here === r.cell ? 'at' : ''}" style="${st}${r.open ? `;background:${B.colour};color:${B.ink}` : ''}" ${here === r.cell ? 'data-first' : ''} ${r.open ? `data-do="room|${r.i}"` : `data-do="shut" aria-disabled="true" data-why="Opens with your first ${esc(B.short || B.name)}"`}><b>${esc(B.short || B.name)}</b><span>${r.open ? `${n} of ${r.slots.length}` : 'Not open yet'}</span></button>` }).join('')
    this.dialog(`<h2>Floor plan</h2><div class="floor" style="--r:${(up ? Math.max(.62, (innerWidth - 60) / (innerHeight - 250)) : Math.max(W / H, 2.05)).toFixed(3)}"><i style="${box(-I.AX, I.AX, z0, z1)}"></i><button class="rm hallr ${here === 'hall' ? 'at' : ''}" style="${box(-I.HX, I.HX, -I.HZ, I.HZ)}" ${/^r/.test(here) ? '' : 'data-first'} data-do="room|hall"><b>Entrance hall</b></button>${rooms}<u style="${up ? 'top' : 'left'}:${pc((z1 - w.me.z) / W)};${up ? 'left' : 'top'}:${pc((up ? x1 - w.me.x : w.me.x + x1) / H)}"></u></div><div class="acts"><button class="btn" data-do="close">Walk on</button></div>`, { cls: 'letter plan' })
  },
  on_to(u) { const w = this.hall.walk, s = w.slots.find(s => s.uid === +u); this.close(); this.focus(); w.go(s) },
  on_room(i) { const w = this.hall.walk; this.close(); this.focus(); if (i === 'hall') { const q = w.house.entrance(); w.travel(Plan.route(w.P, [w.me.x, w.me.z], [q.x, q.z]), q); return } const R = w.P.rooms[+i]; w.go(R.slots.find(s => s.uid != null) || R.slots[0]) },
  // ---- mouse and fingers. On a phone the left thumb walks and the right one looks; a tap goes to whatever it touches
  ground(e) {
    const g = e.target.closest?.('.ground'); if (!g || e.type === 'pointerdown' && e.button > 0) return; const w = this.hall.walk; if (!w) return; const F = this.wkF ||= new Map(), id = e.pointerId, f = F.get(id)
    if (e.type === 'pointerdown') { e.stopPropagation(); const stick = this.mob && e.pointerType !== 'mouse' && e.clientX < innerWidth * .42 && w.mode === 'walk' && !this.thumbAt; F.set(id, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), stick }); try { g.setPointerCapture(id) } catch { /* gone already */ } return }
    if (!f) return; const far = Math.hypot(e.clientX - f.x0, e.clientY - f.y0)
    if (e.type === 'pointermove') { if (far > 9) f.moved = true; if (f.stick) { if (f.moved) { const x = (e.clientX - f.x0) / 58, y = (e.clientY - f.y0) / 58, m = Math.max(1, Math.hypot(x, y)); this.thumbAt = { cx: f.x0, cy: f.y0, x: x / m, y: y / m, far: m > 1.5 } } } else if (f.moved) { const k = w.cam.fov / innerHeight * Math.PI / 180 * (this.mob ? 1.5 : 1.15); w.look((e.clientX - f.x) * k, (e.clientY - f.y) * k) } f.x = e.clientX; f.y = e.clientY; return }
    F.delete(id); if (f.stick) this.thumbAt = null; if (e.type !== 'pointerup' || f.moved || performance.now() - f.t > 500 || w.mode === 'sit') return
    const px = e.clientX / innerWidth, py = e.clientY / innerHeight, s = w.pick(px, py); if (s) { if (s === w.near && !w.trip) { A.ui.ok(); this.on_closer() } else w.go(s) } else { const p = w.spot(px, py); if (p) w.walkTo(p) }
  },
}
