"""Hemvik Nästan '96: a sports car that comes flat in nine parcels. Birch plywood, 214 screws, of which it needs 213."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.22
FX, RX = 1.18, -1.04
R, W, RR = .282, .158, .168
TY = .672  # half track
HW = .520  # half the width of the carcass
SX, SZ = .420, .750  # where the bonnet meets the scuttle
NX, NZ, NW = 1.420, .578, .305  # and where it ends
ANG = math.degrees(math.atan2(HW - NW, NX - SX))
FL = math.hypot(HW - NW, NX - SX)
RAIL = (-.735, 1.150)
HANG = (RAIL[0], -.245, RAIL[1])
KEY = (.262, .030, .588)
META = dict(id="nastan", len=3.18, w=1.58, h=1.19, mid=.03, wb=WB,
            axles=[dict(x=FX, y=TY, r=R, w=W, kit="F", steer=True), dict(x=RX, y=TY, r=R, w=W, kit="R")],
            exhaust=[[-.62, -.650, .262]], head=[[1.36, .455, .700]], tail=[[-1.42, .645, .470]], eye=[-.40, .250, .945], rhd=False, popup=False, hood=[.36, 1.09], fine=True,
            spins=[dict(node="spin_hanger", pivot=list(HANG), axis="y", kind="hang", k=.21, side=1), dict(node="spin_tag", pivot=list(KEY), axis="y", kind="hang", k=.09, side=-1)])


# ---------------------------------------------------------------- joinery
def layers(p, axis, lo, hi, n=5, light="Wood", dark="Cone"):
    """Everything sawn or drilled shows what the board is made of."""
    a = "xyz".index(axis); s = np.abs(p.fnormals()[:, a]) < .35
    if CFG_LOW():
        p.M[s] = MI[light]; return p
    V, T, M = [], [], []
    for t in p.T[s]:
        P = p.V[t]; h = (P[:, a] - lo) / (hi - lo) * n
        for k in range(n):
            q = [(v, w) for v, w in zip(P, h)]
            for sg, e in ((1, k), (-1, k + 1)):
                o = []
                for i in range(len(q)):
                    (v0, w0), (v1, w1) = q[i - 1], q[i]; i0, i1 = sg * (w0 - e) >= -1e-9, sg * (w1 - e) >= -1e-9
                    if i0 != i1:
                        f = (e - w0) / (w1 - w0); o.append((v0 + (v1 - v0) * f, e))
                    if i1:
                        o.append((v1, w1))
                q = o
                if len(q) < 3:
                    break
            if len(q) < 3:
                continue
            b = sum(len(x) for x in V); V.append(np.array([v for v, _ in q]))
            for i in range(1, len(q) - 1):
                T.append((b, b + i, b + i + 1)); M.append(MI[dark if k % 2 else light])
    keep = p.keep(~s)
    out = Part(np.vstack([keep.V] + V), np.vstack([keep.T, np.array(T) + len(keep.V)]), np.r_[keep.M, M], ang=20)
    return out


def CFG_LOW():
    from kit.core import CFG
    return CFG["low"]


def board(o, axis, lo, hi, top="Paint", under="Wood", holes=(), n=5):
    """A sheet of birch ply: outline, two faces, and edges one can count."""
    p = prism(np.asarray(o, float), axis, lo, hi, top)
    for h in holes:
        p = cut(p, h)
    a = "xyz".index(axis); f = p.fnormals()[:, a]
    p.M[f > .5] = MI[top]; p.M[f < -.5] = MI[under]; p.ang = 20
    return layers(p, axis, lo, hi, n)


def bent(P, half, th=.014, top="Paint", under="Wood", n=5, yc=0.0):
    """Ply bent round a former. P: the inner face in x-z, walked so that the outer face lies to its left; half: half width at every station."""
    P = np.asarray(P, float); k = len(P); half = np.broadcast_to(np.asarray(half, float), (k,))
    if CFG_LOW():
        n = 1
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.c_[-t[:, 1], t[:, 0]]
    rows = []
    for i in range(k):
        ring = [(half[i], q / n * th) for q in range(n + 1)] + [(-half[i], q / n * th) for q in range(n, -1, -1)]
        rows.append([(P[i, 0] + N[i, 0] * d, yc + y, P[i, 1] + N[i, 1] * d) for y, d in ring])
    m = 2 * (n + 1); V = np.array(rows).reshape(-1, 3); T, M = [], []
    lay = lambda q: MI["Cone" if q % 2 else "Wood"]
    for i in range(k - 1):
        for j in range(m):
            j2 = (j + 1) % m; a, b, c, d = i * m + j, i * m + j2, (i + 1) * m + j2, (i + 1) * m + j
            mt = lay(j) if j < n else MI[top] if j == n else lay(2 * n - j) if j < m - 1 else MI[under]
            T += [(a, b, c), (a, c, d)]; M += [mt, mt]
    for i, fl in ((0, 1), (k - 1, 0)):
        for q in range(n):
            a, b, c, d = i * m + q, i * m + q + 1, i * m + m - 2 - q, i * m + m - 1 - q
            f = [(a, c, b), (a, d, c)] if fl else [(a, b, c), (a, c, d)]
            T += f; M += [lay(q)] * 2
    p = Part(V, np.array(T), np.array(M), ang=30)
    v = p.V[p.T]
    if np.sum(np.cross(v[:, 0], v[:, 1]) * v[:, 2]) < 0:
        p.T = p.T[:, ::-1]
    return p


def rounded(P, half, r, both_ends=True):
    """Half widths that take the corners off the ends of a bent sheet."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; half = np.broadcast_to(np.asarray(half, float), (len(P),)).copy()
    d = np.minimum(s, L - s) if both_ends else L - s
    m = d < r; half[m] += np.sqrt(np.maximum(r * r - (r - d[m]) ** 2, 0)) - r
    return half


