"""What stands in the two buildings besides cars: seats, stands, cases, and one thing in every room that explains the house it belongs to.

python blender/halls/furniture.py [name ...]   writes blender/_export/furniture.glb (given names: only a sheet of pictures of those)
Everything is modelled in metres, standing on z = 0, its front towards -y.
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit.core import *
from kit.blob import soft, egg, limb, even, Blob
from halls import shell

OAK, WALNUT, PINE, EBONY = (.36, .20, .095), (.115, .050, .024), (.58, .38, .20), (.012, .010, .010)
INK, SOOT, GREY, WHITE, CREAM = (.018, .018, .020), (.030, .029, .029), (.30, .30, .30), (.82, .81, .78), (.80, .72, .56)
GOLD, SILVER, BRONZE, COPPER, BRASS, STEEL, IRON = (.95, .62, .20), (.86, .86, .85), (.34, .19, .085), (.78, .36, .20), (.80, .55, .22), (.55, .56, .57), (.10, .10, .105)
OXBLOOD, VELVET, LEATHER = (.16, .018, .016), (.30, .010, .018), (.030, .022, .018)


class Thing:
    """(finish, part, colour, brightening). Finishes: Matte, Satin, Gloss, Cloth, Metal, Rough metal, Glass, Lit."""
    def __init__(self): self.g = []
    def add(self, p, mat="Matte", c=GREY, ao=1.0):
        self.g.append((mat, p, c, ao)); return self
    def box(self, x, y, z, sx, sy, sz, c, mat="Matte", r=.004, seg=2, ao=1.0):
        """z is the bottom."""
        return self.add(box(x, y, z + sz / 2, sx, sy, sz, r=r, seg=seg), mat, c, ao)
    def rod(self, a, b, r, c, mat="Metal", n=12, r2=None):
        a, b = np.array(a, float), np.array(b, float); return self.add(tube([a, (a + b) / 2, b], [r, (r + (r2 or r)) / 2, r2 or r], n), mat, c)
    def turn(self, prof, c, mat="Satin", at=(0, 0, 0), n=32, axis="z", ang=35):
        p = lathe(prof, n, axis); p.ang = ang; return self.add(p.move(*at), mat, c)
    def put(self, other, x=0, y=0, z=0, rz=0, s=1):
        for m, p, c, a in other.g: self.g.append((m, p.scale(s, s, s).rot("z", rz).move(x, y, z), c, a))
        return self


arch = lambda r, z, n=16, a=0, b=180: [(r * math.cos(t), z + r * math.sin(t)) for t in np.radians(np.linspace(a, b, n))]
def ring(R, r, n=48, k=12): return lathe([(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, k, endpoint=False)], n, "z")


# ---------------------------------------------------------------- the house
def bench():
    t = Thing(); t.add(box(0, 0, .405, 1.9, .55, .09, r=.022, seg=4), "Satin", LEATHER)
    for x in (-.475, 0, .475): t.add(box(x, 0, .4505, .006, .53, .002), "Matte", INK)
    for x in (-.70, .70):
        for y in (-.22, .22): t.box(x, y, 0, .04, .04, .36, IRON, "Rough")
        t.box(x, 0, 0, .04, .44, .012, IRON, "Rough"); t.box(x, 0, .335, .04, .44, .025, IRON, "Rough")
    return t


def lectern():
    t = Thing(); t.box(0, 0, 0, .26, .26, .012, IRON, "Rough"); t.box(0, .02, .012, .028, .028, .93, IRON, "Rough", r=.003)
    t.add(box(0, 0, 0, .50, .33, .016, r=.004).rot("x", 35).move(0, 0, 1.0), "Rough", IRON); return t


def post():
    t = Thing(); t.turn([(0, 0), (.155, 0), (.158, .012), (.140, .026), (.045, .040), (.021, .062), (.020, .10), (.020, .90), (.030, .905), (.031, .93), (.020, .935), (.026, .960), (.024, .982), (.012, .994), (0, .997)], BRASS, "Metal", n=28); return t


def rope():
    t = Thing(); x = np.linspace(-.80, .80, 25); z = .90 - .20 * (1 - (x / .80) ** 2); t.add(tube(np.c_[x, x * 0, z], .019, 10), "Cloth", VELVET)
    for s in (-1, 1): t.add(tube([(s * .80, 0, .915), (s * .775, 0, .885), (s * .74, 0, .862)], .024, 12), "Metal", BRASS)
    return t


def desk():
    t = Thing(); W = 3.3; o = rpoly([(-W / 2, -.42, .30), (W / 2, -.42, .30), (W / 2, .42, .05), (-W / 2, .42, .05)], 10); t.add(prism(offset(o, -.05), "z", 0, .09), "Matte", SOOT)
    t.add(prism(offset(o, -.02), "z", .09, 1.03), "Satin", OAK)
    per = np.linspace(0, 1, 74); q = np.vstack([o, o[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; f = per * L[-1]; X, Y = np.interp(f, L, q[:, 0]), np.interp(f, L, q[:, 1])
    for x, y in zip(X[:-1], Y[:-1]):
        if y < .36: t.box(x * .992, y * .985, .09, .030, .030, .94, OAK, "Satin", r=.006)
    t.add(bevel(prism(offset(o, .03), "z", 1.03, 1.075), .008, 3), "Gloss", (.70, .69, .66))
    # a banker's lamp, the visitors' book, a bell and something to take home
    x = -1.05; t.turn([(0, 0), (.085, 0), (.088, .012), (.05, .028), (.013, .045), (.010, .06), (.010, .32), (0, .322)], BRASS, "Metal", (x, .05, 1.075)); t.add(tube([(x, .05, 1.37), (x, .02, 1.42), (x, -.03, 1.425)], .008, 8), "Metal", BRASS)
    a = np.linspace(0, np.pi, 20); sh = np.r_[np.c_[.080 * np.cos(a), .075 * np.sin(a)], np.c_[.074 * np.cos(a[::-1]), .069 * np.sin(a[::-1])]]; t.add(prism(sh, "x", -.135, .135).move(x, -.03, 1.352), "Gloss", (.010, .11, .055)); t.add(cyl((x, -.03, 1.375), .014, .20, "x", 12), "Lit", (1, .80, .50))
    for s in (-1, 1): # the open book
        u = np.linspace(0, .19, 9); z = .014 + .020 * np.sin(np.clip(u / .19, 0, 1) * np.pi * .8 + .5); t.add(prism(np.r_[np.c_[s * u, z], np.c_[s * u[::-1], u * 0]], "y", -.14, .14).move(.25, -.05, 1.078), "Matte", CREAM)
    t.box(.25, -.05, 1.075, .41, .30, .005, OXBLOOD, "Satin"); t.rod((.40, -.16, 1.10), (.52, -.05, 1.086), .004, INK, "Gloss", 8, .006)
    t.turn([(0, 0), (.045, 0), (.047, .006), (.040, .012), (.040, .018), (.036, .036), (.020, .050), (.006, .054), (.006, .064), (0, .066)], BRASS, "Metal", (.80, -.16, 1.075))
    for i in range(6): t.add(box(1.22 + .002 * (i % 3), .02, 0, .105, .21, .0035).rot("z", (i * 37) % 7 - 3, (1.22, .02, 0)).move(0, 0, 1.077 + i * .0036), "Matte", WHITE if i < 5 else (.45, .03, .04))
    return t


def cup(kind=0):
    """0: two handles. 1: a tall goblet. 2: a wide bowl."""
    P = {0: [(0, 0), (.060, 0), (.060, .012), (.030, .024), (.014, .050), (.013, .075), (.022, .085), (.050, .105), (.078, .150), (.090, .215), (.093, .262), (.097, .266), (.093, .270), (.088, .262), (.080, .210), (.050, .150), (0, .125)],
         1: [(0, 0), (.055, 0), (.055, .010), (.024, .022), (.011, .055), (.011, .150), (.020, .160), (.011, .170), (.016, .185), (.045, .215), (.060, .270), (.064, .350), (.068, .354), (.063, .358), (.057, .350), (.050, .270), (0, .225)],
         2: [(0, 0), (.080, 0), (.080, .012), (.050, .026), (.022, .046), (.022, .066), (.060, .082), (.130, .120), (.168, .175), (.174, .180), (.168, .185), (.150, .172), (.110, .128), (0, .100)]}[kind]
    k = {0: (8, 13), 1: (9, 12), 2: (5, 9)}[kind]; P = P[:k[0]] + [tuple(q) for q in bsp(np.array(P[k[0] - 1:k[1]]), 16)[1:-1]] + P[k[1]:]
    t = Thing(); t.box(0, 0, 0, .17 if kind != 2 else .21, .17 if kind != 2 else .21, .06, EBONY, "Gloss", r=.006); t.turn(P, (1, 1, 1), "Tint", (0, 0, .06), 40)
    if kind == 0:
        for s in (-1, 1): t.add(tube(bsp(np.array([(s * .088, 0, .285), (s * .135, 0, .315), (s * .162, 0, .270), (s * .130, 0, .205), (s * .070, 0, .185)]), 18), .0065, 8), "Tint", (1, 1, 1))
    if kind == 2:
        for s in (-1, 1): t.add(tube([(s * .160, -.05, .235), (s * .205, -.045, .240), (s * .222, 0, .242), (s * .205, .045, .240), (s * .160, .05, .235)], .007, 8), "Tint", (1, 1, 1))
    return t


def vitrine():
    t = Thing(); W, D, B, H = 2.4, .62, .78, 1.30; t.box(0, 0, 0, W - .08, D - .08, .06, SOOT); t.add(box(0, 0, .06 + (B - .06) / 2, W, D, B - .06, r=.006), "Satin", (.055, .055, .060))
    for x in (-W / 2 + .012, W / 2 - .012):
        for y in (-D / 2 + .012, D / 2 - .012): t.box(x, y, B, .020, .020, H, BRONZE, "Metal", r=.002)
    for z in (B, B + H - .02):
        for y in (-D / 2 + .012, D / 2 - .012): t.box(0, y, z, W, .020, .020, BRONZE, "Metal", r=.002)
        for x in (-W / 2 + .012, W / 2 - .012): t.box(x, 0, z, .020, D, .020, BRONZE, "Metal", r=.002)
    t.box(0, 0, B + H, W + .02, D + .02, .035, (.055, .055, .060), "Satin"); t.box(0, 0, B + .62, W - .05, D - .06, .010, (.45, .55, .52), "Glass", r=0)
    for y in (-D / 2 + .008, D / 2 - .008): t.box(0, y, B, W - .03, .006, H, (.45, .55, .52), "Glass", r=0)
    for x in (-W / 2 + .008, W / 2 - .008): t.box(x, 0, B, .006, D - .03, H, (.45, .55, .52), "Glass", r=0)
    t.box(0, 0, B + H - .012, W - .10, .05, .010, (1, .93, .82), "Lit", r=0); return t


def entry():
    """The front doors, from the inside: two pairs in a bronze frame, 5.2 by 3.7."""
    t = Thing(); W, H, k = 5.2, 3.7, .11
    for x in (-W / 2 + k / 2, W / 2 - k / 2, 0): t.box(x, 0, 0, k, .16, H, BRONZE, "Rough")
    t.box(0, 0, H - k, W, .16, k, BRONZE, "Rough"); t.box(0, 0, 2.62, W, .14, .10, BRONZE, "Rough"); t.box(0, 0, 0, W, .16, .025, BRONZE, "Rough")
    for c in (-1.30, 1.30):
        for s in (-1, 1):
            x0 = c + s * .60
            for x in (x0 - .56, x0 + .56): t.box(x, -.01, .03, .075, .060, 2.58, BRONZE, "Rough", r=.006)
            t.box(x0, -.01, .03, 1.19, .060, .26, BRONZE, "Rough", r=.006); t.box(x0, -.01, 2.54, 1.19, .060, .075, BRONZE, "Rough", r=.006)
            hx = c + s * .13; t.add(tube([(hx, -.04, .80), (hx, -.10, .82), (hx, -.10, 1.30), (hx, -.10, 1.80), (hx, -.04, 1.82)], .014, 12), "Metal", BRASS)
    return t


# ---------------------------------------------------------------- one thing for every marque
def piano():
    """Kazehaya: the upright by which every camshaft is tuned, with a bicycle bell on its lid."""
    t = Thing(); c, m = EBONY, "Gloss"; W = 1.50
    for x in (-W / 2 + .02, W / 2 - .02): t.box(x, .10, 0, .04, .56, 1.22, c, m, r=.008); t.box(x, -.29, 0, .06, .10, .60, c, m, r=.010); t.box(x, -.22, .60, .052, .36, .05, c, m, r=.010); t.box(x, -.29, .66, .05, .20, .10, c, m, r=.010)
    t.box(0, .30, .05, W - .06, .14, 1.17, c, m); t.box(0, .10, .10, W - .08, .04, .46, c, m, r=.010); t.box(0, .06, .84, W - .08, .035, .37, c, m, r=.010); t.box(0, .10, 1.22, W + .03, .60, .030, c, m, r=.010)
    t.box(0, -.16, .60, W - .08, .42, .045, c, m, r=.006); t.box(0, .005, .74, W - .10, .03, .11, c, m, r=.008)
    n = 52; w = (W - .20) / n; x0 = -(W - .20) / 2
    for i in range(n): t.box(x0 + (i + .5) * w, -.255, .648, w - .0012, .150, .022, (.86, .84, .78), "Gloss", r=.0015, seg=1)
    for i in range(n - 1):
        if (i + 5) % 7 not in (2, 6): t.box(x0 + (i + 1) * w, -.225, .668, .0115, .092, .013, INK, "Satin", r=.002, seg=1)
    t.box(0, -.345, .645, W - .10, .018, .030, c, m); t.add(box(0, 0, 0, .62, .012, .24, r=.003).rot("x", -14).move(0, .015, 1.0), m, c)
    for i, x in enumerate((-.12, .10)): t.add(box(0, 0, 0, .21, .002, .29).rot("x", -14).move(x, -.006, 1.03 + .004 * i), "Matte", CREAM)
    for x in (-.13, 0, .13): t.box(x, -.02, .085, .045, .13, .012, BRASS, "Metal", r=.004)
    b = lambda x, y, z: t.turn([(0, 0), (.040, 0), (.041, .004), (.034, .006), (.034, .012), (.040, .014), (.038, .028), (.026, .042), (.008, .048), (.007, .053), (0, .054)], SILVER, "Metal", (x, y, z)); b(.50, .02, 1.25); t.add(tube([(.540, .02, 1.262), (.556, .005, 1.266), (.566, -.012, 1.268)], [.004, .004, .007], 8), "Metal", SILVER); t.add(cyl((.50, .02, 1.249), .05, .004, "z", 32), "Matte", VELVET)
    # the stool
    t.box(-.05, -.72, .46, .72, .34, .07, LEATHER, "Satin", r=.020, seg=3); t.box(-.05, -.72, .40, .70, .32, .06, c, m)
    for x in (-.36, .26):
        for y in (-.85, -.59): t.box(x, y, 0, .045, .045, .42, c, m)
    return t


def rocker():
    """Holloway: Miss Augusta's rocking chair, the only seat in the parlour that the highway did not get."""
    t = Thing(); c = (.80, .78, .72); m = "Satin"
    for x in (-.29, .29):
        a = np.linspace(-.62, .62, 26); t.add(skin([np.array([(x - .017, y, z), (x + .017, y, z), (x + .017, y, z + .045), (x - .017, y, z + .045)]) for y, z in zip(1.10 * np.sin(a * .62) * .92, 1.10 - 1.10 * np.cos(a * .62) + .002)]), m, c)
        t.rod((x, -.24, .045), (x * .98, -.26, .66), .021, c, m, 14, .019); t.rod((x, .25, .055), (x * .92, .27, .45), .021, c, m, 14); t.rod((x * .92, .26, .43), (x * .86, .44, 1.22), .021, c, m, 14, .017)
        t.add(box(x * 1.0, -.03, .675, .075, .60, .024, r=.010, seg=3), m, c); t.rod((x * .97, .02, .43), (x * .99, .02, .67), .013, c, m, 10); t.turn([(0, 0), (.016, .006), (.021, .022), (.014, .038), (0, .042)], c, m, (x * .86, .442, 1.215), 16)
    t.add(box(0, 0, .435, .60, .56, .036, r=.014, seg=3), m, c)
    for z in (.18,): t.rod((-.29, -.245, z), (.29, -.245, z), .013, c, m, 10); t.rod((-.28, .255, z), (.28, .255, z), .013, c, m, 10)
    for k, (z, y) in enumerate(((.78, .335), (.95, .375), (1.12, .417))): x = np.linspace(-.26, .26, 13); q = y + .030 * (1 - (x / .26) ** 2); h = .058 + .012 * (1 - (x / .26) ** 2); t.add(skin([np.array([(a, b - .008, z - g), (a, b + .008, z - g + .003), (a, b + .010, z + g), (a, b - .006, z + g)]) for a, b, g in zip(x, q, h)]), m, c)
    # her cushion, and the ledger she kept on the arm
    t.add(box(0, -.01, .485, .46, .44, .070, r=.030, seg=4), "Cloth", (.34, .035, .030)); t.box(.29, -.10, .688, .13, .20, .022, (.05, .09, .05), "Satin"); return t


