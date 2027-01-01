"""Szenen von Folge 3: Haustuer (in kit/kueche.py), Strasse bei Tag und
Haltestelle (kit/draussen.py), Uhren im Laden, Beerdigung."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen, leute, uhren as U
import figur as F, raum as R, leben as L, bewegung as B, gus as G
from szenen import Szene, _leer, RAUMLICHT, LADENKAMERA
from kueche import kueche
from draussen import strasse, haltestelle


def kapelle():
    """Beerdigung. Bei "sowieso" klappt der Pfarrer das Buch zu, bei "raus"
    klettert er aus dem Fenster, die Trauergaeste bleiben sitzen."""
    _leer(RAUMLICHT)
    wand = (0.74, 0.66, 0.92, 1)
    R.wand_mit_loechern(11, 7.4, 9.0, wand, [(2.05, 2.1, 5.1, 1.15)])
    for sx in (-1, 1):
        F.klotz("wand", (sx * 11, 3.6, 3.7), (0.25, 5.4, 3.7), wand, bevel=0)
    F.klotz("decke", (0, 3.6, 7.6), (11, 6.3, 0.2), R.mix_hell(wand), bevel=0)
    L.dielenboden(11, 9, (0.70, 0.46, 0.30, 1), seed=5, brett=0.6)
    F.klotz("himmel", (0, 24, 8), (34, 0.2, 14), (0.36, 0.72, 0.98, 1), bevel=0, glut=0.6)
    for dx, dz, b, h in ((0, 1.6, 1.3, 0.1), (0, -1.6, 1.3, 0.1), (1.25, 0, 0.1, 1.6), (-1.25, 0, 0.1, 1.6)):
        F.klotz("rahmen", (2.05 + dx, 8.7, 3.6 + dz), (b, 0.12, h), R.HOLZ_HELL, bevel=0.03)
    # Sarg mit Schleife und viel zu froehlichen Blumen
    F.klotz("sarg", (-1.5, 6.9, 1.0), (1.45, 0.62, 0.42), (0.62, 0.38, 0.22, 1), bevel=0.10)
    F.klotz("sargtisch", (-1.5, 6.9, 0.30), (1.2, 0.5, 0.30), (0.98, 0.96, 0.92, 1), bevel=0.04)
    for i in range(9):
        F.kugel("blume", (-2.6 + i * 0.28, 6.7 + 0.15 * (i % 2), 1.55 + 0.06 * (i % 3)), 0.17,
                ((0.98, 0.42, 0.52, 1), (1.0, 0.82, 0.26, 1), (0.98, 0.98, 1.0, 1))[i % 3])
    R.teppich(0.2, 5.2, b=0.9, t_=3.4, farbe=(0.80, 0.24, 0.30, 1))
    F.klotz("grund", (0, 4, -0.45), (12, 14, 0.05), (0.40, 0.24, 0.16, 1), bevel=0)
    F.klotz("pult", (0.55, 6.6, 1.0), (0.50, 0.36, 1.0), R.HOLZ, bevel=0.05)
    F.klotz("pultplatte", (0.55, 6.5, 2.05), (0.60, 0.44, 0.06), R.HOLZ_HELL, bevel=0.03, rot=(0.25, 0, 0))
    R.deckenlampe(x=-1.6, y=4.6, z=6.2, an=True)
    R.deckenlampe(x=2.4, y=4.6, z=6.2, an=True)
    p = F.figur(name="pfarrer", pos=(0.55, 7.35, 0), ausdruck="platt", **leute.PRIESTER)
    F.klotz("kragen", (0, -0.33, 2.62), (0.16, 0.03, 0.07), (1, 1, 1, 1), bevel=0.01, eltern=p.wurzel)
    gaeste = []
    for i, (x, kw) in enumerate(((-4.3, leute.OMA), (-2.7, leute.PAPA), (2.6, leute.TANTE))):
        gaeste.append(F.figur(name="gast%d" % i, pos=(x, 1.8, 0), drehung=math.pi, **kw))
    F.klotz("bank", (0, 1.7, 0.75), (3.3, 0.36, 0.08), R.HOLZ, bevel=0.03)
    F.klotz("banklehne", (0, 1.25, 1.55), (3.3, 0.07, 0.42), R.HOLZ, bevel=0.03)
    SOWIESO, RAUS = 1.0, 1.7

    def posieren(t):
        for i, f in enumerate(gaeste):
            f.zuruecksetzen()
            B.sitzen(f, 0.85)
            B.leben(f, t, i * 1.3)
            B.kopf_drehen(f, -0.45 * B.weich(t, RAUS + 0.3, RAUS + 0.7) * (0.5 + 0.4 * i))
        p.zuruecksetzen()
        B.leben(p, t, 0.6)
        B.reden(p, t, 1 - B.weich(t, SOWIESO + 0.3, SOWIESO + 0.5))
        v = B.weich(t, 0.2, 0.5) * (1 - B.weich(t, SOWIESO, SOWIESO + 0.2))
        for i in (0, 1):
            B.arm(p, i, (0.35, -0.7, -0.4), (0.3, -0.7, 0.5), v)
        # Schulterzucken, dann seitlich zum Fenster, hoch, kopfueber raus
        for i in (0, 1):
            B.arm(p, i, (0.5, -0.2, -0.7), (0.9, -0.4, 0.3),
                  B.weich(t, SOWIESO, SOWIESO + 0.15) * (1 - B.weich(t, RAUS - 0.2, RAUS)))
        a = t - RAUS
        W = p.wurzel
        if a > 0:
            seit, hoch, kipp = B.weich(a, 0, 0.6), B.weich(a, 0.6, 1.0), B.weich(a, 0.9, 1.7)
            W.rotation_euler.z = 2.2 * B.weich(a, 0, 0.2) + 0.94 * B.weich(a, 0.5, 0.7)
            if a < 0.65:
                B.gehen(p, t, 1.9)
            W.location.x = B.misch(0.55, 2.05, seit)
            W.location.y = B.misch(7.35, 8.0, seit) + 1.7 * kipp
            W.location.z = 1.55 * hoch - 2.2 * B.weich(a, 1.7, 2.1)
            W.rotation_euler.x += 1.5 * kipp
            for i in (0, 1):
                B.arm(p, i, (0.3, -0.5, 1.0), w=hoch)
                p.hueften[i].rotation_euler.x += (-1, 1)[i] * 0.6 * kipp * B.welle(t, 3.0)

    return Szene((0.0, -7.4, 6.3), 35, (1.33, 0, 0), posieren, 4.0, dict(sowieso=SOWIESO, raus=RAUS))


def laden(aktion="uhren", **kw):
    """uhren    Papa kommt neun Tage zu spaet zur Arbeit, mit Bart. Der Chef
                liest Zeitung und schaut nicht auf. "kommt" ist sein Auftritt
       wecker   Gus haelt seinen Wecker hoch und bruellt
    Alles andere geht an die gemeinsame Szene laden."""
    if aktion not in ("uhren", "wecker"):
        return szenen.laden(aktion=aktion, **kw)
    wand = U.uhrenraum()
    chef = F.figur(name="haendler", pos=(1.3, 5.9, 0), ausdruck="platt", drehung=-0.15, **leute.HAENDLER)
    zeitung = F.leer("zeitung", (0, -0.98, 1.95), chef.wurzel)
    for sx in (-1, 1):
        F.klotz("zeitungsblatt", (sx * 0.40, 0, 0), (0.40, 0.012, 0.50), (0.97, 0.96, 0.90, 1), bevel=0, eltern=zeitung, rot=(0, 0, sx * 0.22))
        for i in range(5):
            F.klotz("zeile", (sx * 0.40, -0.02 - 0.0, 0.32 - i * 0.16), (0.30, 0.008, 0.028), (0.55, 0.55, 0.58, 1), bevel=0,
                    eltern=zeitung, rot=(0, 0, sx * 0.22))
    zeitung.location.z = 1.90
    if aktion == "uhren":
        papa = F.figur(name="papa", pos=(-1.2, 3.0, 0), drehung=0.9, ausdruck="froh", **leute.PAPA)
        leute.bart(papa, 0.9, (0.13, 0.12, 0.13, 1))
    else:
        gus = G.bauen(pos=(-1.0, 2.9, 0), tun="lurking", drehung=0.35)
        w = U.wecker(s=1.5)
    KOMMT = 0.4

    def posieren(t):
        U.ticken(wand, t)
        chef.zuruecksetzen()
        B.leben(chef, t, 1.4)
        for i in (0, 1):
            B.arm(chef, i, (0.30, -0.70, -0.55), (0.0, -1.0, 0.05))
        # Blaettert, mehr Anteilnahme gibt es nicht
        zeitung.rotation_euler.z = 0.10 * B.welle(t, 0.3)
        if aktion == "uhren":
            papa.zuruecksetzen()
            a = min(1.0, max(0.0, (t - KOMMT) / 1.2))
            if a < 1:
                B.weg(papa, (-5.0, 2.2), (-1.2, 3.0), a)
                B.gehen(papa, t, 1.8)
            else:
                B.leben(papa, t, 0.4)
                B.arm(papa, 1, (0.8, -0.2, 0.4), (0.2 + 0.5 * B.welle(t, 2.0), -0.1, 1.0), B.weich(t, 1.8, 2.0) * (1 - B.weich(t, 3.0, 3.3)))
        else:
            gus.zuruecksetzen()
            B.leben(gus, t, 0.3)
            B.huepfen(gus, t, 2.2, 0.35)
            B.arm(gus, 0, (0.25, -0.55, 1.0))
            B.faust(gus, t, 1, 0.9)
            B.bruellen(gus, t, 0.95)
            import bpy
            bpy.context.view_layer.update()
            w.halter.location = gus.ellenbogen[0].matrix_world @ B.Vector((0, 0, -1.15))
            w.halter.rotation_euler = (0, 0.30 * B.welle(t, 7), 0.1)
            w.stellen(7.0 + t * 3)

    return Szene(*LADENKAMERA, posieren, 4.0, dict(kommt=KOMMT) if aktion == "uhren" else None)


from gusgegen import gusgegen
import gusoma as O

SETS = dict(szenen.SETS, kueche=kueche, strasse=strasse, haltestelle=haltestelle, kapelle=kapelle, laden=laden,
            gusgegen=gusgegen, kueche3=O.kueche3, wange=O.wange, busbank=O.busbank, rakete=O.rakete)
