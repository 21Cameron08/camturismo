"""Shared car hardware: wheels, tyres, brakes, seats, driver, mirrors, exhausts, lamps."""
import math
import numpy as np
from .core import *


def tyre(R, W, rim_r, hero=True, sidewall="flat", letters=None, tread="road", ink="White", size=.34, bold=0.0, track=1.0, far=False):
    """Tyre centred at origin, axle along y, outer face +y."""
    h = R - rim_r; hw = W / 2
    b = .012 if sidewall == "flat" else .02
    pr = [(rim_r - .006, -hw * .78), (rim_r + .004, -hw * .90), (rim_r + h * .35, -hw - b * .55), (rim_r + h * .62, -hw - b * .4),
          (R - .035, -hw * .97), (R - .012, -hw * .88), (R - .002, -hw * .62), (R, -hw * .3)]
    pr = pr + [(r, -y) for r, y in pr[::-1]]
    body = curve_loop(pr, 8 if hero else 3)
    n = 72 if hero else 22
    if tread == "mud":  # a slimmer carcass carrying two rows of blocks that reach over the shoulder
        body = np.c_[np.minimum(body[:, 0], R - .015), body[:, 1]]
        return join(lathe(body, n, "y", "Rubber"), mud_blocks(R, hw, b, 21 if hero else 12, hero))
    t = lathe(body, n, "y", "Rubber")
    if hero:
        gs = {"road": [-.55, -.18, .18, .55], "slick": []}.get(tread, [-.5, 0, .5])
        for g in gs:
            t = cut(t, lathe([(R - .008, g * hw - .004), (R + .02, g * hw - .004), (R + .02, g * hw + .004), (R - .008, g * hw + .004)], n, "y", "Gap"))
        if letters:
            two = letters.split("|")  # a word above and another below
            for k, word in enumerate(two):
                t = join(t, arc_text(word, (rim_r + h * .5), hw + b * .62 + .001, h * size, 90 + k * 180, ink, 2 if len(two) == 1 else 1, track, bold, 5 if far else 2))
    elif far and letters:  # lettering that has to be read on the light model too
        CFG["low"] = False; t = join(t, arc_text(letters, rim_r + h * .5, hw + b * .62 + .003, h * size, 90, ink, 2, track, bold, 0)); CFG["low"] = True
    return t


def mud_blocks(R, hw, b, n, hero=True, share=.56, skew=.62):
    """Cross-country tread: n blocks a side, half a step apart, leaning into a V."""
    st = 2 * math.pi / n; out = []
    sec = [(R - .022, .006), (R, .008), (R, hw * .80), (R - .012, hw * .97), (R - .052, hw + b * .55), (R - .058, hw * .86)] if hero else [(R - .022, .006), (R, .008), (R, hw * .86), (R - .045, hw + b * .5)]
    k = len(sec); I = np.arange(k); J = (I + 1) % k
    for s in (1, -1):
        for i in range(n):
            a = i * st + (st / 2 if s < 0 else 0); V = []
            for e in (0, 1):
                for r, y in sec:
                    q = a + st * (share * e - skew * (min(y, hw) / hw)); V.append((r * math.cos(q), s * y, r * math.sin(q)))
            T = [(p, q, q + k) for p, q in zip(I, J)] + [(p, q + k, p + k) for p, q in zip(I, J)] + [(0, j + 1, j) for j in range(1, k - 1)] + [(k, k + j, k + j + 1) for j in range(1, k - 1)]
            m = Part(np.array(V), np.array(T), "Rubber", ang=20); a_, b_, c_ = (m.V[m.T[:, q]] - m.V.mean(0) for q in range(3))
            if np.sum(np.cross(a_, b_) * c_) < 0:
                m.T = m.T[:, ::-1]
            out.append(m)
    return join(*out)


def curve_loop(pts, sub):
    """Open control list -> smooth dense list (keeps ends)."""
    if sub <= 3:
        return bsp(pts, 9)
    return bsp(pts, 34)