def walk(cv, n, r=0.0):
    """A smooth path through a control list; more stations where the corners get cut."""
    P = bsp(cv, 900); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]
    q = np.linspace(0, L, n)
    if r:
        e = r * (1 - np.cos(np.linspace(0, np.pi / 2, 7))); q = np.unique(np.r_[e, np.linspace(r, L - r, n), L - e])
    return np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]


def face(p, d):
    """Turn a fitting made to look up (+z) so that it looks along d."""
    return {"z+": lambda: p, "x+": lambda: p.rot("y", 90), "x-": lambda: p.rot("y", -90), "y+": lambda: p.rot("x", -90), "y-": lambda: p.rot("x", 90)}[d]()


def screw(hero, r=.0085):
    if not hero:
        return join()
    return join(lathe([(0, -.002), (r, -.002), (r, .0014), (r * .72, .0032), (0, .0032)], 14, "z", "Metal"), cyl((0, 0, .0030), r * .50, .0012, "z", 6, "Gap"))


def camlock(hero, r=.0125, a=25):
    if not hero:
        return join()
    return join(lathe([(0, -.002), (r, -.002), (r, .0006), (r * .9, .0012), (0, .0012)], 20, "z", "Metal"), box(0, 0, .0012, r * 1.3, r * .24, .0012, "Gap", 0).rot("z", a), box(0, 0, .0012, r * .24, r * 1.3, .0012, "Gap", 0).rot("z", a))


def pin(hero, r=.0042):
    return cyl((0, 0, 0), r, .0012, "z", 8, "Gap") if hero else join()


def knob(hero, r=.018, mat="Wood"):
    return lathe([(0, -.002), (r * .62, -.002), (r * .50, r * .35), (r * .46, r * .70), (r * .80, r * 1.10), (r, r * 1.55), (r * .92, r * 1.95), (r * .55, r * 2.18), (0, r * 2.24)], 26 if hero else 8, "z", mat)


def bracket(hero, a=.11, b=.11, w=.026, t=.0032):
    """A shelf bracket: up the wall and out under the shelf. Corner at the origin, arms along +x and +z."""
    o = [(0, 0), (a, 0), (a, t), (t * 2.2, t), (t, t * 2.2), (t, b), (0, b)]
    return join(prism(np.array(o), "y", -w / 2, w / 2, "Metal"), prism(np.array([(t, t), (a * .55, t), (t, b * .55)]), "y", -t / 2, t / 2, "Metal"))


def hanger(hero):
    """A coat hanger, beech, hook over the rail. Origin: the middle of the rail."""
    n = 22 if hero else 7; k = 10 if hero else 5
    P = []
    for t in np.linspace(-1, 1, n):
        q = abs(t); y = t * .205; z = -.092 - .058 * q ** 1.45; a = np.linspace(0, 2 * np.pi, k, endpoint=False); h = .0135 * (1 - .38 * q ** 3); w = .0065 + .0065 * q ** 2; x = -.022 * q ** 2
        P.append(np.c_[x + w * np.cos(a), np.full(k, y), z + h * np.sin(a)])
    hook = [(.004, 0, -.085), (.0, 0, -.052), (-.006, 0, -.036), (-.021, 0, -.016), (-.023, 0, .006), (-.010, 0, .023), (.010, 0, .022), (.022, 0, .007), (.022, 0, -.008)]
    return join(skin(P, "Wood"), tube(bsp(hook, 26 if hero else 9), .0028, 7 if hero else 4, "Chrome"), cyl((.003, 0, -.082), .0065, .006, "z", 12 if hero else 5, "Chrome"))


def lamp(hero):
    """A reading lamp: enamel shade, sprung arm. Origin: the middle of the glass, looking forward."""
    n = 44 if hero else 12
    shade = lathe([(.090, .004), (.094, .002), (.094, -.006), (.080, -.060), (.056, -.108), (.040, -.128), (.036, -.160), (.030, -.168), (0, -.170), (0, -.150), (.028, -.128), (.050, -.100), (.074, -.050), (.088, -.006)], n, "x", "Cream")
    out = [shade, cyl((-.016, 0, 0), .086, .008, "x", n, "Head"), sphere((-.014, 0, 0), .086, 20 if hero else 7, "Lens", .24, 1, 1), lathe([(.0845, -.004), (.0935, -.004), (.0935, .006), (.0845, .006)], n, "x", "Chrome")]
    if hero:
        for a in range(8):
            q = math.radians(a * 45); out.append(box(-.146, .0365 * math.cos(q), .0365 * math.sin(q), .020, .005, .005, "Gap", 0))
    return join(*out)


