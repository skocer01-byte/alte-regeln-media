"""Die vier Sets von Folge 1.

Jede Funktion baut eine fertige Szene und gibt (kamera_position, brennweite,
kamera_drehung) zurueck.

Gegen den Baukasten-Eindruck wird ueberall nach denselben vier Mitteln
gearbeitet, siehe kit/leben.py: Farbstreuung je Objekt, leichte Schieflagen,
gegliederte Flaechen statt einer grossen, und Kram, der herumsteht.
"""
import bpy, sys, math, random
sys.path.insert(0, "/home/claude/kasaba3d/kit")
import figur as F, raum as R, gus as G, leben as L


def _leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    F._MATS.clear()
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    return sc


def _waende(breite, tiefe, hoehe, wand, seed=0):
    """Waende und Decke ohne Boden, der kommt gegliedert dazu."""
    rnd = random.Random(2000 + seed)
    t = [klotz_wand(0, tiefe, hoehe * 0.5, breite, 0.25, hoehe * 0.5, wand, rnd)]
    for sx in (-1, 1):
        t.append(klotz_wand(sx * breite, tiefe * 0.4, hoehe * 0.5,
                            0.25, tiefe * 0.6, hoehe * 0.5, wand, rnd))
    t.append(F.klotz("decke", (0, tiefe * 0.4, hoehe + 0.2),
                     (breite, tiefe * 0.7, 0.2), R.mix_hell(wand), bevel=0))
    t.append(F.klotz("sockel", (0, tiefe - 0.22, 0.22), (breite, 0.09, 0.22),
                     R.HOLZ, bevel=0.03))
    return t


def klotz_wand(x, y, z, bx, by, bz, farbe, rnd):
    return F.klotz("wand", (x, y, z), (bx, by, bz), L.streu(farbe, rnd, h=0.02, v=0.05),
                   bevel=0)


