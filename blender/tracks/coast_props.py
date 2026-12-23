"""Scenery for the Ligurian coast: houses, church, lighthouse, boats, pines, straw bales. Same rules as props.py."""
import math
import numpy as np
from kit.core import *
from tracks.props import Prop, leafy, STEEL, WHITE, INK, GLASS

STONE, TILE, CREAM, GREEN, PALE = (.40, .36, .30), (.40, .155, .080), (.78, .70, .56), (.035, .115, .070), (.86, .84, .78)


def q4(p, x0, x1, z0, z1, y, c, mat="Matte", back=False):
    """Upright rectangle facing -y (or +y)."""
    P = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    return p.quad([P[1], P[0], P[3], P[2]] if back else P, mat, c=c)


def side4(p, y0, y1, z0, z1, x, s, c, mat="Matte"):
    P = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    return p.quad(P if s < 0 else [P[1], P[0], P[3], P[2]], mat, c=c)


def hip(p, w, d, z, h, over=.5, c=TILE, y0=0.):
    """Hipped tile roof over a w x d body whose front is at y0."""
    a, b = w / 2 + over, d + over; f = y0 - over; r = max(0., (a * 2 - (b - f)) / 2); ym = (f + b) / 2
    e = [(-a, f, z), (a, f, z), (a, b, z), (-a, b, z)]
    if r > 0:
        t = [(-r, ym, z + h), (r, ym, z + h)]
        F = [[e[0], e[1], t[1]], [e[0], t[1], t[0]], [e[2], e[3], t[0]], [e[2], t[0], t[1]], [e[1], e[2], t[1]], [e[3], e[0], t[0]]]
    else:
        k = ((b - f) - a * 2) / 2; t = [(0, ym - k, z + h), (0, ym + k, z + h)]
        F = [[e[0], e[1], t[0]], [e[1], e[2], t[1]], [e[1], t[1], t[0]], [e[2], e[3], t[1]], [e[3], e[0], t[0]], [e[3], t[0], t[1]]]
    V = np.array(F, float).reshape(-1, 3); sh = np.repeat([1, .97, .80, .80, .9, .9], 3)[:, None] if r > 0 else np.repeat([1, .9, .9, .8, .88, .88], 3)[:, None]
    p.raw("Tile", V, np.arange(18).reshape(-1, 3), np.array(c) * sh)
    u = [(e[1]), (e[0]), (e[3]), (e[2])]; p.quad(u, "Matte", c=(.30, .22, .16)); return p