def arc_text(s, r, y, size, start=90, mat="White", repeat=2, track=1.0, bold=0.0, res=2):
    out = []
    for k in range(repeat):
        w = size * .72 * track
        tot = len(s) * w / r
        for i, ch in enumerate(s):
            if ch == " ":
                continue
            a = start + k * 360 / repeat - math.degrees(tot / 2 - (i + .5) * w / r)
            t = text(ch, size, .0008 if res else 0, mat, bold=bold, res=res)  # faces -y
            t = t.scale(-1, -1, 1).move(0, y, r).rot("y", -(a - 90))
            t.ang = 0
            out.append(t)
    return join(*out)


def face_profile(rim_r, W, dish, center, th=.024, lip=.02, k=22):
    """Outer rim face profile y(r): dish>0 = concave towards hub."""
    r = np.linspace(.0, rim_r - lip * .5, k)
    s = r / rim_r
    y = W / 2 - .012 - dish * (1 - smooth(.25, 1.0, s)) - center * (1 - smooth(0, .3, s))
    return r, y


def rim(rim_r, W, style="five", n=5, dish=.03, hero=True, mat="Rim", barrel="Rim2", hub="Metal", center=-.012, lip=.018, th=.03, bolts=5, spoke_w=1.0, cap=None):
    """Alloy wheel; outer face at +y."""
    N = 72 if hero else 20
    hw = W / 2
    # barrel + lip
    out = [(rim_r - .004, -hw * .86), (rim_r + .008, -hw * .86), (rim_r + .008, -hw * .8), (rim_r - .012, -hw * .7), (rim_r - .012, hw * .7), (rim_r + .008, hw * .82),
           (rim_r + .010, hw * .93), (rim_r - .002, hw * .95), (rim_r - lip, hw * .86), (rim_r - lip - .004, hw * .5), (rim_r - .028, 0), (rim_r - .024, -hw * .8)]
    b = lathe(out, N, "y", barrel)
    # outer lip gets the face colour
    c = b.V[b.T].mean(1); b.M[(c[:, 1] > hw * .45)] = MI[mat]
    if style == "wire":
        return join(b, wire_centre(rim_r, W, n, hero, mat))
    r, y = face_profile(rim_r - lip * .3, W * .93, dish, center, k=22 if hero else 5)
    prof = np.r_[np.c_[r, y], np.c_[r, y - th][::-1]]
    f = lathe(prof, N, "y", mat)
    holes = []
    ri, ro = rim_r * .34, rim_r - lip - .006

    def wedge(a0, a1, r0, r1, rad=.012, skew=0):
        p = []
        k = 7
        for a in np.linspace(a0, a1, k):
            p.append((r1 * math.cos(a + skew), r1 * math.sin(a + skew)))
        for a in np.linspace(a1, a0, 3):
            p.append((r0 * math.cos(a), r0 * math.sin(a)))
        q = [(*v, rad if i in (0, k - 1, k, k + 2) else 0) for i, v in enumerate(p)]
        return prism(rpoly(q, 5 if hero else 2), "y", -1, 1, mat)
    st = 2 * math.pi / n
    if style in ("five", "star"):
        hwid = .5 * st - spoke_w * .16
        for i in range(n):
            a = i * st + st / 2 + math.pi / 2
            holes.append(wedge(a - hwid * .55, a + hwid * .55, ri, ri + .001, .001) if False else wedge(a - hwid, a + hwid, ri, ro, .014))
    elif style == "twin":  # split spokes
        for i in range(n):
            a = i * st + math.pi / 2
            holes.append(wedge(a + st * .5 - st * .30, a + st * .5 + st * .30, ri, ro, .012))
            holes.append(wedge(a - st * .085, a + st * .085, ri * 1.35, ro, .006))
    elif style == "slot":  # 70s mag / steelie
        for i in range(n):
            a = i * st + math.pi / 2; rc = rim_r * .68
            o = spline_poly([(rc + dx * rim_r * .20, dy * rim_r * .16 * spoke_w) for dx, dy in [(-1, -.55), (-1, .55), (.1, 1.0), (1, .8), (1, -.8), (.1, -1.0)]], 20 if hero else 8)
            R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            holes.append(prism(o @ R.T, "y", -1, 1, mat))
    elif style == "round":
        for i in range(n):
            a = i * st + math.pi / 2; rc = rim_r * .70
            holes.append(prism(circle(rc * math.cos(a), rc * math.sin(a), rim_r * .10 * spoke_w, 16 if hero else 8), "y", -1, 1, mat))
    elif style == "mesh":  # crossed spokes -> triangles
        rm = rim_r * .66
        for i in range(n):
            a = i * st + math.pi / 2
            holes.append(poly_hole([(ri, a), (rm, a - st * .32), (rm, a + st * .32)], .5, hero, mat))
            a2 = a + st / 2
            holes.append(poly_hole([(rim_r * .62, a2 - 0.0), (ro, a2 - st * .30), (ro, a2 + st * .30)], .5, hero, mat))
            holes.append(poly_hole([(ri * 1.55, a2), (rm * .98, a2 - st * .12), (ro * .9, a2 - st * .0), (rm * .98, a2 + st * .12)], .25, hero, mat) if False else None)
    elif style == "turbo":  # turbofan cover
        for i in range(n):
            a = i * st + math.pi / 2
            holes.append(poly_hole([(rim_r * .42, a), (ro, a - st * .06), (ro, a + st * .24), (rim_r * .44, a + st * .16)], .35, hero, mat))
    elif style == "disc":
        pass
    holes = [h for h in holes if h is not None]
    for h in holes:
        f = cut(f, h)
    if hero:
        f = bevel(f, .0025, 1, 50)
    out = [b, f]
    yc = y[0]
    out.append(cyl((0, yc + .004, 0), rim_r * .16, .02, "y", 24 if hero else 12, cap or hub))
    if hero and bolts:
        for i in range(bolts):
            a = 2 * math.pi * i / bolts + math.pi / 2; rr = rim_r * .245
            yb = np.interp(rr, r, y)
            out.append(cyl((rr * math.cos(a), yb + .003, rr * math.sin(a)), .0095, .016, "y", 6, "Chrome"))
    if bolts == 0 and hero:  # centre lock
        out.append(cyl((0, yc + .022, 0), rim_r * .12, .03, "y", 6, "Accent"))
    return join(*out)


