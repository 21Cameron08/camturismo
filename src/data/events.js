// Race days. cap = highest CP admitted; only = restriction; field = who turns up.
const ALL = ['hachi', 'hellbender', 'seigusti', 'approach']
export const TIERS_E = [
  { name: 'Sunday Drivers', need: 0, note: 'Open to anyone with a car and a free morning.' },
  { name: 'Club Meetings', need: 2, note: 'Opens after two podiums. Blazers are worn.' },
  { name: 'National', need: 6, note: 'Opens after six podiums. The blazers are ironed.' },
  { name: 'Grand Occasions', need: 11, note: 'Opens after eleven podiums. Somebody brings a trumpet.' },
]
export const EVENTS = [
  { id: 'sunday', tier: 0, name: 'The Sunday Cup', track: 'kiefernring', weather: 'golden', laps: 2, cap: 455, prize: 7000, field: { m: ALL.slice(0, 3), cp: [375, 420], skill: [.60, .80] }, blurb: 'Two laps through the pines before lunch. The trophy is a casserole dish, and it is used.' },
  { id: 'lanterns', tier: 0, name: 'Lantern Street', track: 'yorugawa', weather: 'dry_night', laps: 2, cap: 455, prize: 8000, field: { m: ALL.slice(0, 3), cp: [380, 425], skill: [.62, .81] }, blurb: 'The river district closes its roads one evening a month. The noodle shops do not close at all.' },
  { id: 'mist', tier: 0, name: 'Early Risers', track: 'kiefernring', weather: 'mist', laps: 2, cap: 455, prize: 8000, field: { m: ALL.slice(0, 3), cp: [385, 430], skill: [.64, .82] }, blurb: 'Held at an hour chosen by the oldest member. The fog is considered part of the course.' },
  { id: 'umbrella', tier: 1, name: 'The Umbrella Trophy', track: 'yorugawa', weather: 'neon', laps: 2, cap: 510, prize: 16000, field: { m: ALL, cp: [440, 495], skill: [.76, .90] }, blurb: 'Run only if it is raining. It is raining.' },
  { id: 'corner74', tier: 1, name: 'Mori Memorial', track: 'kiefernring', weather: 'golden', laps: 3, cap: 560, only: { brand: 'kazehaya' }, prize: 17000, field: { m: ['hachi'], cp: [410, 480], skill: [.80, .93] }, blurb: 'Hachis only. Mori Aiko is alive and well and attends every year. She asked for the name herself, to see who would come.' },
  { id: 'plenty', tier: 1, name: 'The Plenty 440', track: 'kiefernring', weather: 'noon', laps: 3, cap: 580, only: { brand: 'holloway' }, prize: 18000, field: { m: ['hellbender'], cp: [430, 505], skill: [.78, .92] }, blurb: 'Holloways only. There is a tyre fund, and by the second lap everyone has applied.' },
  { id: 'working', tier: 1, name: 'Working Vehicles Cup', track: 'yorugawa', weather: 'dry_night', laps: 2, cap: 560, only: { brands: ['mortimer', 'dolcevia'] }, prize: 20000, field: { m: ['approach', 'seigusti'], cp: [450, 510], skill: [.78, .91] }, blurb: 'For vehicles with somewhere to be. Hearses and ice cream vans have shared the grid since a scheduling error in 1980.' },
  { id: 'harvest', tier: 1, name: 'Harvest Run', track: 'kiefernring', weather: 'noon', laps: 3, cap: 510, prize: 18000, field: { m: ALL, cp: [450, 505], skill: [.78, .91] }, blurb: 'First prize was once a pig. The pig is now the club president.' },
  { id: 'eberstal', tier: 2, name: 'Eberstal Inspection', track: 'kiefernring', weather: 'mist', laps: 3, cap: 700, only: { brand: 'vossberg' }, prize: 62000, field: { m: ['keiler'], cp: [550, 620], skill: [.80, .93] }, blurb: 'Keilers only. All cars are examined before the start and all are failed. The race then proceeds.' },
  { id: 'national', tier: 2, name: 'Pine National', track: 'kiefernring', weather: 'golden', laps: 3, cap: 635, prize: 58000, field: { m: ['keiler', 'keiler', 'approach', 'hellbender', 'hachi', 'seigusti'], cp: [535, 615], skill: [.80, .93] }, blurb: 'The first event with a timing tower. It has been leaning since 1962, always toward the leader.' },
  { id: 'midnight', tier: 2, name: 'Midnight Express', track: 'yorugawa', weather: 'dry_night', laps: 3, cap: 635, prize: 60000, field: { m: ['keiler', 'keiler', 'hachi', 'seigusti', 'approach', 'hellbender'], cp: [540, 620], skill: [.80, .93] }, blurb: 'Starts at 23:59 so that it can finish tomorrow.' },
  { id: 'downpour', tier: 2, name: 'Typhoon Holiday', track: 'yorugawa', weather: 'neon', laps: 3, cap: 635, prize: 64000, field: { m: ['keiler', 'seigusti', 'keiler', 'approach', 'hachi'], cp: [545, 625], skill: [.80, .93] }, blurb: 'Schools and offices are shut for the weather. The circuit takes a different view.' },
  { id: 'procession', tier: 2, name: 'The Procession', track: 'kiefernring', weather: 'mist', laps: 2, cap: 640, only: { brand: 'mortimer' }, prize: 56000, field: { m: ['approach'], cp: [470, 550], skill: [.80, .93] }, blurb: 'Twelve jet hearses, two laps, one minute of silence beforehand. It is not followed by another.' },
  { id: 'gelato', tier: 2, name: 'Targa Sannita Revival', track: 'kiefernring', weather: 'noon', laps: 3, cap: 640, only: { brand: 'dolcevia' }, prize: 56000, field: { m: ['seigusti'], cp: [460, 545], skill: [.80, .93] }, blurb: 'Dolcevias only. Stopping to serve is permitted and, in the opinion of the stewards, encouraged.' },
  { id: 'concerto', tier: 3, name: 'Concerto for Twelve', track: 'yorugawa', weather: 'dry_night', laps: 3, cap: 960, only: { brand: 'valtorre' }, prize: 170000, field: { m: ['tempesta'], cp: [780, 870], skill: [.80, .94] }, blurb: 'Tempestas only. The windows along the river are opened specially.' },
  { id: 'grandpine', tier: 3, name: 'Grand Prix of the Pines', track: 'kiefernring', weather: 'golden', laps: 4, cap: 960, prize: 180000, field: { m: ['tempesta', 'tempesta', 'keiler'], cp: [700, 860], skill: [.82, .95] }, blurb: 'Four laps. The trees have been given numbered seats.' },
  { id: 'storm', tier: 3, name: 'Eleven Seconds', track: 'yorugawa', weather: 'neon', laps: 4, cap: 960, prize: 190000, field: { m: ['tempesta', 'keiler', 'tempesta'], cp: [710, 870], skill: [.82, .95] }, blurb: 'Named for the margin by which Vossberg lost at Eberstal. The mother of seven is guest of honour.' },
  { id: 'menagerie', tier: 3, name: 'The Menagerie', track: 'kiefernring', weather: 'noon', laps: 3, cap: 700, prize: 150000, field: { m: ['hachi', 'hellbender', 'keiler', 'approach', 'seigusti'], cp: [590, 680], skill: [.84, .95] }, blurb: 'One of everything, prepared by people who should have stopped earlier.' },
  { id: 'cam', tier: 3, name: 'The Cam Turismo', track: 'yorugawa', weather: 'neon', laps: 5, cap: 1000, prize: 320000, field: { m: ['tempesta', 'tempesta', 'keiler', 'tempesta'], cp: [760, 920], skill: [.86, .97] }, blurb: 'Your great-aunt founded it in 1961, won it twice, and disqualified herself once for enjoying it too much.' },
]
// Each marque lends you a car and asks one thing of it. Best flying lap of three.
export const CALLS = [
  { id: 'call.kazehaya', car: 'hachi', name: 'Paper Round', track: 'kiefernring', weather: 'mist', times: [98.5, 102.5, 109], prize: 9000, blurb: 'The Morning Post has 212 subscribers and one of them is awake. Kazehaya will lend you the car. Bring it back smiling.' },
  { id: 'call.dolcevia', car: 'seigusti', name: 'Before It Melts', track: 'kiefernring', weather: 'noon', times: [93.5, 97.5, 104], prize: 10000, blurb: 'Six tubs, one lap, 27 degrees. Ines Dolcevia will be at the line with a thermometer.' },
  { id: 'call.holloway', car: 'hellbender', name: 'Leaving Town', track: 'yorugawa', weather: 'dry_night', times: [115, 120, 128], prize: 11000, blurb: 'Holloway would like to know whether the river district has a corner the Hellbender cannot fill.' },
  { id: 'call.mortimer', car: 'approach', name: 'Never Again Wem', track: 'yorugawa', weather: 'neon', times: [111.5, 116.5, 124], prize: 14000, blurb: 'The service is at eleven. It is ten fifty-eight. There is a level crossing.' },
  { id: 'call.vossberg', car: 'keiler', name: 'Time for Consideration', track: 'kiefernring', weather: 'golden', times: [84.5, 88.5, 95], prize: 22000, blurb: 'Dr. Vossberg will observe one lap. She has asked that you not wave.' },
  { id: 'call.valtorre', car: 'tempesta', name: 'The Overture', track: 'kiefernring', weather: 'golden', times: [70, 74, 80], prize: 40000, blurb: 'Sixty-eight seconds, D minor. The orchestra has been told to follow you, whatever happens.' },
]
export const EV = Object.fromEntries([...EVENTS, ...CALLS].map(e => [e.id, e]))
export const isCall = e => !!e.times
export const SHARE = [1, .70, .55, .43, .35, .29, .24, .20, .17, .14, .12, .10]
export const TRACKS = {
  kiefernring: { name: 'Kiefernring', where: 'Black Forest, Germany', km: 4.05, blurb: 'Laid out by Vossberg in 1968 along forestry tracks, a stream and one boar. Fast, cambered and shut in by pines.', dry: 'Cresting woodland circuit' },
  yorugawa: { name: 'Yorugawa Loop', where: 'River district, Japan', km: 3.99, blurb: 'Harbour bridge, market street, tunnel. The road was designed for trams, whose drivers still have opinions about the third corner.', dry: 'Street circuit by night' },
}
export const WX = { golden: 'Late sun', mist: 'Morning mist', noon: 'Clear noon', neon: 'Rain, night', dry_night: 'Dry, night' }
// Regulars. style shifts skill, wander and how hard they defend; love = favourite marque.
export const DRIVERS = [
  ['K. Endo', 'hachi', .05, 'Retired postman. Knows where everyone lives.'], ['L. Spake', 'hellbender', .06, 'Former caterer, former stuntwoman, current problem.'], ['U. Brandt', 'keiler', .05, 'Co-driver by trade. Reads the corners aloud to nobody.'], ['Sister Agnes', 'approach', .02, 'Has clearance.'],
  ['G. Ferrante', 'tempesta', .04, 'Second in the Six Hours. Has not let it go.'], ['Chiara B.', 'seigusti', .05, 'Brings her own spoon.'], ['D. Purcell Jr.', 'hellbender', .0, 'The sheriff\'s son. Never exceeds what he can deny.'], ['O. Dolcevia III', 'seigusti', .01, 'Taking a delivery, technically.'],
  ['Dr. H. Zahn', 'keiler', .03, 'The dentist. Apologises when overtaking.'], ['Rev. Tully', 'hellbender', -.03, 'Drives as he preaches: at length.'], ['M. Aoki', 'hachi', .03, 'Test driver, corner 74 department.'], ['W. Mortimer-Hale', 'approach', .04, 'Great-niece of Constance. Early for everything.'],
  ['P. Lindqvist', 'keiler', -.02, 'Counts trees for a living.'], ['F. Obata', 'hachi', -.01, 'Piano tuner to the works.'], ['Il Maestro', 'tempesta', .02, 'Conducts with the free hand.'], ['B. Okafor', 'tempesta', .05, 'Quiet. Quick. Leaves before the photographs.'],
  ['J. Whitlock', 'approach', -.02, 'Organist at Wem.'], ['T. Marsh', 'seigusti', -.02, 'Allergic to hazelnut. Drives faster near it.'],
]