def casa(w, floors, seed, d=10., shop=False, balcony=False, lo=False, shutter=GREEN):
    q = np.random.default_rng(seed); p = Prop(); fh = 3.05; H = .8 + fh * floors + (.5 if shop else 0); hx = w / 2
    p.box(0, d / 2, -6, w, d, H + 6, (1, 1, 1), "Paint")
    n = max(2, int(round(w / 2.75))); xs = (np.arange(n) - (n - 1) / 2) * (w - .8) / n
    o = .14 if lo else .045
    if not lo:
        p.box(0, -.02, -6, w + .08, .10, 6.9, (.62, .60, .56), "Paint"); p.box(0, -.10, H - .35, w + .3, .22, .35, (.95, .93, .88))
        for f in range(1, floors):
            p.box(0, -.04, .55 + fh * f + (.5 if shop else 0), w, .08, .14, (.90, .87, .80))
    for f in range(1 if shop else 0, floors):
        z = 1.15 + fh * f + (.5 if shop and f else 0)
        for i, x in enumerate(xs):
            if f == 0 and i == n // 2:
                q4(p, x - .62, x + .62, 0, 2.45, -o - .02, (.10, .055, .03)); continue
            closed = q.random() < .22; hh = 1.55 if f < floors - 1 else 1.2
            if lo:
                q4(p, x - .85, x + .85, z, z + hh, -o, np.array(shutter) * .8 if closed else np.array(shutter) * .5 + .012); q4(p, x - .85, x + .85, z, z + hh, d + o, np.array(shutter) * .6, back=True); continue
            q4(p, x - .62, x + .62, z - .14, z + hh + .16, -.03 if f else -.085, (.88, .84, .74))
            y = -.06 if f else -.11
            if closed:
                q4(p, x - .47, x + .47, z, z + hh, y - .02, shutter); q4(p, x - .02, x + .02, z, z + hh, y - .03, np.array(shutter) * .4)
            else:
                q4(p, x - .47, x + .47, z, z + hh, y, (.035, .045, .055)); q4(p, x - .025, x + .025, z, z + hh, y - .01, (.8, .78, .7))
                for s in (-1, 1):
                    a, b = sorted((x + s * .49, x + s * .97)); q4(p, a, b, z - .03, z + hh + .03, y - .03, np.array(shutter) * q.uniform(.85, 1.2))
            q4(p, x - .55, x + .55, z, z + hh, d + .03, np.array(shutter) * (.9 if closed else .45), back=True)
    for s in (-1, 1):  # side walls: a few windows
        for f in range(1, floors):
            for y in (d * .32, d * .70):
                if q.random() < .7:
                    z = 1.15 + fh * f + (.5 if shop else 0); side4(p, y - .5, y + .5, z, z + 1.45, s * (hx + o), s, np.array(shutter) * (.7 if q.random() < .5 else 1.1))
    hip(p, w, d, H, min(w, d) * .22)
    if lo:
        return p
    x = q.uniform(-.3, .3) * w; p.box(x, d * .55, H + .6, .6, .6, 1.9, (.62, .50, .40)); p.box(x, d * .55, H + 2.5, .8, .8, .15, TILE)
    if balcony:
        for f in range(1, floors, 2 if floors > 3 else 1):
            i = int(q.integers(0, n)); x = xs[i]; z = .95 + fh * f + (.5 if shop else 0)
            p.box(x, -.55, z - .12, 2.3, 1.0, .12, (.72, .68, .60)); p.box(x, -1.02, z + .92, 2.3, .05, .05, INK)
            for k in range(9):
                p.box(x - 1.1 + k * .275, -1.02, z, .025, .025, .92, INK)
            for s in (-1, 1):
                p.box(x + s * 1.13, -.55, z + .92, .05, .95, .05, INK)
            p.box(x + q.uniform(-.6, .6), -.92, z, .8, .22, .24, (.42, .17, .09)); p.part(sphere((x, -.92, z + .42), .30, 6), "Matte", (.55, .06, .16))
    if q.random() < .75 and floors > 2:  # washing
        z = .75 + fh * (floors - 1) + (.5 if shop else 0); x = xs[0] - .7; p.box(x + 1.5, -.5, z, 3.0, .02, .02, PALE)
        for k in range(5):
            c = [(.86, .84, .80), (.12, .24, .45), (.62, .10, .09), (.80, .62, .20), (.80, .82, .84)][int(q.integers(0, 5))]; a = x + .1 + k * .58; hh = q.uniform(.45, .95)
            q4(p, a, a + .48, z - hh, z, -.5, c); q4(p, a, a + .48, z - hh, z, -.499, c, back=True)
    if shop:
        q4(p, -hx + .4, hx - .4, .35, 2.75, -.12, (.05, .055, .06)); q4(p, -hx + .55, hx - .55, .9, 2.6, -.135, (1, .78, .5), "Lit")
        for k in range(n + 1):
            p.box(-hx + .4 + k * (w - .8) / n, -.14, 0, .18, .12, 2.9, (.78, .72, .60))
        m = max(6, int(w / .55)); cw = [(.62, .06, .05), (.05, .30, .20), (.06, .16, .42), (.78, .50, .08)][seed % 4]
        for k in range(m):
            a, b = -hx + .3 + (w - .6) * k / m, -hx + .3 + (w - .6) * (k + 1) / m; c = cw if k % 2 else (.88, .86, .80)
            P = [(a, -1.75, 2.62), (b, -1.75, 2.62), (b, -.10, 3.25), (a, -.10, 3.25)]; p.quad(P, "Matte", c=c); p.quad([P[1], P[0], P[3], P[2]], "Matte", c=np.array(c) * .6)
            q4(p, a, b, 2.34, 2.62, -1.75, c); q4(p, a, b, 2.34, 2.62, -1.748, np.array(c) * .6, back=True)
    return p


def church():
    """San Gelasio: faces -y. Striped marble front, green door, rose window."""
    p = Prop(); W, H, D = 15., 15., 26.
    p.box(0, D / 2 + .4, -6, W - 1, D, H - 1 + 6, (.78, .62, .42)); q = [(-W / 2, 0), (W / 2, 0), (W / 2, H - 3), (W / 2 - 3.2, H + .4), (3.6, H + 1.4), (0, H + 5.2), (-3.6, H + 1.4), (-W / 2 + 3.2, H + .4), (-W / 2, H - 3)]
    p.part(prism(np.array(q)[::-1], "y", -.1, .7), "Matte", (.84, .78, .66)); p.box(0, .3, -6, W, .8, 6, STONE)
    for k in range(11):
        z = 1.2 + k * 1.25
        if z < H - 3:
            for s in (-1, 1):
                q4(p, *sorted((s * 2.6, s * (W / 2 - .1))), z, z + .5, -.13, (.22, .27, .26))
    for s in (-1, 1):
        for x in (s * 2.35, s * (W / 2 - .35)):
            p.box(x, -.25, 0, .75, .5, H - 3, (.88, .84, .74))
    p.box(0, -.3, H - 3, W + .6, .7, .7, (.88, .84, .74)); p.box(0, -.25, 7.0, 6.2, .5, .45, (.88, .84, .74))
    q4(p, -1.55, 1.55, 0, 4.6, -.14, (.03, .12, .085)); q4(p, -.03, .03, 0, 4.6, -.16, (.01, .03, .02)); a = np.linspace(0, math.pi, 13); arc = [(-1.55, 4.6)] + [(-1.55 * math.cos(t), 4.6 + 1.55 * math.sin(t)) for t in a[1:]]
    p.raw("Matte", [(0, -.14, 4.6)] + [(x, -.14, z) for x, z in arc], [(0, k + 1, k) for k in range(1, len(arc))], np.tile((.45, .30, .10), (len(arc) + 1, 1)))
    for r, c, y in ((1.75, (.88, .84, .74), -.15), (1.4, (.05, .09, .16), -.17), (.45, (.75, .50, .12), -.19)):
        t = np.linspace(0, 2 * np.pi, 21)[:-1]; p.raw("Matte", [(0, y, 9.8)] + [(r * math.cos(u), y, 9.8 + r * math.sin(u)) for u in t], [(0, 1 + k, 1 + (k + 1) % 20) for k in range(20)], np.tile(c, (21, 1)))
    for k in range(8):
        u = k * math.pi / 4; p.part(tube([(0, -.18, 9.8), (1.4 * math.cos(u), -.18, 9.8 + 1.4 * math.sin(u))], .05, 4), "Matte", (.88, .84, .74))
    hip(p, W - 1, D, H - 1, 3.0, .5, y0=.6); p.part(cyl((0, 19, H + 3), 4.4, 5, "z", 14), "Matte", (.80, .64, .44)); p.part(sphere((0, 19, H + 5.4), 4.5, 14), "Matte", (.10, .28, .23)); p.box(0, 19, H + 9.6, .8, .8, 1.6, (.88, .84, .74))
    p.box(0, -.05, H + 5.2, .14, .14, 1.8, (.75, .52, .12)); p.box(0, -.05, H + 6.2, .9, .14, .14, (.75, .52, .12))
    for k in range(5):
        p.box(0, -1.0 - k * .38, -1.2, W - 3 + k * .8, .4 + k * .0, 1.2 + .15 * (4 - k) - .6, (.58, .54, .47))
    return p


