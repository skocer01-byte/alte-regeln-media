"""Autos, Bus und der letzte Parkplatz."""
import math
import figur as F, raum as R, leben as L, bewegung as B, gus as G, leute
import draussen as D, formen
from szenen import Szene, _schild, _parkzeichen

GLAS = (0.62, 0.86, 0.98, 1)


def auto(farbe=(0.92, 0.32, 0.30, 1), loc=(0, 0, 0), drehung=0.0, offen=False, eltern=None):
    """Kleines Auto, faehrt nach -y, 3.0 breit und 5.6 lang. offen heisst ohne
    Dach und Frontscheibe, dann sieht man, wer faehrt."""
    h = F.leer("auto", loc, eltern, rot=(0, 0, drehung))
    F.klotz("karosserie", (0, 0, 0.95), (1.45, 2.8, 0.50), farbe, bevel=0.22, eltern=h)
    F.klotz("motorhaube", (0, -1.75, 1.42), (1.30, 0.95, 0.12), farbe, bevel=0.10, eltern=h)
    if offen:
        F.klotz("sitz", (0, 0.95, 1.9), (1.10, 0.18, 0.80), (0.36, 0.30, 0.30, 1), bevel=0.10, eltern=h)
        for sx in (-1, 1):
            F.klotz("scheibenrahmen", (sx * 1.15, -0.75, 1.9), (0.05, 0.05, 0.50), farbe, bevel=0.02, eltern=h)
        F.klotz("scheibenrahmen", (0, -0.75, 2.38), (1.20, 0.05, 0.05), farbe, bevel=0.02, eltern=h)
    else:
        F.klotz("kabine", (0, 0.55, 1.95), (1.22, 1.45, 0.56), farbe, bevel=0.20, eltern=h)
        F.klotz("autoscheibe", (0, -0.90, 1.98), (1.02, 0.04, 0.38), GLAS, bevel=0.05, eltern=h)
        F.klotz("autoscheibe", (0, 1.99, 1.98), (1.02, 0.04, 0.34), GLAS, bevel=0.05, eltern=h)
        for sx in (-1, 1):
            F.klotz("autoscheibe", (sx * 1.21, 0.55, 1.98), (0.04, 1.08, 0.36), GLAS, bevel=0.05, eltern=h)
    for sx in (-1, 1):
        F.kugel("scheinwerfer", (sx * 0.98, -2.76, 1.10), 0.23, (1.0, 0.95, 0.66, 1), 3, h, glut=0.8)
        F.klotz("ruecklicht", (sx * 1.05, 2.78, 1.10), (0.20, 0.06, 0.12), (0.92, 0.12, 0.14, 1), bevel=0.03, eltern=h)
    for z, b in ((0.62, 1.40),):
        F.klotz("stossstange", (0, -2.80, z), (b, 0.10, 0.13), (0.84, 0.86, 0.90, 1), bevel=0.05, eltern=h)
        F.klotz("stossstange", (0, 2.80, z), (b, 0.10, 0.13), (0.84, 0.86, 0.90, 1), bevel=0.05, eltern=h)
    raeder = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = F.leer("achse", (sx * 1.42, sy * 1.70, 0.52), h)
            r = F.kugel("reifen", (0, 0, 0), 0.52, (0.13, 0.13, 0.15, 1), 3, a)
            r.scale.x = 0.24
            F.klotz("radkappe", (sx * 0.22, 0, 0), (0.03, 0.22, 0.22), (0.86, 0.88, 0.92, 1), bevel=0.05, eltern=a)
            raeder.append(a)
    h["raeder"] = [r.name for r in raeder]
    return h


def rollen(h, weg):
    import bpy
    for n in h["raeder"]:
        bpy.data.objects[n].rotation_euler.x = weg / 0.52


FARBEN = ((0.26, 0.58, 0.90, 1), (1.0, 0.78, 0.22, 1), (0.40, 0.76, 0.46, 1), (0.92, 0.40, 0.36, 1), (0.74, 0.50, 0.88, 1))