def wire_centre(rim_r, W, n, hero, mat):
    """Splined hub, crossed spokes in two layers and a two-eared knock-off spinner."""
    hw = W / 2; k = 20 if hero else 8
    out = [lathe([(0, -hw * .5), (.034, -hw * .5), (.036, hw * .30), (.044, hw * .42), (.044, hw * .52), (.030, hw * .58), (0, hw * .58)], k, "y", mat)]
    n = n if hero else 18
    for i in range(n):  # outer layer leaves the hub nose for the rim centre, inner layer the hub tail for the rim shoulder
        a = 2 * math.pi * i / n; s = 1 if i % 2 else -1; q = i % 4 < 2
        ah = a + s * (.62 if hero else .25); y0, y1 = (hw * .46, hw * .02) if q else (-hw * .30, hw * .46)
        r1 = rim_r - .014
        out.append(tube([(.040 * math.cos(ah), y0, .040 * math.sin(ah)), (r1 * math.cos(a), y1, r1 * math.sin(a))], .0021 if hero else .0042, 5 if hero else 3, mat))
    out.append(lathe([(0, hw * .56), (.030, hw * .56), (.034, hw * .70), (.024, hw * .92), (0, hw * .96)], k, "y", "Chrome"))
    ear = prism(rpoly([(-.066, -.012, .008), (-.058, .014, .012), (-.018, .012, .01), (.018, .012, .01), (.058, .014, .012), (.066, -.012, .008), (.018, -.016, .01), (-.018, -.016, .01)], 4), "y", hw * .72, hw * .90, "Chrome")
    out.append(bevel(ear, .003, 1).rot("y", 28))
    return join(*out)


def poly_hole(pts, rad, hero, mat):
    p = [np.array([r * math.cos(a), r * math.sin(a)]) for r, a in pts]
    m = min(np.linalg.norm(p[i] - p[i - 1]) for i in range(len(p)))
    return prism(rpoly([(*q, m * rad * .35) for q in p], 4 if hero else 2), "y", -1, 1, mat)


