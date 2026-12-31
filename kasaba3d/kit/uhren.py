"""Uhren und der Uhrenladen. Keine Uhr zeigt dieselbe Zeit."""
import math, random
import figur as F, raum as R, leben as L, bewegung as B
import szenen as S


class Uhr:
    """Wanduhr, schaut nach -Y. stellen(stunden) mit Kommazahl."""
    def __init__(self, loc, r=0.5, farbe=(0.86, 0.30, 0.26, 1), zeit=3.0, eckig=False, eltern=None):
        h = self.halter = F.leer("uhr", loc, eltern)
        self.r = r
        if eckig:
            F.klotz("uhrrahmen", (0, 0, 0), (r, 0.08, r), farbe, bevel=0.06, eltern=h)
            F.klotz("zifferblatt", (0, -0.085, 0), (r * 0.84, 0.01, r * 0.84), (0.99, 0.98, 0.92, 1), bevel=0, eltern=h)
        else:
            for name, rr, y, c in (("uhrrahmen", r, 0, farbe), ("zifferblatt", r * 0.86, -0.055, (0.99, 0.98, 0.92, 1))):
                k = F.kugel(name, (0, y, 0), rr, c, 3, h)
                k.scale.y = 0.10 / rr * 0.8
        for i in range(12):
            a = i * math.tau / 12
            F.klotz("strich", (math.sin(a) * r * 0.70, -0.145, math.cos(a) * r * 0.70),
                    (r * 0.022, 0.006, r * (0.085 if i % 3 == 0 else 0.045)), (0.16, 0.15, 0.20, 1), bevel=0,
                    eltern=h, rot=(0, a, 0))
        self.gross = F.leer("minutenzeiger", (0, -0.16, 0), h)
        F.klotz("zeiger", (0, 0, r * 0.29), (r * 0.032, 0.008, r * 0.33), (0.12, 0.12, 0.16, 1), bevel=0, eltern=self.gross)
        self.klein = F.leer("stundenzeiger", (0, -0.17, 0), h)
        F.klotz("zeiger", (0, 0, r * 0.18), (r * 0.045, 0.008, r * 0.22), (0.12, 0.12, 0.16, 1), bevel=0, eltern=self.klein)
        F.kugel("nabe", (0, -0.17, 0), r * 0.07, (0.86, 0.20, 0.20, 1), eltern=h)
        self.zeit = zeit
        self.stellen(zeit)

    def stellen(self, z):
        self.klein.rotation_euler.y = z / 12 * math.tau
        self.gross.rotation_euler.y = (z % 1) * math.tau


def wecker(loc=(0, 0, 0), eltern=None, s=1.0, zeit=7.0):
    """Wecker mit zwei Glocken und Fuessen, Mitte ist der Drehpunkt."""
    u = Uhr(loc, 0.36 * s, (0.95, 0.36, 0.22, 1), zeit, eltern=eltern)
    gold = (0.96, 0.76, 0.24, 1)
    for sx in (-1, 1):
        F.kugel("glocke", (sx * 0.20 * s, 0, 0.38 * s), 0.13 * s, gold, eltern=u.halter)
        F.klotz("weckerfuss", (sx * 0.20 * s, 0, -0.38 * s), (0.035 * s, 0.05 * s, 0.09 * s), gold, bevel=0.02,
                eltern=u.halter, rot=(0, -sx * 0.4, 0))
    F.klotz("kloeppel", (0, 0, 0.44 * s), (0.035 * s, 0.04 * s, 0.07 * s), (0.4, 0.4, 0.45, 1), bevel=0.01, eltern=u.halter)
    return u


FARBEN = ((0.92, 0.32, 0.30, 1), (0.26, 0.60, 0.86, 1), (0.98, 0.72, 0.22, 1), (0.36, 0.74, 0.46, 1),
          (0.70, 0.42, 0.80, 1), (0.56, 0.36, 0.22, 1))


def uhrenraum(seed=5):
    """Laden, dessen Rueckwand voller Uhren haengt, mit Theke. Gibt die Uhren
    zurueck, jede geht falsch und jede anders schnell."""
    S._leer(S.RAUMLICHT)
    rnd = random.Random(seed)
    S._waende(13, 9, 7.5, (0.50, 0.78, 0.74, 1), seed=8)
    L.fliesenboden(13, 9, a=(0.96, 0.90, 0.76, 1), b=(0.90, 0.56, 0.30, 1), seed=8, kachel=1.15, vorn=-7.0)
    uhren = []
    for reihe, z in enumerate((3.0, 4.35, 5.7)):
        for i in range(8):
            r = rnd.uniform(0.40, 0.62)
            uhren.append(Uhr((-5.2 + i * 1.42 + (0.6 if reihe % 2 else 0) + rnd.uniform(-0.08, 0.08), 8.62,
                              z + rnd.uniform(-0.12, 0.12)), r, rnd.choice(FARBEN), rnd.uniform(0, 12), rnd.random() < 0.35))
            uhren[-1].tempo = rnd.choice((-1.6, -0.5, 0.25, 0.8, 2.2, 5.0))
    R.theke(x=0.0, y=4.6, b=3.4, h=1.3)
    R.deckenlampe(x=-3.2, y=5.0, z=6.6, an=True)
    R.deckenlampe(x=3.4, y=5.2, z=6.6, an=True)
    return uhren


def ticken(uhren, t, stopp=None):
    """Alle laufen durcheinander. Ab stopp stehen alle."""
    tt = t if stopp is None else min(t, stopp)
    for i, u in enumerate(uhren):
        u.stellen(u.zeit + tt * u.tempo * 0.12)
        u.halter.rotation_euler.y = 0.05 * B.welle(tt, 1.0 + 0.1 * (i % 5), i) if tt == t else 0.0