# ------------------------------------------------------------------ 1 Laden
def laden(gus_tun="arms_crossed"):
    """Eisenwarenladen. Hier streitet Gus um die letzte Kiste Birnen."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.19, 0.18, 1)
    rnd = random.Random(31)
    _waende(13, 9, 7.5, (0.66, 0.60, 0.50, 1), seed=1)
    L.fliesenboden(13, 9, a=(0.74, 0.70, 0.62, 1), b=(0.46, 0.42, 0.38, 1),
                   seed=1, kachel=1.15)
    # Regale, jedes etwas anders hoch, Kisten schief und gestreut
    for i, (x, hoehe) in enumerate(((-7.2, 4.9), (-3.7, 4.3), (3.7, 4.6), (7.2, 4.1))):
        R.regal(x, 8.2, b=1.5, h=hoehe, boeden=4)
        for b in range(4):
            for k in (-0.75, -0.02, 0.72):
                if rnd.random() < 0.78:
                    s = rnd.uniform(0.24, 0.31)
                    F.klotz("ware", (x + k + rnd.uniform(-0.05, 0.05), 8.2,
                                     hoehe * (b + 0.5) / 4 + s + 0.03),
                            (s, s * 0.78, s),
                            L.streu((0.74, 0.58, 0.34, 1), rnd, h=0.07, v=0.14),
                            bevel=0.03, rot=L.schief(rnd, 4))
    R.theke(x=0.0, y=4.6, b=3.4, h=1.3)
    # Die letzte Kiste, betont gross und mittig auf der Theke
    F.klotz("letzte_kiste", (0.1, 4.4, 1.78), (0.44, 0.36, 0.42),
            (0.84, 0.64, 0.34, 1), bevel=0.04, rot=L.schief(rnd, 3))
    # Kram auf und neben der Theke
    for fx in (-1.9, -1.5, 2.3):
        L.flasche(fx, 4.3, z=1.36, rnd=rnd)
    L.stuhl(-4.6, 2.4, rnd)
    L.eimer(5.4, 2.0, rnd)
    L.besen(6.6, 6.4, rnd)
    L.schild(0.0, 8.0, 6.0, b=2.2, h=0.52, rnd=rnd)
    for x in (-5.8, 5.8):
        for i in range(rnd.randint(2, 4)):
            s = rnd.uniform(0.3, 0.42)
            F.klotz("stapel", (x + rnd.uniform(-0.2, 0.2), 1.3 + rnd.uniform(-0.3, 0.3),
                               s + i * s * 1.92),
                    (s, s * 0.8, s), L.streu((0.70, 0.54, 0.32, 1), rnd, h=0.06, v=0.13),
                    bevel=0.035, rot=L.schief(rnd, 6))
    R.deckenlampe(x=-3.2, y=5.0, z=6.6, an=True)
    R.deckenlampe(x=3.4, y=5.2, z=6.6, an=True)
    F.figur(name="haendler", pos=(1.6, 5.9, 0), haut="mittel",
            hemd=(0.36, 0.44, 0.52, 1), hose=(0.28, 0.28, 0.30, 1),
            haar_stil="kurz", haar_farbe="grau", ausdruck="neutral",
            drehung=0.22, arm_winkel=(0.20, 0.20), blick=(-0.5, 0.0))
    G.bauen(pos=(-2.0, 3.0, 0), tun=gus_tun, drehung=0.55)
    return (-0.6, -10.5, 4.2), 36, (1.455, 0, 0)


# ------------------------------------------------------------------ 2 Gasse
def gasse(gus_tun="stomping"):
    """Gasse bei Nacht, jedes Fenster brennt."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.07, 0.09, 0.16, 1)
    rnd = random.Random(44)
    R.nachthimmel()
    # Pflaster als Einzelsteine, nicht als eine Platte
    L.fliesenboden(13, 26, a=(0.40, 0.39, 0.40, 1), b=(0.33, 0.33, 0.35, 1),
                   seed=7, kachel=1.3)
    for i in range(5):
        y = 4.0 + i * 3.4
        for sx in (-1, 1):
            R.haus(sx * (4.2 + i * 0.5), y, b=rnd.uniform(1.5, 1.9),
                   h=rnd.uniform(4.9, 6.4), tiefe=1.5, reihen=3,
                   seed=i * 2 + (sx > 0))
    # Markisen und Blumenkaesten brechen die Fronten auf
    L.markise(-4.3, 2.8, 2.9, b=1.4)
    L.markise(4.6, 6.2, 2.7, b=1.3, farbe=(0.30, 0.44, 0.52, 1))
    for (bx, by, bz) in ((-4.6, 2.7, 4.3), (4.9, 6.1, 4.0), (-5.1, 6.0, 3.8)):
        L.blumenkasten(bx, by, bz, rnd)
    L.waescheleine(-3.6, 3.6, 8.2, 5.6, rnd, stuecke=6)
    R.laterne(-2.6, 7.0, h=4.6)
    R.laterne(2.8, 13.0, h=4.6)
    L.eimer(-2.0, 3.2, rnd)
    for i in range(3):
        s = rnd.uniform(0.28, 0.4)
        F.klotz("gassenkiste", (2.4 + rnd.uniform(-0.3, 0.3), 3.0 + i * 0.1,
                                s + i * s * 1.9),
                (s, s * 0.82, s), L.streu((0.56, 0.42, 0.28, 1), rnd, h=0.05, v=0.13),
                bevel=0.035, rot=L.schief(rnd, 7))
    G.bauen(pos=(0.8, 5.2, 0), tun=gus_tun, drehung=-0.5)
    return (0.0, -4.5, 3.0), 30, (1.495, 0, 0)


