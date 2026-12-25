"""Control points for each circuit: (x, y, z, half width)."""
from .common import Track

W = 6.4
KIEFERNRING = [
    (-330, -232, 1, 7.2), (-220, -236, 0, 7.4), (-100, -238, 0, 7.6), (20, -238, 1, 7.6), (140, -238, 3, 7.4), (250, -238, 6, 7.0),
    (340, -238, 9, 6.8), (408, -232, 12, W), (446, -204, 14, W), (456, -156, 16, W), (452, -80, 19, W), (446, -4, 22, W),   # Kohler: braking left, then climb
    (438, 74, 25, W), (468, 150, 28, W), (530, 214, 31, W), (562, 296, 34, W),                                                   # Kuppe: right kink over the crest
    (574, 364, 36, W), (570, 412, 36.5, W), (538, 436, 36.5, W), (502, 424, 36, W), (486, 380, 35, W), (468, 318, 32, W), (420, 254, 29, W),   # Eulennest: hairpin
    (350, 190, 25, W), (262, 172, 20, W), (206, 236, 17, W), (184, 330, 15, W), (108, 396, 13, W),                               # downhill esses
    (4, 398, 12, W), (-72, 372, 12, W), (-108, 312, 11.5, W), (-112, 236, 10, W), (-110, 150, 6.5, W), (-122, 66, 2, W),            # long left then the plunge
    (-164, 8, -2.5, W), (-218, -14, -4.5, W), (-290, -18, -5, W), (-362, 4, -4, W),                                             # Senke: right in the dip
    (-440, 26, -2, W), (-516, 2, 0, W), (-552, -74, 2, W), (-530, -158, 3, W), (-448, -214, 2, 6.8),                               # Karussell
]
C = 7.0
YORUGAWA = [
    (-380, -332, 2, 8), (-280, -332, 2, 8), (-160, -332, 2, 8), (-20, -332, 2, 8), (120, -332, 2, 8), (250, -332, 2, 8), (346, -332, 2, 7.4),   # harbour boulevard
    (400, -326, 2, C), (424, -300, 2, C), (430, -250, 2, C), (428, -160, 3, C), (424, -84, 5, C),                                                # 90 left
    (416, -38, 6, C), (386, -16, 6.5, C), (310, -14, 7, C), (232, -14, 7, C), (194, -26, 7, C), (180, -64, 7, C), (178, -128, 6, C),             # market right-left
    (174, -188, 5, C), (156, -222, 5, C), (124, -232, 5, C), (98, -210, 5, C), (92, -160, 5.5, C), (92, -80, 7, C), (90, 10, 8, C), (90, 84, 8.2, C),   # river hairpin
    (102, 136, 8.2, C), (142, 164, 8.2, C), (222, 170, 8.4, C), (318, 170, 10.2, C), (400, 186, 12.6, C), (444, 236, 14.8, C), (436, 306, 16.6, C), (374, 348, 17.6, 7.6),  # on-ramp
    (250, 356, 18, 8.4), (120, 356, 18, 8.4), (-20, 354, 18, 8.4), (-170, 344, 18, 8.4), (-310, 320, 18, 8.4),                                      # expressway
    (-430, 270, 17.4, 8), (-508, 176, 15, C), (-512, 74, 11.4, C), (-466, -6, 8, C), (-440, -84, 5.4, C), (-478, -164, 4, C),
    (-522, -222, 3, C), (-536, -274, 2.4, C), (-520, -316, 2, C), (-472, -332, 2, 7.6),                                                          # sweep down to the bay
]


