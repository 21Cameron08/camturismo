"""Scenery for Presque: brick, terra-cotta and riveted steel. Shops with flats over them, lofts, offices, a bank, a picture house, a parking garage that is full, the elevated railway, and the chairs with which people keep a space.

Same rules as props.py. Houses face -y, origin on the pavement in the middle of the front. Materials: "Brick" takes the colour of the house, "Terra" is stone or glazed tile, "Win" is glass:
vertex colour r = which window (0..1), g = kind / 8 (0 sash, 1 loft, 2 Chicago, 3 shop, 4 office, 5 lantern: always lit), b = how likely somebody is in.
"""
import math
import numpy as np
from kit.core import *
from tracks.props import Prop, STEEL, WHITE, INK, GLASS
from tracks.coast_props import q4, side4

TER, TER2, LIM, STO, STO2 = (.70, .66, .56), (.62, .56, .45), (.52, .49, .43), (.30, .28, .25), (.22, .205, .185)
IRON, GRN, OX, CRM, NAVY, TAR, COP = (.040, .052, .046), (.050, .115, .085), (.23, .045, .035), (.66, .60, .47), (.045, .065, .12), (.050, .048, .046), (.16, .34, .27)
RUST, LGRN, B1 = (.21, .085, .050), (.115, .165, .135), (1, 1, 1)
SPEC = {}  # name -> width, depth, height, and where a sign may hang; filled in as houses are built


class Face:
    """One wall seen from outside: x to the right, z up, o outwards."""

    def __init__(self, p, o, ex, en, lo=False, q=None):
        self.p, self.o, self.ex, self.en, self.lo, self.q = p, np.array(o, float), np.array(ex, float), np.array(en, float), lo, q or np.random.default_rng(3)

    def P(self, x, o, z):
        return self.o + self.ex * x + self.en * o + np.array((0, 0, z))

    def rect(self, x0, x1, z0, z1, o=0., c=B1, mat="Brick"):
        self.p.quad([self.P(x0, o, z0), self.P(x1, o, z0), self.P(x1, o, z1), self.P(x0, o, z1)], mat, c=c)

    def slab(self, x0, x1, z0, z1, o0, o1, c, mat="Matte", ends=True):
        P = self.P; self.rect(x0, x1, z0, z1, o1, c, mat); q = [(P(x0, o1, z1), P(x1, o1, z1), P(x1, o0, z1), P(x0, o0, z1)), (P(x0, o0, z0), P(x1, o0, z0), P(x1, o1, z0), P(x0, o1, z0))]
        if ends:
            q += [(P(x0, o0, z0), P(x0, o1, z0), P(x0, o1, z1), P(x0, o0, z1)), (P(x1, o1, z0), P(x1, o0, z0), P(x1, o0, z1), P(x1, o1, z1))]
        for k in q:
            self.p.quad(k, mat, c=c)

    def glass(self, x0, x1, z0, z1, o, kind=0, home=.5):
        self.rect(x0, x1, z0, z1, o, (self.q.random(), kind / 8, home), "Win")

    def storey(self, xa, xb, z0, z1, wins, za, zb, c=B1, mat="Brick", rev=.17, kind=0, home=.5, sill=LIM, head=LIM, rc=None):
        """A wall with holes in it. wins: [(x0, x1)], all between za and zb."""
        if self.lo:
            self.rect(xa, xb, z0, z1, 0, c, mat)
            for x0, x1 in wins:
                self.glass(x0, x1, za, zb, .03, kind, home)
            return
        if za > z0:
            self.rect(xa, xb, z0, za, 0, c, mat)
        if z1 > zb:
            self.rect(xa, xb, zb, z1, 0, c, mat)
        X = [xa] + [v for w in wins for v in w] + [xb]
        for a, b in zip(X[::2], X[1::2]):
            if b > a + .01:
                self.rect(a, b, za, zb, 0, c, mat)
        P = self.P; d = np.array(rc if rc is not None else c) * .82
        for x0, x1 in wins:
            for k in ((P(x0, 0, za), P(x0, -rev, za), P(x0, -rev, zb), P(x0, 0, zb)), (P(x1, -rev, za), P(x1, 0, za), P(x1, 0, zb), P(x1, -rev, zb)), (P(x0, -rev, zb), P(x1, -rev, zb), P(x1, 0, zb), P(x0, 0, zb))):
                self.p.quad(k, mat, c=d)
            self.glass(x0, x1, za, zb, -rev, kind, home)
            if sill is not None:
                self.slab(x0 - .10, x1 + .10, za - .16, za, -rev, .09, sill, "Terra")
            if head is not None:
                self.slab(x0 - .14, x1 + .14, zb, zb + .26, 0, .05, head, "Terra")

    def cornice(self, x0, x1, z, h=.9, out=.62, c=GRN, step=.62, mat="Matte"):
        if self.lo:
            return self.slab(x0 - out * .5, x1 + out * .5, z, z + h, 0, out * .8, c, mat)
        self.slab(x0 - .08, x1 + .08, z, z + h * .30, 0, out * .22, c, mat); self.slab(x0 - out * .45, x1 + out * .45, z + h * .62, z + h * .82, 0, out * .72, c, mat); self.slab(x0 - out * .7, x1 + out * .7, z + h * .82, z + h, 0, out, np.array(c) * 1.1, mat)
        n = max(3, int((x1 - x0) / step))
        for k in range(n):
            x = x0 + (k + .5) * (x1 - x0) / n; self.slab(x - .075, x + .075, z + h * .26, z + h * .62, 0, out * .55, np.array(c) * .85, mat)

    def shop(self, x0, x1, h=3.9, c=GRN, awn=None, door=0., fascia=True, pier=LIM):
        """Bulkhead, big panes, a door set back, a board above for the name."""
        w = x1 - x0; gz = h - .95
        if self.lo:
            self.rect(x0, x1, 0, .5, .03, c, "Matte"); self.glass(x0 + .3, x1 - .3, .5, gz, .03, 3, .8); self.rect(x0, x1, gz, h, .06, c, "Matte")
            if awn is not None:
                self.awning(x0 + .4, x1 - .4, gz - .05, awn)
            return
        for a, b in ((x0, x0 + .42), (x1 - .42, x1)):
            self.slab(a, b, 0, h, 0, .10, pier, "Terra")
        self.slab(x0 + .42, x1 - .42, gz, h, -.1, .16, c); self.slab(x0 + .30, x1 - .30, h - .10, h + .06, 0, .34, np.array(c) * 1.2)
        dx = x0 + w * (.5 + door); a, b = dx - .62, dx + .62; P = self.P
        for u, v in ((x0 + .42, a), (b, x1 - .42)):
            if v - u < .5:
                continue
            m = max(1, int(round((v - u) / 1.9))); self.slab(u, v, 0, .55, -.25, .04, np.array(c) * .8)
            for k in range(m):
                g0, g1 = u + (v - u) * k / m, u + (v - u) * (k + 1) / m; self.glass(g0 + .05, g1 - .05, .55, gz, -.04, 3, .8); self.slab(g0 - .04, g0 + .05, .55, gz, -.1, .04, c)
        self.p.quad([P(a, 0, 0), P(a, -.95, 0), P(a, -.95, gz), P(a, 0, gz)], "Win", c=(.2, 3 / 8, .8)); self.p.quad([P(b, -.95, 0), P(b, 0, 0), P(b, 0, gz), P(b, -.95, gz)], "Win", c=(.6, 3 / 8, .8)); self.rect(a, b, 0, gz, -.95, np.array(c) * .7, "Matte"); self.glass(a + .16, b - .16, .5, 2.2, -.93, 3, .8)
        if awn is not None:
            self.awning(x0 + .4, x1 - .4, gz - .05, awn)

    def awning(self, x0, x1, z, c, out=1.35, drop=.85):
        P = self.P; m = max(2, int((x1 - x0) / .42)); a, b = np.array(c), np.array((.78, .75, .66))
        for k in range(1 if self.lo else m):
            u, v = (x0, x1) if self.lo else (x0 + (x1 - x0) * k / m, x0 + (x1 - x0) * (k + 1) / m); e = a if k % 2 == 0 else b; self.p.quad([P(u, out, z - drop), P(v, out, z - drop), P(v, .1, z), P(u, .1, z)], "Matte", c=e); self.p.quad([P(u, out, z - drop - .24), P(v, out, z - drop - .24), P(v, out, z - drop), P(u, out, z - drop)], "Matte", c=e * .92)
            self.p.quad([P(u, .1, z - .02), P(v, .1, z - .02), P(v, out, z - drop - .02), P(u, out, z - drop - .02)], "Matte", c=e * .35)
        for x, s in ((x0, 0), (x1, 1)):
            t = [P(x, .1, z), P(x, out, z - drop), P(x, .1, z - drop)]; self.p.raw("Matte", t if s else t[::-1], [(0, 1, 2)] if s == 0 else [(0, 2, 1)], np.tile(a * .8, (3, 1)))

    def escape(self, x, zs, w=3.0):
        """A fire escape: a landing at each floor, and stairs that never quite reach the ground."""
        if self.lo:
            for z in zs:
                self.slab(x - w / 2, x + w / 2, z - .06, z + .02, 0, 1.05, IRON)
            return
        for i, z in enumerate(zs):
            self.slab(x - w / 2, x + w / 2, z - .06, z, 0, 1.05, IRON)
            for dz in (.5, .98):
                self.slab(x - w / 2, x + w / 2, z + dz, z + dz + .04, 1.01, 1.05, IRON); self.slab(x - w / 2, x - w / 2 + .04, z + dz, z + dz + .04, 0, 1.05, IRON, ends=False); self.slab(x + w / 2 - .04, x + w / 2, z + dz, z + dz + .04, 0, 1.05, IRON, ends=False)
            for k in range(7):
                u = x - w / 2 + w * k / 6; self.slab(u - .018, u + .018, z, z + 1, 1.01, 1.05, IRON, ends=False)
            if i:
                s = 1 if i % 2 else -1; a, b = zs[i - 1], z; P = self.P
                for o in (.30, .82):
                    u0, u1 = x - s * w * .40, x + s * w * .26; q = [P(u0, o, a), P(u1, o, b), P(u1, o, b + .16), P(u0, o, a + .16)]; self.p.raw("Matte", q + q, [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)], np.tile(IRON, (8, 1)))
                for k in range(9):
                    f = (k + .5) / 9; u = (x - s * w * .40) * (1 - f) + (x + s * w * .26) * f; zz = a + (b - a) * f; self.p.quad([P(u - .12, .82, zz), P(u + .12, .82, zz), P(u + .12, .30, zz), P(u - .12, .30, zz)], "Matte", c=IRON)


def faces(p, w, d, lo, seed):
    q = np.random.default_rng(seed); return (Face(p, (0, 0, 0), (1, 0, 0), (0, -1, 0), lo, q), Face(p, (w / 2, d / 2, 0), (0, 1, 0), (1, 0, 0), lo, q), Face(p, (-w / 2, d / 2, 0), (0, -1, 0), (-1, 0, 0), lo, q), Face(p, (0, d, 0), (-1, 0, 0), (0, 1, 0), lo, q))


def even(x0, x1, n, w):
    s = (x1 - x0) / n; return [(x0 + s * (k + .5) - w / 2, x0 + s * (k + .5) + w / 2) for k in range(n)]


def plain(F, w, z0, z1, fh, n, ww=1.0, wh=1.65, first=1, kind=0, home=.4, c=B1):
    """Party wall or back: the brick nobody was meant to see, with a few windows in it."""
    if not n:
        return F.rect(-w / 2, w / 2, z0 - 7, z1, 0, c)
    F.rect(-w / 2, w / 2, z0 - 7, z0 + 4.0, 0, c); m = int((z1 - z0 - 4.0) / fh)
    for k in range(m):
        z = z0 + 4.0 + k * fh; F.storey(-w / 2, w / 2, z, z + fh, even(-w / 2, w / 2, n, ww), z + .75, z + .75 + wh, c, rev=.12, kind=kind, home=home, head=None)
    F.rect(-w / 2, w / 2, z0 + 4.0 + m * fh, z1, 0, c)


