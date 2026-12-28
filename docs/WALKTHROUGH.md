# Walk-through museum and garage: where this stands

The owner asked for a place to walk round and look at the cars: a museum in the Museum style, a garage in the Turismo style. **Not in the game yet.** No page or button leads to it, and nothing in the player's build uses it. It can only be seen on the dev server, through `window.stroll` in `src/dev.js`.

## Made
- `blender/halls/`: both buildings with their baked light (`museum.py`, `garage.py`, `shell.py`), furniture and one keepsake per marque (`furniture.py`), six visitors (`people.py`). Exports are in `public/assets`.
- `src/game/plan.js` where everything stands and how to walk there, `src/game/walk.js` the walk itself, `src/render/gallery.js` and `garage.js` the two places, `crowd.js` the visitors, `furniture.js`, `building.js`, `src/data/keepsakes.js` the captions.
- `carkit.js`, `livery.js`, `assets.js` can load a car a little at a time and let go of it again. Existing pages were compared with the version before: identical.

## Left
1. Final light bake. The museum is at 40 samples and the garage at 8, both still blotchy. `clean()` in `shell.py` uses `pyoidn` when it is installed, and has not been tried yet. Around 72 samples or more: `python blender/halls/museum.py 72 room4`, and so on for each part, then `node tools/assets.mjs museum garage`.
2. Look again at: note stands that hide the next car, cups at the edge of their case, shadows under the cars, the night theme (rooms seen from the arms are very dark), helmets, visitors while they walk.
3. The page itself: a button on The Hall and on the Turismo garage page, keyboard, controller and touch, captions, a panel for each car, floor plan, sitting in a car.
4. The second check from `WORKFLOW.md`, with 1, 8 and all cars, both styles, mobile mode, the offline file with a new and an old save, and smoothness.
5. Tests for `plan.js`: every place can be reached, every exhibit has a place, every marque has a keepsake.
6. `src/data/stories.js`: the letter says "Twenty-nine of the ones I sold" (thirty-three), the epilogue says "The thirty-third is still out" (thirty-fourth).