M = 5.9
SANNITA = [
    (-330, -250, 3.6, 7.2), (-250, -250, 3, 7.4), (-130, -250, 3, 7.6), (0, -250, 3, 7.6), (120, -250, 3, 7.4), (230, -250, 3, 7.0), (306, -249, 3, 6.8),   # the seafront
    (352, -240, 3, 6.6), (372, -206, 3.2, 6.4), (370, -150, 4.2, 6.2), (366, -92, 5.6, 6.2), (366, -44, 7, 6.4),                          # Porta Marina: left, under the gate
    (380, -14, 8, 6.6), (418, -6, 9, 6.6), (452, 16, 10.4, 6.4), (474, 54, 13, 6.2), (520, 78, 16.6, M), (590, 74, 21.6, M), (650, 74, 26, M),   # Piazza: right round the church, left, right, out of town
    (694, 86, 29, 6.2), (712, 114, 31.4, 6.4), (694, 142, 33.8, 6.2), (640, 152, 37.4, M), (566, 138, 42.4, M), (494, 134, 47.2, M),       # first tornante
    (440, 146, 50.8, 6.2), (420, 174, 53.2, 6.4), (438, 202, 55.6, 6.2), (492, 212, 59.2, M), (566, 214, 64.2, M), (634, 230, 68.8, M),     # second
    (680, 250, 71.8, 6.2), (694, 280, 74, 6.4), (672, 308, 76.2, 6.2), (612, 314, 79, M), (536, 296, 81.6, M), (456, 266, 83.6, M),           # third
    (376, 262, 85, M), (308, 298, 85.8, M), (244, 346, 86.2, M), (164, 368, 86.4, M), (82, 356, 86.4, M), (20, 306, 86, M),                  # corniche: round the spur, back into the gorge, viaduct
    (-36, 250, 85, M), (-112, 226, 83.6, M), (-186, 246, 81.8, M), (-256, 268, 79.8, M), (-326, 250, 77.4, M), (-374, 194, 74, M),            # Belvedere, left-right-left along the cliff
    (-384, 118, 69.6, M), (-370, 44, 65, M), (-384, -30, 60, M), (-434, -82, 55, M), (-460, -136, 51, M),                                  # the gallery
    (-520, -172, 46, M), (-596, -176, 40.6, M), (-660, -186, 36, 6.2), (-704, -212, 32.4, 6.4), (-712, -252, 29.6, 6.4), (-682, -282, 27, 6.2),   # lighthouse
    (-622, -286, 23.4, M), (-560, -306, 19.2, M), (-496, -300, 14.4, M), (-440, -264, 9.8, M), (-388, -250, 6, 6.6),                         # down to the beach
]

F = 6.1
STILLWALD = [
    (-36, -254, 2.9, 7.3), (-110, -250, 3.2, 7.6), (-210, -250, 3.5, 7.6), (-310, -250, 3.9, 7.2), (-398, -247, 4.5, 6.8),   # the lakefront, heading west
    (-456, -230, 5.4, 6.6), (-484, -186, 6.8, 6.4), (-480, -132, 8.8, 6.2), (-448, -82, 11.2, F), (-440, -26, 14.4, F), (-474, 30, 18.2, F), (-506, 90, 22.4, F),   # Kirchplatz: right; between the chalets
    (-494, 152, 26.8, F), (-440, 188, 31.2, F), (-360, 196, 36.4, F), (-282, 190, 41.6, F),                                                                       # right, into the forest
    (-226, 194, 45.4, 6.4), (-194, 222, 48.0, 6.6), (-212, 256, 50.6, 6.4), (-268, 268, 54.4, F), (-344, 272, 59.6, F), (-416, 280, 64.6, F),                        # Erste Kehre: left
    (-464, 298, 67.8, 6.4), (-480, 334, 70.4, 6.6), (-452, 366, 73.0, 6.4), (-392, 374, 76.2, F), (-306, 360, 80.0, F), (-220, 344, 83.0, F),                      # Zweite Kehre: right
    (-136, 344, 85.4, F), (-52, 366, 87.4, F), (36, 394, 89.0, 6.3), (128, 404, 90.0, 6.3), (212, 384, 90.2, F),                                                  # under the viaduct, over the meadow
    (276, 332, 89.4, 5.8), (326, 270, 88.0, 5.6), (376, 208, 86.0, 5.6), (424, 152, 83.2, F),                                                                    # Holzbruecke
    (480, 122, 79.4, 6.3), (533, 106, 76.0, 6.6), (571, 75, 72.4, 6.8), (579, 22, 67.8, 6.8), (546, -21, 63.0, 6.6), (496, -44, 57.4, F), (458, -88, 51.0, F), (480, -142, 44.4, F),               # Schlittelweg: the sledge run
    (548, -166, 37.0, F), (620, -178, 29.8, F), (668, -220, 22.6, F), (672, -280, 15.4, F), (636, -334, 8.4, F), (578, -364, 3.4, 6.6),
    (506, -376, .8, 7.4), (424, -382, .42, 7.8), (336, -386, .42, 8.0), (250, -386, .42, 8.0), (168, -380, .42, 8.0), (104, -360, .7, 7.6),                        # the lake
    (66, -318, 1.5, 6.8), (24, -276, 2.4, 6.8),                                                                                                                   # Bootshaus: right, left, and home
]


