// Shared shader plumbing: one set of world uniforms (sun, haze, time, lamps) feeding every material.
import * as THREE from 'three'
export const G = {
  uTime: { value: 0 }, uSun: { value: new THREE.Vector3(.4, .35, .5).normalize() }, uSunCol: { value: new THREE.Color(1, .8, .5) },
  uHorizon: { value: new THREE.Color(.7, .75, .8) }, uZenith: { value: new THREE.Color(.2, .35, .6) }, uHaze: { value: new THREE.Vector4(.0018, 0, 60, .5) }, // density, base height, scale height, sun glow
  uNight: { value: 0 }, uWet: { value: 0 }, uLamp: { value: 0 }, uMirror: { value: null }, uMirrorM: { value: new THREE.Matrix4() }, uMirrorY: { value: 0 }, uMirrorOn: { value: 0 },
}
export const NOISE = /* glsl */`
float h21(vec2 p){ p=mod(p,1024.); vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vn(p)*.5+vn(p*2.03+7.1)*.25+vn(p*4.1+3.7)*.125+vn(p*8.3+1.3)*.0625; }`
const HAZE_V = `vWP = (modelMatrix * vWPl).xyz;`
const HAZE_F = `{ vec3 hv = vWP - cameraPosition; float hd = length(hv); vec3 hr = hv / max(hd, .001);
  float hk = uHaze.x * exp(-max(min(cameraPosition.y, vWP.y) - uHaze.y, 0.) / uHaze.z); float hf = 1. - exp(-hd * hk * (1. + hd * hk * .6));
  float hs = pow(max(dot(hr, uSun), 0.), 6.); gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(uHorizon, uSunCol, hs * uHaze.w), hf); }`
let uid = 0
// patch keys: uniforms, defines, vHead, vMain (after begin_vertex), vNormal, fHead, fColor, fRough, fNormal, fEmis, fLit, fAO, fEnd
export function mat(Type, params, p = {}, haze = true) {
  const m = new Type(params), key = 'ct' + (p.key || uid++) + haze
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, G, p.uniforms || {})
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;\nuniform float uTime;\n${p.vHead || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${p.vNormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${p.vMain || ''}`)
      .replace('#include <fog_vertex>', `vec4 vWPl = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nvWPl = instanceMatrix * vWPl;\n#endif\n${HAZE_V}\n${p.vEnd || ''}`)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;\nuniform float uTime, uNight, uWet; uniform vec3 uSun, uSunCol, uHorizon, uZenith; uniform vec4 uHaze;\n${p.noise === false ? '' : NOISE}\n${p.fHead || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${p.fColor || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${p.fRough || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${p.fMetal || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${p.fNormal || ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${p.fEmis || ''}`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n${p.fLit || ''}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\n${p.fAO || ''}`)
      .replace('#include <opaque_fragment>', `${p.fOut || ''}\n#include <opaque_fragment>\n${p.fEnd || ''}`)
      .replace('#include <fog_fragment>', '').replace('#include <tonemapping_fragment>', `${haze ? HAZE_F : ''}\n${p.fPost || ''}\n#include <tonemapping_fragment>`)
    p.onShader?.(s)
  }
  m.customProgramCacheKey = () => key
  return m
}
