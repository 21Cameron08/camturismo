"""The Turismo garage: a glazed front with a round pad for the car in use, a lounge and a workbench, and behind it a lane of bays that grows by a section for every ten cars.

python blender/halls/garage.py [samples] [part ...]   writes blender/_export/garage.glb, garage.json and its light maps
"""
import json
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from halls.shell import *

FX, F0, Z0, FH = 11.0, -9.0, 9.0, 5.4      # the front: half across, from the glass to the lane, height
W, H = 8.4, 4.4                             # the lane: half across, height
BAY, PER, EDGE = 4.6, 5, .75                # a bay, bays to a side in one section, what is left over at each end of it
SP = BAY * PER + 2 * EDGE                   # a section
BX, TURN, LANE = 5.3, 12, 1.9               # where a car stands, how far its nose is turned towards the front, half of the lane you walk in
PAD, PR, PY, PYAW = (-3.4, -1.0), 3.7, .12, 1.55  # the round pad: middle, radius, height; and which way the car on it looks
VIEW = (2.6, 2.7)


def front():
    s = Shell("front"); Q = s.quad; L = Z0 - F0; D = 2 * FX; e = W / D
    Q("Floor", (-FX, 0, Z0), (D, 0, 0), (0, 0, -L), 1.35)
    # the lane opens in the back wall; the glass is in the front one, with a sill and a lintel
    Q("Wall", (FX, 0, Z0), (-D, 0, 0), (0, FH, 0), cut=[(.5 - e, .5 + e, 0, H / FH)])
    Q("Wall", (-FX, 0, F0), (D, 0, 0), (0, FH, 0), cut=[(1.2 / D, 1 - 1.2 / D, .12 / FH, 4.5 / FH)])
    Q("Wall", (-FX, 0, Z0), (0, 0, -L), (0, FH, 0)); Q("Wall", (FX, 0, F0), (0, 0, L), (0, FH, 0)); Q("Ceil", (-FX, FH, F0), (D, 0, 0), (0, 0, L), .8)
    r = np.linspace(0, 2 * np.pi, 97); ring = np.c_[PAD[0] + PR * np.cos(r), PAD[1] + PR * np.sin(r)]; c = np.array(PAD)
    s.grid("Pad", np.stack([np.c_[ring[:, 0], np.full(97, .0), ring[:, 1]], np.c_[ring[:, 0], np.full(97, PY), ring[:, 1]]]), flip=True)
    s.grid("Pad", np.stack([np.c_[c[0] + (ring[:, 0] - c[0]) * q, np.full(97, PY), c[1] + (ring[:, 1] - c[1]) * q] for q in np.linspace(1, .02, 9)]), flip=True)
    return s.pack()


def lane():
    """One section of the lane, z from 0 to SP. Concrete frames between the bays, a duct and two lines of light overhead."""
    s = Shell("lane"); Q = s.quad
    Q("Floor", (-W, 0, SP), (2 * W, 0, 0), (0, 0, -SP), 1.35); Q("Ceil", (-W, H, 0), (2 * W, 0, 0), (0, 0, SP), .8)
    Q("Wall", (-W, 0, SP), (0, 0, -SP), (0, H, 0)); Q("Wall", (W, 0, 0), (0, 0, SP), (0, H, 0))
    for i in range(PER + 1): # fins between the bays, and the beam that joins them
        z = EDGE + i * BAY; t = .10
        for sx in (-1, 1): x0, x1 = sorted((sx * W, sx * (W - .55))); s.box("Wall", x0, x1, 0, H, z - t, z + t, ("X" if sx < 0 else "x") + "zZ")
        s.box("Ceil", -W + .55, W - .55, H - .24, H, z - t, z + t, "yzZ", .6)
    return s.pack()


AL = dict(Floor=.16, Wall=.30, Ceil=.16, Pad=.30)


def lamps_front():
    def tubes(): # the ring over the pad, and lines along the side walls
        r = np.linspace(0, 2 * np.pi, 25)[:-1]
        for a in r: area((PAD[0] + 3.0 * np.cos(a), FH - .32, PAD[1] + 3.0 * np.sin(a)), (.62, .10), 60)
        for x in (-FX + 1.1, FX - 1.1): area((x, FH - .06, 0), (.10, 16), 34)
        spot((6.4, FH - .1, 3.0), (6.8, .4, 5.4), 420, 60, .9, .1); spot((6.4, FH - .1, -4.4), (7.0, .4, -5.4), 420, 60, .9, .1)
    def dusk(): area((0, 2.3, F0 - .06), (2 * FX - 2.4, 4.38), 10, (0, 0, 1))
    return [tubes, dusk]


def lamps_lane():
    def tubes():
        for k in (-1, 0, 1):
            for sx in (-1, 1): area((sx * 2.35, H - .27, SP * (k + .5)), (.09, SP - .5), 34)
    def left(): # behind every car, a line at the foot of the wall that washes up it
        for k in range(PER): area((-W + .10, .10, EDGE + (k + .5) * BAY), (.10, BAY - .5), 60, (.35, 1, 0), 170)
    def right():
        for k in range(PER): area((W - .10, .10, EDGE + (k + .5) * BAY), (.10, BAY - .5), 60, (-.35, 1, 0), 170)
    return [tubes, left, right]


def make(shell, lamps, copies=()):
    V, T, U, M, N, mats = shell.mesh(); ob = to_object(shell.name, V, T, U, M, mats, N)
    for off in copies: to_object("copy", V + np.array(off), T, U, M, mats, N)
    return bake(ob, shell.px, lamps, AL)


if __name__ == "__main__":
    OUT_ = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "blender", "_export"); os.makedirs(OUT_, exist_ok=True)
    spp = int(sys.argv[1]) if len(sys.argv) > 1 else 24; want = sys.argv[2:]; jobs = {"front": (front, lamps_front, ()), "lane": (lane, lamps_lane, ((0, 0, SP), (0, 0, -SP)))}
    if want != ["mesh"]:
        for k, (f, l, c) in jobs.items():
            if want and k not in want: continue
            fresh(spp); s = f(); A = make(s, l(), c); np.savez_compressed(os.path.join(OUT_, f"garage_{k}.npz"), A=A.astype(np.float16)); print(k, "max", A.max((0, 1)), "mid", np.median(A[A.sum(2) > 0], 0))
    bpy.ops.wm.read_factory_settings(use_empty=True); info = dict(FX=FX, F0=F0, Z0=Z0, FH=FH, W=W, H=H, BAY=BAY, PER=PER, EDGE=EDGE, SP=SP, BX=BX, TURN=TURN, LANE=LANE, PAD=PAD, PR=PR, PY=PY, PYAW=PYAW, VIEW=VIEW, light={})
    REF = dict(front=(.10, .20), lane=(.05, .50, .50))
    for k, (f, *_) in jobs.items():
        s = f(); V, T, U, M, N, mats = s.mesh(); to_object(k, V, T, U, M, mats, N); p = os.path.join(OUT_, f"garage_{k}.npz")
        if os.path.exists(p):
            A = clean(np.load(p)["A"].astype(np.float32) / np.float32(REF[k]), s.uv, s.px); top = np.percentile(A.reshape(-1, A.shape[2]), 99.8, axis=0) * 1.15; info["light"][k] = [round(float(t), 3) for t in top]; save_map(os.path.join(OUT_, f"garage_{k}a.webp"), A, top)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_, "garage.glb"), export_format="GLB", export_yup=True, export_animations=False); json.dump(info, open(os.path.join(OUT_, "garage.json"), "w")); print("done")