def boar():
    """Vossberg: the boar of 1951, in bronze. He is inspecting a gearbox."""
    def f(X, Y, Z, h):
        Y = np.abs(Y); b = soft(egg(X, Y, Z, (.02, 0, .56), (.44, .205, .235)), egg(X, Y, Z, (.30, 0, .635), (.27, .205, .275)), egg(X, Y, Z, (-.36, 0, .53), (.25, .195, .225)), k=.16)
        b = soft(b, limb(X, Y, Z, [(.46, 0, .64), (.62, 0, .585), (.77, 0, .50), (.875, 0, .435)], [.205, .170, .112, .080]), k=.09); b = soft(b, egg(X, Y, Z, (.70, 0, .60), (.10, .075, .070)), k=.08); b = soft(b, limb(X, Y, Z, [(.905, 0, .418), (.932, 0, .402)], [.082, .076], squash=(.7, 1, 1)), k=.016)
        b = soft(b, limb(X, Y, Z, [(.52, 0, .84), (.34, 0, .915), (.10, 0, .865), (-.22, 0, .775), (-.46, 0, .70)], [.040, .062, .056, .045, .022], squash=(1, .42, 1.25)), k=.045)
        for x, y, u in ((.36, .115, 1), (-.38, .110, -1)): b = soft(b, limb(X, Y, Z, [(x, y, .50), (x + .02 * u, y + .014, .33), (x - (.0 if u > 0 else .060), y + .012, .19), (x + (.0 if u > 0 else -.02), y + .012, .085), (x + .012, y + .012, .035)], [.125, .092, .056, .046, .056]), k=.08)
        b = soft(b, limb(X, Y, Z, [(.545, .115, .76), (.515, .150, .85), (.475, .172, .930)], [.058, .052, .012], squash=(.5, 1, 1)), k=.03); b = np.maximum(b, -limb(X, Y, Z, [(.565, .128, .775), (.535, .158, .85), (.50, .175, .905)], [.026, .030, .008], squash=(.5, 1, 1)))
        for y in (.030,): b = np.maximum(b, -egg(X, Y, Z, (.985, y, .398), (.030, .015, .022)))
        b = np.maximum(b, -limb(X, Y, Z, [(.93, .070, .372), (.84, .098, .412), (.75, .124, .455)], [.009, .010, .006])); return soft(b, egg(X, Y, Z, (.690, .112, .625), (.040, .022, .022)), k=.03)
    t = Thing(); p = Blob(f, (-.75, -.42, -.02), (1.04, .42, 1.02), .0115, keep=.17); q = Part(p.V, p.T, "Skin", ang=60).rot("z", -90).move(0, 0, .30); t.add(q, "Rough", BRONZE)
    for s in (-1, 1): t.add(tube(bsp(np.array([(s * .078, -.810, .715), (s * .112, -.838, .720), (s * .124, -.845, .775), (s * .108, -.825, .828)]), 12), [.0165 - .0012 * i for i in range(12)], 8), "Metal", GOLD)
    for s in (-1, 1): t.add(sphere((s * .118, -.700, .928), .0135, 12), "Gloss", INK)
    t.add(tube(bsp(np.array([(0, .57, .90), (0, .64, .88), (.02, .67, .79), (-.01, .66, .73)]), 14), [.013] * 9 + [.016, .018, .017, .012, .004], 8), "Rough", BRONZE)
    t.add(box(0, 0, .15, .74, 1.72, .30, r=.012), "Matte", (.10, .11, .10)); g = lambda y, z, r, w: t.add(cyl((.0, y, z), r, w, "x", 28), "Rough", STEEL)
    t.add(box(.02, -1.13, .13, .34, .40, .26, r=.03, seg=3), "Rough", IRON); g(-1.24, .30, .10, .10); g(-1.05, .285, .075, .12); g(-1.13, .30, .025, .42); return t


