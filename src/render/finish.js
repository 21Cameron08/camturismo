// Finishes and materials of the paint shop, worked out from the shape of the car itself: no pictures to load, no seams to unwrap.
// Everything lives in the car's own space (x across, y up, z along), so it stays put on the metal while the car moves.
import * as THREE from 'three'

// kinds the shader knows. 0 is plain paint, exactly as a dealership delivers it
export const KIND = { plain: 0, flake: 1, carbon: 2, brushed: 3, metal: 4, enamel: 5, wood: 6, leather: 7, suede: 8, cloth: 9, tartan: 10 }

// size of a pixel on the car decides how fine a pattern may be: nothing is ever drawn smaller than the screen can hold still
export const FX_V = 'varying vec3 vOP; varying vec3 vON;', FX_VM = 'vOP = position; vON = normal;'
export const FX_F = /* glsl */`
varying vec3 vOP; varying vec3 vON; uniform mat3 normalMatrix;
vec3 fxCoatN; float fxCoat, fxCoatR; vec3 fxSheen;
vec4 h43(vec3 p){ uvec3 v = uvec3(ivec3(p) + 32768); uint n = v.x * 1597334677u ^ v.y * 3812015801u ^ v.z * 2798796415u; n = (n ^ (n >> 16u)) * 0x45d9f3bu; n ^= n >> 15u; uvec4 h = uvec4(n, n * 48271u, n * 69621u, n * 40692u); h ^= h >> 13u; return vec4(h & 0xffffu) / 65535.; }
// one chart round the body (along the car; across and down the side) and one for whatever faces forwards or back
vec2 fxChart(float at, out float front){ front = step(at, abs(normalize(vON).z)); return front > .5 ? vec2(vOP.y, abs(vOP.x)) : vec2(vOP.z, abs(vOP.x) - vOP.y); }
void fxAxes(vec3 N, float front, out vec3 U, out vec3 V){ vec3 a = front > .5 ? vec3(0., 1., 0.) : vec3(0., 0., 1.); U = normalize(a - N * dot(a, N)); V = cross(N, U); float sx = vOP.x < 0. ? -1. : 1.; if (dot(V, front > .5 ? vec3(sx, 0., 0.) : vec3(sx, -1., 0.)) < 0.) V = -V; }
vec4 flakeAt(float s, float density, bool near){ const mat3 R = mat3(.36, .48, -.8, -.8, .6, 0., .48, .64, .6); vec3 p = R * vOP / s, i = floor(p), f = p - i; vec4 h = h43(i + 400.);
  if (near) { float best = 9.; vec3 o = step(.5, f) * 2. - 1.; for (int k = 0; k < 8; k++) { vec3 c = vec3(k & 1, (k >> 1) & 1, (k >> 2) & 1) * o; vec4 q = h43(i + c + 400.); vec3 d = c + .15 + .7 * q.yzx - f; float e = dot(d, d); if (e < best) { best = e; h = q; } } }
  return vec4(h.xyz * 2. - 1., step(1. - density, h.w)); }
float band(float x, float w, float px){ return smoothstep(w + px, w - px, abs(x)); }
void fxShade(int k, vec4 A, vec3 c2, vec3 c3, float ao, inout vec3 col, inout float ro, inout float me, inout vec3 nrm){
  fxCoatN = nrm; fxSheen = vec3(0.); if (k == 0) return;
  vec3 N = normalize(vON), V = normalize(vViewPosition); float ndv = saturate(dot(nrm, V)), px = max(max(length(dFdx(vOP)), length(dFdy(vOP))), 1e-5);
  if (k == 1) { // flakes in lacquer. A: size, amount, depth, how far the colour turns
    float t = pow(1. - ndv, 1.15) * A.w; vec3 c = t < .5 ? mix(col, c2, t * 2.) : mix(c2, c3, min(1., t * 2. - 1.)); col = c;
    col = pow(max(col, vec3(1e-4)), vec3(1. + A.z * (.55 + .9 * (1. - ndv)))) * (1. + A.z * .25);
    float l = max(0., log2(px * 1.15 / A.x)), l0 = floor(l), f = l - l0, s = A.x * exp2(l0); vec4 a = flakeAt(s, A.y, px < s * .7), b = flakeAt(s * 2., A.y, px < s * .7);
    float far = exp2(-l * .85) * mix(1., .55, smoothstep(.45, 1.2, px / A.x)), w = mix(a.w, b.w, f); vec3 d = mix(a.xyz * a.w, b.xyz * b.w, f); nrm = normalize(nrm + normalMatrix * d * .30 * far);
    float g = pow(saturate(1. - length(mix(a.xy, b.xy, f)) * .9), 3.) * w; col *= 1. + (w * .16 - .05 * A.y) * far; col += (col + .025) * g * 1.5 * far * A.y; ro = mix(ro, ro * .72, w * far); return; }
  float fr; vec2 q = fxChart(k == 3 || k == 6 ? .90 : .74, fr); vec3 U, W; fxAxes(N, fr, U, W);
  if (k == 2) { // two-by-two twill. A: width of a tow, how much it shines, tint
    vec2 p = q / A.x; float w = px / A.x, keep = 1. - smoothstep(.30, .80, w); vec2 id = floor(p), f = fract(p) - .5; bool warp = mod(id.x + id.y, 4.) < 2.;
    float across = warp ? f.y : f.x, run = warp ? mod(id.x + id.y, 4.) + f.x + .5 : mod(id.x + id.y, 4.) - 2. + f.y + .5; vec3 T = warp ? U : W, B = warp ? W : U;
    vec3 tilt = B * across * .62 + T * (run - 1.) * .30; nrm = normalize(nrm + normalMatrix * tilt * keep); vec3 Tv = normalize(normalMatrix * T), H = normalize(V + normalize((viewMatrix * vec4(.35, .9, .25, 0.)).xyz)); float th = dot(Tv, H), sh = pow(max(0., 1. - th * th), 5.);
    float strand = mix(1., .86 + .28 * vn(vec2(across * 34., run * 1.5) + id * 7.), keep * (1. - smoothstep(.04, .2, w))), edge = mix(1., smoothstep(.5, .38, abs(across)), keep * .8);
    col = col * mix(.62, mix(.28, 1.25, sh), keep) * strand * edge; ro = mix(.36, .30, keep); me = .55; return; }
  if (k == 3) { // brushed along the car. A: coarseness, strength
    float s = max(A.x, px * 1.1), l = log2(s / A.x), l0 = floor(l), f = l - l0, a = A.x * exp2(l0); float v = q.y, u = q.x;
    float n1 = vn(vec2(u * 3.1 + 40., v / a + 90.)), n2 = vn(vec2(u * 3.1 + 40., v / (a * 2.) + 90.)), n = mix(n1, n2, f) - .5, m = vn(vec2(u * 1.3, v * 46.)) - .5; float far = 1. / (1. + l * .22);
    nrm = normalize(nrm + normalMatrix * W * (n * .42 + m * .05) * A.y * far); col *= .80 * (1. + (n * .42 + m * .12) * A.y * far); ro = mix(ro, ro + .10, saturate(n + .5) * A.y); return; }
  if (k == 4) { // bare metal with a past. A: age, blotches; c2 is what it turns into, c3 what collects in the corners
    vec3 P = vOP * 3.1; float b = fbm(P.xz + P.y * .7), b2 = fbm(P.zy * 2.3 + P.x * 1.3 + 5.); float grime = saturate((1. - ao) * 1.3); col *= .86 * (1. + (b - .47) * .75 * A.y); ro += (b2 - .47) * .55 * A.y; { float nr = 1. - smoothstep(.0006, .003, px); vec2 g = mat2(.8, .6, -.6, .8) * q; float sc = vn(vec2(g.x * 9., g.y * 900.)) * vn(q * 6. + 9.); nrm = normalize(nrm + normalMatrix * W * (sc - .25) * .22 * A.y * nr); }
    float b3 = fbm(P.zx * 7.7 + P.y * 6. + 3.); float r = smoothstep(0., 1., saturate((b * .45 + b2 * .40 + b3 * .42 + grime * .55 - 1.02 + A.x * 1.05) * 2.1)) * step(.001, A.x); float r2 = smoothstep(0., 1., saturate((b2 * .45 + b3 * .40 + grime * .9 - 1.14 + A.x * 1.0) * 2.6)) * step(.001, A.x); float sp = mix(1., .82 + .36 * vn(q * 420.), 1. - smoothstep(.0008, .004, px));
    col = mix(col, c2 * sp, r); col = mix(col, c3 * sp, r2); me = mix(me, .12, max(r * .85, r2)); ro = mix(ro, .82, max(r * .8, r2)); return; }
  if (k == 5) { // fired glass on steel: deep, not quite flat, thin at the edges. A: ripple, speckle
    vec2 e = q * 31.; vec2 dn = vec2(cos(e.x + 1.7 * sin(e.y * .61)), cos(e.y * 1.13 + 1.9 * sin(e.x * .53))) + .5 * vec2(cos(e.x * 2.3 + e.y), cos(e.y * 2.1 - e.x * 1.3)); fxCoatN = normalize(nrm + normalMatrix * (U * dn.x + W * dn.y) * .014 * A.x);
    float sp = h43(floor(vOP / max(.0011, px)) + 200.).x; col *= mix(1., .55, saturate((1. - ao) * .9)) * (1. + (fbm(vOP.zx * 2.1 + vOP.y) - .47) * .14); col = mix(col, c2, step(1. - A.y * .05, sp) * .55 * (1. - smoothstep(.0015, .006, px))); return; }
  if (k == 6) { // planks under lacquer. A: width of a plank, figure
    float v = q.y / A.x, id = floor(v), f = fract(v), r = h43(vec3(id, 7., 3.)).x, l = q.x * 1.1 + r * 37., pw = px / A.x;
    float wav = fbm(vec2(l * 1.7, f * 1.3 + r * 9.)), ring = .5 + .5 * sin((f * 2.2 + wav * 3.6 * A.y + r * 6.) * 6.283), fine = vn(vec2(l * 9., q.y * 1500.)), pore = vn(vec2(l * 26., q.y * 700. + 60.));
    float near = 1. - smoothstep(.0006, .003, px); vec3 c = mix(col, c2, saturate(ring * .55 + (wav - .3) * .8) * .85); c *= mix(1., .86 + .28 * fine, near) * mix(1., .72, smoothstep(.72, .95, pore) * near) * (.84 + .32 * r); float gap = max(band(f, .012, pw), band(f - 1., .012, pw)); col = mix(c, c * .22, gap * .85 / (1. + pw * 6.)); ro = .5; return; }
  if (k == 7) { // hide. A: grain, quilting pitch (0 = plain), perforation
    float near = 1. - smoothstep(.0008, .0034, px); vec2 g = q / A.x, i = floor(g), f = fract(g); float d1 = 9., d2 = 9.; vec2 o1; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = vec2(x, y), h = h43(vec3(i + c, 5.)).xy, r = c + h - f; float d = dot(r, r); if (d < d1) { d2 = d1; d1 = d; o1 = r; } else if (d < d2) d2 = d; }
    float cr = smoothstep(.0, .22, sqrt(d2) - sqrt(d1)); vec3 b = (U * o1.x + W * o1.y) * .34 * near; col *= mix(1., .80 + .2 * cr, near); ro += (1. - cr) * .12 * near;
    if (A.y > 0.) { vec2 p = vec2(q.x + q.y, q.x - q.y) / A.y, h = abs(fract(p) - .5), e = .5 - h; float m = min(e.x, e.y), pw = px * 1.4 / A.y; vec2 s = sign(fract(p) - .5); vec2 sl = s * smoothstep(.22, .0, e) * .55; b += (U * (sl.x + sl.y) + W * (sl.x - sl.y)) * .7; col *= mix(.55, 1., smoothstep(0., .045 + pw, m)); float al = e.x < e.y ? p.y : p.x; col = mix(col, c2, band(m - .045, .013, pw) * step(.35, fract(al * 9.)) * (1. - smoothstep(.02, .08, pw))); }
    nrm = normalize(nrm + normalMatrix * b); return; }
  if (k == 8) { // brushed the right way and the wrong way
    float nap = fbm(q * 9.) * .6 + fbm(q * 31. + 7.) * .4, near = 1. - smoothstep(.0006, .003, px); col *= .72 + .56 * nap; col *= mix(1., .84 + .32 * h21(floor(q / max(.0007, px)) + 80.), near); fxSheen = col * pow(1. - ndv, 2.6) * 1.1; ro = 1.; me = 0.; return; }
  if (k == 9 || k == 10) { // cloth: a plain weave, or a sett. A: thread, pitch of the sett
    float w = px / A.x, near = 1. - smoothstep(.25, .9, w); vec2 p = q / A.x, id = floor(p), f = fract(p) - .5; bool over = mod(id.x + id.y, 2.) < 1.; vec3 a = col, b = k == 9 ? c2 : col;
    if (k == 10) { vec2 t = q / A.y, m = abs(fract(t) - .5) * 2.; float pw = px * 2. / A.y; vec3 L[2]; for (int j = 0; j < 2; j++) { float x = j == 0 ? m.x : m.y; vec3 c = col; c = mix(c, c2, band(x - .28, .17, pw)); c = mix(c, c3, band(x - .74, .024, pw)); c = mix(c, c2 * .25, band(x - 1., .10, pw)); L[j] = c; } a = L[0]; b = L[1]; }
    vec3 c = over ? a : b; float round_ = over ? f.y : f.x; col = mix((a + b) * .5, c * (1.12 - round_ * round_ * 2.2), near); nrm = normalize(nrm + normalMatrix * (over ? W : U) * round_ * .5 * near); fxSheen = col * pow(1. - ndv, 3.) * .5; ro = .95; me = 0.; return; }
}`

