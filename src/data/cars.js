const DEF = {
  hachi: { paint: '#ecebe6', paint2: '#131315', plate: null }, hellbender: { paint: '#2c4420', finish: 'metal', paint2: '#111113', finish2: 'satin' }, keiler: { paint: '#e6e4dd', paint2: '#0f4a33', pal: { Accent: '#e87f12', Caliper: '#e87f12' } },
  tempesta: { paint: '#b20d15', paint2: '#131315', pal: { Rim: ['#5d5850', .3, 1] } }, approach: { paint: '#0b0a0d', finish: 'gloss', paint2: '#3a0f24', pal: { Rim: '#dcdcde', Interior: '#3b2c25', Seat: '#561019' } }, seigusti: { paint: '#8fd0b0', paint2: '#f3e7cf', pal: { Accent: '#c01c4a', Seat: '#8c1838' } },
}
export const lookFor = id => DEF[id]