def top(p, w, d, H, par=.75, lo=False, c=B1, cop=LIM):
    """Tar roof behind a parapet."""
    p.quad([(-w / 2, 0, H), (w / 2, 0, H), (w / 2, d, H), (-w / 2, d, H)], "Matte", c=TAR)
    for a, b, e, f in ((0, d / 2, .3, d), (0, 0, 0, 0)):
        pass
    for x, y, sx, sy in ((-w / 2 + .14, d / 2, .28, d), (w / 2 - .14, d / 2, .28, d), (0, .14, w, .28), (0, d - .14, w, .28)):
        p.box(x, y, H - .02, sx, sy, par, c, "Brick")
        if not lo:
            p.box(x, y, H + par - .03, sx + .10, sy + .10, .12, cop, "Terra")


def note(name, w, d, H, fascia=None, blade=None, ghost=None, roof=True):
    SPEC[name] = dict(w=w, d=d, H=H, fascia=fascia, blade=blade, ghost=ghost, roof=roof)


# ---------------------------------------------------------------- houses
def row0(lo=False):
    """Three floors, 1884: a shop, two flats, and more cornice than either can pay for."""
    w, d, fh = 7.6, 15, 3.6; H = 4.1 + 2 * fh; p = Prop(); F, R, L, B = faces(p, w, d, lo, 11); F.shop(-w / 2, w / 2, 4.0, OX, (.30, .05, .04)); F.rect(-w / 2, w / 2, 4.0, 4.1, 0)
    for k in range(2):
        z = 4.1 + k * fh; W = even(-w / 2 + .3, w / 2 - .3, 3, 1.05); F.storey(-w / 2, w / 2, z, z + fh, W, z + .65, z + 2.75, home=.55, head=None, sill=CRM)
        for a, b in W if not lo else ():
            m = (a + b) / 2; F.slab(a - .16, b + .16, z + 2.72, z + 2.98, 0, .14, CRM, "Terra"); F.slab(a + .1, b - .1, z + 2.98, z + 3.16, 0, .12, CRM, "Terra"); F.slab(m - .13, m + .13, z + 2.98, z + 3.32, 0, .20, CRM, "Terra")
    F.cornice(-w / 2, w / 2, H - .35, 1.35, .75, CRM, .55)
    for S in (R, L):
        plain(S, d, 0, H, fh, 0)
    plain(B, w, 0, H, fh, 2); top(p, w, d, H, .7, lo); note("row0", w, d, H, (0, 3.5, w - 1.4, .62, .17), (w / 2 - .5, 4.4, 5.6)); return p


def row1(lo=False):
    """Four floors, 1901, with an iron stair down the front because of what happened in 1900."""
    w, d, fh = 9.4, 16, 3.5; H = 4.2 + 3 * fh; p = Prop(); F, R, L, B = faces(p, w, d, lo, 12); F.shop(-w / 2, w / 2, 4.0, GRN, (.05, .15, .10), -.24); F.rect(-w / 2, w / 2, 4.0, 4.2, 0); F.slab(-w / 2, w / 2, 4.08, 4.3, 0, .08, LIM, "Terra")
    for k in range(3):
        z = 4.2 + k * fh; F.storey(-w / 2, w / 2, z, z + fh, even(-w / 2 + .3, w / 2 - .3, 4, 1.1), z + .7, z + 2.65, home=.5)
        for S in (R, L):
            S.storey(-d / 2, d / 2, z, z + fh, even(-d / 2 + .5, d / 2 - .5, 5, 1.0), z + .75, z + 2.5, home=.4, head=None)
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, 4.2, 0)
    F.slab(-w / 2, w / 2, H - .5, H - .25, 0, .10, LIM, "Terra"); F.escape(1.5, [4.75 + k * fh for k in range(3)]); F.cornice(-w / 2, w / 2, H - .1, .8, .48, (.30, .27, .22), .8); plain(B, w, 0, H, fh, 3); top(p, w, d, H, .55, lo); note("row1", w, d, H, (0, 3.5, w - 1.6, .62, .17), (-w / 2 + .45, 4.6, 7.2)); return p


def bay3(F, x, z0, z1, fh, c, mat, w=2.5, out=.95, home=.6, n0=0):
    """A three-sided bay from the first floor to the roof."""
    P = F.P; X = [(x - w / 2, 0), (x - w / 2 + .75, out), (x + w / 2 - .75, out), (x + w / 2, 0)]; m = int(round((z1 - z0) / fh))
    for (a, oa), (b, ob) in zip(X, X[1:]):
        t = np.array((b - a, ob - oa)); ln = np.linalg.norm(t); t = t / ln; ex = F.ex * t[0] + F.en * t[1]; en = np.cross(ex, (0, 0, 1)); G = Face(F.p, P((a + b) / 2, (oa + ob) / 2, 0), ex, en, F.lo, F.q)
        for k in range(m):
            z = z0 + k * fh; G.storey(-ln / 2, ln / 2, z, z + fh, [(-ln / 2 + .14, ln / 2 - .14)], z + .75, z + 2.7, c, mat, .10, 0, home, None if F.lo else LIM, None)
            G.slab(-ln / 2 - .03, ln / 2 + .03, z + fh - .36, z + fh - .16, 0, .07, LIM, "Terra", ends=False) if not F.lo else None
        G.slab(-ln / 2 - .05, ln / 2 + .05, z1, z1 + .35, -.3, .12, (.30, .27, .22))
    for z, s in ((z0, -1), (z1 + .35, 1)):
        q = [P(a, o, z) for a, o in X]; F.p.raw("Matte", q, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(2, 1, 0), (3, 2, 0)], np.tile(TAR, (4, 1)))


def row2(lo=False):
    """Two floors and a bay window. The tavern has been downstairs since before downstairs."""
    w, d, fh = 8.2, 17, 3.6; H = 4.3 + fh; p = Prop(); F, R, L, B = faces(p, w, d, lo, 13); F.shop(-w / 2, w / 2, 4.1, NAVY, None, .26); F.rect(-w / 2, w / 2, 4.1, 4.3, 0); F.storey(-w / 2, w / 2, 4.3, H, [(1.35, 2.35)], 5.0, 7.0, home=.7); bay3(F, -1.55, 4.3, H - .2, H - 4.5, B1, "Brick", 3.0, 1.0, .7)
    F.cornice(-w / 2, w / 2, H - .2, .75, .42, (.10, .13, .20), .7); plain(R, d, 0, H, fh, 0); plain(L, d, 0, H, fh, 0); plain(B, w, 0, H, fh, 2); top(p, w, d, H, .6, lo); note("row2", w, d, H, (0, 3.62, w - 1.6, .62, .17), (w / 2 - .35, 4.2, 3.4)); return p


def flat0(lo=False):
    """Eight flats in grey stone with two bays, a stoop, and a radiator that knocks."""
    w, d, fh = 12.4, 18, 3.4; z0 = 1.2; H = z0 + 4 * fh; p = Prop(); F, R, L, B = faces(p, w, d, lo, 14); F.slab(-w / 2, w / 2, 0, z0, 0, .12, STO, "Terra")
    for k in range(4):
        z = z0 + k * fh; F.storey(-w / 2, w / 2, z, z + fh, [(-.62, .62)] if k else [(-.75, .75)], z + (.7 if k else .02), z + 2.6, LIM, "Terra", home=.7, sill=STO if k else None, head=STO2, kind=0 if k else 5, rc=LIM)
        for S in (R, L):
            S.storey(-d / 2, d / 2, z, z + fh, even(-d / 2 + .5, d / 2 - .5, 5, 1.0), z + .75, z + 2.5, home=.6, head=None)
    for x in (-3.75, 3.75):
        bay3(F, x, z0, H, fh, LIM, "Terra", 3.4, 1.05, .7)
    for k in range(5):
        F.slab(-1.3, 1.3, 0, z0 - .22 * k, .1, .75 + .32 * k, STO, "Terra")
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, z0, 0)
    F.slab(-1.4, 1.4, z0 + 2.75, z0 + 3.0, 0, 1.0, LIM, "Terra"); F.cornice(-w / 2, w / 2, H - .1, .8, .45, (.34, .31, .27), .7, "Terra"); plain(B, w, 0, H, fh, 4); top(p, w, d, H, .5, lo); note("flat0", w, d, H); return p


def loft0(lo=False):
    """Six floors of making things, later of storing them, later of living in them."""
    w, d, fh = 18.4, 19, 3.9; z0 = 4.6; H = z0 + 5 * fh + .8; p = Prop(); F, R, L, B = faces(p, w, d, lo, 15)
    for G, W, n in ((F, w, 5), (R, d, 5), (L, d, 5)):
        s = (W - .8) / n; X = [(-W / 2 + .4 + s * k + .5, -W / 2 + .4 + s * (k + 1) - .5) for k in range(n)]
        for k in range(5):
            z = z0 + k * fh; G.storey(-W / 2, W / 2, z, z + fh, X, z + .95, z + 3.45, rev=.32, kind=1, home=.35, head=None)
        G.rect(-W / 2, W / 2, z0 + 5 * fh, H, 0)
        if not lo:
            for k in range(n + 1):
                x = -W / 2 + .4 + s * k; G.slab(max(-W / 2, x - .42), min(W / 2, x + .42), z0 - .2, H - .7, 0, .24, B1, "Brick")
            for k in range(5):
                for a, b in X:
                    G.slab((a + b) / 2 - .3, (a + b) / 2 + .3, z0 + k * fh + .25, z0 + k * fh + .55, 0, .06, TER2, "Terra")
        G.slab(-W / 2, W / 2, z0 - .35, z0, 0, .30, LIM, "Terra"); G.slab(-W / 2, W / 2, H - .75, H - .3, 0, .34, TER2, "Terra")
    F.shop(-w / 2, -.4, z0 - .35, GRN, (.40, .22, .05)); F.shop(.4, w / 2, z0 - .35, OX, None, .2); F.slab(-.4, .4, 0, z0 - .35, 0, .2, LIM, "Terra")
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, z0, 0)
        for a, b in even(-d / 2 + .6, d / 2 - .6, 4, 2.4):
            S.glass(a, b, 1.2, 3.4, .03, 3, .6)
            S.slab(a - .1, b + .1, 1.05, 1.2, 0, .10, LIM, "Terra") if not lo else None
    plain(B, w, 0, H, fh, 5, 1.6, 2.2, kind=1); top(p, w, d, H, .9, lo); note("loft0", w, d, H, (-w / 4, z0 - .85, 6.6, .66, .17), (w / 2 - .5, 5.4, 9.5), (0, 0)); return p


