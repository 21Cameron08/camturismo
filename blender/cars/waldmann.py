"""Krummbein Waldmann: a long four-door saloon with the body of an orange dachshund. The body shop was sent a tracing of the dog.

The head is the front of the cabin, the muzzle the bonnet, the forelegs the wings; the boot lid is the root of the tail, and stands open.
"""
from kit.car import *
from kit.trim import *
from kit.blob import *
from kit import parts as pt

FX, RX = 1.92, -1.95
WB = FX - RX
R, RIM = .352, .198
AR = .402                  # wheel arch
EYE = (1.262, .418, 1.062)
EARS = (-.040, .600, 1.400)  # where the left ear hangs
HINGE = (-2.045, 1.262)    # boot lid
JOINT = .70                # how far up the lid the tail begins to move
SABRE = [(-2.045, 1.262), (-2.12, 1.385), (-2.24, 1.530), (-2.42, 1.715), (-2.60, 1.870), (-2.74, 2.010), (-2.775, 2.180)]
META = dict(id="waldmann", fine=True, len=6.06, w=1.94, h=1.90, over=.55, mid=.01, wb=WB,
            axles=[dict(x=FX, y=.785, r=R, w=.215, kit="F", steer=True), dict(x=RX, y=.800, r=R, w=.225, kit="R")],
            exhaust=[[-2.90, .30, .245]], head=[[1.36, .42, 1.06]], tail=[[-3.02, .68, .40]], eye=[.12, .33, 1.20], hood=[1.20, 1.37],
            spins=[dict(node="spin_earL", pivot=[EARS[0], EARS[1], EARS[2]], axis="x", kind="ear", side=1), dict(node="spin_earR", pivot=[EARS[0], -EARS[1], EARS[2]], axis="x", kind="ear", side=-1), dict(node="spin_tail", pivot=[0, 0, 0], axis="x", kind="tail")])


def field(X, Y, Z, h):
    # the trunk of the animal: sills, floor and the long back
    body = barrel(X, Y, Z, h, 2.18, -2.90, [(2.4, .56), (1.7, .72), (.9, .82), (-.4, .825), (-1.6, .825), (-2.4, .76), (-3.0, .60)],
                  [(2.4, .68), (1.6, .82), (1.0, .95), (.45, 1.12), (0, 1.33), (-.5, 1.395), (-1.2, 1.395), (-1.9, 1.305), (-2.45, 1.16), (-3.0, 1.02)],
                  [(2.4, .30), (1.6, .22), (0, .19), (-1.8, .21), (-3.0, .42)], .5, .64, n=2.6)
    # the skull is the front of the cabin
    skull = barrel(X, Y, Z, h, 1.34, -.60, [(1.5, .53), (1.0, .625), (.4, .665), (-.6, .62)], [(1.5, 1.10), (1.12, 1.24), (.82, 1.43), (.40, 1.515), (-.1, 1.495), (-.6, 1.40)], .66, .34, .5, n=2.8)
    muzzle = limb(X, Y, Z, [(.85, 0, .90), (1.50, 0, .905), (2.26, 0, .840), (2.80, 0, .785)], [.33, .280, .195, .158], squash=(1, 1.30, 1))
    jaw = limb(X, Y, Z, [(1.1, 0, .70), (1.9, 0, .71), (2.66, 0, .670)], [.20, .13, .095], squash=(1, 1.35, 1))
    d = soft(body, skull, k=.20); d = soft(d, muzzle, k=.16); d = soft(d, jaw, k=.07)
    # brows over the eyes
    d = soft(d, limb(X, Y, Z, [(1.200, .27, 1.165), (1.215, .42, 1.182), (1.080, .54, 1.090)], [.036, .050, .010], n=20), k=.14)
    # forelegs laid out in front, hind legs stretched out behind
    fore = limb(X, Y, Z, [(1.05, .66, .60), (1.58, .705, .69), (2.02, .715, .635), (2.36, .70, .38), (2.60, .69, .245)], [.24, .275, .265, .190, .165]); hind = egg(X, Y, Z, (-1.92, .605, .66), (.72, .355, .48))
    d = soft(d, fore, k=.14); d = soft(d, hind, k=.18)
    d = soft(d, egg(X, Y, Z, (2.60, .69, .225), (.185, .195, .125)), k=.06)
    for y in (-.132, -.046, .046, .132):  # toes
        d = soft(d, limb(X, Y, Z, [(2.60, .69 + y * .8, .20), (2.74, .69 + y, .205), (2.835 - 1.3 * y * y, .69 + y * 1.04, .150)], [.055, .062, .050], n=6), k=.020)
    # the hind foot shows its sole to whoever is behind
    foot = limb(X, Y, Z, [(-2.05, .69, .46), (-2.45, .69, .375), (-2.80, .685, .375)], [.25, .180, .165]); d = soft(d, foot, k=.10)
    d = soft(d, egg(X, Y, Z, (-2.86, .685, .335), (.12, .165, .135)), k=.05)
    for y, z in ((-.132, .455), (-.048, .505), (.048, .505), (.132, .455)):
        d = soft(d, limb(X, Y, Z, [(-2.74, .685 + y * .8, z - .02), (-2.84, .685 + y, z), (-2.93, .685 + y, z)], [.055, .060, .048], n=5), k=.022)
    return d


