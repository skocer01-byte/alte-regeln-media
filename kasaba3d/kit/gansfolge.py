"""Folge 2, neue Fassung: Gans frisst das Auto, Tuer explodiert, Kuehlschrank."""
from regie import *
import gans, kueche as KU, verkehr, gusgegen as GG


def gansauto():
    """Die Gans steht auf der Strasse und beisst bei "biss" ins Auto, bei
    "weg" ist es weg und sie ruelpst (goose)."""
    D.tag(seed=57)
    D.hausreihe(seed=13)
    g = gans.Gans((1.75, 4.2, 0), -0.95, 2.1)
    au = verkehr.auto(loc=(-1.1, 2.9, 0), drehung=0.9)
    au.scale = (0.72,) * 3
    BI, WEG = 0.5, 1.5
    puff = KU.staub((-0.9, 2.9, 0.8), n=10, seed=6)
    opfer = P("nachbar", -2.5, 7.2, 0.5, "schreck")

    def posieren(t):
        g.zuruecksetzen()
        g.leben(t)
        b = an_aus(t, BI - 0.1, WEG, 0.12)
        g.beugen(0.95 * b + 0.10 * B.welle(t, 3) * b)
        g.schnabel(1.2 * b * (0.5 + 0.5 * B.welle(t, 3)) + 1.1 * an_aus(t, WEG + 0.6, WEG + 0.85, 0.08))
        g.schauen(0.95 * B.weich(t, WEG + 0.1, WEG + 0.3))
        k = 1 - B.weich(t, WEG - 0.35, WEG)
        au.location = (-1.1 + 0.55 * b + 0.3 * (1 - k), 2.9, 1.25 * b + 0.25 * b * abs(B.welle(t, 3)) + 1.3 * (1 - k))
        au.rotation_euler = (0.12 * B.welle(t, 3) * b, 0.25 * b + 0.5 * (1 - k), 0.9)
        au.scale = [0.72 * max(0.01, k)] * 3
        for o in au.children_recursive:
            o.hide_render = o.hide_viewport = k <= 0.01
        g.wurzel.scale.x *= 1 + 0.18 * B.weich(t, WEG, WEG + 0.15)
        puff(t - WEG)
        ruhe([opfer], t)
        jubel = B.weich(t, BI, BI + 0.15)
        beide(opfer, (0.6, -0.5, 0.5), (-0.5, -0.1, 1.0), jubel)
        B.glotzen(opfer, jubel)
    return Szene(*kam(0, -6.4, 3.9, 1.49, 35), posieren, 2.8, dict(biss=BI, weg=WEG))


def _gabel():
    KU.raum()
    d = KU.tafelrunde(extra="echt", erzaehler=False)
    ga = F.leer("gabel")
    F.klotz("gabelstiel", (0, 0.45, 0), (0.035, 0.42, 0.025), (0.84, 0.86, 0.92, 1), bevel=0.01, eltern=ga)
    F.klotz("gabelkopf", (0, 0.03, 0), (0.12, 0.06, 0.025), (0.84, 0.86, 0.92, 1), bevel=0.01, eltern=ga)
    for i in range(3):
        F.klotz("zinke", ((i - 1) * 0.09, -0.11, 0), (0.02, 0.12, 0.02), (0.84, 0.86, 0.92, 1), bevel=0, eltern=ga)
    bi = F.klotz("bissen", (0, -0.16, 0.07), (0.16, 0.13, 0.09), (0.96, 0.62, 0.22, 1), bevel=0.03, eltern=ga)
    DA, BISS = 1.1, 1.9
    p = d["papa"]

    def posieren(t):
        KU._sitzen(d, t)
        a, b = B.weich(t, 0.2, DA), B.weich(t, DA + 0.3, BISS)
        ziel = d["extra"].location
        mund = p.wurzel.location + B.Vector((0.05, -1.05, 2.45))
        start = B.Vector((-2.3, 2.5, 2.35))
        o = start.lerp(ziel + B.Vector((-0.25, -0.35, 0.30)), a).lerp(mund, b)
        ga.location = o + B.Vector((0.01 * B.welle(t, 8), 0, 0.5 * math.sin(PI * b)))
        ga.rotation_euler = (0.25, 0, B.misch(1.35, 0.15, a) * (1 - b) + 2.6 * b)
        bi.hide_render = bi.hide_viewport = t < DA or t > BISS
        B.arm_zu(p, 1, o + B.Vector((-0.3, 0.4, 0.1)))
        blick(p, ziel.x, ziel.y, 0.9 * (1 - b), -0.1)
        B.reden(p, t, 1.0 * (t > BISS))
        for n in ("schwester", "mom"):
            blick(d[n], o.x, o.y, 0.8)
            B.glotzen(d[n], a)
        sch = B.weich(t, BISS, BISS + 0.1)
        for n in ("schwester", "mom"):
            beide(d[n], (0.6, -0.5, 0.5), (-0.5, -0.1, 1.0), sch)
    return Szene(*kam(-0.9, -6.6, 4.1, 1.45, 36), posieren, 3.2, dict(da=DA, biss=BISS))


