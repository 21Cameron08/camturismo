# Cam Turismo

A racing and car-collecting game for the browser. You inherit your great-aunt Cam's motor museum. It is empty. Race, buy, and fill it again, fourteen marques and seventy-eight exhibits, including the twenty-six cars she sold and would like to see home.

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
npm run assets                       # compress into public/assets
npm run pictures                     # catalogue cut-outs and posters, with `npm run dev` running
```

## Where things live

- `blender/kit` modelling toolkit, `blender/cars`, `blender/tracks`
- `src/sim` driving physics, AI and track geometry, free of any graphics
- `src/game` economy, auctions, races, the hall
- `src/render` materials, lighting, weather, effects
- `src/data` every car, marque, event and story
- `src/ui` screens and race display
- `docs/DESIGN.md` why it is the way it is
