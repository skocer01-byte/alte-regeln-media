"""Der Mond: grauer Boden, Krater, schwarzer Himmel, Erde. Und der Mond als
Kugel. Folge 8 und 9."""
import random
from regie import *

GRAU = (0.74, 0.75, 0.80, 1)


def mondboden(erde=(1.9, 7.4), seed=1):
    """Kulisse. erde ist (x, z) der Erde. Gibt ihren Halter zurueck."""
    S._leer(((0.62, 0.68, 0.90, 1), 0.55))
    D.sonne()
    F.klotz("weltall", (0, 42, 8), (60, 0.3, 40), (0.02, 0.02, 0.07, 1), bevel=0)
    F.klotz("mondboden", (0, 14, -0.1), (40, 26, 0.1), GRAU, bevel=0)
    rnd = random.Random(seed)
    for i in range(70):
        F.kugel("stern", (rnd.uniform(-22, 22), 40, rnd.uniform(1, 28)), rnd.uniform(0.05, 0.13), (1, 1, 0.9, 1), 1, glut=3.0)
    for x, y, r in ((-2.6, 7.5, 1.1), (2.9, 9.0, 1.5), (-5.5, 13, 2.0), (1.0, 16, 1.6), (-1.9, 0.9, 0.6), (2.2, 2.0, 0.45)):
        for i in range(14):
            a = i * math.tau / 14
            F.kugel("kraterrand", (x + r * math.cos(a), y + r * math.sin(a), 0), 0.24 * r ** 0.5, (0.82, 0.83, 0.88, 1), 2).scale.z = 0.7
        o = F.kugel("krater", (x, y, 0.0), r * 0.95, (0.56, 0.57, 0.63, 1), 3)
        o.scale.z = 0.03
    for i in range(5):
        F.kugel("mondhuegel", (-16 + i * 8, 30, -1), 5, (0.62, 0.63, 0.70, 1), 3).scale.z = 0.55
    e = F.leer("erde", (erde[0], 34, erde[1] + 3))
    F.kugel("erdkugel", (0, 0, 0), 2.9, (0.16, 0.46, 0.90, 1), 4, e, glut=0.35)
    for x, z, b, h in ((-1.0, 0.9, 0.9, 0.7), (0.9, 0.2, 0.7, 1.0), (-0.5, -1.2, 0.8, 0.5), (1.1, 1.6, 0.5, 0.3)):
        y = -math.sqrt(max(0.1, 2.9 ** 2 - x * x - z * z))
        F.kugel("land", (x, y * 0.97, z), 1.0, (0.30, 0.72, 0.32, 1), 3, e, glut=0.30).scale = (b, 0.14, h)
    for x, z in ((-1.5, -0.2), (0.4, 1.3), (0.5, -0.9)):
        y = -math.sqrt(max(0.1, 2.95 ** 2 - x * x - z * z))
        F.kugel("erdwolke", (x, y, z), 1.0, (1, 1, 1, 1), 2, e, glut=0.3).scale = (0.75, 0.10, 0.16)
    return e


def mondkugel(r=1.5, loc=(0, 0, 0)):
    h = F.leer("mondkugel", loc)
    F.kugel("mond", (0, 0, 0), r, (0.90, 0.90, 0.84, 1), 4, h, glut=0.15)
    for x, z, k in ((-0.42, 0.30, 0.24), (0.30, 0.48, 0.16), (0.42, -0.20, 0.26), (-0.22, -0.42, 0.18), (0.02, 0.05, 0.12)):
        y = -math.sqrt(1 - x * x - z * z)
        o = F.kugel("mondkrater", (x * r, y * r * 0.985, z * r), k * r, (0.70, 0.70, 0.68, 1), 3, h)
        o.rotation_euler = B.Vector((x, y, z)).to_track_quat('Z', 'Y').to_euler()
        o.scale.z = 0.14
    return h
