// Everything printed: neon signs, trackside boards, road boards, number plates. Drawn to canvas once.
import * as THREE from 'three'
import neonUrl from '../fonts/neon-signs.woff2?url'

let ready
export const fonts = () => ready ||= (async () => {
  try { const f = new FontFace('CT Neon', `url(${neonUrl})`); document.fonts.add(await f.load()) } catch { /* falls back to a system face */ }
  await Promise.all(['500 40px "Bodoni Moda Variable"', '700 40px "Archivo Variable"', '500 40px "Archivo Variable"'].map(f => document.fonts.load(f).catch(() => 0)))
})()
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')] }
export const texture = (c, o = {}) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.aniso || 8; if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; if (o.gltf) t.flipY = false; return t }
const NEON = '"CT Neon", "Hiragino Kaku Gothic StdN", "Yu Gothic", "Noto Sans CJK JP", sans-serif', DISP = '"Bodoni Moda Variable", Didot, serif', DATA = '"Archivo Variable", Helvetica, sans-serif'
const fit = (g, s, font, size, max) => { g.font = font(size); const w = g.measureText(s).width; if (w > max) { size *= max / w; g.font = font(size) } return size }

const BLADES = [['ヤキトリ', '#d81e1e', '#fff3d6'], ['喫茶ネコ', '#d9c39a', '#7a2a12'], ['ラーメン', '#ffd21f', '#c21414'], ['カラオケ', '#e6188c', '#ffffff'], ['ホテル夜川', '#13204a', '#ffe9a8'], ['銭湯', '#0d4fae', '#ffffff'], ['寿司', '#0f1116', '#ff4a2e'], ['麻雀', '#0a5b38', '#ffe36b'],
  ['酒', '#c9c0ac', '#c01313'], ['珈琲', '#40200f', '#ffcf8a'], ['ゲーム', '#1b1140', '#4df3ff'], ['中華飯店', '#b50f0f', '#ffd84a'], ['薬', '#0f9a50', '#ffffff'], ['電気屋', '#cfd6e0', '#1450c8'], ['花', '#ff5ea8', '#ffffff'], ['天丼', '#101014', '#ffb02e']]
const SHOPS = [['ネコ', 'CAFE NEKO', '#f6e7c8', '#5a2413'], ['ラーメン', 'NOODLE 24H', '#c81818', '#fff0c8'], ['時計', 'YORU WATCH CO.', '#0f1a30', '#d8e6ff'], ['電気', 'KATO DENKI', '#ffd400', '#1a1a1a'], ['本', 'RIVER BOOKS', '#143d2c', '#f4e8c4'], ['薬', 'MINATO DRUG', '#d6e0da', '#0b8f49'], ['酒場', 'BAR EIGHT', '#15131a', '#ff7a45'], ['花屋', 'HANA', '#f8a8c8', '#5a1130'],
  ['定食', 'TEISHOKU', '#e85c10', '#ffffff'], ['質', 'PAWN & LOAN', '#1c1c1c', '#ffd94d'], ['整体', 'SEITAI', '#e8f4ee', '#1c6b52'], ['珈琲', 'KISSATEN', '#3a1d10', '#f0cf98'], ['猫', 'HOTEL FOR CATS', '#2d2350', '#ffe0f2'], ['鮨', 'SUSHI HAYA', '#0c0d10', '#ffffff'], ['ゲーム', 'GAME CENTER VOLT', '#101840', '#53f0ff'], ['海老', 'EBI EBI', '#ff6a3c', '#ffffff']]
// brands the player will meet in the showroom
export const MARKS = {
  kazehaya: { name: 'KAZEHAYA', jp: '風早', bg: '#e9e7e1', fg: '#c4161c' }, holloway: { name: 'HOLLOWAY', bg: '#1c3a24', fg: '#e9d9a8' }, vossberg: { name: 'VOSSBERG', bg: '#ef7d10', fg: '#101312' },
  valtorre: { name: 'VALTORRE', bg: '#b10e17', fg: '#ffd338' }, mortimer: { name: 'Mortimer & Daughters', bg: '#0d0c10', fg: '#c9a86a', serif: true }, dolcevia: { name: 'Dolcevia', bg: '#8fd3b6', fg: '#b3184a', serif: true },
  cocotte: { name: 'Cocotte', bg: '#cf4a10', fg: '#fbeed3', serif: true }, kometa: { name: 'KOMETA', bg: '#101c44', fg: '#e8cf96' }, kiuas: { name: 'KIUAS', bg: '#f1efe6', fg: '#164a94' },
}
const mark = (g, k, x, y, w, h) => { const m = MARKS[k]; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = m.bg; g.fillRect(x, y, w, h); g.fillStyle = m.fg; g.textAlign = 'center'; g.textBaseline = 'middle'; const f = s => m.serif ? `600 ${s}px ${DISP}` : `800 ${s}px ${DATA}`; if (!m.serif) g.fontStretch = 'expanded'; fit(g, m.name, f, h * .58, w * .86); g.fillText(m.name, x + w / 2, y + h * .53); g.restore() }

