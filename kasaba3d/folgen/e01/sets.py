"""Die Szenen von Folge 1.

Jede Funktion baut eine fertige Szene und gibt eine Szene zurueck. Die laesst
sich wie frueher als (kamera_position, brennweite, kamera_drehung) auspacken
und hat ausserdem:

    s.posieren(sekunden)   stellt alles auf diesen Zeitpunkt, vor jedem Bild
    s.dauer                vorgesehene Laenge in Sekunden
    s.marken               Zeitpunkte zum Anlegen an Ton und Schnitt

posieren haengt nur von der Zeit ab, Bilder lassen sich also einzeln und in
beliebiger Reihenfolge rendern. Nach s.dauer laeuft die Ruhebewegung weiter,
eine Einstellung darf also laenger stehen.

Gegen den Baukasten-Eindruck wird ueberall nach denselben vier Mitteln
gearbeitet, siehe kit/leben.py: Farbstreuung je Objekt, leichte Schieflagen,
gegliederte Flaechen statt einer grossen, und Kram, der herumsteht.
"""
import bpy, sys, os, math, random
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit")
sys.path.insert(0, os.path.normpath(KIT))
import figur as F, raum as R, gus as G, leben as L, bewegung as B

# Festes Aussehen der Nebenfiguren dieser Folge, damit sie in jeder Szene
# dieselben sind.
HAENDLER = dict(haut="mittel", hemd=(0.36, 0.44, 0.52, 1),
                hose=(0.28, 0.28, 0.30, 1), haar_stil="kurz", haar_farbe="grau")
SCHWESTER = dict(haut="hell", hemd=(0.84, 0.72, 0.42, 1),
                 hose=(0.40, 0.44, 0.60, 1), haar_stil="lang",
                 haar_farbe="braun", gross=0.82)
KARTON = (0.84, 0.64, 0.34, 1)


class Szene(tuple):
    def __new__(cls, kam, lens, rot, posieren=None, dauer=4.0, marken=None):
        s = super().__new__(cls, (kam, lens, rot))
        s.kam, s.lens, s.rot = kam, lens, rot
        s.dauer, s.marken = dauer, dict(marken or {})
        s._posieren = posieren
        s.posieren(0.0)
        return s

    def posieren(self, sekunden):
        if self._posieren:
            self._posieren(float(sekunden))


def _leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    F._MATS.clear()
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    return sc


