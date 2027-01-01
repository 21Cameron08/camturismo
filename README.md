# Cam Turismo

A racing and car-collecting game for the browser. You inherit your great-aunt Cam's motor museum. It is empty. Race, buy, and fill it again, eighteen marques and a hundred and five exhibits, including the thirty-five cars she sold and would like to see home.

## Play

Open **`dist/Cam Turismo.html`** by double-click after a build. It is one file with everything inside: no server and no connection needed. Use a current Chrome, Edge, Firefox or Safari. Progress saves itself in that browser; Settings can copy it to another.

| | Keyboard | Controller |
|---|---|---|
| Accelerate, brake | Up and Down, or W and S | Right and left trigger |
| Steer | Left and Right, or A and D | Left stick |
| Handbrake | Space | A or Cross |
| Camera, look back | C, B | Y or Triangle, right stick |
| Gears (manual) | E, Q | Bumpers |
| Horn | H | X or Square |
| Back to the road | R | View or Share |
| Pause | Escape | Menu or Options |

**Two styles, one game.** Settings, Style: *Museum* (the default) or *Turismo*, a dark studio with a main menu. Same save, cars, races and stories. In Turismo, Settings also offers the main menu as your garage or as a map of the circuits.

**Walk round your cars.** The first tile in your row of cars. In Museum style it opens the museum on foot: a room for every marque, more of them as you collect, and visitors. In Turismo it opens your garage. Walk with W A S D or the left stick, look with the mouse or the right stick, Enter for a car's card, E and Q for the next and the last one, M for the plan, H for the horn. You can sit in every car.

**Colour & Material.** The paint shop, a tab of its own in both styles. Every part of every standard car you own, in any colour you can mix, under a name you give it: gloss, satin, matte, metallic, pearl, candy, colour-shift, chrome, carbon, brushed aluminium, copper, raw steel, enamel, lacquered wood, and leather, suede, cloth or tartan indoors. Look at it in the hall, in the sun, in the rain and under neon before you pay. It is expensive, so the colour you order at the dealership still matters. Works editions and Legends are not repainted.

**On a phone.** Settings, Mobile mode: *On*. It is off until you switch it on; the game never decides by itself. Tilt the phone like a steering wheel, accelerate with the right pedal, brake with the left. Every page and the race display are laid out again for a small screen, in either style. Tilt needs the page to come from a secure address (https), and an iPhone asks once for permission. Without tilt there are two arrows instead. The setting belongs to the device: a save carried over from another one does not change it.

If it feels slow, choose Medium or Low under Settings, Picture. Automatic steps down by itself.

## Build

```bash
npm install
npm run dev      # http://127.0.0.1:5173
npm test         # rules of the economy, and full simulated 12-car races
npm run build    # dist/ and the single offline file
```

## Remake the models

Every car, prop and track is a Python script for Blender 5.3.

```bash
pip install bpy==5.3.1 shapely scipy
python blender/build.py hachi --export            # one car from blender/cars
(cd blender && python -m tracks.stillwald)        # one track from blender/tracks
(cd blender && python -m tracks.props)            # trees, houses, boats, crowds
python blender/halls/museum.py 64 room3          # light for one part of the walk-through museum (garage.py for the garage)
npm run assets                       # compress into public/assets
npm run pictures                     # catalogue cut-outs and posters, with `npm run dev` running
```

## Where things live

- `blender/kit` modelling toolkit, `blender/cars`, `blender/tracks`, `blender/halls` the walk-through museum and garage
- `src/sim` driving physics, AI and track geometry, free of any graphics
- `src/game` economy, auctions, races, the hall, walking round
- `src/render` materials, lighting, weather, effects
- `src/data` every car, marque, event and story
- `src/ui` screens and race display
- `tools` prepares models, pictures and the paint shop's camera (`node tools/views.mjs`), and packs the single file
- `docs/DESIGN.md` why it is the way it is
