# Cam Turismo design notes

**Pitch:** You inherit an empty motor museum. Race to fund it, buy cars from eighteen invented marques, and fill the hall. Every car is an exhibit with a history.

**Feel:** between simulator and arcade. Real weight transfer, grip limits and drivetrain differences; generous slides, automatic counter-steer help, no spins from one mistake.

**Identity ("Collector's Museum"):** bright gallery, painted feature walls in each brand's colour, white placards, black ink, large Bodoni display type, Archivo for data. Race HUD reads like exhibit captions. Showroom + race display are swappable themes; Museum is the first.

**Second identity ("Turismo", Settings, Style):** a dark glossy studio lit from the horizon in the brand's colour, Archivo set wide, one accent (headlamp yellow, `#ffc53d`) that always means "selected" or "rating". Main menu is the active car over six tiles; the alternative is a night model of the world built from the real circuit files. It is only ever added on top: the museum is the default, and both share save, rules, screens and lore. Code: `src/ui/turismo.js`, `src/ui/turismo.css` (tested so it cannot touch the museum), `src/render/studio.js`, `src/render/worldmap.js`. After changing a circuit, run `node tools/worldmap.mjs`.

**Owner answers (Dec 2026):** laptop with keyboard and controller, offline. No deadline. Invented brands with clear nods. Few cars, top quality first. Straight-faced absurd tone. Rotating used lot, legends auction, brand loyalty. Forest circuit and neon city first.

## The thirty-five cars
| id | Marque | Model | Archetype | Drive |
|---|---|---|---|---|
| hachi | Kazehaya (Japan) | Hachi GT '86 | light twin-cam hatch, pop-up lamps | FR |
| hellbender | Holloway (USA) | Hellbender 440 '69 | long-hood muscle fastback | FR |
| keiler | Vossberg (Germany) | Keiler S '85 | Group B turbo box | 4WD |
| tempesta | Valtorre (Italy) | Tempesta Undici '21 | mid-engine hypercar | MR |
| approach | Mortimer & Daughters (England) | Final Approach '74 | jet-powered hearse | jet |
| seigusti | Dolcevia (Italy) | Sei Gusti '78 | six-wheeled ice cream van | 6WD |
| poules | Cocotte (France) | Deux Poules Sport '68 | farm economy car by a casserole foundry | FF |
| perihel | Kometa (Czech Republic) | Perihel 99 '99 | rear-engined, finned eclipse chaser | RR |
| loyly | Kiuas (Finland) | Löyly 100 '85 | steam rally truck with a sauna | 4WD |
| wren | Corrigan (Ireland) | Wren 1600 '65 | open two-seater by an umbrella works, no roof | FR |
| lagom | Hemvik (Sweden) | Lagom 2.3 T '92 | turbo family estate drawn round a wardrobe, with dog | 4WD |
| huitjours | Aubrecht (Switzerland) | Huit Jours '36 | clockwork grand tourer by watchmakers | FR |
| yon | Kazehaya (Japan) | Yon '78 | tiny cab-over farm pickup with a cargo of cabbages | RR |
| notturno | Valtorre (Italy) | Notturno '62 | front-engined V12 grand tourer, tuned to get a child to sleep | FR |
| homestead | Holloway (USA) | Homestead 440 '66 | clapboard house with a front porch and the Hellbender's engine | FR |
| frischling | Vossberg (Germany) | Frischling 16S '83 | three-door hot hatch, pine cone for a gear knob | FF |
| coppetta | Dolcevia (Italy) | Coppetta 600 '64 | tiny rear-engined Italian city car, cheapest car in the game | RR |
| rook | Corrigan (Ireland) | Rook 1600 '73 | small two-door rear-drive saloon, gutters on the roof | FR |
| follower | Mortimer & Daughters (England) | Follower 4.2 '76 | big soft six-cylinder saloon for the mourners | FR |
| orbita | Kometa (Czech Republic) | Orbita 1.8 T '03 | modern turbo family saloon and taxi, engine at the back | 4WD |
| bache | Vossberg (Germany) | Bache '56 | amphibious four-wheel drive with a folding propeller, spare wheel on the bow | 4WD |
| cicada | Holloway (USA) | Cicada 302 '70 | small high-revving V8 pony car, on sale for six weeks every seventeen years | FR |
| nana | Kazehaya (Japan) | Nana RT '93 | rounded twin-turbo rotary coupé, pop-up lamps, seven round tail lamps | FR |
| fly | McKelvie (New Zealand) | Fly MK25 '25 | current open-wheel Grand Prix car by a team on a sheep station, halo, full set of invented sponsors | MR |
| pardon | Tremblay-Ross (Canada) | Pardon '94 | armoured four-door pickup with a gun on the roof, here for avalanche control: says pardon, then fires a blank | 4WD |
| uberlaufer | Vossberg (Germany) | Überläufer '76 | wide-arched rear-engined turbo racing coupé in the colours of an olive oil tin | RR |
| standard | Holloway (USA) | Standard '92 | ordinary full-size two-tone pickup with a V8, sold as the unit it is named after | FR |
| foehn | Zgraggen (Switzerland) | Föhn '22 | mid-engined two-seater by a maker of tunnel fans, held down by one | MR |
| boon | Achim (South Korea) | Boon '18 | electric four-door saloon by a maker of rice cookers, never switched off, only on Keep Warm | 4WD |
| waldmann | Krummbein (Germany) | Waldmann '72 | four-door saloon drawn round a sleeping dachshund; the tail is the boot lid and does not close; the tyres say herro | FR |
| bonjour | Tremblay-Ross (Canada) | Bonjour '73 | upright two-door 4x4 with a horn that says good morning, nine mugs and a pot of coffee on the dash | 4WD |
| nastan | Hemvik (Sweden) | Nästan '96 | open two-seater in birch plywood that comes flat in nine parcels, with one screw left over | FR |
| ciguena | Valdeoro (Spain) | Cigüeña '21 | mid-engined V12 two-seater standing on wheels over a metre high | 4WD |
| san | Kazehaya (Japan) | San '22 | the ordinary modern one: a compact hybrid crossover, the most common car in the country, which nobody can remember seeing | 4WD |
| rotte | Vossberg (Germany) | Rotte '19 | the ordinary long-distance saloon: four doors, a diesel, grey, and a nodding piglet in the back window | RWD |