const lin = c => new THREE.Color(c), clamp = x => Math.min(1, Math.max(0, x)), mix = (a, b, t) => a + (b - a) * t
// the finishes themselves: what the sliders mean. s shine, z size, a amount, d depth or age: all 0 to 1
const D = { s: .5, z: .35, a: .5, d: .3 }
const F = (k, ro, me, co, cr, A = [0, 0, 0, 0]) => ({ k: KIND[k], ro, me, co, cr, A })
export const MAKE = {
  gloss: () => F('plain', .42, 0, 1, .03),
  satin: q => F('plain', mix(.52, .30, q.s), .5, mix(.18, .55, q.s), mix(.36, .18, q.s)),
  matte: q => F('plain', mix(.82, .50, q.s), .1, 0, .3),
  metal: q => F('flake', .38, .62, 1, .03, [mix(.0007, .0042, q.z), mix(.12, 1, q.a), 0, 0]),
  pearl: q => F('flake', .34, .45, 1, .02, [mix(.0005, .0022, q.z), mix(.05, .7, q.a), 0, mix(.18, .55, q.d)]),
  candy: q => F('flake', .30, .95, 1, .02, [mix(.0006, .0036, q.z), mix(.15, 1, q.a), mix(.15, 1.1, q.d), 0]),
  shift: q => F('flake', .30, .80, 1, .02, [mix(.0005, .0030, q.z), mix(.05, .9, q.a), 0, mix(.9, 1.9, q.d)]),
  chrome: q => F('plain', mix(.30, .03, q.s), 1, 1, .02),
  carbon: q => F('carbon', .32, .55, mix(0, 1, clamp(q.s * 2)), mix(.32, .02, q.s), [mix(.005, .022, q.z), 1, 0, 0]),
  brushed: q => F('brushed', mix(.44, .20, q.s), 1, 0, .1, [mix(.0005, .0024, q.z), mix(.35, 1.25, q.a), 0, 0]),
  copper: q => F('metal', mix(.42, .10, q.s), 1, 0, .1, [q.d, mix(.2, 1, q.a), 0, 0]),
  steel: q => F('metal', mix(.58, .30, q.s), .92, 0, .1, [q.d, mix(.4, 1.3, q.a), 0, 0]),
  enamel: q => F('enamel', .5, 0, 1, .0, [mix(.2, 1.6, q.d), q.a, 0, 0]),
  wood: q => F('wood', .5, 0, mix(0, 1, clamp(q.s * 2)), mix(.35, .03, q.s), [mix(.035, .16, q.z), mix(.3, 1.4, q.a), 0, 0]),
  leather: q => F('leather', mix(.72, .36, q.s), 0, 0, .1, [mix(.0022, .0060, q.z), q.a > .04 ? mix(.05, .16, q.a) : 0, 0, 0]),
  suede: () => F('suede', 1, 0, 0, .1),
  cloth: q => F('cloth', .95, 0, 0, .1, [mix(.0020, .0085, q.z), 0, 0, 0]),
  tartan: q => F('tartan', .95, 0, 0, .1, [.0018, mix(.05, .22, q.z), 0, 0]),
}
// one part's recipe -> numbers for the shader
export function cook(p) {
  const f = MAKE[p.f || 'gloss']({ ...D, ...p }), c = lin(p.c || '#888888'), c2 = lin(p.c2 || p.c || '#888888'), c3 = lin(p.c3 || p.c2 || p.c || '#888888'); return { ...f, c, c2, c3 }
}