def loft1(lo=False):
    """A warehouse with its sleeves rolled up: docks below, arched windows above, iron stars holding it together."""
    w, d, fh = 16.0, 17, 3.7; z0 = 4.4; H = z0 + 4 * fh + .7; p = Prop(); F, R, L, B = faces(p, w, d, lo, 16)
    for G, W, n in ((F, w, 6), (R, d, 6), (L, d, 6)):
        X = even(-W / 2 + .4, W / 2 - .4, n, 1.35)
        for k in range(4):
            z = z0 + k * fh; G.storey(-W / 2, W / 2, z, z + fh, X, z + .8, z + 2.8, rev=.26, kind=0, home=.25, head=None, sill=STO)
            for a, b in X if not lo else ():
                m = (a + b) / 2; G.slab(a - .18, b + .18, z + 2.8, z + 3.02, 0, .07, B1, "Brick"); G.slab(a + .15, b - .15, z + 3.02, z + 3.20, 0, .07, B1, "Brick")
            if not lo and k < 3:
                for a, b in zip(X, X[1:]):
                    x = (a[1] + b[0]) / 2; G.slab(x - .2, x + .2, z + fh - .06, z + fh + .06, 0, .07, IRON); G.slab(x - .06, x + .06, z + fh - .2, z + fh + .2, 0, .07, IRON)
        G.rect(-W / 2, W / 2, z0 + 4 * fh, H, 0); G.slab(-W / 2, W / 2, H - .45, H, 0, .16, B1, "Brick")
        for k in range(int(W / .8)) if not lo else ():
            x = -W / 2 + .4 + .8 * k; G.slab(x - .16, x + .16, H - .8, H - .45, 0, .12, B1, "Brick")
    F.storey(-w / 2, w / 2, -7, z0, [(-6.6, -3.6), (-1.5, 1.5), (3.6, 6.6)], .02, 3.3, rev=.5, kind=3, home=0, head=STO, sill=None)
    for x, c in ((-5.1, OX), (0, GRN), (5.1, OX)):
        if lo:
            F.rect(x - 1.5, x + 1.5, 0, 3.3, .05, c, "Matte"); continue
        for k in range(8):
            F.slab(x - 1.5, x + 1.5, .1 + k * .4, .47 + k * .4, -.45, -.36, np.array(c) * (1 + .1 * (k % 2)))
        F.slab(x - 1.9, x + 1.9, 3.75, 3.9, 0, 1.5, IRON); F.slab(x - 1.6, x + 1.6, 0, .32, 0, .35, (.09, .075, .06))
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, z0, 0)
    plain(B, w, 0, H, fh, 5, 1.2, 1.9); top(p, w, d, H, .8, lo); note("loft1", w, d, H, None, None, (0, 0)); return p


def office0(lo=False):
    """Nine floors in cream terra-cotta, 1895. The windows are as wide as the steel allows, which at the time was news."""
    w, d, fh = 16.6, 18, 3.55; z0 = 8.6; H = z0 + 7 * fh + 1.6; p = Prop(); F, R, L, B = faces(p, w, d, lo, 17)
    for G, W, n in ((F, w, 3), (R, d, 3), (L, d, 3)):
        s = (W - 1.0) / n; X = [(-W / 2 + .5 + s * k + .42, -W / 2 + .5 + s * (k + 1) - .42) for k in range(n)]
        G.storey(-W / 2, W / 2, 4.6, z0, X, 5.2, 8.0, TER, "Terra", .3, 2, .6, None, None)
        for k in range(7):
            z = z0 + k * fh; G.storey(-W / 2, W / 2, z, z + fh, X, z + .75, z + 2.95, TER, "Terra", .26, 2, .5, None, None)
            if not lo:
                for a, b in X:
                    G.slab(a, b, z + .12, z + .52, 0, .06, TER2, "Terra")
        if not lo:
            for k in range(n + 1):
                x = -W / 2 + .5 + s * k
                for u in (-.24, .24):
                    G.slab(max(-W / 2, x + u - .11), min(W / 2, x + u + .11), z0, H - 1.7, 0, .16, TER, "Terra")
        G.rect(-W / 2, W / 2, z0 + 7 * fh, H, 0, TER, "Terra"); G.slab(-W / 2 - .1, W / 2 + .1, z0 - .45, z0, 0, .28, TER2, "Terra"); G.slab(-W / 2, W / 2, 4.2, 4.6, 0, .22, TER2, "Terra"); G.cornice(-W / 2, W / 2, H - 1.5, 1.7, 1.35, TER, .85, "Terra")
    for a, b in ((-w / 2, -w / 6), (w / 6, w / 2)):
        F.shop(a, b, 4.2, IRON, None, .15 if a < 0 else -.15, pier=TER)
    F.storey(-w / 6, w / 6, -7, 4.2, [(-1.5, 1.5)], .02, 3.5, TER, "Terra", .8, 5, 1, None, None); F.slab(-2.0, 2.0, 3.55, 3.85, 0, 1.7, (.30, .22, .09))
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, 0, 0, STO, "Terra"); S.storey(-d / 2, d / 2, 0, 4.2, even(-d / 2 + .5, d / 2 - .5, 3, 4.0), .7, 3.6, TER, "Terra", .2, 3, .7, STO, None)
    B.rect(-w / 2, w / 2, -7, 4, 0, B1); plain(B, w, 0, H, fh, 5, 1.2, 1.8); top(p, w, d, H, .4, lo, TER); note("office0", w, d, H, (-w / 3, 3.72, 4.4, .60, .17), (w / 2 - .5, 9.2, 9.0)); return p


def office1(lo=False):
    """Limestone, 1929: every line goes up. They finished it in October."""
    w, d, fh = 15.4, 18, 3.6; z0 = 5.2; p = Prop(); tiers = [(w, d, 9, 0), (w - 4.0, d - 5, 3, 2.0), (w - 7.6, d - 9, 2, 4.0)]; z = z0
    for ti, (W, D, m, y0) in enumerate(tiers):
        q = np.random.default_rng(18 + ti); hz = z + m * fh; G4 = (Face(p, (0, y0, 0), (1, 0, 0), (0, -1, 0), lo, q), Face(p, (W / 2, y0 + D / 2, 0), (0, 1, 0), (1, 0, 0), lo, q), Face(p, (-W / 2, y0 + D / 2, 0), (0, -1, 0), (-1, 0, 0), lo, q), Face(p, (0, y0 + D, 0), (-1, 0, 0), (0, 1, 0), lo, q))
        for gi, (G, U) in enumerate(zip(G4, (W, D, D, W))):
            n = max(2, int(round(U / 2.55))); s = U / n; X = even(-U / 2, U / 2, n, 1.45)
            for k in range(m):
                zz = z + k * fh; G.storey(-U / 2, U / 2, zz, zz + fh, X, zz + .9, zz + 2.95, LIM, "Terra", .30, 4, .5, None, None)
                if not lo and gi < 3:
                    for a, b in X:
                        G.rect(a, b, zz - .05, zz + .9, .02, (.17, .16, .15), "Matte")
            if not lo:
                for k in range(n + 1):
                    x = -U / 2 + s * k; G.slab(max(-U / 2, x - .30), min(U / 2, x + .30), z - .3, hz + .9, 0, .26, np.array(LIM) * 1.08, "Terra")
            G.rect(-U / 2, U / 2, hz, hz + .55, 0, LIM, "Terra")
        p.quad([(-W / 2, y0, hz + .3), (W / 2, y0, hz + .3), (W / 2, y0 + D, hz + .3), (-W / 2, y0 + D, hz + .3)], "Matte", c=TAR); z = hz
    F, R, L, B = faces(p, w, d, lo, 19)
    for S, U in ((F, w), (R, d), (L, d), (B, w)):
        S.rect(-U / 2, U / 2, -7, 0, 0, STO2, "Terra")
    F.storey(-w / 2, w / 2, 0, z0, [(-6.6, -2.7), (-1.6, 1.6), (2.7, 6.6)], .5, 4.3, STO2, "Terra", .5, 3, .7, None, None); F.slab(-1.9, 1.9, 4.3, 4.6, 0, .5, (.42, .30, .10)); F.slab(-w / 2, w / 2, z0 - .3, z0, 0, .32, STO, "Terra")
    for S, U in ((R, d), (L, d), (B, w)):
        S.storey(-U / 2, U / 2, 0, z0, even(-U / 2 + .5, U / 2 - .5, 4, 2.2), .9, 4.0, STO2, "Terra", .3, 3, .6, None, None)
    cz = z + .5; p.part(cyl((0, 8.5, cz + 3.2), .16, 6.4, "z", 6, r2=.05), "Matte", (.45, .46, .47)); p.box(0, 8.5, cz + 6.4, .34, .34, .34, (1, .08, .04), "Emit"); note("office1", w, d, z, (-4.65, 4.62, 3.6, .5, .30), (-w / 2 + .4, 6.4, 9.0), roof=False); return p


def bank(lo=False):
    """Presque Savings & Loan. Six columns were ordered."""
    w, d = 17.0, 19; H = 12.6; p = Prop(); F, R, L, B = faces(p, w, d, lo, 20); c = np.array(LIM) * 1.08
    F.rect(-w / 2, w / 2, -7, 9.6, -1.7, c, "Terra"); p.quad([(-w / 2, 0, .9), (w / 2, 0, .9), (w / 2, 1.7, .9), (-w / 2, 1.7, .9)], "Terra", c=STO)
    for k in range(4 if not lo else 1):
        F.slab(-w / 2 + .2, w / 2 - .2, -1, .9 - .22 * k, -.2, .1 + .34 * k, STO, "Terra")
    for x in (-w / 2 + .9, w / 2 - .9):
        F.slab(x - .9, x + .9, .9, 9.6, -1.7, 0, c, "Terra")
    for x in (-3.9, -1.3, 1.3, 3.9)[(0 if not lo else 0):]:
        p.part(cyl((x * 1.12, .55, 5.05), .56, 7.7, "z", 12 if not lo else 6, r2=.47), "Terra", c * 1.05); p.box(x * 1.12, .55, .9, 1.4, 1.3, .35, c, "Terra"); p.box(x * 1.12, .55, 8.9, 1.35, 1.25, .7, c, "Terra")
    F.glass(-1.1, 1.1, .9, 4.6, -1.66, 5, 1)
    for x in (-3.9, 3.9):
        F.glass(x - .9, x + .9, 2.2, 7.6, -1.66, 1, .9)
    F.glass(-1.1, 1.1, 5.3, 7.6, -1.66, 1, .9)
    F.slab(-w / 2, w / 2, 9.6, 11.2, -1.8, .10, c, "Terra"); F.cornice(-w / 2, w / 2, 11.0, .9, .8, c, .7, "Terra"); a = np.array([(-w / 2 - .5, 11.9), (w / 2 + .5, 11.9), (0, 14.4)]); p.part(prism(a, "y", -.45, 1.6), "Terra", c)
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, 0, 0, STO, "Terra"); S.storey(-d / 2, d / 2, 0, H - .8, even(-d / 2 + 2, d / 2 - .5, 4, 1.9), 2.2, 8.2, c, "Terra", .35, 1, .7, STO, STO); S.slab(-d / 2, d / 2, 9.6, 9.95, 0, .18, c, "Terra")
    B.rect(-w / 2, w / 2, -7, H - .8, 0, B1); top(p, w, d, H - .9, .5, lo, c); note("bank", w, d, H + 1.5, (0, 10.0, 11.0, .95, .13), roof=False); return p