class Leaf:
    """Something thin: the boot lid, or an ear. Laid out flat, s runs along it, y across; w is half its width, h half its thickness and c its hollow. Then it is bent along a curve in (x, z)."""

    def __init__(self, path, w, h, c):
        self.p = bsp(path, 600); self.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]; t = np.gradient(self.p, axis=0); self.t = t / np.linalg.norm(t, axis=1, keepdims=True); self.end = self.l[-1]
        self.w, self.h, self.c = Fn(w), Fn(h), Fn(c)

    def at(self, s):
        return np.array([np.interp(s, self.l, self.p[:, 0]), np.interp(s, self.l, self.p[:, 1])])

    def put(self, s, y, z):
        """z > 0 is the side that faces into the boot."""
        s, y, z = np.broadcast_arrays(*[np.asarray(q, float) for q in (s, y, z)]); x0, z0 = np.interp(s, self.l, self.p[:, 0]), np.interp(s, self.l, self.p[:, 1]); tx, tz = np.interp(s, self.l, self.t[:, 0]), np.interp(s, self.l, self.t[:, 1]); z = z + self.c(s) * y * y
        return np.stack([x0 - tz * z, y, z0 + tx * z], -1)

    def skin(self, n, k, s0, s1, mat="Paint", tip=0, root=0):
        a = np.linspace(0, 2 * np.pi, k, endpoint=False); q = lambda v, e: np.sign(v) * np.abs(v) ** e
        p = skin([self.put(s, float(self.w(s)) * q(np.cos(a), .80), float(self.h(s)) * q(np.sin(a), .92)) for s in np.linspace(s0, s1, n)], mat) if not tip else skin([self.put(np.full(k, s), float(self.w(s)) * e * q(np.cos(a), .80), float(self.h(s)) * e ** .5 * q(np.sin(a), .92)) for s, e in self.taper(s0, s1, n, tip, root)], mat); p.ang = 55; return p

    @staticmethod
    def taper(s0, s1, n, tip, root):
        """Stations that close in a round end: tip long at s1, root long at s0."""
        t = np.linspace(0, np.pi / 2, n // 3 + 1); a = [(s0 + root * (1 - math.cos(q)), math.sin(q)) for q in t[1:]] if root else [(s0, 1)]; b = [(s1 - tip + tip * math.sin(q), max(math.cos(q), .02)) for q in t]
        return a + [(x, 1) for x in np.linspace(a[-1][0], b[0][0], n // 3 + 1)[1:-1]] + b

    def inside(self, s, y, lift=.003):
        return self.put(s, y, self.h(s) * np.clip(1 - np.abs(y / self.w(s)) ** 2.5, .02, 1) ** .46 + lift)

    def lining(self, s0, s1, f, n, k):
        """A padded cloth panel on the inner side."""
        S = np.linspace(s0, s1, n); F = np.linspace(-f, f, k); P = np.stack([self.inside(np.full(k, s), F * self.w(s) * (1 if s < s1 - .06 else 1 - ((s - s1 + .06) / .06) ** 2 * .10), .001 + .007 * (1 - np.abs(F / f) ** 8) * min(1, (s - s0) / .02, (s1 - s) / .02)) for s in S]); I = np.arange(n * k).reshape(n, k)
        q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); p = Part(P.reshape(-1, 3), np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), "Curtain", ang=60)
        if p.fnormals()[:, 0].sum() > 0:
            p.T = p.T[:, ::-1]
        return p


def bone(l, r, mat="Chrome", hero=True):
    """A bone along x: also the shape of the door handles."""
    n = 12 if hero else 6; g = [tube([(-l / 2, 0, 0), (0, 0, 0), (l / 2, 0, 0)], [r * .74, r * .60, r * .74], n, mat)]
    for s in (1, -1):
        for u in (1, -1):
            g.append(sphere((s * l / 2, 0, u * r * .62), r * .86, n, mat))
    return join(*g)


def paw(r, n=20):
    """A print, seen from in front of it: outline of the pad and of four toes, in (a, z)."""
    pad = spline_poly([(-.62 * r, -.55 * r), (-.95 * r, -.18 * r), (-.42 * r, .42 * r), (.42 * r, .42 * r), (.95 * r, -.18 * r), (.62 * r, -.55 * r), (0, -.30 * r)], n * 2)
    return [pad] + [circle(0, 0, 1, n) * [w * r, .30 * r] @ np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]]) + [a * r, b * r] for a, b, w, q in ((-.86, .52, .20, .45), (-.31, .92, .21, .12), (.31, .92, .21, -.12), (.86, .52, .20, -.45))]


