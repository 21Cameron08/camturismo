// Where the paint shop's camera stands for every part of every car: node tools/views.mjs [car,car,...]
// Needs the development server (npm run dev -- --port 5173). Writes src/data/views.js, and says which parts can hardly be seen at all.
import fs from 'node:fs'; import { createRequire } from 'node:module'
import { PARTS } from '../src/data/paint.js'
const { chromium } = createRequire(import.meta.url)('playwright')
const ask = process.argv[2], ids = ask ? ask.split(',') : Object.keys(PARTS), file = new URL('../src/data/views.js', import.meta.url), part = process.argv[3], old = fs.existsSync(file) ? (await import(file)).VIEWS : {}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', e => console.log(e.message)); await p.goto('http://127.0.0.1:5173/dev.html'); await p.waitForFunction('window.ready')
const V = {}; for (const id of ids) { const r = await p.evaluate(async id => (await import('/tools/views.page.js')).views(id), id); V[id] = r.out; console.log(id, JSON.stringify(r.seen)) } await b.close()
if (part) fs.writeFileSync(part, JSON.stringify(V)); else fs.writeFileSync(file, `// Written by tools/views.mjs. Where the paint shop stands to look at a part: [round the car, up, x, y, z, how far, 1 if through an open window]\nexport const VIEWS = {\n${Object.keys(PARTS).map(id => `  ${id}: ${JSON.stringify(V[id] || old[id]).replace(/"(\w+)":/g, '$1:')},`).join('\n')}\n}\n`)