def cinema(lo=False):
    """The Paragon, 1926. Two thousand seats, one film."""
    w, d = 18.0, 26; H = 15.4; p = Prop(); F, R, L, B = faces(p, w, d, lo, 21); c = np.array(TER) * 1.05
    for x0, x1, z0, z1 in ((-w / 2, w / 2, -7, 0), (-w / 2, w / 2, 4.1, 6.6), (-w / 2, -7.5, 6.6, 11.6), (-5.9, 5.9, 6.6, 11.6), (7.5, w / 2, 6.6, 11.6), (-w / 2, w / 2, 11.6, H - 1.4)) if not lo else ((-w / 2, w / 2, -7, H - 1.4),):
        F.rect(x0, x1, z0, z1, 0, c, "Terra")
    n = 14 if not lo else 6; a = np.linspace(0, np.pi, n + 1); r = 3.6; zc = 9.2; P = F.P; seed = .37
    V = [P(-r, .04, 6.6), P(r, .04, 6.6)] + [P(r * math.cos(t), .04, zc + r * math.sin(t)) for t in a]; p.raw("Win", V, [(0, 1, 2)] + [(0, k, k + 1) for k in range(2, len(V) - 1)], np.tile((seed, 5 / 8, 1), (len(V), 1)), [((v - P(-r, 0, 6.6)) @ F.ex / (2 * r), (v[2] - 6.6) / (zc + r - 6.6)) for v in V])
    if not lo:
        for u, v in zip(a, a[1:]):
            q = [P(m * math.cos(t), o, zc + m * math.sin(t)) for o in (0, .4) for m, t in ((r, u), (r + .62, u), (r + .62, v), (r, v))]; p.raw("Terra", q, [(4, 5, 6), (4, 6, 7), (5, 1, 2), (5, 2, 6), (0, 4, 7), (0, 7, 3)], np.tile(TER2, (8, 1)))
        for k in range(1, 4):
            x = -r + 2 * r * k / 4; F.slab(x - .06, x + .06, 6.6, zc + math.sqrt(r * r - x * x), 0, .12, (.12, .09, .05))
        for x in (-w / 2 + .9, -5.0, 5.0, w / 2 - .9):
            F.slab(x - .55, x + .55, 5.9, H - 1.5, 0, .35, c * .96, "Terra"); F.slab(x - .7, x + .7, H - 1.7, H - .9, 0, .55, TER2, "Terra")
            p.part(lathe([(0, 0), (.42, 0), (.5, .5), (.2, 1.0), (.12, 1.5), (0, 1.8)], 8, "z", closed=False).move(x, -.1, H - .4), "Terra", TER2)
        for x in (-6.7, 6.7):
            F.storey(x - .8, x + .8, 6.6, 11.6, [(x - .5, x + .5)], 7.2, 10.6, c, "Terra", .2, 5, 1, TER2, TER2)
    F.cornice(-w / 2, w / 2, H - 1.4, 1.2, .8, TER2, .8, "Terra")
    p.box(0, -1.9, 4.3, 12.4, 3.8, 1.5, (.33, .035, .03)); p.box(0, -1.9, 4.24, 12.2, 3.6, .08, (.62, .40, .17), "Lit")
    for z in (4.36, 5.70):
        for k in range(30 if not lo else 0):
            p.box(-6.1 + 12.2 * k / 29, -3.83, z, .09, .07, .09, (1, .74, .36), "Emit")
        for s in (-1, 1):
            for k in range(8 if not lo else 0):
                p.box(s * 6.23, -.3 - 3.3 * k / 7, z, .07, .09, .09, (1, .74, .36), "Emit")
    F.storey(-6, 6, 0, 4.1, [(-5.4, -2.6), (-1.9, 1.9), (2.6, 5.4)], .1, 3.2, (.12, .025, .02), "Matte", .8, 5, 1, None, None); p.box(0, -1.2, 0, 1.6, 1.3, 1.1, (.42, .30, .10)); p.box(0, -1.2, 1.1, 1.5, 1.2, 1.2, (.55, .52, .40), "Lit"); p.box(0, -1.2, 2.3, 1.8, 1.5, .3, (.42, .30, .10))
    for x in (-w / 2 + 1.5, w / 2 - 1.5):
        F.shop(x - 1.5, x + 1.5, 4.1, OX, None, 0)
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, H - .6, 0)
    B.rect(-w / 2, w / 2, -7, H - .6, 0); top(p, w, d, H - .8, .5, lo); note("cinema", w, d, H, (0, 5.05, 10.8, 1.02, 3.86), (-6.9, 6.2, 9.4), (0, 0), roof=False); return p


def garage(lo=False):
    """Five decks. The sign says FULL. It is a painted sign."""
    w, d, fh = 25.0, 20, 2.9; H = .4 + 5 * fh + 1.1; p = Prop(); c = (.42, .40, .36); q = np.random.default_rng(22); F, R, L, B = faces(p, w, d, lo, 22); p.box(0, d / 2, -7, w, d, 7.3, (.25, .24, .22))
    for k in range(1, 6):
        z = .4 + k * fh; p.box(0, d / 2, z - .35, w, d, .35, np.array(c) * .8)
        for G, U in ((F, w), (R, d), (L, d), (B, w)):
            G.slab(-U / 2, U / 2, z - .45, z + .95, -.2, .06, c, "Terra")
        if not lo and k < 5:
            for x in np.arange(-w / 2 + 2, w / 2 - 1, 2.7):
                if abs(x) > 1.2:
                    cc = np.array([(.45, .06, .05), (.10, .16, .30), (.60, .58, .52), (.08, .09, .10), (.35, .30, .12), (.12, .25, .18), (.50, .50, .52)][q.integers(7)]); p.box(x, 2.6, z + .55, 1.8, 4.2, .55, cc); p.box(x, 2.9, z + 1.1, 1.5, 2.2, .45, (.03, .035, .04)); p.box(x, 2.9, z + 1.5, 1.45, 2.0, .06, cc)
    n = 6
    for i in range(n + 1):
        x = -w / 2 + .35 + (w - .7) * i / n
        for y in ((.2, d - .2) if lo else (.2, d / 2, d - .2)):
            p.box(x, y, -1, .6, .6, H - .2, np.array(c) * .92, "Terra")
    p.box(0, d * .75, .4, w - 1, d * .45, 5 * fh - .5, (.045, .043, .04)); p.box(-1.2, .1, .4, .25, .5, 2.4, (.80, .55, .04)); p.box(3.8, .1, .4, .25, .5, 2.4, (.80, .55, .04)); p.box(1.3, -.2, 1.35, 4.6, .10, .14, (.80, .10, .05)); p.box(-2.4, .4, 0, 1.6, 1.6, 2.5, OX); p.box(-2.4, -.42, 1.0, 1.2, .06, 1.1, (1, .8, .5), "Lit")
    for x, z, s in ((w / 2 - 1.6, H, 1),):
        p.box(x, 1.4, z - 1, 2.6, 2.6, 4.2, (.36, .20, .13), "Matte")
    note("garage", w, d, H, (-7.4, .4 + fh + .25, 8.4, 1.05, .10), (w / 2 - 1.2, 3.2, 10.5), roof=False); return p


def hotel(lo=False):
    """Hotel Presque. Eight floors, 140 rooms, no view, but nearly."""
    w, d, fh = 16.4, 17, 3.35; z0 = 5.0; H = z0 + 7 * fh + .5; p = Prop(); F, R, L, B = faces(p, w, d, lo, 23)
    for G, W, n in ((F, w, 6), (R, d, 6), (L, d, 6)):
        X = even(-W / 2 + .7, W / 2 - .7, n, 1.15)
        for k in range(7):
            z = z0 + k * fh; G.storey(-W / 2, W / 2, z, z + fh, X, z + .75, z + 2.55, home=.6, head=TER if k in (0, 6) else None, sill=TER)
        if not lo:
            for k in range(int((H - z0) / .62)):
                for x in (-W / 2, W / 2):
                    o = .55 if k % 2 else .32; a, b = (x, x + o) if x < 0 else (x - o, x); G.slab(a, b, z0 + k * .62 + .04, z0 + k * .62 + .58, 0, .05, TER, "Terra")
        G.rect(-W / 2, W / 2, z0 + 7 * fh, H, 0); G.slab(-W / 2, W / 2, z0 - .4, z0, 0, .2, TER, "Terra"); G.slab(-W / 2, W / 2, z0 + 6 * fh - .1, z0 + 6 * fh + .15, 0, .12, TER, "Terra"); G.cornice(-W / 2, W / 2, H - .4, 1.0, .75, TER2, .7, "Terra")
    F.storey(-w / 2, w / 2, -7, z0 - .4, [(-7.0, -2.6), (-1.6, 1.6), (2.6, 7.0)], .55, 3.9, STO, "Terra", .4, 3, .9, None, None); p.box(0, -1.9, 3.5, 4.6, 3.8, .35, OX); p.box(0, -1.9, 3.44, 4.3, 3.5, .07, (1, .80, .46), "Emit")
    for x in (-2.0, 2.0):
        p.part(cyl((x, -3.5, 1.75), .07, 3.5, "z", 6), "Matte", (.45, .33, .10))
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, 0, 0, STO, "Terra"); S.storey(-d / 2, d / 2, 0, z0 - .4, even(-d / 2 + .5, d / 2 - .5, 4, 2.6), .8, 3.7, STO, "Terra", .3, 3, .7, None, None)
    plain(B, w, 0, H, fh, 6); top(p, w, d, H, .4, lo)
    for x in np.arange(-6.6, 6.7, 2.2) if not lo else (-6.6, 0, 6.6):  # what holds up the name
        p.box(x, 3.0, H, .16, .16, 5.2, IRON); p.part(tube([(x, 3.1, H + 4.6), (x, 5.6, H)], .06, 4), "Matte", IRON)
    for z in (1.0, 2.9, 4.9):
        p.box(0, 3.0, H + z, 13.4, .14, .14, IRON)
    note("hotel", w, d, H, None, (-w / 2 + .5, 6.0, 9.0), roof=False); return p


def diner(lo=False):
    """Delivered whole, on a lorry, in 1948. There was a space."""
    w, d = 15.0, 7.0; p = Prop(); s = (.62, .64, .66); F, R, L, B = faces(p, w, d, lo, 24); p.box(0, d / 2, -7, w - .2, d - .2, 7.5, STO2)
    p.part(prism(np.array([(0, .5), (d, .5), (d, 3.0), (d - .5, 3.5), (.5, 3.5), (0, 3.0)]), "x", -w / 2, w / 2), "Matte", s)
    for G, W, n in ((F, w, 8), (R, d, 3), (L, d, 3)):
        for z, c in ((.75, (.45, .04, .04)), (1.05, (.45, .04, .04)), (3.02, (.45, .04, .04))):
            G.slab(-W / 2, W / 2, z, z + .10, 0, .06, c)
        for a, b in even(-W / 2 + .3, W / 2 - .3, n, (W - .6) / n - .16):
            G.glass(a, b, 1.4, 2.85, .02, 3, 1)
    p.box(-2.8, -.5, 0, 1.9, 1.0, 3.2, s); q4(p, -3.45, -2.15, .5, 2.7, -1.02, (.4, 3 / 8, 1), "Win"); p.box(0, d / 2, 3.45, w - 1.5, d - 1.6, .18, (.30, .31, .32)); p.box(4.5, d / 2 + 1, 3.6, .8, .8, 1.6, (.40, .41, .42))
    note("diner", w, d, 4, (2.4, 4.15, 7.4, .95, -.6), roof=False); return p


