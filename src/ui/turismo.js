// The Turismo style: another front on the same game. Same save, same cars, same actions; only the look and the home screen differ.
import * as St from '../game/state.js'
import { IDS, LEGENDS, edition } from '../data/cars.js'
import { BRANDS } from '../data/brands.js'
import { EVENTS, TRACKS } from '../data/events.js'
import { ALL, coat, paintable, swatches } from '../game/paint.js'
const { cr } = St, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), bn = b => BRANDS[b].short || BRANDS[b].name, many = (n, one, more) => `${n} ${n === 1 ? one : more}`
export const NAV_T = [['home', 'Home'], ['days', 'Races'], ['hall', 'Garage'], ['paint', 'Paint shop'], ['wings', 'Dealerships'], ['lot', 'Used cars'], ['auction', 'Auction'], ['book', 'Collection'], ['settings', 'Settings']]
// a very wide, low window would show the car cut off by the tiles, so stand further back
const long = n => Math.max(...n.split(' ').map(w => w.length)) > 11 || n.length > 11 ? ' class="long"' : ''
const wide = () => Math.max(1, innerWidth / innerHeight / 1.85)
const stripes = () => `<em class="stripes">${Object.values(BRANDS).map(B => `<u style="background:${B.colour}"></u>`).join('')}</em>`
// the dealership colours collected so far, as drops on the lid
const tins = S => { const L = swatches(S).slice(-12); return `<em class="tins">${Array.from({ length: 12 }, (_, i) => `<u${L[i] ? ` style="background:${L[i].r.c}"` : ''}></u>`).join('')}</em>` }