export function neonAtlas() { // 2048 x 2048: rows of blades, shop boards, billboards, road boards
  const [c, g] = canvas(2048, 2048); g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 2048); g.textAlign = 'center'; g.textBaseline = 'middle'; const uv = { 0: [], 1: [], 2: [], 3: [] }, R = (x, y, w, h) => [x / 2048, 1 - (y + h) / 2048, (x + w) / 2048, 1 - y / 2048]
  BLADES.forEach(([s, bg, fg], i) => { // vertical
    const x = i * 128, y = 0, w = 128, h = 680; g.fillStyle = bg; g.fillRect(x + 3, y + 3, w - 6, h - 6); g.strokeStyle = fg; g.lineWidth = 5; g.strokeRect(x + 11, y + 11, w - 22, h - 22); g.fillStyle = fg; const ch = [...s], st = Math.min(150, (h - 50) / ch.length), fs = Math.min(94, st * .92); g.font = `${fs}px ${NEON}`
    ch.forEach((q, k) => { const cy = y + h / 2 + (k - (ch.length - 1) / 2) * st; if (q === 'ー') { g.save(); g.translate(x + w / 2, cy); g.rotate(Math.PI / 2); g.fillText(q, 0, 4); g.restore() } else g.fillText(q, x + w / 2, cy + 4) }); uv[0].push(R(x, y, w, h))
  })
  SHOPS.forEach(([jp, en, bg, fg], i) => { const x = (i % 4) * 512, y = 684 + Math.floor(i / 4) * 88, w = 512, h = 86; g.fillStyle = bg; g.fillRect(x + 2, y + 2, w - 4, h - 4); g.fillStyle = fg; g.font = `56px ${NEON}`; g.textAlign = 'left'; g.fillText(jp, x + 20, y + h / 2 + 3); const jw = g.measureText(jp).width; g.textAlign = 'center'; fit(g, en, s => `700 ${s}px ${DATA}`, 38, w - jw - 70); g.fillText(en, x + 30 + jw + (w - jw - 40) / 2, y + h / 2 + 2); uv[1].push(R(x, y, w, h)) })
  // billboards 512 x 236
  const BB = Object.keys(MARKS), extra = [['NIGHT OPENING', 'Cam Turismo Museum', '#f3f1ea', '#141517'], ['川の向こうへ', 'YORUGAWA FERRY LINE', '#0b3b63', '#ffffff']]
  for (let i = 0; i < 16; i++) { const x = (i % 4) * 512, y = 1040 + Math.floor(i / 4) * 200, w = 512, h = 198, nb = BB.length, k = i % (nb + 2); if (k < nb) { mark(g, BB[k], x + 2, y + 2, w - 4, h - 4); const jp = MARKS[BB[k]].jp; if (jp) { g.fillStyle = MARKS[BB[k]].fg; g.textAlign = 'left'; g.font = `40px ${NEON}`; g.fillText(jp, x + 20, y + 34) } } else { const [a, b, bg, fg] = extra[k - nb]; g.fillStyle = bg; g.fillRect(x + 2, y + 2, w - 4, h - 4); g.fillStyle = fg; g.textAlign = 'center'; const isJ = k === nb + 1; if (isJ) { g.font = `600 44px ${DATA}`; g.fillText('YORUGAWA FERRY', x + w / 2, y + 74); g.font = `500 28px ${DATA}`; g.fillText('LAST BOAT 0:40', x + w / 2, y + 134) } else { fit(g, a, s => `500 ${s}px ${DISP}`, 58, 460); g.fillText(a, x + w / 2, y + 80); g.font = `500 26px ${DATA}`; g.fillText(b, x + w / 2, y + 142) } } uv[2].push(R(x, y, w, h)) }
  const RB = [['湾岸線', 'Bayshore', '1.2 km'], ['空港方面', 'Airport', '14 km'], ['出口 夜川', 'Yorugawa', 'EXIT 7']]
  RB.forEach(([jp, en, d], i) => { const x = i * 682, y = 1842, w = 680, h = 204; g.fillStyle = '#0a5c3a'; g.fillRect(x, y, w, h); g.strokeStyle = '#e8fff4'; g.lineWidth = 5; g.strokeRect(x + 9, y + 9, w - 18, h - 18); g.fillStyle = '#f4fff9'; g.textAlign = 'left'; g.font = `70px ${NEON}`; g.fillText(jp, x + 34, y + 76); g.font = `600 44px ${DATA}`; g.fillText(en, x + 36, y + 154); g.textAlign = 'right'; g.font = `600 52px ${DATA}`; g.fillText(d, x + w - 34, y + 150); uv[3].push(R(x, y, w, h)) })
  return { tex: texture(c), uv }
}
export function adAtlas() { // 8 boards stacked, 5:1 each
  const [c, g] = canvas(1280, 2048), K = ['kazehaya', 'cam', 'vossberg', 'dolcevia cocotte', 'holloway', 'mortimer', 'valtorre kometa', 'kiuas']
  K.forEach((k, i) => { const y = (7 - i) * 256; const L = k.split(' '); if (MARKS[L[0]]) L.forEach((b, j) => mark(g, b, j * 640, y, 1280 / L.length, 256)); else { g.fillStyle = i === 1 ? '#f3f1ea' : '#16171a'; g.fillRect(0, y, 1280, 256); g.fillStyle = i === 1 ? '#16171a' : '#f3f1ea'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `500 150px ${DISP}`; g.fillText('Cam Turismo', 640, y + 136) } })
  return texture(c, { gltf: true })
}
// Porto Sannita: twelve shops, and the town's own name boards (the second one is crossed out, because you are leaving)
export function shopAtlas() {
  const L = [['GELATERIA DOLCEVIA', '#8fd3b6', '#8a123c', 1], ['BAR SANNITA', '#f3ead6', '#1d4a36', 1], ['PANIFICIO OTTAVIO', '#7a2a12', '#f6e2b4', 1], ['FARMACIA', '#f4f5f0', '#0d8a4a'], ['PESCHERIA DEL MOLO', '#0f3d63', '#ffffff'], ['ALBERGO BELVEDERE', '#5a1420', '#f0d8a0', 1], ['SALI E TABACCHI', '#101a3a', '#ffffff'], ['BARBIERE DA ENZO', '#f1ede2', '#a01c1c', 1], ['TRATTORIA LA FRANA', '#1d4a36', '#f3ead6', 1], ['FERRAMENTA', '#e0a11b', '#1a1712'], ['OMBRELLONI, TERZA FILA', '#f4efe2', '#0f4f8a'], ['OROLOGERIA SEI E DIECI', '#17171a', '#e2c88a', 1]]
  const H = 146, [c, g] = canvas(1024, H * 13); g.textAlign = 'center'; g.textBaseline = 'middle'
  L.forEach(([t, bg, fg, serif], i) => { const y = (12 - i) * H; g.fillStyle = bg; g.fillRect(0, y, 1024, H); g.strokeStyle = fg; g.lineWidth = 4; g.strokeRect(13, y + 13, 998, H - 26); g.fillStyle = fg; fit(g, t, s => serif ? `600 ${s}px ${DISP}` : `700 ${s}px ${DATA}`, 84, 900); g.fillText(t, 512, y + H / 2 + 5) })
  for (const k of [0, 1]) { g.fillStyle = '#f6f6f2'; g.fillRect(k * 512, 0, 512, H); g.strokeStyle = '#101010'; g.lineWidth = 6; g.strokeRect(k * 512 + 9, 9, 494, H - 18); g.fillStyle = '#101010'; g.font = `600 58px ${DATA}`; g.fillText('PORTO SANNITA', k * 512 + 256, H / 2 + 4); if (k) { g.strokeStyle = '#c4161c'; g.lineWidth = 16; g.beginPath(); g.moveTo(528, H - 14); g.lineTo(1008, 14); g.stroke() } }
  return texture(c, { gltf: true })
}
export function banner(text) { const [c, g] = canvas(1536, 96); g.fillStyle = '#111214'; g.fillRect(0, 0, 1536, 96); g.fillStyle = '#f3f1ea'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, text, s => `500 ${s}px ${DISP}`, 74, 1400); g.fillText(text, 768, 52); return texture(c, { gltf: true }) }
export function plate(text, style = 'eu') {
  const [c, g] = canvas(512, 128), S = { jp: ['#f4f4ef', '#13583a'], eu: ['#f1f1ec', '#101010'], uk: ['#f3c419', '#101010'], ukf: ['#f1f1ec', '#101010'], us: ['#12305c', '#f5d264'], it: ['#101010', '#f1f1ec'], fr: ['#15161a', '#dcdcd6'], cz: ['#f4f4ef', '#101010'], fi: ['#f4f4ef', '#14181f'], ie: ['#101010', '#e9e9e2'], se: ['#f4f4ef', '#14181f'], ch: ['#f4f4ef', '#101010'], nz: ['#f4f4ef', '#101010'], ca: ['#f4f4ef', '#1c3f86'] }[style] || ['#f1f1ec', '#101010']
  g.fillStyle = S[0]; g.fillRect(0, 0, 512, 128); g.strokeStyle = S[1]; g.lineWidth = 6; g.strokeRect(8, 8, 496, 112); g.fillStyle = S[1]; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, text, s => `700 ${s}px ${DATA}`, 92, 440); g.fillText(text, 256, 70); const t = texture(c, { gltf: true }); return t
}