class Licht:
    """Schaltbare Lampe samt Abdunkeln der ganzen Szene.

    In EEVEE macht die Lichtquelle die Arbeit. Workbench kennt kein
    Szenenlicht, dort wird stattdessen die Anzeigefarbe aller Materialien
    heruntergezogen. Beides haengt am selben Regler: setzen(1) ist an,
    setzen(0) ist aus. EEVEE liest die Anzeigefarbe nicht, also dunkelt
    nichts doppelt ab."""

    def __init__(self, teile, dunkel=(0.20, 0.25, 0.42), ausser=()):
        self.birne = next(o for o in teile if o.name.startswith("birne"))
        self.quelle = next(o for o in teile if o.type == 'LIGHT')
        F.beweglich([self.birne])
        self.energie = self.quelle.data.energy
        # Eigenes Material, sonst schaltet die zweite Lampe im Raum mit
        self.stoff = self.birne.data.materials[0].copy()
        self.birne.data.materials[0] = self.stoff
        self.knoten = self.stoff.node_tree.nodes["Principled BSDF"]
        self.dunkel = dunkel
        fest = {m.name for o in ausser if o.type == 'MESH' for m in o.data.materials}
        fest.add(self.stoff.name)
        self.stoffe = [(m, tuple(m.diffuse_color)) for m in bpy.data.materials
                       if m.name not in fest]
        # Mondlicht, nur im Dunkeln. Ganz schwarz waere im Hochformat auf
        # dem Handy einfach ein kaputtes Bild.
        self.mond = None

    def mondlicht(self, ort, ziel, energie=260, groesse=3.0):
        d = bpy.data.lights.new("mond", 'AREA')
        d.color, d.size = (0.48, 0.62, 1.0), groesse
        o = bpy.data.objects.new("mond", d)
        bpy.context.scene.collection.objects.link(o)
        o.location = ort
        from mathutils import Vector
        o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
        self.mond = (o, energie)

    def setzen(self, w):
        self.quelle.data.energy = self.energie * w
        self.knoten.inputs["Emission Strength"].default_value = R.GLUT * w
        self.knoten.inputs["Base Color"].default_value = [
            B.misch(a, b, w) for a, b in zip(R.BIRNE_AUS, R.BIRNE_AN)]
        if self.mond:
            self.mond[0].data.energy = self.mond[1] * (1 - w)
        self.stoff.diffuse_color = R.BIRNE_AN if w > 0.5 else R.BIRNE_AUS
        for m, c in self.stoffe:
            m.diffuse_color = [B.misch(c[k] * self.dunkel[k], c[k], w) for k in range(3)] + [1]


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
def laden(gus_tun="arms_crossed", birne_faellt=True):
    """Eisenwarenladen. Hier streitet Gus um die letzte Kiste Birnen.

    Mit birne_faellt greift er bei "griff" nach der Kiste und zerrt daran.
    Dabei springt eine Birne heraus, faellt auf den Boden und rollt rechts
    aus dem Bild. Niemand hebt sie auf. Das ist die Birne, die im Zimmer der
    Schwester fehlt, siehe gus.md. Ohne birne_faellt wird nur gestritten."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.19, 0.18, 1)
    rnd = random.Random(31)
    _waende(13, 9, 7.5, (0.66, 0.60, 0.50, 1), seed=1)
    L.fliesenboden(13, 9, a=(0.74, 0.70, 0.62, 1), b=(0.46, 0.42, 0.38, 1),
                   seed=1, kachel=1.15, vorn=-7.0)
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
    kiste = birnenkiste((0.35, 4.35, 1.36))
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
    haendler = F.figur(name="haendler", pos=(1.6, 5.9, 0), ausdruck="neutral",
                       drehung=-0.40, blick=(-0.5, 0.0), **HAENDLER)
    gus = G.bauen(pos=(-1.35, 3.0, 0), tun=gus_tun, drehung=0.80)
    lose, birne = R.gluehbirne()
    GRIFF, RAUS = 2.4, 3.2
    # Bahn der Birne: ueber die Thekenkante, dann nach rechts vorn weg
    START, KANTE = (0.45, 4.0), (0.95, 3.10)

    def posieren(t):
        gus.zuruecksetzen()
        haendler.zuruecksetzen()
        greift = B.weich(t, GRIFF, GRIFF + 0.35) if birne_faellt else 0.0
        haelt = greift * (1 - B.weich(t, RAUS + 0.7, RAUS + 1.2))
        ruck = haelt * B.welle(t, 3.2)
        kiste.location.x = 0.35 - 0.22 * haelt + 0.07 * ruck
        kiste.rotation_euler = (0, -0.10 * haelt + 0.09 * ruck, 0.10 * ruck)
        B.leben(gus, t, 0.3)
        B.reden(gus, t)
        gus.wurzel.location.z += 0.05 * abs(B.welle(t, 1.6))
        if haelt > 0:
            gus.wurzel.rotation_euler.x += 0.10 * haelt
            B.arm_zu(gus, 1, (kiste.location.x - 0.45, 4.0, 1.85), haelt)
            B.arm_zu(gus, 0, (kiste.location.x - 0.45, 3.9, 1.70), haelt)
        # Erst schuettelt der Haendler den Kopf, dann schaut er der Birne nach
        B.leben(haendler, t, 1.9)
        B.kopf_drehen(haendler, 0.20 * B.welle(t, 0.9) * (1 - B.weich(t, RAUS, RAUS + 0.3))
                      + 0.75 * B.weich(t, RAUS + 0.3, RAUS + 0.9),
                      -0.18 * B.weich(t, RAUS + 0.3, RAUS + 0.9))
        # Ein Finger hoch: eine pro Haushalt
        f = B.weich(t, 0.5, 0.9) * (1 - B.weich(t, RAUS - 0.2, RAUS + 0.2))
        B.arm(haendler, 1, (0.5, -0.5, -0.5), (0.1, -0.25, 1.0), f)
        # Die Birne
        sichtbar = birne_faellt and t >= RAUS
        for o in birne:
            o.hide_render = not sichtbar
        r = max(0.0, t - RAUS)
        a = min(1.0, r / 0.45)
        z, _ = B.fallen(r - 0.18, 2.05, 0.17)
        rollt = max(0.0, r - 0.45)
        weg = 2.7 * rollt + 0.35 * rollt * rollt
        lose.location = (B.misch(START[0], KANTE[0], a) + weg * 0.80,
                         B.misch(START[1], KANTE[1], a) - weg * 0.60,
                         z + 0.35 * math.sin(min(1.0, r / 0.36) * math.pi) * (r < 0.36))
        lose.rotation_euler = (1.45, 0, 0.9 - 5.0 * r)

    return Szene((-0.6, -10.5, 4.2), 36, (1.455, 0, 0), posieren, 6.0,
                 dict(griff=GRIFF, birne_raus=RAUS, birne_boden=RAUS + 0.6))


def birnenkiste(loc, eltern=None, s=1.0):
    """Gus' offene Kiste mit Gluehbirnen. Drehpunkt am Boden der Kiste."""
    h = F.leer("letzte_kiste", loc, eltern)
    F.klotz("kiste", (0, 0, 0.36 * s), (0.46 * s, 0.36 * s, 0.36 * s), KARTON,
            bevel=0.04, eltern=h)
    F.klotz("kisteninnen", (0, 0, 0.715 * s), (0.40 * s, 0.30 * s, 0.01),
            (0.40, 0.29, 0.16, 1), bevel=0, eltern=h)
    for i in range(6):
        b, _ = R.gluehbirne(((i % 3 - 1) * 0.25 * s, (i // 3 - 0.5) * 0.28 * s, 0.78 * s),
                            r=0.12 * s, eltern=h)
        b.rotation_euler = (math.pi, 0, 0)
    # Aufgemalte Birne auf der Vorderseite, damit klar ist, was drin ist
    F.kugel("kistenbild", (0, -0.35 * s, 0.42 * s), 0.13 * s, R.BIRNE_AN, eltern=h).scale.y = 0.15
    F.klotz("kistenbild", (0, -0.36 * s, 0.24 * s), (0.06 * s, 0.015, 0.05 * s),
            (0.45, 0.42, 0.38, 1), bevel=0.01, eltern=h)
    return h


# ------------------------------------------------------------------ 2 Gasse
def gasse(gus_tun="stomping", schwester=True):
    """Gasse bei Nacht, jedes Fenster brennt.

    Vorn steht die Schwester und fragt. Hinten stapft Gus klein mit seiner
    Kiste durchs Bild davon."""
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
    waesche = F.beweglich([o for o in L.waescheleine(-3.6, 3.6, 8.2, 5.6, rnd, stuecke=6)
                           if o.name.startswith("waesche")])
    haengt = [(o, o.location.copy(), o.rotation_euler.y) for o in waesche]
    R.laterne(-2.6, 7.0, h=4.6)
    R.laterne(2.8, 13.0, h=4.6)
    L.eimer(-2.0, 3.2, rnd)
    for i in range(3):
        s = rnd.uniform(0.28, 0.4)
        F.klotz("gassenkiste", (2.4 + rnd.uniform(-0.3, 0.3), 3.0 + i * 0.1,
                                s + i * s * 1.9),
                (s, s * 0.82, s), L.streu((0.56, 0.42, 0.28, 1), rnd, h=0.05, v=0.13),
                bevel=0.035, rot=L.schief(rnd, 7))
    laeuft = gus_tun == "stomping"
    gus = G.bauen(pos=(0.8, 7.5, 0), tun="lurking" if laeuft else gus_tun, drehung=-0.5)
    if laeuft:
        # Kiste unterm Arm, der Arm liegt aussen darum
        birnenkiste((0.98, -0.05, 1.42), gus.wurzel, s=0.95).rotation_euler.z = math.pi / 2
    kind = None
    if schwester:
        kind = F.figur(name="schwester", pos=(-0.75, 2.6, 0), drehung=0.30,
                       ausdruck="neutral", blick=(0.2, 0.7), **SCHWESTER)

    def posieren(t):
        for i, (o, ort, kipp) in enumerate(haengt):
            w = 0.16 * B.welle(t, 0.33, i * 0.7)
            hh = o.dimensions.z * 0.5
            o.rotation_euler.x = w
            o.location = (ort.x, ort.y + math.sin(w) * hh, ort.z + (1 - math.cos(w)) * hh)
        gus.zuruecksetzen()
        if laeuft:
            B.weg(gus, (1.9, 11.0), (1.0, 23.0), min(1.0, t / 6.0))
            B.gehen(gus, t, hz=1.35, stampfen=1.0, arme=(True, False))
            B.arm(gus, 1, (0.75, -0.25, -0.55), (0.25, -0.55, -0.55))
        else:
            B.leben(gus, t, 0.3)
            B.reden(gus, t)
        if kind:
            kind.zuruecksetzen()
            B.leben(kind, t, 0.8)
            B.kopf_drehen(kind, 0.25 * B.weich(t, 1.6, 2.2) - 0.45 * B.weich(t, 3.0, 3.6), 0.10)
            B.reden(kind, t, B.weich(t, 0.4, 0.6) * (1 - B.weich(t, 1.6, 1.8)))
            a = B.weich(t, 0.3, 0.7) * (1 - B.weich(t, 1.7, 2.2))
            B.arm(kind, 1, (0.6, -0.8, 0.1), (0.35, -0.6, 0.9), a)

    return Szene((0.0, -4.5, 3.0), 30, (1.495, 0, 0), posieren, 5.0,
                 dict(frage=0.4, frage_ende=1.7))


# ------------------------------------------------------------ 3 Schlafzimmer
def _zimmer(birne_an=True):
    """Das Zimmer der Schwester. Nur EINE Deckenlampe, das ist die Pointe.
    Gibt die Teile der Deckenlampe zurueck."""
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
    # Lichtschalter neben dem Bett
    F.klotz("schalterplatte", (-0.62, 8.70, 2.75), (0.17, 0.03, 0.24),
            (0.90, 0.88, 0.82, 1), bevel=0.03)
    return R.deckenlampe(x=0.6, y=4.6, z=6.1, an=birne_an)


ZIMMERKAMERA = ((0.4, -8.2, 3.9), 36, (1.450, 0, 0))


def schlafzimmer(birne_an=True, figur_da=True, bewohner="schwester"):
    """Das Zimmer in Ruhe. bewohner="schatten" ist das Schlussbild: das Licht
    brennt, und was darin steht, ist nicht mehr die Schwester."""
    _zimmer(birne_an)
    f = augen = None
    if figur_da and bewohner == "schatten":
        f, augen = schattenfigur((0.9, 4.0, 0), gross=0.95)
    elif figur_da:
        f = F.figur(name="schwester", pos=(1.6, 3.2, 0),
                    ausdruck="schreck" if not birne_an else "neutral",
                    blick=(0.0, 0.15), **SCHWESTER)

    def posieren(t):
        if not f:
            return
        f.zuruecksetzen()
        if augen:
            # Atmet kaum und blinzelt nie. Nur der Kopf kippt langsam.
            f.kopf.rotation_euler.y += 0.34 * B.weich(t, 1.2, 3.4)
            f.wurzel.rotation_euler.y += 0.012 * B.welle(t, 0.12)
        else:
            B.leben(f, t, 0.8)
            B.kopf_drehen(f, -0.45 * B.weich(t, 1.0, 1.7) + 0.45 * B.weich(t, 2.8, 3.4),
                          0.22 * B.weich(t, 1.0, 1.7) * (1 - B.weich(t, 2.8, 3.4)))

    return Szene(*ZIMMERKAMERA, posieren, 4.0)


SCHWARZ = (0.022, 0.020, 0.032, 1)


def schattenfigur(pos, gross=1.0):
    """Der Schatten: Umriss der Schwester, ganz schwarz, zwei blasse Augen.
    Gibt (figur, augen) zurueck."""
    p = dict(SCHWESTER, gross=gross)
    f = F.figur(name="schatten", pos=pos, ausdruck="neutral", **p)
    schwarz = F.mat("schatten", SCHWARZ, 1.0)
    schwarz.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    weg = ("pupille", "braue", "mund")
    augen = []
    for o in list(f.teile):
        if o.type != 'MESH':
            continue
        art = o.name.split(".")[0]
        if art in weg:
            o.hide_render = True
        elif art == "auge_w":
            hell = (0.86, 0.90, 1.0, 1)
            o.data.materials[0] = F.mat("schattenauge", hell, glut=2.2)
            o.color = hell
            augen.append(o)
        else:
            o.data.materials[0] = schwarz
            o.color = SCHWARZ
    return f, augen


def schatten():
    """Sie legt den Schalter um, es wird dunkel, ihr Schatten steht von der
    Wand auf.

    Marken: schalter (Klick, Licht aus), regen (der Schatten auf der Wand
    bewegt sich, obwohl sie still steht), aufstehen (er loest sich von der
    Wand), augen (die Augen gehen auf), umdrehen (sie dreht sich zu ihm)."""
    lampe = _zimmer(True)
    WAND = 8.36                       # vor Vorhang und Fenster
    kind = F.figur(name="schwester", pos=(-0.75, 3.0, 0), drehung=0.0,
                   ausdruck="angst", blick=(0.0, 0.1), **SCHWESTER)
    s, augen = schattenfigur((1.45, WAND, 0), gross=1.0)
    koerper = [o for o in s.teile if o.type == 'MESH' and o not in augen]
    stoff = koerper[0].data.materials[0]
    haut = stoff.node_tree.nodes["Principled BSDF"]
    # Schnur statt Wandschalter: sie steht mitten im Zimmer und zieht daran,
    # so sind Hand, Lampe und Schatten in EINEM Bild
    schnur = F.klotz("schnur", (0, 0, -1.55), (0.022, 0.022, 1.55), (0.85, 0.80, 0.70, 1),
                     bevel=0, eltern=F.leer("schnurhalter", (0.0, 0.0, 6.2)))
    knauf = F.klotz("schnurknauf", (0, 0, -3.14), (0.07, 0.07, 0.10), (0.80, 0.34, 0.26, 1),
                    bevel=0.03, eltern=schnur.parent)
    schnur.parent.location = (0.08, 3.0, 6.4)
    licht = Licht(lampe, ausser=[o for o in s.teile if o.type == 'MESH'])
    licht.mondlicht((4.6, 0.5, 6.4), (0.4, 6.0, 1.6), energie=110)
    welt = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]
    M = dict(schalter=1.6, regen=2.6, aufstehen=3.6, augen=5.2, umdrehen=5.9)

    def posieren(t):
        # Licht: Klick, ein kurzes Nachflackern, aus
        d = t - M["schalter"]
        w = 1.0 if d < 0 else 0.0
        if 0.10 < d < 0.17:
            w = 0.55
        licht.setzen(w)
        welt.default_value = B.misch(0.45, 1.0, w)
        # Schwester
        kind.zuruecksetzen()
        B.leben(kind, t, 0.8, 1.0 if d < 0 else 0.5)
        zug = B.weich(t, 0.3, 0.9) * (1 - B.weich(t, 1.9, 2.4))
        ruck = 0.16 * math.exp(-((d + 0.02) / 0.10) ** 2)
        schnur.parent.location.z = 6.4 - ruck
        schnur.parent.rotation_euler.y = 0.05 * B.weich(d, 0.0, 0.2) * math.exp(-max(0, d) * 0.6) * B.welle(d, 0.7)
        B.arm_zu(kind, 1, (0.08, 2.9, 3.25 - ruck), zug)
        B.kopf_drehen(kind, 0.25 * zug, 0.12 * zug)
        um = B.weich(t, M["umdrehen"], M["umdrehen"] + 1.3)
        kind.wurzel.rotation_euler.z += 2.35 * um
        kind.wurzel.location.x -= 0.5 * B.weich(t, M["umdrehen"] + 1.3, M["umdrehen"] + 2.0)
        # Schatten. Flach heisst: in der Tiefe fast auf null gestaucht.
        s.zuruecksetzen()
        # Bei Licht ein grauer Schatten, erst im Dunkeln wird er schwarz
        f = SCHWARZ if d >= 0 else (0.26, 0.29, 0.33, 1)
        haut.inputs["Base Color"].default_value = f
        stoff.diffuse_color = f
        auf = B.weich(t, M["aufstehen"], M["aufstehen"] + 1.5)
        reg = B.weich(t, M["regen"], M["regen"] + 0.5)
        W = s.wurzel
        W.scale = (1.0 + 0.16 * auf, B.misch(0.012, 1.10, auf), 1.0 + 0.16 * auf)
        W.location.y = B.misch(WAND, 6.0, auf)
        # Er kippt zuerst vor wie ein Blatt, das sich von der Wand loest
        W.rotation_euler.x = 0.30 * math.sin(auf * math.pi)
        W.rotation_euler.z = -0.32 * auf
        s.kopf.rotation_euler.y += reg * 0.24 * (1 - auf) + 0.20 * B.weich(t, M["augen"], M["augen"] + 1.6)
        for i, sch in enumerate(s.schultern):
            sch.rotation_euler.y += (-1, 1)[i] * (0.30 * reg - 0.12 * auf) * (1 + 0.2 * B.welle(t, 0.5, i))
        # Solange das Licht brennt, ist er ein gewoehnlicher weicher Schatten:
        # er bewegt sich mit ihr mit
        if d < 0:
            B.arm(s, 1, (0.5, 0.0, 0.8), w=zug)
        lid = B.weich(t, M["augen"], M["augen"] + 0.25)
        for o in augen:
            o.hide_render = lid <= 0.01
            o.scale = (1, 1, max(0.02, 0.42 * lid))

    return Szene(*ZIMMERKAMERA, posieren, 8.5, M)


# --------------------------------------------------------------- Alltag
def alltag(aktion="wechseln"):
    """Kueche mit zwei Birnen, so lebt die Stadt damit.

    wechseln   ein Kind steht auf dem Hocker und dreht eine Birne ein, der
               Vater haelt den Hocker. Bei "an" geht sie an.
    trick      dieselbe Kueche, die linke Birne geht bei "aus" aus, die
               rechte brennt weiter und es passiert nichts. Fuer den Satz
               "One can go out, if the other is already burning"."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.18, 0.15, 1)
    rnd = random.Random(83)
    _waende(11, 9, 7.0, (0.70, 0.66, 0.50, 1), seed=6)
    L.fliesenboden(11, 9, a=(0.76, 0.72, 0.62, 1), b=(0.44, 0.52, 0.50, 1), seed=6,
                   kachel=1.2)
    R.fenster(x=3.0, z=4.1, b=1.2, h=1.3, tiefe=9, vorhang=(0.44, 0.56, 0.50, 1))
    # Kuechenzeile
    F.klotz("schrank", (-2.6, 8.1, 0.75), (2.6, 0.6, 0.75), (0.50, 0.60, 0.58, 1), bevel=0.05)
    F.klotz("platte", (-2.6, 8.05, 1.56), (2.7, 0.7, 0.07), R.HOLZ_HELL, bevel=0.03)
    for i in range(4):
        F.klotz("schranktuer", (-4.4 + i * 1.22, 7.48, 0.78), (0.52, 0.04, 0.58),
                L.streu((0.56, 0.66, 0.63, 1), rnd), bevel=0.03)
        F.klotz("knopf", (-4.05 + i * 1.22, 7.42, 1.1), (0.05, 0.05, 0.05), R.MESSING, bevel=0.02)
    R.regal(-2.6, 8.45, b=1.9, h=1.0, boeden=1)
    # Vorrat: ueberall liegen Ersatzbirnen
    for i in range(5):
        b, _ = R.gluehbirne((-4.3 + i * 0.72, 7.85, 1.80), r=0.16)
        b.rotation_euler = (math.pi, 0, 0)
    for i in range(4):
        L.flasche(-1.0 + i * 0.3, 8.1, z=1.62, rnd=rnd)
    R.bild(x=0.7, z=4.4, tiefe=9, b=0.55, h=0.7, motiv=(0.72, 0.58, 0.34, 1))
    L.stuhl(3.6, 5.6, rnd)
    wechsel = aktion == "wechseln"
    TIEF = 4.75 if wechsel else 5.9
    a = R.deckenlampe(x=-0.05 if wechsel else -0.75, y=4.2, z=TIEF, an=True, kabel=7.0 - TIEF)
    b = R.deckenlampe(x=1.9 if wechsel else 1.45, y=4.2, z=5.9, an=True, kabel=1.1)
    # Es bleibt immer eine an, deshalb wird die Szene kaum dunkler
    licht = Licht(a, dunkel=(0.86, 0.84, 0.82), ausser=b)
    if wechsel:
        F.klotz("hocker", (-0.95, 4.3, 1.62), (0.58, 0.52, 0.08), R.HOLZ, bevel=0.04)
        for dx in (-0.42, 0.42):
            for dy in (-0.36, 0.36):
                F.klotz("hockerbein", (-0.95 + dx, 4.3 + dy, 0.78), (0.07, 0.07, 0.78),
                        R.HOLZ, bevel=0.02)
        kind = F.figur(name="kind", pos=(-0.95, 4.3, 1.70), haut="warm",
                       hemd=(0.36, 0.62, 0.56, 1), hose=(0.36, 0.32, 0.42, 1),
                       haar_stil="stacheln", haar_farbe="schwarz", ausdruck="froh",
                       gross=0.72, drehung=0.25, blick=(0, 0.6))
        vater = F.figur(name="vater", pos=(1.75, 4.8, 0), haut="warm",
                        hemd=(0.62, 0.40, 0.42, 1), hose=(0.30, 0.32, 0.38, 1),
                        haar_farbe="schwarz", drehung=-0.45, blick=(-0.4, 0.4))
        leute = [(kind, 0.4), (vater, 2.0)]
    else:
        vater = F.figur(name="vater", pos=(-1.1, 4.8, 0), haut="warm",
                        hemd=(0.62, 0.40, 0.42, 1), hose=(0.30, 0.32, 0.38, 1),
                        haar_farbe="schwarz", drehung=0.12, blick=(0, 0.5))
        kind = F.figur(name="kind", pos=(1.4, 3.9, 0), haut="warm",
                       hemd=(0.36, 0.62, 0.56, 1), hose=(0.36, 0.32, 0.42, 1),
                       haar_stil="stacheln", haar_farbe="schwarz",
                       gross=0.72, drehung=-0.12, blick=(0, 0.6))
        leute = [(kind, 0.4), (vater, 2.0)]
    AN = 2.2

    def posieren(t):
        if wechsel:
            licht.setzen(1.0 if t >= AN and not AN + 0.08 < t < AN + 0.16 else 0.0)
        else:
            licht.setzen(1.0 if t < AN or AN + 0.08 < t < AN + 0.16 else 0.0)
        for f, ph in leute:
            f.zuruecksetzen()
            B.leben(f, t, ph)
        if wechsel:
            dreht = 1 - B.weich(t, AN - 0.1, AN + 0.1)
            runter = 1 - B.weich(t, AN + 0.3, AN + 0.8)
            B.arm_zu(kind, 1, (-0.05, 4.2, 4.55), runter)
            kind.schultern[1].rotation_euler.z += 0.35 * dreht * B.welle(t, 1.8)
            B.kopf_drehen(kind, 0.15, 0.30 * runter)
            # Danach stolz die Arme hoch
            jubel = B.weich(t, AN + 0.8, AN + 1.1)
            for i in (0, 1):
                B.arm(kind, i, (0.8, -0.1, 0.5 + 0.12 * B.welle(t, 2.2)), (0.2, -0.1, 1.0), jubel)
            B.kopf_drehen(vater, 0.0, 0.20 * runter - 0.08)
            B.arm(vater, 0, (0.35, -0.8, -0.5), (0.35, -0.9, -0.15), 1.0)
        else:
            hoch = B.weich(t, AN + 0.2, AN + 0.5) * (1 - B.weich(t, AN + 1.8, AN + 2.3))
            for f, ph in leute:
                B.kopf_drehen(f, 0.0, 0.28 * hoch)
            zuck = B.weich(t, AN + 2.0, AN + 2.3) * (1 - B.weich(t, AN + 2.7, AN + 3.0))
            for i in (0, 1):
                B.arm(vater, i, (0.45, -0.25, -0.8), (0.9, -0.5, 0.35), zuck)

    return Szene((0.3, -8.0, 4.0), 36, (1.475, 0, 0), posieren, 5.5,
                 {"an" if wechsel else "aus": AN})


# -------------------------------------------------------------- 4 Stadt
def stadt(dunkles_fenster=True, geht_aus=None):
    """Totale auf die Stadt. Jedes Fenster brennt, bis auf eines.

    Mit geht_aus (Sekunden) brennt auch dieses am Anfang und erlischt dann
    vor den Augen des Zuschauers."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.08, 0.14, 1)
    rnd = random.Random(72)
    R.nachthimmel(hoehe=30)
    L.fliesenboden(20, 26, a=(0.29, 0.29, 0.33, 1), b=(0.24, 0.24, 0.28, 1),
                   seed=9, kachel=1.6)
    n = 0
    DUNKLES = (3, 3)         # Hausnummer, Fensternummer
    for ry, (y, hoehe, breit) in enumerate(((5.0, 4.4, 1.7), (11.5, 6.2, 2.2))):
        anzahl = 6 + ry * 2
        for i in range(anzahl):
            x = (i - (anzahl - 1) / 2) * (breit * 2.5)
            teile = R.haus(x + rnd.uniform(-0.25, 0.25), y + (i % 2) * 0.9 + rnd.uniform(-0.3, 0.3),
                   b=breit * rnd.uniform(0.88, 1.12),
                   h=hoehe * rnd.uniform(0.82, 1.22),
                   tiefe=breit * 0.9, reihen=2 + (i % 2), seed=n,
                   dunkel=(DUNKLES[1],) if dunkles_fenster and geht_aus is None
                   and n == DUNKLES[0] else ())
            if n == DUNKLES[0] and (dunkles_fenster or geht_aus is not None):
                eins = next(o for o in teile if o.get("fenster") == DUNKLES[1])
                eins.name = "dunkles_fenster"      # Ziel fuer die Kamera
                quelle = teile[teile.index(eins) + 2] if geht_aus is not None else None
            n += 1
    for lx in (-9.0, 0.0, 9.0):
        R.laterne(lx + rnd.uniform(-0.4, 0.4), 2.4, h=4.0 + rnd.uniform(-0.2, 0.3))
    if geht_aus is not None:
        # Eigenes Material, sonst ginge jedes gleichfarbige Fenster mit aus
        F.beweglich([eins])
        eins.data.materials[0] = eins.data.materials[0].copy()
        k = eins.data.materials[0].node_tree.nodes["Principled BSDF"].inputs
        hell, energie = tuple(eins.color), quelle.data.energy

    def posieren(t):
        if geht_aus is None:
            return
        d = t - geht_aus
        an = d < 0 or 0.09 < d < 0.16 or 0.26 < d < 0.30
        eins.color = hell if an else (0.09, 0.10, 0.14, 1)
        k["Base Color"].default_value = eins.color
        eins.data.materials[0].diffuse_color = eins.color
        k["Emission Strength"].default_value = 2.5 if an else 0.0
        quelle.data.energy = energie if an else 0.0

    return Szene((0.0, -9.5, 4.4), 30, (1.470, 0, 0), posieren, 4.0,
                 {} if geht_aus is None else dict(aus=geht_aus))


# ---------------------------------------------------------- 5 Gus' Fenster
def _fassade(loch, breite=9.0, hoehe=9.5, y=3.0, wand=(0.62, 0.52, 0.44, 1), seed=0):
    """Hausfront mit einem echten Loch (x, z, halbe Breite, halbe Hoehe), aus
    Ziegelreihen, damit die grosse Flaeche nicht glatt dasteht."""
    rnd = random.Random(3000 + seed)
    x, z, b, h = loch
    zh = 0.30
    for i in range(int(hoehe / (2 * zh)) + 1):
        zz = zh + i * 2 * zh
        versatz = 0.55 if i % 2 else 0.0
        kanten = [-breite]
        while kanten[-1] < breite:
            kanten.append(min(breite, kanten[-1] + 1.1 + (versatz if len(kanten) == 1 else 0)))
        for l, r_ in zip(kanten, kanten[1:]):
            stuecke = [(l, r_)]
            if z - h - 0.02 < zz + zh and zz - zh < z + h + 0.02:
                stuecke = [(l, min(r_, x - b)), (max(l, x + b), r_)]
            for p, q in stuecke:
                if q - p > 0.03:
                    F.klotz("ziegelstein", ((p + q) / 2, y, zz),
                            ((q - p) / 2 - 0.012, 0.25, zh - 0.012),
                            L.streu(wand, rnd, h=0.02, v=0.07), bevel=0.025, seg=2)
    F.klotz("fuge", (x - b - (breite + x - b) / 2, y + 0.06, hoehe / 2),
            ((breite + x - b) / 2, 0.16, hoehe / 2), (0.30, 0.26, 0.23, 1), bevel=0)
    F.klotz("fuge", (x + b + (breite - x - b) / 2, y + 0.06, hoehe / 2),
            ((breite - x - b) / 2, 0.16, hoehe / 2), (0.30, 0.26, 0.23, 1), bevel=0)
    if z - h > 0.1:
        F.klotz("fuge", (x, y + 0.06, (z - h) / 2), (b, 0.16, (z - h) / 2),
                (0.30, 0.26, 0.23, 1), bevel=0)
    F.klotz("fuge", (x, y + 0.06, (z + h + hoehe) / 2), (b, 0.16, (hoehe - z - h) / 2),
            (0.30, 0.26, 0.23, 1), bevel=0)


def gusfenster():
    """Das erleuchtete Fenster gegenueber. Gus bruellt seine eigene Lampe an.

    Reiner Hintergrundwitz zum dunklen Geheimnis, die Stimme erwaehnt ihn
    nicht. Bei "flackern" flackert die Lampe zurueck, er erschrickt kurz und
    bruellt dann weiter."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.07, 0.13, 1)
    rnd = random.Random(91)
    x, z, b, h = 0.0, 4.6, 1.75, 1.95
    _fassade((x, z, b, h), seed=1)
    R.fenster(x, y=2.76, z=z, b=b, h=h)            # Rahmen und Sprossen
    for o in list(bpy.data.objects):
        n = o.name.split(".")[0]
        if n in ("scheibe", "sprosse"):              # offen, er steht dahinter
            bpy.data.objects.remove(o)
    F.klotz("fensterbank", (x, 2.62, z - h - 0.22), (b + 0.35, 0.30, 0.09), R.HOLZ_HELL, bevel=0.03)
    L.blumenkasten(x - 0.9, 2.45, z - h + 0.02, rnd, b=0.55)
    for sx in (-1, 1):                               # aufgeklappte Laeden
        F.klotz("laden", (x + sx * (b + 0.72), 2.68, z), (0.44, 0.06, h + 0.1),
                (0.32, 0.44, 0.42, 1), bevel=0.03)
        for i in range(7):
            F.klotz("lamelle", (x + sx * (b + 0.72), 2.61, z - h * 0.8 + i * h * 0.27),
                    (0.34, 0.03, 0.08), (0.38, 0.52, 0.49, 1), bevel=0.02)
    # Zimmer dahinter
    boden = 1.75
    F.klotz("stubenboden", (x, 5.6, boden - 0.1), (4, 2.4, 0.1), R.DIELE, bevel=0)
    F.klotz("stubenwand", (x, 8.0, 4.6), (4, 0.1, 3.2), (0.80, 0.62, 0.40, 1), bevel=0)
    F.klotz("stubendecke", (x, 5.6, 7.6), (4, 2.4, 0.1), (0.86, 0.76, 0.58, 1), bevel=0)
    for sx in (-1, 1):
        F.klotz("stubenseite", (x + sx * 4, 5.6, 4.6), (0.1, 2.4, 3.2), (0.74, 0.58, 0.38, 1), bevel=0)
    R.bild(x=-1.0, z=4.9, y=7.86, b=0.42, h=0.5)
    for i in range(3):                               # die erbeuteten Kisten
        birnenkiste((1.15, 7.0 - i * 0.05, boden + i * 0.76), s=1.0)
    lampe = R.deckenlampe(x=0.55, y=5.0, z=5.72, an=True, kabel=1.8)
    halter = F.leer("lampenhalter", (0.55, 5.0, 7.5))
    for o in lampe:
        o.location = (o.location.x - 0.55, o.location.y - 5.0, o.location.z - 7.5)
        o.parent = halter
    licht = Licht(lampe, dunkel=(0.93, 0.92, 0.92))
    gus = G.bauen(pos=(-0.45, 4.9, boden), tun="shaking_fist", drehung=0.45, blick=(0.5, 0.8))
    FL = 2.6

    def posieren(t):
        d = t - FL
        an = not (0 < d < 0.09 or 0.18 < d < 0.32 or 0.42 < d < 0.48)
        licht.setzen(1.0 if an else 0.12)
        stutzt = B.weich(t, FL, FL + 0.15) * (1 - B.weich(t, FL + 0.8, FL + 1.1))
        halter.rotation_euler.y = 0.09 * B.welle(t, 0.55)
        halter.rotation_euler.x = 0.04 * B.welle(t, 0.41)
        gus.zuruecksetzen()
        B.leben(gus, t, 0.3)
        B.arm(gus, 1, (0.2, -0.1, -1.0))
        B.faust(gus, t, 0, 1.0 - 0.75 * stutzt)
        B.reden(gus, t, 1.0 - stutzt)
        B.kopf_drehen(gus, 0.22, 0.30 - 0.12 * stutzt)
        gus.wurzel.location.z += 0.13 * abs(B.welle(t, 1.4)) * (1 - stutzt)
        gus.wurzel.location.x -= 0.16 * stutzt

    return Szene((0.0, -6.8, 4.5), 38, (1.565, 0, 0), posieren, 5.0, dict(flackern=FL))


# ------------------------------------------------- 6 Streit vor dem Laden
def streit():
    """Schluss jeder Folge: Gus geraet aneinander, hier mit dem Haendler.

    Bis "los" bruellen sie sich an, dann stuerzen sie aufeinander zu und
    verschwinden in der Staubwolke. Comicraufe ohne Treffer. Bei "ende" ist
    die Wolke noch da, das Bild laesst sich beliebig lang halten."""
    sc = _leer()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.07, 0.09, 0.16, 1)
    rnd = random.Random(97)
    _fassade((-1.75, 2.45, 1.75, 1.35), y=6.0, hoehe=10.0, wand=(0.50, 0.42, 0.40, 1), seed=2)
    L.fliesenboden(11, 14, a=(0.44, 0.43, 0.44, 1), b=(0.37, 0.37, 0.39, 1), seed=11, kachel=1.3)
    F.klotz("bordstein", (0, 3.6, 0.04), (11, 0.12, 0.10), (0.60, 0.58, 0.55, 1), bevel=0.03)
    # Schaufenster mit Auslage und die offene Ladentuer
    R.fenster(-1.75, y=5.72, z=2.45, b=1.75, h=1.35)
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] == "scheibe":
            bpy.data.objects.remove(o)
    F.klotz("auslage", (-1.75, 7.6, 2.6), (2.2, 0.1, 2.2), (0.84, 0.64, 0.38, 1), bevel=0, glut=0.5)
    F.klotz("auslagenbrett", (-1.75, 6.7, 1.15), (1.8, 0.6, 0.08), R.HOLZ, bevel=0.02)
    # Leere Kisten: die letzte ist weg
    for i, dx in enumerate((-1.1, -0.2, 0.75)):
        F.klotz("auslagenkiste", (-1.75 + dx, 6.8, 1.58), (0.36, 0.30, 0.34),
                L.streu((0.70, 0.54, 0.32, 1), rnd, v=0.12), bevel=0.03, rot=L.schief(rnd, 8))
    R.deckenlampe(x=-1.75, y=6.7, z=3.35, an=True, kabel=0.5)
    R.tuer(x=2.1, y=5.68, b=0.95, h=1.95, offen=0.0, farbe=(0.32, 0.44, 0.42, 1))
    F.klotz("tuerglas", (2.1, 5.50, 2.7), (0.62, 0.03, 0.72), R.BIRNE_AN, bevel=0.03, glut=1.5)
    L.markise(-1.75, 5.2, 4.35, b=2.1)
    L.schild(0.0, 5.62, 6.0, b=2.6, h=0.62, rnd=rnd)
    # Das Ladenschild ist eine Birne, kein Text: Schrift gehoert den Untertiteln
    F.kugel("schildbirne", (0.0, 5.50, 6.12), 0.34, R.BIRNE_AN, glut=R.GLUT)
    F.klotz("schildsockel", (0.0, 5.50, 5.68), (0.15, 0.10, 0.12), (0.42, 0.40, 0.38, 1), bevel=0.03)
    R.laterne(-3.3, 3.9, h=5.0)
    L.eimer(3.3, 4.8, rnd)
    kiste = birnenkiste((0, 0, 0))
    gus = G.bauen(pos=(-1.35, 2.2, 0), tun="pointing", drehung=0.95)
    haendler = F.figur(name="haendler", pos=(1.35, 2.3, 0), ausdruck="wut",
                       drehung=-0.95, **HAENDLER)
    _, wirbeln = G.keilerei(pos=(0, 2.1, 0), groesse=1.35, seed=1,
                            gegner=(F.HAUT[HAENDLER["haut"]], HAENDLER["hemd"]))
    wolke = [o for o in bpy.data.objects if o.name.split(".")[0] in ("staub", "glied")]
    lose = [R.gluehbirne(r=0.15) for _ in range(3)]
    LOS = 2.8
    ZU = LOS + 0.45

    def posieren(t):
        ran = B.weich(t, LOS, ZU)
        kampf = t >= ZU
        for f, sx, ph in ((gus, -1, 0.3), (haendler, 1, 1.9)):
            f.zuruecksetzen()
            f.zeigen(not kampf)
            B.leben(f, t, ph)
            f.wurzel.location.x -= sx * 0.95 * ran
            f.wurzel.rotation_euler.x += 0.28 * ran
            f.wurzel.location.z += 0.5 * math.sin(ran * math.pi)
        # Abwechselnd bruellen: erst Gus, dann der Haendler, dann beide
        g = 1 - B.weich(t, 1.1, 1.3) + B.weich(t, 1.9, 2.1)
        h = B.weich(t, 1.1, 1.3)
        B.reden(gus, t, g)
        B.reden(haendler, t + 0.4, h)
        B.arm(gus, 1, (0.0, -1.0, 0.10 + 0.22 * B.welle(t, 2.4)), w=g * (1 - ran))
        B.faust(gus, t, 0, B.weich(t, 1.9, 2.2))
        gus.wurzel.location.z += 0.10 * abs(B.welle(t, 1.7)) * g * (1 - ran)
        B.verschraenken(haendler, (1 - h) * (1 - ran))
        B.arm(haendler, 0, (0.0, -1.0, 0.05 + 0.22 * B.welle(t, 2.1)), w=h * (1 - ran))
        for f in (gus, haendler):
            for i in (0, 1):
                B.arm(f, i, (0.2, -1.0, 0.35), w=ran)
        # Kiste steht zwischen ihnen, fliegt beim Zusammenprall weg
        k = max(0.0, t - ZU)
        z, _ = B.fallen(k - 0.32, 2.2, 0.0)
        kiste.location = (0.0 + 1.55 * min(1.0, k / 0.8), 1.6 - 0.9 * min(1.0, k / 0.8),
                          0.0 if k <= 0 else (2.2 * math.sin(k / 0.32 * math.pi / 2) if k < 0.32 else z))
        kiste.rotation_euler = (0, 1.9 * B.weich(k, 0, 0.65), 0.5 * B.weich(k, 0, 0.8))
        if k > 0.55:
            kiste.location.z += 0.44
        # Drei Birnen kullern heraus
        for i, (hlt, teile) in enumerate(lose):
            r = k - 0.25 - 0.30 * i
            for o in teile:
                o.hide_render = r <= 0
            r = max(0.0, r)
            z, _ = B.fallen(r, 2.3, 0.15)
            sx = (-1, 0.55, -0.35)[i]
            hlt.location = (sx * 1.5 * min(r, 2.2), 1.6 - (0.9 + 0.25 * i) * min(r, 2.2), z)
            hlt.rotation_euler = (1.4, 0, sx * 4.0 * min(r, 2.2))
        # Wolke
        for o in wolke:
            o.hide_render = not kampf
        if kampf:
            wirbeln(k * 0.55)
            auf = 0.35 + 0.65 * B.weich(k, 0.0, 0.22)
            for o in wolke:
                o.scale = [c * auf for c in o.scale]
                o.location.x = o.location.x * auf + 0.18 * B.welle(t, 0.8)
                o.location.z = 1.28 + (o.location.z - 1.28) * auf

    return Szene((0.0, -7.6, 3.5), 34, (1.505, 0, 0), posieren, 6.0,
                 dict(los=LOS, prall=ZU, ende=6.0))


SETS = {"laden": laden, "gasse": gasse, "schlafzimmer": schlafzimmer, "stadt": stadt,
        "schatten": schatten, "alltag": alltag, "gusfenster": gusfenster,
        "streit": streit}