def parkplatz(aktion="kreisen"):
    """kreisen  fuenf Autos fahren seit Stunden hoeflich um den letzten Platz
       gus      Gus am Steuer, nah, hupt und bruellt "It's mine!" """
    if aktion == "gus":
        D.tag(seed=8)
        D.hausreihe(17.0, seed=4)
        a = auto((0.62, 0.42, 0.26, 1), (0, 3.6, 0), drehung=0.18, offen=True)
        gus = G.bauen(pos=(0, 0, 0), tun="lurking", drehung=0.0)
        gus.wurzel.parent = a
        gus.wurzel.location = (0, 0.35, 0.65)
        gus.grundstellung()
        lenk = F.leer("lenkrad", (0, -0.72, 1.95), a, rot=(0.9, 0, 0))
        for i in range(10):
            w = i * math.tau / 10
            F.klotz("lenkrad", (0.42 * math.cos(w), 0.42 * math.sin(w), 0), (0.05, 0.15, 0.05), (0.16, 0.16, 0.18, 1), bevel=0.02,
                    eltern=lenk, rot=(0, 0, w))

        def posieren(t):
            gus.zuruecksetzen()
            B.leben(gus, t, 0.2)
            B.bruellen(gus, t, 0.35 + 0.65 * abs(B.welle(t, 0.9)))
            for i in (0, 1):
                B.arm(gus, i, (0.05, -1.0, 0.0))
            B.faust(gus, t, 1, B.weich(t, 0.4, 0.6))
            a.location.z = 0.05 * abs(B.welle(t, 3.0))
            a.rotation_euler.y = 0.02 * B.welle(t, 2.2)
            lenk.rotation_euler.z = 0.35 * B.welle(t, 0.8)
        return Szene((0.2, -5.6, 4.2), 36, (1.46, 0, 0), posieren, 3.0)

    D.tag(seed=8, boden=False)
    F.klotz("asphalt", (0, 6, -0.1), (30, 26, 0.1), (0.44, 0.45, 0.50, 1), bevel=0)
    D.hausreihe(24.0, seed=4)
    # Der freie Platz, frisch gestrichen und heilig
    F.klotz("platz", (0, 6.5, 0.01), (1.9, 3.3, 0.012), (0.62, 0.64, 0.70, 1), bevel=0)
    for dx, dy, bx, by in ((-1.9, 0, 0.08, 3.3), (1.9, 0, 0.08, 3.3), (0, 3.3, 1.98, 0.08), (0, -3.3, 1.98, 0.08)):
        F.klotz("linie", (dx, 6.5 + dy, 0.03), (bx, by, 0.012), (1, 1, 1, 1), bevel=0)
    s = _schild((0.18, 0.42, 0.90, 1), _parkzeichen)
    s.location, s.scale = (0, 10.2, 0), (2.4, 2.4, 2.4)
    autos = [auto(c) for c in FARBEN[:4]]
    gusauto = auto((0.62, 0.42, 0.26, 1), offen=True)
    gus = G.bauen(tun="lurking", drehung=0.0)
    gus.wurzel.parent = gusauto
    gus.wurzel.location = (0, 0.35, 0.65)
    gus.grundstellung()
    alle = autos + [gusauto]
    for a in alle:
        a.scale = (0.82, 0.82, 0.82)

    def posieren(t):
        for i, a in enumerate(alle):
            w = i * math.tau / 5 - 0.42 * t - 1.35
            rx, ry = 6.3, 8.0
            a.location = (rx * math.cos(w), 6.5 + ry * math.sin(w), 0.03 * abs(B.welle(t, 2.2, i)))
            # Fahrtrichtung ist die Ableitung, das Auto schaut nach -y
            vx, vy = rx * math.sin(w), -ry * math.cos(w)
            a.rotation_euler.z = math.atan2(vx, -vy)
            rollen(a, -t * 3)
        gus.zuruecksetzen()
        B.bruellen(gus, t, 0.8)
        B.faust(gus, t, 1)
        B.arm(gus, 0, (0.05, -1.0, 0.0))
    return Szene((0.0, -15.5, 13.5), 32, (1.05, 0, 0), posieren, 4.0)