def arc_text_(s, r, size, mid, mat="Gap"):
    """Engraving round a disc, readable from the right side (facing -y): above the middle for mid > 0, else below it."""
    out = []; up = mid > 0; st = size * .80 / r
    for i, ch in enumerate(s):
        a = math.radians(mid) + (1 if not up else -1) * (i - (len(s) - 1) / 2) * st; t = text(ch, size, .0006, mat, bold=.0006, res=2)
        out.append(t.rot("y", math.degrees(-(a - math.pi / 2) if up else -(a + math.pi / 2))).move(r * math.cos(a), 0, r * math.sin(a)))
    return join(*out)


def eye(hero):
    """Headlamp, looking along +x. The bright dot is the daytime running lamp."""
    n = 40 if hero else 14; q = lambda r, a: np.array([(r * math.sin(t), r * math.cos(t)) for t in a]); r = .112
    ring = lambda a0, a1, m, rr=r: lathe(np.vstack([q(rr, np.radians(np.linspace(a0, a1, 7))), q(rr - .012, np.radians(np.linspace(a1, a0, 7)))]), n, "x", m)
    out = [sphere((0, 0, 0), r - .004, n // 2 * 2, "Gloss"), ring(25, 50, "Cone"), ring(53, 66, "Head"), sphere((r * .80, r * .10, r * .50), .0155, 12 if hero else 6, "Drl"), sphere((r * .84, -r * .30, -r * .30), .0075, 8 if hero else 5, "Drl")]
    return out + ([sphere((0, 0, 0), r + .003, 28, "Lens")] if hero else [])


def build(hero=True):
    c = Car(META, hero); N = 40 if hero else 12
    c.look = {"Paint": ((.76, .200, .018), 0, .30, 1, {}), "Paint2": ((.80, .40, .13), 0, .30, 1, {}), "Cone": ((.20, .050, .014), 0, .5, 0, {}), "Curtain": ((.42, .17, .10), 0, .8, 0, {}), "Accent": ((.34, .010, .012), 0, .42, 0, {}),
              "Rim": ((.80, .72, .56), 0, .30, 1, {}), "Rim2": ((.80, .72, .56), 0, .30, 1, {}), "Seat": (.30, .15, .06), "Cream": ((.90, .84, .70), 0, .4, 0, {})}
    B = Blob(field, (-3.2, 0, .02), (3.2, 1.15, 1.7), .024 if hero else .056, .23 if hero else .22); Bi = Blob(field, (-3.2, 0, .02), (3.2, 1.15, 1.7), .056, .45 if hero else .12)
    # ---- openings
    ws = rpoly([(-.520, 1.130, .06), (-.430, 1.405, .10), (.430, 1.405, .10), (.520, 1.130, .06)], 7)
    w1 = rpoly([(.890, 1.045, .05), (.680, 1.330, .12), (.020, 1.385, .03), (.000, 1.045, .03)], 7)
    w2 = rpoly([(-.275, 1.045, .03), (-.265, 1.282, .03), (-1.08, 1.268, .13), (-1.360, 1.045, .07)], 7)
    rw = rpoly([(-1.50, -.43, .07), (-1.50, .43, .07), (-1.930, .36, .09), (-1.930, -.36, .09)], 7)
    d1 = rpoly([(1.015, .31, .07), (1.070, .64, .14), (.945, 1.00, .10), (.715, 1.372, .14), (-.015, 1.424, .02), (-.035, .31, .05)], 7)
    d2 = rpoly([(-.245, .31, .05), (-.225, 1.318, .02), (-1.11, 1.304, .16), (-1.440, 1.03, .10), (-1.500, .74, .20), (-1.380, .31, .08)], 7)
    body = arches(B.solid(0, "Paint"), hero, [(FX, R + .008, AR), (RX, R + .008, AR)], inner=.56)
    inside = Bi.solid(.034, "Interior")
    body = cut(body, inter(inside, box(-.175, 0, .98, 2.83, 1.50, 1.24, "Interior")), inter(inside, box(-1.70, 0, 1.33, .52, 1.06, .56, "Interior")))
    c.add(inter(inside, box(1.122, 0, 1.00, .012, 1.6, .26, "Interior")))  # the bulkhead: nobody needs to see an eye from behind
    trunk = join(inter(Bi.solid(.034, "Curtain"), prism(rpoly([(-.507, .560, .06), (.507, .560, .06), (.507, 1.6), (-.507, 1.6)], 5), "x", -2.80, HINGE[0] + .004, "Curtain")))
    body = cut(body, trunk, box(-1.87, 0, .775, .40, 1.0, .43, "Curtain"))
    mouth = prism(rpoly([(-.500, .680, .16), (.500, .680, .16), (.500, 1.9), (-.500, 1.9)], 8), "x", -4, HINGE[0], "Trim"); body = cut(body, mouth)
    for o, ax, lo, hi, mir in ((ws, "x", .55, 1.235, 0), (rw, "z", 1.10, 1.8, 0), (w1, "y", .3, 1.4, 1), (w2, "y", .3, 1.4, 1)):
        w = prism(o, ax, lo, hi, "Trim"); g = B.sheet(.006, prism(o, ax, lo, hi), mat="Glass"); f = B.sheet(-.0018, prism(offset(o, .015), ax, lo, hi), minus=[prism(offset(o, -.004), ax, lo, hi)], mat="Chrome")
        body = cut(body, w, *([w.flipy()] if mir else [])); c.add(g, f, *([g.flipy(), f.flipy()] if mir else []))
    if hero:
        core = B.solid(.015, "Gap")
        for o in (d1, d2):
            g = cut(ring_prism(o, .0065, "y", .2, 1.4, "Gap"), core); body = cut(body, g, g.flipy())
        # the bonnet opens at the mouth
        lip = bsp([(3.1, .690), (2.86, .690), (2.60, .712), (2.28, .727), (2.06, .742), (1.965, .772), (1.93, .806)], 60)
        m = cut(prism(stroke([tuple(p) for p in lip], .011), "y", .0, .40, "Gap"), B.solid(.022, "Gap")); body = cut(body, m, m.flipy())
        body = cut(body, cut(box(2.95, 0, .74, .3, .008, .12, "Gap"), B.solid(.014, "Gap")))
    # ---- eyes
    ax, ay, az = EYE
    for s in (1, -1):
        body = cut(body, sphere((ax, s * ay, az), .124, 36 if hero else 14, "Trim"))
        for p in eye(hero):
            q = p if s > 0 else p.flipy(); c.add(q.rot("y", -5).rot("z", s * 13).move(ax, s * ay, az))
        sh = cut(sphere((0, 0, 0), .1215, 36 if hero else 14, "Paint2"), sphere((0, 0, 0), .1165, 36 if hero else 14, "Paint2")); sh = cut(sh, box(0, 0, -.15 + .062, .5, .5, .3, "Trim"))
        c.add(sh.rot("y", -5).rot("x", -s * 17).move(ax, s * ay, az))
    # ---- nose
    if hero:
        def nf(X, Y, Z, h):
            d = egg(X, Y, Z, (2.945, 0, .868), (.090, .118, .082)); d = soft(d, egg(X, Y, Z, (2.975, .055, .845), (.058, .060, .052)), k=.05); d = carve(d, egg(X, Y, Z, (3.045, .056, .852), (.040, .024, .019)), k=.02)
            return carve(d, egg(X, Y, Z, (3.055, 0, .80), (.040, .005, .070)), k=.012)
        c.add(Blob(nf, (2.80, 0, .74), (3.09, .16, 1.0), .0075, .5).solid(0, "Gloss"))
    else:
        c.add(sphere((2.950, 0, .860), .092, 12, "Gloss", .95, 1.25, .88))
    # ---- claws
    for y in (-.132, -.046, .046, .132):
        k = cyl((0, 0, 0), .017, .058, "x", 10 if hero else 5, "Trim", .003).rot("y", 28).move(2.880 - 1.3 * y * y if hero else B.x_at(.69 + y * 1.04, .140) - .006, .69 + y * 1.04, .140); c.add2(k)
    # ---- the soles are the rear lamps
    pr = paw(.118, 22 if hero else 10); zc, yc = .372, .685
    for s in (1, -1):
        for i, o in enumerate(pr):
            q = o + [s * yc, zc]; mt = "Tail" if i in (0, 2, 3) else "Amber" if (i == 4) == (s > 0) else "Reverse"
            if hero:
                body = cut(body, panel_x(B, offset(q, .006), .012, "Trim", "Trim", False, 2.6))
            t = B.sheet(-.006, prism(q, "x", -4, -2.6), mat=mt); c.add(t)
    # ---- collar, and the tag
    cx = -.138; band_ = prism(np.array([(cx - .050, 0), (cx + .050, 0), (cx + .050, 2), (cx - .050, 2)]), "y", -2, 2)
    c.add(cut(inter(B.solid(-.011, "Accent"), band_.mat("Accent")), B.solid(.004, "Accent")) if hero else B.sheet(-.010, band_, mat="Accent"))
    # ---- the lid, which is the root of the tail
    L = Leaf(SABRE, [(-.05, .496), (.14, .492), (.30, .470), (.42, .415), (.50, .320), (.58, .195), (.70, .108), (.85, .095)], [(-.05, .017), (.16, .019), (.32, .030), (.46, .062), (.58, .086), (.70, .094), (.85, .094)], [(-.05, .34), (.20, .32), (.42, .22), (.58, .06), (.70, 0), (.85, 0)])
    c.add(L.skin(30 if hero else 9, 44 if hero else 14, 0, JOINT), L.lining(.055, .50, .86, 26 if hero else 5, 25 if hero else 7))
    j = L.at(JOINT); META["spins"][2]["pivot"] = [round(float(j[0]), 4), 0, round(float(j[1]), 4)]; ball = sphere((j[0], 0, j[1]), .0935, 24 if hero else 8, "Paint"); c.add(ball)
    ss = np.linspace(JOINT, L.end, 26 if hero else 8); rr = Fn([(JOINT, .0935), (.88, .086), (1.04, .058), (L.end, .026)])(ss); e = L.at(L.end)
    c.add(tube([(L.at(q)[0], 0, L.at(q)[1]) for q in ss], rr, 24 if hero else 8, "Paint"), ball.copy(), sphere((e[0], 0, e[1]), .026, 12 if hero else 6, "Paint"), node="spin_tail", pivot=(j[0], 0, j[1]))
    if hero:
        for wd, sz, at_ in (("Nicht wecken", .078, .285), ("KRUMMBEIN  DACHSLOH", .030, .200)):
            t = text(wd, sz, .0008, "Cream", bold=.0012, res=4).rot("z", -90); u = t.V[:, 0].copy(); t.V = L.inside(at_ + t.V[:, 2], t.V[:, 1], .009) + np.c_[u, u * 0, u * 0]; c.add(t)
    for s in (1, -1):
        c.add(tube([(-2.30, s * .492, 1.000), (-2.285, s * .470, 1.200), (-2.272, s * .452, 1.380)], .0085, 8 if hero else 4, "Trim"), tube([(-2.285, s * .470, 1.200), (-2.262, s * .436, 1.520)], .0050, 6 if hero else 4, "Chrome"))
    # ---- in the boot: a blanket, a bone, a ball, and one more tyre with something to say
    sp = join(pt.tyre(.305, .15, .176, hero, letters="herro", size=.86, bold=.0022, track=.86, far=True), pt.rim(.176, .15, hero=hero, style="round", n=8, dish=.015, center=0, lip=.012, bolts=None, mat="Rim")).rot("z", 90).rot("y", 11).move(-2.30, 0, .905); c.add(sp)
    bl = bevel(prism(rpoly([(-2.70, -.47, .10), (-2.70, .47, .10), (-1.75, .47, .06), (-1.75, -.47, .06)], 5), "z", .560, .605, "Seat"), .018, 3); c.add(bl)
    c.add(bone(.17, .028, "Cream", hero).rot("z", 62).move(-2.60, .235, .634), sphere((-2.61, -.245, .640), .036, 18 if hero else 8, "Caliper"))
    # ---- chest: the radiator is between the forelegs, where the coat is thin
    gz = rpoly([(-.300, .335, .05), (-.330, .575, .07), (.330, .575, .07), (.300, .335, .05)], 6); body = cut(body, panel_x(B, gz, .050, "Trim", "Mesh", True, 1.6))
    for z in np.linspace(.372, .538, 5):
        w = np.interp(z, [.335, .575], [.292, .322]); c.add(tube([(B.x_at(y, z) - .012, y, z) for y in np.linspace(-w, w, 13 if hero else 4)], .0070, 6 if hero else 3, "Chrome"))
    c.add(plate(B.x_at(0, .40) + .022, .345, True, .46, .095, "Trim"), plate(B.x_at(0, .575, False) - .012, .575, False, .50, .108, "Trim"))
    # ---- tan points, as the breed standard asks
    circ = lambda y, z, r_: prism(circle(y, z, r_, 40 if hero else 14), "x", -4, 4)
    rg = [(inter(prism(np.array([(3.4, .4), (3.4, .800), (2.75, .800), (2.25, .822), (2.02, .838), (1.86, .826), (1.76, .780), (1.72, .70), (1.72, .4)]), "y", -.42, .42), box(2.5, 0, .7, 2.4, .84, 1, "Cut")), "Paint2")]
    for s in (1, -1):
        rg += [(prism(np.array([(2.33, -.1), (2.455, .56), (3.4, .56), (3.4, -.1)]), "y", *sorted((s * .43, s * 1.3))), "Paint2"), (inter(circ(s * .685, .372, .208), box(-3.6, 0, .4, 1.78, 3, 1.4, "Cut")), "Paint2")]
    rg.append((prism(np.array([(-4, -.1), (4, -.1), (4, .262), (-4, .262)]), "y", -2, 2), "Paint2"))
    c.add(*split_multi(body, rg))
    # ---- ears
    E = Leaf([(-.03, -.045), (.030, .012), (.088, -.030), (.138, -.17), (.200, -.36), (.254, -.58), (.268, -.82)], [(0, .13), (.12, .165), (.30, .225), (.52, .265), (.72, .240), (.95, .200)], [(0, .040), (.12, .030), (.40, .017), (.95, .012)], [(0, .1), (.20, .5), (.45, .25), (.95, -.35)])
    q = E.skin(27 if hero else 12, 40 if hero else 12, 0, .815, "Cone", .24, .05)
    # the curve ran outwards and down in (x, z); turned a quarter it hangs beside the head: outwards is y, across is x
    q.V = np.c_[-q.V[:, 1], q.V[:, 0], q.V[:, 2]]; q.V = q.V + np.array(EARS)
    c.add(q, node="spin_earL", pivot=EARS); c.add(q.flipy(), node="spin_earR", pivot=(EARS[0], -EARS[1], EARS[2]))
    interior(c, .16, .56, .53, seat_mat="Seat", w=.33, dash_x=.88, dash_z=.955, dash_len=.22); c.add(rear_seat(-.98, .62, .56, back=.46, heads=(.32, -.32), hero=hero))
    # ---- bones for door handles, mirrors, wipers, the tag on the collar
    for x, z in ((.165, .770), (-1.255, .880)):
        yb = B.y_at(x, z); c.add2(bone(.135, .0150, "Chrome", hero).move(x, yb + .020, z), box(x - .045, yb + .008, z, .014, .024, .012, "Chrome", 0), box(x + .045, yb + .008, z, .014, .024, .012, "Chrome", 0))
    c.add2(pt.mirror_stalk(.930, .860, 1.105, .075, .150, .100, (.905, .690, 1.035), "Chrome", hero, .034))
    ty, tz = B.y_at(cx, .605), .600
    for s in (1, -1):
        c.add(tube(np.c_[np.full(16, cx), ty + .020 + .012 * np.cos(np.linspace(0, 2 * np.pi, 16, endpoint=False)), tz + .082 + .016 * np.sin(np.linspace(0, 2 * np.pi, 16, endpoint=False))] * [1, s, 1], .0030, 6 if hero else 3, "Brass", True), lathe([(0, -.0035), (.066, -.0035), (.068, 0), (.066, .0035), (0, .0035)], N, "y", "Brass").move(cx, s * (ty + .024), tz))
        if hero:
            u = .0285; c.add(*[prism(o + [0, -.004], "y", ty + u - .001, ty + u + .0006, "Gap").scale(1, s, 1).move(cx, 0, tz) for o in paw(.026, 14)])
            wd = join(arc_text_("KRUMMBEIN", .052, .0135, 90), arc_text_("DACHSLOH", .052, .0135, -90)); wd = wd if s < 0 else wd.rot("z", 180); c.add(wd.move(cx, s * (ty + u + .0004), tz))
    lie = math.atan2(B.y_at(cx, .455) - B.y_at(cx, .365), .09); yb = B.y_at(cx, .41)  # the buckle lies on the curve of the belly
    for s in (1, -1):
        for q in (bevel(cut(box(0, 0, 0, .138, .010, .092, "Brass"), box(0, 0, 0, .106, .03, .060, "Brass")), .003, 1), box(0, .003, -.012, .011, .010, .078, "Brass", 0)):
            c.add(q.scale(1, s, 1).rot("x", -s * math.degrees(lie)).move(cx, s * (yb + .013 * math.cos(lie)), .41 - .013 * math.sin(lie)))
    if hero:
        for y0, y1 in ((.40, .05), (-.03, -.38)):
            c.add(tube([(x, y, B.z_at(x, y) + .012) for x, y in zip(np.linspace(1.200, 1.165, 9), np.linspace(y0, y1, 9))], .0056, 6, "Trim"))
    # ---- exhaust: on the left. It was discussed
    c.add(tailpipe(-2.86, .315, .300, .027, .16, "Chrome", hero), tailpipe(-2.86, .235, .300, .027, .16, "Chrome", hero))
    # ---- wheels: steel, with the bowl for a hub cap
    rk = dict(style="round", n=8, dish=.022, center=.0, lip=.014, bolts=None, mat="Rim", spoke_w=1.0); tk = dict(letters="herro", size=.86, bold=.0022, track=.86, far=True)
    c.wheels(dict(R=R, W=.215, rim_r=RIM, rim_kw=rk, tyre_kw=tk), dict(R=R, W=.225, rim_r=RIM, rim_kw=rk, tyre_kw=tk))
    for tag, w in (("F", .215), ("R", .225)):
        y = w / 2 - .012; c.add(lathe([(0, y - .010), (.108, y - .010), (.112, y - .004), (.090, y + .030), (.084, y + .032), (.076, y + .012), (0, y + .010)], N, "y", "Chrome"), node="wheel_" + tag)
        if hero:
            c.add(*[prism(o + [0, -.006], "y", y + .0098, y + .0108, "Gap") for o in paw(.040, 14)], node="wheel_" + tag)
    return sober(c)
