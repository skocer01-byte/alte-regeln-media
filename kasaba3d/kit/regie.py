"""Kurzschreibweisen ab Folge 8: Leute nach Namen, Posen, Wohnzimmer."""
import math
import bpy
import figur as F, raum as R, leben as L, bewegung as B, gus as G, kevin as K, leute
import szenen as S, draussen as D, bausteine as X

Szene = S.Szene
PI = math.pi
NACHBARN = dict(
    nachbar=dict(haut="warm", haar_stil="stacheln", haar_farbe="schwarz", hemd=(0.98, 0.62, 0.20, 1), hose=(0.28, 0.36, 0.58, 1)),
    nachbarin=dict(haut="mittel", haar_stil="lang", haar_farbe="blond", hemd=(0.36, 0.70, 0.84, 1), hose=(0.40, 0.30, 0.46, 1)),
    nachbar2=dict(haut="dunkel", haar_farbe="schwarz", hemd=(0.94, 0.80, 0.30, 1), hose=(0.30, 0.40, 0.36, 1)),
    nachbarin2=dict(haut="hell", haar_stil="lang", haar_farbe="schwarz", hemd=(0.94, 0.46, 0.56, 1), hose=(0.28, 0.30, 0.48, 1)),
    nachbar3=dict(haut="hell", haar_farbe="blond", hemd=(0.46, 0.76, 0.46, 1), hose=(0.40, 0.34, 0.30, 1)))
WER = dict(mom=leute.MAMA, papa=leute.PAPA, schwester=leute.SCHWESTER, oma=leute.OMA, opa=leute.OPA, tante=leute.TANTE,
           haendler=leute.HAENDLER, erzaehler=leute.ERZAEHLER, **NACHBARN)


def P(name, x=0.0, y=3.0, d=0.0, a=None, z=0.0, **kw):
    """Person nach Namen: Ort x, y, z, Drehung d (PI ist von hinten), Ausdruck a."""
    kw = dict(WER[name], **kw)
    if a:
        kw["ausdruck"] = a
    return F.figur(name=name, pos=(x, y, z), drehung=d, **kw)


def ruhe(fs, t, ph=0.0):
    """Alle zuruecksetzen und atmen lassen."""
    for i, f in enumerate(fs):
        f.zuruecksetzen()
        B.leben(f, t, ph + i * 1.1)


def ohne_beine(fs):
    """Beine ausblenden: fuer Leute in Fenstern und auf Gemaelden."""
    for f in fs:
        for h in f.hueften:
            for o in h.children_recursive:
                o.hide_render = o.hide_viewport = True


def an_aus(t, a, b, weg=0.15):
    return B.weich(t, a, a + weg) * (1 - B.weich(t, b, b + weg))


def beide(f, oben, unten=None, w=1.0):
    for i in (0, 1):
        B.arm(f, i, oben, unten, w)


def jubeln(f, t, w=1.0, hz=2.0):
    beide(f, (0.55, -0.1, 1.0), (0.1, -0.05, 1.0), w)
    B.huepfen(f, t, hz, 0.35, w)
    B.bruellen(f, 0.0, 0.5 * w)


def te(f, w=1.0):
    """Auszeit: ein T mit beiden Haenden vor der Brust."""
    B.arm(f, 0, (0.10, -0.85, -0.15), (-0.45, -0.45, 1.0), w)
    B.arm(f, 1, (0.45, -0.60, 0.40), (-1.0, -0.30, 0.05), w)


def zucken(f, w=1.0):
    """Schulterzucken."""
    beide(f, (0.55, -0.2, -0.7), (0.9, -0.4, 0.35), w)
    f.wurzel.location.z += 0.05 * w


def blick(f, x, y=None, w=1.0, neigen=0.0):
    """Kopf zu einem Punkt drehen, hoechstens 75 Grad."""
    p = f.wurzel.location
    ziel = math.atan2(x - p.x, -((y if y is not None else -8) - p.y))
    d = (ziel - f.wurzel.rotation_euler.z + PI) % (2 * PI) - PI
    B.kopf_drehen(f, max(-1.3, min(1.3, d)) * w, neigen * w)


