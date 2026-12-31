"""Cam's museum: a great hall ninety feet long, two arms that grow as rooms are opened, and a room for every marque.

python blender/halls/museum.py [samples] [part ...]   writes blender/_export/museum.glb, museum.json and its light maps
"""
import json
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from halls.shell import *

HX, HZ, HH = 9.0, 13.5, 8.4            # the hall: half across, half along, to the cornice
AX, AP, AH, AV = 4.0, 16.0, 4.9, 6.5   # an arm: half across, one pair of rooms to the next, wall, crown of the vault
DW, DH, WALL = 2.5, 3.9, .8            # a doorway: half across, height, and how thick the wall is
RZ, RH, LAY = 7.6, 5.2, 2.5            # a room: half across, height, half of the lit ceiling
IN, STEP, OUT = 3.9, 8.6, 3.5          # from the door to the first car, from one model to the next, behind the last
MOST = 5                               # models of one marque that a room can hold
depth = lambda n: IN + STEP * n + OUT


def arc(n=17, a=1.15):
    """The vault from +x to -x, without the skylight in the middle."""
    r = (AX ** 2 + (AV - AH) ** 2) / (2 * (AV - AH)); c = AV - r; t0 = np.arcsin(AX / r); t1 = np.arcsin(a / r)
    t = np.linspace(t0, t1, n); return np.c_[r * np.sin(t), c + r * np.cos(t)]


def hall():
    s = Shell("hall"); Q = s.quad; L = 2 * HZ; W = 2 * HX
    Q("Floor", (-HX, 0, HZ), (W, 0, 0), (0, 0, -L), 1.35)
    ox = lambda a, b, c, d: ((a + HX) / W, (b + HX) / W, c / HH, d / HH)
    Q("Wall", (-HX, 0, -HZ), (W, 0, 0), (0, HH, 0), cut=[ox(-AX, AX, 0, AH)]); Q("Wall", (HX, 0, HZ), (-W, 0, 0), (0, HH, 0), cut=[ox(-AX, AX, 0, AH)])
    Q("Wall", (-HX, 0, HZ), (0, 0, -L), (0, HH, 0)); dz = lambda a, b, c, d: ((a + HZ) / L, (b + HZ) / L, c / HH, d / HH)
    Q("Wall", (HX, 0, -HZ), (0, 0, L), (0, HH, 0), cut=[dz(-2.6, 2.6, 0, 3.7), dz(-9.6, -5.2, 1.0, 5.6), dz(5.2, 9.6, 1.0, 5.6)])
    # a flat border, then the well of the rooflight
    a, b, h = 5.6, 10.4, 1.0
    for x0, x1, z0, z1 in ((-HX, HX, -HZ, -b), (-HX, HX, b, HZ), (-HX, -a, -b, b), (a, HX, -b, b)): Q("Ceil", (x0, HH, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0))
    Q("Ceil", (-a, HH, -b), (2 * a, 0, 0), (0, h, 0)); Q("Ceil", (a, HH, b), (-2 * a, 0, 0), (0, h, 0)); Q("Ceil", (-a, HH, b), (0, 0, -2 * b), (0, h, 0)); Q("Ceil", (a, HH, -b), (0, 0, 2 * b), (0, h, 0))
    # the empty place in the middle, and reveals of the windows
    r = np.linspace(0, 2 * np.pi, 65); ring = np.c_[2.9 * np.cos(r), 2.9 * np.sin(r)]
    s.grid("Stone", np.stack([np.c_[ring[:, 0], np.full(65, .0), ring[:, 1]], np.c_[ring[:, 0], np.full(65, .16), ring[:, 1]]]), flip=True)
    k = 8; s.grid("Stone", np.stack([np.c_[ring[:, 0] * q, np.full(65, .16), ring[:, 1] * q] for q in np.linspace(1, .02, k)]), flip=True)
    for z0, z1, y0, y1 in ((-9.6, -5.2, 1.0, 5.6), (5.2, 9.6, 1.0, 5.6)): s.box("Wall", HX, HX + .5, y0, y1, z0, z1, ""), Q("Wall", (HX, y0, z0), (.5, 0, 0), (0, 0, z1 - z0), flip=True), Q("Wall", (HX, y1, z0), (.5, 0, 0), (0, 0, z1 - z0)), Q("Wall", (HX, y0, z0), (.5, 0, 0), (0, y1 - y0, 0)), Q("Wall", (HX, y0, z1), (.5, 0, 0), (0, y1 - y0, 0), flip=True)
    return s.pack()


