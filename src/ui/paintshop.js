// The paint shop: Colour & Material. One page with the car taken apart into what can be ordered, and one desk for each part.
// What it costs and what is allowed is decided in game/paint.js; how it looks on the metal, in render/finish.js.
import * as St from '../game/state.js'
import * as P from '../game/paint.js'
import * as A from '../core/audio.js'
import { MODELS, edition, lookData } from '../data/cars.js'
import { BRANDS } from '../data/brands.js'
import { FINISHES, PARTS, SCHEMES, SLIDE, START, christen, family, finishesFor, partOf } from '../data/paint.js'
import { factory, loadKit, dropKit } from '../render/carkit.js'
import { LIGHTS } from '../render/lightroom.js'
import { Album, Photo } from '../render/photo.js'
import { lookOf } from '../render/look.js'
import { turn } from '../core/input.js'
const { cr } = St, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), clamp = (v, a, b) => Math.min(b, Math.max(a, v))

// ---- colour as a person mixes it: hue in degrees, saturation and brightness from 0 to 1
export const toHsv = hex => { const n = parseInt(hex.slice(1), 16), r = (n >> 16) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255, v = Math.max(r, g, b), d = v - Math.min(r, g, b), h = !d ? 0 : v === r ? ((g - b) / d + 6) % 6 : v === g ? (b - r) / d + 2 : (r - g) / d + 4; return { h: h * 60, s: v ? d / v : 0, v } }
export const toHex = ({ h, s, v }) => { const f = n => { const k = (n + h / 60) % 6; return Math.round(255 * (v - v * s * Math.max(0, Math.min(k, 4 - k, 1)))) }; return '#' + [f(5), f(3), f(1)].map(x => x.toString(16).padStart(2, '0')).join('') }
const CLASSES = [['solid', 'Solid colours'], ['flake', 'With flake'], ['deep', 'Coat upon coat'], ['stuff', 'Real materials']], DELIVERED = { gloss: 'Gloss', metal: 'Metallic', pearl: 'Pearl', satin: 'Satin', matte: 'Matte', candy: 'Candy', chrome: 'Chrome' }
// what is on the car but not on the list
const NOT = { lagom: 'The dog does not come in other colours.', poules: 'The hens were asked. They would rather stay as they are.', yon: 'The cabbages are sold as they come.', loyly: 'The bear and the birch logs are not ours to paint.' }
const disc = r => !r ? '' : `background:${r.f === 'shift' || r.f === 'pearl' ? `linear-gradient(115deg,${r.c} 30%,${r.c2 || r.c} 62%,${r.c3 || r.c2 || r.c} 92%)` : r.f === 'tartan' ? `repeating-linear-gradient(90deg,transparent 0 7px,${r.c2}99 7px 11px),repeating-linear-gradient(0deg,${r.c} 0 7px,${r.c2} 7px 11px)` : r.f === 'copper' || r.f === 'steel' ? `linear-gradient(140deg,${r.c} 42%,${r.d > .15 ? r.c2 : r.c} 70%,${r.d > .4 ? r.c3 : r.c} 100%)` : r.f === 'wood' ? `repeating-linear-gradient(94deg,${r.c} 0 6px,${r.c2} 6px 8px)` : r.c}`
const steps = { h: 3, s: .02, v: .02 }

