import '@fontsource-variable/bodoni-moda'; import '@fontsource-variable/bodoni-moda/wght-italic.css'; import '@fontsource-variable/archivo/standard.css'; import './ui/style.css'; import './ui/turismo.css'; import './ui/mobile.css'
import { Stage } from './render/stage.js'; import { Pace } from './render/pace.js'; import { fonts } from './render/signs.js'; import { json } from './core/assets.js'; import { menuPad, flush } from './core/input.js'; import { touch } from './core/touch.js'
import * as A from './core/audio.js'
import { Hall } from './game/hall.js'; import { Race } from './game/race.js'; import { tuned } from './game/field.js'; import { tuneOf, load } from './game/state.js'; import { MODELS, edition } from './data/cars.js'; import { TRACKS, WX } from './data/events.js'
import { Vehicle } from './sim/vehicle.js'; import { Track } from './sim/track.js'
import { App } from './ui/app.js'; import { Hud } from './ui/hud.js'
const root = document.getElementById('ui'), canvas = document.getElementById('view'), Q = new URLSearchParams(location.search)
const TIPS = ['Lift off the throttle to tuck the nose in. Add it again to hold the slide.', 'The Final Approach takes a moment to gather itself. Ask early.', 'The Keiler\'s turbo needs a second to consider. Press before you need it.', 'Brake in a straight line, turn, then throttle. Everything else is style.', 'Following closely pulls you along. Leave it late, then go round.', 'Vans are allowed on the kerbs. They are not allowed over them.', 'Press R if the forest has you.', 'Horns work. The Dolcevia\'s works better than most.', 'The Pardon\'s horn is in two parts. Allow for the second.', 'The caption under the car ahead tells you who you are dealing with.', 'Braking winds the Huit Jours. Brake late and hard, and it pays you back on the way out.', 'The Huit Jours has no horn. It has a repeater, which strikes the time. People step aside to count.', 'The Wren is supplied with an umbrella. There is no button for it.', 'If in doubt, take the Lagom. Rolf has seen this corner before.', 'The Yon carries 24 cabbages. They are counted at the finish, and paid for.', 'Follow the Homestead closely. There is no wind at all behind a house.', 'Be patient with the Homestead in a corner. The car has turned. The house is being told.', 'The Notturno has no radio. Give it a minute.', 'Nothing leaves the line like a Boon. Lift early after that, brake long, and it is ready to do it again.', 'The Waldmann would rather follow than lead. Stay close behind somebody, and let it pull.', 'After you have used the Waldmann\'s horn, wait a moment. Somebody usually answers.', 'The valve on the back of the Boon will tell you how warm the battery is. So will the car behind.']
// the same advice, for a phone
const TIPS_M = [...TIPS.filter(t => !/Press R/.test(t)), 'The round arrow on the left puts you back on the road.', 'Lying down? Pause, and set straight ahead to the way you are holding the phone.', 'Small turns of the phone are enough. Nobody races with their elbows.', 'Stopped, and facing a wall? Keep holding the brake. It becomes reverse.']
let stage, hall, app, race = null, hud = null, last = 0, autoQ = false, busy = false; const pace = new Pace()

// 0 to 100 measured on a flat road with the real physics, so the placard never lies
const z100 = new Map()
const spec = car => { const e = edition(car.id), t = tuneOf({ up: {}, ...car }), S = tuned(e.model, t), k = [car.id, t.power.toFixed(3), t.grip.toFixed(3), t.mass.toFixed(3)].join(); if (!z100.has(k)) z100.set(k, launch(S, t)); return { power: e.m.power ? `${Math.round(e.m.power * t.power)} hp` : `${(16.5 * t.power).toFixed(1)} kN`, mass: Math.round(S.mass).toLocaleString('en-US'), z100: z100.get(k) } }
let flat
function launch(S, t) { const v = new Vehicle(S, flat); v.mods.power = t.power; v.mods.grip = t.grip; v.place(0, 0); let s = 0; while (v.speed < 27.78 && s < 30) { v.step(1 / 90, { steer: 0, throttle: 1, brake: 0, hand: 0, analog: true }); s += 1 / 90 } return s.toFixed(1) }