def rostrum():
    """Valtorre: the maestro's rostrum, stand and score, and the baton where he put it down."""
    t = Thing(); c = WALNUT
    t.add(box(0, .10, .11, 1.25, 1.10, .22, r=.010), "Satin", c); t.box(0, -.62, 0, 1.0, .34, .11, c, "Satin", r=.008); t.box(0, .10, .22, 1.17, 1.02, .010, OXBLOOD, "Cloth")
    for x in (-.585, .585): # a rail on either side
        for y in (-.36, .60): t.rod((x, y, .22), (x, y, 1.02), .013, BRASS); t.turn([(0, 0), (.020, 0), (.022, .010), (.014, .018), (0, .02)], BRASS, "Metal", (x, y, 1.02), 16)
        t.rod((x, -.36, 1.0), (x, .60, 1.0), .015, BRASS); t.rod((x, -.36, .62), (x, .60, .62), .011, OXBLOOD, "Cloth")
    y = .30; t.turn([(0, 0), (.17, 0), (.175, .015), (.12, .035), (.030, .060), (.016, .10), (.016, .72), (.024, .73), (.024, .76), (.012, .77), (.012, .98), (0, .985)], INK, "Satin", (0, y, .232))
    dk = lambda p: p.rot("x", -28).move(0, y - .01, 1.27); t.add(dk(box(0, 0, 0, .66, .016, .44, r=.006)), "Satin", INK); t.add(dk(box(0, -.045, -.215, .66, .09, .014, r=.004)), "Satin", INK)
    for s in (-1, 1): t.add(dk(box(s * .142, -.015, -.015, .278, .012, .375)), "Matte", CREAM)
    for s in (-1, 1): # twelve staves, one for every cylinder
        for i in range(6):
            for j in range(4): t.add(dk(box(s * .142, -.0218, .135 - i * .056 - j * .0062, .236, .0012, .0016)), "Matte", INK)
            for j in range(9): t.add(dk(box(s * .142 - .108 + j * .027, -.0224, .131 - i * .056 - ((i * 5 + j * 7) % 5) * .0040, .0075, .0014, .0060)), "Matte", INK)
    t.add(dk(tube([(-.16, -.052, -.188), (.08, -.055, -.190), (.17, -.056, -.190)], [.0030, .0050, .0110], 10)), "Satin", (.85, .82, .75)); return t


def pew():
    """Mortimer: a pew from the chapel, with the hat of the last man to be late."""
    t = Thing(); c = WALNUT
    for x in (-.86, .86): o = rpoly([(-.30, 0), (.26, 0), (.30, .06, .02), (.26, .40, .05), (.30, 1.04, .05), (.22, 1.10, .04), (.12, .70, .08), (-.24, .62, .05), (-.31, .56, .04), (-.27, .30, .06)], 5); t.add(bevel(prism(o, "x", x - .025, x + .025), .006, 2), "Satin", c)
    t.add(box(0, -.03, .425, 1.70, .43, .035, r=.010, seg=3), "Satin", c); t.add(box(0, .22, .74, 1.70, .026, .56, r=.006).rot("x", -7, (0, .22, .45)), "Satin", c); t.add(box(0, .262, 1.045, 1.74, .055, .040, r=.012, seg=3), "Satin", c); t.box(0, -.18, .10, 1.70, .022, .30, c, "Satin")
    for x in (-.57, 0, .57): t.add(box(x, .198, .74, .016, .012, .50, r=.004).rot("x", -7, (0, .22, .45)), "Satin", c)
    t.box(0, .33, .60, 1.62, .10, .020, c, "Satin"); t.box(-.25, .33, .62, .10, .06, .15, INK, "Satin"); t.box(-.13, .33, .62, .08, .06, .14, OXBLOOD, "Satin")
    t.turn([(0, 0), (.148, 0), (.176, .010), (.186, .024), (.182, .026), (.150, .012), (.098, .010), (.094, .060), (.099, .150), (.104, .158), (.100, .163), (0, .165)], INK, "Satin", (.42, -.04, .443), 48); t.add(ring(.0965, .003, 48, 6).scale(1, 1, 6).move(.42, -.04, .478), "Cloth", (.06, .06, .065))
    t.add(tube([(.16, -.05, .452), (.02, -.09, .452)], .011, 10), "Cloth", (.72, .71, .69)); t.add(box(.09, -.10, .452, .18, .10, .014, r=.006, seg=3).rot("z", 18, (.09, -.10, 0)), "Cloth", (.72, .71, .69)); return t


def cart():
    """Dolcevia: the cart of 1956. The coast road did the rest."""
    t = Thing(); W, w2 = (.86, .84, .78), (.60, .055, .070)
    t.add(box(0, 0, .68, 1.30, .70, .52, r=.035, seg=4), "Gloss", W); t.add(box(0, 0, .955, 1.36, .76, .035, r=.012, seg=3), "Metal", STEEL)
    for i in range(9): x = -.56 + i * .14; t.add(box(x, -.352, .68, .070, .006, .46), "Gloss", w2)
    for i, x in enumerate((-.38, 0, .38)): t.turn([(0, .06), (.03, .058), (.032, .045), (.05, .04), (.135, .012), (.142, 0), (.142, -.02), (0, -.02)][::-1], SILVER, "Metal", (x, .02, .990), 36)
    for s in (-1, 1): # big wheels behind, their spokes painted
        x = s * .70; t.add(lathe([(.36, -.02), (.385, -.022), (.392, 0), (.385, .022), (.36, .02)], 48, "x").move(x, .12, .392), "Matte", INK); t.add(lathe([(.345, -.018), (.362, -.02), (.362, .02), (.345, .018)], 48, "x").move(x, .12, .392), "Gloss", w2); t.add(cyl((x, .12, .392), .045, .10, "x", 20), "Gloss", w2)
        for k in range(12): a = k * math.pi / 6; t.rod((x, .12 + .03 * math.cos(a), .392 + .03 * math.sin(a)), (x, .12 + .35 * math.cos(a), .392 + .35 * math.sin(a)), .010, w2, "Gloss", 8)
    for x in (-.50, .50): t.rod((x, -.28, .44), (x, -.30, .0), .018, w2, "Gloss")
    t.add(tube(bsp(np.array([(-.52, .34, .86), (-.52, .56, .92), (-.50, .66, .95), (0, .68, .95), (.50, .66, .95), (.52, .56, .92), (.52, .34, .86)]), 30), .017, 12), "Metal", BRASS)
    # the awning on four poles, striped and scalloped
    for x in (-.60, .60):
        for y in (-.31, .31): t.rod((x, y, .96), (x, y, 1.95), .012, BRASS)
    n = 12
    for i in range(n):
        x0, x1 = -.74 + 1.48 * i / n, -.74 + 1.48 * (i + 1) / n; c = w2 if i % 2 else W
        for s in (-1, 1): t.add(skin([np.array([(a, s * .47, 1.90), (a, s * .24, 2.045), (a, 0, 2.10), (a, 0, 2.088), (a, s * .24, 2.033), (a, s * .47, 1.888)]) for a in (x0, x1)]), "Cloth", c); q = np.array([(x0, 1.90), (x1, 1.90), (x1, 1.80)] + [(((x0 + x1) / 2) + (x1 - x0) / 2 * math.cos(b), 1.80 - .045 * math.sin(b)) for b in np.linspace(.3, np.pi - .3, 6)] + [(x0, 1.80)]); t.add(prism(q, "y", s * .47 - .004, s * .47 + .004), "Cloth", c)
    cone = lambda x, y, c: (t.turn([(0, 0), (.026, .105), (.022, .105), (0, .02)], (.55, .30, .11), "Matte", (x, y, 1.02), 16), t.add(sphere((x, y, 1.145), .034, 16), "Satin", c)); t.add(cyl((.56, -.22, .995), .07, .045, "z", 24), "Satin", OAK); cone(.535, -.22, (.75, .45, .42)); cone(.585, -.205, (.62, .70, .40)); return t


def stove():
    """Cocotte: the pot of 1891, on its stove. Nobody has been told to stop."""
    t = Thing(); c = SOOT
    t.add(box(0, 0, .45, 1.10, .66, .56, r=.012), "Rough", IRON); t.add(box(0, 0, .755, 1.22, .76, .05, r=.014, seg=3), "Rough", IRON); t.add(box(0, -.40, .70, 1.16, .018, .018, r=.006), "Metal", BRASS)
    for x in (-.52, .52): t.rod((x, -.33, .70), (x, -.40, .70), .008, BRASS)
    for x in (-.48, .48):
        for y in (-.26, .26): t.add(tube(bsp(np.array([(x, y, .20), (x * 1.06, y * 1.10, .12), (x * 1.02, y * 1.04, .05), (x * 1.08, y * 1.14, .0)]), 10), [.040, .038, .036, .032, .028, .026, .025, .026, .030, .034], 10), "Rough", IRON)
    for x, w in ((-.27, .46), (.27, .46)):
        t.add(box(x, -.335, .45, w, .022, .42, r=.010, seg=3), "Rough", IRON); t.add(box(x, -.348, .45, w - .10, .010, .32, r=.008), "Gloss", (.62, .20, .035) if x < 0 else (.70, .66, .56)); t.add(tube([(x - .05, -.36, .60), (x, -.385, .605), (x + .05, -.36, .60)], .008, 8), "Metal", BRASS)
    t.add(box(-.27, -.362, .32, .30, .012, .05), "Lit", (1.0, .30, .06))
    for x, y, r in ((-.32, .02, .17), (.10, .02, .13), (.42, .02, .13)): t.add(ring(r, .006, 40, 6).move(x, y, .782), "Rough", (.05, .05, .05))
    t.add(cyl((.38, .22, 1.40), .075, 1.24, "z", 28), "Rough", IRON); t.add(ring(.080, .010, 32, 8).move(.38, .22, 1.0), "Rough", IRON); t.add(ring(.080, .010, 32, 8).move(.38, .22, 1.55), "Rough", IRON); t.turn([(0, .10), (.11, .02), (.12, 0), (.10, 0), (0, .07)][::-1], IRON, "Rough", (.38, .22, 2.02))
    O, z = (.80, .19, .025), .785; t.turn([(0, 0), (.155, 0), (.178, .020), (.188, .06), (.190, .150), (.196, .154), (.196, .162), (.180, .164), (0, .150)], O, "Gloss", (-.32, .02, z), 48); t.turn([(0, .062), (.05, .060), (.12, .040), (.180, .010), (.194, 0), (.180, -.004), (0, -.004)][::-1], O, "Gloss", (-.32, .02, z + .166), 48); t.turn([(0, 0), (.012, 0), (.010, .014), (.022, .024), (.022, .034), (.012, .040), (0, .041)], BRASS, "Metal", (-.32, .02, z + .226), 20)
    for s in (-1, 1): t.add(tube(bsp(np.array([(-.32 + s * .185, -.035, z + .125), (-.32 + s * .230, -.030, z + .130), (-.32 + s * .238, .02, z + .131), (-.32 + s * .230, .070, z + .130), (-.32 + s * .185, .075, z + .125)]), 14), .012, 10), "Gloss", O)
    t.add(tube([(.10, -.12, .80), (.20, -.30, .80), (.24, -.36, .80)], [.022, .009, .010], 10), "Satin", OAK); return t