def brake(rim_r, hero=True, r=None, front=True):
    """(disc spins, caliper stays) both centred on the axle, outer side +y."""
    r = r or rim_r * .80; n = 48 if hero else 20
    d = lathe([(r * .45, -.013), (r, -.013), (r, .013), (r * .45, .013)], n, "y", "Disc")
    if hero:
        for i in range(24):
            a = 2 * math.pi * i / 24; q = r * (.66 + .09 * (i % 3))
            d = cut(d, cyl((q * math.cos(a), 0, q * math.sin(a)), .006, .1, "y", 6, "Gap"))
    d = join(d, cyl((0, .006, 0), r * .46, .035, "y", 24 if hero else 10, "Metal"))
    a0, a1 = (150, 215) if front else (155, 205)
    arc_o = circle(0, 0, r * 1.05, 14, a0, a1); arc_i = circle(0, 0, r * .60, 10, a0 + 3, a1 - 3)[::-1]
    c = prism(np.vstack([arc_o, arc_i]), "y", -.045, .045, "Caliper")
    c = cut(c, lathe([(0, -.016), (r * 1.01, -.016), (r * 1.01, .016), (0, .016)], 32, "y", "Caliper"))
    if hero:
        c = bevel(c, .006, 2, 50)
    return d, c


def wheel(R, W, rim_r, rim_kw, tyre_kw=None, hero=True, front=True, disc_r=None):
    """Returns (spinning part, fixed caliper part)."""
    t = tyre(R, W, rim_r, hero, **(tyre_kw or {}))
    w = rim(rim_r, W, hero=hero, **rim_kw)
    d, c = brake(rim_r, hero, disc_r, front)
    off = -W * .08
    return join(t, w, d.move(0, off, 0)), c.move(0, off, 0)


def seat(x, y, z, mat="Seat", scale=1.0, bucket=True, hero=True, head=True):
    """Seat facing +x."""
    s = []
    k = scale
    side = rpoly([(-.30, .10, .05), (-.42, .66, .05), (-.34, .70, .04), (-.20, .20, .10), (.28, .24, .06), (.30, .12, .04), (-.12, .05, .06)], 4)
    s.append(prism(side * k, "y", -.21 * k, .21 * k, mat))
    bol = rpoly([(-.29, .12, .05), (-.40, .54, .05), (-.24, .54, .05), (-.10, .32, .10), (.26, .31, .05), (.28, .14, .04), (-.12, .07, .06)], 4)
    for q in (-1, 1):
        s.append(prism(bol * k, "y", (q * .235 - .035) * k, (q * .235 + .035) * k, mat))
    if head:
        s.append(box(-.385 * k, 0, .74 * k, .08 * k, .22 * k, .16 * k, mat, 0))
    p = join(*[bevel(q, .022 * k, 3 if hero else 1, 30) for q in s])
    return p.move(x, y, z)


