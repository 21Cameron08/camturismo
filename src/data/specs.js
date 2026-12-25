// Handling data. Units SI; angles in radians. Every car is meant to be told apart with your eyes closed.
const base = {
  idle: 900, launch: 3600, shift: .22, shiftAt: .965, cgh: .5, peakF: .135, peakR: .145, fall: .16, rearGrip: 1.05, down: .2, aeroF: .42,
  lock: .62, brake: 11.5, bias: .62, awd: 0, engBrake: 1.1, selfSteer: .8, iz: .25, stab: 2.6, under: .0004, powerOver: .8, offroad: .58, offDrag: .11,
  susK: 90, susC: 11, pitchG: .0055, rollG: .0062, turbo: 0, hybrid: 0, vector: 0, steam: 0, spring: 0, wade: 0, traction: 1, // wade: share of the grip lost to rain that a car gets back; traction: grip along the car against grip across it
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
  // Pulled along by its nose and leaning like a yacht. Throttle drags it into corners, a lift tucks it in.
  poules: mk({ mass: 610, wb: 2.38, front: .59, width: 1.54, len: 3.65, r: .300, torque: 96, redline: 7200, idle: 850, launch: 4200, curve: [.52, .70, .84, .93, .98, 1, .98, .94, .87, .76],
    gears: [3.55, 2.10, 1.42, 1.04], final: 4.55, grip: 1.03, drag: .37, brake: 10.2, cgh: .52, awd: 1, peakF: .155, peakR: .165, fall: .06, rearGrip: 1.0, stab: 1.5, under: .0002, powerOver: .8, selfSteer: .85, lock: .76, iz: .22, rollG: .0185, pitchG: .0125, susK: 36, susC: 4.2, shift: .26, offroad: .72, offDrag: .06, hp: 84 }),
  // The engine is out behind the axle. Planted while the throttle is open, restless the moment it closes, and it needs speed to press itself down.
  perihel: mk({ mass: 1080, wb: 2.74, front: .385, width: 1.98, len: 4.9, r: .345, torque: 640, redline: 8600, idle: 1050, launch: 4800, curve: [.48, .62, .75, .86, .94, .99, 1, .98, .93, .84],
    gears: [2.85, 2.02, 1.55, 1.25, 1.04, .88], final: 3.45, grip: 1.12, drag: .56, brake: 13.6, cgh: .44, down: 3.7, aeroF: .39, peakF: .125, peakR: .115, fall: .22, rearGrip: 1.03, stab: 1.9, under: .0002, powerOver: .74, selfSteer: .86, lock: .60, iz: .30, engBrake: 1.9, rollG: .0030, pitchG: .0040, susK: 140, susC: 14, shift: .11, offroad: .50, hp: 620 }),
  // One gear, no clutch, all the pull it will ever have from the first turn of the wheels. Long straights empty the boiler.
  loyly: mk({ mass: 1590, wb: 2.66, front: .47, width: 1.94, len: 4.5, r: .355, torque: 6300, redline: 1780, idle: 70, launch: 70, curve: [1, 1, .97, .88, .77, .67, .58, .51, .45, .40, .35], gears: [1], final: 1,
    steam: .46, use: .24, fill: .32, grip: 1.09, drag: .90, brake: 11.8, cgh: .66, awd: .48, down: .5, peakF: .15, peakR: .165, fall: .07, stab: 2.4, powerOver: .8, vector: .7, selfSteer: .88, lock: .70, engBrake: .9, rollG: .0118, pitchG: .0105, susK: 50, susC: 5.8, offroad: .92, offDrag: .03, hp: 340 }),
  // Thin tyres, no weight, a long gentle slide with no edge to it. It talks the whole time.
  wren: mk({ mass: 790, wb: 2.28, front: .51, width: 1.56, len: 3.86, r: .298, torque: 146, redline: 6500, idle: 820, launch: 3400, curve: [.55, .74, .88, .96, 1, .99, .96, .91, .84, .72],
    gears: [3.30, 2.05, 1.40, 1.0], final: 3.9, grip: 1.005, drag: .39, brake: 9.8, cgh: .44, peakF: .165, peakR: .185, fall: .04, rearGrip: .985, stab: 1.45, powerOver: 1.0, selfSteer: .96, lock: .74, iz: .21, rollG: .0088, pitchG: .0074, susK: 62, susC: 7, shift: .24, offroad: .62, open: true, hp: 104 }),
  // The easy one. Long, level, and never in a hurry to disagree with you.
  lagom: mk({ mass: 1410, wb: 2.76, front: .55, width: 1.78, len: 4.84, r: .318, torque: 338, redline: 6300, idle: 800, launch: 2600, curve: [.60, .80, .94, 1, 1, .98, .94, .88, .80, .68],
    gears: [3.40, 2.05, 1.42, 1.06, .84], final: 3.75, grip: 1.05, drag: .56, brake: 10.8, cgh: .56, turbo: .28, turboUp: 3.6, awd: .52, peakF: .145, peakR: .165, fall: .07, rearGrip: 1.10, stab: 3.7, under: .0005, powerOver: .7, selfSteer: 1.0, lock: .64, rollG: .0104, pitchG: .0080, susK: 58, susC: 8, shift: .26, offroad: .84, offDrag: .045, hp: 225 }),
  // No gears, no noise. Everything it has is in the spring, and the brakes put it back.
  huitjours: mk({ mass: 1620, wb: 2.80, front: .47, width: 1.86, len: 4.98, r: .358, torque: 6250, redline: 2000, idle: 60, launch: 60, curve: [1, 1, 1, .98, .92, .84, .76, .68, .61, .55, .50], gears: [1], final: 1,
    spring: .50, use: .132, wind: .40, coast: .05, grip: 1.21, drag: .62, brake: 14, cgh: .48, down: .6, peakF: .135, peakR: .150, fall: .10, rearGrip: 1.05, stab: 2.3, powerOver: .84, selfSteer: .85, lock: .64, engBrake: 1.7, rollG: .0068, pitchG: .0064, susK: 74, susC: 9, offroad: .56, hp: 390 }),
  // Shorter than a grand piano and a good deal livelier. Turns before you have finished asking, and fits through anything.
  yon: mk({ mass: 680, wb: 1.90, front: .41, width: 1.42, len: 3.30, r: .264, torque: 88, redline: 8000, idle: 1000, launch: 4400, curve: [.58, .80, .94, 1, 1, .98, .95, .91, .85, .74],
    gears: [3.80, 2.35, 1.62, 1.18, .92], final: 5.0, grip: 1.05, drag: .52, brake: 10.8, cgh: .60, peakF: .14, peakR: .155, fall: .07, rearGrip: 1.02, stab: 1.7, powerOver: .9, selfSteer: .92, lock: .82, iz: .17, rollG: .0150, pitchG: .0120, susK: 62, susC: 5.4, shift: .20, offroad: .86, offDrag: .05, hp: 74 }),
  // One long breath. The engine has no peak, the slide has no edge, and nobody in the back wakes up.
  notturno: mk({ mass: 1280, wb: 2.56, front: .52, width: 1.76, len: 4.42, r: .325, torque: 352, redline: 7600, idle: 800, launch: 3400, curve: [.52, .66, .78, .87, .94, .98, 1, 1, .97, .88],
    gears: [2.54, 1.77, 1.33, 1.06, .88], final: 4.0, grip: 1.18, drag: .49, brake: 11.6, cgh: .46, peakF: .155, peakR: .178, fall: .045, rearGrip: 1.03, stab: 2.4, powerOver: .92, selfSteer: .97, lock: .66, iz: .255, rollG: .0090, pitchG: .0070, susK: 54, susC: 9, shift: .24, offroad: .56, hp: 320 }),
  // The car goes round the corner first and the house follows. Pulls like a tractor, until it meets the wind.
  homestead: mk({ mass: 2650, wb: 3.30, front: .50, width: 2.30, len: 5.10, r: .44, torque: 1120, redline: 5600, idle: 680, launch: 2200, curve: [.70, .88, .97, 1, 1, .97, .92, .86, .78, .66],
    gears: [2.60, 1.65, 1.20], final: 4.0, grip: 1.09, drag: 2.7, brake: 11, cgh: .92, peakF: .165, peakR: .18, fall: .06, rearGrip: 1.04, stab: 2.6, under: .0004, powerOver: .95, selfSteer: 1.0, lock: .74, iz: .19, rollG: .0185, pitchG: .0120, susK: 25, susC: 3.0, shift: .38, offroad: .66, offDrag: .07, tow: 1.8, hp: 620 }),
  // Pulled round by its nose. Tucks in on the brakes, cocks its tail on a lift, and drags itself straight again.
  frischling: mk({ mass: 890, wb: 2.40, front: .62, width: 1.68, len: 3.88, r: .290, torque: 164, redline: 7300, idle: 900, launch: 4400, curve: [.50, .68, .82, .92, .98, 1, 1, .97, .90, .78],
    gears: [3.45, 2.12, 1.50, 1.17, .95], final: 4.0, grip: 1.045, drag: .42, brake: 11.0, cgh: .50, awd: 1, peakF: .135, peakR: .145, fall: .08, rearGrip: 1.0, stab: 1.75, under: .0004, powerOver: .72, selfSteer: .84, lock: .70, iz: .215, rollG: .0088, pitchG: .0082, susK: 82, susC: 8.6, shift: .19, offroad: .64, hp: 139 }),
  // Weighs less than the people who laugh at it. Momentum is the whole of the engine.
  coppetta: mk({ mass: 540, wb: 1.92, front: .40, width: 1.38, len: 3.10, r: .262, torque: 70, redline: 7200, idle: 900, launch: 4400, curve: [.54, .74, .88, .96, 1, 1, .97, .93, .86, .74],
    gears: [3.90, 2.35, 1.58, 1.14], final: 4.25, grip: 1.055, drag: .32, brake: 10.4, cgh: .50, peakF: .145, peakR: .150, fall: .06, rearGrip: 1.025, stab: 1.65, under: .0003, powerOver: .85, selfSteer: .90, lock: .80, iz: .18, rollG: .0165, pitchG: .0120, susK: 52, susC: 4.8, shift: .24, offroad: .68, offDrag: .08, hp: 58 }),
  // Light at the back and in no hurry about it. Broken tarmac, wet grass and gravel are all the same road.
  rook: mk({ mass: 905, wb: 2.42, front: .56, width: 1.62, len: 4.10, r: .297, torque: 164, redline: 6600, idle: 800, launch: 3400, curve: [.56, .75, .89, .97, 1, .99, .96, .91, .84, .72],
    gears: [3.30, 2.00, 1.38, 1.0], final: 3.9, grip: 1.03, drag: .42, brake: 10.0, cgh: .50, peakF: .150, peakR: .180, fall: .05, rearGrip: .975, stab: 1.5, under: .0001, powerOver: 1.0, selfSteer: .95, lock: .76, iz: .225, rollG: .0125, pitchG: .0092, susK: 56, susC: 6.2, shift: .24, offroad: .80, offDrag: .05, hp: 112 }),
  // An armchair with a yacht engine. Arrives in the corner a moment after you do, and leaves it with great purpose.
  follower: mk({ mass: 1740, wb: 2.87, front: .54, width: 1.82, len: 5.06, r: .338, torque: 462, redline: 5700, idle: 620, launch: 2000, curve: [.76, .92, 1, 1, .99, .96, .92, .86, .78, .66],
    gears: [2.45, 1.45, 1.0], final: 3.2, grip: 1.065, drag: .53, brake: 10.6, cgh: .56, peakF: .150, peakR: .165, fall: .06, rearGrip: 1.06, stab: 3.0, under: .0006, powerOver: .84, selfSteer: 1.0, lock: .66, iz: .26, rollG: .0140, pitchG: .0125, susK: 34, susC: 4.6, shift: .36, offroad: .60, hp: 245 }),
  // Sits high and rocks like a boat at its mooring. Slow everywhere, and exactly as slow on grass, gravel and water as on the road.
  bache: mk({ mass: 910, wb: 2.04, front: .47, width: 1.56, len: 3.80, r: .345, torque: 149, redline: 5200, idle: 780, launch: 2800, curve: [.66, .84, .95, 1, 1, .98, .94, .88, .80, .68],
    gears: [3.70, 2.20, 1.46, 1.05], final: 4.45, grip: 1.07, drag: .50, brake: 10.0, cgh: .74, awd: .50, peakF: .155, peakR: .175, fall: .05, rearGrip: 1.05, stab: 2.0, under: .0002, powerOver: .7, selfSteer: .92, lock: .80, iz: .20, rollG: .0175, pitchG: .0165, susK: 34, susC: 3.0, shift: .28, offroad: .96, offDrag: .012, wade: .65, open: true, hp: 88 }),
  // Breathes in twice. Turns the moment it is asked; the second turbo arrives at 4,500, and so had you better.
  nana: mk({ mass: 1240, wb: 2.44, front: .50, width: 1.79, len: 4.30, r: .320, torque: 382, redline: 8400, idle: 1050, launch: 5200, curve: [.42, .60, .74, .80, .70, .84, .97, 1, .98, .90],
    gears: [3.10, 2.02, 1.44, 1.10, .88], final: 4.1, grip: 1.12, drag: .47, brake: 12.6, cgh: .42, turbo: .26, turboUp: 3.4, down: .45, peakF: .125, peakR: .142, fall: .11, rearGrip: 1.02, stab: 1.95, under: .0002, powerOver: .92, selfSteer: .88, lock: .68, iz: .205, rollG: .0054, pitchG: .0052, susK: 108, susC: 11.5, shift: .17, offroad: .52, hp: 276 }),
  // The engine hangs out behind and swings like a bell. It squats and goes; lift off and it comes round to ask why.
  uberlaufer: mk({ mass: 1120, wb: 2.272, front: .39, width: 1.88, len: 4.30, r: .316, torque: 586, redline: 8000, idle: 1050, launch: 5600, curve: [.26, .36, .48, .66, .88, .99, 1, .97, .90, .78],
    gears: [2.25, 1.58, 1.17, .92], final: 4.2, grip: 1.19, drag: .70, brake: 13.2, cgh: .44, turbo: .64, turboUp: 1.75, down: .95, aeroF: .36, peakF: .128, peakR: .150, fall: .10, rearGrip: 1.11, stab: 1.75, under: .0006, powerOver: .74, selfSteer: .86, lock: .66, iz: .285, traction: 1.06, rollG: .0044, pitchG: .0068, susK: 118, susC: 11, shift: .24, offroad: .50, hp: 485 }),
  // Nothing to say below 4,500. After that it never stops talking, and neither does the tail.
  cicada: mk({ mass: 1390, wb: 2.70, front: .555, width: 1.88, len: 4.62, r: .338, torque: 368, redline: 7700, idle: 980, launch: 5000, curve: [.40, .47, .55, .66, .82, .97, 1, .99, .96, .88],
    gears: [2.78, 1.93, 1.40, 1.0], final: 3.9, grip: 1.015, drag: .58, brake: 10.6, cgh: .52, peakF: .150, peakR: .165, fall: .08, rearGrip: .99, stab: 1.55, under: .0003, powerOver: 1.0, selfSteer: .94, lock: .70, iz: .235, rollG: .0076, pitchG: .0070, susK: 78, susC: 8.6, shift: .22, offroad: .56, hp: 302 }),
  // Pulls from nothing, leans before it turns, and has little over the back wheels but the feed. Lets go slowly, with plenty of notice, and does not mind the grass.
  standard: mk({ mass: 1960, wb: 2.97, front: .585, width: 2.02, len: 5.24, r: .372, torque: 520, redline: 5000, idle: 620, launch: 1900, curve: [.80, .94, 1, 1, .98, .95, .91, .85, .77, .66],
    gears: [2.71, 1.72, 1.20, .84], final: 3.70, grip: 1.03, drag: .72, brake: 10.2, cgh: .70, peakF: .165, peakR: .190, fall: .05, rearGrip: 1.0, stab: 2.0, snow: .16, under: .0006, powerOver: 1.0, selfSteer: 1.02, lock: .72, iz: .24, rollG: .0128, pitchG: .0112, susK: 40, susC: 5.0, shift: .36, offroad: .78, offDrag: .05, hp: 262 }),
  // The engine presses the tail down, all four wheels pull, and it is home before anybody has noticed.
  orbita: mk({ mass: 1390, wb: 2.63, front: .42, width: 1.78, len: 4.46, r: .322, torque: 338, redline: 6900, idle: 800, launch: 3200, curve: [.52, .74, .94, 1, 1, 1, .97, .92, .84, .70],
    gears: [3.45, 2.12, 1.50, 1.15, .92, .76], final: 3.75, grip: 1.15, drag: .46, brake: 12.4, cgh: .50, turbo: .22, turboUp: 4.2, awd: .40, vector: .35, down: .3, peakF: .135, peakR: .145, fall: .10, rearGrip: 1.06, stab: 3.1, under: .0004, powerOver: .74, selfSteer: .90, lock: .62, iz: .26, rollG: .0062, pitchG: .0052, susK: 92, susC: 11, shift: .16, offroad: .72, offDrag: .06, hp: 225 }),
  // A thousand horsepower and nothing to carry. The air does the holding: brave in the fast corners, careful in the slow ones.
  fly: mk({ mass: 800, wb: 3.56, front: .455, width: 2.0, len: 5.58, r: .360, torque: 530, redline: 12500, idle: 3200, launch: 8200, curve: [.40, .52, .66, .80, .91, .98, 1, 1, .97, .90],
    gears: [3.15, 2.42, 1.96, 1.64, 1.41, 1.24, 1.10, 1.0], final: 5.3, grip: 1.24, traction: 1.45, drag: .98, brake: 21, bias: .58, cgh: .27, hybrid: 120, turbo: .16, turboUp: 5, down: 3.5, aeroF: .45, peakF: .100, peakR: .108, fall: .24, rearGrip: 1.06, stab: 3.6, powerOver: .80, engBrake: 2.2, selfSteer: .62, iz: .23, lock: .42, rollG: .0009, pitchG: .0012, susK: 300, susC: 26, shift: .035, offroad: .34, offDrag: .16, exit: 11, hp: 1004 }),
  // Four point nine tonnes with somewhere to be. Slow to turn, slower to stop, and snow is what it was built to stand on. Whatever it leans on will move.
  pardon: mk({ mass: 4900, wb: 3.30, front: .52, width: 2.36, len: 5.86, r: .490, torque: 3050, redline: 3200, idle: 620, launch: 1500, curve: [.62, .86, 1, 1, .99, .96, .92, .86, .78, .66],
    gears: [5.00, 3.35, 2.32, 1.68, 1.27, 1.0], final: 3.12, grip: 1.105, drag: 2.4, brake: 11.0, cgh: .98, turbo: .46, turboUp: 1.7, awd: .46, vector: .5, peakF: .160, peakR: .175, fall: .05, rearGrip: 1.05, stab: 2.9, under: .0003, powerOver: .80, selfSteer: .95, lock: .72, engBrake: 1.6, iz: .20, rollG: .0165, pitchG: .0118, susK: 28, susC: 4.4, shift: .30, offroad: .94, offDrag: .018, wade: .45, snow: 1.08, hp: 850 }),
}