def brew(lo=False):
    """Kestenbaum's, since 1871: five floors of malt and a copper hat. The whole district smells of toast."""
    w, d, fh = 34.0, 20, 4.2; H = 4.8 + 4 * fh + 1; p = Prop(); F, R, L, B = faces(p, w, d, lo, 25)
    for G, W, n in ((F, w, 9), (R, d, 5), (L, d, 5)):
        X = even(-W / 2 + .5, W / 2 - .5, n, 1.7)
        for k in range(4):
            z = 4.8 + k * fh; G.storey(-W / 2, W / 2, z, z + fh, X, z + .8, z + 3.1, rev=.3, kind=1, home=.45, head=None, sill=STO)
        G.rect(-W / 2, W / 2, 4.8 + 4 * fh, H, 0)
        if not lo:
            for a, b in X:
                m, r = (a + b) / 2, (b - a) / 2 + .1; P = G.P; t = np.linspace(0, np.pi, 7); zc = 4.8 + 3 * fh + 3.1; V = [P(m + r * math.cos(u), .05, zc + r * .8 * math.sin(u)) for u in t]; p.raw("Win", V, [(0, k, k + 1) for k in range(1, 6)], np.tile((.5, 1 / 8, .4), (7, 1)), [((v - P(a, 0, 0)) @ G.ex / (b - a), .9) for v in V]); G.slab(a - .35, a - .12, 5.2, zc, 0, .16, B1, "Brick"); G.slab(b + .12, b + .35, 5.2, zc, 0, .16, B1, "Brick")
            for k in range(int(W / 1.0)):
                x = -W / 2 + .5 + k; G.slab(x - .2, x + .2, H - 1.1, H - .6, 0, .16, B1, "Brick")
        G.slab(-W / 2, W / 2, H - .6, H - .1, 0, .26, CRM, "Terra"); G.slab(-W / 2, W / 2, 4.4, 4.8, 0, .2, CRM, "Terra")
    X = [(-14.5, -11.5), (-9.5, -6.5), (-4.5, -1.5), (1.5, 4.5), (6.5, 9.5), (11.5, 14.5)]; F.storey(-w / 2, w / 2, -7, 4.8, X, .02, 3.6, rev=.5, kind=3, home=.5, head=CRM, sill=None)
    for a, b in X[::2]:
        F.slab(a, b, 0, 3.6, -.45, -.3, GRN)
    for S in (R, L):
        S.rect(-d / 2, d / 2, -7, 4.8, 0)
    plain(B, w, 0, H, fh, 8, 1.4, 2.0); top(p, w, d, H, .9, lo)
    tx, tw = -12.74, 8.5; q = np.random.default_rng(9)
    for (o, ex, en) in (((tx, 0, 0), (1, 0, 0), (0, -1, 0)), ((tx + tw / 2, tw / 2, 0), (0, 1, 0), (1, 0, 0)), ((tx - tw / 2, tw / 2, 0), (0, -1, 0), (-1, 0, 0)), ((tx, tw, 0), (-1, 0, 0), (0, 1, 0))):
        G = Face(p, o, ex, en, lo, q); G.o = G.o - G.en * .02 + G.en * .32
        G.rect(-tw / 2 - .3, tw / 2 + .3, 0 if en[1] < 0 else H, H + 8.6, 0) if en[1] >= 0 else (G.slab(-tw / 2 - .3, tw / 2 + .3, 4.8, H + 8.6, -.3, 0, B1, "Brick"))
        G.slab(-tw / 2 - .3, tw / 2 + .3, H + 8.2, H + 8.8, 0, .4, CRM, "Terra"); G.slab(-tw / 2 - .3, tw / 2 + .3, H + 1.0, H + 1.4, 0, .16, CRM, "Terra")
        for a, b in even(-tw / 2, tw / 2, 3, 1.2):
            G.glass(a, b, H + 5.4, H + 7.6, .03, 0, .3)
    zc = H + 8.8; p.part(cyl((tx, tw / 2, zc + 1.0), 3.9, 2.0, "z", 12, r2=3.5), "Matte", COP); p.part(sphere((tx, tw / 2, zc + 2.0), 3.5, 14 if not lo else 8, sz=.85), "Matte", COP); p.part(cyl((tx, tw / 2, zc + 6.0), .5, 2.6, "z", 8, r2=.12), "Matte", np.array(COP) * 1.2)
    note("brew", w, d, H, (5.0, H - 2.6 - 4.4, 13, 1.9, .20), None, (0, 0), roof=False); return p


# ---------------------------------------------------------------- things on roofs
def wtank(lo=False):
    p = Prop(); wood = (.20, .125, .075)
    if lo:
        p.part(cyl((0, 0, 6.2), 1.95, 4.0, "z", 8), "Matte", wood); p.part(cyl((0, 0, 8.9), 2.15, 1.5, "z", 8, r2=.08), "Matte", (.10, .095, .09))
        for x in (-1.6, 1.6):
            for y in (-1.6, 1.6):
                p.box(x, y, 0, .16, .16, 4.1, IRON)
        return p
    p.part(cyl((0, 0, 6.2), 1.95, 4.0, "z", 14), "Matte", wood); p.part(cyl((0, 0, 8.9), 2.15, 1.5, "z", 14, r2=.08), "Matte", (.10, .095, .09))
    for z in (4.6, 5.6, 6.6, 7.6):
        p.part(cyl((0, 0, z), 1.99, .07, "z", 14), "Matte", IRON)
    p.box(0, 0, 3.95, 4.2, 4.2, .22, IRON)
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            p.box(x, y, 0, .16, .16, 4.0, IRON)
        p.part(tube([(x, -1.6, .2), (x, 1.6, 3.8)], .045, 3), "Matte", IRON); p.part(tube([(-1.6, x, 3.8), (1.6, x, .2)], .045, 3), "Matte", IRON)
    p.part(cyl((0, 0, 2.0), .14, 4.0, "z", 6), "Matte", (.14, .14, .14)); return p


def pent(lo=False):
    p = Prop(); p.box(0, 0, 0, 4.2, 3.6, 3.0, B1, "Brick")
    if lo:
        p.box(3.6, .8, 0, 1.3, 1.2, 1.0, (.40, .41, .41)); return p
    p.box(0, 0, 3.0, 4.5, 3.9, .18, LIM, "Terra"); p.box(1.0, -1.83, 0, .95, .06, 2.05, OX)
    for x, y, s in ((3.6, .8, 1.3), (3.8, -1.2, .9), (-3.4, .4, 1.6)):
        p.box(x, y, 0, s, s * .9, s * .75, (.40, .41, .41)); p.part(cyl((x, y, s * .8), s * .32, .12, "z", 8), "Matte", (.10, .10, .10))
    p.part(cyl((-1.2, .8, 4.2), .22, 2.4, "z", 6), "Matte", (.25, .12, .08)); return p


def board():
    """A hoarding on legs, 11 x 4.8. The picture comes from the sign sheet."""
    p = Prop(); p.box(0, .22, 1.6, 11.2, .22, 5.0, (.09, .095, .09)); p.box(0, -.35, 1.4, 11.2, .9, .10, IRON)
    for x in (-4.6, -1.5, 1.5, 4.6):
        p.box(x, .25, 0, .18, .18, 2, IRON); p.part(tube([(x, .35, 5.6), (x, 3.2, 0)], .07, 4), "Matte", IRON); p.box(x, -.95, 1.5, .12, .7, .08, IRON); p.box(x, -1.25, 1.42, .55, .22, .16, (1, .86, .62), "Emit")
    return p


# ---------------------------------------------------------------- the elevated
LW, LH = 17.6, 6.3  # between the columns, and from the street to the underside of the ties


def lbent():
    """Two columns and what they carry. Origin at the middle of the street; x across."""
    p = Prop(); hx = LW / 2; c = LGRN
    for s in (-1, 1):
        x = s * hx
        for u in (-.19, .19):
            p.box(x + u, 0, -1.5, .06, .42, LH + .6, c)
        p.box(x, 0, -1.5, .34, .05, LH + .6, c); p.box(x, 0, -.2, .8, .8, .45, STO); p.box(x, 0, .25, .62, .62, .12, np.array(c) * .8)
        for k in range(5):
            p.box(x, 0, .9 + k * .95, .46, .46, .06, np.array(c) * .85)
        p.part(tube([(s * 5.6, 0, LH - 1.0), (s * 5.6, 0, LH - 1.35)], .03, 4), "Matte", INK); p.part(cyl((s * 5.6, 0, LH - 1.42), .34, .16, "z", 8, r2=.10), "Matte", GRN); p.part(cyl((s * 5.6, 0, LH - 1.52), .13, .08, "z", 6), "Emit", (1, .70, .36))
        g = np.array([(x - s * .2, LH - 2.3), (x - s * .2, LH - .95), (x - s * 1.6, LH - .95)]); p.part(prism(g, "y", -.03, .03), "Matte", c)
    p.box(0, 0, LH - 1.0, LW + .8, .06, .95, c); p.box(0, 0, LH - 1.02, LW + .8, .40, .07, c); p.box(0, 0, LH - .10, LW + .8, .40, .07, c)
    for k in range(11):
        p.box(-hx + LW * (k + .5) / 11, 0, LH - .96, .06, .34, .86, np.array(c) * .9)
    return p


def lspan(L=15.0, lo=False):
    """One bay of the way: four girders, two tracks, a plank walk each side. x across, y along, origin at the middle of the bay, street level."""
    p = Prop(); c = LGRN; z = LH; wood = (.115, .085, .062)
    for x in (-3.15, -1.25, 1.25, 3.15):
        p.box(x, 0, z - .95, .07, L, .95, c); p.box(x, 0, z - .97, .36, L, .06, c)
    if lo:
        p.box(0, 0, z, 7.6, L, .20, np.array(wood) * .8)
    else:
        n = int(round(L / .62))
        for k in range(n):
            y = -L / 2 + L * (k + .5) / n
            for x in (-2.2, 2.2):
                p.box(x, y, z, 2.7, .24, .20, np.array(wood) * (.75 + .5 * ((k * 7 + int(x > 0)) % 5) / 5))
            if k % 4 == 1:
                p.box(0, y, z - .02, 7.6, .20, .18, np.array(wood) * .8)
        for k in range(3):
            for s in (-1, 1):
                p.part(tube([(s * 1.25, -L / 2 + k * L / 3, z - .85), (s * 3.15, -L / 2 + (k + 1) * L / 3, z - .85)], .05, 3), "Matte", c)
    for x in (-2.92, -1.48, 1.48, 2.92):
        p.box(x, 0, z + .20, .075, L, .14, (.30, .27, .25))
    for s in (-1, 1):
        p.box(s * 3.52, 0, z + .20, .11, L, .13, (.42, .40, .38)); p.box(s * 4.12, 0, z + .12, .85, L, .06, np.array(wood) * 1.25)
        for h in ((.55, 1.05) if not lo else (1.05,)):
            p.box(s * 4.52, 0, z + .12 + h, .04, L, .04, c)
        for k in range(5 if not lo else 0):
            p.box(s * 4.52, -L / 2 + L * k / 5 + .1, z - .1, .05, .05, 1.3, c)
        p.box(s * 4.15, 0, z - .06, 1.0, .10, .18, c)
    return p


def lstop(lo=False):
    """Market & Fourth: two platforms and a roof over each, forty-five metres, stairs at one end."""
    p = Prop(); L = 45.; z = LH; c = LGRN; wood = (.21, .165, .125)
    for s in (-1, 1):
        x = s * 6.3; p.box(x, 0, z + .92, 3.9, L, .16, wood); p.box(s * 4.42, 0, z + .3, .10, L, .75, c); p.box(s * 8.2, 0, z - .1, .10, L, 1.1, c); p.box(s * 4.42, 0, z + 1.085, .32, L, .02, (.72, .55, .05))
        p.box(s * 8.22, 0, z + 1.05, .08, L, 1.25, (.34, .30, .22)); p.box(s * 8.22, 0, z + 2.3, .14, L, .08, c)
        for y in np.arange(-19.5, 20, 6.5):
            p.box(s * 7.6, y, z + 1.0, .16, .16, 2.9, c); p.part(tube([(s * 7.6, y, z + 3.2), (s * 6.4, y, z + 3.85), (s * 4.9, y, z + 4.05)], .06, 4), "Matte", c); p.box(s * 5.7, y + 3.2, z + 3.62, .5, .16, .07, (1, .82, .5), "Emit")
        P = [(s * 8.7, z + 3.7), (s * 4.3, z + 4.25)]; q = np.array([(P[0][0], P[0][1]), (P[1][0], P[1][1]), (P[1][0], P[1][1] + .1), (P[0][0], P[0][1] + .1)]); p.part(prism(q, "y", -21.5, 21.5), "Matte", (.095, .13, .11)); p.box(s * 4.3, 0, z + 4.12, .06, 43, .34, CRM)
        for y in (-8, 8):
            p.box(s * 7.75, y, z + 1.08, .5, 2.2, .45, (.30, .17, .08)); p.box(s * 8.12, y, z + 1.6, .05, 2.4, .5, (.03, .07, .13), "Matte")
        if not lo:
            for k in range(26):  # stairs
                f = k / 25; p.box(s * 9.5, -20 + f * 9.5, .1 + f * (z + .8), 1.5, .42, .08, np.array(wood) * .8)
            for u in (8.75, 10.25):
                p.part(tube([(s * u, -20.2, 1.1), (s * u, -10.3, z + 2.0)], .05, 4), "Matte", c); p.part(tube([(s * u, -20.2, .1), (s * u, -10.3, z + .9)], .09, 4), "Matte", c)
            p.box(s * 9.2, -9.4, z + .92, 2.4, 2.4, .16, wood); p.box(s * 10.3, -9.4, z + 1.0, .08, 2.4, 1.25, (.34, .30, .22)); p.box(s * 9.5, -9.4, .1, .25, .25, z + .9, c)
    return p