def bay():
    """One pair of rooms along an arm, from z = 0 to 16. The doors are in the middle."""
    s = Shell("bay"); Q = s.quad; c = AP / 2; cut = [((c - DW) / AP, (c + DW) / AP, 0, DH / AH)]
    Q("Floor", (-AX, 0, AP), (2 * AX, 0, 0), (0, 0, -AP), 1.35); Q("Wall", (-AX, 0, AP), (0, 0, -AP), (0, AH, 0), cut=cut); Q("Wall", (AX, 0, 0), (0, 0, AP), (0, AH, 0), cut=cut)
    A = arc(); s.roll("Ceil", A, 0, AP, flip=True); s.roll("Ceil", A[::-1] * [-1, 1], 0, AP, flip=True)
    for x in (-1.15, 1.15): Q("Ceil", (x, arc()[-1, 1], 0 if x < 0 else AP), (0, 0, AP if x < 0 else -AP), (0, .45, 0))
    for sx in (-1, 1): # the thickness of the wall in the doorway
        x0, x1 = sorted((sx * AX, sx * (AX + WALL))); Q("Wall", (x0, 0, c - DW), (x1 - x0, 0, 0), (0, DH, 0)); Q("Wall", (x1, 0, c + DW), (x0 - x1, 0, 0), (0, DH, 0)); Q("Wall", (x0, DH, c - DW), (x1 - x0, 0, 0), (0, 0, 2 * DW)); Q("Floor", (x0, 0, c + DW), (x1 - x0, 0, 0), (0, 0, -2 * DW))
    # a rib across the vault, and the pilasters that carry it
    F = np.vstack([A, A[::-1] * [-1, 1]]); w, t = .28, .16; r = (AX ** 2 + (AV - AH) ** 2) / (2 * (AV - AH)); o = np.array([0, AV - r]); F = np.vstack([F[:17], [[0, AV]], F[17:]]); I = o + (F - o) * (r - t) / r
    s.roll("Ceil", I, 0, w, flip=True); s.grid("Ceil", np.stack([np.c_[F, np.full(len(F), w)], np.c_[I, np.full(len(F), w)]])); s.grid("Ceil", np.stack([np.c_[I, np.full(len(F), 0)], np.c_[F, np.full(len(F), 0)]]))
    for sx in (-1, 1): x0, x1 = sorted((sx * AX, sx * (AX - t))); s.box("Wall", x0, x1, 0, AH + .02, 0, w, ("X" if sx < 0 else "x") + "Zz")
    return s.pack()


def slots(n):
    """Where the cars of a room stand: (x, z, heading, kind, model). Heading 0 looks along +z; the noses are turned towards whoever comes in."""
    S = []
    for j in range(n):
        d = IN + STEP * (j + .5)
        for k, u in ((0, d - 2.15), (1, d + 2.15)): S.append(dict(x=round(u, 3), z=-4.7, a=50, side=-1, kind=k, m=j))
        S.append(dict(x=round(d, 3), z=4.15, a=35, side=1, kind=2, m=j))
    return S


def turned(x, z, a, side, u, v):
    """Point u ahead and v to the side of a car standing at x, z. It looks at the door (-x), turned a degrees into the room."""
    t = np.radians(a); f = np.array([-np.cos(t), -side * np.sin(t)]); r = np.array([f[1], -f[0]]); p = np.array([x, z]) + f * u + r * v; return p