`frischling`, `coppetta`, `rook`, `follower` and `orbita` are the ordinary ones, on purpose: each is the everyday car of a marque that until then sold only one strange thing. Their shared fittings (chrome bands, round lamps, wipers, lettering) are in `blender/kit/trim.py`.

Three of them bend the rules of the simulation. `approach` has a turbine that spools (`jet`). `loyly` has one gear and a boiler: `steam` is how much pull it loses when empty, `use` how fast full throttle drains it, `fill` how fast a lift refills it. The dial shows bar instead of a gear. `huitjours` has one gear and a mainspring: `spring` is how much pull it loses when run down, `use` how fast full throttle lets it down, `wind` how much braking puts back, `coast` the little that lifting off does. The dial shows days left. Its key, wheels and balance are separate `spin_` nodes that turn with it.

`fly` lives on air: `down` presses it to the road with more than its own weight from about 180 km/h, so fast corners are the easy ones and hairpins are the hard ones. `traction` lets its slicks push harder than they corner; every other car keeps it at 1. All sponsors on it are businesses that exist elsewhere in the game or were invented for it, in `sponsors()` in `src/render/livery.js`. A race may have its own picture: a key with the race's id in `posters.json` wins over the one for track and weather.

`pardon` weighs 4.9 tonnes, so it pushes whatever it meets. `snow` is the share of the grip lost to snow that a car gets back; above 1 a car holds the snow better than the road, which is true of this one and of the `bonjour` only. The horn is in two parts: `say()` in `src/core/audio.js` speaks one word through a loudspeaker (the legend says a different one), and 1.8 seconds after the button `fire()` in `src/game/race.js` sets off the flash, the smoke, the recoil and, on snow, whatever nine trees were holding. The turret is a `spin_` node of kind `aim` and looks into the bend.