def lcar(lo=False):
    """One car of a train, 14.6 m. Travels along +x. Windows are lit when the lamps are."""
    p = Prop(); L, W, H = 14.6, 2.75, 2.75; z = .62; c, r, g = (.52, .53, .53), (.30, .045, .035), (.08, .08, .085)
    p.part(prism(np.array([(-W / 2, z), (W / 2, z), (W / 2, z + H - .35), (W / 2 - .45, z + H), (-W / 2 + .45, z + H), (-W / 2, z + H - .35)]), "x", -L / 2, L / 2), "Matte", c)
    for s in (-1, 1):
        side4  # the long sides
        y = s * (W / 2 + .012); P = lambda a, b, u, v, o=0.: [(a, y + s * o, u), (b, y + s * o, u), (b, y + s * o, v), (a, y + s * o, v)] if s < 0 else [(b, y + s * o, u), (a, y + s * o, u), (a, y + s * o, v), (b, y + s * o, v)]
        p.quad(P(-L / 2, L / 2, z + .72, z + .98), "Matte", c=r)
        X = np.linspace(-L / 2 + .5, L / 2 - .5, 10)
        for k, (a, b) in enumerate(zip(X, X[1:])):
            if k in (2, 6):
                p.quad(P(a + .1, b - .1, z + .1, z + 2.15, .004), "Matte", c=g); p.quad(P(a + .22, (a + b) / 2 - .06, z + 1.05, z + 1.95, .012), "Win", c=(k / 10, 5 / 8, 1)); p.quad(P((a + b) / 2 + .06, b - .22, z + 1.05, z + 1.95, .012), "Win", c=(k / 9, 5 / 8, 1))
            else:
                p.quad(P(a + .1, b - .1, z + 1.08, z + 1.95, .004), "Win", c=(k / 10, 5 / 8, 1))
    for s in (-1, 1):
        x = s * (L / 2 + .012); Q = lambda a, b, u, v: [(x, a, u), (x, b, u), (x, b, v), (x, a, v)] if s > 0 else [(x, b, u), (x, a, u), (x, a, v), (x, b, v)]
        for a, b in ((-1.15, -.42), (-.32, .32), (.42, 1.15)):
            p.quad(Q(a, b, z + 1.15, z + 2.0), "Win", c=(.3, 5 / 8, 1))
        p.quad(Q(-W / 2, W / 2, z + .72, z + .98), "Matte", c=r); p.box(x, -.85, z + .45, .05, .24, .14, (1, .9, .7), "Emit"); p.box(x, .85, z + .45, .05, .24, .14, (1, .9, .7), "Emit"); p.quad(Q(-.75, .75, z + 2.12, z + 2.40), "Emit", c=(1, .55, .12))
        for a in (-1.0, 1.0):
            pass
    for x in (-4.6, 4.6):
        p.box(x, 0, .18, 2.6, 2.1, .45, g)
        for a in (-.8, .8):
            for s in (-1, 1):
                p.part(cyl((x + a, s * .74, .36), .36, .12, "y", 10), "Matte", (.12, .11, .11))
    p.box(0, 0, .30, 4.4, 1.9, .34, g); p.box(0, 0, z + H - .02, 5.0, 1.3, .22, np.array(c) * .8); return p


# ---------------------------------------------------------------- street furniture
def lampost():
    """Green iron, two pears of light, one over the road and one over whoever is waiting."""
    p = Prop(); c = GRN; p.part(cyl((0, 0, .45), .24, .9, "z", 8, r2=.15), "Matte", c); p.part(tube([(0, 0, .8), (0, 0, 7.4)], .075, 6), "Matte", c)
    for s, l in ((-1, 2.1), (1, 1.0)):
        a = np.linspace(0, np.pi, 7); P = [(0, s * l * (1 - math.cos(t)) / 2, 7.3 + .75 * math.sin(t)) for t in a]; p.part(tube(P, .045, 4), "Matte", c); p.part(cyl((0, s * l, 7.18), .16, .22, "z", 8, r2=.08), "Matte", c); p.part(sphere((0, s * l, 6.92), .22, 8, sz=1.25), "Emit", (1, .70, .36))
    p.part(sphere((0, 0, 7.55), .12, 6), "Matte", c); return p


def signal():
    """Lights over a corner nobody has to stop at today. Colour of "Sig": r = which lamp. Faces -y; arm along +x."""
    p = Prop(); c = (.10, .11, .10); y = (.60, .42, .05); p.part(tube([(0, 0, 0), (0, 0, 6.3)], .10, 6), "Matte", c); p.part(tube([(0, 0, 5.9), (3.0, 0, 6.35), (6.2, 0, 6.4)], .065, 5), "Matte", c)
    for x, z in ((6.0, 5.3), (3.4, 5.25), (.32, 2.6)):
        p.box(x, 0, z, .36, .30, 1.05, y)
        for k, r in enumerate((.9, .5, .1)):
            zz = z + .86 - k * .33
            for s in (-1, 1):
                p.part(cyl((x, s * .16, zz), .115, .03, "y", 10), "Sig", (r, 0, 0)); p.box(x, s * .24, zz + .10, .28, .18, .025, y)
    return p


def hydrant():
    p = Prop(); c = (.52, .05, .03); p.part(lathe([(0, 0), (.17, 0), (.17, .06), (.12, .08), (.12, .52), (.15, .54), (.14, .62), (.05, .72), (0, .74)], 9, "z", closed=False), "Matte", c); p.part(cyl((0, 0, .42), .07, .40, "x", 7), "Matte", c); return p


def meter():
    p = Prop(); p.part(tube([(0, 0, 0), (0, 0, 1.12)], .03, 5), "Matte", (.32, .33, .33)); p.part(cyl((0, 0, 1.30), .115, .11, "y", 10), "Matte", (.36, .38, .39)); p.box(0, 0, 1.10, .15, .12, .16, (.36, .38, .39)); p.box(0, -.062, 1.30, .14, .012, .07, (.75, .05, .03)); return p


def chair():
    """Chrome legs, red vinyl. It means that somebody has shovelled this space, and will be back."""
    p = Prop(); m, r = (.55, .56, .57), (.42, .035, .03)
    for x in (-.18, .18):
        p.part(tube([(x, -.20, 0), (x, -.18, .44)], .014, 4), "Matte", m); p.part(tube([(x, .24, 0), (x, .17, .45), (x, .24, .92)], .014, 4), "Matte", m)
    p.box(0, 0, .43, .43, .42, .07, r); p.box(0, .235, .62, .40, .045, .30, r); return p


def mailbox():
    p = Prop(); c = (.05, .10, .24); p.box(0, 0, .22, .58, .52, .85, c); p.part(cyl((0, 0, 1.07), .26, .58, "x", 12), "Matte", c); p.box(0, -.27, 1.02, .40, .03, .10, (.02, .03, .06))
    for x in (-.24, .24):
        for y in (-.2, .2):
            p.box(x, y, 0, .06, .06, .24, c)
    return p


def bin_():
    p = Prop(); p.part(lathe([(0, .02), (.25, .02), (.31, .85), (.33, .88), (.28, .88), (.24, .5), (0, .5)], 10, "z", closed=False), "Matte", (.06, .10, .08)); p.part(sphere((.04, 0, .74), .20, 6, sz=.6), "Matte", (.55, .52, .44)); return p


def news():
    p = Prop()
    for k, c in enumerate(((.40, .05, .04), (.06, .13, .30), (.60, .42, .05))):
        x = (k - 1) * .56; p.box(x, 0, .12, .48, .42, .92, c); p.box(x, -.215, .60, .36, .02, .34, (.70, .68, .62)); p.box(x, -.225, .80, .30, .01, .08, (.05, .05, .05))
    return p


def skip():
    """What the alley is for."""
    p = Prop(); c = (.055, .125, .085); p.part(prism(np.array([(-.75, .15), (.75, .15), (.75, 1.15), (-.75, 1.45)]), "x", -1.1, 1.1), "Matte", c); p.part(prism(np.array([(-.80, 1.45), (.80, 1.15), (.80, 1.22), (-.80, 1.52)]), "x", -1.13, .1), "Matte", (.035, .036, .036)); p.box(0, 0, .75, 2.28, 1.3, .10, np.array(c) * .8)
    for x in (-.9, .9):
        p.part(cyl((x, .5, .09), .09, .07, "x", 6), "Matte", INK); p.part(cyl((x, -.5, .09), .09, .07, "x", 6), "Matte", INK)
    p.box(.6, 0, 1.25, .8, 1.0, .30, (.42, .36, .27)); return p


def crates():
    p = Prop(); w = (.34, .23, .12)
    for x, y, z, a in ((0, 0, 0, 0), (.95, .1, 0, 8), (.05, .05, .5, -6), (.9, 0, .5, 4), (.45, .05, 1.0, 12)):
        for k in range(3):
            p.part(box(0, 0, .09 + k * .16, .85, .60, .12).rot("z", a).move(x, y, z), "Matte", np.array(w) * (.8 + .15 * k))
        p.part(box(0, 0, .24, .78, .53, .44).rot("z", a).move(x, y, z), "Matte", (.05, .035, .02))
    return p


def kegs():
    p = Prop(); s = (.50, .51, .52); q = [(0, 0, 0), (.62, 0, 0), (1.24, 0, 0), (.31, .1, .82), (.93, .1, .82), (.62, .15, 1.64)]
    for x, y, z in q:
        p.part(lathe([(0, 0), (.24, 0), (.26, .06), (.28, .20), (.28, .60), (.26, .74), (.24, .80), (0, .78)], 10, "z", closed=False).move(x, y, z), "Matte", s); p.part(cyl((x, y, z + .40), .286, .10, "z", 10), "Matte", OX)
    return p


def plume():
    """Orange and white, two metres and a half, in the middle of a side street: what the steam under the city breathes through."""
    p = Prop()
    for k in range(5):
        p.part(cyl((0, 0, .25 + k * .5), .34 - .025 * k, .5, "z", 12, r2=.34 - .025 * (k + 1)), "Matte", (.72, .22, .03) if k % 2 == 0 else (.80, .79, .75))
    p.part(cyl((0, 0, .06), .50, .12, "z", 10), "Matte", (.05, .05, .05)); return p


