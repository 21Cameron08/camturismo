"""Fittings of ordinary cars: bumpers, strips, round lamps, handles, wipers, benches. All follow the surface of a Loft."""
from .car import *


def end_path(B, z, xa, front=True, n=45):
    """Runs round one end of the body at height z, from the left flank at x = xa to the right. Returns points and outward normals in plan."""
    sg = 1 if front else -1
    P = []
    for t in np.linspace(math.pi / 2, -math.pi / 2, 361):
        h = B.ray((xa, 0, z), (sg * math.cos(t), math.sin(t), 0))
        if h:
            P.append(h[:2])
    P = np.array(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, s[-1], n)
    P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    N = np.c_[-d[:, 1], d[:, 0]] * sg
    for _ in range(2):
        N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
    return P, N / np.linalg.norm(N, axis=1, keepdims=True)


def band(path, prof, mat, crown=0.0):
    """Sweep a closed section [(outward, height), ...] along end_path. crown pushes the middle out a little."""
    P, N = path; m = np.abs(P[:, 1]).max(); k = crown * (1 - (P[:, 1] / m) ** 2) * (np.abs(N[:, 0]) > .5)
    return skin([[(p[0] + q[0] * (s + c), p[1] + q[1] * (s + c), h) for s, h in prof] for p, q, c in zip(P, N, k)], mat)


def bar_section(z0, z1, out, back=-.03, r=.014, n=3):
    """Rounded blade: out = how far it stands off the body."""
    return rpoly([(back, z0), (out, z0, r), (out, z1, r), (back, z1)], n)


def flank(B, x0, x1, prof, zref, mat, n=24, hero=True):
    """Strip along the left flank; prof = [(outward, height), ...] about the body at height zref."""
    return skin([[(x, B.y_at(x, zref) + s, h) for s, h in prof] for x in np.linspace(x0, x1, n if hero else 5)], mat)


def arch_lip(B, x, z, r, hero=True, t=.008, mat="Trim", out=.0005, a0=.02, fade=0):
    A = np.linspace(a0, math.pi - a0, 40 if hero else 12)
    if fade:  # let the ends sink into the skin
        t = t * np.clip(np.minimum(A - a0, math.pi - a0 - A) / fade, .12, 1)
    return tube([(x + r * math.cos(a), B.y_at(x + r * math.cos(a), max(z + r * math.sin(a), z + .01)) + out, z + r * math.sin(a)) for a in A], t, 6 if hero else 4, mat)


def round_lamp(r, hero=True, ring="Chrome", mat="Head", bulge=.30, rim=.012, deep=.03):
    """Facing +x, glass at the origin."""
    n = 40 if hero else 12
    return join(lathe([(r - .002, -deep), (r + rim, -deep), (r + rim, .006), (r + rim * .5, .014), (r - .002, .008)], n, "x", ring), cyl((-.016, 0, 0), r, .008, "x", n, mat), sphere((-.010, 0, 0), r - .001, 20 if hero else 8, "Lens", bulge, 1, 1))


def wipers(G, z, spans, x_off=.012, rise=.020, mat="Trim", r=.0056):
    out = []
    for a, b in spans:
        out.append(tube([(G.x_at(y, z + rise * k) + x_off, y, z + rise * k) for k, y in enumerate(np.linspace(a, b, 8))], r, 6, mat))
    return out


def handle(B, x, z, w=.13, h=.024, mat="Chrome", cup=True):
    """Pull handle on the left flank, with its thumb recess."""
    y = B.y_at(x, z); out = [bevel(box(x, y + .017, z, w, .014, h, mat), .006, 2)]
    for s in (-1, 1):
        out.append(bevel(box(x + s * w * .42, y + .007, z, .022, .026, h * .9, mat), .004, 1))
    if cup:
        out.append(box(x, y + .001, z, w * .72, .006, h * 1.5, "Trim", 0))
    return join(*out)


def plate(x, z, front=False, w=.52, h=.112, frame="Trim"):
    s = 1 if front else -1
    return join(bevel(box(x, 0, z, .014, w + .024, h + .024, frame), .003, 1), box(x + s * .0085, 0, z, .005, w, h, "Plate"))


def rear_seat(x, z, half, mat="Seat", back=.50, rake=16, heads=(), hero=True, off=()):
    """Bench: x = front of the squab back, z = top of the cushion. off: solids to trim the cushion and the back with, such as wheel housings."""
    b = [bevel(box(x + .02, 0, z - .08, .48, half * 2, .16, mat), .04, 3), bevel(box(x - .235, 0, z + back / 2 - .06, .13, half * 2, back, mat).rot("y", -rake, (x - .22, 0, z - .04)), .04, 3)]
    if off:
        b = [cut(q, *off) for q in b]
    b += [bevel(box(x - .30 - back * .10, y, z + back + .03, .08, .22, .14, mat), .03, 3) for y in heads]
    return join(*b)


def script(L, s, size, y, z, front=False, mat="Chrome", bold=.002, depth=.002, res=2):
    """Lettering on the nose or the tail, readable from outside, bent to follow the surface of L."""
    t = text(s, size, depth, mat, bold=bold, res=res)
    if not len(t.T):
        return None
    t = t.rot("z", 90 if front else -90).move(0, y, z)
    t.V[:, 0] += [L.x_at(b, c, front) for _, b, c in t.V]
    return t


def sober(car):
    """Plain grey calipers."""
    for n in car.nodes:
        if n.startswith("caliper_"):
            for p in car.nodes[n]["parts"]:
                p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return car


def panel_x(B, o, depth, wall="Trim", floor="Trim", front=True, far=1.0):
    """Recess an outline given in (y, z) into the nose or the tail."""
    s = 1 if front else -1
    return B.pocket(prism(o, "x", *sorted((s * far, s * 4))), depth, wall, floor)


def on_x(B, o, d, mat, front=True, far=1.0, minus=None):
    """Lay an outline given in (y, z) on the nose or the tail, d below the skin."""
    s = 1 if front else -1; p = lambda q, e=0: prism(q, "x", *sorted((s * (far - e), s * (4 + e))))
    return B.sheet(d, p(o), minus=[p(minus, .1)] if minus is not None else (), mat=mat)


def rect(y0, y1, z0, z1, r=.01, s=1, seg=3):
    return rpoly([(s * y0, z0, r), (s * y0, z1, r), (s * y1, z1, r), (s * y1, z0, r)], seg)


def tailpipe(x, y, z, r=.025, l=.15, mat="Metal", hero=True, run=.55):
    """Tail pipe that comes from somewhere: the pipe continues forward and up under the floor."""
    from . import parts as pt
    return join(pt.exhaust(x, y, z, r, l, mat, hero), tube(bsp([(x + l * .4, y, z), (x + l * .4 + run * .35, y, z), (x + l * .4 + run * .6, y * .96, z + .02), (x + l * .4 + run, y * .92, z + .05)], 10 if hero else 5), r * .82, 10 if hero else 5, "Metal"))