export const Turismo = {
  // what is going on today, in one line for each place
  today() {
    const S = this.S, c = St.active(S), ev = this.nextEvent(c), used = S.used.filter(Boolean), last = used.filter(u => u.until <= S.day).length, a = S.auction, n = St.collected(S).length, open = St.auctionOpen(S)
    const cheap = [...used].sort((p, q) => p.price - q.price)[0]
    return { c, ev, used, a, n, open, races: ev.name, garage: many(S.owned.length, 'car', 'cars'), dealers: `${Object.keys(BRANDS).length} marques`, lot: used.length ? `${many(used.length, 'car', 'cars')} from ${cr(cheap.price)}` : 'New cars tomorrow', last,
      auction: !a ? `All ${St.word(LEGENDS.length)} are home` : open ? `Closes ${a.closes === S.day ? 'tonight' : `in ${many(a.closes - S.day, 'day', 'days')}`}` : `Opens in ${many(a.opens - S.day, 'race day', 'race days')}`, book: `${n} of ${IDS.length} cars` }
  },
  facts(c) { const e = edition(c.id), sp = this.hooks.spec(c); return `<ul class="facts num"><li><b>${St.cpOf(c)}</b> CP</li><li><b>${sp.power.split(' ')[0]}</b> ${sp.power.split(' ')[1]}</li><li><b>${sp.mass}</b> kg</li><li><b>${sp.z100}</b> s to 100</li></ul>` },
  bar(tab) { const S = this.S; this.tab = tab; return `<header class="top"><button class="mark" data-do="go|home" tabindex="-1">Cam Turismo</button><nav>${NAV_T.map(([k, t]) => `<button data-do="go|${k}" class="${k === tab ? 'on' : ''}">${t}</button>`).join('')}</nav><span class="day">Day ${S.day}</span><span class="cr num">${cr(S.credits)}</span></header>` },
  s_home() { const S = this.S; this.tab = 'home'; if (!this.tur) return this.go('hall'), null; if (!St.active(S)) return this.go('wings'), null; this.parent = null; return S.settings.home === 'map' ? this.t_map() : this.t_home() },
  // home, first version: your car in the studio, everything else along the bottom
  t_home() {
    const S = this.S, d = this.today(), c = d.c, e = edition(c.id); this.hall.show(c.id, c.paint, { wear: c.wear }); this.hall.want = .145; this.hall.zoom = .79 * wide(); this.hall.rise = .10
    const at = this.homeAt || 'days', tile = (go, cls, pic, name, line) => `<button class="tile ${cls}" ${go === 'go|' + at ? 'data-first' : ''} data-do="${go}"><i>${pic}</i><b>${name}</b><span>${line}</span></button>`
    const dots = Object.keys(BRANDS).flatMap(b => IDS.filter(i => edition(i).brand === b)).map(i => `<u class="${S.catalogue[i] ? 'got' : ''}" style="--c:${BRANDS[edition(i).brand].colour}"></u>`).join(''), other = [...S.owned].filter(o => o.uid !== c.uid).sort((p, q) => St.cpOf(q) - St.cpOf(p)).slice(0, 2), u = d.used[0]
    return `<main class="home"><section class="now"><p>${BRANDS[e.brand].full}, ${e.year}</p><h1${long(e.name)}>${esc(e.name)}</h1>${this.facts(c)}</section><div class="tiles">
      ${tile('go|days', 'race', `<img class="art" alt="" src="${this.M.posters[d.ev.id] || this.M.posters[d.ev.track + ':' + d.ev.weather]}">`, 'Races', `Next: ${esc(d.ev.name)}, ${TRACKS[d.ev.track].name}`)}
      ${tile('go|hall', 'pair', other.map(o => this.pic(o)).join('') || this.pic(c), 'Garage', d.garage)}
      ${tile('go|paint', '', tins(S), 'Paint shop', `${Object.keys(S.swatches).length} of ${ALL} colours`)}
      ${tile('go|wings', 'bars', stripes(), 'Dealerships', d.dealers)}
      ${tile('go|lot', '', u ? this.img(u.id, u.paint) : '', 'Used cars', d.lot)}
      ${tile('go|auction', 'lotn', d.a ? this.img(d.a.id, 0) : '', 'Auction', d.auction)}
      ${tile('go|book', 'dots', dots, 'Collection', d.book)}
    </div></main><header class="top"><button class="mark" data-do="go|home" tabindex="-1">Cam Turismo</button><button class="gear" data-do="go|settings">Settings</button><span class="day">Day ${S.day}</span><span class="cr num">${cr(S.credits)}</span></header>`
  },
  // home, second version: the map
  t_map() {
    const S = this.S, d = this.today(), c = d.c, e = edition(c.id), at = this.mapAt ||= d.ev.track, races = t => EVENTS.filter(v => v.track === t && St.tierOpen(S, v.tier)), won = t => races(t).filter(v => S.events[v.id]?.best === 1).length
    this.places = { ...Object.fromEntries(Object.keys(TRACKS).map(t => [t, { name: TRACKS[t].name, go: 'days|' + (races(t).find(v => !(S.events[v.id]?.best <= 3)) || races(t)[0] || EVENTS.find(v => v.track === t)).id, line: `${many(races(t).length, 'race', 'races')} open${won(t) ? `, ${won(t)} won` : ''}`, pic: `<img class="art" alt="" src="${this.M.posters[t + ':' + (races(t)[0] || EVENTS.find(v => v.track === t)).weather]}">`, text: `${TRACKS[t].where}, ${TRACKS[t].km} km. ${TRACKS[t].blurb}` }])),
      garage: { name: 'Garage', go: 'hall', line: d.garage, pic: this.pic(c), text: 'Choose a car, tune it, read its history.' }, paint: { name: 'Paint shop', go: 'paint', line: `${Object.keys(S.swatches).length} of ${ALL} colours`, pic: tins(S), text: 'Any colour, on any part, at a price that makes you think about it.' }, dealers: { name: 'Dealerships', go: 'wings', line: d.dealers, pic: stripes(), text: 'Every marque has its own pavilion, lit in its own colour.' }, lot: { name: 'Used cars', go: 'lot', line: d.lot, pic: d.used[0] ? this.img(d.used[0].id, d.used[0].paint) : '', text: d.last ? `${many(d.last, 'car leaves', 'cars leave')} tonight.` : 'Everything has a past, and the past is on the ticket.' }, auction: { name: 'Auction', go: 'auction', line: d.auction, pic: d.a ? this.img(d.a.id, 0) : '', text: d.a ? `${edition(d.a.id).name}. Estimate ${cr(d.a.estimate)}.` : 'Nothing left to sell you.' }, book: { name: 'Collection', go: 'book', line: d.book, pic: '', text: 'One floor of the tower for every dozen cars.' } }
    this.hall.map(true, () => this.pins(), () => { this.hall.world?.look(this.mapAt); this.pins() }, () => { S.settings.home = 'garage'; this.go('home'); this.toast('The map would not open') }); this.hall.world?.look(at)
    return `<main class="atlas">${Object.entries(this.places).map(([k, p]) => `<button class="pin ${TRACKS[k] ? 'ring' : ''}" data-pin="${k}" ${k === at ? 'data-first' : ''} data-do="go|${p.go}"><b>${p.name}</b><span>${p.line}</span></button><s data-stem="${k}"></s>`).join('')}<aside class="mine">${this.pic(c)}<div><b>${esc(e.name)}</b><span class="num">${St.cpOf(c)} CP. ${this.hooks.spec(c).power}</span></div></aside><section class="what"></section></main><header class="top"><button class="mark" data-do="go|home" tabindex="-1">Cam Turismo</button><button class="gear" data-do="go|settings">Settings</button><span class="day">Day ${S.day}</span><span class="cr num">${cr(S.credits)}</span></header>`
  },
  // labels ride on the model, so they are placed again on every frame
  pins() {
    const w = this.hall.world; if (this.scr !== 'home' || !w) return; const f = document.activeElement?.dataset?.pin; if (f && f !== this.mapAt) { this.mapAt = f; w.look(f) } this.root.querySelector('.atlas')?.classList.add('on')
    for (const b of this.root.querySelectorAll('[data-pin]')) { const k = b.dataset.pin, [[x0, y0], [x1, y1]] = w.spot(k), s = this.root.querySelector(`[data-stem="${k}"]`); b.style.transform = `translate(${x1.toFixed(1)}px,${y1.toFixed(1)}px) translate(-50%,-100%)`; b.classList.toggle('at', k === this.mapAt); s.style.transform = `translate(${x1.toFixed(1)}px,${y1.toFixed(1)}px)`; s.style.height = Math.max(0, y0 - y1).toFixed(1) + 'px'; s.classList.toggle('at', k === this.mapAt) }
    const p = this.places[this.mapAt], q = this.root.querySelector('.what'); if (q && q.dataset.k !== this.mapAt) { q.dataset.k = this.mapAt; q.innerHTML = `${p.pic ? `<i>${p.pic}</i>` : ''}<div><b>${p.name}</b><p>${esc(p.text)}</p></div>` }
  },
  // garage: the car, what it is on the right, the rest of them along the bottom
  t_hall() {
    const S = this.S, c = S.owned.find(c => c.uid === this.sel) || St.active(S); if (!c) return this.go('wings'), null; this.sel = c.uid; const e = edition(c.id), sp = this.hooks.spec(c), on = c.uid === S.active, km = Math.round(c.km).toLocaleString('en-US') + ' km'; this.hall.show(c.id, c.paint, { wear: c.wear }); this.hall.want = .055; this.hall.zoom = .90 * wide(); this.hall.rise = .10; const t = c.up, U = n => ['Standard', 'Stage 1', 'Stage 2', 'Stage 3'][n]
    return `<main class="gar"><section class="now"><p>${BRANDS[e.brand].full}, ${e.year}</p><h1${long(e.name)}>${esc(e.name)}</h1><p class="say">${esc(e.story ? e.story[0].split('. ')[0] + '.' : e.m.feel)}</p><div class="acts">${on ? '<button class="btn main" data-first data-do="go|days">Go racing</button>' : `<button class="btn main" data-first data-do="drive|${c.uid}">Drive this one</button>`}<button class="btn" data-do="go|shop|${c.uid}">Workshop</button>${paintable(c) ? `<button class="btn" data-do="go|paint|${c.uid}">Paint shop</button>` : ''}<button class="btn" data-do="go|story|${c.id}">Its history</button>${this.roofBtn(e)}</div></section>
      <aside class="spec"><p class="cp num"><b>${St.cpOf(c)}</b> CP</p><dl class="num"><dt>${e.m.power ? 'Power' : 'Thrust'}</dt><dd>${sp.power}</dd><dt>Weight</dt><dd>${sp.mass} kg</dd><dt>0 to 100</dt><dd>${sp.z100} s</dd><dt>Drive</dt><dd>${esc(e.m.drive)}</dd><dt>Engine</dt><dd>${U(t.power)}</dd><dt>Tyres</dt><dd>${U(t.tyres)}</dd><dt>Weight saving</dt><dd>${U(t.weight)}</dd><dt>Distance</dt><dd>${km}</dd><dt>Wins</dt><dd>${c.wins || 0}</dd><dt>Worth</dt><dd>${cr(St.valueOf(c))}</dd>${c.wear ? `<dt>Paint</dt><dd>${esc(coat(c))}</dd>` : ''}</dl></aside>
      <div class="rail">${this.door()}${S.owned.map(o => `<button data-do="sel|${o.uid}" class="${o.uid === c.uid ? 'on' : ''}">${this.pic(o)}<b>${esc(edition(o.id).name)}</b><span class="num">${St.cpOf(o)} CP</span></button>`).join('')}</div></main>${this.bar('hall')}`
  },
}