`uberlaufer` carries 61 per cent of its weight on the back wheels and has the largest turbocharger lag of any car (`turbo` .64). It leaves corners harder than anything in its class (`rearGrip`, `traction` just over 1) and swings if the driver lifts in one (`iz`). Its reference was a set of photographs: the layout of the paint is kept, every real name is not. The oil (Frantoro) and the tyres (Gutentag Elster) are invented. `SWEEP` in `src/render/livery.js` is the line of the shoulder stripe, sampled from the Blender surface, so that the stripe follows the body from the headlamp to the tail lamp.

`standard` is an ordinary truck and is meant to stay one: nothing on it does anything a truck does not do. It leans, it lets go slowly and it says so first (`peakR`, `fall`), and grass costs it little (`offroad`). The strangeness is all in the papers. `bed` in its META keeps the livery off the inner walls of the bed (`uv()` in `blender/kit/car.py`). The works edition is painted as a folding rule, true to scale from the front bumper; the doors on the legend are drawn by a seeded generator, so they are the same street every time.

`foehn` is held down by a fan and not by speed: `fan` is its pull in newtons, the same at any speed, and `fanF` the share of it on the front wheels. The pull depends on what is under the skirt (`seal` in `src/sim/vehicle.js`: a road 1, a kerb .78, anything else .30, in the air 0), and it takes a moment to go and to come back. So it is quickest in hairpins and in rain, slower than the winged cars in fast bends, and it leaves on grass. The pitch of the fan follows `seal`, so the driver can hear it. `spin_` kind `fan` turns the blades slowly enough to be seen and lets a disc of streaks do the rest. `lid` in its META paints the canopy from above, and `src/render/hull.js` holds the skin of the body, so that a livery can be drawn flat and laid over the shoulder without a step.

`ciguena` is as tall as it looks: a centre of gravity at .92 m, so it leans, squats and dives further than any other fast car, on soft springs and long travel. In return the 1.14 m wheels roll over what stops the others: `offroad` .95 and `offDrag` .014, so kerbs, grass, snow and standing water cost it little. It is quick on bad ground and in bad weather, and gives time away in fast bends. The spots of the Lunares are painted from a list of places on the body (`SPOT` in `src/render/livery.js`), each kept to a panel that faces one way, so that no spot breaks where two sheets meet.

`boon` is the electric one: one gear, the hardest launch of anything on four wheels here, and almost no sound. `volt` is the share of its pull that it loses when the battery is hot, `knee` how full the reserve has to be for all of it, `use` how fast full throttle warms the battery, `cool` what lifting off gives back and `regen` what the brakes do. So it wins the start, fades on a long straight, and comes back to whoever lifts early and brakes long. The dial says Cook or Warm and a percentage. The valve on the rear deck (`spin_` kind `valve`) sits still when the battery is cool and dances when it is hot, with a rattle and a little steam to match. The tune (`cooked()` in `src/core/audio.js`) is played when it is ready before a start, and its last three notes when the battery has recovered. The lamps marked `glow` in its META are never off. The model was drawn after a moon jar: one line runs round the whole body where lid meets pot, and every lamp lies on it. Korean lettering uses small subsets of two open fonts (`blender/fonts`, `src/fonts/hangul-signs.woff2`).

`waldmann` would rather follow than lead. `nose` in the specs is how much harder it pulls on a full scent, and `field.draft()` works the scent out as `v.trail` from 0 to 1: any car up to 70 metres ahead leaves some, one marked `boar` (the four Vossbergs) leaves all of it. The scent builds in half a second or so and fades slowly. It moves the ears and the tail as well (spin kinds `ear` and `tail` in `carkit.js`), and there is a sniff when it is picked up. The body is not lofted like the others: `kit/blob.py` builds it as a distance field, soft lumps added together, and hands back an ordinary closed skin that can be cut for doors and windows. Do not switch on the symmetry option when thinning that skin, as it folds triangles over.

`bonjour` is slow and does not mind where it is. It has mud tyres (`snow` 1.90, `offroad` .96, `offDrag` .012, `wade` .50), so snow, grass and standing water cost it less than anything else at the price; on a dry road an ordinary car walks away from it. The horn plays a chime and says the word (`say()` in `src/core/audio.js`), and the legend, "Bonne Nuit", says the other one. `greet()` in `src/game/race.js` lets the two nearest cars within 45 metres answer with a quiet toot of their own, never more often than every few seconds. `eye` in a model's facts may carry a fourth number, how far the driver looks down: this one sits so high that the wheel would otherwise be out of sight.