const quality = q => { autoQ = q === 'auto'; const base = touch.on ? 'medium' : 'high', w = autoQ ? stage.auto || base : q, px = autoQ ? base : w; if (stage.quality !== w) Race.forget(); if (stage.quality !== w || stage.px !== px) stage.setQuality(w, px); stage.step(autoQ ? pace.rung : 0) } // on automatic, sharpness is pace's business alone: a lighter circuit does not soften the picture a second time
async function loading(o) {
  const say = touch.on ? TIPS_M : TIPS, tip = touch.on && innerHeight > innerWidth ? 'Turn the phone sideways for this.' : say[Math.floor(Math.random() * say.length)]
  const ev = o.event, T = TRACKS[ev.track], el = document.createElement('section'); el.className = 'load'; el.innerHTML = `<div><h1>${T.name}</h1><p style="margin-top:16px;font-size:18px">${T.where}. ${WX[ev.weather]}.</p></div><div><p class="tip">${o.free ? MODELS[edition(o.car.id).model].feel : T.blurb}</p><p class="tip" style="margin-top:14px;color:var(--soft)">${tip}</p><div class="bar"><i></i></div><p style="margin-top:8px;color:var(--soft)" class="st"></p></div>`; root.innerHTML = ''; root.append(el); const bar = el.querySelector('i'), st = el.querySelector('.st'); await new Promise(r => setTimeout(r, 30)); return { step(k, t) { bar.style.width = k * 100 + '%'; if (t) st.textContent = t }, done() { bar.style.width = '100%'; el.remove() } }
}
async function startRace(o, back) {
  if (busy) return; busy = true; if (autoQ && pace.heavy) { pace.heavy = false; const q = stage.quality === 'high' ? 'medium' : 'low'; if (q !== stage.quality) { stage.auto = q; quality('auto') } } app.hidden = true; A.music(null); const L = await loading(o), S = app.S.settings
  try {
    race = await Race.load(stage, { ...o, settings: S, hud: null, onEnd: res => endRace(o, back, res), onPause: () => pause(true) }, (k, t) => L.step(k, t)); L.step(1); race.world.scene.updateMatrixWorld(true); race.draw(0); L.done(); root.innerHTML = ''; hud = new Hud(root, race); race.o.hud = hud; race.sound(); if (autoQ) { pace.enter(o.event.track); stage.step(pace.rung) } A.music(o.event.track === 'yorugawa' ? 'city' : 'forest'); flush(); race.t = 0; race.cur = { o, back }
  } catch (e) { console.error(e); L.done(); race?.dispose(); race = null; app.hidden = false; back(null); app.toast('That circuit would not open. Please try again.') } busy = false
}
function leave() { hud?.dispose(); hud = null; race?.dispose(); race = null; app.hidden = false; if (autoQ) { pace.enter('hall'); stage.step(pace.rung) } app.racePause = false; app.modal = null; flush(); A.music('museum'); app.hall.grade(); app.save() }
function endRace(o, back, res) { leave(); back(o.free ? null : res) }
function pause(on) { if (!race) return; race.paused = on; pace.clear(60); app.hidden = !on; app.pause(on, race); A.musicDuck(on ? .35 : 1); if (A.ctx()) race.ears?.concat(race.near || []).forEach(e => e.e.g.gain.setTargetAtTime(0, A.ctx().currentTime, .05)); if (on) race.shore?.mute(true); else flush() }
const hooks = {
  spec, quality, race: startRace, resume: () => pause(false), live: s => { race.me.v.opt.tc = s.tc; race.me.v.manual = s.manual && !race.me.v.spec.jet },
  restart: () => { const c = race.cur; pause(false); leave(); startRace(c.o, c.back) }, quit: () => { const c = race.cur; pause(false); leave(); c.back(null) },
}
function frame(now) {
  requestAnimationFrame(frame); const took = (now - last) / 1000 || .016, dt = Math.min(.1, took); last = now; if (busy) return
  // Automatic picture quality: a slightly softer picture when frames stay slow. If that is not enough, the next circuit is dressed a little lighter too. Changed before this picture is drawn, never after: a new size starts out blank
  if (autoQ && !document.hidden && (!race || !race.paused && (race.state === 'race' || race.state === 'grid')) && pace.frame(took)) stage.step(pace.rung)
  try { if (race) { if (race.paused) { menuPad(); if (touch.on) app.spirit() } race.update(dt) } else { menuPad(); app.tick(dt); hall.update(dt) } } catch (e) { if (!frame.err) { frame.err = 1; console.error(e) } }
}
async function boot() {
  const n = 900, a = v => Array(n).fill(v); flat = new Track({ n, length: n * 4, ds: 4, name: 'flat', env: 'forest', corners: [], sectors: [], kerbs: [], x: Array.from({ length: n }, (_, i) => i * 4), y: a(0), z: a(0), w: a(20), bl: a(30), br: a(30), bank: a(0), rl: a(0), rk: a(0) })
  const [, thumbs, posters] = await Promise.all([fonts(), json('thumbs.json'), json('posters.json')]); const save = load()?.settings || {}
  stage = new Stage(canvas, 'high'); const want = Q.get('q') || save.quality || 'auto'; hall = new Hall(stage, save.theme || 'gallery'); hall.grade(); app = new App(root, hall, { thumbs, posters }, hooks); pace.enter('hall'); quality(want); app.go('title')
  let d = null; addEventListener('pointerdown', e => { if (!race && !e.target.closest('button,.plac,.sheet,.top')) d = [e.clientX, e.clientY] }); addEventListener('pointermove', e => { if (d) { hall.look((e.clientX - d[0]) * .006, (e.clientY - d[1]) * .002); d = [e.clientX, e.clientY] } }); addEventListener('pointerup', () => { d = null }); root.style.pointerEvents = 'none'
  addEventListener('keydown', e => { if (e.code === 'Escape' && race?.paused) pause(false) }); document.addEventListener('visibilitychange', () => { if (document.hidden) { app.save(); if (race && race.state !== 'finish' && !race.paused) pause(true) } })
  matchMedia('(orientation: portrait)').addEventListener('change', e => { if (touch.on && e.matches && race && race.state !== 'finish' && !race.paused) { pause(true); app.toast('Turn the phone sideways, then carry on') } })
  Object.assign(window, { CT: { get app() { return app }, get race() { return race }, stage, hall, A } }); requestAnimationFrame(frame)
}
boot().catch(e => { console.error(e); root.innerHTML = `<div class="veil"><div class="plac dlg"><h2>The doors are stuck</h2><p>${/webgl/i.test(e.message) ? 'This browser has 3D graphics switched off. Cam Turismo needs WebGL 2: try a current Chrome, Edge, Firefox or Safari.' : 'Something did not load: ' + e.message}</p></div></div>` })
