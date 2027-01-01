"""Torte, Partyhuete, Luftballons, winzige Messer."""
import math
import figur as F, raum as R, bewegung as B
import formen

TEIG, CREME, ROSA, ROT = (0.93, 0.72, 0.42, 1), (1.0, 0.96, 0.90, 1), (0.98, 0.56, 0.70, 1), (0.90, 0.14, 0.20, 1)
BUNT = ((0.94, 0.30, 0.34, 1), (0.26, 0.60, 0.94, 1), (1.0, 0.78, 0.22, 1), (0.36, 0.76, 0.46, 1), (0.76, 0.44, 0.88, 1))


def tortenstueck(loc=(0, 0, 0), eltern=None, r=0.62, breite=math.tau / 8, s=1.0):
    h = F.leer("tortenstueck", loc, eltern)
    b = breite * 0.96
    for z0, z1, c in ((0, 0.13, TEIG), (0.13, 0.17, CREME), (0.17, 0.30, TEIG), (0.30, 0.37, ROSA)):
        formen.prisma("tortenlage", formen.keil(r, b), z0, z1, c, h, 0.012)
    F.kugel("sahne", (0, -r * 0.72, 0.42), 0.085, CREME, 3, h)
    F.kugel("kirsche", (0, -r * 0.72, 0.52), 0.065, ROT, 3, h)
    h.scale = (s, s, s)
    return h


def torte(loc, eltern=None, da=range(8), s=1.0):
    """Torte aus acht Stuecken, da sind die noch vorhandenen. Mit Platte."""
    h = F.leer("torte", loc, eltern)
    formen.prisma("tortenplatte", formen.scheibe(0.74), 0, 0.03, (0.96, 0.96, 0.98, 1), h, 0.01)
    st = []
    for i in da:
        a = (i + 0.5) * math.tau / 8
        t = tortenstueck((0.02 * math.sin(a), -0.02 * math.cos(a), 0.03), h)
        t.rotation_euler.z = a
        st.append(t)
    h.scale = (s, s, s)
    return h, st


def huetchen(f, farbe):
    t = [F.klotz("partyhut", (0.1, 0, 0.88 + i * 0.13), (0.30 - i * 0.065, 0.30 - i * 0.065, 0.07),
                 farbe if i % 2 == 0 else CREME, bevel=0.02, eltern=f.kopf, rot=(0, 0.10, 0)) for i in range(4)]
    t.append(F.kugel("bommel", (0.14, 0, 1.38), 0.10, BUNT[2], 2, f.kopf))
    f.teile.extend(t)


def ballon(loc, farbe, r=0.42):
    h = F.leer("ballon", loc)
    F.kugel("ballonhaut", (0, 0, 0), r, farbe, 3, h).scale.z = r * 1.18
    F.klotz("knoten", (0, 0, -r * 1.2), (0.05, 0.05, 0.05), farbe, bevel=0.01, eltern=h)
    F.klotz("schnur", (0, 0, -r * 1.2 - 0.75), (0.008, 0.008, 0.75), (0.95, 0.95, 0.95, 1), bevel=0, eltern=h)
    return h


def girlande(y=8.55, z=6.4, breit=6.0, n=17):
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        o = formen.prisma("wimpel", [(-0.24, 0), (0, -0.55), (0.24, 0)], -0.01, 0.01, BUNT[i % 5], bevel=0)
        o.location, o.rotation_euler.x = (u * breit, y, z + 0.7 * u * u), math.pi / 2


def messerchen(loc=(0, 0, 0), eltern=None, s=1.0):
    """Sehr, sehr kleines Messer. Klinge zeigt nach oben."""
    h = F.leer("messerchen", loc, eltern)
    F.klotz("messergriff", (0, 0, 0), (0.03, 0.022, 0.09), BUNT[0], bevel=0.012, eltern=h)
    F.klotz("klinge", (0, 0, 0.17), (0.028, 0.007, 0.10), (0.90, 0.93, 0.98, 1), bevel=0.005, eltern=h)
    h.scale = (s, s, s)
    return h