`nastan` weighs 495 kg, less than anything else here, and is quick through corners for its price. `wander` in the specs is a small steering drift that starts at about 65 km/h, is full at about 170 and goes away as soon as the car is leaning on its tyres, so it is nervous on a straight and steady in a bend. The drift follows the distance driven and not chance, so a race still replays the same way. The coat hanger on the roll bar and the tag on the hex key are spin kind `hang` in `carkit.js`, a damped pendulum moved by the car's own acceleration. The plywood (`veneer()` and `birch()` in `src/render/livery.js`) is painted and not modelled, so the grain runs the right way on each panel, and the plank lines are part of the picture.

`san` is the car one would see parked in any street, and is meant to look like nothing else than that. It has no gears: `cvt` in the specs is the share of the redline that the engine goes to at full throttle and stays at, and the ratio between `gears[0]` and `tall` is worked out from that and the speed. At walking pace, and when little is asked, the engine is off and the display shows EV instead of D. `keep` is the hand on the elbow: when the car is about to cross the edge of the road the steering turns back a little by itself, for the player only, and it lets go as soon as the driver steers on regardless or the car is well off the road. The front suspension is soft, with damping to match, so the nose goes down when it brakes: that is the bow. After it has gained a place the hazard lamps blink three times, which is how one says thank you on a Japanese road (`thank` in `src/game/race.js`, for every San in the field). It rings its bell once when it sets off. The Japanese on the two special editions is set in a small subset of Rounded M+ (`src/fonts/kana-signs.woff2`, SIL Open Font License).

`rotte` is the other ordinary car: the company saloon in the outside lane. `ruhe` in the specs is the share of the drag it loses once it has gone quiet. `calm` in the vehicle rises while the car is above 130 km/h and the brakes are left alone, and falls at once when they are touched or the car is off the road. The body sits 15 mm lower, the engine and the wind get quieter, the display shows `8 Ruhe`, and the piglet (`kind: 'nod'` in the car kit) lets its head sink. It is worth about half a second a lap to a driver who lifts early. Its horn is the headlamps: the nearest car ahead, within 48 m, moves over to the right on the next straight, once per race each (`give` in the driver). `erlkoenig` is the swirl pattern of a disguised prototype, and there are eleven wild boar in it.

## How it fits together
- **Three editions of every model:** one sold new, one works edition for loyal customers (Keeper tier), one legend that belonged to Cam and only appears at auction. A hundred and five exhibits. A marque may sell more than one model: loyalty is shared by the house, and the dealership shows one tab per car.
- **CP rating** decides which races admit a car. It is fitted to simulated lap times, so tuning moves the number and the stopwatch together.
- **Money loop:** prizes, museum admissions (more and rarer cars draw more visitors), used-lot bargains. Used cars cannot be flipped at a profit.
- **Seven circuits so far:** Kiefernring (forest, 3.42 km: late sun, morning mist, clear noon), Yorugawa Loop (city at night, 3.99 km: dry or rain), Porto Sannita (Ligurian coast, 4.11 km: noon, sunset, first light) Stillwald (Swiss winter forest, 3.94 km: clear frost, snowfall, alpenglow), Bir Tharwan (one enormous room in the Saudi desert, 5.03 km on four levels: midday, afternoon with the doors open, evening), Vaufagne (the Belgian Ardennes, 5.08 km with 105 metres of climb: between showers, rain on the moor only, fog in the valley) and Presque (a Great Lakes city, 1.99 km round the block: high summer, equinox sunset, night after rain).
- **Picture:** Automatic starts High and steps down if frames stay slow.