def corners(P, step=9.):
    """Straights joined by arcs: P = (x, y, radius) per corner, or ("arc", cx, cy, r, from, to) in degrees. Evenly spaced points, a corner point for every bend."""
    from math import atan2, cos, sin, tan, radians, hypot, pi, ceil
    seg = []; n = len(P)
    pt = lambda k, end: P[k % n][:2] if P[k % n][0] != "arc" else tuple(P[k % n][1 + i] + P[k % n][3] * f(radians(P[k % n][4 + end])) for i, f in enumerate((cos, sin)))
    for k in range(n):
        c = P[k]
        if c[0] == "arc":
            _, cx, cy, r, a, b = c; m = max(2, ceil(abs(radians(b - a)) * r / step)); seg.append([(cx + r * cos(radians(a + (b - a) * i / m)), cy + r * sin(radians(a + (b - a) * i / m))) for i in range(m + 1)]); continue
        x, y, r = c; a, b = pt(k - 1, 1), pt(k + 1, 0); u = (a[0] - x, a[1] - y); v = (b[0] - x, b[1] - y); lu, lv = hypot(*u), hypot(*v); u = (u[0] / lu, u[1] / lu); v = (v[0] / lv, v[1] / lv)
        th = atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]); t = r / tan(abs(th) / 2); h = r / sin(abs(th) / 2); w = (u[0] + v[0], u[1] + v[1]); lw = hypot(*w); o = (x + w[0] / lw * h, y + w[1] / lw * h)
        if P[k - 1][0] != "arc": assert t < lu + 1e-6, ("corner too close to the one before", c)
        s0 = (x + u[0] * t, y + u[1] * t); a0 = atan2(s0[1] - o[1], s0[0] - o[0]); sw = (pi - abs(th)) * (1 if th < 0 else -1); m = max(2, ceil(abs(sw) * r / step)); seg.append([(o[0] + r * cos(a0 + sw * i / m), o[1] + r * sin(a0 + sw * i / m)) for i in range(m + 1)])
    out = []
    for k in range(n):
        out += seg[k]; a, b = seg[k][-1], seg[(k + 1) % n][0]; e = seg[k][-2]; assert (b[0] - a[0]) * (a[0] - e[0]) + (b[1] - a[1]) * (a[1] - e[1]) > 0, ("corners overlap after", P[k])
        d = hypot(b[0] - a[0], b[1] - a[1]); m = max(1, round(d / step)); out += [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(1, m)]
    return out


# Bir Tharwan, under one roof. Floors: cistern -9, ground 0, gallery +9, high road +18.
THARWAN = [
    (372, -205, 46),                                   # 1 Al-Bab: hard left at the end of the straight
    (376, -34, 54),                                    # 2 and left again, down under the lake
    (150, -26, 180), (20, -70, 210), (-120, -28, 210), (-240, -50, 170),   # Al-Khazzan: the cistern, flat out between the columns
    (-356, -14, 48),                                   # 3 right, and up
    (-350, 196, 60),                                   # 4 right again, banked, along the glass
    (-188, 218, 190), (-92, 182, 104), (8, 218, 104), (110, 196, 210),     # 5, 6 As-Sarab: a kink nobody sees until it is there
    ("arc", 240, 122, 60, 96, -352),                   # 7 Al-Lawlab: the spiral, once round and a quarter, banked
    (304, 10, 50),                                     # 8 out of the spiral, right, over the way down
    (172, -56, 66), (62, 66, 60), (-66, -120, 66), (-166, 70, 60),         # 9 to 12 the arabesque: over the lake, over the garden
    (-290, 62, 42), (-280, -126, 40),                  # 13, 14 the balcony: left, left, and down
    (-180, -124, 60), (-112, -36, 60), (-12, -50, 74), (46, -134, 52), (116, -90, 52),     # 15, 16 the garden, underneath it all
    (196, -90, 27.5), (188, -148, 27.5),               # 17 the well: right, all the way round
    (50, -148, 120), (-80, -258, 100),                 # 18 up and over the start
    (-366, -258, 26), (-362, -205, 26),                # 19 the last right
]


