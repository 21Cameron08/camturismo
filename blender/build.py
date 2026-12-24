"""Build cars. python blender/build.py hachi --review f34,side | python blender/build.py hachi --export"""
import argparse, importlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import car as kc, studio as st

ap = argparse.ArgumentParser()
ap.add_argument("car"); ap.add_argument("--review", default=""); ap.add_argument("--export", action="store_true")
ap.add_argument("--low", action="store_true", help="review the race LOD"); ap.add_argument("--out", default=os.path.join(kc.ROOT, "blender", "_renders"))
ap.add_argument("--res", default="800x450"); ap.add_argument("--spp", type=int, default=16); ap.add_argument("--cols", type=int, default=2); ap.add_argument("--roof", default="down", choices=["up", "down"], help="cars with a folding roof")
ap.add_argument("--pop", action="store_true", help="pop-up lamps raised")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
mod = importlib.import_module("cars." + a.car)
if a.review:
    st.clear(); t = time.time(); c = mod.build(not a.low)
    print("built", a.car, "tris", c.tris(), "in", round(time.time() - t, 1), "s")
    res = tuple(int(v) for v in a.res.split("x"))
    if "eye" in a.review:  # the driver's own view, as in the cockpit camera
        from kit import studio
        e = c.meta["eye"]; studio.VIEWS["eye"] = (tuple(e), (e[0] + 4, e[1], e[2] - .16), 16.8)
    print(kc.review(c, a.out, a.car + ("_low" if a.low else "") + ("_up" if a.roof == "up" else "") + ("_pop" if a.pop else ""), a.review.split(","), roof=a.roof, pop=a.pop, res=res, samples=a.spp, cols=a.cols))
if a.export:
    out = os.path.join(kc.ROOT, "blender", "_export")
    for tag, hero in (("", True), (".low", False)):
        st.clear(); c = mod.build(hero); t = time.time()
        p = kc.export(c, os.path.join(out, a.car + tag + ".glb"), 26 if hero else 14)
        print(a.car + tag, "tris", c.tris(), "size", os.path.getsize(p) // 1024, "KB", round(time.time() - t, 1), "s")
    json.dump(mod.META, open(os.path.join(out, a.car + ".json"), "w"), indent=1)