## Small rules that belong to one car
- **Cabbages (Yon):** the player's Yon starts every race with 24. Contact above 2.2 m/s shakes some off; the rest are paid for at the finish.
- **Slipstream (Homestead):** `tow` in `specs.js` is how much longer a hole a car leaves in the air. A house leaves the best one.
- **Weathervane and rocking chair (Homestead):** `meta.spins` with `kind` `vane` and `rock`; they answer to the airflow and to braking.
- **Bonnet camera:** `meta.hood` moves it where a car has no bonnet to speak of.
- **Folding roof (Bache):** nodes named `roof_up` and `roof_down`; `kit.top(up)` shows one of them. The button is in the garage and at the dealer, and the roof goes up by itself in the rain.
- **Rain (Bache):** `wade` in `specs.js` is the share of the grip lost to rain that a car gets back. It is 0 for every other car.
- **Changing up with the wheels spinning (all cars):** the automatic gearbox changes up when the engine is at the limiter and the road speed is already most of the way there, so a powerful car cannot get stuck in a low gear.

## Porto Sannita
Dolcevia's home town, and the road its founding story is about. One lap, in order: promenade and start line, Porta Marina (town gate), San Gelasio (church square), Limonaia, Curva della Nonna and Terzo Tornante (three hairpins through lemon terraces), Viadotto (nine arches), Belvedere, La Galleria (cliff gallery with open arches), Il Faro (lighthouse), Spiaggia (the beach with no shop; there is now a cart). It climbs from 3 m to 86 m.

- Hills are a smooth surface through anchor heights (`LAND`); the coast is a polyline with a cliff steepness per point (`COAST`). Move a point and the sea, cliffs, quay and beach follow.
- The verge is wider at the bends where a simulated clumsy keyboard driver ran out of road.
- `props_coast.glb` is only loaded here. Houses take their colour per building, and every plant and house has a plain far version.
- Sound follows the road: waves from the side the sea is on, gulls near it, cicadas in the hills, bells near the church, an echo in the gallery.

## Stillwald
A village in the Bernese Oberland with a law against noise. Fresh snow absorbs it, so there is racing from the first fall to the thaw. One lap, in order: lakefront and start line, the village and St. Agatha with its four clocks, two hairpins up through the firs, under the railway viaduct, the covered timber bridge over the gorge, the Schlittelweg (the old sledge run, downhill all the way), and 388 metres of the frozen lake back to the line.

- **Snow (`env: 'alpine'`):** `grips` in `src/game/field.js` gives every car 90% of its dry grip. `snow` in `specs.js` is the share of the loss a car gets back; a car with driven front wheels has .4 unless it names its own, any other car 0. The assisted drivers brake earlier downhill here and nowhere else (`hill` in `Track.profile`).
- The racing line is worn to dark tar, the rest is packed snow, the lake is ice (`ice` in the track file) and the bridge is planks (`gallery`).
- `src/render/alpine.js` holds everything that only winter needs: snow on ground and roofs, shaded and lamp-lit snow from a painted map, falling flakes, the red train and the cable car. `props_alpine.glb` is only loaded here.
- Mountains are part of the track model and stand up to 7 km away, so the camera sees further here than elsewhere.
- Sound: snow under the tyres, a hard hiss on ice, planks on the bridge, cowbells where people stand, one church bell, the train.

## Bir Tharwan
A racing hall 856 metres long in the Eastern Province of Saudi Arabia, and the property of one family. The Tharwans (and Tharwan Petroleum) are invented, like every company in the game. They drilled for water in 1951, 1953 and 1958 and found oil each time; in 1961 they found water, and named the place after that. *Bir* is a well. The lake in the middle is the fourth one. The dhow on it is 31 metres long and the doors are 14, and nobody on the staff will discuss it. The tone is hospitality without limit, never a joke about anybody's country.

One lap, in order: start straight between the stands; Al-Bab, the gate; down to Al-Khazzan, the cistern under the lake, nine metres below the floor; up past the glass front (Al-Zujaj) and along the balcony over it all; Al-Lawlab, a full turn and a half round the family's car tower, dropping from the fourth level; the flowing middle sector on bridges over the garden and the lake; down off Ash-Shurfa, round the garden, up over the start straight on Al-Qantara, and home.

