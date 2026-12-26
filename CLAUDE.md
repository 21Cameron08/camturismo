# Cam Turismo

**Before starting any car or track, read `docs/WORKFLOW.md` and follow every step. It also holds what the owner has decided and what is shelved.**

Browser racing + car-collecting game (three.js + Vite). Cars, props and tracks are modelled by Blender Python scripts.

## Rules from the owner
- Every car and every track gets built, then **checked over a second time** (render from several angles, look at it, fix what is wrong) before it ships.
- Between sim and arcade: serious presentation, forgiving fun handling. Every car must feel distinct.
- Collecting is the heart of the game: dealership, brand identity, deep lore for every car.
- Invented brands only, with open nods to real archetypes. Wacky cars are treated completely straight-faced.
- Must work offline on a laptop, keyboard or controller.

## Layout
- `blender/kit` modelling toolkit, `blender/cars/*.py` one file per car, `blender/tracks/*.py` one file per track
- `src` game code, `public/assets` exported models, `docs/DESIGN.md` design decisions, `docs/WORKFLOW.md` how things get built and checked