def _explodiert():
    angel = KU.raum()
    BUMM = 0.35
    puff = KU.staub((KU.TX, 7.6, 1.6), n=26, seed=2)
    g = gans.Gans((KU.TX, 9.4, 0), gross=1.75)
    li = R.lichtquelle((KU.TX, 7.0, 2.6), 0, (1.0, 0.62, 0.25))
    rnd = __import__("random").Random(8)
    sp = [(F.klotz("splitter", (0, 0, 0), (rnd.uniform(0.05, 0.2), 0.05, rnd.uniform(0.15, 0.5)), (0.90, 0.32, 0.30, 1), bevel=0.01), rnd.uniform(-3, 3), rnd.uniform(5, 14), rnd.uniform(0, 7), rnd.uniform(-9, 9)) for _ in range(24)]

    def posieren(t):
        r = t - BUMM
        s = max(0.0, r)
        angel.location = (KU.TX - 1.2 + 0.6 * s, 8.62 - 15 * s, 2.2 * s)
        angel.rotation_euler = (0.9 * s, 2.5 * s, 1.5 * s)
        for o in angel.children:
            o.hide_render = o.hide_viewport = s > 0.95
        li.data.energy = 1500 * math.exp(-s * 7) * (r > 0)
        puff(r)
        for o, vx, vy, vz, dr in sp:
            o.hide_render = o.hide_viewport = not 0 < r < 1.6
            o.location = (KU.TX + vx * s, 8.4 - vy * s, max(0.06, 2.4 + vz * s - 9 * s * s))
            o.rotation_euler = (dr * s, dr * s * 0.7, 0)
        g.zuruecksetzen()
        g.leben(t)
        a = B.weich(t, BUMM + 0.5, BUMM + 1.6)
        g.wurzel.location.y = 9.4 - 4.2 * a
        g.watscheln(t, 1.8, 1.0 if 0 < a < 1 else 0)
    return Szene(*KU.TUER, posieren, 3.0, dict(bumm=BUMM, gans=BUMM + 0.6))