- **It crosses itself twelve times.** Anything that asks "which bit of road is this?" must use the car's own place on the track (`q.i`), never the nearest point on the plan: cameras, mirror, sound, car lighting and `Land.at` all do. Decks clear the road below by at least 8.3 metres. The map in the corner draws the levels in order, lowest and palest first.
- **Light** is baked twice in Blender (`blender/tracks/tharwan.py`, `bake`): how much of the roof each point can see, and how much lamplight reaches it. `src/render/plex.js` mixes the two for the hour (`HOURS`), so one model serves midday, afternoon and evening. Sunlight comes through the roof lattice as a pattern worked out in the shader; in the afternoon it comes through the west front instead. Eyes take a second to get used to the cistern.
- The building is cut into cells, and the hall and the cistern are separate groups: deep in the cistern the hall is not drawn at all, and each way out has its light painted on.
- The big screens show the running order and the cars on the map, once a second (`liveBoard` in `signs.js`).
- The floor is polished and grips like a dry road. The green verge costs a little speed and nothing else.
- `props_plex.glb` is only loaded here. Arabic lettering is Reem Kufi, cut down to the letters used (`src/fonts/kufi-signs.woff2`, licence beside it).
- Sound: a long echo on every engine, fountains, a full house by the stands, a four-note chime, falcons, and drips and a closer echo in the cistern.

## Vaufagne
A river gorge in the Belgian Ardennes and the moor above it. The village, the circuit and everybody in it are invented; the country is not: grey limestone folded like blankets, slate roofs, beech woods in October, and a bog on top that has its own weather. In 1624 a clerk was sent to write down where the rain stops. He walked for eleven days and came back wet down one side. The tone is a parish that takes its paperwork seriously.

One lap, in order: along the river past the old market hall; La Fontaine, a hairpin round the spring; the village street, cobbled, over a hump by the church; down to the mill bridge; Les Vepres, right and left and nothing but sky; L'Allee, seven hundred metres of beeches, uphill; the moor and one long bend round the inn; Les Chevreuils, down through the wood; La Carriere, a hairpin on the floor of a slate quarry; the long descent to the ford; Blanche Roche, between the rock and the water; L'Abribus, a chicane at the bus stop. The number 14 is always parked there. It left four minutes early.

- **Weather belongs to a place.** The track file marks the nodes where it rains (`rain`), `Track.rainK` softens the ends, and each car's grip, spray, skid marks and tyre sound use the value where that car is, so half a field can be on wet road and half on dry. Grip on the moor is 10 % lower; the Bache does not notice. `Mood` in `src/render/ardenne.js` changes the light with the player, and the sky knows whether one is under the shower or looking at it: from the valley there is a dark curtain and a rainbow, from inside a grey lid. In fog the valley is full to the rim and the moor stands in sunshine.
- **The way down is steep**, so opponents brake earlier on falling road here (`hill` in `profile`). The road eases before the ford because heavy cars used to arrive there before their brakes did.
- **Trees:** 9,800. Near ones are drawn in full, but the shadow comes from the simple version, switched on for the shadow pass alone (`World.thrift`); past 240 metres each block of trees is one draw of a single stretched shape.
- Rock faces, the river, the bridge, the fall and the retaining walls are modelled in `blender/tracks/vaufagne.py`; houses, church, mill, castle, inn, chip vans and trees in `ardenne_props.py`. The limestone and slate are the same shader, told apart by how dark they are.
- Sound: the river, always from the side it is on; the fall; wind on the moor; an echo between walls and rock; crows; and the bell, which is cracked and rings two notes at once.

## Presque
A brick and iron city on the Great Lakes, and by some way the shortest circuit: about a minute a lap, so races there have more laps. The name is French for "almost". In 1673 the Sieur de Peu-Pres was sent to find China, got this far, and wrote home that he was close. Everything in Presque is nearly something. The two halves were laid out by two brothers who were not speaking, so the streets miss each other by twenty-four metres at the river and both bridges cross at an angle. The tone is a town that has decided it will do.

One lap, in order: down Ninth Street past the Paragon; right at Division; round the Founder, who stands on a column pointing the way to China; Market Street, four hundred metres under the elevated railway; River Street; over the Upper Bridge, which is open steel grating; the Ramp, down to the wharf; Lower Wharf; the Alley, brick, six metres either side; Kestenbaum's brewery; Ninth and Brewery; and the Lower Bridge back into town.