export const PaintShop = {
  // the car on the stand, and what is being tried on it. A draft is kept until it is paid for or the car itself has changed
  ptOpen(uid) {
    const S = this.S, L = S.owned.filter(P.paintable), c = L.find(c => c.uid === uid) || L.find(c => c.uid === this.pt?.uid) || L.find(c => c.uid === (this.sel ?? S.active)) || L.find(c => c.uid === S.active) || L[0]; if (!c) return null
    const is = c.paint + P.sign(c), K = this.drafts ||= {}; if (K[c.uid]?.is !== is) K[c.uid] = { uid: c.uid, is, d: P.draftOf(c), free: {}, memo: {}, auto: {} }; this.pt = K[c.uid]; return c
  },
  get ptCar() { return this.S.owned.find(c => c.uid === this.pt?.uid) },
  ptLook() { const c = this.ptCar, d = this.pt.d; return this.ptOld ? [c.paint, c.wear] : [d.paint, P.wearOf(d)] },
  ptShow() { const c = this.ptCar, [paint, wear] = this.ptLook(); this.hall.show(c.id, paint, { wear, live: c.uid }) },
  ptLeave() { this.ptOld = false; this.hall.closer = 1; this.hall.part(null); this.hall.light(null) },
  // as the works made it: where every colour starts
  ptBorn(p) { const c = this.ptCar, m = edition(c.id).m.id || c.id; return factory(lookData(c.id, this.pt.d.paint), c.id, p.mats[0]) },
  ptRecipe(p) { return this.pt.d.parts[p.key] || null },

  s_paint(uid, key) {
    const S = this.S, c = this.ptOpen(+uid || undefined); if (!c) return this.ptNone(); this.sel = c.uid; const m = c.id, e = edition(m), part = key && partOf(m, key); this.args = part ? [c.uid, key] : [c.uid]; this.parent = part ? ['paint', c.uid] : null; this.ptKey = part ? key : null; if (part) this.ptLast = key; else if (!partOf(m, this.ptLast)) this.ptLast = 'body'
    this.hall.light(this.ptLight || null); this.hall.part(part ? part.key : null, part?.at); this.ptShow(); this.hall.want = part && !this.mob ? 0 : .14; this.hall.zoom = this.tur ? .92 : 1; this.hall.rise = part ? .075 : 0; if (!part) this.hall.closer = this.ptZoom || 1
    return part ? this.ptDesk(c, e, part) : this.ptList(c, e)
  },
  ptNone() {
    this.hall.light(null); this.hall.part(null); const c = St.active(this.S); if (!c) { this.go('wings'); return null } this.hall.show(c.id, c.paint, { wear: c.wear }); this.hall.want = .14; this.pt = null
    return this.frame('paint', `<div class="col"><article class="plac label"><h1>Colour &amp; Material</h1><p class="lead">This is a paint shop for cars as they leave the showroom. Works editions and Legends are finished already, by people who knew what they were doing, and nobody here will touch one.</p><p>You own nothing we could start on. Any new car will do.</p><div class="acts"><button class="btn main" data-first data-do="go|wings">${this.say2('To the marques', 'To the dealerships')}</button></div></article></div>`)
  },
  // ---- the whole car: every part that can be ordered
  ptList(c, e) {
    const S = this.S, d = this.pt.d, b = P.bill(c, d), C = e.m.colours, home = P.home(c), short = b.total - S.credits, L = S.owned.filter(P.paintable), live = C[d.paint]
    const row = p => { const r = d.parts[p.key], l = b.lines.find(l => l.key === p.key), f = p.at === 'glass' ? 'Tinted' : r && FINISHES[r.f].name; return `<button class="pt ${l ? 'new' : ''}" ${p.key === (this.ptLast || 'body') ? 'data-first' : ''} data-do="go|paint|${c.uid}|${p.key}"><i style="${disc(r || this.ptBorn(p))}"></i><b>${esc(p.name)}</b><span>${r ? `${r.n ? esc(r.n) + ', ' + f.toLowerCase() : f}` : 'As built'}</span><em class="num">${l ? (l.cost ? cr(l.cost) : 'Free') : r ? '' : `from ${cr(P.partPrice(c, p.key, 'gloss'))}`}</em></button>` }
    return this.frame('paint', `${this.ptTools(c, e)}<div class="col"><article class="plac label booth"><h1${e.name.length > 15 ? ' class="long"' : ''}>${esc(e.name)}</h1><p class="by">${esc(this.ptCoat(c, d))}</p>${S.mixes.length || S.owned.some(o => o.wear) ? '' : '<p class="lead">Everything here is mixed by hand, laid on by hand and charged for accordingly. The dealership\u2019s own colours came free with the car.</p>'}
      <h3 class="ph">Dealership colours</h3><p class="say">${esc(live.name)}. ${DELIVERED[live.finish || 'gloss']}${d.paint === home ? '. As delivered' : ''}${d.paint !== c.paint ? `. ${d.paint === home ? 'Free' : cr(b.lines[0].cost)}` : ''}</p><div class="sw">${C.map((q, i) => `<button aria-label="${esc(q.name)}" title="${esc(q.name)}" class="${i === d.paint ? 'on' : ''}" style="background:${q.paint}" data-do="ptscheme|${i}"></button>`).join('')}</div>
      ${SCHEMES.has(c.id) && live.livery ? `<div class="acts tight"><button class="opt ${d.plain ? '' : 'on'}" data-do="ptplain|0">Painted scheme</button><button class="opt ${d.plain ? 'on' : ''}" data-do="ptplain|1">Leave it off</button></div>` : ''}
      <h3 class="ph">Part by part</h3><div class="pts">${PARTS[c.id].map(row).join('')}</div><p class="say">${NOT[c.id] ? NOT[c.id] + ' ' : ''}Works editions and Legends are not repainted here.</p>
      <div class="acts till"><span class="num">${b.lines.length ? `<b>${b.total ? cr(b.total) : 'Free of charge'}</b>${b.lines.length === 1 ? 'One change' : `${St.Word(b.lines.length)} changes`}` : 'Pick a part to begin'}</span>${b.lines.length ? `<button class="btn" data-do="ptundo">Undo all</button><button class="btn main" data-do="ptask" ${short > 0 ? `aria-disabled="true" data-why="You are ${cr(short)} short"` : ''}>Paint it</button>` : ''}</div></article></div>
      ${L.length > 1 ? `<div class="strip">${L.map(o => `<button data-do="go|paint|${o.uid}" class="${o.uid === c.uid ? 'on' : ''}">${this.pic(o)}<span>${esc(edition(o.id).name)}</span></button>`).join('')}</div>` : ''}`)
  },
  ptCoat(c, d) { const q = { ...c, paint: d.paint, wear: P.wearOf(d) }, r = d.parts.body; return `${P.coat(q)}. ${r ? FINISHES[r.f].name : DELIVERED[edition(c.id).m.colours[d.paint].finish || 'gloss']}` },
  ptTools(c, e) {
    const L = this.ptLight || '', o = (k, n) => `<button class="opt ${k === L ? 'on' : ''}" data-do="ptlight|${k}">${n}</button>`, z = this.hall.closer || 1
    return `<div class="lamps"><div>${o('', this.say2('Hall', 'Studio'))}${Object.entries(LIGHTS).map(([k, T]) => o(k, T.name)).join('')}</div><div><button class="opt ${this.ptOld ? 'on' : ''}" aria-pressed="${!!this.ptOld}" data-do="ptold">Before</button><button class="opt" data-do="ptnear">${z > .62 ? 'Closer' : 'Further'}</button>${this.roofBtn(e, 'opt')}</div></div>`
  },
  // ---- the desk: one part, its finish, its colour
  ptDesk(c, e, p) {
    const glass = p.at === 'glass', r = this.ptRecipe(p), born = this.ptBorn(p), now = r || born, F = r && !glass ? FINISHES[r.f] : null, can = finishesFor(p.at); if (!['c', 'c2', 'c3'].includes(this.ptWell) || !(F?.wells?.length > +this.ptWell[1] - 2)) this.ptWell = 'c'
    const side = this.ptSide === 'colour' ? 'colour' : 'finish', flip = this.mob ? `<div class="acts tight flip">${[['finish', 'Finish'], ['colour', 'Colour']].map(([k, n]) => `<button class="opt ${side === k ? 'on' : ''}" data-do="ptside|${k}">${n}</button>`).join('')}</div>` : ''
    const chip = f => `<button class="opt ${r?.f === f ? 'on' : ''}" ${r?.f === f ? 'data-first' : ''} data-do="ptfin|${f}">${FINISHES[f].name}</button>`
    const left = glass ? `<div class="fin"><h3>Glass</h3><div><button class="opt ${r ? 'on' : ''}" ${r ? 'data-first' : ''} data-do="ptfin|tint">Tinted</button></div><em class="num">${cr(P.partPrice(c, p.key, 'gloss'))}</em></div>` : CLASSES.map(([k, n]) => { const L = can.filter(f => FINISHES[f].cls === k); return L.length ? `<div class="fin"><h3>${n}</h3><em class="num">${cr(P.partPrice(c, p.key, L[0]))}</em><div>${L.map(chip).join('')}</div></div>` : '' }).join('')
    const wells = ['Colour', ...(F?.wells || [])], W = ['c', 'c2', 'c3'], sl = F ? F.sliders : glass && r ? [['d', 'Depth']] : []
    const right = r ? `${wells.length > 1 ? `<div class="wells">${wells.map((n, i) => `<button class="${this.ptWell === W[i] ? 'on' : ''}" data-do="ptwell|${W[i]}"><i data-well="${W[i]}" style="background:${r[W[i]]}"></i>${n}</button>`).join('')}</div>` : ''}
      ${this.ptSlider('h', 'Hue')}${this.ptSlider('s', 'Saturation')}${this.ptSlider('v', 'Brightness')}${sl.length ? `<hr>${sl.map(([k, n]) => this.ptSlider('q' + k, n)).join('')}` : ''}<hr>
      <label for="ptname">Name</label><div class="ask"><input id="ptname" type="text" maxlength="${P.NAME}" autocomplete="off" autocorrect="off" spellcheck="false" placeholder="${glass ? 'Optional' : 'Name it yourself'}" value="${esc(r.n || '')}"><button class="btn" data-do="ptname">Suggest</button></div>
      <label for="pthex">Mixing code</label><div class="ask"><input id="pthex" type="text" maxlength="7" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" value="${r[this.ptWell]}"><button class="btn" data-do="pthex">Use it</button></div>` : `<p class="lead">This is how it left the works. Choose a finish and it goes on the car straight away. Nothing is paid until you say so.</p>`
    const till = `<div class="acts till"><span class="num" data-bill>${this.ptBill(c, p)}</span><button class="btn main" data-do="go|paint|${c.uid}">Done</button></div>` // on a phone only one side of the desk is out, so both have it
    return this.frame('paint', `${this.ptTools(c, e)}<div class="duo" data-side="${side}"><article class="plac label booth"><h2>${esc(p.name)}</h2><p class="by">${esc(e.name)}</p>${flip}<div class="fin"><div><button class="opt ${r ? '' : 'on'}" ${r ? '' : 'data-first'} data-do="ptfin|">As built</button></div><em class="num">Free</em></div>${left}<p class="say">${glass ? 'You can see out of it. How well is up to you.' : F ? F.note : ''}</p>${till}</article>
      <article class="plac label desk">${flip}${right}${this.mob ? till : ''}</article></div>${this.ptShelf(c, p)}`)
  },
  ptBill(c, p) { const b = P.bill(c, this.pt.d), l = b.lines.find(l => l.key === p.key); return `<b>${l ? (l.cost ? cr(l.cost) : 'Free') : 'No change'}</b>${b.total ? `${cr(b.total)} in all` : 'Nothing to pay'}` },
  ptSlider(k, name) { const [v, t] = this.ptVal(k); return `<button class="sl" role="slider" data-sl="${k}" aria-label="${name}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(v * 100)}" aria-valuetext="${t}"><b>${name}</b><i style="--v:${v};${this.ptTrack(k)}"><u></u></i><em class="num">${t}</em></button>` },
  ptHsv() { const r = this.ptRecipe(partOf(this.ptCar.id, this.ptKey)), hex = r[this.ptWell] || r.c; if (!this.hsv || toHex(this.hsv) !== hex) { const q = toHsv(hex); if (this.hsv && !q.s) q.h = this.hsv.h; if (this.hsv && !q.v) q.s = this.hsv.s; this.hsv = q } return this.hsv },
  ptVal(k) { if (k[0] === 'q') { const r = this.ptRecipe(partOf(this.ptCar.id, this.ptKey)), v = r[k[1]] ?? SLIDE[k[1]]; return [v, Math.round(v * 100) + '%'] } const q = this.ptHsv(); return k === 'h' ? [q.h / 360, Math.round(q.h) % 360 + '\u00b0'] : [q[k], Math.round(q[k] * 100) + '%'] },
  ptTrack(k) { if (k[0] === 'q') return ''; const q = this.ptHsv(); return k === 'h' ? '--t:linear-gradient(90deg,#f00,#ff0 16.7%,#0f0 33.3%,#0ff 50%,#00f 66.7%,#f0f 83.3%,#f00)' : k === 's' ? `--t:linear-gradient(90deg,${toHex({ ...q, s: 0 })},${toHex({ ...q, s: 1 })})` : `--t:linear-gradient(90deg,#000,${toHex({ ...q, v: 1 })})` },
  ptSet(k, v) {
    const p = partOf(this.ptCar.id, this.ptKey), r = this.ptRecipe(p); if (!r) return; if (k[0] === 'q') r[k[1]] = Math.round(clamp(v, 0, 1) * 100) / 100; else { const q = { ...this.ptHsv() }; q[k] = k === 'h' ? clamp(v, 0, 1) * 359.9 : clamp(v, 0, 1); this.hsv = q; r[this.ptWell] = toHex(q); if (this.ptWell === 'c') this.pt.free[p.key] = r.c }
    if (r.n && r.n === this.pt.auto[p.key]) { delete r.n; delete this.pt.auto[p.key] } this.ptOld = false; this.ptDirty = true
  },
  ptStep(el, dir) { const k = el.dataset.sl, now = performance.now(), fast = now - (this.slT || 0) < 160 && this.slD === dir; this.slN = fast ? Math.min(5, (this.slN || 1) + .25) : 1; this.slT = now; this.slD = dir; const [v] = this.ptVal(k), st = k === 'h' ? steps.h / 360 : .01; let n = v + dir * st * Math.max(1, Math.floor(this.slN)); if (k === 'h') n = (n + 1) % 1; this.ptSet(k, n) },
  // the page answers in place while a slider moves: rebuilding it would drop the slider you are holding
  ptSync() {
    this.ptShow(); if (!this.ptKey) return; const c = this.ptCar, p = partOf(c.id, this.ptKey), r = this.ptRecipe(p); if (!r) return
    for (const e of this.root.querySelectorAll('.sl')) { const k = e.dataset.sl, [v, t] = this.ptVal(k); e.setAttribute('aria-valuenow', Math.round(v * 100)); e.setAttribute('aria-valuetext', t); const i = e.querySelector('i'); i.style.cssText = `--v:${v};${this.ptTrack(k)}`; e.querySelector('em').textContent = t }
    for (const e of this.root.querySelectorAll('[data-well]')) e.style.background = r[e.dataset.well]; const hx = this.root.querySelector('#pthex'), nm = this.root.querySelector('#ptname'), bl = this.root.querySelectorAll('[data-bill]'), old = this.root.querySelector('[data-do="ptold"]'); if (hx && document.activeElement !== hx) hx.value = r[this.ptWell]; if (nm && document.activeElement !== nm) nm.value = r.n || ''; for (const e of bl) e.innerHTML = this.ptBill(c, p); if (old) { old.setAttribute('aria-pressed', !!this.ptOld); old.classList.toggle('on', !!this.ptOld) }
  },
  // colours within reach: what is on the car already, your own mixes, and every dealership colour you have ever owned
  ptShelf(c, p) {
    const S = this.S, seen = new Set(), on = [], add = r => { const k = JSON.stringify({ ...r, n: 0 }); if (r?.f && !seen.has(k)) { seen.add(k); on.push(r) } }; for (const q of PARTS[c.id]) if (q.key !== p.key && this.pt.d.parts[q.key]) add(this.pt.d.parts[q.key]); const deal = P.swatches(S), own = S.mixes.filter(m => !seen.has(JSON.stringify({ ...m, n: 0 })))
    this.shelf = [...on, ...own, ...deal.map(s => s.r)]; const names = [...on.map(r => r.n || FINISHES[r.f].name), ...own.map(r => r.n), ...deal.map(s => `${s.name}, from the ${s.car}`)]; let i = 0; const set = (n, L) => L.length ? `<section><h3>${n}</h3><div>${L.map(r => { const k = i++; return `<button title="${esc(names[k])}" aria-label="${esc(names[k])}" style="${disc(r.r || r)}" data-do="ptuse|${k}"></button>` }).join('')}</div></section>` : ''
    return `<div class="shelf"><p data-cap>${deal.length} of ${P.ALL} dealership colours collected</p><div>${set('On this car', on)}${set('Your mixes', own)}${set('Dealership', deal)}</div></div>`
  },

  // ---- what the buttons do
  ptHold(r, p) { const d = this.pt.d; if (r) { d.parts[p.key] = r; if (p.key === 'body') d.paint = this.ptCar.paint } else delete d.parts[p.key]; this.ptOld = false; this.hsv = null },
  on_ptfin(f) {
    const p = partOf(this.ptCar.id, this.ptKey), r = this.ptRecipe(p), T = this.pt, M = T.memo[p.key] ||= {}, born = this.ptBorn(p); if (r) M[r.f || 'tint'] = r; if (!f) this.ptHold(null, p)
    else if (f === 'tint') this.ptHold(r || M.tint || { c: '#2c3a3c', d: .5 }, p)
    else if (r?.f !== f) { const s = START[f], c = s.c || T.free[p.key] || r && !START[r.f].c && r.c || born.c, was = M[f]; if (was && !s.c) was.c = c; const n = was || P.recipe(p.at, { ...s, f, c, ...(f === 'pearl' && born.c2 ? { c2: born.c2 } : {}) }); delete n.n; this.ptHold(n, p) }
    this.ptWell = 'c'; this.redraw(`[data-do="ptfin|${f}"]`)
  },
  // on a phone the desk has one side showing at a time
  on_ptside(k) { this.ptSide = k; this.redraw(`[data-do="ptside|${k}"]`)
  },
  on_ptwell(k) { this.ptWell = k; this.hsv = null; this.redraw(`[data-do="ptwell|${k}"]`) },
  on_ptuse(i) {
    const p = partOf(this.ptCar.id, this.ptKey), s = this.shelf[+i], r = this.ptRecipe(p); if (p.at !== 'glass' && finishesFor(p.at).includes(s.f) && this.ptWell === 'c') { const n = P.recipe(p.at, s); this.ptHold(n, p); this.pt.auto[p.key] = n.n; if (!START[n.f].c) this.pt.free[p.key] = n.c }
    else { const q = r || (p.at === 'glass' ? { c: s.c, d: .5 } : P.recipe(p.at, { ...START[finishesFor(p.at)[0]], f: finishesFor(p.at)[0], c: s.c })); q[r ? this.ptWell : 'c'] = s.c; if (s.n && this.ptWell === 'c') { q.n = s.n; this.pt.auto[p.key] = s.n } this.ptHold(q, p) }
    this.redraw(`[data-do="ptuse|${i}"]`); const cap = this.root.querySelector('[data-cap]'); if (cap) cap.textContent = this.root.querySelector(`[data-do="ptuse|${i}"]`)?.title || ''
  },
  ptChristen(r) { const q = toHsv(r.c); let n; do n = christen(family(q.h, q.s, q.v), Math.random); while (n === r.n); return n },
  on_ptname() { const p = partOf(this.ptCar.id, this.ptKey), r = this.ptRecipe(p); r.n = this.ptChristen(r); delete this.pt.auto[p.key]; this.root.querySelector('#ptname').value = r.n; this.ptDirty = true },
  on_pthex() { const i = this.root.querySelector('#pthex'), v = i.value.trim().replace(/^#?/, '#'), q = /^#[0-9a-f]{3}$/i.test(v) ? '#' + [...v.slice(1)].map(x => x + x).join('') : v; if (!/^#[0-9a-f]{6}$/i.test(q)) { A.ui.no(); this.toast('A code has six characters, 0 to 9 and A to F'); i.focus(); i.select(); return } const p = partOf(this.ptCar.id, this.ptKey), r = this.ptRecipe(p); r[this.ptWell] = q.toLowerCase(); if (this.ptWell === 'c') this.pt.free[p.key] = r.c; this.hsv = null; i.blur(); this.ptDirty = true },
  ptTyped(el) { // a name is taken as it is typed
    if (el.id !== 'ptname' || !this.ptKey) return; const p = partOf(this.ptCar.id, this.ptKey), r = this.ptRecipe(p), n = P.tidy(el.value); if (!r) return; if (n) r.n = n; else delete r.n; delete this.pt.auto[p.key]
  },
  on_ptscheme(i) { const d = this.pt.d; d.paint = +i; delete d.parts.body; this.ptOld = false; this.redraw(`[data-do="ptscheme|${i}"]`) },
  on_ptplain(v) { this.pt.d.plain = v === '1'; this.redraw(`[data-do="ptplain|${v}"]`) },
  on_ptundo() { this.pt.d = P.draftOf(this.ptCar); this.ptOld = false; this.redraw('.pts button') },
  on_ptlight(k) { this.ptLight = k; this.redraw(`[data-do="ptlight|${k}"]`) },
  on_ptold() { this.ptOld = !this.ptOld; this.redraw('[data-do="ptold"]') },
  on_ptnear() { const h = this.hall; h.closer = (h.closer || 1) > .85 ? .75 : h.closer > .62 ? .55 : 1; if (!this.ptKey) this.ptZoom = h.closer; this.redraw('[data-do="ptnear"]') },
  on_ptask() {
    const c = this.ptCar, d = this.pt.d, b = P.bill(c, d), r = d.parts.body, named = b.lines.some(l => l.key === 'body') && r && !r.n
    this.dialog(`<h2>${b.total ? `Paint the ${esc(edition(c.id).name.replace(/^the /i, ''))}?` : 'Change it back?'}</h2><div class="bill num">${b.lines.map(l => { const q = d.parts[l.key]; return `<div class="sum"><span>${esc(l.name)}<small>${esc(l.note || (q ? [q.n, q.f ? FINISHES[q.f].name : 'Tinted'].filter(Boolean).join(', ') : l.key === 'scheme' ? 'Dealership colour' : ''))}</small></span><b>${l.cost ? cr(l.cost) : 'Free'}</b></div>` }).join('')}<div class="sum tot"><span>To pay</span><span>${b.total ? cr(b.total) : 'Nothing'}</span></div></div>
      ${named ? `<label for="ptcall">And what is the colour called?</label><div class="ask"><input id="ptcall" type="text" maxlength="${P.NAME}" autocomplete="off" spellcheck="false" value="${esc(this.ptChristen(r))}"><button class="btn" data-do="ptcall">Another</button></div>` : ''}<p>${b.total ? 'You have ' + cr(this.S.credits) + '. Paint adds nothing to what the car is worth, however good it looks.' : 'As it was, at no charge.'}</p><div class="acts"><button class="btn" data-do="close">Not yet</button><button class="btn main" data-first data-do="ptpay">${b.total ? 'Pay ' + cr(b.total) : 'Go ahead'}</button></div>`, { cls: 'dlg pay' }); this.modal.firstElementChild.scrollTop = 0
  },
  on_ptcall() { this.modal.querySelector('#ptcall').value = this.ptChristen(this.pt.d.parts.body) },
  on_ptpay() {
    const c = this.ptCar, i = this.modal?.querySelector('#ptcall'), n = i && P.tidy(i.value); if (n) this.pt.d.parts.body.n = n; const b = P.confirm(this.S, c.uid, this.pt.d); if (!b) { A.ui.no(); this.close(); this.toast('Not enough in the account'); return } this.save(); if (b.total) A.ui.cash(); A.ui.stamp(); delete this.drafts[c.uid]; this.close()
    this.ptPhoto(c, this.hall.view?.kit); this.go('paint', c.uid); this.toast(b.total ? `Dry, polished and paid for. ${P.coat(c) === 'A colour of your own' ? '' : `It is ${P.coat(c)} now`}`.trim() : 'Done, at no charge')
  },

  // ---- pictures of painted cars, for everywhere the catalogue shows one
  pic(c, more = '') { const s = P.sign(c), url = s && (this.album ||= new Album()).get(c.uid, s); if (s && !url && !this.shoot?.has(c.uid)) (this.shoot ||= new Map()).set(c.uid, 0); return `<img alt="" data-car="${c.uid}" src="${url || this.thumb(c.id, c.paint)}"${more}>` },
  ptPhoto(c, kit) {
    const s = P.sign(c); if (!s) return; if (kit?.id !== edition(c.id).model) { (this.shoot ||= new Map()).set(c.uid, 0); return } // not here yet: later, then
    try { const url = (this.photo ||= new Photo(this.hall.stage)).take(kit, lookOf(c.id, c.paint, kit.meta, c.wear)); (this.album ||= new Album()).put(c.uid, s, url, new Set(this.S.owned.map(o => o.uid))); this.shoot?.delete(c.uid); for (const i of document.querySelectorAll(`img[data-car="${c.uid}"]`)) i.src = url } catch (e) { console.error(e); this.shoot?.set(c.uid, 9) }
  },
  async ptDevelop() { // one at a time, when nothing else is going on: after a save has moved to another browser, the pictures are taken again
    if (this.dark || !this.shoot?.size) return; const e = [...this.shoot].find(([, n]) => n < 2); if (!e) return; const c = this.S.owned.find(c => c.uid === e[0]); if (!c || !P.sign(c)) { this.shoot.delete(e[0]); return } this.shoot.set(e[0], e[1] + 1); this.dark = true
    try { const kit = await loadKit(edition(c.id).model); if (!this.hidden && !this.hall.walk) this.ptPhoto(c, kit); if (!this.wk && !this.hidden && this.hall.view?.kit !== kit && this.hall.key?.split(':')[0] !== c.id) dropKit(kit) } catch (e) { console.error(e) } finally { this.dark = false }
  },
  // ---- once for every picture: hands on the sticks, and whatever has changed since the last one
  ptTick(dt) {
    if (this.scr !== 'paint') { if (this.shoot?.size && !this.hall.walk && !this.hall.rest && !this.hall.mapOn && (this.devT = (this.devT || 0) + dt) > .5) { this.devT = 0; this.ptDevelop() } return }
    if (this.ptDirty) { this.ptDirty = false; this.ptSync() } const t = turn(); if (t.x || t.y) this.hall.look(t.x * dt * 1.9, t.y * dt * .7)
  },
  ptWheel(e) { if (this.scr !== 'paint' || this.modal || e.target.closest?.('.label,.strip,.shelf,.sheet')) return; const h = this.hall; h.closer = clamp((h.closer || 1) * Math.exp(e.deltaY * .0011), .45, 1.3); if (!this.ptKey) this.ptZoom = h.closer; const b = this.root.querySelector('[data-do="ptnear"]'); if (b) b.textContent = h.closer > .62 ? 'Closer' : 'Further' },
  // a slider under a finger or a mouse
  ptDrag(e) {
    if (e.type === 'pointerdown') { const b = e.target.closest?.('.sl'); if (!b || e.button > 0) return; this.slide = b.querySelector('i'); b.focus({ preventScroll: true }); try { b.setPointerCapture(e.pointerId) } catch { } } if (!this.slide) return; if (e.type === 'pointerup' || e.type === 'pointercancel') { this.slide = null; A.ui.move(); return }
    const q = this.slide.getBoundingClientRect(); this.ptSet(this.slide.parentNode.dataset.sl, (e.clientX - q.left) / q.width)
  },
}