def campanile():
    p = Prop(); w = 5.4; H = 31
    p.box(0, 0, -6, w, w, H + 6, (.80, .52, .30))
    for z in (6, 13, 20, 26.2):
        p.box(0, 0, z, w + .4, w + .4, .45, (.88, .84, .74))
    for r in range(4):
        c, s = round(math.cos(r * math.pi / 2)), round(math.sin(r * math.pi / 2)); R = lambda x, y, z: (c * x - s * y, s * x + c * y, z)
        for (a, b, z0, z1, k, o) in ((-1.35, -.25, 21.4, 25.2, (.04, .035, .03), .03), (.25, 1.35, 21.4, 25.2, (.04, .035, .03), .03), (-.4, .4, 15, 17.6, (.05, .04, .035), .03), (-.4, .4, 8, 10.4, (.05, .04, .035), .03)):
            p.quad([R(a, -w / 2 - o, z0), R(b, -w / 2 - o, z0), R(b, -w / 2 - o, z1), R(a, -w / 2 - o, z1)], "Matte", c=k)
        t = np.linspace(0, 2 * np.pi, 17)[:-1]; p.raw("Matte", [R(0, -w / 2 - .06, 28.9)] + [R(1.45 * math.cos(u), -w / 2 - .06, 28.9 + 1.45 * math.sin(u)) for u in t], [(0, 1 + k, 1 + (k + 1) % 16) for k in range(16)], np.tile((.90, .88, .80), (17, 1)))
        p.quad([R(-.06, -w / 2 - .1, 28.9), R(.06, -w / 2 - .1, 28.9), R(.06, -w / 2 - .1, 30.1), R(-.06, -w / 2 - .1, 30.1)], "Matte", c=INK); p.quad([R(-.05, -w / 2 - .1, 28.85), R(.8, -w / 2 - .1, 28.5), R(.8, -w / 2 - .1, 28.62), R(-.05, -w / 2 - .1, 28.97)], "Matte", c=INK)
    p.box(0, 0, H, w + .7, w + .7, .5, (.88, .84, .74)); V = [(-2.7, -2.7, H + .5), (2.7, -2.7, H + .5), (2.7, 2.7, H + .5), (-2.7, 2.7, H + .5), (0, 0, H + 9)]
    p.raw("Tile", np.array(V)[[0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4]], np.arange(12).reshape(-1, 3), np.tile(TILE, (12, 1))); p.part(sphere((0, 0, H + 9.2), .4, 8), "Matte", (.75, .52, .12)); return p