def driver(x, y, z, hero=True):
    """Seated driver with helmet, hip point at x,y,z, facing +x."""
    n = 20 if hero else 10
    P = []
    P.append(skin([ring3((-.02 - .20 * t - .06 * t * t, 0, .02 + .40 * t), .10 + .035 * math.sin(t * 3), .155 + .05 * math.sin(t * 2.6), n) for t in np.linspace(0, 1, 7)], "Suit"))
    hc = np.array([-.25, 0, .575])
    h = sphere((0, 0, 0), .132, n, "Helmet", 1.08, .92, 1.0)
    vis = inter(h.copy(), prism(rpoly([(.03, -.035, .02), (.03, .06, .02), (.23, .075, .01), (.23, -.045, .01)], 3), "y", -1, 1, "Gloss"))
    h.V = h.V + hc
    P.append(h)
    vis.V = vis.V * 1.02 + hc
    P.append(vis.mat("Gloss"))
    for s in (-1, 1):
        P.append(tube(bsp([(-.24, s * .18, .38), (-.10, s * .27, .24), (.08, s * .25, .22), (.26, s * .15, .33)], 9), bsp([(0, .062), (1, .05), (2, .04), (3, .034)], 9)[:, 1], n // 2, "Suit"))
        P.append(sphere((.27, s * .15, .34), .045, 8, "Trim"))
        P.append(tube(bsp([(0, s * .09, .03), (.25, s * .12, .16), (.42, s * .12, .16), (.75, s * .10, -.10)], 9), bsp([(0, .085), (1, .075), (2, .06), (3, .045)], 9)[:, 1], n // 2, "Suit"))
    return join(*P).move(x, y, z)


def ring3(c, rx, ry, n):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[c[0] + rx * np.cos(a), c[1] + ry * np.sin(a), np.full(n, c[2])]


def steering(x, y, z, r=.17, tilt=22, hero=True, mat="Interior", spokes=3):
    a = np.linspace(0, 2 * np.pi, 28 if hero else 12, endpoint=False)
    p = [tube(np.c_[np.zeros(len(a)), r * np.cos(a), r * np.sin(a)], .014, 8 if hero else 5, mat, True)]
    for k in range(spokes):
        t = -math.pi / 2 + 2 * math.pi * k / spokes if spokes == 3 else math.pi * k
        p.append(tube([(0, 0, 0), (0, r * math.cos(t) * .5, r * math.sin(t) * .5), (0, r * math.cos(t), r * math.sin(t))], .010, 6, "Metal"))
    p.append(cyl((-.005, 0, 0), .035, .03, "x", 16, mat))
    p.append(tube([(0, 0, 0), (.15, 0, 0), (.35, 0, 0)], .02, 8, "Trim"))
    return join(*p).rot("y", tilt).move(x, y, z)


def exhaust(x, y, z, r=.035, l=.14, mat="Chrome", hero=True):
    n = 28 if hero else 12
    return lathe([(r * .86, -l / 2), (r, -l / 2), (r, l / 2), (r * .86, l / 2)], n, "x", mat).move(x, y, z).__class__.__call__ if False else join(
        lathe([(r * .86, -l / 2), (r * .97, -l / 2 - .003), (r, -l / 2 + .006), (r, l / 2), (r * .86, l / 2)], n, "x", mat),
        cyl((l / 2 - .02, 0, 0), r * .9, .01, "x", n, "Gap")).move(x, y, z)


def mirror_stalk(x, y, z, sx=.10, sy=.17, sz=.105, stalk=None, mat="Paint", hero=True, r=.03):
    """Left door mirror, glass faces rearwards."""
    b = bevel(box(0, 0, 0, sx, sy, sz, mat), r, 4 if hero else 1, 30)
    k = b.V[:, 0] > 0
    b.V[k, 1] *= .88; b.V[k, 2] *= .82
    g = box(-sx / 2 - .001, 0, 0, .004, sy * .82, sz * .74, "Chrome", 0)
    out = [b.move(x, y, z), g.move(x, y, z)]
    if stalk:
        out.append(tube([(x, y - sy * .3, z - sz * .3), ((x + stalk[0]) / 2, (y + stalk[1]) / 2, (z - sz * .3 + stalk[2]) / 2), stalk], .013, 8, "Trim"))
    return join(*out)


def airfoil(chord, thick, n=14, camber=.06):
    """Closed airfoil outline (x fwd 0..-chord, z), inverted for downforce."""
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    t = 5 * thick * (.2969 * np.sqrt(s) - .126 * s - .3516 * s ** 2 + .2843 * s ** 3 - .1015 * s ** 4)
    c = -camber * 4 * s * (1 - s)
    up = np.c_[-s, c + t]; lo = np.c_[-s, c - t]
    return np.vstack([up, lo[::-1][1:-1]]) * chord


def wing(x, z, half, chord=.28, thick=.12, aoa=8, mat="Carbon", plate=None, sweep=0.0, hero=True, camber=.07, plate_mat=None):
    """Rear wing centred at y=0, leading edge at x."""
    o = airfoil(chord, thick, 16 if hero else 7, camber)
    a = math.radians(aoa); o = o @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    rings = []
    for t in np.linspace(-1, 1, 9 if hero else 3):
        rings.append(np.c_[x + o[:, 0] - sweep * t * t, np.full(len(o), t * half), z + o[:, 1]])
    p = [skin(rings, mat)]
    if plate is not None:
        for s in (-1, 1):
            q = prism(rpoly([(a_, b_, .02) for a_, b_ in plate], 3), "y", s * half - .006, s * half + .006, plate_mat or mat)
            p.append(q.move(x - sweep, 0, z))
    return join(*p)