def auto(kind):
    """What stands at the kerb: long, square, and paid for. 0 saloon, 1 estate with timber on it, 2 small and round, 3 pickup, 4 taxi."""
    p = Prop(); L, W, H, belt, G, hood = {0: (5.35, 1.98, 1.38, .92, (-1.55, -.95, .55, 1.10), .90), 1: (5.45, 1.98, 1.44, .93, (-2.45, -2.20, .55, 1.12), .91), 2: (3.95, 1.58, 1.48, .92, (-1.45, -.65, .45, .95), .84), 3: (5.25, 1.96, 1.72, 1.12, (-.55, -.42, .72, 1.20), 1.06), 4: (5.35, 1.98, 1.42, .92, (-1.55, -.95, .55, 1.10), .90)}[kind]
    xs = np.array((-.5, -.492, -.42, -.18, .10, .24, .43, .492, .5)) * L; rear = belt * (.98 if kind != 3 else .72); topz = np.array((belt * .62, rear * .97, rear, belt if kind != 3 else belt * .98, belt, hood * 1.01, hood * .97, hood * .92, belt * .60)); wd = (.90, .97, .99, 1., 1., 1., .99, .97, .90); V = []
    if kind == 2:
        topz = np.array((.42, .62, .80, .92, .92, .86, .72, .56, .42)); wd = (.72, .84, .94, 1., 1., .98, .90, .80, .68)
    for x, t, w in zip(xs, topz, wd):
        h = W / 2 * w; z0 = .24; V += [(x, -h * .93, z0), (x, -h, z0 + (t - z0) * .40), (x, -h * .985, z0 + (t - z0) * .88), (x, -h * .90, t), (x, h * .90, t), (x, h * .985, z0 + (t - z0) * .88), (x, h, z0 + (t - z0) * .40), (x, h * .93, z0)]
    k = 8; T = [t for i in range(len(xs) - 1) for a in range(k) for t in ((i * k + a, i * k + (a + 1) % k, i * k + k + (a + 1) % k), (i * k + a, i * k + k + (a + 1) % k, i * k + k + a))]; T += [(0, a + 1, a) for a in range(1, k - 1)] + [((len(xs) - 1) * k, (len(xs) - 1) * k + a, (len(xs) - 1) * k + a + 1) for a in range(1, k - 1)]
    col = (.66, .44, .03) if kind == 4 else (1, 1, 1); mt = "Matte" if kind == 4 else "Paint"; T = np.array(T)[:, ::-1]; P = np.array(V)[T].reshape(-1, 3); p.raw(mt, P, np.arange(len(P)).reshape(-1, 3), np.tile(col, (len(P), 1)))
    a, b, c, d = G; w = W / 2 * .90; r = w * .84; gl = (.014, .017, .021); B = [(a, belt - .02, w), (b, H, r), (c, H, r), (d, belt - .02, w)]; V = [(x, s * y, z) for x, z, y in B for s in (-1, 1)]
    p.raw("Matte", np.array([V[i] for q in ((0, 2, 4, 0, 4, 6), (1, 5, 3, 1, 7, 5), (0, 1, 3, 0, 3, 2), (4, 5, 7, 4, 7, 6)) for i in q[::-1]]), np.arange(24).reshape(-1, 3)[:, ::-1], np.tile(gl, (24, 1)))
    p.part(bevel(box((b + c) / 2, 0, H + .01, c - b + .10, 2 * r + .06, .07), .02, 1), mt, col)
    for x0, x1 in ((a, b), (d, c), ((b + c) / 2 - .05, (b + c) / 2 - .05)):  # pillars
        for s in (-1, 1):
            p.part(tube([(x0, s * (w + .005), belt - .03), (x1, s * (r + .008), H)], .035, 4), mt, col)
    chrome = (.50, .51, .52)
    for x in (-L * (.30 if kind != 2 else .31), L * .31):
        for s in (-1, 1):
            p.part(cyl((x, s * (W / 2 - .11), .33), .335, .22, "y", 12), "Matte", (.016, .016, .017)); p.part(cyl((x, s * (W / 2 - .10), .33), .19, .225, "y", 8), "Matte", chrome)
            p.part(cyl((x, s * (W / 2 - .02), .36), .40, .045, "y", 12), "Matte", (.02, .02, .02))
    for s in (-1, 1):
        p.box(s * (L / 2 + .02), 0, .36, .14, W * .97, .16, chrome); p.box(L * .497, s * W * .34, .56, .05, .34 if kind != 2 else .22, .15, (.80, .78, .70)); p.box(-L * .499, s * W * .36, .56, .05, .34 if kind != 2 else .16, .14, (.42, .02, .012)); p.box(0, s * (W / 2 + .002), .60, L * .86, .015, .035, chrome)
        if kind == 1:
            p.box(-.4, s * (W / 2 + .004), .44, L * .66, .012, .30, (.28, .15, .065))
    p.box(L * .5, 0, .54, .03, W * .42, .19, (.07, .07, .075))
    if kind == 3:
        p.box(-1.62, 0, .80, 1.95, 1.62, .30, (.05, .05, .052)); p.box(-1.62, 0, 1.0, 1.9, 1.5, .02, (.10, .09, .08))
    if kind == 4:
        p.box(-.2, 0, H + .05, .62, .26, .19, (1, .85, .5), "Emit"); [p.box(-.1, s * (W / 2 + .004), .74, 2.3, .012, .11, INK) for s in (-1, 1)]
    return p


def citybus():
    """Route 1. It goes round the block."""
    p = Prop(); L, W, H = 11.2, 2.5, 3.0; c, g = (.66, .63, .54), (.07, .20, .14); p.part(bevel(box(0, 0, .35 + H / 2, L, W, H), .22, 2), "Matte", c); p.part(bevel(box(0, 0, .35 + .55, L + .02, W + .02, 1.05), .08, 1), "Matte", g)
    for s in (-1, 1):
        for k in range(8):
            x = -L / 2 + 1.0 + k * 1.22; y = s * (W / 2 + .012); P = [(x, y, 1.75), (x + 1.04, y, 1.75), (x + 1.04, y, 2.75), (x, y, 2.75)]; p.quad(P if s < 0 else [P[1], P[0], P[3], P[2]], "Win", c=(k / 8, 5 / 8, 1))
        for x in (-3.4, 3.6):
            p.part(cyl((x, s * (W / 2 - .12), .50), .50, .28, "y", 12), "Matte", (.018, .018, .019)); p.part(cyl((x, s * (W / 2 - .10), .50), .24, .28, "y", 8), "Matte", (.45, .46, .47))
        p.box(L / 2 + .02, s * .85, .85, .05, .26, .20, (1, .9, .7), "Emit"); p.box(-L / 2 - .02, s * .95, 1.0, .05, .16, .26, (.45, .02, .012))
    P = [(L / 2 + .015, -1.05, 1.55), (L / 2 + .015, 1.05, 1.55), (L / 2 + .015, 1.05, 2.7), (L / 2 + .015, -1.05, 2.7)]; p.quad(P, "Win", c=(.5, 5 / 8, 1)); P = [(L / 2 + .02, -.8, 2.82), (L / 2 + .02, .8, 2.82), (L / 2 + .02, .8, 3.12), (L / 2 + .02, -.8, 3.12)]; p.quad(P, "Emit", c=(1, .62, .18)); return p


# ---------------------------------------------------------------- one of each
def founder():
    """Sieur Étienne de Peu-Près, 1673, pointing the way to China. It is the right way. It is still a fair distance."""
    p = Prop(); br = (.115, .165, .135); s = LIM
    for k, (r, h) in enumerate(((5.6, .28), (4.7, .28), (3.8, .28))):
        p.part(cyl((0, 0, .14 + .28 * k), r, .28, "z", 24), "Terra", STO)
    p.box(0, 0, .84, 4.2, 4.2, 1.2, s, "Terra"); p.box(0, 0, 2.04, 3.2, 3.2, 2.6, np.array(s) * 1.05, "Terra"); p.box(0, 0, 4.64, 3.7, 3.7, .45, s, "Terra"); p.part(cyl((0, 0, 10.6), 1.05, 11.2, "z", 16, r2=.86), "Terra", np.array(s) * 1.05); p.box(0, 0, 16.1, 2.5, 2.5, .5, s, "Terra")
    for a in range(4):
        t = a * math.pi / 2; x, y = 3.0 * math.cos(t + .785), 3.0 * math.sin(t + .785); p.part(sphere((x, y, 2.35), .42, 8), "Matte", br); p.part(cyl((x, y, 1.75), .5, .5, "z", 8, r2=.3), "Matte", br)
    z = 16.6; f = -1  # he faces west, which here is -x
    for d in (-.22, .22):
        p.part(tube([(.1 + d * .6, d, z), (.02 + d * .3, d, z + .9), (0, d * .7, z + 1.7)], [.20, .19, .24], 7), "Matte", br)
    p.part(lathe([(0, 0), (.62, .0), (.50, .5), (.40, 1.0), (.46, 1.5), (.30, 1.75), (0, 1.8)], 10, "z", closed=False).move(.02, 0, z + 1.25), "Matte", br); p.part(skin([[(.35, -.7, z + 2.9), (.45, .7, z + 2.9), (.55, .7, z + 2.85), (.45, -.7, z + 2.85)], [(.75, -.95, z + .5), (.85, .95, z + .5), (.95, .95, z + .45), (.85, -.95, z + .45)]]), "Matte", br)
    p.part(sphere((-.04, 0, z + 3.35), .29, 10, sz=1.15), "Matte", br); p.part(cyl((-.04, 0, z + 3.58), .72, .07, "z", 14), "Matte", br); p.part(cyl((-.04, 0, z + 3.76), .32, .32, "z", 10, r2=.27), "Matte", br); p.part(tube([(.1, .2, z + 3.7), (.5, .5, z + 4.1), (.95, .55, z + 3.9)], [.06, .13, .03], 5), "Matte", br)
    p.part(tube([(0, .45, z + 2.75), (-.75, .55, z + 2.95), (-1.65, .50, z + 3.15)], [.17, .13, .09], 7), "Matte", br); p.part(tube([(-1.65, .50, z + 3.15), (-1.95, .49, z + 3.2)], .045, 5), "Matte", br); p.part(tube([(0, -.45, z + 2.75), (-.1, -.85, z + 2.1), (-.45, -.7, z + 1.8)], [.17, .13, .09], 7), "Matte", br)
    p.part(cyl((-.5, -.7, z + 1.75), .09, .9, "x", 8), "Matte", np.array(br) * 1.3); return p


def tender():
    """The bridge keeper's house: limestone, copper roof, a window on every side, and nothing to do since 1968."""
    p = Prop(); c = np.array(LIM) * 1.06; p.part(prism(np.array([(2.0 * math.cos(t), 2.0 * math.sin(t)) for t in np.arange(8) * math.pi / 4 + math.pi / 8]), "z", -7, 3.6), "Terra", STO); a = np.arange(8) * math.pi / 4
    p.part(cyl((0, 0, 3.7), 2.4, .3, "z", 8).rot("z", 22.5), "Terra", c); p.part(prism(np.array([(1.85 * math.cos(t), 1.85 * math.sin(t)) for t in a + math.pi / 8]), "z", 3.8, 7.0), "Terra", c)
    for t in a:
        n = np.array((math.cos(t), math.sin(t), 0)); s = np.array((-n[1], n[0], 0)); o = n * 1.725; q = [o - s * .46 + (0, 0, 4.75), o + s * .46 + (0, 0, 4.75), o + s * .46 + (0, 0, 6.35), o - s * .46 + (0, 0, 6.35)]; p.quad(q, "Win", c=(.4, 5 / 8, 1))
    p.part(cyl((0, 0, 7.12), 2.35, .26, "z", 8).rot("z", 22.5), "Terra", c); p.part(lathe([(2.3, 7.22), (1.5, 8.2), (.5, 8.9), (.12, 9.9), (0, 10.4)], 8, "z", closed=False), "Matte", COP); p.part(sphere((0, 0, 10.4), .16, 6), "Matte", (.55, .40, .10)); return p