def municipio():
    """Town hall, which is also race control on the day. Faces -y, 42 m long, arcade, clock, flags."""
    p = Prop(); n = 11; L = 42.; b = L / n; hx = L / 2; ochre = (.72, .42, .17)
    p.box(0, 7.5, -4, L, 9, 16.4, ochre); p.box(0, 1.5, 4.4, L, 3.2, 8.0, ochre); p.box(0, 1.5, 4.2, L + .3, 3.4, .3, CREAM)
    for k in range(n + 1):
        p.box(-hx + k * b, .1, 0, .8, .7, 4.3, CREAM)
    for k in range(n):
        x = -hx + (k + .5) * b; t = np.linspace(0, math.pi, 9); r = b / 2 - .4; arc = [(x - r * math.cos(u), 2.75 + 1.35 * math.sin(u)) for u in t]
        for (x0, z0), (x1, z1) in zip(arc[:-1], arc[1:]):
            p.quad([(x0, -.12, z0), (x1, -.12, z1), (x1, -.12, 4.3), (x0, -.12, 4.3)], "Matte", c=ochre)
        q4(p, x - 1.2, x + 1.2, 0, 3.1, 2.98, (.07, .05, .04)); q4(p, x - 1.0, x + 1.0, .2, 2.9, 2.96, (1, .8, .52), "Lit")
        for f, hh in ((5.5, 2.2), (9.3, 1.7)):
            q4(p, x - .85, x + .85, f - .2, f + hh + .3, -.13, CREAM); q4(p, x - .6, x + .6, f, f + hh, -.15, (.04, .05, .06))
            for s in (-1, 1):
                a, c = sorted((x + s * .62, x + s * 1.2)); q4(p, a, c, f, f + hh, -.18, GREEN)
    p.box(0, 1.2, 12.3, L + .8, 4, .5, CREAM); hip(p, L, 12, 12.6, 2.6, .6)
    p.box(0, .7, 12.4, 6.4, 1.6, 5.0, ochre); p.box(0, .7, 17.4, 6.9, 2.0, .4, CREAM); p.part(prism(np.array([(-3.4, 17.8), (3.4, 17.8), (0, 19.6)]), "y", -.1, 1.5), "Matte", CREAM)
    t = np.linspace(0, 2 * np.pi, 21)[:-1]; p.raw("Matte", [(0, -.14, 15)] + [(1.5 * math.cos(u), -.14, 15 + 1.5 * math.sin(u)) for u in t], [(0, 1 + k, 1 + (k + 1) % 20) for k in range(20)], np.tile((.92, .90, .84), (21, 1)))
    q4(p, -.07, .07, 15, 16.2, -.18, INK); q4(p, -.9, 0, 14.93, 15.07, -.18, INK)
    p.box(0, -.75, 5.0, 8.4, 1.5, .25, CREAM); p.box(0, -1.45, 6.1, 8.4, .1, .1, CREAM)
    for k in range(15):
        p.box(-4.1 + k * .585, -1.45, 5.2, .14, .14, .9, CREAM)
    for x, cs in ((-3.4, ((.02, .25, .10), PALE, (.60, .04, .04))), (3.4, ((.05, .11, .30), PALE, (.05, .11, .30))), (0, ((.75, .52, .12), (.55, .10, .10), (.75, .52, .12)))):
        p.part(tube([(x, -1.4, 6.0), (x, -2.6, 8.8)], .05, 5), "Matte", PALE)
        for i, c in enumerate(cs):
            a = [(x + .0, -1.8 - (0 * i), 8.2 - i * .62), (x + 1.9, -2.0, 8.0 - i * .62), (x + 1.9, -2.0, 7.4 - i * .62), (x, -1.8, 7.58 - i * .62)]; p.quad(a, "Matte", c=c); p.quad([a[1], a[0], a[3], a[2]], "Matte", c=c)
    return p


def lighthouse():
    p = Prop(); p.part(lathe([(3.4, -4), (3.3, 0), (2.9, 6), (2.45, 14), (2.2, 20), (0, 20)], 20, "z"), "Matte", (.90, .88, .83))
    R = lambda z: np.interp(z, (0, 6, 14, 20), (3.3, 2.9, 2.45, 2.2)) + .05
    for z in (3.6, 10.6, 17.0):
        p.part(lathe([(R(z), z), (R(z + 2.6), z + 2.6), (R(z + 2.6) - .2, z + 2.6), (R(z) - .2, z)], 20, "z"), "Matte", (.60, .06, .05))
    p.part(lathe([(0, 20), (3.2, 20), (3.2, 20.35), (0, 20.35)], 20, "z"), "Matte", (.88, .86, .80)); p.part(cyl((0, 0, 21.8), 1.5, 2.8, "z", 12), "Glassy", (.35, .42, .40)); p.part(cyl((0, 0, 21.8), .6, 2.0, "z", 8), "Emit", (1, .88, .5))
    p.part(lathe([(1.9, 23.1), (1.7, 23.5), (.3, 25.0), (0, 25.4)], 14, "z"), "Matte", (.60, .06, .05)); p.box(0, 0, 25.2, .08, .08, 1.8, INK)
    for k in range(18):
        u = k * math.pi / 9; p.box(3.05 * math.cos(u), 3.05 * math.sin(u), 20.3, .06, .06, 1.1, WHITE)
    p.part(lathe([(3.02, 21.35), (3.1, 21.35), (3.1, 21.43), (3.02, 21.43)], 18, "z"), "Matte", WHITE); p.box(6.5, 0, -4, 9, 7, 7.6, (.88, .84, .76)); h = Prop(); hip(h, 9, 7, 3.6, 1.5, .4)
    for m, V, T, C, U in h.g:
        p.raw(m, np.asarray(V) + [6.5, -3.5, 0], T, C, U)
    for x in (4.6, 6.6, 8.6):
        q4(p, x - .45, x + .45, .9, 2.4, -3.53, GREEN)
    return p


