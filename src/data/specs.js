// Handling data. Units SI; angles in radians. Every car is meant to be told apart with your eyes closed.
const base = {
  idle: 900, launch: 3600, shift: .22, shiftAt: .965, cgh: .5, peakF: .135, peakR: .145, fall: .16, rearGrip: 1.05, down: .2, aeroF: .42,
  lock: .62, brake: 11.5, bias: .62, awd: 0, engBrake: 1.1, selfSteer: .8, iz: .25, stab: 2.6, under: .0004, powerOver: .8, offroad: .58, offDrag: .11,
  susK: 90, susC: 11, pitchG: .0055, rollG: .0062, turbo: 0, hybrid: 0, vector: 0,
}
const mk = o => ({ ...base, ...o })
export const SPECS = {
  // Light, revvy, moves around underneath you. Lift to turn, throttle to hold it.
  hachi: mk({ mass: 1010, wb: 2.40, front: .53, width: 1.64, len: 4.1, r: .298, torque: 158, redline: 7900, idle: 950, launch: 4600, curve: [.35, .55, .72, .84, .93, .98, 1, .97, .90, .78],
    gears: [3.59, 2.18, 1.52, 1.16, .92], final: 4.45, grip: 1.03, drag: .40, brake: 10.4, cgh: .46, peakF: .15, peakR: .165, fall: .10, rearGrip: .99, stab: 1.7, powerOver: .95, selfSteer: .92, lock: .72, rollG: .0082, pitchG: .0066, susK: 80, susC: 9, hp: 128 }),
  // Torque for days, soft nose, lazy weight. Slow in, sideways out.
  hellbender: mk({ mass: 1740, wb: 2.95, front: .56, width: 1.95, len: 5.05, r: .355, torque: 655, redline: 5900, idle: 720, launch: 2400, curve: [.62, .84, .96, 1, .99, .96, .91, .84, .74, .60],
    gears: [2.66, 1.85, 1.34, 1.0], final: 3.35, grip: .99, drag: .62, brake: 9.6, cgh: .58, peakF: .16, peakR: .175, fall: .09, rearGrip: .98, stab: 1.6, powerOver: 1.0, selfSteer: .95, under: .0009, lock: .66, rollG: .0098, pitchG: .0088, susK: 55, susC: 7.2, shift: .34, hp: 425 }),
  // Nothing, nothing, everything. Turbo lag then four clawing wheels.
  keiler: mk({ mass: 1130, wb: 2.22, front: .57, width: 1.86, len: 4.2, r: .318, torque: 520, redline: 8200, idle: 1100, launch: 5200, curve: [.30, .42, .58, .78, .95, 1, .99, .95, .88, .76],
    gears: [3.3, 2.25, 1.68, 1.32, 1.08, .92], final: 4.35, grip: 1.14, drag: .74, brake: 12, cgh: .5, turbo: .62, turboUp: 1.9, awd: .38, vector: .9, down: .9, aeroF: .4, peakF: .14, peakR: .16, fall: .08, stab: 2.0, powerOver: .7, offroad: .82, offDrag: .05, rollG: .0066, pitchG: .0072, susK: 75, susC: 10, shift: .20, hp: 476 }),
  // Goes where you look, brakes like a wall, screams.
  tempesta: mk({ mass: 1270, wb: 2.70, front: .43, width: 2.02, len: 4.7, r: .358, torque: 760, redline: 9300, idle: 1100, launch: 5200, curve: [.45, .60, .73, .83, .91, .97, 1, .99, .95, .86],
    gears: [2.90, 2.10, 1.62, 1.29, 1.06, .89, .76], final: 3.9, grip: 1.34, drag: .80, brake: 15.5, cgh: .38, hybrid: 190, down: 3.2, aeroF: .44, peakF: .115, peakR: .125, fall: .2, rearGrip: 1.07, stab: 3.2, powerOver: .82, selfSteer: .7, lock: .55, rollG: .0024, pitchG: .0028, susK: 170, susC: 17, shift: .08, offroad: .48, hp: 1012 }),
  // Two and a half tonnes of dignity. The thrust arrives late, does not care about gears, and does not leave.
  approach: mk({ mass: 2480, wb: 3.90, front: .49, width: 1.98, len: 6.3, r: .365, jet: true, exit: 5, thrust: 16500, spoolUp: .62, spoolDown: 1.15, crawl: 6200, crawlV: 26, redline: 14800, idle: 5200, curve: [1, 1], gears: [1], final: 1, torque: 0,
    grip: 1.02, drag: 2.05, brake: 10.6, cgh: .62, peakF: .15, peakR: .17, fall: .10, stab: 2.3, under: .0002, powerOver: .7, selfSteer: .9, lock: .74, iz: .20, rollG: .0088, pitchG: .0068, susK: 42, susC: 6.4, hp: 0 }),
  // Tall, eager, six driven wheels and the turning circle of a shopping trolley.
  seigusti: mk({ mass: 1690, wb: 2.51, front: .42, width: 1.88, len: 4.55, r: .315, torque: 405, redline: 7300, idle: 850, launch: 3800, curve: [.55, .72, .85, .94, 1, 1, .98, .93, .85, .72],
    gears: [3.6, 2.3, 1.62, 1.22, .96], final: 4.1, grip: 1.09, drag: .92, brake: 11.4, cgh: .86, awd: .34, down: .5, peakF: .14, peakR: .16, fall: .07, stab: 2.2, powerOver: .7, vector: 1.3, selfSteer: .8, lock: .70, rollG: .0155, pitchG: .0105, susK: 48, susC: 5.6, offroad: .74, offDrag: .06, hp: 310 }),
}