def tug():
    """The Almost There, Presque."""
    p = Prop(); L = 19.; X = np.linspace(-L / 2, L / 2, 9); b = np.array((2.3, 2.7, 2.9, 2.95, 2.95, 2.8, 2.3, 1.2, .12)); s = np.array((1.3, 1.25, 1.2, 1.2, 1.3, 1.5, 1.85, 2.3, 2.6)); R = [[(x, -w, h), (x, -w * .82, -.9), (x, w * .82, -.9), (x, w, h)] for x, w, h in zip(X, b, s)]
    p.part(skin(R), "Matte", (.16, .030, .025)); p.part(tube([(x, -w - .05, h) for x, w, h in zip(X, b, s)] + [(x, w + .05, h) for x, w, h in list(zip(X, b, s))[::-1]], .17, 5), "Matte", (.02, .02, .02)); p.box(-.8, 0, 1.2, 10.4, 3.9, 2.2, (.60, .56, .46)); p.box(1.4, 0, 3.4, 4.6, 3.0, 2.3, (.60, .56, .46)); p.box(1.4, 0, 5.7, 5.0, 3.4, .16, OX)
    for y in (-1, 1):
        for x in (-.2, 1.4, 3.0):
            q = [(x - .55, y * 1.52, 4.3), (x + .55, y * 1.52, 4.3), (x + .55, y * 1.52, 5.2), (x - .55, y * 1.52, 5.2)]; p.quad(q if y < 0 else [q[1], q[0], q[3], q[2]], "Win", c=(.5, 5 / 8, 1))
        for x in (-4.6, -2.6, 2.4):
            p.part(cyl((x, y * 1.97, 2.4), .26, .06, "y", 10), "Matte", (.05, .06, .07))
        for k in range(7):
            p.part(lathe([(.22, 0), (.42, 0), (.42, .22), (.22, .22)], 9, "y").move(-6.5 + k * 2.1, y * 3.05, .75), "Matte", (.025, .025, .025))
    q = [(3.72, -1.2, 4.3), (3.72, 1.2, 4.3), (3.72, 1.2, 5.2), (3.72, -1.2, 5.2)]; p.quad(q, "Win", c=(.5, 5 / 8, 1)); p.part(cyl((-3.2, 0, 5.2), .75, 3.8, "z", 12, r2=.68), "Matte", (.045, .045, .05)); p.part(cyl((-3.2, 0, 5.9), .74, .8, "z", 12), "Matte", (.60, .42, .05)); p.part(tube([(1.6, 0, 5.8), (1.6, 0, 9.6)], .06, 5), "Matte", CRM); p.box(1.6, 0, 9.5, .2, .2, .25, (1, .8, .5), "Emit"); return p


def barge():
    p = Prop(); p.box(0, 0, -1, 42, 10.5, 2.4, (.13, .055, .040)); p.box(0, 0, 1.4, 41, 9.6, .10, (.05, .045, .04))
    for x in (-13, 0, 13):
        n = 14; a = np.arange(n) * 2 * math.pi / n; V = [(x, 0, 4.9)] + [(x + 6.6 * math.cos(t) * (1 + .06 * math.sin(3 * t)), 4.5 * math.sin(t), 1.45) for t in a]; T = np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]); P = np.array(V)[T].reshape(-1, 3); p.raw("Matte", P, np.arange(len(P)).reshape(-1, 3), np.tile((.10, .098, .10), (len(P), 1)))
    return p


def laker(lo=False):
    """An ore boat, 180 metres, wheelhouse at the very front, because the lake is long and the harbour is not."""
    p = Prop(); L = 184.; b = 10.6; X = np.array((-.5, -.485, -.44, -.3, .3, .42, .47, .495, .5)) * L; W = np.array((.35, .72, .98, 1, 1, .92, .62, .22, .04)) * b; R = [[(x, -w, 8.2 + 2.2 * max(0, (x / L - .36) / .14)), (x, -w * .97, -1), (x, w * .97, -1), (x, w, 8.2 + 2.2 * max(0, (x / L - .36) / .14))] for x, w in zip(X, W)]
    p.part(skin(R), "Matte", (.20, .045, .032)); p.box(0, 0, 8.2, L * .74, 17, 1.0, (.24, .07, .05))
    for k in range(18):
        p.box(-L * .33 + k * L * .66 / 17, 0, 9.2, 4.6, 13, .5, (.30, .10, .07))
    for x, w, h, c in ((L * .43, 13, 5.4, (.70, .68, .62)), (L * .435, 10, 8.2, (.70, .68, .62)), (L * .44, 7.5, 11.4, (.70, .68, .62)), (-L * .44, 15, 6.4, (.70, .68, .62)), (-L * .445, 11, 9.4, (.70, .68, .62))):
        p.box(x, 0, 8.2, 13 - h * .4, w, h, c)
    q = L * .44 + 4.3; p.box(L * .44, 0, 18.0, 8.6, 7.7, 1.2, (.05, .06, .07)); p.part(cyl((-L * .45, 0, 21), 2.4, 8, "z", 12, r2=2.1), "Matte", (.05, .05, .055)); p.part(cyl((-L * .45, 0, 22.6), 2.42, 2.4, "z", 12), "Matte", (.55, .38, .05)); return p


def furnace():
    """Presque Iron & Steel, across the water, which has not been out since 1911."""
    p = Prop(); c, r = (.075, .070, .068), (.13, .070, .052)
    for x in (0, 62):
        p.part(lathe([(0, 0), (8, 0), (7.4, 14), (9, 20), (7.6, 34), (5.2, 44), (3.4, 52), (0, 52)], 14, "z", closed=False).move(x, 0, 0), "Matte", c); p.part(tube([(x, 0, 50), (x + 5, 0, 60), (x + 16, 0, 40), (x + 18, 0, 22)], 1.7, 7), "Matte", r); p.part(tube([(x - 34, 0, 2), (x - 3, 0, 56)], 1.3, 4), "Matte", r)
        for k in range(3):
            p.part(cyl((x + 24 + k * 8.4, 6, 17), 3.6, 34, "z", 12), "Matte", c); p.part(sphere((x + 24 + k * 8.4, 6, 34), 3.6, 10, sz=.8), "Matte", c)
        for z in (18, 30, 42):
            p.part(cyl((x, 0, z), 9.6, .5, "z", 14), "Matte", r)
    for k in range(6):
        p.part(cyl((-60 + k * 15 + (k % 2) * 4, 30, 38), 2.2, 76, "z", 10, r2=1.7), "Matte", (.16, .10, .08) if k % 2 else c)
    p.box(10, 34, 0, 190, 26, 17, r); p.part(prism(np.array([(21, 17), (47, 17), (34, 24)]), "x", -85, 105), "Matte", c)
    for k in range(17):
        p.box(-80 + k * 11, 20.8, 9, 6, .3, 4, (1, .55, .20), "Emit")
    p.part(tube([(18, 0, 0), (18, 0, 78)], .7, 6), "Matte", c); p.box(18, 0, 78, 1.2, 1.2, 1.4, (1, .42, .10), "Emit"); return p


def stack0():
    """The brewery's chimney, with its name on it in white brick, from the top down."""
    p = Prop(); n = 14; p.part(cyl((0, 0, 1.6), 2.6, 5.2, "z", 8), "Brick", B1); p.part(cyl((0, 0, 24), 2.05, 42, "z", n, r2=1.35), "Brick", B1); p.part(cyl((0, 0, 45.4), 1.75, 1.2, "z", n), "Brick", (.7, .7, .7)); p.part(cyl((0, 0, 43.6), 1.55, .5, "z", n), "Terra", CRM); return p


def stand(n=7, bays=4, bay=5.5):
    """Scaffolding and planks, put up on Friday in a lot where there would otherwise be cars. Faces -y."""
    p = Prop(); w = bays * bay; st = (.40, .42, .43)
    for r in range(n):
        y = .6 + r * .82; z = .75 + r * .42; p.box(0, y, z, w, .34, .06, (.42, .29, .16)); p.box(0, y + .38, z - .38, w, .42, .05, (.36, .25, .14))
    for k in range(bays + 1):
        x = -w / 2 + k * bay
        for r in range(0, n + 1, 2):
            p.box(x, .5 + r * .82, 0, .07, .07, .7 + r * .42, st)
        p.part(tube([(x, .4, .55), (x, .4 + n * .82, .55 + n * .42)], .04, 4), "Matte", st); p.part(tube([(x, .5, 0), (x, .4 + n * .82, .4 + n * .42)], .03, 3), "Matte", st)
    for z in (.9, 1.5):
        p.box(0, .4 + n * .82, .55 + n * .42 + z - .5, w, .06, .06, st)
    p.box(0, .02, .45, w, .05, .85, (.07, .11, .22)); return p


def back0(lo=False):
    """What a street front looks like from behind: soot, a stair, pipes, a door that locks itself, and somebody's kitchen."""
    w, d, fh = 12.0, 15, 3.4; z0 = 4.2; H = z0 + 4 * fh + .4; p = Prop(); F, R, L, B = faces(p, w, d, lo, 31); c = np.array(B1) * .80; X = [(-5.0, -3.9), (-3.0, -1.9), (.9, 2.0), (3.6, 4.7)]
    for k in range(4):
        z = z0 + k * fh; F.storey(-w / 2, w / 2, z, z + fh, X, z + .75, z + 2.55, c, rev=.14, home=.45, head=None, sill=STO)
    F.rect(-w / 2, w / 2, z0 + 4 * fh, H, 0, c); F.storey(-w / 2, w / 2, -7, z0, [(-4.6, -1.8), (.2, 1.4), (3.4, 4.9)], .1, 2.5, c, rev=.25, kind=3, home=0, head=STO, sill=None); F.rect(-4.6, -1.8, .1, 2.5, -.10, (.09, .11, .10), "Matte"); F.rect(.2, 1.4, .1, 2.5, -.10, (.10, .10, .11), "Matte"); F.escape(1.5, [z0 + .55 + k * fh for k in range(4)], 3.2)
    if not lo:
        for x, r, zt in ((-5.6, .07, H), (2.75, .06, H), (5.5, .11, H + 1.6)):
            p.part(tube([(x, -.14, .2), (x, -.14, zt)], r, 6), "Matte", (.10, .095, .09))
        p.part(tube([(-1.3, -.2, 3.3), (-1.3, -.55, 3.7), (-1.3, -.55, H + 1.0)], .24, 8), "Matte", (.33, .34, .35)); p.box(-.6, -.55, 2.75, .30, .45, .16, IRON); p.box(-.6, -.72, 2.70, .22, .22, .06, (1, .72, .36), "Emit")
        for x, z in ((-3.45, z0 + fh + .75), (4.15, z0 + 2 * fh + .75), (-4.45, z0 + 3 * fh + .75)):
            p.box(x, -.22, z + .02, .62, .50, .42, (.44, .43, .40))
        for z in (H - 1.2, z0 + 1.2):
            F.slab(-w / 2, w / 2, z, z + .12, 0, .05, c, "Brick")
    for S in (R, L):
        plain(S, d, 0, H, fh, 0, c=c)
    plain(B, w, 0, H, fh, 3); top(p, w, d, H, .5, lo, c, STO); note("back0", w, d, H); return p


def tree(h, r, seed, lo=False):
    """A honey locust in a square of dirt with an iron grille. It gets the sun from eleven to two."""
    from tracks.props import leafy
    p = leafy(h, r, seed, (.075, .110, .026), 5 if lo else 13, 0 if lo else 1); p.box(0, 0, .0, 1.5, 1.5, .03, (.05, .05, .05)); return p


HOUSES = dict(back0=back0, row0=row0, row1=row1, row2=row2, flat0=flat0, loft0=loft0, loft1=loft1, office0=office0, office1=office1, bank=bank, cinema=cinema, garage=garage, hotel=hotel, diner=diner, brew=brew)


def specs():
    if not SPEC:
        for f in HOUSES.values():
            f(True)
    return SPEC


def props():
    P = {}
    for n, f in HOUSES.items():
        P[n] = f(); P[n + "_lo"] = f(True)
    P.update(wtank=wtank(), wtank_lo=wtank(True), pent=pent(), pent_lo=pent(True), board=board(), lbent=lbent(), lspan=lspan(), lspan_lo=lspan(lo=True), lstop=lstop(), lstop_lo=lstop(True), lcar=lcar(), lampost=lampost(), signal=signal(), hydrant=hydrant(), meter=meter(), chair=chair(), mailbox=mailbox(), bin=bin_(), news=news(), skip=skip(), crates=crates(), kegs=kegs(), plume=plume(),
             auto0=auto(0), auto1=auto(1), auto2=auto(2), auto3=auto(3), auto4=auto(4), citybus=citybus(), founder=founder(), tender=tender(), tug=tug(), barge=barge(), laker=laker(), furnace=furnace(), stack0=stack0(), stand=stand(), tree0=tree(8.6, 3.1, 5), tree0_lo=tree(8.6, 3.1, 5, True), tree1=tree(6.8, 2.5, 9), tree1_lo=tree(6.8, 2.5, 9, True))
    return P