def _herz():
    """Wie pruefen, aber nah: Gans nickt bei "nickt", Herzen steigen auf."""
    import formen
    KU.raum()
    d = KU.tafelrunde(erzaehler=False)
    g = gans.Gans((0.25, 1.15, 0), drehung=0.0, gross=1.45)
    rot = (0.96, 0.20, 0.36, 1)
    def herz(eltern, s):
        pk = []
        for i in range(28):
            a = i * math.tau / 28
            pk.append((s * 16 * math.sin(a) ** 3 / 16, s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
        h = F.leer("herz", (0, 0, 0), eltern)
        o = formen.prisma("herz", pk, 0, 0.05, rot, h, 0.01)
        o.rotation_euler.x = PI / 2
        return h
    au = []
    for sx in (-1, 1):
        h = herz(g.kopf, 0.155)
        h.location = (sx * 0.165, -0.43, 0.17)
        au.append(h)
    auf = [(herz(None, 0.28), x, ph) for x, ph in ((-1.3, 0.0), (1.5, 0.25), (-0.6, 0.5), (1.0, 0.7), (-1.9, 0.85))]
    N = 0.5

    def posieren(t):
        KU._sitzen(d, t)
        g.zuruecksetzen()
        g.leben(t)
        r = t - N
        g.kopf.rotation_euler.x += 0.40 * abs(math.sin(r * math.tau * 1.1)) * (0 < r < 1.0)
        w = B.weich(r, 0.3, 0.45)
        for h in au:
            h.scale = [max(0.01, w * (1 + 0.15 * B.welle(t, 2.4)))] * 3
        for h, x, ph in auf:
            k = ((r - 0.4) * 0.8 + 1 - ph) % 1 if r > 0.4 else 0
            h.location = (0.25 + x + 0.2 * B.welle(t, 0.8, ph * 6), 1.0, 2.2 + 4.2 * k)
            h.scale = [max(0.01, math.sin(PI * k))] * 3
        for n in ("papa", "schwester", "mom"):
            beide(d[n], (0.5, 0, 1.0), (0.1, 0, 1.0), B.weich(r, 1.1, 1.3))
    return Szene(*kam(0.25, -4.6, 4.0, 1.49, 36), posieren, 2.8, dict(nickt=N))


def _kuehlschrank():
    """Gus haengt laminiert am Kuehlschrank, bei "bruellt" erwacht er (gus)."""
    GG._ohne_tisch()
    c = (0.56, 0.84, 0.86, 1)
    F.klotz("kuehlschrank", (0, 4.6, 3.1), (1.75, 1.0, 3.1), c, bevel=0.22, seg=4)
    F.klotz("fuge", (0, 3.59, 4.95), (1.72, 0.02, 0.03), (0.30, 0.46, 0.50, 1), bevel=0)
    for z, h in ((5.5, 0.35), (4.0, 0.7)):
        F.klotz("griff", (-1.45, 3.48, z), (0.07, 0.10, h), (0.90, 0.92, 0.95, 1), bevel=0.03)
    pl, fl = GG.foto()
    pl.scale = (0.80,) * 3
    for sx, co in ((-1, (0.95, 0.24, 0.28, 1)), (1, (0.98, 0.80, 0.20, 1))):
        F.kugel("magnet", (sx * 0.98, 0.0, 3.72), 0.17, co, 3, pl).scale.y = 0.5
    zet = F.leer("zettel", (1.25, 3.55, 5.6))
    F.klotz("zettel", (0, 0, 0), (0.32, 0.01, 0.40), (1.0, 0.95, 0.50, 1), bevel=0, eltern=zet, rot=(0, 0.12, 0))
    BR = 1.2

    def posieren(t):
        fl.zuruecksetzen()
        w = B.weich(t, BR, BR + 0.1)
        pl.location = (0.1, 3.42, 1.25)
        pl.rotation_euler = (0, 0.06 + 0.05 * B.welle(t, 6) * w, 0)
        if w < 1:
            B.verschraenken(fl, 0)
        B.bruellen(fl, t, w)
        B.arm(fl, 1, (0.55, 0, 0.35), (0.25 * B.welle(t, 3), 0, 1.0), w)
        B.schielen(fl, 0.6 * (1 - w))
    return Szene(*kam(0.0, -4.4, 3.5, 1.53, 36), posieren, 3.0, dict(bruellt=BR))


def _gast():
    """Schlussbild: die Gans sitzt auf dem Thron, alle laecheln verkrampft, ab
    "schaut" drehen sich alle zur Kamera (goose)."""
    KU.raum()
    d = KU.tafelrunde(erzaehler=False)
    g = gans.Gans((KU.PLATZ["thron"], 4.65, 0.55), gross=1.25)
    SCH = 0.8

    def posieren(t):
        KU._sitzen(d, t)
        g.zuruecksetzen()
        g.leben(t)
        w = B.weich(t, SCH, SCH + 0.1)
        g.schauen(-0.9 * (1 - w))
        for n in ("papa", "schwester", "mom"):
            blick(d[n], 0.25, 4.0, 0.8 * (1 - w))
            B.glotzen(d[n], 0.8 * w)
    return Szene(*kam(-0.2, -6.9, 4.2, 1.45, 36), posieren, 3.0, dict(schaut=SCH))


def kueche2(aktion="gabel"):
    """gabel       Papas Gabel schleicht zum Extrateller, liegt bei "da" auf,
                bei "biss" ist der Bissen im Mund (dad)
    explodiert  bei "bumm" fliegt die Tuer in die Kamera, dann kommt die Gans
    herz        Gans nah, nickt bei "nickt", Herzaugen
    kuehlschrank  Gus als Foto am Kuehlschrank, "bruellt" (gus)
    gast        die Gans auf dem Thron, bei "schaut" schauen alle zu uns"""
    return dict(gabel=_gabel, explodiert=_explodiert, herz=_herz, kuehlschrank=_kuehlschrank, gast=_gast)[aktion]()
