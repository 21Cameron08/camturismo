# How a car or a track gets made

Read this before starting any car or track, and tick it off as you go. It exists so that no step depends on anybody's memory.

## Before building
1. Say back what was asked for. If there are reference pictures, list what must be kept (shape, colours, layout, details) and what must go (every real name, badge and sponsor).
2. Read how the last car or track was wired in, and list the files it touched.
3. Decide what makes this one different to drive from everything already there. If nothing does, think again.

## Building a car
1. Model it in Blender (`blender/cars/<id>.py`), then `python blender/build.py <id> --export` and `node tools/assets.mjs <id>`.
2. **First look:** front, back, both sides, above, close up, beside the reference picture. Fix.
3. Wire it in: marque, history, handling, sound and horn, colours, three editions with their owners, liveries, races, a house call, catalogue pictures, posters. Its places in the walk-through museum and garage make themselves. A **new marque** also needs a name for its room (`wing` in `brands.js`) and a keepsake: the object in `blender/halls/furniture.py`, its caption in `src/data/keepsakes.js`. The **paint shop** needs its list of parts in `PARTS` (`src/data/paint.js`), then `node tools/views.mjs <id>` for the camera; a material shared by two unrelated things goes into `SPLIT`. A **sixth model** for one marque needs a longer room baked in `blender/halls/museum.py`.
4. **Second check of the model:** every angle again after the fixes, both sides (a fault can be on one side only), the light version rivals use, boot and cabin, lettering that reads the right way round on both sides.
5. **Second check in the game**, which finds what the model view hides:
   - all four cameras while moving: chase, far, **bonnet** and **driver's seat**. Is the road clear? Is the steering wheel there? Any gaps, jagged edges, blank dials, insides of things showing?
   - every track, wet and dark as well as dry; tyres on the ground, not in it
   - all three editions and all colours in the hall
   - the paint shop: open every part, paint it in something loud, and see that it is the part it says and that the camera shows it
   - Museum, Turismo and mobile mode: dealership, story, garage, race display
   - on foot, in the walk-through museum and garage: does it fit its place, can you walk past it, how does it look from the driver's seat
   - engine and horn: level against the other cars, no clipping
   - the offline file with the network cut, once as a new player and once with an old save

## Building a track
1. Lay out the lap, drive it with the automatic drivers before dressing it, then model it (`blender/tracks/<id>.py`).
2. First look round the whole lap, from the air and from the road, in every weather it has. Fix.
3. Wire it in: light, sound, crowd, signs, races, time trials, posters, world map, history.
4. Second check: whole lap again in all cameras and weathers; signs readable and the right way round; headlight glare on the grid; every car gets round without falling off or through; tyres on the ground; the other tracks still look as they did.

## Before it goes live
- All tests pass (`node --test test/*.test.mjs`). If one fails, say so.
- When something old is touched, take pictures before and after and compare them. Nothing the owner did not ask for may change.
- Nothing private or secret in the repository: it is public.
- Every push goes straight to the live site, so push finished work only, once.

## What the owner has decided
- Cars: every one distinct, a car for everyone, from plain everyday ones to mad ones. "Standard, basic, nothing crazy" is a real request too.
- Wacky cars are real cars, never toys: a model made of toy bricks became a proper Grand Prix car.
- From a reference picture: keep the colours and everything else, lose only the real branding.
- The museum is the default look. Turismo is a style in Settings, mobile mode is a switch in Settings. Nothing is ever lost, only added.
- You can walk round your cars: a museum in the Museum style, a garage in the Turismo style. They fill up as the collection grows.
- The paint shop changes looks only and is expensive on purpose, so that the colours at the dealership still matter. Base cars only: works editions and Legends stay as they are.
- Handling sits between a simulator and an arcade game: serious to look at, forgiving to drive, and smooth.
- A question gets an answer, not a change. "Hypothetically" means nothing gets built.

## Shelved, not forgotten
- Body kits and other changes to the shape of a car. Colours and materials have their shop.
- Calming how much the everyday cars lean in corners.
- Suggested, not taken up yet: championships, tracks that open one at a time, rivals, a story chapter for every car, a British sports car, a luxury off-roader, more tracks.