- **The street grid is a clock.** Ninth Street runs due west, so at the equinox (`equinox`) the sun sets exactly at the end of it and shines the length of the start straight. In high summer (`dogdays`) it stands high enough to fall through the railway and lay the sleepers across Market Street.
- **Light in a street:** `bake` in `src/render/town.js` works out once, on loading, how high the sun reaches above every square metre of town, how much sky can be seen, and what every lamp throws on the ground. Houses, pavements, road and cars all read the same three pictures, so a whole city is lit without a shadow map that would have to cover it. The real shadow map only follows the player.
- **Buildings:** 748 modelled houses in twenty or so kinds stand along the streets that can be seen; behind them 1,590 blocks with windows drawn by the shader. Within forty metres a house is the detailed one, further off each sixty-metre square of town is a single simple mesh.
- **What moves:** two elevated trains that brake for Market & Fourth, wait, and go on (`Life`); steam from the street; traffic lights blinking amber, because nobody decided.
- **Signs** are drawn at loading by `townAtlas` in `src/render/signs.js`: shop boards, neon blades, painted walls that have half worn off, hoardings. All invented.
- The wall beside the road is where the model says it is: the foot of the concrete barrier starts exactly at the limit used by the driving, which the ground test checks.
- Sound: a train overhead that thumps over every joint and squeals on the curve, doors with a two-note chime, a crowd close by, an echo that tightens under the railway and in the alley, tyres that sing on the grating and mutter on brick, and now and then a siren, for somebody else.

## Walking round: the museum and the garage
"Walk round" is the first tile in the row of cars, and a new car offers it too. Same collection, two buildings: Museum style opens the museum, Turismo opens the garage. Nothing is stored for them except which copy of a car is on show (`S.show`), so every save works in both, old ones too.
- **The museum** gives every marque a room in the order in which its first car came home. An unopened room is a closed door in the marque's colour. The two arms grow by a pair of rooms at a time, up to all eighteen. An exhibit you do not own is an outline on the floor and a stand that says where it might be found. Each room has one keepsake that is not a car (`src/data/keepsakes.js`). The empty place in the entrance hall is for the car Cam is out driving. More exhibits bring more visitors; they look round, step aside, and turn their heads at a horn.
- **The garage** gives every car a numbered bay in the order in which it was bought, and opens another section when the last one is full. The car you are driving is on the pad by the window. Lights come on as you walk; trophies fill the shelf.
- **Controls:** W A S D or arrows, mouse to look, Shift to hurry, E and Q for the next and previous car, Enter for its card, M for the floor plan, H for the horn, Escape to leave. Controller: both sticks, bumpers, A, Y, X, B. Phone: left thumb walks, right thumb looks, tap a car or the floor to go there.
- **Files:** `src/game/plan.js` is where everything stands and how to get there, free of graphics and tested on its own (`test/walk.test.mjs` walks to every car). `src/game/walk.js` is the walk, `src/render/gallery.js` and `garage.js` the two places, `crowd.js` the visitors, `src/ui/stroll.js` the pages and controls.
- **Light** is baked in Blender (`blender/halls`), in layers the game can dim separately: sky, lamps, picture lights, one per bay. That is what lets a room stay smooth, and what makes the night theme and the lights that follow you possible. Bake one part with `python blender/halls/museum.py 64 room3`, write the pictures with `mesh` in place of a part, then `node tools/assets.mjs museum garage`. Install `pyoidn` first: it takes the grain out.
- **Memory:** light models from afar, full ones for the nearest three (two on a phone). Cars out of sight are let go again. Leaving keeps the building for 90 seconds; a race throws it out at once.