A = 6.2
VAUFAGNE = [
    (330, -300, 8.6, 7.2), (240, -300, 8.4, 7.6), (120, -300, 8.2, 7.6), (0, -300, 8.0, 7.6), (-120, -300, 8.0, 7.6), (-230, -300, 8.2, 7.4), (-318, -299, 8.8, 7.0),   # along the river, under the white cliffs
    (-392, -297, 9.7, 6.9), (-428, -284, 10.3, 6.8), (-436, -248, 11.1, 6.6), (-416, -208, 12.3, 6.2),                                       # La Fontaine: right, round the spring
    (-398, -158, 14.2, 6.0), (-410, -100, 14.8, 6.0), (-452, -58, 13.2, 6.0),                                     # the village street, over the hump by the church
    (-512, -44, 9.6, 6.2), (-566, -40, 7.4, 6.4), (-614, -20, 8.6, 6.4),                                          # down to the mill bridge
    (-642, 30, 14.6, 6.4), (-634, 92, 25.0, 6.4), (-600, 146, 36.6, 6.4), (-592, 208, 47.6, 6.4), (-616, 270, 56.8, 6.4),   # Les Vepres: right, left, and nothing but sky
    (-610, 338, 63.6, 6.4), (-552, 396, 69.4, 6.4), (-456, 428, 75.8, 6.6),
    (-340, 440, 82.6, 6.8), (-210, 444, 89.6, 6.8), (-80, 446, 95.6, 6.8), (50, 446, 100.4, 6.8), (150, 442, 103.4, 6.6),    # L'Allee: beeches, seven hundred metres of them
    (222, 418, 105.4, 6.4), (252, 360, 107.0, 6.4), (276, 296, 108.2, 6.4), (340, 262, 109.2, 6.4),              # out on the moor: right, left
    (424, 274, 110.2, 6.4), (506, 318, 111.6, 6.4), (596, 344, 112.8, 6.4), (690, 334, 113.4, 6.4), (764, 280, 113.0, 6.4), (786, 196, 111.2, 6.4), (752, 116, 107.4, 6.4),   # the Baraque: one long right, by feel
    (676, 66, 101.8, A), (586, 62, 95.6, A), (506, 96, 89.8, A), (424, 118, 84.0, A), (350, 92, 78.6, A), (282, 50, 73.2, A),              # Les Chevreuils: down through the wood
    (206, 34, 67.6, 6.4), (150, 0, 63.4, 6.6), (156, -50, 59.6, 6.6), (214, -72, 55.6, 6.4),                      # La Carriere: hairpin on the quarry floor
    (300, -70, 50.0, A), (390, -84, 44.0, A), (474, -122, 38.2, A), (560, -132, 31.6, A), (650, -112, 25.0, A),
    (738, -120, 19.0, 6.5), (789, -172, 14.4, 6.6), (784, -236, 11.4, 6.6), (730, -283, 9.8, 6.4),              # the ford: right, down to the river
    (650, -290, 9.2, 6.4), (570, -276, 8.9, 6.6), (510, -266, 8.8, 6.6),                                          # Blanche Roche, between the rock and the water
    (470, -259, 8.7, 6.4), (444, -258, 8.7, 6.3), (433, -272, 8.7, 6.3), (424, -292, 8.7, 6.4), (410, -304, 8.7, 6.6), (378, -303, 8.7, 6.8),   # L'Abribus: left, right, mind the 14
]