def room(n):
    s = Shell(f"room{n}"); Q = s.quad; D = depth(n)
    Q("Floor", (0, 0, RZ), (D, 0, 0), (0, 0, -2 * RZ), 1.35)
    Q("Wall", (0, 0, RZ), (0, 0, -2 * RZ), (0, RH, 0), cut=[((RZ - DW) / (2 * RZ), (RZ + DW) / (2 * RZ), 0, DH / RH)]); Q("Wall", (0, 0, -RZ), (D, 0, 0), (0, RH, 0)); Q("Wall", (D, 0, RZ), (-D, 0, 0), (0, RH, 0)); Q("Feature", (D, 0, -RZ), (0, 0, 2 * RZ), (0, RH, 0))
    a, b, h = 1.0, D - 1.0, .30
    for x0, x1, z0, z1 in ((0, a, -RZ, RZ), (b, D, -RZ, RZ), (a, b, -RZ, -LAY), (a, b, LAY, RZ)): Q("Ceil", (x0, RH, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), .7)
    Q("Ceil", (a, RH, -LAY), (b - a, 0, 0), (0, h, 0)); Q("Ceil", (b, RH, LAY), (a - b, 0, 0), (0, h, 0)); Q("Ceil", (a, RH, LAY), (0, 0, -2 * LAY), (0, h, 0)); Q("Ceil", (b, RH, -LAY), (0, 0, 2 * LAY), (0, h, 0))
    for q in slots(n):
        if q["kind"] != 2: continue
        s.box("Feature", q["x"] - 2.15, q["x"] + 2.15, .45, 3.95, RZ - .10, RZ, "xXYzy")
        c = [turned(q["x"], q["z"], q["a"], 1, u, v) for u, v in ((3.3, 1.38), (-3.3, 1.38), (-3.3, -1.38), (3.3, -1.38))]; P = [np.array([p[0], .15, p[1]]) for p in c]
        s.grid("Stone", np.array([[P[0], P[3]], [P[1], P[2]]]), flip=np.cross(P[3] - P[0], P[1] - P[0])[1] < 0)
        for i in range(4):
            p, r = P[i], P[(i + 1) % 4]; dn = np.array([0, -.15, 0]); m = (p + r) / 2 - [q["x"], .15, q["z"]]; s.grid("Stone", np.array([[p + dn, r + dn], [p, r]]), flip=np.cross(r - p, -dn) @ m < 0)
    return s.pack()


# ---------------------------------------------------------------- lamps
AL = dict(Floor=.42, Wall=.86, Ceil=.88, Stone=.5, Feature=.02)
END = lambda: None


def bench_at(x, z, w=.55, l=1.9):
    import mathutils
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.location = B(np.array([[x, .40, z]], float))[0]; o.scale = (l, w, .10); o.data.materials.append(surface("dark", .12))


def lamps_room(n):
    D = depth(n)
    def lay(): area((D / 2, RH + .28, 0), (D - 2, 2 * LAY), 10)
    def spots():
        for q in slots(n):
            for u, v in ((1.5, .2), (-1.4, -.2)):
                p = turned(q["x"], q["z"], q["a"], q["side"], u, v); spot((q["x"] - .6 + u * .5, RH - .15, q["side"] * 3.1), (p[0], .5, p[1]), 260, 62, .9, .10)
            if q["kind"] == 2: spot((q["x"], RH - .1, 4.6), (q["x"], 2.1, RZ), 200, 78, 1, .08)
            elif q["kind"] == 0: spot((q["x"] + 2.1, RH - .1, -4.6), (q["x"] + 2.1, 2.3, -RZ), 110, 85, 1, .08)
        for z in (-4.6, -1.6, 1.6, 4.6): spot((D - 2.6, RH - .1, z), (D, 2.5, z * .95), 170, 76, 1, .08)
        for z in (-5.6, 5.6): spot((2.2, RH - .1, z), (0, 2.2, z), 60, 80, 1, .08)
    def feature(): return dict(Feature=1.0)
    def door(): area((-.05, DH / 2, 0), (2 * DW, DH), 10, (1, 0, 0))
    return [lay, spots, feature, door]


def around(x0, x1, y0, y1, z0, z1):
    """A dark box behind openings, so that light which goes out does not come back."""


def lamps_hall():
    def sky(): area((0, HH + .98, 0), (11.2, 20.8), 10); area((HX + .45, 3.3, -7.4), (4.4, 4.6), 14, (-1, 0, 0)); area((HX + .45, 3.3, 7.4), (4.4, 4.6), 14, (-1, 0, 0)); area((HX + .02, 1.85, 0), (5.2, 3.7), 12, (-1, 0, 0))
    def lamps():
        for z in np.linspace(-11, 11, 8): spot((-HX + 2.6, HH - .1, z), (-HX, 3.2, z), 520, 62, 1, .1)
        for x, z in ((-2.2, -2.2), (2.2, 2.2), (-2.2, 2.2), (2.2, -2.2)): spot((x * 2.4, HH + .2, z * 2.4), (x * .3, .2, z * .3), 520, 34, .9, .1)
        for z in (-11, 11): spot((5, HH - .1, z), (8, 1.2, z), 320, 60, 1, .1); spot((-5.5, HH - .1, z * 1.02), (-6, .4, z), 320, 55, 1, .1)
        for sz in (-1, 1): spot((0, HH - .1, sz * 10.5), (0, 6.3, sz * HZ), 260, 80, 1, .1)
    return [sky, lamps]