def bus(oma=True):
    """Haltestelle: leerer Bus, Oma steigt als Zwoelfte ein. Vor ihr ist
    niemand, sie rueckt trotzdem bei jedem "rueckt" nur einen Schritt vor."""
    D.tag(seed=9)
    D.hausreihe(14.0, seed=5)
    h = F.leer("bus", (0.9, 7.4, 0))
    rot, creme = (0.92, 0.30, 0.28, 1), (1.0, 0.95, 0.84, 1)
    F.klotz("busrumpf", (0, 0, 1.55), (5.4, 1.5, 1.05), rot, bevel=0.20, eltern=h)
    F.klotz("busdach", (0, 0, 4.35), (5.4, 1.5, 0.30), creme, bevel=0.22, eltern=h)
    F.klotz("businnen", (0, 1.35, 3.3), (5.2, 0.05, 0.95), (0.98, 0.86, 0.58, 1), bevel=0, eltern=h, glut=0.3)
    for i in range(7):
        x = -5.2 + i * 1.733
        F.klotz("busholm", (x, -1.42, 3.3), (0.11, 0.08, 0.85), creme, bevel=0.03, eltern=h)
    for i in range(5):
        F.klotz("bussitz", (-1.4 + i * 1.35, 0.3, 2.95), (0.42, 0.12, 0.45), (0.28, 0.50, 0.80, 1), bevel=0.08, eltern=h)
    F.klotz("bustuer", (-3.45, -1.52, 2.35), (0.72, 0.04, 1.75), (0.28, 0.24, 0.26, 1), bevel=0.03, eltern=h)
    F.klotz("busstufe", (-3.45, -1.75, 0.55), (0.72, 0.30, 0.10), (0.70, 0.72, 0.78, 1), bevel=0.03, eltern=h)
    for x in (-1.9, 3.3):
        F.kugel("busrad", (x, -1.45, 0.62), 0.62, (0.13, 0.13, 0.15, 1), 3, h).scale.y = 0.22
        F.klotz("radkappe", (x, -1.68, 0.62), (0.24, 0.03, 0.24), (0.86, 0.88, 0.92, 1), bevel=0.06, eltern=h)
    o = F.figur(name="oma", pos=(2.0, 4.1, 0), drehung=-1.35, **leute.OMA) if oma else None
    leute.handtasche(o)
    # Absperrband fuer eine Schlange, die es nicht gibt
    for i in range(4):
        x = -1.7 + i * 1.5
        F.klotz("pfosten", (x, 3.0, 0.75), (0.06, 0.06, 0.75), R.MESSING, bevel=0.02)
        F.kugel("pfostenkopf", (x, 3.0, 1.55), 0.11, R.MESSING)
        if i < 3:
            F.klotz("kordel", (x + 0.75, 3.0, 1.32), (0.72, 0.04, 0.05), (0.82, 0.14, 0.24, 1), bevel=0.02)

    def posieren(t):
        o.zuruecksetzen()
        B.leben(o, t, 0.5)
        n = int(t / 1.1)
        w = B.weich(t - n * 1.1, 0.75, 1.05)
        o.wurzel.location.x = 2.0 - 0.42 * (n + w)
        if 0 < w < 1:
            B.gehen(o, t, 2.4)
        # Beugt sich vor, ob vorne etwas weitergeht
        B.kopf_drehen(o, 0.35 * B.welle(t, 0.45))
        o.wurzel.rotation_euler.y -= 0.07 * max(0, B.welle(t, 0.45))
        h.location.z = 0.03 * abs(B.welle(t, 4.0))
    return Szene((0.0, -9.6, 3.9), 34, (1.490, 0, 0), posieren, 4.0, dict(rueckt=0.75))