def telescope():
    """Kometa: the professor's brass refractor, and the note of the time at which she missed it."""
    t = Thing(); a = 38; R = lambda p: p.rot("x", a).move(0, .02, 1.42)
    P = [(0, -.72), (.030, -.72), (.030, -.60), (.038, -.60), (.038, -.42), (.050, -.42), (.050, -.10), (.056, -.10), (.056, -.04), (.062, -.04), (.062, .66), (.070, .66), (.070, .80), (.064, .80), (.062, .72), (0, .72)]; t.add(R(lathe(P, 36, "y")), "Metal", BRASS); t.add(R(lathe([(.063, .02), (.0650, .02), (.0650, .60), (.063, .60)], 36, "y")), "Satin", OXBLOOD); t.add(R(cyl((0, .735, 0), .060, .004, "y", 32)), "Gloss", (.02, .03, .05))
    t.add(R(tube([(.0, -.30, .085), (.0, 0, .085), (0, .12, .085)], .014, 12)), "Metal", BRASS); t.add(R(cyl((.075, -.50, 0), .022, .025, "x", 20)), "Metal", BRASS)
    # it points over the visitor's head: eyepiece low, at the front
    t.add(sphere((0, 0, 1.36), .055, 20), "Metal", BRASS); t.add(cyl((0, 0, 1.22), .035, .22, "z", 24), "Metal", BRASS); t.add(cyl((0, 0, 1.12), .085, .035, "z", 28), "Satin", OAK)
    for k in range(3):
        b = math.radians(90 + 120 * k); e = np.array([.58 * math.cos(b), .58 * math.sin(b), 0]); u = np.array([-math.sin(b), math.cos(b), 0]) * .035; s = np.array([.07 * math.cos(b), .07 * math.sin(b), 1.12]); mid = s + (e - s) * .55
        for q in (-1, 1): t.rod(s + u * q, mid + u * q * .5, .014, OAK, "Satin", 10)
        t.rod(s + (e - s) * .42, e + [0, 0, .02], .016, OAK, "Satin", 12, .011); t.add(ring(.026, .006, 20, 8).rot("x", 0).move(*(s + (e - s) * .46)), "Metal", BRASS); t.turn([(0, 0), (.016, .0), (.018, .03), (0, .032)], BRASS, "Metal", tuple(e), 14)
    t.add(tube(bsp(np.array([(.2, .118, .40), (0, .0, .34), (-.2, .118, .40)]), 10), .004, 6), "Metal", BRASS)
    t.box(.62, .06, 0, .36, .30, .70, WALNUT, "Satin", r=.008); t.box(.62, .06, .70, .42, .36, .03, WALNUT, "Satin", r=.008); t.turn([(0, 0), (.05, 0), (.052, .01), (.045, .016), (.045, .055), (0, .06)], BRASS, "Metal", (.62, .10, .73)); t.add(box(.60, -.04, .7325, .13, .10, .003).rot("z", 12, (.6, -.04, 0)), "Matte", CREAM); return t