# ------------------------------------------------------------ 3 Schlafzimmer
def schlafzimmer(birne_an=True, figur_da=True):
    """Das Zimmer der Schwester. Nur EINE Deckenlampe, das ist die Pointe."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.14, 0.16, 0.22, 1)
    rnd = random.Random(58)
    _waende(11, 9, 7.0, (0.56, 0.62, 0.68, 1), seed=3)
    L.dielenboden(11, 9, (0.60, 0.42, 0.28, 1), seed=3, brett=0.58)
    # Tapetenstreifen, bricht die grosse Wandflaeche auf
    for i in range(9):
        F.klotz("tapetenstreifen", (-9.0 + i * 2.3, 8.73, 3.6),
                (0.14, 0.02, 3.4),
                L.streu((0.50, 0.57, 0.64, 1), rnd, h=0.02, v=0.07), bevel=0)
    R.fenster(x=2.6, z=4.0, b=1.3, h=1.7, tiefe=9, vorhang=(0.66, 0.44, 0.34, 1))
    R.bett(x=-2.6, y=6.2, breit=1.6, lang=3.0)
    R.nachttisch(-0.3, 7.2)
    R.tischlampe(-0.3, 7.2, z=1.05, an=False)
    R.teppich(0.6, 2.6, b=2.6, t_=1.9)
    R.bild(x=-4.6, z=4.4, tiefe=9, b=0.6, h=0.75)
    R.bild(x=-6.0, z=3.6, tiefe=9, b=0.42, h=0.52, motiv=(0.56, 0.44, 0.36, 1))
    # Kram: Stuhl mit Kleidung, Schuhe, Buecher
    L.stuhl(4.2, 5.0, rnd, hoehe=1.5)
    F.klotz("kleidung", (4.2, 5.0, 1.12), (0.38, 0.30, 0.16),
            L.streu((0.66, 0.52, 0.40, 1), rnd), bevel=0.09, rot=L.schief(rnd, 10))
    for i, sx in enumerate((-0.25, 0.22)):
        F.klotz("schuh", (-0.6 + sx, 3.2 + i * 0.22, 0.12), (0.22, 0.36, 0.12),
                L.streu((0.34, 0.28, 0.26, 1), rnd), bevel=0.05,
                rot=(0, 0, rnd.uniform(-0.5, 0.5)))
    for i in range(3):
        F.klotz("buch", (-0.3, 7.2, 1.14 + i * 0.09), (0.26, 0.19, 0.045),
                L.streu((0.58, 0.32, 0.30, 1), rnd, h=0.16, v=0.2), bevel=0.02,
                rot=(0, 0, rnd.uniform(-0.2, 0.2)))
    R.deckenlampe(x=0.6, y=4.6, z=6.1, an=birne_an)
    if figur_da:
        F.figur(name="schwester", pos=(1.6, 3.2, 0), haut="hell",
                hemd=(0.84, 0.72, 0.42, 1), hose=(0.40, 0.44, 0.60, 1),
                haar_stil="lang", haar_farbe="braun",
                ausdruck="schreck" if not birne_an else "neutral",
                gross=0.82, blick=(0.0, 0.15))
    return (0.4, -8.2, 3.9), 36, (1.450, 0, 0)


# -------------------------------------------------------------- 4 Stadt
def stadt(dunkles_fenster=True):
    """Totale auf die Stadt. Jedes Fenster brennt, bis auf eines."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.08, 0.14, 1)
    rnd = random.Random(72)
    R.nachthimmel(hoehe=30)
    L.fliesenboden(20, 26, a=(0.29, 0.29, 0.33, 1), b=(0.24, 0.24, 0.28, 1),
                   seed=9, kachel=1.6)
    n = 0
    for ry, (y, hoehe, breit) in enumerate(((5.0, 4.4, 1.7), (11.5, 6.2, 2.2))):
        anzahl = 6 + ry * 2
        for i in range(anzahl):
            x = (i - (anzahl - 1) / 2) * (breit * 2.5)
            R.haus(x + rnd.uniform(-0.25, 0.25), y + (i % 2) * 0.9 + rnd.uniform(-0.3, 0.3),
                   b=breit * rnd.uniform(0.88, 1.12),
                   h=hoehe * rnd.uniform(0.82, 1.22),
                   tiefe=breit * 0.9, reihen=2 + (i % 2), seed=n)
            n += 1
    for lx in (-9.0, 0.0, 9.0):
        R.laterne(lx + rnd.uniform(-0.4, 0.4), 2.4, h=4.0 + rnd.uniform(-0.2, 0.3))
    if dunkles_fenster:
        F.klotz("dunkles_fenster", (2.1, 5.0 - 1.7 * 0.9 - 0.04, 4.4 * 0.36),
                (0.31, 0.05, 0.39), (0.06, 0.07, 0.10, 1), bevel=0.02)
    return (0.0, -9.5, 4.4), 30, (1.470, 0, 0)


SETS = {"laden": laden, "gasse": gasse, "schlafzimmer": schlafzimmer, "stadt": stadt}
