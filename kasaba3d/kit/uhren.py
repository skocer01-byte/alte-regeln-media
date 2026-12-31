"""Uhren und der Uhrenladen. Keine Uhr zeigt dieselbe Zeit."""
import math, random
import figur as F, raum as R, leben as L, bewegung as B, gus as G, leute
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


def hammer(eltern, loc=(0, 0, -1.02)):
    h = F.leer("hammer", loc, eltern)
    F.klotz("hammerstiel", (0, -0.30, 0), (0.045, 0.42, 0.045), R.HOLZ, bevel=0.02, eltern=h)
    F.klotz("hammerkopf", (0, -0.72, -0.02), (0.11, 0.11, 0.21), (0.55, 0.57, 0.64, 1), bevel=0.03, eltern=h)
    return h


def uhrenladen(aktion="hammer"):
    """Opas Uhrenladen, Folge 4.

    wand      nur die Uhren, jede geht anders
    hammer    Gus knallt bei "knall" seinen Wecker auf die Theke, Opa klopft
              ihn sehr sanft kaputt, bei "klopf" und danach jede Sekunde
    richtig   Opa hat sie repariert: "glanz", dann "ding", ab da stehen alle
              Uhren. Opa stolz, er spricht als grandpa
    monday    die Tuer geht bei "auf" auf, Monday kommt herein, winkt
    sandwich  das Sandwich allein auf der Theke, wie ein heiliger Gegenstand"""
    wand = uhrenraum()
    if aktion == "wand":
        def posieren(t):
            ticken(wand, t)
        return S.Szene((0.0, 1.6, 4.4), 36, (1.571, 0, 0), posieren, 4.0)
    if aktion == "monday":
        return _monday(wand)
    if aktion == "sandwich":
        sw = S.sandwich((0, 4.2, 1.75), s=2.3)
        import bpy
        strahlen = []
        for i in range(12):
            a = i * math.tau / 12
            h = F.leer("strahl", (0, 5.0, 2.1), rot=(0, a, 0))
            F.klotz("strahl", (0, 0, 1.75), (0.13, 0.01, 0.62), (1.0, 0.88, 0.36, 1), bevel=0, eltern=h, glut=1.6)
            strahlen.append((h, a))
        R.lichtquelle((0, 2.6, 4.2), 260, (1.0, 0.86, 0.52))

        def posieren(t):
            ticken(wand, t)
            sw.rotation_euler = (0.22, 0, t * 0.9)
            sw.location.z = 1.95 + 0.10 * B.welle(t, 0.5)
            for h, a in strahlen:
                h.rotation_euler.y = a + t * 0.25
                h.scale.z = 1 + 0.10 * B.welle(t, 1.2, a * 3)
        return S.Szene((0.0, -3.4, 3.2), 40, (1.44, 0, 0), posieren, 4.0)

    fertig = aktion == "richtig"
    opa = F.figur(name="opa", pos=(0.35, 5.9, 0), ausdruck="froh", **leute.OPA)
    brille = F.klotz("lesebrille", (0, -0.70, 0.02), (0.44, 0.02, 0.025), (0.80, 0.62, 0.24, 1), bevel=0.01, eltern=opa.kopf)
    opa.teile.append(brille)
    ham = hammer(opa.ellenbogen[1])
    w = wecker((0.0, 4.5, 1.90), s=1.35, zeit=7.02)
    gus = None if fertig else G.bauen(pos=(-1.75, 3.6, 0), tun="lurking", drehung=0.85 + math.pi * 0.35)
    KNALL, KLOPF, GLANZ, DING = 0.5, 1.6, 0.6, 1.7
    funken = []
    if fertig:
        for i in range(8):
            a = i * math.tau / 8
            funken.append((F.klotz("glanz", (0, 0, 0), (0.05, 0.02, 0.17), (1.0, 0.95, 0.55, 1), bevel=0.01, glut=2.0, rot=(0, a, 0)), a))

    def posieren(t):
        ticken(wand, t, DING if fertig else None)
        opa.zuruecksetzen()
        B.leben(opa, t, 1.2)
        if fertig:
            w.stellen(7.0)
            for o, a in funken:
                r = 0.75 + 0.35 * ((t * 1.1 + a) % 1)
                o.location = (math.sin(a) * r, 4.3, 1.90 + math.cos(a) * r)
                o.hide_render = o.hide_viewport = not (GLANZ < t)
            st = B.weich(t, GLANZ, GLANZ + 0.2)
            # Haende in die Hueften, Brust raus
            for i in (0, 1):
                B.arm(opa, i, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45), st)
            ham.hide_render = True
            opa.wurzel.scale.z *= 1 + 0.05 * st
            B.kopf_drehen(opa, 0, 0.08 * st)
            r = t - DING
            if r > 0:
                w.halter.rotation_euler.y = 0.16 * math.exp(-r * 2.5) * math.sin(r * 60)
                w.halter.location.z = 1.90 + 0.12 * math.exp(-r * 4) * abs(math.sin(r * 14))
                B.glotzen(opa, B.weich(r, 0.7, 0.85))
        else:
            gus.zuruecksetzen()
            B.leben(gus, t, 0.2)
            ab = B.weich(t, KNALL - 0.35, KNALL - 0.12)
            zu = B.weich(t, KNALL - 0.08, KNALL)
            los = B.weich(t, KNALL + 0.1, KNALL + 0.35)
            B.arm(gus, 0, (0.1, -0.7, 0.9), w=ab * (1 - zu))
            B.arm(gus, 0, (0.0, -1.0, -0.15), w=zu * (1 - los))
            B.bruellen(gus, t, 0.9 * ab * (1 - los))
            B.arm(gus, 1, (0.5, -0.3, -0.7), (-0.4, -0.7, 0.2), los)
            w.halter.location = (B.misch(-1.1, 0.0, zu), B.misch(3.9, 4.5, zu), B.misch(3.6, 1.90, zu))
            nach = t - KNALL
            if nach > 0:
                w.halter.rotation_euler.y = 0.3 * math.exp(-nach * 5) * math.sin(nach * 35)
            # Opa: ganz sachte antippen, einmal pro Sekunde
            k = (t - KLOPF) % 1.0 if t > KLOPF - 0.4 else 0.5
            tipp = B.weich(k, 0.70, 0.98) if k > 0.5 else 1 - B.weich(k, 0.05, 0.35)
            B.arm(opa, 1, (0.2, -0.6, -0.5), (-0.35, -0.75, 0.75 - 0.75 * tipp), B.weich(t, KNALL + 0.2, KNALL + 0.5))
            B.arm(opa, 0, (0.3, -0.7, -0.6), (-0.3, -1.0, -0.05), B.weich(t, KNALL + 0.2, KNALL + 0.5))
            B.kopf_drehen(opa, 0.12, -0.14)
            if t > KLOPF:
                teile = int(t - KLOPF) + 1
                w.gross.rotation_euler.y = 0.13 + teile * 1.9
                w.klein.rotation_euler.y = 3.7 + teile * 0.6
                kk = (t - KLOPF) % 1.0
                w.halter.rotation_euler.y = 0.10 * math.exp(-kk * 8) * math.sin(kk * 40)

    if fertig:
        return S.Szene((0.1, -3.6, 3.5), 36, (1.49, 0, 0), posieren, 4.0, dict(glanz=GLANZ, ding=DING))
    return S.Szene((-0.4, -5.2, 3.7), 36, (1.48, 0, 0), posieren, 4.5, dict(knall=KNALL, klopf=KLOPF))