def kiuas():
    """Kiuas: Aino Kuuma's first stove. Eleven minutes."""
    t = Thing(); q = np.random.default_rng(3)
    t.add(box(0, 0, .03, 1.50, 1.10, .06, r=.004), "Matte", (.34, .33, .31)); t.add(cyl((0, 0, .47), .33, .62, "z", 40), "Rough", SOOT)
    for z in (.18, .46, .76): t.add(ring(.335, .012, 48, 8).move(0, 0, z), "Rough", IRON)
    for k in range(4): b = math.radians(45 + 90 * k); t.rod((.25 * math.cos(b), .25 * math.sin(b), .06), (.25 * math.cos(b), .25 * math.sin(b), .20), .022, IRON, "Rough")
    t.add(box(0, -.33, .42, .28, .05, .24, r=.012, seg=3), "Rough", IRON); t.add(box(0, -.358, .42, .19, .008, .11), "Lit", (1.0, .32, .07)); t.add(tube([(.16, -.355, .37), (.17, -.39, .42), (.16, -.355, .47)], .008, 8), "Metal", BRASS); t.add(text("1898", .055, .003).move(0, -.352, .555), "Metal", BRASS)
    import bmesh
    def rock(c, r):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        for _ in range(7): n = q.normal(size=3); n /= np.linalg.norm(n); e = V @ n - q.uniform(.60, .88); V = V - np.outer(np.maximum(e, 0), n)
        return Part(V * r * q.uniform(.8, 1.2, 3) + c, T, "Skin", ang=30)
    for k in range(46):
        l = k // 16; m = 16 if l < 2 else 14; b = 2 * math.pi * (k % 16) / 16 + l * .2; d = (.27, .20, .10)[l] * q.uniform(.75, 1.08); g = q.uniform(.13, .26); t.add(rock((d * math.cos(b), d * math.sin(b), (.80, .87, .93)[l]), q.uniform(.062, .088)), "Matte", (g, g * .97, g * .93))
    t.add(cyl((0, .20, 1.72), .062, 1.76, "z", 24), "Rough", SOOT); t.add(ring(.067, .008, 28, 8).move(0, .20, 1.45), "Rough", IRON)
    # bucket and ladle, and a bundle of birch
    x, y = .56, -.24; S = 18
    for k in range(S): b0, b1 = 2 * math.pi * k / S + .012, 2 * math.pi * (k + 1) / S - .012; g = q.uniform(.85, 1.1); f = lambda r, z, b: (x + r * math.cos(b), y + r * math.sin(b), z); bb = np.linspace(b0, b1, 4); t.add(skin([np.array([f(r, z, b) for b in bb] + [f(r - .016, z, b) for b in bb[::-1]]) for r, z in ((.118, .06), (.142, .34))]), "Satin", tuple(np.array(PINE) * g))
    t.add(cyl((x, y, .075), .115, .02, "z", 24), "Satin", PINE); t.add(cyl((x, y, .285), .125, .004, "z", 28), "Gloss", (.05, .07, .08))
    for r, z in ((.1225, .12), (.1375, .28)): t.add(ring(r, .006, 40, 6).scale(1, 1, 1.8).move(x, y, z), "Metal", COPPER)
    t.add(tube([(x + .05, y - .02, .20), (x + .03, y + .02, .40), (x - .03, y + .10, .74)], [.012, .010, .013], 10), "Satin", PINE); t.add(tube(bsp(np.array([(x - .142, y, .33), (x - .13, y, .46), (x, y, .52), (x + .13, y, .46), (x + .142, y, .33)]), 18), .006, 8), "Metal", COPPER)
    for k in range(9): t.add(box(-.58 + (k % 5) * .062 + (k // 5) * .031, .02, .095 + (k // 5) * .056, .058, .34, .056, r=.022, seg=2), "Matte", (.72, .66, .56)); 
    return t


def brollies():
    """Corrigan: the stand by the door. Take one. Bring it back when it stops."""
    t = Thing(); G = (.012, .10, .045)
    t.add(ring(.27, .014, 48, 10).move(0, 0, .60), "Metal", BRASS); t.add(ring(.27, .014, 48, 10).move(0, 0, .30), "Metal", BRASS); t.turn([(0, .0), (.30, 0), (.31, .015), (.30, .06), (.285, .06), (.28, .025), (0, .022)], IRON, "Rough", n=48); t.add(cyl((0, 0, .03), .275, .004, "z", 40), "Gloss", (.03, .04, .045))
    for k in range(8): b = math.radians(45 * k + 10); t.rod((.275 * math.cos(b), .275 * math.sin(b), .05), (.27 * math.cos(b), .27 * math.sin(b), .61), .007, BRASS)
    def closed(x, y, lean, turn_, c, wood):
        u = Thing(); prof = [(0, 0), (.004, .0), (.006, .06), (.012, .10), (.030, .30), (.038, .52), (.034, .70), (.020, .74), (.011, .75), (0, .75)]; n = 40; p = lathe(prof, n, "z"); a = np.arctan2(p.V[:, 1], p.V[:, 0]); r = np.hypot(p.V[:, 0], p.V[:, 1]); k = 1 + .22 * np.cos(8 * a + p.V[:, 2] * 5) * (r > .015); p.V[:, 0] *= k; p.V[:, 1] *= k; p.ang = 50
        u.add(p, "Cloth", c); u.rod((0, 0, .74), (0, 0, .84), .0085, wood, "Satin"); u.add(ring(.040, .005, 30, 8).scale(1, 1, 3).move(0, 0, .50), "Cloth", tuple(np.array(c) * .6)); u.add(tube(bsp(np.array([(0, 0, .83), (0, 0, .90), (.012, 0, .955), (.055, 0, .975), (.095, 0, .945), (.098, 0, .905)]), 18), .0115, 12), "Satin", wood); u.add(cyl((0, 0, .845), .0125, .02, "z", 16), "Metal", BRASS)
        for m, p, q, ao in u.g: t.add(p.rot("z", turn_).rot("y", lean[0]).rot("x", lean[1]).move(x, y, .035), m, q, ao)
    closed(.10, -.06, (9, 5), 20, G, OAK); closed(-.12, -.05, (-10, 4), 160, INK, WALNUT); closed(.02, .13, (2, -9), 250, (.25, .02, .03), OAK); closed(-.06, .05, (-5, -7), 80, G, WALNUT); closed(.15, .08, (11, -4), 330, (.62, .56, .42), OAK)
    # one is open, drying
    N = 8; R = .56; rings = []
    for f in np.linspace(.02, 1, 12):
        th = f * 1.12; a = np.linspace(0, 2 * np.pi, N * 6, endpoint=False); s = np.abs(((a / (2 * np.pi) * N) % 1) - .5) * 2; rr = R * math.sin(th) / math.sin(1.12) * (1 - .055 * f * (1 - s ** 2)); z = R * .92 * (math.cos(th) - math.cos(1.12)) / (1 - math.cos(1.12)) * .62 - .035 * f * f * (1 - s ** 2) * 0; rings.append(np.c_[rr * np.cos(a), rr * np.sin(a), np.full(len(a), z)])
    outer = np.array(rings); inner = outer * [.985, .985, 1] - [0, 0, .006]; p = join(skin(outer, cap=False), skin(inner[::-1], cap=False)); p.ang = 28; o = Thing(); o.g.append(("Cloth", p, G, 1)); o.rod((0, 0, .36), (0, 0, -.46), .007, WALNUT, "Satin"); o.add(tube(bsp(np.array([(0, 0, -.46), (0, 0, -.52), (.012, 0, -.57), (.055, 0, -.59), (.095, 0, -.56), (.098, 0, -.52)]), 16), .0115, 12), "Satin", WALNUT); o.rod((0, 0, .35), (0, 0, .42), .006, BRASS)
    for k in range(N): b = 2 * math.pi * k / N; zz = lambda f: R * .92 * (math.cos(f * 1.12) - math.cos(1.12)) / (1 - math.cos(1.12)) * .62 - .011; rr = lambda f: R * math.sin(f * 1.12) / math.sin(1.12) * .985; o.add(tube([(rr(f) * math.cos(b), rr(f) * math.sin(b), zz(f)) for f in (.02, .3, .55, .8, .985)], .0035, 5), "Metal", STEEL); 
    for m, p, c, q in o.g: t.add(p.rot("x", 62).rot("z", -28).move(.86, .06, .515), m, c, q)
    return t


def wardrobe():
    """Hemvik: the wardrobe of 1948, 204 centimetres, and everything since that has come flat."""
    t = Thing(); c = (.62, .47, .30); W, D, H = 1.12, .58, 2.04
    for x in (-W / 2 + .02, W / 2 - .02): t.box(x, 0, 0, .036, D, H, c, "Satin")
    t.box(0, 0, H - .045, W + .06, D + .05, .045, c, "Satin", r=.008); t.box(0, 0, .07, W - .06, D - .02, .03, c, "Satin"); t.box(0, -D / 2 + .05, 0, W - .06, .02, .08, c, "Satin"); t.box(0, D / 2 - .01, .08, W - .06, .012, H - .12, c, "Satin")
    t.add(box(-W / 4 - .003, -D / 2 - .012, 1.05, W / 2 - .012, .024, H - .18, r=.005), "Satin", c)
    door = Thing(); door.box(.27, 0, -.93, .545, .024, H - .18, c, "Satin", r=.005); door.add(sphere((.505, -.03, .02), .018, 16), "Satin", WALNUT)
    for m, p, q, a in door.g: t.add(p.scale(-1, 1, 1).rot("z", 112).move(W / 2 - .008, -D / 2 - .012, 1.05), m, q, a)
    t.add(sphere((-.035, -D / 2 - .036, 1.07), .018, 16), "Satin", WALNUT); t.rod((-W / 2 + .03, .0, 1.80), (W / 2 - .03, .0, 1.80), .012, STEEL)
    for i, (x, q) in enumerate(((.12, (.05, .10, .22)), (.20, (.60, .55, .42)), (.30, (.10, .10, .10)))): # coats
        t.add(tube([(x, -.02, 1.80), (x, 0, 1.76), (x, 0, 1.73)], .003, 6), "Metal", STEEL); sh = np.array([(0, .045), (.07, .035), (.205, -.02), (.225, -.09), (.215, -.62), (.205, -.80), (.19, -.86)]); o = np.vstack([sh, sh[::-1] * [-1, 1]]); t.add(bevel(prism(o, "x", x - .028, x + .028).move(0, 0, 1.70), .020, 3), "Cloth", q)
    for i, (w, h, d, y) in enumerate(((.92, 1.34, .10, -.02), (.72, .98, .085, -.13), (.52, 1.16, .07, -.22))): # flat boxes, leaning
        t.add(box(0, 0, h / 2, w, d, h, r=.003).rot("x", -7).move(1.08 + .06 * i - .02, .22 + y, .01 + .004 * i), "Matte", (.42, .28, .165)); t.add(box(0, 0, h / 2, w + .002, d + .002, .045).rot("x", -7).move(1.08 + .06 * i - .02, .22 + y, .02), "Satin", (.46, .33, .20))
    t.box(.30, -.62, 0, .11, .075, .035, (.42, .28, .165)); t.add(cyl((.44, -.60, .006), .005, .038, "x", 10), "Metal", STEEL); t.add(cyl((.424, -.60, .006), .009, .005, "x", 12), "Metal", STEEL); return t # one screw too many


def movement():
    """Aubrecht: the ship's movement of 1889 that went for a walk."""
    t = Thing(); t.add(cyl((0, 0, .05), .62, .10, "z", 64), "Satin", WALNUT); t.add(ring(.60, .012, 64, 8).move(0, 0, .10), "Metal", BRASS)
    def gear(c, r, w, teeth, col, spokes=5, d=.016, mat="Metal"):
        a = np.linspace(0, 2 * np.pi, teeth * 4, endpoint=False); k = np.tile([0, 0, 1, 1], teeth); o = np.c_[(r + d * k) * np.cos(a), (r + d * k) * np.sin(a)]; p = cut(prism(o, "y", -w / 2, w / 2), prism(np.c_[r * .80 * np.cos(a), r * .80 * np.sin(a)], "y", -w, w)); t.add(p.move(*c), mat, col)
        for i in range(spokes): b = 2 * math.pi * i / spokes + r; t.add(box(r * .42, 0, 0, r * .84, w * .7, r * .11).rot("y", math.degrees(b)).move(*c), mat, col)
        t.add(cyl(c, r * .15, w * 1.8, "y", 24), mat, col); t.add(cyl(c, .016, .34, "y", 16), "Metal", STEEL); t.add(cyl((c[0], c[1] - w, c[2]), .010, .02, "y", 14), "Gloss", (.45, .02, .06))
    for y in (-.13, .13):
        o = np.array([(.60 * math.cos(b), .60 * math.sin(b)) for b in np.linspace(0, 2 * np.pi, 72, endpoint=False)]); p = prism(o, "y", y - .010, y + .010); H = [((-.17, .10), .235), ((.20, .22), .15), ((.24, -.14), .17), ((-.12, -.30), .13)]
        for (x, z), r in H: p = cut(p, cyl((x, y, z), r, .08, "y", 48))
        t.add(p.move(0, 0, .78), "Rough", (.92, .66, .30))
    for a in (30, 150, 210, 330): x, z = .555 * math.cos(math.radians(a)), .78 + .555 * math.sin(math.radians(a)); t.add(cyl((x, 0, z), .022, .30, "y", 18), "Metal", STEEL)
    gear((-.17, -.03, .88), .235, .030, 56, GOLD, 6); gear((.20, .02, 1.00), .145, .026, 34, GOLD, 5, .013); gear((.24, -.04, .64), .165, .026, 40, GOLD, 5, .013); gear((-.12, .03, .48), .125, .026, 30, GOLD, 4, .012)
    t.add(ring(.16, .010, 56, 10).rot("x", 90).move(-.17, -.17, .88), "Metal", STEEL); t.add(box(0, 0, 0, .31, .010, .022).rot("y", 28).move(-.17, -.17, .88), "Metal", STEEL)
    s = np.linspace(0, 9.5 * np.pi, 150); r = .025 + .0038 * s; t.add(tube(np.c_[-.17 + r * np.cos(s), np.full(150, -.185), .88 + r * np.sin(s)], .0022, 5), "Metal", (.04, .06, .30))
    for x in (-.34, .34): t.add(tube([(x, 0, .10), (x * .98, 0, .24), (x * .88, 0, .33)], [.040, .026, .034], 14), "Metal", BRASS)
    t.add(tube([(0, -.15, .78), (.0, -.30, .78), (0, -.36, .78)], .014, 12), "Metal", STEEL); key = cut(union(cyl((-.065, -.40, .78), .065, .022, "y", 28), cyl((.065, -.40, .78), .065, .022, "y", 28)), cyl((-.065, -.40, .78), .034, .06, "y", 24), cyl((.065, -.40, .78), .034, .06, "y", 24)); t.add(key, "Metal", STEEL); return t


def bales():
    """McKelvie: three bales from the woolshed, a gate that is shut, and the brush."""
    t = Thing(); O = (.86, .22, .015)
    def bale(x, y, z, rz, mark):
        p = box(0, 0, .36, 1.05, .70, .72, r=.07, seg=5); V = p.V; k = np.maximum(np.abs(V[:, 0]) / .52, np.abs(V[:, 1]) / .35); V[:, 0] *= 1 + .06 * np.cos(V[:, 2] / .72 * np.pi - np.pi / 2); V[:, 1] *= 1 + .08 * np.cos(V[:, 2] / .72 * np.pi - np.pi / 2); t.add(p.rot("z", rz).move(x, y, z), "Cloth", (.46, .39, .27))
        for u in (-.28, .28): q = np.array([(u, .39 * math.cos(b), .36 + .375 * math.sin(b)) for b in np.linspace(0, 2 * np.pi, 40, endpoint=False)]); m = np.maximum(np.abs(q[:, 1]) / .375, np.abs(q[:, 2] - .36) / .365); q[:, 1] /= m * 1.0; q[:, 2] = .36 + (q[:, 2] - .36) / m; t.add(tube(q, .005, 6, closed=True).rot("z", rz).move(x, y, z), "Matte", (.20, .15, .09))
        if mark: t.add(text(mark, .17, .002, bold=.004).move(0, -.379, .42).rot("z", rz).move(x, y, z), "Matte", O)
    bale(-.56, .08, 0, 4, "McK"); bale(.58, .10, 0, -5, "FLY"); bale(.02, .06, .72, 2, "1974")
    for z in (.30, .55, .80, 1.05, 1.28): t.rod((1.30, .30, z), (1.32, -.62, z), .013, STEEL, "Rough")
    for y in (.30, -.62): t.rod((1.30, y, .16), (1.30, y, 1.34), .020, STEEL, "Rough")
    t.rod((1.31, .28, .30), (1.31, -.60, 1.26), .010, STEEL, "Rough"); t.box(1.30, .42, 0, .13, .13, 1.45, (.30, .25, .20))
    t.turn([(0, 0), (.085, 0), (.100, .17), (.104, .175), (.096, .175), (.090, .15), (0, .15)], STEEL, "Rough", (-.62, -.58, 0), 28); t.add(cyl((-.62, -.58, .150), .090, .004, "z", 28), "Gloss", O); t.add(tube([(-.60, -.58, .10), (-.55, -.55, .24), (-.50, -.52, .36)], [.012, .011, .013], 10), "Satin", OAK); return t


def bell():
    """Tremblay-Ross: the bell from the church at Field, which is no longer rung."""
    t = Thing(); c = (.40, .33, .24)
    P = [(0, .62), (.06, .615), (.13, .60), (.175, .555), (.195, .48), (.215, .30), (.255, .15), (.325, .035), (.345, 0), (.325, -.005), (.300, .03), (.235, .15), (.195, .30), (.175, .47), (.13, .555), (0, .58)]; t.turn(P[::-1], BRONZE, "Metal", (0, 0, .62), 64, ang=50)
    for z, r in ((.105, .284), (.128, .268), (.47, .200), (.50, .196)): t.add(ring(r, .006, 64, 6).move(0, 0, .62 + z), "Metal", BRONZE)
    t.add(tube([(0, 0, 1.18), (0, 0, .82), (.01, 0, .64)], [.012, .014, .018], 10), "Rough", IRON); t.add(sphere((.01, 0, .625), .045, 18), "Rough", IRON)
    t.add(tube(bsp(np.array([(-.06, 0, 1.23), (-.05, 0, 1.32), (0, 0, 1.35), (.05, 0, 1.32), (.06, 0, 1.23)]), 14), .018, 10), "Metal", BRONZE); t.box(0, 0, 1.33, 1.24, .14, .15, c, "Matte", r=.010)
    for x in (-.55, .55):
        t.box(x, 0, 0, .14, .14, 1.50, c, "Matte", r=.010); t.box(x, 0, 0, .16, .94, .12, c, "Matte", r=.010)
        for s in (-1, 1): t.add(box(0, 0, 0, .10, .085, .72, r=.008).rot("x", s * 36).move(x, s * .235, .40), "Matte", c)
    # the roof still has last winter's snow on it
    r = np.array([(-.52, 1.50), (0, 1.86), (.52, 1.50), (.52, 1.46), (0, 1.81), (-.52, 1.46)]); t.add(prism(r, "x", -.80, .80), "Matte", (.16, .12, .09))
    a = np.linspace(-.50, .50, 25); top = 1.86 - np.abs(a) * .692; s = np.r_[np.c_[a, top + .002], np.c_[a[::-1], (top + .075 * (1 - (np.abs(a) / .53) ** 6) + .010 * np.sin(a * 17) - .06 * np.exp(-(a / .09) ** 2))[::-1]]]; p = bevel(prism(s, "x", -.76, .76), .012, 2); p.ang = 60; t.add(p, "Matte", (.86, .88, .90))
    t.add(tube(bsp(np.array([(.345, .0, 1.40), (.36, -.09, 1.30), (.34, -.11, .95), (.36, -.13, .62), (.33, -.12, .42)]), 20), .009, 8), "Cloth", (.55, .45, .30)); return t


def fan():
    """Zgraggen: the wheel off the sawmill, 1882, as it stood in the tunnel mouth."""
    t = Thing(); z = 1.10
    t.add(lathe([(.86, -.16), (.93, -.18), (.95, -.16), (.92, 0), (.95, .16), (.93, .18), (.86, .16), (.885, 0)], 72, "y").move(0, 0, z), "Rough", (.35, .035, .030)); t.add(cyl((0, 0, z), .16, .22, "y", 36), "Rough", IRON); t.add(cyl((0, -.14, z), .07, .10, "y", 24), "Metal", BRASS)
    for k in range(8):
        a = math.radians(45 * k + 8); rr = np.linspace(.12, .84, 7); R = []
        for q in rr: w = .10 + .085 * math.sin(min(1, (q - .1) / .55) * 1.9); tw = math.radians(52 - 26 * (q - .1) / .75); c, s = math.cos(tw), math.sin(tw); R.append(np.array([(x * c - y * s, x * s + y * c, q) for x, y in ((-w, -.008), (w, -.008), (w * 1.02, 0), (w, .010), (-w, .010), (-w * 1.02, 0))]))
        p = skin(R); p.ang = 40; t.add(p.rot("y", math.degrees(a)).move(0, 0, z), "Satin", OAK)
        for u, v in ((.17, -.02), (.24, -.02)): t.add(sphere((v, -.045, u), .010, 10).rot("y", math.degrees(a)).move(0, 0, z), "Rough", IRON)
    for x in (-.78, .78):
        t.add(box(0, 0, .52, .13, .34, 1.06, r=.010).rot("y", -math.copysign(9, x)).move(x * 1.06, 0, 0), "Matte", (.24, .16, .10))
    t.box(0, 0, 0, 2.15, .60, .14, (.24, .16, .10), "Matte", r=.010); t.add(text("ES ZIEHT", .10, .004, bold=.003).move(0, -.302, .072), "Metal", BRASS); return t


def stork():
    """Valdeoro: the stork from the workshop chimney, gilded, back as well as front."""
    def f(X, Y, Z, h):
        Y = np.abs(Y); b = soft(egg(X, Y, Z, (0, 0, .62), (.25, .115, .135)), egg(X, Y, Z, (-.20, 0, .585), (.20, .085, .085)), k=.12)
        b = soft(b, limb(X, Y, Z, [(.16, 0, .68), (.255, 0, .80), (.235, 0, .95), (.215, 0, 1.06), (.255, 0, 1.145)], [.085, .046, .033, .031, .036]), k=.07); b = soft(b, egg(X, Y, Z, (.275, 0, 1.165), (.058, .040, .042)), k=.03)
        b = soft(b, egg(X, Y, Z, (-.06, .105, .64), (.23, .030, .100)), k=.04); return soft(b, limb(X, Y, Z, [(-.05, .055, .54), (-.03, .055, .44)], [.048, .022]), k=.05)
    t = Thing(); q = np.random.default_rng(9); p = Blob(f, (-.48, -.22, .36), (.42, .22, 1.26), .0095, keep=.22); S = Part(p.V, p.T, "Skin", ang=60).rot("z", -24).move(-.06, 0, 1.06); t.add(S, "Metal", GOLD); g = lambda P, r, c=GOLD, m="Metal": t.add(tube(P, r, 10).rot("z", -24).move(-.06, 0, 1.06), m, c)
    g([(.315, 0, 1.166), (.42, 0, 1.150), (.565, 0, 1.128)], [.021, .013, .002]); g([(-.03, .055, .46), (-.045, .055, .24), (-.03, .055, .03)], .009); g([(-.03, -.055, .46), (.09, -.060, .36), (.02, -.056, .24)], .009)
    for a in (-35, 0, 35, 180): g([(-.03, .055, .035), (-.03 + .06 * math.cos(math.radians(a)), .055 + .06 * math.sin(math.radians(a)), .022)], [.008, .004])
    # the nest on the chimney
    for k in range(230):
        a = q.uniform(0, 6.283); r = q.uniform(.24, .44); z = 1.00 + q.uniform(-.10, .075) * (r / .40); l = q.uniform(.16, .30); d = a + math.pi / 2 + q.normal(0, .5); c = np.array([r * math.cos(a), r * math.sin(a), z]); u = np.array([math.cos(d), math.sin(d), q.normal(0, .22)]) * l; b = q.uniform(.7, 1.3); t.rod(c - u, c + u, q.uniform(.004, .008), (.22 * b, .15 * b, .09 * b), "Matte", 5)
    t.turn([(0, .95), (.36, .95), (.40, .985), (.25, 1.005), (0, 1.0)][::-1], (.12, .085, .055), "Matte", n=32)
    for r in range(11):
        w, h = .62, .082; cuts = [0, 1 / 3, 2 / 3, 1] if r % 2 else [0, 1 / 6, .5, 5 / 6, 1]
        for (dx, dy) in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            e = 0 if dy else .10 # the two outer faces run through to the corners, the others stop behind them
            for u0, u1 in zip(cuts[:-1], cuts[1:]):
                a, z = -w / 2 + e + (w - 2 * e) * u0, -w / 2 + e + (w - 2 * e) * u1; b = q.uniform(.75, 1.2); m, l = (a + z) / 2, z - a - .009; t.box(m if dy else dx * (w / 2 - .05), dy * (w / 2 - .05) if dy else m, r * h, l if dy else .10, .10 if dy else l, h - .009, (.36 * b, .155 * b, .085 * b), "Matte", r=.005, seg=1)
    t.box(0, 0, 0, .56, .56, .90, (.36, .33, .28)); t.box(0, 0, .90, .72, .72, .055, (.40, .36, .30), r=.006); return t


def breakfast():
    """Achim: the first keep-warm cooker, still on, and the cat, who has had the same idea."""
    t = Thing(); c = WALNUT; t.add(prism(rpoly([(-.62, -.36, .05), (.62, -.36, .05), (.62, .36, .05), (-.62, .36, .05)], 6), "z", .30, .335), "Gloss", c); t.add(prism(rpoly([(-.52, -.28), (.52, -.28), (.52, .28), (-.52, .28)], 2), "z", .24, .30), "Satin", c)
    for x in (-.50, .50):
        for y in (-.27, .27): t.add(tube(bsp(np.array([(x, y, .29), (x * 1.06, y * 1.10, .20), (x * 1.0, y * 1.0, .09), (x * 1.07, y * 1.13, 0)]), 10), [.034, .036, .034, .028, .023, .020, .019, .020, .024, .028], 10), "Satin", c)
    t.add(box(0, 0, .015, 2.0, 1.35, .03, r=.010), "Cloth", (.42, .36, .24)) # a mat of its own
    x, y, z = -.24, .02, .335; W = (.80, .78, .72); t.turn([(0, 0), (.13, 0), (.150, .012), (.158, .05), (.160, .150), (.156, .170), (.150, .176), (.146, .210), (.110, .240), (.045, .252), (0, .253)], W, "Gloss", (x, y, z), 48); t.add(ring(.158, .005, 48, 8).move(x, y, z + .172), "Metal", SILVER); t.turn([(0, 0), (.034, 0), (.036, .012), (.026, .026), (0, .028)], INK, "Satin", (x, y, z + .250), 20)
    t.add(box(x, y - .158, z + .078, .100, .020, .085, r=.008, seg=3), "Satin", SOOT); t.add(cyl((x, y - .171, z + .098), .0125, .010, "y", 20), "Lit", (1.0, .48, .08)); t.add(box(x, y - .172, z + .058, .030, .012, .018, r=.004), "Satin", (.70, .08, .05))
    t.turn([(0, 0), (.026, 0), (.030, .010), (.056, .040), (.062, .055), (.058, .056), (.048, .040), (0, .018)], BRASS, "Metal", (.14, -.17, z), 32); t.turn([(0, .054), (.030, .060), (.056, .052), (.050, .046), (0, .046)][::-1], (.85, .84, .80), "Matte", (.14, -.17, z), 28); t.rod((.24, -.25, z + .006), (.26, -.05, z + .006), .0035, STEEL, "Metal", 8); t.rod((.255, -.25, z + .006), (.275, -.05, z + .006), .0035, STEEL, "Metal", 8)
    # the cat, asleep against the warm side
    def cat(X, Y, Z, h):
        P = [(.125 * math.cos(q), .105 * math.sin(q), .070) for q in np.linspace(.35, 4.3, 9)]; b = limb(X, Y, Z, P, [.050, .062, .075, .083, .086, .085, .080, .070, .055]); b = soft(b, egg(X, Y, Z, (.0, .0, .050), (.085, .07, .05)), k=.05)
        hd = egg(X, Y, Z, (.105, -.055, .072), (.058, .054, .046)); hd = soft(hd, egg(X, Y, Z, (.120, -.102, .060), (.026, .022, .020)), k=.03)
        for s in (-1, 1): hd = soft(hd, limb(X, Y, Z, [(.105 + s * .030, -.042, .105), (.108 + s * .039, -.040, .142)], [.017, .003], squash=(1, .55, 1)), k=.016)
        b = soft(b, hd, k=.02); T = [(-.05, -.098, .045), (.0, -.145, .035), (.06, -.155, .032), (.125, -.150, .030), (.165, -.118, .030)]; return soft(b, limb(X, Y, Z, T, [.030, .026, .024, .022, .017]), k=.018)
    h = .0062; lo, hi = np.array([-.25, -.22, -.015]), np.array([.25, .24, .19]); G = [np.arange(lo[i], hi[i], h) for i in range(3)]; X, Y, Z = np.meshgrid(*G, indexing="ij"); from kit.blob import nets, gaussian_filter; F = gaussian_filter(np.maximum(cat(X, Y, Z, h), -(Z - .002)), 1.0); V, Q = nets(F, lo, h); T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    me = to_mesh(Part(V, T, "Skin")); ob = bpy.data.objects.new("cat", me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new("d", "DECIMATE"); md.ratio = .30; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); V, T, _ = from_mesh(m2); ev.to_mesh_clear(); bpy.data.objects.remove(ob)
    a, b, d = (V[T[:, i]] for i in range(3)); T = T[:, ::-1] if np.sum(np.cross(a, b) * d) < 0 else T; p = Part(V, T, "Skin", ang=70); fc = V[T].mean(1); st = (np.sin(np.arctan2(fc[:, 1], fc[:, 0]) * 11) > .35) & (fc[:, 2] > .075); wh = (fc[:, 2] < .045) & (fc[:, 1] < -.06); st &= ~wh; k = lambda m: Part(V, T[m], "Skin", ang=70).compact()
    at = lambda q: q.rot("z", 0).move(.33, .10, .335); t.add(at(k(~st & ~wh)), "Cloth", (.52, .24, .075)); t.add(at(k(st)), "Cloth", (.30, .115, .030)); t.add(at(k(wh)), "Cloth", (.78, .70, .58)) if wh.any() else None
    for x, y in ((-.36, -.60), (.42, -.62)): t.add(box(x, y + .04, .065, .44, .40, .07, r=.030, seg=4), "Cloth", (.08, .11, .24) if x < 0 else (.42, .08, .07))
    return t


def basket():
    """Krummbein: his basket. It is as long as he is."""
    t = Thing(); A, Bx = 1.12, .50; N = 96; a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    def loop(f, z, w=0, ph=0): d = f + w * np.cos(a * N / 4 + ph); s = .5 + .5 * np.cos(2 * a); return np.c_[(A + d - .06) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72, (Bx + d - .06) * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .72, np.full(N, z) - (np.exp(-((a - 1.5 * np.pi) / .62) ** 2) * max(0, z - .14) * .62)]
    for k in range(11): z = .03 + k * .031; f = .02 + .050 * (k / 10) ** 1.4; t.add(tube(loop(f, z, .008, k * math.pi), .0165, 7, closed=True), "Matte", tuple(np.array((.40, .245, .115)) * (.88 + .16 * (k % 2))))
    t.add(tube(loop(.075, .385), .027, 10, closed=True), "Matte", (.33, .19, .085))
    o = loop(-.03, .06)[:, :2]; R = [np.c_[o * q, np.full(N, z)] for q, z in ((.985, .03), (1.0, .09), (.985, .150), (.93, .172), (.70, .160), (.35, .152), (.02, .150))]; p = skin(R); p.ang = 60; t.add(p, "Cloth", (.10, .22, .20))
    P = np.array([(-.95, .30, .20), (-.50, .37, .205), (0, .385, .21), (.50, .37, .205), (.95, .30, .20)]); q = tube(bsp(P, 30), [.02 + .058 * math.sin(np.pi * min(1, i / 29 * .96 + .02)) ** .4 for i in range(30)], 14); q.ang = 60; t.add(q, "Cloth", (.72, .62, .44)) # bolster
    for s in (-1, 1): t.add(cyl((.40, -.02, .195), .017, .20, "x", 14).rot("z", 24, (.40, -.02, 0)), "Satin", (.80, .75, .64)); break
    for u in (-.10, .10):
        for v in (-.017, .017): t.add(sphere((.40 + u, -.02 + v, .195), .025, 14).rot("z", 24, (.40, -.02, 0)), "Satin", (.80, .75, .64))
    t.add(sphere((-.52, -.06, .215), .050, 20), "Cloth", (.60, .06, .05)); t.turn([(0, 0), (.13, 0), (.135, .010), (.112, .070), (.104, .070), (.092, .025), (0, .022)], (.62, .30, .06), "Gloss", (1.44, -.22, 0), 40); t.add(cyl((1.44, -.22, .046), .096, .004, "z", 32), "Gloss", (.05, .07, .08)); return t


# ---------------------------------------------------------------- the garage
def sofa():
    t = Thing(); c = (.055, .052, .050)
    t.add(box(0, .02, .20, 2.30, .92, .16, r=.02, seg=3), "Satin", INK)
    for x in (-.52, .52): t.add(box(x, -.06, .36, 1.02, .74, .19, r=.050, seg=5), "Cloth", c); t.add(box(x, .36, .60, 1.02, .22, .44, r=.070, seg=5).rot("x", -10, (0, .36, .4)), "Cloth", c)
    for x in (-1.12, 1.12): t.add(box(x, .02, .36, .20, .94, .48, r=.050, seg=5), "Cloth", c)
    for x in (-1.0, 1.0):
        for y in (-.34, .38): t.rod((x, y, 0), (x, y, .13), .016, STEEL, "Metal")
    t.add(box(-.78, .15, .56, .42, .15, .40, r=.055, seg=5).rot("x", -16, (0, .15, .5)).rot("z", 8, (-.78, .15, 0)), "Cloth", (.50, .055, .040)); return t


def table():
    t = Thing(); t.add(box(0, 0, .335, 1.15, .62, .020, r=.006), "Glass", (.30, .34, .35))
    for x in (-.48, .48): t.add(tube([(x, -.25, .325), (x, -.25, .012), (x, .25, .012), (x, .25, .325)], .012, 10), "Metal", STEEL)
    t.add(box(0, 0, 0, .23, .30, .010).rot("z", 14).move(-.26, .02, .351), "Satin", (.45, .04, .04)); t.add(box(0, 0, 0, .23, .30, .008).rot("z", -6).move(-.24, .03, .361), "Satin", (.70, .68, .62)); t.turn([(0, 0), (.030, 0), (.036, .010), (.038, .085), (.034, .085), (.032, .015), (0, .012)], (.80, .79, .76), "Gloss", (.30, -.10, .345), 28); t.add(cyl((.30, -.10, .41), .033, .003, "z", 24), "Gloss", (.05, .025, .012)); t.add(ring(.020, .0045, 20, 8).rot("x", 90).move(.352, -.10, .388), "Gloss", (.80, .79, .76)); return t


def shelf():
    """Three metres of shelf for whatever has been won."""
    t = Thing(); W, H, D = 3.0, 2.1, .36
    for x in (-W / 2, 0, W / 2):
        for y in (-D / 2 + .012, D / 2 - .012): t.box(x, y, 0, .024, .024, H, IRON, "Rough", r=.002)
    for z in (.18, .80, 1.40, 2.06): t.box(0, 0, z, W + .02, D, .030, WALNUT, "Satin", r=.004)
    for z in (.80, 1.40, 2.06): t.box(0, D / 2 - .03, z - .012, W - .08, .012, .008, (1, .86, .66), "Lit", r=0)
    t.add(box(-1.10, 0, .34, .56, .28, .26, r=.006), "Matte", (.10, .11, .12)); q = np.random.default_rng(4)
    x = .16
    for i in range(16): w = q.uniform(.022, .045); h = q.uniform(.24, .33); g = [(.42, .05, .05), (.70, .66, .56), (.06, .10, .18), (.05, .05, .05), (.12, .22, .16)][q.integers(5)]; t.box(x + w / 2, .02, .21, w - .002, .22, h, g, "Satin", r=.002, seg=1); x += w
    return t


def workbench():
    t = Thing(); W = 2.6; S, R = STEEL, (.46, .030, .028)
    t.add(box(0, 0, .885, W, .70, .05, r=.006), "Rough", S)
    for x in (-W / 2 + .05, W / 2 - .05):
        for y in (-.29, .29): t.box(x, y, 0, .06, .06, .86, IRON, "Rough")
    t.box(0, .02, .20, W - .12, .56, .03, IRON, "Rough"); t.box(0, .33, .91, W, .025, 1.05, (.055, .058, .064), "Satin") # pegboard
    for i in range(3): # drawers
        t.box(-.83, -.30, .62 - .20 * i, .72, .10, .185, R, "Gloss", r=.006); t.box(-.83, -.355, .72 - .20 * i, .60, .012, .020, S, "Metal", r=.004)
    t.box(-.83, .02, .20, .74, .58, .64, INK, "Satin")
    y = .310; spanner = lambda x, z, l: (t.box(x, y, z - l / 2, .016, .008, l, SILVER, "Metal", r=.003), t.add(cut(cyl((x, y, z + l / 2), .021, .010, "y", 20), box(x, y, z + l / 2 + .014, .019, .03, .03)), "Metal", SILVER), t.add(cut(cyl((x, y, z - l / 2), .019, .010, "y", 20), cyl((x, y, z - l / 2), .010, .03, "y", 6)), "Metal", SILVER))
    for i in range(9): spanner(-.95 + i * .085, 1.55 - .012 * i, .30 - .018 * i)
    for i in range(6): x = .02 + i * .075; t.add(tube([(x, y, 1.66), (x, y, 1.60), (x, y, 1.575)], [.014, .015, .010], 10), "Gloss", (.75, .10, .04) if i % 2 else (.80, .60, .05)); t.rod((x, y, 1.58), (x, y, 1.42 + .012 * i), .004, SILVER, "Metal", 8)
    for i, x in enumerate((.62, .80)): t.rod((x, y, 1.30), (x, y, 1.62), .013, OAK, "Satin"); t.add(cyl((x, y - .0, 1.63), .020 + .004 * i, .11, "x", 18), "Rough", IRON)
    t.add(ring(.10, .014, 36, 10).rot("x", 90).move(1.05, y, 1.55), "Matte", (.60, .25, .02)); t.add(ring(.083, .012, 36, 10).rot("x", 90).move(1.05, y - .02, 1.555), "Matte", (.60, .25, .02))
    x = .85; t.box(x, -.22, .91, .16, .22, .05, (.04, .12, .22), "Satin", r=.010); t.box(x, -.16, .96, .12, .09, .12, (.04, .12, .22), "Satin", r=.012); t.box(x, -.30, .97, .12, .06, .11, (.04, .12, .22), "Satin", r=.012); t.add(cyl((x, -.37, 1.0), .012, .12, "y", 14), "Metal", S); t.add(cyl((x, -.42, 1.0), .007, .22, "x", 12), "Metal", S)
    t.box(-.15, -.05, .91, .42, .24, .006, (.50, .48, .42), "Cloth"); t.turn([(0, 0), (.045, 0), (.045, .12), (.020, .15), (.012, .17), (0, .172)], (.70, .52, .04), "Gloss", (.42, .12, .91), 24); t.add(tube([(.42, .12, 1.08), (.42, .10, 1.11), (.45, .02, 1.12)], .005, 8), "Metal", S)
    for k in range(3): t.add(lathe([(.045, -.012), (.052, -.012), (.052, .012), (.045, .012)], 28, "z").move(-.22 + .115 * k, -.05, .930), "Metal", SILVER) # three piston rings, or three quarters of a joke
    return t


def tyres():
    t = Thing(); P = [(.205, -.10), (.235, -.115), (.300, -.118), (.325, -.095), (.333, -.06), (.334, 0), (.333, .06), (.325, .095), (.300, .118), (.235, .115), (.205, .10), (.215, 0)]
    for k in range(4): t.turn(P, (.022, .022, .023), "Matte", (.012 * (k % 2), .01 * (k % 3), .118 + .236 * k), 44, ang=40)
    for k in range(4):
        for r in (-.045, 0, .045): t.add(ring(.3345, .0035, 44, 4).move(.012 * (k % 2), .01 * (k % 3), .118 + .236 * k + r), "Matte", (.004, .004, .004))
    return t


def lamp():
    t = Thing(); t.add(cyl((0, 0, .02), .16, .04, "z", 36), "Rough", IRON); t.add(tube(bsp(np.array([(0, 0, .04), (0, 0, .9), (0, 0, 1.55), (.12, -.10, 1.90), (.42, -.34, 1.98), (.66, -.54, 1.84)]), 40), .011, 10), "Metal", STEEL)
    t.turn([(0, .15), (.03, .148), (.06, .12), (.17, 0), (.166, -.002), (.052, .108), (0, .12)][::-1], INK, "Satin", (.68, -.555, 1.70), 36); t.add(sphere((.68, -.555, 1.765), .045, 16), "Lit", (1, .78, .50)); return t


def helmet():
    def f(X, Y, Z):
        Y = np.abs(Y); b = soft(egg(X, Y, Z, (0, 0, .15), (.142, .118, .132)), egg(X, Y, Z, (.055, 0, .075), (.105, .092, .075)), k=.06); return np.maximum(b, .010 - Z)
    def out(O, D): # how far along every ray the shell is
        lo, hi = np.zeros(len(D)), np.full(len(D), .3)
        for _ in range(26): m = (lo + hi) / 2; q = O + D * m[:, None]; i = f(*q.T) < 0; lo, hi = np.where(i, m, lo), np.where(i, hi, m)
        return O + D * lo[:, None]
    A = np.radians(np.r_[np.linspace(-180, -72, 15), np.linspace(-66, 66, 23), np.linspace(72, 180, 15)]); E = np.radians(np.r_[np.linspace(-89, -17, 10), np.linspace(-13, 14, 7), np.linspace(18, 89, 13)]); aa, ee = np.meshgrid(A, E, indexing="ij"); D = np.c_[(np.cos(aa) * np.cos(ee)).ravel(), (np.sin(aa) * np.cos(ee)).ravel(), np.sin(ee).ravel()]; P = out(np.tile([0.0, 0, .14], (len(D), 1)), D); n = len(E); t = Thing()
    i, j = np.meshgrid(np.arange(len(A) - 1), np.arange(n - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); q = i * n + j; v = (np.abs(A[i] + A[i + 1]) / 2 < math.radians(66)) & (E[j] > math.radians(-13.5)) & (E[j + 1] < math.radians(14.5))
    for m, c, mt in ((v, (.01, .012, .016), "Gloss"), (~v, (.84, .83, .80), "Gloss")): k = q[m]; t.add(Part(P, np.vstack([np.c_[k, k + n, k + n + 1], np.c_[k, k + n + 1, k + 1]]), "Skin", ang=50).compact().rot("z", -90), mt, c)
    th = np.radians(np.r_[np.linspace(18, 165, 28)]); y = np.linspace(-.021, .021, 4); T, Y = np.meshgrid(th, y, indexing="ij"); D = np.c_[np.cos(T).ravel(), T.ravel() * 0, np.sin(T).ravel()]; P = out(np.c_[Y.ravel() * 0, Y.ravel(), Y.ravel() * 0 + .14], D) + D * .0012; i, j = np.meshgrid(np.arange(27), np.arange(3), indexing="ij"); q = (i * 4 + j).ravel(); t.add(Part(P, np.vstack([np.c_[q, q + 1, q + 5], np.c_[q, q + 5, q + 4]]), "Skin", ang=60).rot("z", -90), "Gloss", (.62, .05, .04)); return t


THINGS = dict(bench=bench, lectern=lectern, post=post, rope=rope, desk=desk, cup0=lambda: cup(0), cup1=lambda: cup(1), cup2=lambda: cup(2), vitrine=vitrine, entry=entry,
              kazehaya=piano, holloway=rocker, vossberg=boar, valtorre=rostrum, mortimer=pew, dolcevia=cart, cocotte=stove, kometa=telescope, kiuas=kiuas, corrigan=brollies, hemvik=wardrobe, aubrecht=movement, mckelvie=bales, tremblayross=bell, zgraggen=fan, valdeoro=stork, achim=breakfast, krummbein=basket,
              sofa=sofa, table=table, shelf=shelf, workbench=workbench, tyres=tyres, lamp=lamp, helmet=helmet)


def shade(P, N, tree, n=40, far=1.3):
    """How much of the room every corner can see."""
    from mathutils import Vector
    i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; ct = np.sqrt(1 - i / n); st = np.sqrt(i / n); D = np.c_[st * np.cos(ph), st * np.sin(ph), ct]; key = np.round(np.c_[P, N * .5], 3); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); A = np.empty(len(first))
    for j, k in enumerate(first):
        m = N[k]; t = np.cross(m, [0, 0, 1.0] if abs(m[2]) < .9 else [1.0, 0, 0]); t /= np.linalg.norm(t); b = np.cross(m, t); W = D @ np.array([t, b, m]); o = P[k] + m * .004; s = 0.0
        for d in W:
            h = tree.ray_cast(Vector(o), Vector(d), far); q = 1.0
            if h[0] is not None: q = min(q, (h[3] / far) ** .7)
            if d[2] < -.02 and o[2] / -d[2] < far * 3: q = min(q, .35 + .65 * min(1, o[2] / -d[2] / (far * 1.2)))
            s += q
        A[j] = s / n
    return A[inv.reshape(-1)]


def build(name, f):
    """-> object with one mesh, its shading painted into the corner colours."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    t = f(); mats = sorted({g[0] for g in t.g}); V, N, C, M = [], [], [], []
    for m, p, c, ao in t.g:
        e = p.V[p.T]; p = p.keep(np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) > 1e-10); n = np.nan_to_num(corner_normals(p)); n[np.linalg.norm(n, axis=2) < .5] = [0, 0, 1]; n = n.reshape(-1, 3); v = p.V[p.T].reshape(-1, 3); V.append(v); N.append(n); C.append(np.tile(np.array(c, float), (len(v), 1))); M.append(np.full(len(p.T), mats.index(m)))
    V, N, C, M = np.vstack(V), np.vstack(N), np.vstack(C), np.concatenate(M); T = np.arange(len(V)).reshape(-1, 3); solid = np.isin(M, [i for i, m in enumerate(mats) if m not in ("Glass", "Lit")])
    tree = BVHTree.FromPolygons([Vector(v) for v in V], T[solid].tolist()); A = shade(V, N, tree); lit = np.repeat(np.isin(M, [i for i, m in enumerate(mats) if m in ("Glass", "Lit")]), 3); C = C * np.where(lit, 1, .22 + .78 * np.clip(A * 1.12, 0, 1) ** 1.25)[:, None]
    g = lambda q: np.c_[q[:, 0], q[:, 2], -q[:, 1]]; ob = shell.to_object(name, g(V), T, None, M, mats, g(N), np.c_[C, np.ones(len(C))]); print(f"{name}: {len(T)}", end="  "); return ob


if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT_ = os.path.join(ROOT, "blender", "_export"); os.makedirs(OUT_, exist_ok=True); want = sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k, f in THINGS.items():
        if want and k not in want: continue
        keep = set(bpy.data.objects); build(k, f)
    print(); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_, "furniture.glb" if not want else "_furniture_part.glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