def cushion(P, half, th, hero, y, ch=.062):
    """A padded roll, sewn across every few centimetres."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.c_[-t[:, 1], t[:, 0]]
    k = 18 if hero else 6; rows = []
    for i in range(len(P)):
        e = min(s[i], s[-1] - s[i]); g = abs(math.sin(math.pi * s[i] / ch)) ** .5 if hero else .8; h = th * (.62 + .38 * g) * min(1, .25 + e / .03); w = half * (1 - .03 * (1 - g)) - .012 * (1 - min(1, e / .02)); r = []
        for a in np.linspace(0, 2 * np.pi, k, endpoint=False):
            c_, s_ = math.cos(a), math.sin(a); yy = w * np.sign(c_) * abs(c_) ** .35; d = h / 2 + h / 2 * np.sign(s_) * abs(s_) ** .6; r.append((P[i, 0] + N[i, 0] * d, y + yy, P[i, 1] + N[i, 1] * d))
        rows.append(r)
    return skin(rows, "Seat")


def dial(x, y, z, r, hero, a=35):
    n = 32 if hero else 8
    p = [lathe([(r * .92, 0), (r * 1.05, 0), (r * 1.05, .010), (r * .97, .013), (r * .92, .008)], n, "x", "Rim2"), cyl((.003, 0, 0), r * .95, .006, "x", n, "White")]
    if hero:
        for k in range(7):
            p.append(box(.0070, 0, r * .74, .0012, .0028, r * .20, "Gap", 0).rot("x", -120 + k * 40))
        p += [box(.0082, 0, r * .30, .0012, .0034, r * .82, "Accent", 0).rot("x", a), cyl((.008, 0, 0), r * .09, .003, "x", 10, "Gap")]
    return join(*p).rot("z", 180).move(x, y, z)


def wheel_(hero):
    """Steering wheel: one long strip, bent until the ends met."""
    a = np.linspace(0, 2 * np.pi, 72 if hero else 12, endpoint=False); p = [tube(np.c_[np.zeros(len(a)), .150 * np.cos(a), .150 * np.sin(a)], .0128, 12 if hero else 5, "Wood", True)]
    for q in (90, 210, 330):
        o = prism(rpoly([(-.016, .02), (.016, .02), (.011, .148), (-.011, .148)], 2), "x", -.0018, .0018, "Metal")
        if hero:
            for z in (.058, .084, .108):
                o = cut(o, cyl((0, 0, z), .0068, .02, "x", 14, "Metal"))
        p.append(o.rot("x", q + 90))
    return join(*p, face(knob(hero, .026), "x-").move(-.002, 0, 0), cyl((.004, 0, 0), .034, .010, "x", 24 if hero else 7, "Metal"), tube([(0, 0, 0), (.24, 0, 0)], .013, 8 if hero else 4, "Rim2"))


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.055, .165, .325), 0, .42, .5, {}), "Paint2": ((.80, .64, .42), 0, .5, .2, {}), "Wood": ((.74, .56, .345), 0, .52, .25, {}), "Cone": ((.36, .215, .105), 0, .62, 0, {}), "Rim": ((.80, .79, .75), 0, .36, .5, {}), "Rim2": ((.10, .10, .11), 0, .4, 0, {}), "Seat": ((.74, .69, .58), 0, .92, 0, {}), "Accent": (.66, .055, .030), "Cream": ((.86, .84, .78), 0, .22, .9, {}), "Curtain": ((.60, .055, .035), 0, .9, 0, {})}
    n = 40 if hero else 12
    th = .018
    A = c.add
    fl_ = lambda p: p.rot("z", -ANG).move(SX, HW, 0)  # a thing on the left front board, its outer face being y = 0
    # ---- the carcass: two long sides that hold the cockpit
    so = rpoly([(SX, .165), (SX, SZ), (.292, SZ, .030), (.150, .606, .095), (-.500, .588, .100), (-.655, .712, .085), (-1.440, .700, .012), (-1.440, .260, .075), (-1.290, .165, .10)], 9)
    dr = rpoly([(.105, .205, .030), (.105, .80), (-.455, .80), (-.455, .205, .030)], 5)
    s_ = board(so, "y", HW - th, HW, holes=[ring_prism(dr, .0060, "y", HW - .010, HW + .02, "Gap")] if hero else [])
    if hero:  # the shadow in the door gap
        A(*[q for q in (lambda g: (g, g.flipy()))(inter(ring_prism(dr, .0056, "y", HW - .0125, HW - .0085, "Gap"), prism(so, "y", HW - .02, HW - .0084, "Gap")))])
    c.add2(s_)
    fo = rpoly([(0, .165), (0, SZ), (FL, NZ), (FL, .262, .03), (FL - .10, .195, .06), (FL - .26, .165, .05)], 6)
    slots = []
    for x in (.215, .335, .455):
        slots.append(prism(circle(x, .560 - (x - .215) * .13, .040, 30 if hero else 9), "y", -.05, .02, "Cone"))
    for z, h in ((.205, .026), (.400, .024)):  # where the wishbones come out
        slots.append(prism(rpoly([(FL - .425, z - h, h * .9), (FL - .035 if z > .3 else FL - .12, z - h, h * .9), (FL - .035 if z > .3 else FL - .12, z + h, h * .9), (FL - .425, z + h, h * .9)], 4), "y", -.05, .02, "Cone"))
    f_ = board(fo, "y", -th, 0, holes=slots); c.add2(fl_(f_))
    # the dark inside
    A(hull([(SX - .02, s * (HW - .024), z) for s in (1, -1) for z in (.19, SZ - .02)] + [(NX - .03, s * (NW - .028), z) for s in (1, -1) for z in (.21, NZ - .02)], "Liner"), box(-1.045, 0, .458, .760, 2 * HW - .04, .42, "Liner", 0))
    # ---- bonnet and tail: one sheet each, steamed and bent over the end
    bp = walk([(NX + .062, .470), (NX + .062, .500), (NX + .060, .535), (NX + .044, .570), (NX + .008, .584), (NX - .10, NZ + .018), (1.0, .652), (.70, .703), (SX + .005, SZ + .001)], 44 if hero else 9)[::-1]
    hw = np.interp(bp[:, 0], [SX, NX, 2], [HW + .010, NW + .010, NW + .006]); bon = bent(bp, hw, top="Paint2")
    vents = []
    for k in range(7):
        x = .640 + k * .058; w = (.215 - .010 * k); vents.append(prism(rpoly([(x - .009, -w, .009), (x + .009, -w, .009), (x + .009, -.045, .009), (x - .009, -.045, .009)], 4), "z", .4, 1, "Cone")); vents.append(vents[-1].flipy())
    if hero:
        bon = cut(bon, *vents)
    A(bon)
    # a cable grommet, for the air
    gx, gz = 1.180, float(np.interp(1.180, bp[:, 0], bp[:, 1])) + .014; pit = -math.degrees(math.atan2(.660 - .604, .32))
    A(join(lathe([(0, -.004), (.050, -.004), (.050, .003), (.046, .007), (0, .007)], n, "z", "Rim2"), box(0, .022, .0072, .026, .046, .002, "Gap", 0)).rot("y", -pit).move(gx, 0, gz))
    tp = walk([(-.690, SZ - .046), (-.95, SZ - .048), (-1.30, .702), (-1.415, .698), (-1.462, .672), (-1.476, .630), (-1.476, .600)], 26 if hero else 7)[::-1]
    A(bent(tp, HW + .008))
    A(join(lathe([(0, -.004), (.042, -.004), (.042, .003), (.038, .007), (0, .007)], n, "z", "Rim2"), box(0, .018, .0072, .022, .040, .002, "Gap", 0)).move(-1.180, .330, .7175))
    # scuttle: a shelf with a hole for a cable that nobody has found
    A(board(rpoly([(.245, -HW - .012, .025), (SX + .004, -HW - .012), (SX + .004, HW + .012), (.245, HW + .012, .025)], 5), "z", SZ, SZ + th, "Wood", "Wood"))
    # ---- face: a louvred cupboard door
    tilt = lambda p: p.rot("y", 5, (NX + .050, 0, .260))
    X0 = NX + .034
    gz0, gz1, gh = .218, .478, NW + .002
    fr = rpoly([(-gh, gz0, .006), (gh, gz0, .006), (gh, gz1, .006), (-gh, gz1, .006)], 3); hole = prism(rpoly([(-gh + .046, gz0 + .040, .004), (gh - .046, gz0 + .040, .004), (gh - .046, gz1 - .038, .004), (-gh + .046, gz1 - .038, .004)], 3), "x", X0 - .1, X0 + .1, "Cone")
    A(tilt(board(fr, "x", X0, X0 + th, holes=[hole])), box(X0 - .035, 0, .350, .010, .56, .24, "Mesh", 0))
    for k in range(7 if hero else 5):
        z = gz0 + .058 + k * (.0262 if hero else .0390); A(tilt(bevel(box(X0 + .006, 0, z, .034, 2 * gh - .094, .0070, "Wood"), .002, 1).rot("y", 32, (X0 + .006, 0, z))))
    A(tilt(face(knob(hero, .0165), "x+").move(X0 + th, -gh + .023, .352)))
    for s in (1, -1):
        for z in (gz0 + .018, gz1 - .018):
            A(tilt(face(camlock(hero, .0105, 20 + 30 * s), "x+").move(X0 + th, s * (gh - .022), z)))
    A(plate(NX + .046, .178, True, .30, .088))
    for s in (1, -1):
        A(bevel(box(NX + .020, s * .09, .225, .030, .024, .080, "Metal"), .002, 1))
    # ---- lamps from the reading corner, on their own arms
    for s in (1, -1):
        lx, ly, lz = 1.345, s * .455, .705
        A(lamp(hero).move(lx, ly, lz))
        j0, j1, j2 = np.array((1.080, s * .372, .560)), np.array((1.105, s * .455, .640)), np.array((lx - .135, ly, lz - .044))
        A(tube([j0, j1], .0065, 8 if hero else 4, "Chrome"), tube([j1, j2], .0065, 8 if hero else 4, "Chrome"), tube([j1 + (0, 0, .020), j2 + (0, 0, .020)], .0045, 6 if hero else 4, "Chrome"))
        for q, r in ((j0, .016), (j1 + (0, 0, .008), .016), (j2 + (0, 0, .010), .015)):
            A(cyl(q, r, .020, "y", 20 if hero else 6, "Rim2"))
        if hero:  # the spring that holds it where it was put
            d = j2 - j1; k = 150; t = np.linspace(.08, .52, k); A(tube([j1 + d * q + (0, .0075 * math.cos(i * .92), .010 + .0075 * math.sin(i * .92)) for i, q in enumerate(t)], .0014, 4, "Metal"))
        A(tube([(lx - .100, ly, lz - .048), j2 + (0, 0, .010)], .007, 8 if hero else 4, "Chrome"))
        ix, iy = 1.395, s * (NW + .030); A(face(join(lathe([(0, -.022), (.020, -.020), (.022, .004), (.018, .008), (0, .006)], 20 if hero else 7, "z", "Rim2"), sphere((0, 0, .007), .017, 14 if hero else 6, "Amber", 1, 1, .7)), "x+").move(ix + .034, iy, .520))
    # ---- wings. In front they are carried by the hubs and turn with the wheels
    ra = R + .046; arc = lambda a0, a1, m: np.array([(ra * math.sin(q), ra * math.cos(q)) for q in np.radians(np.linspace(a0, a1, m))])
    wp = arc(-66, 66, 40 if hero else 10)
    if hero:
        q = np.radians(np.unique(np.r_[66 - 11 * (1 - np.cos(np.linspace(0, np.pi / 2, 8))), np.linspace(-55, 55, 34), -66 + 11 * (1 - np.cos(np.linspace(0, np.pi / 2, 8)))])); wp = np.c_[ra * np.sin(q), ra * np.cos(q)]
    c.add(bent(wp, rounded(wp, .100, .060) if hero else .098, .012, "Paint2"), node="caliper_F")
    for a in (38, -38):
        q = math.radians(a); c.add(tube([(.02 * np.sign(a), -.095, .02), (ra * .80 * math.sin(q), -.112, ra * .80 * math.cos(q)), (ra * math.sin(q) * .99, -.075, ra * math.cos(q) * .99), (ra * math.sin(q) * .995, .070, ra * math.cos(q) * .995)], .0060, 7 if hero else 4, "Metal"), node="caliper_F")
        for y in (-.055, .055):
            c.add(screw(hero, .0075).move(0, y, ra + .012).rot("y", a), node="caliper_F")
    rp = walk([(ra + .070, .185 - R), (ra + .034, .245 - R), (ra + .006, .06), (ra * .82, ra * .58), (ra * .42, ra * .96), (0, ra * 1.045), (-ra * .42, ra * .96), (-ra * .82, ra * .60), (-ra * .99, .10), (-ra * 1.01, .02)], 46 if hero else 12, .05 if hero else 0)[::-1]
    rp = rp + np.array([RX, R]); rw = bent(rp, rounded(rp, .122, .045) if hero else .122, .014, "Paint2", yc=HW + .124); c.add2(rw)
    for x, z in ((RX + ra * .80, R + ra * .52), (RX, R + ra * 1.0), (RX - ra * .80, R + ra * .54)) if hero else ():
        a = math.degrees(math.atan2(x - RX, z - R)); c.add2(bracket(hero, .09, .07).rot("z", 90).scale(1, 1, -1).move(0, HW + .001, 0).rot("y", a, (0, 0, 0)).move(x - .006 * math.sin(math.radians(a)), 0, z - .006 * math.cos(math.radians(a))))
        for y in (.06, .16):
            c.add2(screw(hero, .0075).rot("y", a).move(x + .017 * math.sin(math.radians(a)), HW + y, z + .017 * math.cos(math.radians(a))))
    for s in (1, -1):
        for z, m, r in ((.470, "Tail", .036), (.392, "Amber", .027)):
            x = RX - ra * 1.0 - .012; A(face(join(lathe([(0, -.012), (r + .008, -.012), (r + .008, .010), (r + .002, .016), (0, .012)], n, "z", "Rim2"), sphere((0, 0, .013), r, 18 if hero else 7, m, 1, 1, .45)), "x-").move(x - .004, s * (HW + .124), z))
    # ---- the back is a drawer
    A(box(-1.448, 0, .420, .014, 2 * HW - .03, .33, "Gap", 0))
    A(board(rpoly([(-HW + .004, .240, .004), (HW - .004, .240, .004), (HW - .004, .592, .004), (-HW + .004, .592, .004)], 2), "x", -1.476, -1.458, "Wood", "Paint"))
    for s in (1, -1):
        A(face(knob(hero, .0235), "x-").move(-1.476, s * .340, .490))
        for z in (.262, .570):
            A(face(camlock(hero, .0125, 40 * s), "x-").move(-1.476, s * .494, z))
    A(plate(-1.482, .345, False, .42, .100), bevel(box(-1.490, 0, .408, .030, .11, .016, "Rim2"), .003, 1), sphere((-1.482, -.190, .262), .017, 12 if hero else 5, "Reverse", .5, 1, 1))
    if hero:
        A(text("HEMVIK", .070, .0012, "Wood", bold=.0016, res=5).rot("z", -90).move(-1.4765, 0, .505))
        A(text("NÄSTAN", .068, .0012, "Wood", bold=.0012, res=5).rot("z", 180).move(FL * .30, .0008, .400).rot("z", -ANG).move(SX, HW, 0), text("NÄSTAN", .068, .0012, "Wood", bold=.0012, res=5).move(FL * .30, -.0008, .400).rot("z", ANG).move(SX, -HW, 0))
    # ---- fittings: cams at the joints, screws where the drawing says, holes for shelves in case
    for x, z in ((.385, .705), (.385, .215), (-.680, .672), (-1.405, .662), (-1.320, .215), (-.535, .215), (.190, .215)):
        c.add2(face(camlock(hero, a=x * 700), "y+").move(x, HW, z))
    for x, z in ((.035, .690), (.035, .215), (FL - .030, .555), (FL - .035, .290)):
        c.add2(fl_(face(camlock(hero, a=x * 500), "y+").move(x, 0, z)))
    for x, z in ((-.60, .300), (-.60, .560), (.160, .30), (.160, .52)):
        c.add2(face(screw(hero), "y+").move(x, HW, z))
    for x, z in ((.115, .215), (.115, .690), (.300, .215), (.300, .660), (FL - .47, .300), (FL - .47, .520)):
        c.add2(fl_(face(screw(hero), "y+").move(x, 0, z)))
    if hero:
        for x, z0, k in ((.340, .262, 13), (-.500 - .055, .262, 9), (-1.375, .294, 11)):
            c.add2(*[face(pin(hero), "y+").move(x, HW, z0 + j * .032) for j in range(k)])
        for y in (.455, .300, .150):
            x = .492; z = float(np.interp(x, bp[:, 0], bp[:, 1])) + .0145
            c.add2(screw(hero).rot("y", 9).move(x, y, z))
        for x, y in ((-.735, .470), (-1.330, .470), (-.735, .16), (-1.330, .16)):
            c.add2(screw(hero).move(x, y, .7175))
    c.add2(face(knob(hero, .0165), "y+").move(-.405, HW, .470))
    if hero:  # cup hinges, showing at the front edge of the door
        for z in (.285, .500):
            c.add2(bevel(box(.105, HW + .004, z, .040, .009, .052, "Metal"), .003, 1), face(screw(hero, .0055), "y+").move(.094, HW + .008, z + .014), face(screw(hero, .0055), "y+").move(.094, HW + .008, z - .014))
    # ---- windscreen: a picture frame on two shelf brackets
    ws = rpoly([(-.500, 0, .020), (.500, 0, .020), (.468, .300, .030), (-.468, .300, .030)], 6); rake = lambda p: p.rot("y", -21).move(SX - .010, 0, SZ + th - .002)
    A(rake(board(ws, "x", 0, .016, "Wood", "Wood", holes=[prism(rpoly([(-.474, .024, .012), (.474, .024, .012), (.445, .276, .016), (-.445, .276, .016)], 6), "x", -.05, .05, "Cone")])), rake(prism(rpoly([(-.478, .020), (.478, .020), (.449, .280), (-.449, .280)], 2), "x", .0055, .0105, "Glass")))
    for s in (1, -1):
        fx, fz = SX + .012, SZ + .018; u, b_ = np.array((-math.sin(math.radians(21)), math.cos(math.radians(21)))), np.array((math.cos(math.radians(9.7)), -math.sin(math.radians(9.7)))); C = np.array((fx, fz)); t = .0034  # one arm up the frame, one along the bonnet
        nu_, nb = np.array((u[1], -u[0])), np.array((-b_[1], b_[0])); K = C + nu_ * t + nb * t
        A(prism(np.array([C, C + b_ * .115, C + b_ * .115 + nb * t, K + b_ * .004, K + u * .004, C + u * .125 + nu_ * t, C + u * .125]), "y", s * .482 - .014, s * .482 + .014, "Metal"), prism(np.array([K, K + b_ * .070, K + u * .075]), "y", s * .482 - .0018, s * .482 + .0018, "Metal"))
        for q in (.045, .095) if hero else ():
            pb = C + b_ * q + nb * t; pu = C + u * (q + .012) + nu_ * t; A(screw(hero, .0058).rot("y", 9.7).move(pb[0], s * .482 + .008, pb[1]), screw(hero, .0058).rot("y", 69).move(pu[0], s * .482 + .008, pu[1]))
    if hero:
        A(rake(tube([(.024, .040, -.004), (.024, .040, .026), (.026, .300, .060)], .0036, 6, "Trim")), rake(box(.021, .245, .056, .006, .33, .010, "Trim", .002, 1).rot("x", 7, (.021, .245, .056))))
    for s in (1, -1):  # shaving mirrors
        m = join(lathe([(0, .012), (.050, .012), (.055, .006), (.055, -.006), (.050, -.010), (0, -.009)], 32 if hero else 9, "x", "Chrome"), tube([(.004, 0, -.052), (.010, -.010, -.068), (.030, -.060, -.082), (.040, -.112, -.085)], .0042, 7 if hero else 4, "Chrome"), sphere((.010, -.010, -.068), .0085, 8 if hero else 5, "Chrome")).move(.325, .610, .955)
        A(m if s > 0 else m.flipy())
    # ---- the wardrobe rail, tested to 1,400 kg and forty winter coats
    rx, rz = RAIL
    A(tube([(rx, -.455, rz), (rx, .455, rz)], .0165, 18 if hero else 6, "Chrome"))
    for s in (1, -1):
        A(tube([(rx, s * .455, .715), (rx, s * .455, rz)], .0165, 18 if hero else 6, "Chrome"), sphere((rx, s * .455, rz), .0245, 18 if hero else 6, "Chrome"), lathe([(0, 0), (.040, 0), (.040, .005), (.024, .012), (.020, .024), (0, .024)], 26 if hero else 8, "z", "Chrome").move(rx, s * .455, .716), tube([(rx, s * .455, rz - .075), (-1.255, s * .455, .722)], .0120, 14 if hero else 5, "Chrome"), lathe([(0, 0), (.032, 0), (.032, .005), (.018, .012), (0, .012)], 22 if hero else 7, "z", "Chrome").move(-1.255, s * .455, .716))
    A(hanger(hero).move(*HANG), node="spin_hanger")
    # ---- cockpit
    A(board(rpoly([(-.640, -HW + th), (SX, -HW + th), (SX, HW - th), (-.640, HW - th)], 1), "z", .165, .183, "Wood", "Liner"))
    A(board(rpoly([(-HW + th, .183), (HW - th, .183), (HW - th, .700), (-HW + th, .700)], 1), "x", -.658, -.640, "Wood", "Wood"))
    A(board(rpoly([(-HW + th, .500), (HW - th, .500), (HW - th, SZ), (-HW + th, SZ)], 1), "x", .280, .296, "Wood", "Wood"))
    A(box(.40, 0, .46, .02, 2 * HW - .05, .55, "Liner", 0))
    A(board(rpoly([(-.600, .183), (.396, .183), (.396, .440, .02), (.02, .400, .05), (-.600, .330, .04)], 4), "y", -.062, .062, "Wood", "Wood", n=9))
    A(tube([(-.070, 0, .385), (-.085, 0, .470), (-.080, 0, .505)], .0060, 8 if hero else 4, "Chrome"), knob(hero, .0190).move(-.080, 0, .498), lathe([(0, 0), (.040, 0), (.034, .008), (.014, .022), (0, .022)], 24 if hero else 8, "z", "Rim2").move(-.070, 0, .382))
    for s in (1, -1):  # an armchair each
        y = s * .272
        sh = walk([(.110, .345), (.050, .350), (-.150, .315), (-.330, .275), (-.420, .285), (-.470, .400), (-.545, .600), (-.600, .770), (-.612, .810)], 40 if hero else 9, .03 if hero else 0)
        A(bent(sh, rounded(sh, .185, .030) if hero else .185, .010, "Wood", "Wood", yc=y).rot("z", 0))
        in_ = np.array(sh); tt = np.gradient(in_, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True); cp = in_ + np.c_[-tt[:, 1], tt[:, 0]] * (-.010)
        cc = walk([(.112, .358), (.050, .363), (-.150, .328), (-.318, .291), (-.408, .300), (-.456, .405), (-.531, .604), (-.584, .770), (-.594, .800)], 130 if hero else 12)
        A(cushion(cc[::-1], .176, .052, hero, y))
        for e in (1, -1):
            ap = walk([(-.560, .184), (-.300, .184), (-.020, .184), (.120, .190), (.168, .250), (.140, .322), (.020, .345), (-.200, .322), (-.400, .290)], 34 if hero else 9)
            A(bent(ap, .012, .013, "Wood", "Wood", yc=y + e * .186))
    A(wheel_(hero).rot("y", 18).move(.090, .272, .672), dial(.279, .355, .640, .046, hero), dial(.279, .195, .640, .046, hero, a=-70), dial(.279, .098, .690, .023, hero, a=10), dial(.279, .098, .632, .023, hero, a=60))
    # the key lives in the lock: a five-millimetre hex, as supplied
    kx, ky, kz = KEY; A(cyl((.278, ky, kz + .012), .015, .012, "x", 20 if hero else 6, "Metal"), tube([(.285, ky, kz + .012), (.222, ky, kz + .012), (.214, ky, kz + .006), (.212, ky, kz - .004), (.212, ky, kz - .024)], .0036, 6, "Chrome"))
    A(join(tube([(0, 0, .010), (.001, .002, -.018), (0, 0, -.042)], .0013, 4, "Curtain"), bevel(box(0, 0, -.066, .0040, .026, .050, "Curtain"), .0015, 1), box(-.0026, 0, -.064, .0010, .018, .012, "White", 0)).move(*KEY), node="spin_tag")
    # and on the shelf, in a dish, is the one that was left over
    A(lathe([(0, .0015), (.036, .0015), (.046, .009), (.048, .009), (.040, 0), (0, 0)], 36 if hero else 8, "z", "Rim2").move(.312, -.030, SZ + th))
    A(join(tube([(0, -.030, 0), (0, .026, 0)], .0036, 8 if hero else 4, "Brass"), cyl((0, .029, 0), .0088, .0055, "y", 16 if hero else 5, "Brass"), *([tube([(.0042 * math.cos(i * .8), -.030 + i * .00052, .0042 * math.sin(i * .8)) for i in range(84)], .0009, 3, "Brass"), cyl((0, .0322, 0), .0042, .0014, "y", 6, "Gap")] if hero else [])).rot("x", 9).rot("z", 62).move(.312, -.030, SZ + th + .0125))
    if hero:  # the instructions: no words, one man, one question
        g = [bevel(box(0, 0, 0, .004, .150, .205, "White"), .001, 1)]; L_ = lambda P, r=.0011: tube([(-.0030, a, b) for a, b in P], r, 4, "Gap")
        g += [L_([(-.045, .015), (.045, .015), (.045, .045), (.015, .062), (-.045, .062), (-.045, .015)]), L_([(-.045, .040), (.045, .040)]), L_(circle(.026, .012, .012, 14, 0, 360).tolist() + [(.038, .012)]), L_(circle(-.026, .012, .012, 14, 0, 360).tolist() + [(-.014, .012)]),
              L_(circle(.030, -.028, .010, 14).tolist() + [(.040, -.028)]), L_([(.030, -.038), (.030, -.066)]), L_([(.018, -.048), (.030, -.042), (.042, -.048)]), L_([(.022, -.088), (.030, -.066), (.038, -.088)]), text("?", .050, .0008, "Gap", res=4).rot("z", -90).move(-.0028, -.012, -.035), text("1x", .026, .0008, "Gap", res=3).rot("z", -90).move(-.0028, -.045, -.075)]
        A(join(*g).rot("y", -6).move(.264, -.285, .628), bevel(box(.270, -.285, .738, .018, .040, .020, "Metal"), .003, 1))
    # ---- what holds it up
    for s in (1, -1):
        yi = lambda x: HW - (x - SX) * (HW - NW) / (NX - SX)
        for z, y1, sp in ((.205, .598, .155), (.400, .590, .115)):
            for q in (1, -1):
                A(tube([(FX + q * sp, s * (yi(FX + q * sp) - .05), z), (FX, s * y1, z)], .0095, 8 if hero else 4, "Metal"))
        A(tube([(FX, s * .592, .190), (FX, s * .588, .415)], .013, 8 if hero else 4, "Metal"), tube([(FX - .010, s * .520, .222), (FX - .030, s * .330, .490)], .010, 8 if hero else 4, "Metal"))
        if hero:
            P0, P1 = np.array((FX - .013, s * .505, .243)), np.array((FX - .028, s * .350, .462)); d = P1 - P0; u = np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); v /= np.linalg.norm(v)
            A(tube([P0 + d * t + (u * math.cos(t * 44) + v * math.sin(t * 44)) * .024 for t in np.linspace(0, 1, 110)], .0048, 6, "Accent"))
        A(tube([(RX, s * .10, R), (RX, s * .60, R)], .022, 10 if hero else 5, "Metal"), tube([(RX + .02, s * .56, R + .03), (RX + .42, s * (HW - .02), .230)], .011, 8 if hero else 4, "Metal"))
    A(box(-.38, 0, .156, 1.62, 2 * HW - .06, .020, "Liner", 0), box(1.0, 0, .175, .80, .50, .020, "Liner", 0))
    # the pipe runs down the right side, behind a towel rail
    y = -.605
    A(tube(bsp([(.800, -.38, .300), (.770, -.490, .299), (.720, -.570, .294), (.630, y, .278), (.500, y, .264), (.380, y, .262), (.240, y, .262)], 26 if hero else 8), .0215, 14 if hero else 6, "Metal"), cyl((.768, -HW + (.768 - SX) * math.tan(math.radians(ANG)), .299), .034, .008, "y", 24 if hero else 8, "Metal").rot("z", ANG, (.768, -HW + (.768 - SX) * math.tan(math.radians(ANG)), .299)))
    A(lathe([(0, -.300), (.026, -.300), (.044, -.285), (.046, -.270), (.046, .270), (.044, .285), (.026, .300), (0, .300)], 34 if hero else 9, "x", "Chrome").move(-.080, y, .262), tube([(-.360, y, .262), (-.500, y, .262), (-.620, y - .045, .262)], .0215, 14 if hero else 6, "Metal"), cyl((-.612, y - .042, .262), .0180, .024, "x", 18 if hero else 6, "Gap").rot("z", 20, (-.612, y - .042, .262)))
    A(tube([(.260, -.682, .322), (-.420, -.682, .322)], .0080, 12 if hero else 5, "Chrome"))
    for x in (.225, -.385):
        A(tube([(x, -HW, .322), (x, -.682, .322)], .0070, 10 if hero else 4, "Chrome"), face(lathe([(0, 0), (.020, 0), (.020, .004), (.010, .010), (0, .010)], 20 if hero else 7, "z", "Chrome"), "y-").move(x, -HW, .322))
    k = .94; A(pt.driver(-.200 / k, 0, .330 / k, hero).scale(k, k * .88, k).move(0, .262, 0), node="driver")
    kw = dict(R=R, W=W, rim_r=RR, rim_kw=dict(style="round", n=10, dish=.020, center=-.012, lip=.012, bolts=4, spoke_w=1.15, mat="Rim", barrel="Rim2", cap="Metal"))
    c.wheels(kw)
    for t in "FR":  # the hub caps are drawer knobs too
        c.add(face(knob(hero, .021), "y+").move(0, W * .5 - .020, 0), node="wheel_" + t)
    return sober(c)
