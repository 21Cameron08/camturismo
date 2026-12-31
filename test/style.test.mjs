import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'
import * as St from '../src/game/state.js'
const read = f => fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8')
test('the museum is the default, for new players and for saves from before there was a choice', () => {
  assert.equal(St.fresh(1).settings.style, 'museum'); const old = St.fresh(2); St.buyNew(old, 'hachi'); delete old.settings.style; delete old.settings.home; const S = St.parse(JSON.stringify(old)); assert.equal(S.settings.style, 'museum'); assert.equal(S.settings.home, 'garage'); assert.deepEqual(S.owned, old.owned)
})
test('both styles are the same game: a race pays the same in either', () => {
  const run = style => { const S = St.fresh(5); S.settings.style = style; const c = St.buyNew(S, 'hachi').car, o = St.finish(S, 'sunday', { pos: 2, field: 8, best: 130, km: 8, uid: c.uid }); return [o.total, S.credits, S.loyalty, o.lines.map(l => l[1])] }; assert.deepEqual(run('museum'), run('turismo'))
})
test('nothing in the Turismo stylesheet can reach the museum or the race display', () => {
  const names = css => [...css.replace(/\{[^{}]*\}/g, ',').matchAll(/\.([a-z][\w-]*)/g)].map(m => m[1]), shared = new Set(names(read('src/ui/style.css'))), css = read('src/ui/turismo.css').replace(/\/\*[\s\S]*?\*\//g, '').replace(/@media[^{]*\{/g, '')
  for (const block of css.split(/\{[^{}]*\}/)) for (const sel of block.split(/,(?![^(]*\))/).map(s => s.replace(/[}\s]+/g, ' ').trim()).filter(Boolean)) { if (sel.includes('[data-style=turismo]')) continue; const own = names(sel).filter(n => n !== 'kbd'); assert.ok(own.length && !shared.has(own[0]), `"${sel}" would also style something of the museum's`) }
})
test('a page keeps its styles to itself: the thumb ring of the walk once made circles of the pins on the map', () => {
  const js = fs.readdirSync(new URL('../src/ui', import.meta.url)).filter(f => f.endsWith('.js')), used = f => new Set([...read('src/ui/' + f).matchAll(/class="([^"]*)"/g)].flatMap(m => m[1].match(/[a-z][\w-]*/g) || [])), meant = ['foot', 'tins'] // the title page and the Turismo tile use these on purpose
  for (const [sheet, own] of [['stroll', 'stroll.js'], ['paint', 'paintshop.js']]) { const css = read(`src/ui/${sheet}.css`).replace(/\/\*[\s\S]*?\*\//g, '').replace(/@media[^{]*\{/g, ''), others = js.filter(f => f !== own).map(f => [f, used(f)])
    for (const block of css.split(/\{[^{}]*\}/)) for (const sel of block.split(/,(?![^(]*\))/).map(s => s.replace(/[}\s]+/g, ' ').trim())) { const n = [...new Set([...sel.matchAll(/\.([a-z][\w-]*)/g)].map(m => m[1]))]; if (n.length !== 1 || meant.includes(n[0]) || sel.includes('[data-')) continue; for (const [f, u] of others) assert.ok(!u.has(n[0]), `"${sel}" in ${sheet}.css also reaches ${f}`) } }
})
test('the map is drawn from the circuits as they are raced', () => {
  const D = JSON.parse(read('public/assets/worldmap.json')); for (const t of ['kiefernring', 'yorugawa', 'sannita', 'stillwald', 'tharwan', 'vaufagne', 'presque']) { const T = JSON.parse(read(`public/assets/${t}.track.json`)), [ox, oz, s] = D.place[t], P = D.road[t]; assert.equal(P.length, Math.ceil(T.n / 4)); for (let i = 0; i < P.length; i += 25) { assert.ok(Math.abs(P[i][0] - ox - T.x[i * 4] * s) < .002, t); assert.ok(Math.abs(P[i][1] - oz + T.y[i * 4] * s) < .002, t) } }
})