def tower():
    """Saracen watchtower, retired."""
    p = Prop(); p.part(lathe([(5.2, -6), (4.8, 1), (4.2, 11), (4.6, 12.2), (4.6, 13), (3.9, 13), (3.9, 12), (0, 12)], 16, "z"), "Rock", (.46, .40, .32))
    for k in range(10):
        u = k * math.pi / 5; p.part(box(0, 0, 0, 1.4, .7, 1.2).rot("z", math.degrees(u) + 90).move(4.25 * math.cos(u), 4.25 * math.sin(u), 13.5), "Rock", (.46, .40, .32))
    q4(p, -.5, .5, 5.5, 7.4, -4.62, (.04, .035, .03)); return p


def balustrade(L=2.5):
    p = Prop(); c = (.80, .76, .67); p.box(0, 0, -.2, L, .34, .36, c); p.box(0, 0, .86, L, .36, .16, c); p.box(L / 2 - .15, 0, .16, .32, .32, .72, c)
    for k in range(6):
        p.part(lathe([(.05, .16), (.10, .36), (.05, .87)], 5, "z", closed=False).move(-L / 2 + .28 + k * .36, 0, 0), "Matte", c)
    return p


def bale():
    p = Prop(); c = np.array((.62, .45, .17)); p.part(bevel(box(0, 0, .25, 1.05, .5, .5), .05, 1), "Matte", c)
    for x in (-.24, .24):
        p.box(x, 0, -.005, .03, .515, .515, (.20, .16, .10))
    return p


def transenna(L=2.4):
    p = Prop(); c = (.55, .57, .58)
    for z in (.18, 1.05):
        p.box(0, 0, z, L - .1, .035, .035, c)
    for k in range(13):  # flat bars, one each way
        x = -L / 2 + .06 + k * (L - .12) / 12; q4(p, x - .012, x + .012, .18, 1.06, 0, c); q4(p, x - .012, x + .012, .18, 1.06, 0, c, back=True)
    for x in (-.8, .8):
        p.box(x, 0, 0, .05, .6, .04, c)
    return p


def cypress(h, seed, lo=False):
    q = np.random.default_rng(seed); p = Prop(); p.raw("Bark", [(-.14, -.1, -.6), (.14, -.1, -.6), (0, .16, -.6), (0, 0, h * .3)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], np.tile((.13, .09, .06), (4, 1)))
    m, L = (5, 4) if lo else (9, 9); V, T, C = [], [], []; z = np.linspace(.03, 1, L); r = h * .085 * np.sin(np.pi * np.clip(z * .93 + .07, 0, 1)) ** .7 * (1.15 - .45 * z)
    for i in range(L):
        for k in range(m):
            t = 2 * np.pi * (k + .5 * (i % 2)) / m; j = q.uniform(.78, 1.22) if 0 < i < L - 1 else 1; V.append((r[i] * j * math.cos(t), r[i] * j * math.sin(t), h * z[i] + (0 if lo else q.uniform(-.15, .15)))); C.append(np.array((.028, .058, .026)) * q.uniform(.7, 1.35) * (.7 + .5 * z[i]))
    for i in range(L - 1):
        for k in range(m):
            a, b, c, d = i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k; T += [(a, b, c), (a, c, d)]
    p.raw("Foliage", V, T, C); return p


def pine(h, r, seed, lo=False):
    """Umbrella pine: bare leaning trunk, flat cloud on top."""
    import bmesh
    q = np.random.default_rng(seed); p = Prop(); lx, ly = q.uniform(-.08, .08, 2) * h; top = np.array((lx, ly, h * .80))
    p.part(tube([(0, 0, -.6), (lx * .3, ly * .3, h * .4), tuple(top)], .20 * h / 12, 4 if lo else 6), "Bark", (.24, .13, .08))
    if not lo:
        for k in range(5):
            u = k * 1.257 + .3; p.part(tube([(lx * .6, ly * .6, h * .62), (lx + r * .55 * math.cos(u), ly + r * .55 * math.sin(u), h * .86)], .07 * h / 12, 4), "Bark", (.24, .13, .08))
    n = 5 if lo else 15
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        s = r * q.uniform(.34, .48) * (1.45 if lo else 1); V = V * (1 + q.uniform(-.22, .22, (len(V), 1))) * [s, s, s * .52]; u = k * 2.4; d = r * .66 * math.sqrt((k + .3) / n); c = (lx + d * math.cos(u), ly + d * math.sin(u), h * (.90 + .05 * (1 - d / r)))
        p.raw("Foliage", V + c, T, np.array((.062, .118, .036)) * (.35 + .95 * np.clip((V[:, 2] / (s * .52) + 1) / 2, 0, 1))[:, None] * q.uniform(.8, 1.25))
    return p