def hand(f, i=1):
    """Ort der Hand in der Welt, nach dem Stellen aufrufen."""
    bpy.context.view_layer.update()
    return f.ellenbogen[i].matrix_world @ B.Vector((0, 0, -0.75))


def kam(x=0.0, y=-8.4, z=3.6, neig=1.49, lens=35):
    return (x, y, z), lens, (neig, 0, 0)


STR = D.KAMERA
GRUEN = (0.56, 0.80, 0.60, 1)
FX, FZ = 2.9, 4.5


def wohnzimmer(sofa=True, fernseher=True, farbe=GRUEN, seed=31):
    """Wohnzimmer der Familie. Das Fenster rechts hinten ist ein echtes Loch,
    davor auf der Strasse kann jemand vorbeigehen (y=10.2, z=0.9). Gibt
    (sofa, schirm) zurueck."""
    S._leer(S.RAUMLICHT)
    R.wand_mit_loechern(12, 7.4, 9.0, farbe, [(FX, FZ - 1.25, FZ + 1.25, 1.35)])
    for sx in (-1, 1):
        F.klotz("wand", (sx * 12, 3.6, 3.7), (0.25, 5.4, 3.7), farbe, bevel=0)
    F.klotz("decke", (0, 3.6, 7.6), (12, 6.3, 0.2), R.mix_hell(farbe), bevel=0)
    F.klotz("sockel", (0, 8.68, 0.22), (12, 0.09, 0.22), R.HOLZ, bevel=0.03)
    L.dielenboden(12, 9, (0.68, 0.46, 0.30, 1), seed=seed, brett=0.6)
    F.klotz("himmel", (0, 24, 8), (34, 0.2, 14), D.HIMMELBLAU, bevel=0, glut=0.35)
    F.klotz("gehweg", (0, 14, 0.5), (30, 5, 0.3), (0.80, 0.72, 0.60, 1), bevel=0)
    R.haus(5.4, 19, b=2.4, h=5.6, tiefe=1.6, reihen=3, seed=6, wand=(0.98, 0.60, 0.62, 1), fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    for dx, dz, sb, sh in ((0, 1.28, 1.48, 0.10), (0, -1.28, 1.48, 0.10), (1.40, 0, 0.10, 1.3), (-1.40, 0, 0.10, 1.3)):
        F.klotz("rahmen", (FX + dx, 8.72, FZ + dz), (sb, 0.10, sh), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("vorhang", (FX + sx * 1.72, 8.55, FZ), (0.34, 0.10, 1.5), (0.96, 0.66, 0.26, 1), bevel=0.07)
    R.bild(x=-2.9, z=4.9, tiefe=9, b=0.62, h=0.8, motiv=(0.36, 0.60, 0.86, 1))
    R.bild(x=-1.2, z=5.2, tiefe=9, b=0.42, h=0.42, motiv=(0.98, 0.56, 0.44, 1))
    R.teppich(0.0, 2.6, b=3.0, t_=1.8, farbe=(0.90, 0.46, 0.40, 1))
    R.deckenlampe(x=-2.6, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.6, y=4.6, z=6.4, an=True)
    so = X.sofa((-0.2, 5.4, 0)) if sofa else None
    sch = None
    if fernseher:
        F.klotz("fernsehtisch", (-3.5, 3.2, 0.45), (0.55, 0.85, 0.45), R.HOLZ, bevel=0.05, rot=(0, 0, -0.35))
        F.klotz("fernseher", (-3.5, 3.2, 1.65), (0.16, 0.95, 0.68), (0.14, 0.14, 0.18, 1), bevel=0.06, rot=(0, 0, -0.35))
        sch = F.klotz("bildschirm", (-3.34, 3.14, 1.65), (0.03, 0.84, 0.57), (0.50, 0.86, 1.0, 1), bevel=0, rot=(0, 0, -0.35), glut=1.2)
    return so, sch