def _monday(wand):
    """Die Tuer sitzt vor der Uhrenwand, dahinter ist nur beiges Licht."""
    import bpy
    # Theke weg, hier wird gegangen
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("theke", "thekenplatte"):
            bpy.data.objects.remove(o)
    for u in wand:
        if abs(u.halter.location.x) < 2.0 and u.halter.location.z < 5.3:
            for o in u.halter.children_recursive:
                o.hide_render = o.hide_viewport = True
    F.klotz("draussen", (0, 8.70, 2.35), (1.2, 0.02, 2.35), leute.BEIGE, bevel=0, glut=1.3)
    for sx in (-1, 1):
        F.klotz("tuerrahmen", (sx * 1.32, 8.55, 2.4), (0.13, 0.22, 2.4), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (0, 8.55, 4.85), (1.45, 0.22, 0.13), R.HOLZ_HELL, bevel=0.03)
    angel = F.leer("tuerangel", (-1.18, 8.45, 0))
    F.klotz("tuerblatt", (1.18, 0, 2.35), (1.17, 0.07, 2.33), (0.50, 0.32, 0.66, 1), bevel=0.04, eltern=angel)
    F.kugel("tuerknauf", (2.05, -0.14, 2.1), 0.10, R.MESSING, 3, angel)
    m = leute.monday(pos=(0, 8.0, 0))
    opa = F.figur(name="opa", pos=(-1.55, 2.4, 0), drehung=math.pi - 0.35, **leute.OPA)
    hammer(opa.ellenbogen[1])
    licht = R.lichtquelle((0, 7.6, 4.0), 0, (1.0, 0.86, 0.62))
    AUF = 0.6

    def posieren(t):
        ticken(wand, 0.0, 0.0)
        a = t - AUF
        auf = B.weich(a, 0, 0.18)
        angel.rotation_euler.z = -1.75 * auf + (0.12 * math.exp(-a * 5) * math.sin(a * 30) if a > 0 else 0)
        licht.data.energy = 260 * auf
        m.zuruecksetzen()
        m.zeigen(a > 0.02)
        g = min(1.0, max(0.0, (a - 0.25) / 1.3))
        m.wurzel.location.y = B.misch(8.1, 4.4, g)
        m.wurzel.location.x = 0.75 * g
        if 0 < g < 1:
            B.gehen(m, t, 2.0)
        else:
            B.leben(m, t, 0.7)
        # Viel zu frohes Winken mit beiden Armen
        for i in (0, 1):
            B.arm(m, i, (1.0, -0.2, 0.35), (0.25 + 0.6 * B.welle(t, 2.4, i * math.pi), -0.1, 1.0), B.weich(a, 1.5, 1.7))
        opa.zuruecksetzen()
        B.leben(opa, t, 0.1)
        ruck = B.weich(a, 0.05, 0.15) - B.weich(a, 0.3, 0.6)
        opa.wurzel.location.z += 0.25 * ruck
        B.arm(opa, 1, (0.6, -0.3, -0.6), (0.2, -0.6, 0.7), 1 - B.weich(a, 1.0, 1.3))

    return S.Szene((0.1, -5.6, 3.7), 36, (1.485, 0, 0), posieren, 4.0, dict(auf=AUF))