def palm(h, seed, lo=False):
    q = np.random.default_rng(seed); p = Prop(); lx = q.uniform(-.05, .05) * h; p.part(tube([(0, 0, -.5), (lx * .4, 0, h * .5), (lx, 0, h)], .21, 5 if lo else 7), "Bark", (.27, .20, .13)); n = 9 if lo else 20
    for k in range(n):
        u = k * 2.399; el = .95 - 1.35 * (k / n); L = 3.1 * q.uniform(.85, 1.1); V, C = [], []; m = 3 if lo else 6; side = np.array((-math.sin(u), math.cos(u), 0))
        for i in range(m + 1):
            f = i / m; rr = L * f; x = rr * math.cos(el) * (1 - .12 * f); z = rr * math.sin(el) - 1.55 * f * f * L * .5; c = np.array((lx + x * math.cos(u), x * math.sin(u), h + .1 + z)); w = .46 * math.sin(math.pi * min(1, .14 + .82 * f)) + .02
            V += [c - side * w - (0, 0, w * .55), c + (0, 0, .05), c + side * w - (0, 0, w * .55)]; g = np.array((.085, .150, .040)) * (.6 + .6 * f) * q.uniform(.85, 1.15); C += [g * .7, g * 1.2, g * .7]
        T = []
        for i in range(m):
            a = i * 3; T += [(a, a + 3, a + 4), (a, a + 4, a + 1), (a + 1, a + 4, a + 5), (a + 1, a + 5, a + 2)]
        p.raw("Frond", V, T, C)
    if not lo:
        p.part(sphere((lx, 0, h - .1), .42, 7), "Bark", (.34, .22, .10))
    return p


def fruit(p, r, z0, z1, n, c, seed, s=.10):
    q = np.random.default_rng(seed)
    for k in range(n):
        u, z = q.uniform(0, 6.28), q.uniform(z0, z1); d = r * math.sin(math.pi * np.clip((z - z0) / (z1 - z0) * .8 + .1, 0, 1)) * q.uniform(.85, 1.05); p.part(cyl((d * math.cos(u), d * math.sin(u), z), s, s * 2, "z", 4), "Matte", c)
    return p


def agave(seed):
    q = np.random.default_rng(seed); p = Prop()
    for k in range(17):
        u = k * 2.399; el = 1.25 - .062 * k; L = q.uniform(.8, 1.15); d = np.array((math.cos(u), math.sin(u), 0)); s = np.array((-d[1], d[0], 0)); a = np.array((0, 0, .05)); m = a + d * L * .5 * math.cos(el) + np.array((0, 0, L * .5 * math.sin(el))); t = a + d * L * math.cos(el * .8) + np.array((0, 0, L * math.sin(el * .8) * .95))
        p.raw("Matte", [a - s * .07, a + s * .07, m + s * .10, m - s * .10, t, a - (0, 0, .03), m - np.array((0, 0, .06))], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (1, 0, 6), (1, 6, 2), (6, 0, 3), (6, 3, 4), (6, 4, 2)], np.array([[.10, .17, .13]] * 4 + [[.30, .22, .10]] + [[.06, .11, .08]] * 2) * q.uniform(.85, 1.2))
    return p


def hull(p, L, B, H, c, inner, mat="Boat", keel=.35):
    """Simple planked hull, bow towards +x, waterline at z=0."""
    st = [(-.5, .74, 1.0), (-.25, .96, .94), (0, 1.0, .92), (.25, .84, 1.0), (.42, .42, 1.14), (.5, .02, 1.26)]; V = []
    for x, b, h in st:
        hb = B / 2 * b; V += [(x * L, -hb, H * h), (x * L, -hb * .86, 0), (x * L * .96, 0, -keel), (x * L, hb * .86, 0), (x * L, hb, H * h)]
    T = []
    for i in range(5):
        for k in range(4):
            a = i * 5 + k; T += [(a, a + 5, a + 6), (a, a + 6, a + 1)]
    T += [(0, 1, 4), (1, 3, 4), (1, 2, 3)]; V = np.array(V); T = np.array(T)[:, ::-1]; p.raw(mat, V[T].reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), np.tile(c, (len(T) * 3, 1)))
    D = [(x * L, s * B / 2 * b * .93, H * h - .10) for x, b, h in st for s in (-1, 1)]; TT = []
    for i in range(5):
        a = i * 2; TT += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    p.raw(mat, D, TT, np.tile(inner, (12, 1)))
    for s in (-1, 1):
        p.part(tube([(x * L, s * B / 2 * b, H * h) for x, b, h in st], .045 * max(1, L / 7), 4), mat, WHITE)
    return p


def gozzo(c, sail=False):
    p = Prop(); hull(p, 5.8, 2.0, .75, c, (.44, .27, .13))
    for x in (-1.4, -.2, 1.0):
        p.box(x, 0, .50, .32, 1.6, .06, (.52, .33, .16), "Boat")
    p.box(-.7, 0, .3, .9, .7, .5, (.80, .78, .72), "Boat")
    if sail:
        P = [(-2.0, -1.0, 1.9), (.9, -1.0, 1.9), (.9, 1.0, 1.9), (-2.0, 1.0, 1.9)]; p.quad(P, "Boat", c=(.85, .82, .74)); p.quad([(x, y, z - .05) for x, y, z in P[::-1]], "Boat", c=(.55, .53, .48))
        for x in (-1.9, .8):
            for s in (-1, 1):
                p.box(x, s * .92, .6, .05, .05, 1.3, STEEL, "Boat")
    return p