## Colour & Material: the paint shop
A tab beside the dealerships and the garage, in both styles, and a place on the map. It is expensive on purpose, so that the colour ordered at the dealership goes on mattering.
- **Who gets in:** base cars only. A works edition or a Legend never shows the button, is refused by the rules (`paintable`), and its colours never become swatches.
- **Prices** (`src/game/paint.js`): the body costs a share of the car's list price with a floor: solid colours 40 per cent, at least Cr 25,000; metallic and pearl 55, at least 35,000; candy and colour-shift 80, at least 50,000; a real material 120, at least 75,000. Every other part is 5 to 20 per cent of the car. Nothing is paid until it is confirmed. Another dealership colour costs a full respray; back to how the car was delivered is always free. Paint adds nothing when the car is sold and changes nothing about how it drives.
- **Swatches:** each of the 208 dealership colours goes into the book when you first own a car wearing it. The last forty mixes with a name are kept as well.
- **Parts** (`src/data/paint.js`): what every car is made of, by the names of its Blender materials. Where one material is used for two unrelated things, `SPLIT` and `SILVER` tell them apart when the car is dressed; the models are not touched. A part nobody can see is not for sale.
- **The camera** (`src/data/views.js`) is measured, not guessed: `node tools/views.mjs` looks at every part of a car from sixty-four directions, picks the best one, and prints how much of the picture the part fills. Run it after adding a car or changing `PARTS`; anything under about 0.4 per cent does not belong in the list.
- **Paint** (`src/render/finish.js`) is worked out in the shader: flakes, pearl, candy depth, brush marks, weave, wood grain and age, with no pictures to load. A car without custom paint keeps its old shader and draws exactly as before.
- **What is stored:** `car.wear` (a recipe for each part), `car.was` (the colour it was delivered in), `S.swatches`, `S.mixes`. Everything is checked part by part on loading. Photographs of painted cars are taken in the background and kept beside the save (`cam-turismo.album`); without them the page takes new ones.
- **Light:** the hall, sun, rain and neon (`src/render/lightroom.js`).

## Wheels and the ground
The driving model treats a car as one point on a smooth road; what is drawn is stricter. `src/sim/stance.js` puts every wheel on the ground as it is modelled (`Track.touch`: road, kerbs, and through `Land` the terrain beside them), then lets the body lean inside its suspension travel without reaching the road. It never feeds back into the driving, so lap times do not depend on it. Ground must reach the barrier everywhere: `test/ground.test.mjs` drives every car on every track and fails on a sunken tyre, a body in the road or a hole in the verge.

## What only the driver sees
A car's `inside` list (in its META, exported to its json) is drawn in the driver's seat view and nowhere else: trim on the windscreen pillars, the marks on a white dial. It is there because the inner skin of a cabin pinches out between two windows, which cannot be seen from outside but leaves a gap or a ragged edge from the seat. `eye` is where the driver's head is, `hood` where the bonnet camera stands (along, up); a car with something on its bonnet needs its own.

## Mobile mode
A switch in Settings, off by default, and nothing in the game looks at the device to guess it (`test/mobile.test.mjs` checks both). It lies over either style and leaves nothing behind when it is switched off.
- `src/core/touch.js` turns tilt and thumbs into the same few numbers a controller gives, inside `drive()`. `lean()` works out where up is from the phone's two angles, so it works upright, leaned back and either way round; `level()` makes the way you are holding it straight ahead. No tilt, or permission refused: arrows appear by themselves.
- `src/ui/pads.js` is the pedals and buttons in the race; `src/ui/mobile.css` is the whole layout, scoped to `data-mobile`, sideways first and upright second. The race pauses if the phone is turned upright.
- `App.fit()` measures what a page leaves open and `Hall` puts the car in it.
- `OWN` in `state.js` lists the settings that belong to the device. A pasted save does not touch them.
- On automatic, the picture starts at medium instead of high.

## Running smoothly
- Nothing is prepared during a race. Behind the loading page `render/warm.js` builds every shader and hands every shape and picture on the circuit to the graphics card once, drawn into four pixels. Anything added to a world after that should be in the scene (hidden is fine) before the race starts.
- The player's car is the only one drawn from its full model. In wet roads and polished floors its bodywork is reflected from the light model, and its wheels cast the shadow of the light ones. Compared pixel by pixel, neither shows. Bodywork shadows and reflected wheels stay full, because those do.
- Car windows are two meshes, far panes and near panes. A single transparent double-sided material is rebuilt by three.js twice a frame.
- Automatic picture quality (`render/pace.js`) aims at 60 pictures a second. It lowers sharpness in small steps, checks that each step helped, and puts the full picture back when it did not (a 50 Hz screen, a laptop saving its battery). Each circuit keeps its own step. High, Medium and Low in Settings are never touched by it.

## Next, in rough order
1. More cars, one new marque at a time.
2. More circuits: a desert oval, a hill climb.
3. More halls and race displays: `THEMES` in `src/render/museum.js` and the `data-hall` rules in `src/ui/style.css`.
