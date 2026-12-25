"""Zgraggen Foehn: a mid-engined car by a maker of tunnel ventilators. No wing. Everything round is a ring, and the largest one is a fan."""
from kit.car import *
from kit.trim import end_path
from kit import parts as pt

WB = 2.66
FX, RX = 1.33, -1.33
RF, RR = .342, .358
FAN = (-2.115, .712)        # where the fan turns: x, z
FR = .222                   # its radius
META = dict(id="foehn", len=4.50, w=1.99, h=1.14, mid=.03, wb=WB,
            axles=[dict(x=FX, y=.806, r=RF, w=.255, kit="F", steer=True), dict(x=RX, y=.808, r=RR, w=.330, kit="R")],
            exhaust=[[-2.20, .375, .470]], head=[[1.95, .70, .62]], tail=[[-2.12, .70, .668]], eye=[.02, .34, .925],
            spins=[dict(node="spin_fan", pivot=[FAN[0], 0, FAN[1]], axis="x", kind="fan", r=[.068, FR - .006])], lid=True, fan=[FAN[0] - .12, 0, FAN[1]])


def ell(cx, cy, rx, ry, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[cx + rx * np.cos(a), cy + ry * np.sin(a)]


def pill(y0, y1, z, r, n=12):
    """A slot with round ends, given in (y, z)."""
    a = np.linspace(-np.pi / 2, np.pi / 2, n)
    return np.vstack([np.c_[y1 + r * np.cos(a), z + r * np.sin(a)], np.c_[y0 - r * np.cos(a), z - r * np.sin(a)]])


def capsule(p, q, r, n=10):
    """The same between any two points."""
    p, q = np.array(p, float), np.array(q, float); t = math.atan2(*(q - p)[::-1]); a = np.linspace(-np.pi / 2, np.pi / 2, n)
    return np.vstack([q + r * np.c_[np.cos(a + t), np.sin(a + t)], p - r * np.c_[np.cos(a + t), np.sin(a + t)]])


def fan(hero):
    """Eleven twisted blades on a polished boss, axis along x, about the origin. Air leaves towards -x."""
    n = 11; out = []; m = 7 if hero else 3; r0, r1 = .058, FR - .007
    for i in range(n):
        rings = []
        for t in np.linspace(0, 1, m):
            r = r0 + (r1 - r0) * t; pitch = math.radians(62 - 34 * t); ch = .066 + .040 * t - .022 * t * t; th = .0075 - .0045 * t; lean = .34 * t * t
            sec = [(-.5, 0), (-.25, .55), (.10, .65), (.5, 0), (.10, -.10), (-.25, -.05)] if hero else [(-.5, 0), (0, .6), (.5, 0), (0, -.1)]
            ring = []
            for u, v in sec:
                a, b = u * ch, v * th * 2 + .010 * (1 - 4 * u * u)
                x = -(a * math.cos(pitch) + b * math.sin(pitch)); s = a * math.sin(pitch) - b * math.cos(pitch); q = 2 * math.pi * i / n + lean + s / r
                ring.append((x, r * math.cos(q), r * math.sin(q)))
            rings.append(ring)
        out.append(skin(rings, "Rim"))
    k = 40 if hero else 14
    out.append(lathe([(0, .055), (.052, .050), (.063, .035), (.064, -.030), (.056, -.062), (.040, -.088), (.020, -.102), (0, -.106)], k, "x", "Chrome"))
    out.append(lathe([(.0635, -.012), (.0665, -.012), (.0665, -.026), (.0635, -.026)], k, "x", "Accent"))
    out.append(lathe([(r1 - .001, .024), (r1 + .003, .024), (r1 + .003, -.026), (r1 - .001, -.026)], k, "x", "Rim"))  # the blades are tied at their tips
    return join(*out)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.20, .52, .50), .35, .30, 1, {}), "Paint2": ((.014, .015, .017), 0, .22, 1, {}), "Rim": ((.66, .67, .69), 1, .20, 0, {}), "Rim2": (.05, .05, .055), "Seat": (.42, .035, .025), "Accent": (.72, .012, .010), "Caliper": ((.62, .012, .010), 0, .3, 1, {})}
    nu = (28, 84, 16) if hero else (8, 24, 5); ns, nc = (5, 7) if hero else (2, 2); N = 48 if hero else 16
    # ---- body: four round wings and two valleys that run back to the fan
    zc = [(2.26, .385), (2.08, .470), (1.7, .565), (1.3, .650), (1.0, .710), (.6, .770), (-.4, .785), (-.95, .735), (-1.40, .668), (-1.75, .700), (-1.98, .775), (-2.10, .800)]
    B = Loft(2.26, -2.10, [
        dict(y=0, z=zc, r=.5),
        dict(y=[(2.26, .34), (1.5, .37), (.6, .50), (-.5, .47), (-1.2, .40), (-2.10, .37)], z=[(a, b - .006) for a, b in zc], r=.42),
        dict(y=[(2.26, .62), (1.8, .685), (1.33, .715), (.6, .725), (-.4, .700), (-1.33, .765), (-2.10, .73)], z=[(2.26, .395), (2.13, .525), (1.88, .690), (1.5, .800), (1.22, .815), (.8, .765), (.3, .705), (-.3, .725), (-.85, .850), (-1.33, .925), (-1.7, .905), (-2.10, .850)], r=.46),
        dict(y=[(2.26, .84), (1.8, .905), (1.33, .925), (.6, .865), (-.3, .862), (-1.15, .960), (-2.10, .915)], z=[(2.26, .355), (2.08, .490), (1.7, .675), (1.3, .745), (.7, .640), (0, .590), (-.6, .690), (-1.3, .835), (-2.10, .765)], r=.48),
        dict(y=[(2.26, .88), (1.7, .945), (1.2, .955), (.45, .868), (-.3, .880), (-1.2, .985), (-2.10, .935)], z=[(2.26, .27), (1.4, .455), (.4, .420), (-.4, .430), (-1.3, .555), (-2.10, .590)], r=.40),
        dict(y=[(2.26, .87), (1.4, .945), (.4, .915), (-.4, .920), (-1.35, .965), (-2.10, .885)], z=[(2.26, .150), (1.4, .205), (0, .195), (-1.3, .245), (-2.10, .400)], r=.28),
        dict(y=[(2.26, .83), (1.4, .91), (0, .90), (-1.35, .91), (-2.10, .84)], z=[(2.26, .105), (0, .100), (-1.4, .13), (-2.10, .320)], r=.2),
        dict(y=0, z=[(2.26, .105), (0, .100), (-1.4, .13), (-2.10, .320)], r=.1)],
        front=dict(d=.70, p=2.55, prof=[(.05, .03), (.15, .008), (.26, .0), (.38, .04), (.52, .15), (.8, .40)], blend=1.2),
        rear=dict(d=.26, p=3.9, prof=[(.25, .12), (.42, .035), (.58, .005), (.70, .0), (.85, .03), (.95, .06)], blend=.5),
        flares=[dict(x=FX, z=RF, r=.383, a=.016, w=.10, zmax=.80, box=.4), dict(x=RX, z=RR, r=.400, a=.016, w=.12, zmax=.88, box=.4)], nu=nu, ns=ns, nc=nc)
    # ---- canopy and spine: a drop that ends as a tube exactly the size of the fan
    F0, RO = FAN[1], FR + .030; cs = lambda d: (RO * math.sin(math.radians(d)), F0 + RO * math.cos(math.radians(d))); xe = -1.98
    zr = [(1.12, .930), (.86, 1.015), (.36, 1.122), (-.22, 1.135), (-.85, 1.075), (-1.45, 1.000), (xe, F0 + RO)]
    G = Loft(1.16, xe, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.16, .38), (.2, .41), (-.7, .32), (-1.4, .17), (xe, cs(27)[0])], z=[(a, b - .012) for a, b in zr[:-1]] + [(xe, cs(27)[1])], r=.5),
        dict(y=[(1.16, .59), (.2, .580), (-.7, .47), (-1.4, .275), (xe, cs(60)[0])], z=[(1.12, .885), (.86, .950), (.36, 1.035), (-.22, 1.045), (-.85, .985), (-1.45, .895), (xe, cs(60)[1])], r=.45),
        dict(y=[(1.16, .755), (.2, .752), (-.7, .620), (-1.4, .335), (xe, RO)], z=[(1.12, .70), (-.7, .70), (xe, F0)], r=.36),
        dict(y=[(1.16, .74), (.2, .74), (-.7, .60), (-1.4, .29), (xe, cs(120)[0])], z=[(1.12, .52), (-.7, .52), (xe, cs(120)[1])], r=.3),
        dict(y=0, z=[(1.12, .50), (-.7, .50), (xe, F0 - RO)], r=.4)],
        front=dict(d=.74, p=2.15, prof=[(.5, -.12), (.70, .02), (.9, .40), (1.02, .73), (1.14, 1.05)]), rear=dict(d=.02, p=6, prof=[(.4, 0), (1.2, 0)]), nu=(nu[0] - 4 if hero else 8, 52 if hero else 16, 3), ns=ns, nc=nc)
    ws = rpoly([(-.715, .755, .05), (-.520, 1.020, .08), (-.30, 1.080, .08), (.30, 1.080, .08), (.520, 1.020, .08), (.715, .755, .05)], 6)
    dw = rpoly([(.60, .770, .03), (.14, 1.010, .10), (-.30, 1.030, .10), (-.98, .845, .035), (-.62, .770, .05)], 8)
    bore = lathe([(0, -3), (FR + .004, -3), (FR + .004, FAN[0] + .22), (0, FAN[0] + .22)], N, "x", "Gap").move(0, 0, F0)
    extra = [bore]
    if hero:
        dg = rpoly([(.74, .60), (.70, .745, .03), (.12, 1.045, .10), (-.34, 1.066, .06), (-.56, .90, .10), (-.62, .60)], 6)
        extra += groove(dg, .005, "y", .40, 1.2)
        for k in range(6):  # the engine breathes through the spine
            x = -.86 - k * .115; w = .185 - k * .012; extra.append(cut(prism(capsule((x, -w), (x, w), .013, 6), "z", .8, 1.4, "Gap"), G.solid(.03, "Gap")))
    glasshouse(c, G, [(ws, "x", -.02, 1.8, False), (dw, "y", .30, 1.2, True)], mat="Paint2", extra=extra, frame=0)
    # ---- body cuts
    body = arches(arches(B.solid(0, "Paint"), hero, [(FX, RF, .383)], .68), hero, [(RX, RR, .400)], .54)
    body = cut(body, bevel(box(.02, 0, .44, 1.80, 1.28, .42, "Interior"), .05, 2), bore, inter(G.solid(.022, "Interior"), box(.10, 0, .85, 2.1, 1.7, .62, "Interior")), inter(G.solid(.030, "Liner"), box(-1.3, 0, .8, 1.35, 1.6, .8, "Liner")))
    if hero:
        door = rpoly([(.80, .235, .06), (.90, .50, .10), (.76, .70, .06), (.60, .95), (-.62, .95), (-.46, .66, .08), (-.36, .235, .06)], 6)
        below = prism(np.array([(-3, 0), (3, 0), (3, .92), (-3, .92)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, below) for g in groove(door, .006, "y", .68, 1.4)])
        body = cut(body, seam([(1.042, -.52), (1.075, -.40), (1.11, 0), (1.075, .40), (1.042, .52)], .006, "z", .4, 1.4, B))
        for s in (1, -1):
            body = cut(body, seam([(1.044, s * .52), (1.60, s * .45), (2.02, s * .36), (2.6, s * .30)], .005, "z", .4, 1.4, B), seam([(-.74, s * .70), (-.92, s * .61), (-1.5, s * .59), (-2.4, s * .60)], .005, "z", .4, 1.4, B))
            for k in range(7):  # louvres on the floor of each valley
                x = -.93 - k * .115; y0, y1 = s * (.40 - .018 * k), s * .545; body = cut(body, B.pocket(prism(capsule((x, y0), (x - .02, y1), .016, 6), "z", .4, 1.4), .030, "Trim", "Gap"))
    # ---- lamps: one ring each, looking forwards, up a little and out a little
    lx, ly = 1.905, .705; lz = B.z_at(lx, ly)
    for s in (1, -1):
        disc = lambda r, lo=-.16, hi=.16, m="Cut": prism(circle(0, 0, r, N), "x", lo, hi, m).rot("y", -47).rot("z", s * 13).move(lx, s * ly, lz)
        body = cut(body, B.pocket(disc(.112), .042, "Gloss", "Gloss"))
        c.add(B.sheet(.012, disc(.102), minus=[disc(.080, -.2, .2)], mat="Drl"))
        c.add(B.sheet(.026, disc(.046), mat="Head"), B.sheet(.022, disc(.057), minus=[disc(.046, -.2, .2)], mat="Chrome"), B.sheet(.0025, disc(.1115), mat="Lens"))
    # ---- nose: one slot, ruled straight, round at both ends
    def core(z, d, front=True):  # what is left standing behind a slot: the plan of the car at that height, d further in
        ys = np.linspace(-.90, .90, 41); sg = 1 if front else -1; xs = [(B.x_at(y, z, front) or sg * 1.6) - sg * d for y in ys]
        return prism(np.array([(sg * .2, -.90), *zip(xs, ys), (sg * .2, .90)]), "z", 0, 1.2)
    mo = prism(pill(-.55, .55, .232, .060), "x", 1.2, 3, "Carbon"); body = cut(body, cut(mo, core(.232, .10).mat("Mesh")))
    c.add(inter(prism(np.array([(-.7, .2285), (.7, .2285), (.7, .2355), (-.7, .2355)]), "x", 1.2, 3, "Metal"), cut(core(.232, .018).mat("Metal"), core(.232, .034).mat("Metal"))))
    # ---- flanks: out behind the front wheel, in before the back one, both lying in one hollow
    K = 14 if hero else 5; fl = side(capsule((-.655, .385), (-.800, .640), .088, K), .55); fv = side(capsule((.838, .345), (.812, .530), .034, K), .6)
    for t, d in ((fl, .12), (fv, .06)):
        body = cut(body, B.pocket(t, d, "Carbon", "Gap"), B.pocket(t.flipy(), d, "Carbon", "Gap"))
    if hero:
        c.add2(B.sheet(.0025, side(capsule((-.655, .385), (-.800, .640), .0935, K), .55), minus=[side(capsule((-.655, .385), (-.800, .640), .0865, K), .5)], mat="Metal"))
    # ---- tail: a second slot, with a lamp in either end and the fan through the middle
    TZ, TR, TY = .668, .088, .700
    tc = prism(pill(-TY, TY, TZ, TR, 20 if hero else 8), "x", -3.2, -1.80); body = cut(body, cut(tc.mat("Gloss"), core(TZ, .045, False).mat("Trim")))
    k = 44 if hero else 14
    for s in (1, -1):
        x = B.x_at(s * TY, TZ, False); yaw = -s * math.degrees(math.atan2(B.x_at(s * (TY + .05), TZ, False) - B.x_at(s * (TY - .05), TZ, False), .10)) * -1
        R_ = lambda r0, r1, a, b, m: lathe([(r0, a), (r1, a), (r1, b), (r0, b)], k, "x", m)
        lamp = join(R_(.050, .070, .030, .004, "Tail"), R_(.070, .074, .034, .000, "Chrome"), R_(.0, .034, .034, .014, "Reverse"), R_(.034, .038, .036, .008, "Chrome"), R_(.040, .048, .034, .018, "Amber"))
        c.add(lamp.rot("z", yaw if abs(yaw) < 40 else 0).move(x, s * TY, TZ))
    # the ring round the fan
    c.add(lathe([(FR + .003, .165), (RO - .002, .165), (RO + .004, .10), (RO + .008, -.045), (RO + .004, -.062), (FR + .014, -.064), (FR + .004, -.050)], N * 2 if hero else 20, "x", "Paint2").move(FAN[0], 0, F0))
    c.add(lathe([(FR + .0135, -.060), (RO + .0045, -.058), (RO + .001, -.0695), (FR + .017, -.0695)], N * 2 if hero else 20, "x", "Rim").move(FAN[0], 0, F0))
    for a in range(5):  # fixed vanes in front of it, which nobody will see
        q = math.radians(18 + a * 72); c.add(tube([(FAN[0] + .13, .02 * math.cos(q), F0 + .02 * math.sin(q)), (FAN[0] + .13, FR * math.cos(q), F0 + FR * math.sin(q))], .008, 6, "Metal"))
    c.add(fan(hero).move(FAN[0], 0, F0), node="spin_fan", pivot=(FAN[0], 0, F0))
    for s in (1, -1):
        c.add(pt.exhaust(-2.105, s * .375, .470, .050, .20, "Metal", hero), lathe([(.050, -.092), (.058, -.090), (.058, .02), (.050, .02)], N, "x", "Trim").move(-2.105, s * .375, .470))
        body = cut(body, cyl((-2.2, s * .375, .470), .057, .50, "x", N, "Gap"))
    c.add(box(B.x_at(0, .365, False) - .004, 0, .372, .012, .345, .098, "Plate"))
    if hero:
        for s, w in ((1, "ZGRAGGEN"), (-1, "FÖHN")):
            y = s * (.468 if s > 0 else .462); t = text(w, .043, .0015, "Chrome", bold=.0005).rot("z", -90); t = t.move(0, y, TZ); t.V[:, 0] += [B.x_at(q, TZ, False) + .0435 for q in t.V[:, 1]]; c.add(t)
    a, b = split(body, prism(np.array([(-3, -.1), (3, -.1), (3, .155), (1.9, .150), (-1.70, .19), (-1.95, .400), (-3, .425)]), "y", -2, 2), to="Carbon"); c.add(a, b)
    # ---- the skirt: air is to come from in front and leave through the fan, and from nowhere else
    P, M_ = end_path(B, .150, 1.50, True, 61 if hero else 17); w_ = .036 * np.clip(np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / (len(P) * .16), .1, 1)[:, None]; Q = P + M_ * w_
    c.add(bevel(prism(np.vstack([Q, [(1.50, Q[-1, 1] + .06), (1.50, Q[0, 1] - .06)]]), "z", .078, .100, "Carbon"), .005, 2))
    c.add2(bevel(prism(rpoly([(.90, .80), (.86, .935, .05), (-.86, .955, .05), (-.90, .80)], 5), "z", .072, .104, "Carbon"), .006, 2))
    dif = prism(rpoly([(-1.70, .115), (-1.985, .270, .02), (-1.985, .320, .02), (-1.70, .17)], 2), "y", -.70, .70, "Carbon"); c.add(dif)
    for y in np.linspace(-.66, .66, 7 if hero else 5):
        c.add(prism(rpoly([(-1.72, .118), (-2.00, .165, .05), (-2.00, .330, .02), (-1.72, .17)], 3), "y", y - .005, y + .005, "Carbon"))
    c.add2(pt.mirror_stalk(.62, .905, .850, .10, .155, .066, (.62, .75, .765), "Paint2", hero, .028))
    if hero:
        c.add(tube([(G.x_at(y, .785 + .012 * k) + .010, y, .785 + .012 * k) for k, y in enumerate(np.linspace(-.10, .48, 8))], .006, 6, "Trim"))
        x = 2.02; z = B.z_at(x, 0); sl = math.degrees(math.atan2(B.z_at(x - .03, 0) - B.z_at(x + .03, 0), .06))
        c.add(lathe([(.0215, -.002), (.0300, -.002), (.0300, .004), (.0285, .0065), (.0230, .0065), (.0215, .004)], 40, "z", "Accent").rot("y", sl).move(x, 0, z))  # the badge is a ring
        c.add(B.sheet(-.0010, prism(ell(-1.02, -.80, .046, .046, 36), "z", .6, 1.2), minus=[prism(ell(-1.02, -.80, .039, .039, 36), "z", .5, 1.3)], mat="Rim"))  # fuel
    c.add(box(.1, 0, .13, 3.0, 1.36, .05, "Liner"))
    interior(c, .05, .285, .50, seat_mat="Seat", w=.33, dash_x=.70, dash_z=.70, dash_len=.30)
    rk = dict(style="turbo", n=13, dish=.030, center=-.018, lip=.010, bolts=0, mat="Rim")
    c.wheels(dict(R=RF, W=.255, rim_r=.262, rim_kw=rk, tyre_kw=dict(tread="slick", letters=None)), dict(R=RR, W=.330, rim_r=.270, rim_kw={**rk, "dish": .045}, tyre_kw=dict(tread="slick", letters=None)))
    return c