def yacht(c=(.88, .87, .83)):
    p = Prop(); hull(p, 12.5, 3.7, 1.35, c, (.50, .33, .17), keel=.6); p.part(bevel(box(-.3, 0, 1.55, 5.2, 2.2, .75), .15, 1), "Boat", (.90, .89, .85)); p.box(-.3, 0, 1.55, 4.2, 2.24, .22, (.05, .07, .09), "Boat")
    p.part(tube([(1.0, 0, 1.2), (1.0, 0, 16.5)], .09, 5), "Boat", (.78, .79, .80)); p.part(tube([(1.0, 0, 3.0), (-4.6, 0, 3.0)], .08, 5), "Boat", (.78, .79, .80)); p.part(tube([(.8, 0, 3.22), (-4.4, 0, 3.22)], .20, 6), "Boat", (.06, .14, .34))
    for q in (((6.1, 0, 1.6), (1, 0, 16.2)), ((-6.1, 0, 1.3), (1, 0, 16.2)), ((.8, 1.7, 1.3), (1, 0, 12)), ((.8, -1.7, 1.3), (1, 0, 12))):
        p.part(tube(list(q), .018, 3), "Boat", (.5, .5, .5))
    for s in (-1, 1):
        p.box(1.0, s * .8, 9, .05, 1.6, .05, (.7, .7, .7), "Boat")
    return p


def launch():
    p = Prop(); hull(p, 21, 5.4, 2.2, (.90, .90, .88), (.55, .37, .20), keel=.8); p.part(prism(np.array([(-7.5, 2.0), (5.4, 2.1), (3.0, 4.3), (-6.6, 4.3)]), "y", -2.0, 2.0), "Boat", (.90, .90, .88)); p.part(prism(np.array([(-6.8, 2.7), (4.75, 2.8), (3.55, 3.9), (-6.8, 3.9)]), "y", -2.04, 2.04), "Boat", (.04, .055, .07))
    p.part(prism(np.array([(-5.5, 4.3), (1.6, 4.3), (.2, 5.9), (-5.0, 5.9)]), "y", -1.6, 1.6), "Boat", (.90, .90, .88)); p.part(prism(np.array([(-4.6, 4.7), (1.2, 4.7), (.45, 5.5), (-4.6, 5.5)]), "y", -1.64, 1.64), "Boat", (.04, .055, .07)); p.box(-2.2, 0, 5.9, .2, 2.4, .8, WHITE, "Boat"); return p


def umbrella(a, b=(.88, .86, .80), n=8, r=1.25, z=2.15):
    p = Prop(); p.box(0, 0, -.3, .05, .05, z + .5, PALE)
    for k in range(n):
        u, v = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; T = [(0, 0, z + .38), (r * math.cos(u), r * math.sin(u), z - .12), (r * math.cos(v), r * math.sin(v), z - .12)]; c = a if k % 2 else b; p.raw("Matte", T, [(0, 1, 2)], np.tile(c, (3, 1))); p.raw("Matte", T[::-1], [(0, 1, 2)], np.tile(np.array(c) * .55, (3, 1)))
    return p


def lounger(c):
    p = Prop(); p.box(.25, 0, .28, 1.4, .62, .07, c); p.part(box(0, 0, 0, .75, .62, .07).rot("y", 43).move(-.68, 0, .54), "Matte", c)
    for x in (-.3, .8):
        for s in (-1, 1):
            p.box(x, s * .27, 0, .05, .05, .28, PALE)
    return p


def cafe():
    p = Prop(); u = umbrella((.80, .72, .52), (.80, .72, .52), 8, 1.5, 2.35); p.g += u.g; p.part(cyl((0, 0, .72), .45, .04, "z", 10), "Matte", (.85, .84, .80))
    for k in range(3):
        t = k * 2.09 + .4; x, y = .85 * math.cos(t), .85 * math.sin(t); p.box(x, y, .42, .40, .40, .04, (.05, .22, .14)); p.box(x * 1.22, y * 1.22, .42, .34, .34, .45, (.05, .22, .14))
    return p


