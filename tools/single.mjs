// Packs dist/ into one HTML file that opens by double-click, with no server and no connection.
import fs from 'node:fs'; import path from 'node:path'
const D = new URL('../dist/', import.meta.url).pathname, read = f => fs.readFileSync(path.join(D, f)), b64 = f => read(f).toString('base64')
let html = read('index.html').toString()
html = html.replace(/<link rel="stylesheet"[^>]*href="\.\/([^"]+)"[^>]*>/g, (_, f) => '<style>' + read(f).toString().replace(/url\((?:"|')?([^)"']+\.woff2)(?:"|')?\)/g, (m, u) => `url(data:font/woff2;base64,${b64(path.join(path.dirname(f), u))})`) + '</style>')
let code = ''; html = html.replace(/<script type="module"[^>]*src="\.\/([^"]+)"[^>]*><\/script>/g, (_, f) => { code += read(f).toString(); return '' }); code = code.replace(/new URL\((?:`|"|')([^`"']+\.woff2)(?:`|"|'),\s*(?:``\+)?import\.meta\.url\)(?:\.href)?/g, (_, u) => `"data:font/woff2;base64,${b64('assets/' + path.basename(u))}"`)
if (/[\w-]+\.woff2/.test(code)) throw new Error('A font is still loaded from outside the file: ' + code.match(/.{60}\.woff2.{40}/)?.[0])
if (/\bimport\s*\(\s*["'`]\.\//.test(code)) throw new Error('The bundle still loads extra chunks; the offline file must be one script')
const files = fs.readdirSync('public/assets').filter(f => !f.startsWith('.')); const tags = files.map(f => `<script type="text/plain" id="ct:${f}">${fs.readFileSync('public/assets/' + f).toString('base64')}</script>`).join('\n')
html = html.replace('</body>', () => tags + '\n<script type="module">' + code.replace(/<\/script/g, '<\\/script').replace(/<!--/g, '\\x3C!--') + '</script>\n</body>')
fs.writeFileSync(path.join(D, 'Cam Turismo.html'), html); console.log('dist/Cam Turismo.html', (html.length / 1048576).toFixed(1) + ' MB,', files.length, 'assets')