# Presque: once round the block. Two street plans that miss each other by twenty-four metres at the river, so both bridges are crooked.
DIV, MKT, QUAY, BREW, OFF = -432, 315, 105, 262, 24   # Division Avenue, Market Street, Wharf Street, Brewery Street; how far the east side is out
PRESQUE = [
    (DIV, 0, 17),                                      # 1 Division: right
    (DIV, 125.7, 22), ("arc", DIV, 157, 24, -50, 50), (DIV, 188.3, 22),   # 2, 3, 4 the monument: right, left, right
    (DIV, MKT, 17),                                    # 5 Market: right, and in under the railway
    (18, MKT, 50), (QUAY - 13, MKT + OFF, 15),         # 6, 7 the crooked bridge: left, and then hard right, down to the water
    (QUAY, MKT - 40, 60), (QUAY, 178, 12.5),           # 8 the wharf; left into the alley
    (BREW, 178, 13.5),                                 # 9 Brewery Street: right
    (BREW, OFF, 17),                                   # 10 Ninth Street: right
    (112, OFF, 70), (30, 0, 70),                       # 11, 12 the other crooked bridge: left, right, and into the sun
]


def presque():
    import numpy as np
    from tracks.common import psmooth
    t = Track([(x, y, 0, 6.6) for x, y in corners(PRESQUE, 5.)], ds=2.2); g = np.argmin(np.hypot(t.p[:, 0] + 128, t.p[:, 1]))
    t = Track([(x, y, 0, 6.6) for x, y in corners(PRESQUE, 5.)], ds=2.2, start=g * t.ds, bank_max=.03); x, y = t.p.T; t.z = psmooth(presque_ground(x, y) + presque_deck(x, y), 4)
    near = lambda a, b: int(np.argmin(np.hypot(x - a, y - b))); w = np.full(t.n, 6.3); i = np.arange(t.n); a0, a1 = near(QUAY + 14, 178), near(BREW - 16, 178)
    w[near(BREW, 100):] = 7.0; w[:near(-300, 0)] = 7.2; w[a0:a1 + 1] = 5.0; w[near(QUAY, 300):a0] = 5.9; t.w = psmooth(w, 6)
    t.barriers(1.5, 3.2, 30, taper=5); al = psmooth(((i >= a0) & (i <= a1)).astype(float), 3)[:, None]; br = psmooth(np.array([presque_deck(a, b) > .25 for a, b in t.p]).astype(float), 2)[:, None]
    t.b = np.maximum(t.b * (1 - al) + (t.w[:, None] + 1.0) * al, t.w[:, None] + 1.0); t.b = t.b * (1 - br) + (t.w[:, None] + 1.15) * br
    t.raceline(1.4); t.kerbs(1 / 60, 1); t.kb = [k for k in t.kb if not (a0 - 3 < k[0] < a1 - 6)]
    return t


RIVX = 62.                                             # middle of the river, and half of it
RIVW = 27.


def presque_ground(x, y):
    """Street level. The west side climbs away from the river; the wharf lies below the east side."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); s = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1))
    west = 5.6 * s(-20, -330, x); lane = np.exp(-(np.maximum(np.abs(x - QUAY) - 8, 0) / 1.) ** 2); down = -3.5 * s(322, 262, y) * s(150, 168, y)
    alley = -3.5 * (1 - s(QUAY + 4, BREW - 24, x)) * np.exp(-(np.maximum(np.abs(y - 178) - 7, 0) / 1.) ** 2) * (x > QUAY - 9)
    return west + np.where((x > QUAY - 13) & (x < QUAY + 8.4) & (y > 168), down, 0) * 1. + np.where((x >= QUAY + 8.4) | (y <= 168), alley, 0)


def presque_deck(x, y):
    """How far the bridges stand above the street: a long low hump."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip(np.abs(x - RIVX) / 52., 0, 1); h = 2.1 * (1 + np.cos(np.pi * u)) / 2
    return np.where((x > RIVX - 52) & (x < RIVX + 52) & ((y < 60) | (y > 300)), h, 0.)