def cart():
    """The Dolcevia beach concession: a handcart, six lids, one umbrella."""
    p = Prop(); m, r = (.27, .62, .46), (.45, .03, .10); p.part(bevel(box(0, 0, .95, 2.2, .95, .75), .08, 2), "Matte", m); p.box(0, 0, .62, 2.24, .98, .10, r); p.box(0, 0, 1.33, 2.4, 1.12, .06, (.90, .88, .80))
    for k in range(6):
        x, y = -.72 + .72 * (k % 3), -.24 + .48 * (k // 3); p.part(cyl((x, y, 1.42), .17, .08, "z", 10), "Matte", STEEL); p.part(sphere((x, y, 1.50), .06, 6), "Matte", [(.90, .85, .60), (.55, .06, .16), (.25, .12, .06), (.45, .55, .25), (.86, .50, .56), (.80, .62, .30)][k])
    for s in (-1, 1):
        p.part(cyl((-.5, s * .54, .42), .42, .06, "y", 14), "Matte", (.85, .82, .74))
    q = umbrella(m, (.90, .86, .74), 10, 1.5, 2.6); p.g += q.g; return p


def bollard():
    p = Prop(); p.part(lathe([(.24, 0), (.18, .1), (.14, .42), (.24, .52), (.22, .66), (0, .70)], 8, "z"), "Matte", (.05, .05, .055)); return p


def beacon():
    p = Prop(); p.part(lathe([(1.4, -2), (1.3, 0), (1.0, 5.2), (1.35, 5.3), (1.35, 5.6), (.6, 5.6), (.6, 6.8), (.75, 6.8), (0, 7.5)], 12, "z"), "Matte", (.55, .06, .05)); p.part(cyl((0, 0, 6.2), .62, .9, "z", 10), "Emit", (1, .3, .2)); return p


def lantern():
    p = Prop(); c = (.035, .055, .045); p.part(lathe([(0, 0), (.20, 0), (.12, .3), (.06, .5), (.05, 3.6), (.09, 3.7), (0, 3.7)], 7, "z"), "Matte", c)
    for s in (-1, 1):
        p.part(tube([(0, 0, 3.4), (s * .35, 0, 3.85), (s * .7, 0, 3.7)], .03, 4), "Matte", c); p.part(lathe([(.08, 3.2), (.17, 3.6), (.05, 3.72)], 6, "z").move(s * .7, 0, 0), "Emit", (.85, .80, .62))
    return p


def gull():
    p = Prop()
    for s in (-1, 1):
        for w in (0, 1):
            V = [(.14, 0, 0), (-.12, 0, 0), (.02, s * .42, .10), (.16, s * .40, .10), (-.18, s * .98, .02)]; T = [(0, 1, 2), (0, 2, 3), (3, 2, 4)]; p.raw("Gull", V, [t[::-1] for t in T] if (s > 0) == bool(w) else T, np.array([[.86, .86, .84]] * 4 + [[.10, .10, .11]]))
    p.part(sphere((.02, 0, 0), .10, 6, sx=2.3, sy=.8, sz=.8), "Gull", (.88, .88, .86)); return p


def props():
    P = {}
    spec = [(8.4, 4, dict(shop=True)), (10.8, 3, dict(balcony=True)), (12.6, 5, dict(shop=True, balcony=True)), (6.8, 5, dict(balcony=True)), (13.2, 2, dict(shutter=(.10, .17, .22))), (9.4, 3, dict(shop=True, shutter=(.20, .09, .05))), (8.6, 4, dict(balcony=True, shutter=(.06, .16, .20)))]
    for i, (w, f, k) in enumerate(spec):
        P[f"casa{i}"] = casa(w, f, 50 + i, **k); P[f"casa{i}_lo"] = casa(w, f, 50 + i, lo=True, **{a: b for a, b in k.items() if a != "balcony"})
    P["church"] = church(); P["campanile"] = campanile(); P["municipio"] = municipio(); P["lighthouse"] = lighthouse(); P["torre"] = tower(); P["balus"] = balustrade(); P["bale"] = bale(); P["transenna"] = transenna()
    for i, h in enumerate((12, 9)):
        P[f"cypress{i}"] = cypress(h, 60 + i); P[f"cypress{i}_lo"] = cypress(h, 60 + i, True)
    for i, (h, r) in enumerate(((13, 5.4), (9.5, 4.2))):
        P[f"pine{i}"] = pine(h, r, 70 + i); P[f"pine{i}_lo"] = pine(h, r, 70 + i, True)
    P["palm0"] = palm(8.5, 80); P["palm0_lo"] = palm(8.5, 80, True)
    P["olive"] = leafy(3.7, 2.7, 81, (.150, .175, .115), n=12); P["olive_lo"] = leafy(3.7, 2.8, 81, (.150, .175, .115), n=4, sub=0)
    P["lemon"] = fruit(leafy(3.0, 1.5, 82, (.050, .115, .028), n=9), 1.25, 1.0, 2.9, 16, (.88, .66, .05), 3); P["lemon_lo"] = leafy(3.0, 1.6, 82, (.065, .125, .028), n=3, sub=0)
    P["macchia"] = leafy(1.3, 1.3, 83, (.080, .105, .040), n=5); P["macchia_lo"] = leafy(1.3, 1.3, 83, (.080, .105, .040), n=2, sub=0); P["macchia_lo"].g = [g for g in P["macchia_lo"].g if g[0] != "Bark"]; P["oleander"] = fruit(leafy(1.7, 1.1, 84, (.055, .11, .04), n=5), 1.0, .6, 1.8, 18, (.78, .16, .32), 5, .09); P["agave"] = agave(85)
    for i, c in enumerate(((.06, .20, .42), (.62, .08, .06), (.85, .83, .76), (.10, .34, .26))):
        P[f"gozzo{i}"] = gozzo(c, i == 1)
    P["yacht0"] = yacht(); P["yacht1"] = yacht((.05, .10, .22)); P["launch"] = launch()
    P["ombra0"] = umbrella((.62, .07, .06)); P["ombra1"] = umbrella((.06, .20, .46)); P["ombra2"] = umbrella((.80, .52, .08)); P["lettino0"] = lounger((.85, .83, .76)); P["lettino1"] = lounger((.10, .30, .50))
    P["cafe"] = cafe(); P["cart"] = cart(); P["bitta"] = bollard(); P["beacon"] = beacon(); P["lantern"] = lantern(); P["gull"] = gull()
    for k in ("olive_lo", "lemon_lo", "cypress0_lo", "cypress1_lo"):  # these trunks are never seen from this far
        P[k].g = [g for g in P[k].g if g[0] != "Bark"]
    return P