def lamps_bay():
    c = AP / 2
    def sky(): area((0, AV + .30, c), (2.2, 3 * AP), 10)
    def lamps(): # along the foot of the vault, and one over every door
        for sx in (-1, 1):
            area((sx * (AX - .20), AH + .02, c), (.12, 3 * AP), 420, (-sx * .75, 1, 0), 150)
            for k in (-1, 0, 1): spot((sx * 1.7, AH + .9, c + k * AP), (sx * AX, 3.6, c + k * AP), 90, 95, 1, .08)
    def right(): area((AX + WALL + .02, DH / 2, c), (2 * DW, DH), 10, (-1, 0, 0))
    def left(): area((-AX - WALL - .02, DH / 2, c), (2 * DW, DH), 10, (1, 0, 0))
    return [sky, lamps, right, left]


def make(shell, lamps, extra=None, copies=()):
    V, T, U, M, N, mats = shell.mesh(); ob = to_object(shell.name, V, T, U, M, mats, N)
    for off in copies: V2 = V + np.array(off); to_object("copy", V2, T, U, M, mats, N)
    if extra: extra()
    return bake(ob, shell.px, lamps, AL)


def reference(k, F):
    """What counts as one: for rooflights the middle of the floor, for spots a bright patch of it, for light from next door or off a painted wall that surface itself."""
    how = ("m", "p", 10 / np.pi, 10 / np.pi) if k == "bay" else ("m", "p", 1.0, 10 / np.pi); return np.array([np.median(F[:, i]) if h == "m" else np.percentile(F[:, i], 90) if h == "p" else h for i, h in enumerate(how[:F.shape[1]])], np.float32)


if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT_ = os.path.join(ROOT, "blender", "_export"); os.makedirs(OUT_, exist_ok=True)
    spp = int(sys.argv[1]) if len(sys.argv) > 1 else 24; want = sys.argv[2:]
    jobs = {"hall": (hall, lamps_hall, None, ()), "bay": (bay, lamps_bay, None, ((0, 0, AP), (0, 0, -AP)))}
    for n in range(1, MOST + 1): jobs[f"room{n}"] = (lambda n=n: room(n), lambda n=n: lamps_room(n), lambda n=n: [bench_at(IN + STEP * j, -.45) for j in range(1, n)], ())
    if want != ["mesh"]:
        for k, (f, l, e, c) in jobs.items():
            if want and k not in want: continue
            fresh(spp); s = f(); A = make(s, l(), e, c); fl = np.concatenate([uv.reshape(-1, 2) for (m, *_), uv in zip(s.ch, s.uv) if m == "Floor"][:1]); n = s.px
            a, b = (fl.min(0) * n).astype(int) + 4, (fl.max(0) * n).astype(int) - 4; F = A[a[1]:b[1], a[0]:b[0]].reshape(-1, A.shape[2]); ref = reference(k, F); np.savez_compressed(os.path.join(OUT_, f"museum_{k}.npz"), A=A.astype(np.float16), ref=ref); print(k, "ref", ref, "max", A.max((0, 1)))
    # everything in one file; the light goes beside it
    bpy.ops.wm.read_factory_settings(use_empty=True); info = dict(HX=HX, HZ=HZ, HH=HH, AX=AX, AP=AP, AH=AH, AV=AV, DW=DW, DH=DH, WALL=WALL, RZ=RZ, RH=RH, LAY=LAY, IN=IN, STEP=STEP, OUT=OUT, slots=slots(1), light={})
    for k, (f, *_) in jobs.items():
        s = f(); V, T, U, M, N, mats = s.mesh(); to_object(k, V, T, U, M, mats, N); p = os.path.join(OUT_, f"museum_{k}.npz")
        if os.path.exists(p):
            z = np.load(p); A = clean(z["A"].astype(np.float32) / z["ref"], s.uv, s.px); top = np.minimum(np.percentile(A.reshape(-1, A.shape[2]), 99.7, axis=0) * 1.15, 14); info["light"][k] = [round(float(t), 3) for t in top]
            for i in range(0, A.shape[2], 3): save_map(os.path.join(OUT_, f"museum_{k}{'ab'[i // 3]}.webp"), A[..., i:i + 3] if i == 0 else A[::2, ::2, i:i + 3], top[i:i + 3])
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_, "museum.glb"), export_format="GLB", export_yup=True, export_animations=False); json.dump(info, open(os.path.join(OUT_, "museum.json"), "w")); print("done")