def vaufagne():
    t = Track(VAUFAGNE, start=250, bank_max=.07)
    t.barriers(4.2, 9, 70); t.raceline(1.45); t.kerbs(1 / 100, 3)
    return t


def stillwald():
    t = Track(STILLWALD, start=165, bank_max=.06)
    t.barriers(3.0, 7, 65); t.raceline(1.45); t.kerbs(1 / 95, 3)
    return t


def sannita():
    t = Track(SANNITA, start=235, bank_max=.055)
    t.barriers(3.0, 6, 60); t.raceline(1.45); t.kerbs(1 / 95, 3)
    return t


def kiefernring():
    t = Track(KIEFERNRING, start=330, bank_max=.075)
    t.barriers(6.5, 15, 80); t.raceline(); t.kerbs()
    return t


def yorugawa():
    t = Track(YORUGAWA, start=330, bank_max=.06)
    t.barriers(1.6, 0); t.raceline(1.6); t.kerbs(1 / 90, 2)
    return t


def tharwan():
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    from tracks.common import psmooth
    P = [(x, y, 0, 6.6) for x, y in corners(THARWAN)]; t = Track(P); g = np.argmin(np.hypot(t.p[:, 0] + 120, t.p[:, 1] + 205))
    t = Track(P, start=g * t.ds, bank_max=.085, bank_gain=1.1); s = np.arange(t.n) * t.ds
    m = lambda x, y, a, b: next(v for v in s[(s > a) & (s < b)][np.argsort(np.hypot(*(t.p[(s > a) & (s < b)] - (x, y)).T))])  # metres along at a place
    t2, k3, t4, sar = m(372, -80, 480, 700), m(-270, -44, 1150, 1450), m(-352, 120, 1400, 1700), m(-92, 190, 1700, 2100); top, out = m(236, 182, 2000, 2400), m(302, 60, 2450, 2850)
    bal, dn = m(-285, -60, 3300, 3750), m(-190, -122, 3400, 3850); well, S0, S1 = m(214, -119, 3900, 4400), m(-14, -205, 4100, 4600), m(-290, -258, 4350, 4900)
    Z = [(0, 0), (t2 + 60, 0), (t2 + 225, -9), (k3 - 50, -9), (k3 + 60, -.6), (k3 + 100, .3), (t4 - 40, 6.0), (t4 + 60, 9.4), (sar - 90, 14.2), (sar + 5, 13), (sar + 95, 13.8), (top - 110, 17.6), (top, 18.6), (top + 372, 9.2), (out - 20, 7.8), (out + 40, 7.8), (out + 160, 9), (out + 300, 10.8), (out + 470, 9), (bal, 9), (dn + 26, 0), (well + 45, 0), (S0 - 30, 9.1), (S0 + 45, 9), (S1, .3), (S1 + 60, 0), (t.L, 0)]
    a, b = np.array(Z).T; assert (np.diff(a) > 0).all(), Z
    t.z = psmooth(PchipInterpolator(a, b)(s), 7)
    for lo, hi, k in ((t4 - 10, t4 + 175, 2.0), (top + 10, out - 30, 1.85), (k3 - 50, k3 + 45, 2.6), (S0 + 50, S0 + 165, 6.)): t.bank = t.bank * (1 + (k - 1) * psmooth(((s > lo) & (s < hi)).astype(float), 8)) # the two bowls, and two crests that would otherwise throw a tall car at the wall
    t.w[:] = 6.6; st = (s < t2 - 110) | (s > t.L - 240); t.w[st] = 7.6; sp = (s > top - 30) & (s < out); t.w[sp] = 6.9; t.w = psmooth(t.w, 10)
    t.barriers(2.6, 7, 60, level=5.5); t.raceline(1.45); t.kerbs(1 / 95, 3)
    t.place = dict(t2=t2, k3=k3, t4=t4, sar=sar, top=top, out=out, bal=bal, dn=dn, well=well, S0=S0, S1=S1)
    return t
