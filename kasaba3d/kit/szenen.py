"""Szenen, die in mehreren Folgen vorkommen. Zuerst gebaut fuer Folge 1.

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
import bpy, math, random
import figur as F, raum as R, gus as G, leben as L, bewegung as B, kevin as K, gans
import leute
from leute import HAENDLER, SCHWESTER, ERZAEHLER, MAMA, PAPA, buergermeister

KARTON = (0.84, 0.64, 0.34, 1)


# Sprecher aus ton.json -> Name der Figur
SPRECHER = {"sister": "schwester", "shopkeeper": "haendler", "dad": "papa", "grandpa": "opa", "grandma": "oma",
            "teacher": "lehrerin", "aunt": "tante", "baby": "chair"}


class Szene(tuple):
    def __new__(cls, kam, lens, rot, posieren=None, dauer=4.0, marken=None):
        s = super().__new__(cls, (kam, lens, rot))
        s.kam, s.lens, s.rot = kam, lens, rot
        s.dauer, s.marken = dauer, dict(marken or {})
        s._posieren = posieren
        # Wer wann redet: {"kevin": [(ab, bis), ...]} in Szenensekunden. Setzt
        # der Schnitt. Wer hier steht, bewegt den Mund NUR dann. Wer fehlt,
        # behaelt die Mundbewegung der Szene.
        s.sprechzeiten = {}
        s.figuren = dict(F.ALLE)
        s.posieren(0.0)
        return s

    def posieren(self, sekunden):
        if self._posieren:
            self._posieren(float(sekunden))
        for name, zeiten in self.sprechzeiten.items():
            name = SPRECHER.get(name, name)
            if name in self.figuren:
                B.sprechen(self.figuren[name], float(sekunden), zeiten)


# Umgebungslicht: hell und farbig. Die Folgen sind albern, nicht gruselig,
# auch nachts soll jede Farbe zu erkennen sein.
RAUMLICHT = ((0.80, 0.74, 0.70, 1), 0.62)
NACHTLICHT = ((0.42, 0.40, 0.95, 1), 0.85)
HAUSFARBEN = ((0.96, 0.52, 0.44, 1), (0.98, 0.78, 0.34, 1), (0.42, 0.78, 0.70, 1),
              (0.52, 0.66, 0.95, 1), (0.90, 0.56, 0.78, 1), (0.66, 0.82, 0.42, 1))


def _leer(licht=RAUMLICHT):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    F._MATS.clear()
    F.ALLE.clear()
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    b = sc.world.node_tree.nodes["Background"].inputs
    b[0].default_value, b[1].default_value = licht
    F.KULISSE.update(satt=1.35, hell=1.12)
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
def laden(gus_tun="arms_crossed", birne_faellt=True, aktion="streit", leer=False):
    """Eisenwarenladen. Hier streitet Gus um die letzte Kiste Birnen.

    Mit birne_faellt greift er bei "griff" nach der Kiste und zerrt daran.
    Dabei springt eine Birne heraus, faellt auf den Boden und rollt rechts
    aus dem Bild. Niemand hebt sie auf. Das ist die Birne, die im Zimmer der
    Schwester fehlt. Ohne birne_faellt wird nur gestritten.

    aktion="handschlag"   1987: Der Buergermeister verkauft der Gans die
                          Stadt fuer ein halbes Sandwich
    aktion="zerren"       Gus und Haendler zerren mit vollem Koerpereinsatz
                          an der Kiste
    aktion="ausverkauft"  leere Regale, Gus marschiert mit der Kiste rechts
                          aus dem Bild, der Haendler schaut fassungslos zu"""
    leergekauft = leer or aktion == "ausverkauft"
    sc = _leer(RAUMLICHT)
    rnd = random.Random(31)
    _waende(13, 9, 7.5, (0.98, 0.74, 0.40, 1), seed=1)
    L.fliesenboden(13, 9, a=(0.94, 0.88, 0.74, 1), b=(0.82, 0.38, 0.32, 1),
                   seed=1, kachel=1.15, vorn=-7.0)
    # Regale, jedes etwas anders hoch, Kisten schief und gestreut
    for i, (x, hoehe) in enumerate(((-7.2, 4.9), (-3.7, 4.3), (3.7, 4.6), (7.2, 4.1))):
        R.regal(x, 8.2, b=1.5, h=hoehe, boeden=4)
        for b in range(4):
            for k in (-0.75, -0.02, 0.72):
                if rnd.random() < 0.78 and not leergekauft:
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
    if aktion == "handschlag":
        return _handschlag(kiste, haendler)
    if aktion == "zerren":
        return _zerren(kiste, haendler)
    if leergekauft:
        return _ausverkauft(kiste, haendler)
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
        B.bruellen(gus, t, 0.35 + 0.65 * abs(B.welle(t, 0.9)))
        B.huepfen(gus, t, 2.0, 0.28, 1 - greift)
        if haelt > 0:
            gus.wurzel.rotation_euler.x += 0.10 * haelt
            B.arm_zu(gus, 1, (kiste.location.x - 0.45, 4.0, 1.85), haelt)
            B.arm_zu(gus, 0, (kiste.location.x - 0.45, 3.9, 1.70), haelt)
        # Erst schuettelt der Haendler den Kopf, dann schaut er der Birne nach
        B.leben(haendler, t, 1.9)
        B.kopf_drehen(haendler, 0.20 * B.welle(t, 0.9) * (1 - B.weich(t, RAUS, RAUS + 0.3))
                      + 0.75 * B.weich(t, RAUS + 0.3, RAUS + 0.9),
                      -0.18 * B.weich(t, RAUS + 0.3, RAUS + 0.9))
        B.glotzen(haendler, B.weich(t, RAUS + 0.15, RAUS + 0.3))
        B.bruellen(haendler, t, B.weich(t, RAUS + 0.15, RAUS + 0.3))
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


LADENKAMERA = ((-0.6, -10.5, 4.2), 36, (1.455, 0, 0))


def _zerren(kiste, haendler):
    """Tauziehen vor der Theke. Mal gewinnt der eine, mal der andere."""
    gus = G.bauen(pos=(-1.75, 2.6, 0), tun="lurking", drehung=1.25)
    haendler.wurzel.location = (0.85, 2.7, 0)
    haendler.wurzel.rotation_euler.z = -1.25
    haendler.grundstellung()

    def posieren(t):
        zug = 0.42 * B.welle(t, 0.55) + 0.10 * B.welle(t, 3.7)
        kiste.location = (-0.52 + zug, 2.3, 1.55 + 0.10 * B.welle(t, 1.9))
        kiste.rotation_euler = (0, 0.22 * B.welle(t, 1.3), 0.08 * B.welle(t, 2.9))
        for f, sx, ph in ((gus, -1, 0.0), (haendler, 1, 2.0)):
            f.zuruecksetzen()
            B.leben(f, t, ph)
            f.wurzel.location.x += zug * 0.85
            # Nach hinten gelehnt, die Fuesse trippeln
            f.wurzel.rotation_euler.x -= 0.26 - sx * 0.35 * zug
            B.gehen(f, t + ph, hz=2.4, w=0.55, arme=(False, False))
            for i in (0, 1):
                B.arm_zu(f, i, (kiste.location.x + sx * 0.5, 2.3 + (i - 0.5) * 0.2,
                                kiste.location.z + 0.35))
            B.bruellen(f, t + ph, 0.9)
        B.glotzen(haendler, 0.7)

    return Szene(*LADENKAMERA, posieren, 4.0)


def sandwich(loc, eltern=None, s=1.0, halb=False):
    """Diagonal gedacht, gerade gebaut. halb ist angebissen und schmaler."""
    h = F.leer("sandwich", loc, eltern)
    b = 0.17 if halb else 0.34
    for z, f, d, ueber in ((0.05, (0.93, 0.74, 0.44, 1), 0.05, 0), (0.115, (0.44, 0.78, 0.30, 1), 0.02, 0.03),
                           (0.155, (0.98, 0.78, 0.22, 1), 0.02, 0.01), (0.195, (0.92, 0.42, 0.40, 1), 0.02, 0.0),
                           (0.265, (0.93, 0.74, 0.44, 1), 0.05, 0)):
        F.klotz("sandwichlage", (0, 0, z * s), ((b + ueber) * s, (0.30 + ueber) * s, d * s), f,
                bevel=0.02 * s, seg=2, eltern=h)
    return h


def _handschlag(kiste, haendler):
    haendler.zeigen(False)
    for o in kiste.children_recursive:
        o.hide_render = True
    m = buergermeister(pos=(1.15, 2.7, 0), drehung=-1.05, ausdruck="froh")
    g = gans.Gans((-0.95, 2.6, 0), drehung=1.15, gross=1.35)
    sandwich((0.1, 4.0, 1.37), s=1.6, halb=True)

    def posieren(t):
        m.zuruecksetzen()
        g.zuruecksetzen()
        s = 0.16 * B.welle(t, 1.6)
        B.leben(m, t, 1.2)
        B.bruellen(m, t, 0.5)                      # strahlt, er hat Hunger
        B.arm_zu(m, 0, (0.10, 2.35, 1.75 + s))
        # Der Blick geht immer wieder zum Sandwich
        B.kopf_drehen(m, 0.55 * B.weich(t, 1.0, 1.3), -0.10)
        m.wurzel.location.z += 0.05 * abs(B.welle(t, 1.6))
        g.leben(t)
        g.fluegel[1].rotation_euler = (0, -1.35 - s, -1.75)
        g.schauen(-1.05 * B.weich(t, 1.8, 2.3))    # dreht sich zur Kamera

    return Szene(*LADENKAMERA, posieren, 4.0, dict(blick=1.8))


def _ausverkauft(kiste, haendler):
    gus = G.bauen(pos=(-2.2, 2.4, 0), tun="lurking")
    kiste.parent = gus.wurzel
    kiste.location = (0, -0.80, 1.42)

    def posieren(t):
        gus.zuruecksetzen()
        a = t / 4.5
        B.weg(gus, (-2.4, 2.4), (5.0, 1.0), a)
        B.gehen(gus, t, hz=1.7, stampfen=1.0, arme=(False, False))
        for i in (0, 1):
            B.arm(gus, i, (0.05, -0.75, -0.70), (-0.10, -1.0, 0.05))
        haendler.zuruecksetzen()
        B.leben(haendler, t, 1.9)
        B.glotzen(haendler, B.weich(t, 0.8, 0.95))
        B.kopf_drehen(haendler, -0.45 + 1.5 * B.weich(t, 0.5, 3.2))
        w = B.weich(t, 1.0, 1.3)
        for i in (0, 1):
            B.arm(haendler, i, (0.5, -0.4, -0.6), (0.75, -0.5, 0.5), w)

    return Szene(*LADENKAMERA, posieren, 4.0)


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
    sc = _leer(NACHTLICHT)
    rnd = random.Random(44)
    R.nachthimmel()
    # Pflaster als Einzelsteine, nicht als eine Platte
    L.fliesenboden(13, 26, a=(0.50, 0.46, 0.66, 1), b=(0.42, 0.38, 0.58, 1),
                   seed=7, kachel=1.3)
    for i in range(5):
        y = 4.0 + i * 3.4
        for sx in (-1, 1):
            R.haus(sx * (4.2 + i * 0.5), y, b=rnd.uniform(1.5, 1.9),
                   h=rnd.uniform(4.9, 6.4), tiefe=1.5, reihen=3, wand=HAUSFARBEN[(i * 2 + (sx > 0)) % 6],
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
            # Keiner antwortet. Langsam werden die Augen gross.
            B.glotzen(kind, B.weich(t, 3.6, 3.75))

    return Szene((0.0, -4.5, 3.0), 30, (1.495, 0, 0), posieren, 5.0,
                 dict(frage=0.4, frage_ende=1.7))


# ------------------------------------------------------------ 3 Schlafzimmer
def _zimmer(birne_an=True):
    """Das Zimmer der Schwester. Nur EINE Deckenlampe, das ist die Pointe.
    Gibt die Teile der Deckenlampe zurueck."""
    sc = _leer(RAUMLICHT)
    rnd = random.Random(58)
    _waende(11, 9, 7.0, (0.48, 0.74, 0.92, 1), seed=3)
    L.dielenboden(11, 9, (0.60, 0.42, 0.28, 1), seed=3, brett=0.58)
    # Tapetenstreifen, bricht die grosse Wandflaeche auf
    for i in range(9):
        F.klotz("tapetenstreifen", (-9.0 + i * 2.3, 8.73, 3.6),
                (0.14, 0.02, 3.4),
                L.streu((0.40, 0.66, 0.88, 1), rnd, h=0.02, v=0.07), bevel=0)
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


def schlafzimmer(birne_an=True, figur_da=True, bewohner="schwester", aktion=None,
                 sonnenbrille=False):
    """Das Zimmer der Schwester.

    bewohner="schwester"  allein. Bei "idee" werden die Augen gross, sie
                          grinst in sich hinein.
        aktion="bett"     sitzt hellwach mit Sonnenbrille im Bett
    bewohner="schatten"   Kevin wohnt jetzt hier, die Schwester steht genervt
                          daneben.
        aktion=None       er tanzt
        aktion="muesli"   er isst Muesli mit den Haenden
        aktion="dusche"   Duschhaube und Buerste, seit Dienstag
        aktion="pose"     beide dieselbe Pose, seine ist besser
        aktion="flach"    Rueckblick: er liegt platt auf dem Teppich und
                          schnarcht, noch arbeitslos"""
    aktion = "bett" if sonnenbrille else aktion
    _zimmer(birne_an)
    f = kevin = halter = None
    if figur_da and bewohner == "schwester":
        f = F.figur(name="schwester", pos=(1.6, 3.2, 0),
                    ausdruck="schreck" if not birne_an else "neutral",
                    blick=(0.0, 0.15), **SCHWESTER)
        if aktion == "bett":
            f.wurzel.location = (-2.1, 6.4, 0)
            f.wurzel.rotation_euler.z = 0.32
            f.grundstellung()
            F.sonnenbrille(f)
            F.klotz("deckenberg", (-2.45, 5.0, 1.42), (1.45, 1.35, 0.42), (0.42, 0.52, 0.66, 1),
                    bevel=0.22, seg=4)
    elif figur_da:
        platt = aktion == "flach"
        kevin = K.bauen((0.75, 1.55 if platt else 3.7, 0.06 if platt else 0), drehung=-0.12)
        if not platt:
            f = F.figur(name="schwester", pos=(-1.15, 3.3, 0), ausdruck="platt",
                        drehung=0.18, blick=(0.5, 0.0), **SCHWESTER)
        if aktion == "muesli":
            halter = R.schuessel(eltern=kevin.wurzel, loc=(-0.25, -0.98, 1.95))
        elif aktion == "dusche":
            h = F.kugel("duschhaube", (0, 0.0, 0.66), 1.04, (0.98, 0.62, 0.78, 1), 3, kevin.kopf)
            h.scale.z = 0.50
            F.klotz("haubenrand", (0, 0, 0.42), (0.84, 0.74, 0.07), (0.98, 0.94, 0.96, 1),
                    bevel=0.05, eltern=kevin.kopf)
            halter = F.leer("buerste", (0, 0, -0.80), kevin.ellenbogen[1])
            F.klotz("buerstenstiel", (0, 0, 0), (0.05, 0.05, 0.42), (0.98, 0.76, 0.28, 1),
                    bevel=0.02, eltern=halter)
            F.klotz("buerstenkopf", (0, 0, -0.46), (0.17, 0.12, 0.14), (0.96, 0.96, 0.98, 1),
                    bevel=0.04, eltern=halter)
            for n in range(9):
                a = n * 2.4
                F.kugel("schaum", (math.cos(a) * 0.45, -0.30 - 0.03 * (n % 2), 1.6 + n * 0.11),
                        0.13 + 0.05 * (n % 3), (0.97, 0.98, 1.0, 1), 2, kevin.wurzel)
    IDEE = 1.0

    def posieren(t):
        if f:
            f.zuruecksetzen()
            B.leben(f, t, 0.8)
        if f and not kevin:
            if aktion == "bett":
                B.sitzen(f, 1.05)
                for i in (0, 1):
                    B.arm(f, i, (0.25, -0.6, -0.75), (-0.55, -0.9, 0.0))
                B.kopf_drehen(f, -0.35)
                return
            w = B.weich(t, IDEE, IDEE + 0.12)
            B.glotzen(f, w)
            B.huepfen(f, (t - IDEE) if t > IDEE else 0.0, 1.8, 0.35, w * (1 - B.weich(t, IDEE + 0.55, IDEE + 0.56)))
            # Zeigefinger hoch: Idee!
            B.arm(f, 1, (0.55, -0.35, 0.2), (0.15, -0.2, 1.0), w)
        if not kevin:
            return
        kevin.zuruecksetzen()
        W = kevin.wurzel
        if aktion == "flach":
            W.rotation_euler = (-math.pi / 2, 0, 0.0)
            W.scale = (1.0 + 0.03 * B.welle(t, 0.35), 0.02, 1.0 + 0.03 * B.welle(t, 0.35))
            for i in (0, 1):
                B.arm(kevin, i, (0.7, 0, -0.7), (0.7, 0, -0.7))
            for o in kevin.augen:                     # Augen fast zu
                o.scale.z *= 0.16 + 0.05 * B.welle(t, 0.35)
            return
        B.blinzeln(kevin, t, 0.5)
        if aktion == "muesli":
            B.leben(kevin, t, 0.4)
            B.arm(kevin, 0, (0.10, -0.75, -0.55), (-0.55, -0.85, 0.05))
            a = 0.5 + 0.5 * B.welle(t, 1.5)
            B.arm(kevin, 1, (0.25, -0.75, -0.60), (-0.62, -0.85, -0.10 + 0.95 * a))
            kevin.kopf.rotation_euler.x += 0.18 * (1 - a)
            for o in kevin.innen + kevin.mund:
                o.scale.z *= 1.0 + 0.5 * abs(B.welle(t, 3.0))
        elif aktion == "dusche":
            B.tanzen(kevin, t, 1.9, 0.45)
            B.arm(kevin, 1, (0.5, -0.35, 0.35), (-0.1 + 0.3 * B.welle(t, 2.4), 0.1, 1.0))
        elif aktion == "pose":
            v = B.weich(t, 0.7, 0.85)
            for wer, k in ((f, 0.55), (kevin, 1.0)):
                B.arm(wer, 0, (0.7, -0.2, -0.45), (-0.75, -0.3, -0.1), v)
                B.arm(wer, 1, (0.8 * k, -0.1, 0.9 * k - 0.35), (0.35, 0.0, 1.0), v)
                wer.hueften[1].rotation_euler.y -= 0.42 * v * k
                wer.wurzel.rotation_euler.y += 0.16 * v * k
            W.scale = [c * (1 + 0.12 * v + 0.10 * math.exp(-max(0, t - 0.8) * 6) * v) for c in W.scale]
        else:
            B.tanzen(kevin, t)
        if aktion != "pose":
            # Genervt: Arme verschraenkt, Blick rueber, Blick in die Kamera
            B.verschraenken(f)
            B.kopf_drehen(f, 0.55 * (1 - B.weich(t, 1.6, 1.8)) - 0.18)

    return Szene(*ZIMMERKAMERA, posieren, 4.0,
                 dict(idee=IDEE) if f and not kevin else dict(pose=0.7) if aktion == "pose" else None)


def schatten():
    """Sie zieht an der Schnur, es wird dunkel, ihr Schatten ploppt von der
    Wand. Das ist Kevin.

    Marken: schalter (Klick, Licht aus), regen (er zappelt an der Wand,
    obwohl sie still steht), aufstehen (ploppt ab), augen (Gesicht geht auf),
    strecken, knack (Ruecken), hand (haelt die Hand auf, WLAN Passwort),
    merkt (sie schaut mit Riesenaugen in die Kamera), schrei (sie bruellt und
    zappelt, er tanzt), winken (alles ruhig, Kevin winkt)."""
    lampe = _zimmer(True)
    WAND = 8.36                       # vor Vorhang und Fenster
    kind = F.figur(name="schwester", pos=(-0.75, 3.0, 0), drehung=0.0,
                   ausdruck="froh", blick=(0.0, 0.1), **SCHWESTER)
    s = K.bauen((1.45, WAND, 0))
    # Schnur statt Wandschalter: sie steht mitten im Zimmer und zieht daran,
    # so sind Hand, Lampe und Schatten in EINEM Bild
    zug_o = F.leer("schnurhalter", (0.08, 3.0, 6.4))
    F.klotz("schnur", (0, 0, -1.55), (0.022, 0.022, 1.55), (0.85, 0.80, 0.70, 1),
            bevel=0, eltern=zug_o)
    F.klotz("schnurknauf", (0, 0, -3.14), (0.07, 0.07, 0.10), (0.90, 0.30, 0.24, 1),
            bevel=0.03, eltern=zug_o)
    licht = Licht(lampe, dunkel=(0.42, 0.40, 0.80),
                  ausser=[o for o in s.teile if o.type == 'MESH'])
    licht.mondlicht((4.6, 0.5, 6.4), (0.4, 6.0, 1.6), energie=420)
    welt = bpy.context.scene.world.node_tree.nodes["Background"].inputs
    M = dict(schalter=1.6, regen=2.3, aufstehen=3.0, augen=3.5, strecken=4.0,
             knack=5.2, hand=6.2, umdrehen=6.4, merkt=7.5, schrei=8.2, winken=10.0)
    STRECK = 2.0

    def posieren(t):
        # Licht: Klick, ein kurzes Nachflackern, aus
        d = t - M["schalter"]
        w = 1.0 if d < 0 else 0.0
        if 0.10 < d < 0.17:
            w = 0.55
        licht.setzen(w)
        welt[0].default_value = RAUMLICHT[0] if w > 0.5 else NACHTLICHT[0]
        welt[1].default_value = B.misch(0.55, RAUMLICHT[1], w)
        # Schwester. Bis zum Klick starrt sie in die Kamera.
        kind.zuruecksetzen()
        B.leben(kind, t, 0.8, 0.3 if d < 0 else 1.0)
        zug = B.weich(t, 0.3, 0.9) * (1 - B.weich(t, 1.9, 2.3))
        ruck = 0.22 * math.exp(-((d + 0.02) / 0.10) ** 2)
        zug_o.location.z = 6.4 - ruck
        zug_o.rotation_euler.y = 0.10 * B.weich(d, 0.0, 0.2) * math.exp(-max(0, d) * 0.6) * B.welle(d, 0.7)
        B.arm_zu(kind, 1, (0.08, 2.9, 3.25 - ruck), zug)
        um = B.weich(t, M["umdrehen"], M["umdrehen"] + 0.4) \
            - B.weich(t, M["merkt"], M["merkt"] + 0.2)
        kind.wurzel.rotation_euler.z += 2.55 * um
        ruhe = 1 - B.weich(t, M["winken"] - 0.3, M["winken"])
        B.glotzen(kind, B.weich(t, M["merkt"], M["merkt"] + 0.12))
        schrei = B.weich(t, M["schrei"], M["schrei"] + 0.12) * ruhe
        B.bruellen(kind, t, schrei)
        B.zappeln(kind, t, schrei)
        B.huepfen(kind, t, 2.4, 0.4, schrei)
        # Kevin. Flach heisst: in der Tiefe fast auf null gestaucht.
        s.zuruecksetzen()
        a = t - M["aufstehen"]
        auf = B.weich(a, 0, 0.35)
        plopp = math.exp(-a * 5) * math.sin(a * 18) * 0.30 if a > 0 else 0.0
        W = s.wurzel
        # Bei Licht ein grauer Schatten, erst im Dunkeln wird er zu Tinte
        K.farbe(s, K.TINTE if d >= 0 else (0.30, 0.42, 0.56, 1))
        if d < 0:
            B.arm(s, 1, (0.5, 0.0, 0.8), w=zug)      # macht brav nach, was sie tut
        B.zappeln(s, t, B.weich(t, M["regen"], M["regen"] + 0.2) * (1 - auf), 2.6)
        W.location.y = B.misch(WAND, 5.6, auf)
        W.location.z += 0.9 * math.sin(auf * math.pi)
        W.rotation_euler.z = -0.28 * auf
        W.scale = (1.0 - 0.5 * plopp, B.misch(0.012, 1.0, auf), 1.0 + plopp)
        st = (t - M["strecken"]) / STRECK
        if 0 < st < 1:
            B.strecken(s, st)
            for o in s.augen:                          # Geniesserblick
                o.scale.z *= 1 - 0.85 * B.weich(st, 0.1, 0.2) * (1 - B.weich(st, 0.85, 0.95))
        tanz = B.weich(t, M["schrei"], M["schrei"] + 0.3) * ruhe
        hand = B.weich(t, M["hand"], M["hand"] + 0.25) * (1 - B.weich(t, M["schrei"], M["schrei"] + 0.2))
        B.hand_auf(s, t, hand, 0)
        B.tanzen(s, t - M["schrei"], w=tanz)
        B.arm(s, 1, (0.9, -0.2, 0.3), (0.35 + 0.5 * B.welle(t, 2.2), -0.2, 1.0),
              B.weich(t, M["winken"] - 0.2, M["winken"] + 0.1))
        K.gesicht_auf(s, B.weich(t, M["augen"], M["augen"] + 0.12))

    return Szene(*ZIMMERKAMERA, posieren, 12.0, M)


# --------------------------------------------------------------- Alltag
def alltag(aktion="wechseln"):
    """Kueche mit zwei Birnen, so lebt die Stadt damit.

    wechseln   ein Kind steht auf dem Hocker und dreht eine Birne ein, der
               Vater haelt den Hocker. Bei "an" geht sie an.
    drama      der Vater steht zwischen zwei Lampen und hat deshalb zwei
               Schatten. Die streiten sich an der Wand, er nimmt es hin.
    essen      Abendessen: Kevin sitzt mit am Tisch, ein Teller zu viel. Bei
               "schrei" bruellen alle ausser Kevin
    trick      dieselbe Kueche, die linke Birne geht bei "aus" aus, die
               rechte brennt weiter und es passiert nichts. Fuer den Satz
               "One can go out, if the other is already burning"."""
    aktion = {"schatten": "drama", "abendessen": "essen"}.get(aktion, aktion)
    sc = _leer(RAUMLICHT)
    rnd = random.Random(83)
    _waende(11, 9, 7.0, (0.98, 0.84, 0.46, 1), seed=6)
    L.fliesenboden(11, 9, a=(0.96, 0.92, 0.82, 1), b=(0.36, 0.72, 0.66, 1), seed=6,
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
    if aktion == "essen":
        return _essen()
    wechsel = aktion == "wechseln"
    drama = aktion == "drama"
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
    elif drama:
        vater = F.figur(name="vater", pos=(0.35, 3.4, 0), haut="warm",
                        hemd=(0.62, 0.40, 0.42, 1), hose=(0.30, 0.32, 0.38, 1),
                        haar_farbe="schwarz", ausdruck="platt")
        leute = [(vater, 2.0)]
        zank = []
        for sx, c in ((-1, (0.16, 0.20, 0.42, 1)), (1, (0.30, 0.13, 0.36, 1))):
            z = K.eintinten(F.figur(name="streitschatten", pos=(0.35 + sx * 1.95, 7.1, 0),
                                    ausdruck="wut", gross=1.12), c, brauen=True)
            zank.append((z, sx))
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
        if drama:
            licht.setzen(1.0)
            vater.zuruecksetzen()
            B.leben(vater, t, 2.0)
            for z, sx in zank:
                # Abwechselnd dran, jede knappe Sekunde
                dran = B.weich(sx * B.welle(t, 0.6), -0.2, 0.3)
                z.zuruecksetzen()
                z.wurzel.scale.y = 0.015
                z.wurzel.location.x -= sx * 0.28 * dran
                z.wurzel.rotation_euler.y = -sx * 0.13 * dran
                z.kopf.location.x -= sx * 0.12 * dran
                B.bruellen(z, t + sx, 0.15 + 0.85 * dran)
                innen, aussen = (1, 0) if sx < 0 else (0, 1)
                B.arm(z, innen, (1.0, 0, 0.15 + 0.35 * B.welle(t, 2.6)), w=dran)
                B.arm(z, aussen, (0.7, 0, -0.35), (-0.8, 0, -0.35), 1.0)
            return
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
            B.huepfen(kind, t - AN, 2.0, 0.42, jubel)
            B.glotzen(vater, B.weich(t, AN, AN + 0.12))
            B.bruellen(vater, t, B.weich(t, AN, AN + 0.12))
            B.huepfen(vater, t - AN, 2.0, 0.5, B.weich(t, AN + 0.5, AN + 0.8))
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
                 {} if drama else {"an" if wechsel else "aus": AN})


def _essen():
    """Esstisch quer im Bild, alle sitzen dahinter und schauen zur Kamera."""
    R.deckenlampe(x=-1.7, y=4.6, z=5.9, an=True, kabel=1.1)
    R.deckenlampe(x=2.1, y=4.6, z=5.9, an=True, kabel=1.1)
    F.klotz("tisch", (0.3, 3.2, 1.72), (2.75, 0.85, 0.08), (0.86, 0.52, 0.30, 1), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("tischbein", (0.3 + sx * 2.5, 3.2 + sy * 0.65, 0.82), (0.10, 0.10, 0.82),
                    R.HOLZ, bevel=0.03)
    F.klotz("laeufer", (0.3, 3.2, 1.81), (2.74, 0.34, 0.012), (0.95, 0.38, 0.40, 1), bevel=0)
    kind = F.figur(name="schwester", pos=(-1.45, 4.6, 0), ausdruck="platt", **SCHWESTER)
    kevin = K.bauen((0.3, 4.75, 0))
    mama = F.figur(name="mom", pos=(2.1, 4.7, 0), ausdruck="froh", **MAMA)
    for x in (-1.45, 0.3, 2.1):
        F.klotz("stuhl", (x, 4.95, 0.75), (0.50, 0.42, 0.07), R.HOLZ, bevel=0.03)
        F.klotz("lehne", (x, 5.38, 1.75), (0.50, 0.06, 0.95), R.HOLZ, bevel=0.04)
        R.teller(x, 2.95, 1.83, voll=True)
    # Der eine Teller zu viel
    extra = R.teller(1.2, 2.6, 1.83)
    schale = R.schuessel((-0.6, 2.7, 2.02), r=0.24)
    SCHREI = 2.4

    def posieren(t):
        s = B.weich(t, SCHREI, SCHREI + 0.1)
        for f, ph in ((kind, 0.8), (mama, 2.4), (kevin, 0.4)):
            f.zuruecksetzen()
            B.sitzen(f, 1.15 if f is kind else 0.85)
            B.leben(f, t, ph)
            if f is not kevin:
                B.glotzen(f, s)
                B.bruellen(f, t + ph, s)
                B.kopf_drehen(f, (0.5 if f is kind else -0.5) * (1 - s))
                B.zappeln(f, t + ph, s)
                for i in (0, 1):                      # Beine bleiben unterm Tisch
                    f.hueften[i].rotation_euler = (-1.5, 0, 0)
        # Kevin mampft ungeruehrt weiter
        for i in (0, 1):
            a = 0.5 + 0.5 * B.welle(t, 1.4, i * math.pi)
            B.arm(kevin, i, (0.25, -0.9, -0.15), (-0.45, -0.75, 0.05 + 0.8 * a))
        for o in extra:
            o.location.z = 1.86 + 0.05 * s * abs(B.welle(t, 4.5))

    F.beweglich(extra)
    return Szene((0.3, -8.0, 4.0), 36, (1.475, 0, 0), posieren, 4.5, dict(schrei=SCHREI))


# -------------------------------------------------------------- 4 Stadt
def stadt(dunkles_fenster=True, geht_aus=None, tanz=False, mit_gans=False):
    """Totale auf die Stadt. Jedes Fenster brennt, bis auf eines.

    Mit geht_aus (Sekunden) brennt auch dieses am Anfang und erlischt dann
    vor den Augen des Zuschauers. Mit tanz wippt die vordere Hausreihe im
    Takt der Musik. mit_gans stellt die Gans von hinten vor die Stadt, sie
    begutachtet ihren Besitz und dreht bei "blick" den Kopf zur Kamera."""
    wipper = []
    sc = _leer(NACHTLICHT)
    rnd = random.Random(72)
    R.nachthimmel(hoehe=30)
    L.fliesenboden(20, 26, a=(0.42, 0.40, 0.60, 1), b=(0.36, 0.34, 0.54, 1),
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
                   tiefe=breit * 0.9, reihen=2 + (i % 2), seed=n, wand=HAUSFARBEN[n % 6],
                   dunkel=(DUNKLES[1],) if dunkles_fenster and geht_aus is None
                   and n == DUNKLES[0] else ())
            if n == DUNKLES[0] and (dunkles_fenster or geht_aus is not None):
                eins = next(o for o in teile if o.get("fenster") == DUNKLES[1])
                eins.name = "dunkles_fenster"      # Ziel fuer die Kamera
                quelle = teile[teile.index(eins) + 2] if geht_aus is not None else None
            if tanz and ry == 0:
                h_ = F.leer("hauswippe", (x, y, 0))
                for o in teile:
                    o.parent = h_
                    o.location = (o.location.x - x, o.location.y - y, o.location.z)
                wipper.append(h_)
            n += 1
    for lx in (-9.0, 0.0, 9.0):
        R.laterne(lx + rnd.uniform(-0.4, 0.4), 2.4, h=4.0 + rnd.uniform(-0.2, 0.3))
    if geht_aus is not None:
        # Eigenes Material, sonst ginge jedes gleichfarbige Fenster mit aus
        F.beweglich([eins])
        eins.data.materials[0] = eins.data.materials[0].copy()
        k = eins.data.materials[0].node_tree.nodes["Principled BSDF"].inputs
        hell, energie = tuple(eins.color), quelle.data.energy

    g = gans.Gans((0.55, -2.6, 0), drehung=math.pi + 0.15, gross=1.0) if mit_gans else None

    def posieren(t):
        if g:
            g.zuruecksetzen()
            g.leben(t)
            g.schauen(2.45 * B.weich(t, 1.8, 2.6))
        for i, h_ in enumerate(wipper):
            b = B.welle(t, 0.95, i * math.pi)
            h_.scale = (1 - 0.05 * abs(b), 1, 1 + 0.10 * abs(b))
            h_.rotation_euler.y = 0.07 * b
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
                 dict(blick=1.8) if mit_gans else {} if geht_aus is None else dict(aus=geht_aus))


# ---------------------------------------------------------- 5 Gus' Fenster
def _fassade(loch, breite=9.0, hoehe=9.5, y=3.0, wand=(0.86, 0.46, 0.38, 1), seed=0):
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


def gusfenster(aktion="lampe"):
    """Das erleuchtete Fenster gegenueber. Gus bruellt seine eigene Lampe an.

    Reiner Hintergrundwitz zum dunklen Geheimnis, die Stimme erwaehnt ihn
    nicht. Bei "flackern" flackert die Lampe zurueck, er erschrickt kurz und
    bruellt dann weiter.

    aktion="aufreissen"  die Laeden sind zu, bei "auf" fliegen sie auf und er
                         bruellt auf die Strasse hinaus"""
    reisst = aktion == "aufreissen"
    sc = _leer(NACHTLICHT)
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
    fluegel = []                                     # Laeden, Angel aussen am Rahmen
    for sx in (-1, 1):
        angel = F.leer("ladenangel", (x + sx * (b + 0.22), 2.56, z))
        fluegel.append((angel, sx))
        F.klotz("laden", (-sx * b / 2, 0, 0), (b / 2, 0.06, h + 0.1),
                (0.32, 0.44, 0.42, 1), bevel=0.03, eltern=angel)
        for i in range(7):
            F.klotz("lamelle", (-sx * b / 2, -0.07, -h * 0.8 + i * h * 0.27),
                    (b / 2 - 0.12, 0.03, 0.08), (0.38, 0.52, 0.49, 1), bevel=0.02, eltern=angel)
    # Zimmer dahinter
    boden = 1.75
    F.klotz("stubenboden", (x, 5.6, boden - 0.1), (4, 2.4, 0.1), R.DIELE, bevel=0)
    F.klotz("stubenwand", (x, 8.0, 4.6), (4, 0.1, 3.2), (0.80, 0.62, 0.40, 1), bevel=0)
    F.klotz("stubendecke", (x, 5.6, 7.6), (4, 2.4, 0.1), (0.86, 0.76, 0.58, 1), bevel=0)
    for sx in (-1, 1):
        F.klotz("stubenseite", (x + sx * 4, 5.6, 4.6), (0.1, 2.4, 3.2), (0.74, 0.58, 0.38, 1), bevel=0)
    R.bild(x=-1.0, z=4.9, y=7.86, b=0.42, h=0.5)
    for i in range(3):                               # die erbeuteten Kisten
        birnenkiste((-1.25, 7.0 - i * 0.05, boden + i * 0.76), s=1.0)
    lampe = R.deckenlampe(x=0.55, y=5.0, z=5.72, an=True, kabel=1.8)
    halter = F.leer("lampenhalter", (0.55, 5.0, 7.5))
    for o in lampe:
        o.location = (o.location.x - 0.55, o.location.y - 5.0, o.location.z - 7.5)
        o.parent = halter
    licht = Licht(lampe, dunkel=(0.93, 0.92, 0.92))
    gus = G.bauen(pos=(-0.45, 4.9, boden), tun="shaking_fist", drehung=0.45, blick=(0.5, 0.8))
    zurueck = K.eintinten(F.figur(name="gusschatten", pos=(1.0, 7.5, boden + 0.35),
                                  drehung=-0.35, ausdruck="wut", gross=0.95, haar_stil="glatze"),
                          (0.36, 0.17, 0.24, 1), brauen=True)
    FL = 2.6
    AUF = 0.7

    def posieren(t):
        a = 1.0
        if reisst:
            r = t - AUF
            a = B.weich(r, 0, 0.12) - (0.16 * math.exp(-r * 5) * abs(math.sin(r * 16)) if r > 0.12 else 0)
        for angel, sx in fluegel:
            angel.rotation_euler.z = -sx * 2.9 * a
        d = -1 if reisst else t - FL
        an = not (0 < d < 0.09 or 0.18 < d < 0.32 or 0.42 < d < 0.48)
        licht.setzen(1.0 if an else 0.12)
        stutzt = 0 if reisst else B.weich(t, FL, FL + 0.15) * (1 - B.weich(t, FL + 0.8, FL + 1.1))
        for o in zurueck.teile:
            if o.type == 'MESH' and not o.get("aus"):
                o.hide_render = reisst
        halter.rotation_euler.y = 0.09 * B.welle(t, 0.55)
        halter.rotation_euler.x = 0.04 * B.welle(t, 0.41)
        # Sein eigener Schatten an der Wand bruellt zurueck
        zurueck.zuruecksetzen()
        zurueck.wurzel.scale.y = 0.02
        zurueck.wurzel.rotation_euler.z = 0
        zurueck.wurzel.location.x += 0.10 * B.welle(t, 1.1)
        B.bruellen(zurueck, t, 0.3 + 0.7 * abs(B.welle(t, 0.8, 1.2)))
        B.arm(zurueck, 0, (0.9, 0, 0.1), (0.2 + 0.4 * B.welle(t, 2.5), 0, 1.0))
        gus.zuruecksetzen()
        B.leben(gus, t, 0.3)
        B.arm(gus, 1, (0.2, -0.1, -1.0))
        B.faust(gus, t, 0, 1.0 - 0.75 * stutzt)
        B.reden(gus, t, 1.0 - stutzt)
        B.kopf_drehen(gus, 0.22, 0.30 - 0.12 * stutzt)
        gus.wurzel.location.z += 0.13 * abs(B.welle(t, 1.4)) * (1 - stutzt)
        gus.wurzel.location.x -= 0.16 * stutzt
        B.glotzen(gus, stutzt)
        B.bruellen(gus, t, 0.8 * (1 - stutzt))
        if reisst:
            # Lehnt sich raus, beide Haende auf der Fensterbank, sucht den Schuldigen
            gus.zuruecksetzen()
            B.leben(gus, t, 0.3)
            v = B.weich(t, AUF, AUF + 0.2)
            gus.wurzel.location = (0, B.misch(5.2, 3.25, v), boden + 0.35)
            gus.wurzel.rotation_euler = (0.30 * v, 0, 0)
            for i in (0, 1):
                B.arm(gus, i, (0.45, -0.5, -0.8), (0.0, -0.9, -0.4), v)
            B.bruellen(gus, t, B.weich(t, AUF + 0.1, AUF + 0.2))
            B.kopf_drehen(gus, 0.75 * B.welle(t - AUF - 0.6, 0.45) * B.weich(t, AUF + 0.6, AUF + 0.8))

    return Szene((0.0, -6.8, 4.5), 38, (1.565, 0, 0), posieren, 5.0,
                 dict(auf=AUF) if reisst else dict(flackern=FL))


# ------------------------------------------------- 6 Streit vor dem Laden
def _schild(farbe, zeichen):
    """Verkehrsschild am Pfahl. zeichen(eltern) malt das Symbol."""
    h = F.leer("strassenschild", (0, 0, 0))
    F.klotz("pfahl", (0, 0, 0.8), (0.05, 0.05, 0.8), (0.62, 0.64, 0.70, 1), bevel=0.02, eltern=h)
    F.klotz("schildblatt", (0, -0.06, 1.75), (0.36, 0.04, 0.36), farbe, bevel=0.06, eltern=h)
    zeichen(h)
    return h


def _buszeichen(h):
    weiss = (0.98, 0.98, 0.98, 1)
    F.klotz("zeichen", (0, -0.11, 1.80), (0.22, 0.01, 0.15), weiss, bevel=0.01, eltern=h)
    for sx in (-1, 1):
        F.klotz("zeichen", (sx * 0.10, -0.125, 1.84), (0.07, 0.01, 0.06), (0.20, 0.34, 0.62, 1), bevel=0, eltern=h)
        F.kugel("zeichen", (sx * 0.12, -0.11, 1.62), 0.05, weiss, eltern=h)


def _parkzeichen(h):
    """Ein kleines Auto von der Seite."""
    weiss = (0.98, 0.98, 0.98, 1)
    F.klotz("zeichen", (0, -0.11, 1.72), (0.25, 0.01, 0.07), weiss, bevel=0.01, eltern=h)
    F.klotz("zeichen", (0.0, -0.11, 1.84), (0.14, 0.01, 0.06), weiss, bevel=0.01, eltern=h)
    for sx in (-1, 1):
        F.kugel("zeichen", (sx * 0.14, -0.11, 1.62), 0.055, weiss, eltern=h)


def laptop(loc=(0, 0, 0), eltern=None, s=1.0, offen=1.75):
    """Aufgeklappter Laptop, Drehpunkt am Scharnier. Bildschirm zeigt nach -y.
    Gibt (halter, deckel) zurueck, deckel.rotation_euler.x = 0 ist zu."""
    h = F.leer("laptop", loc, eltern)
    grau = (0.66, 0.67, 0.72, 1)
    F.klotz("laptopboden", (0, -0.30 * s, 0.02 * s), (0.42 * s, 0.30 * s, 0.022 * s), grau, bevel=0.01, eltern=h)
    F.klotz("tasten", (0, -0.24 * s, 0.045 * s), (0.36 * s, 0.17 * s, 0.004), (0.18, 0.18, 0.22, 1), bevel=0, eltern=h)
    d = F.leer("laptopdeckel", (0, 0, 0.05 * s), h, rot=(-offen, 0, 0))
    F.klotz("laptopdeckel", (0, -0.30 * s, 0.015 * s), (0.42 * s, 0.30 * s, 0.018 * s), grau, bevel=0.01, eltern=d)
    F.klotz("bildschirm", (0, -0.30 * s, -0.006 * s), (0.38 * s, 0.26 * s, 0.004), (0.62, 0.84, 1.0, 1), bevel=0, eltern=d, glut=0.8)
    return h, d


def tasse(loc=(0, 0, 0), s=1.0, eltern=None, farbe=(0.98, 0.97, 0.94, 1), schrift=True):
    """Tasse mit SAM darauf, aus Balken gesetzt. Hoehe 0.4 mal s."""
    h = F.leer("tasse", loc, eltern)
    F.klotz("tassenwand", (0, 0, 0.20 * s), (0.17 * s, 0.17 * s, 0.20 * s), farbe, bevel=0.05 * s, eltern=h)
    F.klotz("kaffee", (0, 0, 0.398 * s), (0.13 * s, 0.13 * s, 0.006 * s), (0.36, 0.20, 0.12, 1), bevel=0, eltern=h)
    for z, b in ((0.29, 0.045), (0.11, 0.045)):
        F.klotz("henkel", (0.21 * s, 0, z * s), (b * s, 0.03 * s, 0.022 * s), farbe, bevel=0.01, eltern=h)
    F.klotz("henkel", (0.26 * s, 0, 0.20 * s), (0.022 * s, 0.03 * s, 0.11 * s), farbe, bevel=0.01, eltern=h)
    if schrift:
        rot, y = (0.86, 0.16, 0.18, 1), -0.175 * s
        def strich(x, z, b, hh, w=0.0):
            F.klotz("schrift", (x * s, y, z * s), (b * s, 0.006 * s, hh * s), rot, bevel=0, eltern=h, rot=(0, w, 0))
        for z in (0.255, 0.20, 0.145):                   # S
            strich(-0.095, z, 0.032, 0.009)
        strich(-0.118, 0.228, 0.009, 0.030); strich(-0.072, 0.172, 0.009, 0.030)
        strich(-0.018, 0.20, 0.009, 0.062, 0.24); strich(0.018, 0.20, 0.009, 0.062, -0.24)   # A
        strich(0.0, 0.18, 0.018, 0.008)
        strich(0.065, 0.20, 0.009, 0.062); strich(0.128, 0.20, 0.009, 0.062)                 # M
        strich(0.082, 0.225, 0.009, 0.036, -0.45); strich(0.111, 0.225, 0.009, 0.036, 0.45)
    return h


def _sessel(**k):
    import zimmer
    return zimmer.sesselfigur(ausdruck="wut", **k)


STREITER = {
    **{n: dict(wer=(lambda n: lambda **k: __import__("gegner").bauen(n, **k))(n), farben=f, fetzen=z,
               ding=(lambda n: lambda: __import__("gegner").ding(n))(n)) for n, f, z in (
        ("tasse", ((0.98, 0.88, 0.70, 1), (0.98, 0.88, 0.70, 1)), ((0.07, 0.07, 0.07), (0.36, 0.20, 0.12, 1))),
        ("bett", ((0.98, 0.96, 0.92, 1), (0.42, 0.52, 0.86, 1)), ((0.07, 0.015, 0.16), (1, 1, 1, 1))),
        ("schrank", ((0.76, 0.52, 0.32, 1), (0.58, 0.36, 0.22, 1)), ((0.16, 0.02, 0.18), (0.36, 0.60, 0.92, 1))),
        ("stuhl", ((0.80, 0.58, 0.36, 1), (0.58, 0.38, 0.22, 1)), ((0.04, 0.04, 0.20), (0.80, 0.58, 0.36, 1))),
        ("tuer", ((0.28, 0.58, 0.90, 1), (0.90, 0.72, 0.48, 1)), ((0.05, 0.03, 0.22), (0.90, 0.72, 0.48, 1))),
        ("tafel", ((0.13, 0.17, 0.24, 1), (0.50, 0.52, 0.58, 1)), ((0.07, 0.02, 0.07), (1.0, 0.72, 0.16, 1))),
        ("chorleiter", (F.HAUT["warm"], (0.10, 0.10, 0.14, 1)), ((0.14, 0.008, 0.19), (0.98, 0.98, 0.96, 1))),
        ("buerostuhl", (F.HAUT["hell"], (0.30, 0.30, 0.36, 1)), ((0.07, 0.07, 0.07), (0.10, 0.10, 0.13, 1))),
        ("telefonzelle", ((0.88, 0.18, 0.20, 1), (0.88, 0.18, 0.20, 1)), ((0.06, 0.06, 0.03), (0.98, 0.80, 0.26, 1))),
        ("busfahrer", (F.HAUT["dunkel"], (0.20, 0.30, 0.52, 1)), ((0.10, 0.008, 0.17), (0.60, 0.84, 1.0, 1))),
        ("boot", ((0.90, 0.24, 0.22, 1), (0.90, 0.24, 0.22, 1)), ((0.06, 0.06, 0.02), (1.0, 0.78, 0.20, 1))),
        ("wal", ((0.20, 0.44, 0.78, 1), (0.20, 0.44, 0.78, 1)), ((0.07, 0.07, 0.09), (0.66, 0.88, 1.0, 1))))},
    "sessel": dict(wer=_sessel, farben=((0.72, 0.24, 0.30, 1), (0.86, 0.34, 0.38, 1)), ding=lambda: sandwich((0, 0, 0), s=2.6, halb=True),
                   fetzen=((0.12, 0.06, 0.10), (0.98, 0.96, 0.92, 1))),
    "dale": dict(wer=lambda **k: leute.dale(ausdruck="wut", **k),
                 farben=(F.HAUT["mittel"], leute.DALE["hemd"]), ding=lambda: _schild((0.98, 0.76, 0.16, 1), _buszeichen),
                 fetzen=((0.035, 0.02, 0.26), (0.74, 0.72, 0.68, 1))),
    "monday": dict(wer=lambda **k: leute.monday(**k), farben=(F.HAUT["hell"], leute.BEIGE),
                   ding=lambda: laptop(s=1.6)[0], fetzen=((0.17, 0.008, 0.22), (0.98, 0.98, 0.96, 1))),
    "postbote": dict(wer=lambda **k: leute.postbote(ausdruck="wut", **k),
                     farben=(F.HAUT["dunkel"], leute.POSTBOTE["hemd"]), ding=lambda: tasse(s=2.4),
                     fetzen=((0.20, 0.010, 0.13), (0.98, 0.95, 0.86, 1))),
    "fahrer": dict(wer=lambda **k: F.figur(name="fahrer", ausdruck="wut", **leute.FAHRER, **k),
                   farben=(F.HAUT["hell"], leute.FAHRER["hemd"]), ding=lambda: _schild((0.18, 0.42, 0.90, 1), _parkzeichen),
                   fetzen=((0.10, 0.008, 0.17), (1.0, 0.88, 0.40, 1))),
}


def streit(gegner="haendler"):
    """Schluss jeder Folge: Gus geraet aneinander, mit dem Haendler oder mit
    gegner="gans" (Salzstreuer, Federn), "dale" (Haltestellenschild,
    Barthaare), "monday" (Laptop, Papier), "postbote" (Tasse, Briefe),
    "fahrer" (Parkschild, Strafzettel), "sessel" (Sandwich, Polsterwatte),
    ab Folge 8 "tuer", "tafel", "chorleiter", "buerostuhl", "telefonzelle",
    "busfahrer", "wal", "boot" (siehe kit/gegner.py).

    Bis "los" bruellen sie sich an, dann stuerzen sie aufeinander zu und
    verschwinden in der Staubwolke. Comicraufe ohne Treffer. Bei "ende" ist
    die Wolke noch da, das Bild laesst sich beliebig lang halten."""
    sc = _leer(NACHTLICHT)
    rnd = random.Random(97)
    _fassade((-1.75, 2.45, 1.75, 1.35), y=6.0, hoehe=10.0, wand=(0.80, 0.42, 0.40, 1), seed=2)
    L.fliesenboden(11, 14, a=(0.52, 0.50, 0.68, 1), b=(0.44, 0.42, 0.60, 1), seed=11, kachel=1.3)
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
    mit_gans = gegner == "gans"
    andere = STREITER.get(gegner)
    kiste = (R.salzstreuer(s=2.6) if mit_gans else andere["ding"]() if andere else birnenkiste((0, 0, 0)))
    gus = G.bauen(pos=(-1.35, 2.2, 0), tun="pointing", drehung=0.95)
    if mit_gans:
        haendler = gans.Gans((1.45, 2.3, 0), drehung=-0.95, gross=1.35)
        farben = (gans.WEISS, gans.ORANGE)
    elif andere:
        haendler = andere["wer"](pos=(1.35, 2.3, 0), drehung=-0.95)
        farben = andere["farben"]
    else:
        haendler = F.figur(name="haendler", pos=(1.35, 2.3, 0), ausdruck="wut",
                           drehung=-0.95, **HAENDLER)
        farben = (F.HAUT[HAENDLER["haut"]], HAENDLER["hemd"])
    _, wirbeln = G.keilerei(pos=(0, 2.1, 0), groesse=1.35, seed=1, gegner=farben)
    federn = [F.klotz("feder", (0, 0, 0), *(andere["fetzen"] if andere else ((0.07, 0.015, 0.20), gans.WEISS)), bevel=0.012, seg=2)
              for _ in range(18 if mit_gans or andere else 0)]
    F.beweglich(federn)
    wolke = [o for o in bpy.data.objects if o.name.split(".")[0] in ("staub", "glied")]
    lose = [] if mit_gans or andere else [R.gluehbirne(r=0.15) for _ in range(3)]
    LOS = 2.8
    ZU = LOS + 0.45

    def posieren(t):
        ran = B.weich(t, LOS, ZU)
        kampf = t >= ZU
        for f, sx, ph in ((gus, -1, 0.3), (haendler, 1, 1.9)):
            f.zuruecksetzen()
            f.zeigen(not kampf)
            if f is haendler and mit_gans:
                f.leben(t)
                f.schauen(-0.95 * B.weich(t, 1.2, 1.5) * (1 - ran))   # starrt in die Kamera
                f.flattern(t, ran)
                f.schnabel(ran)
            else:
                B.leben(f, t, ph)
            f.wurzel.location.x -= sx * 0.35 * ran      # mehr, und die Koepfe stecken ineinander
            f.wurzel.rotation_euler.x += 0.10 * ran
            f.wurzel.location.z += 0.5 * math.sin(ran * math.pi)
        # Abwechselnd bruellen: erst Gus, dann der Haendler, dann beide
        g = 1 - B.weich(t, 1.1, 1.3) + B.weich(t, 1.9, 2.1)
        h = B.weich(t, 1.1, 1.3)
        B.reden(gus, t, g)
        if not mit_gans:
            B.reden(haendler, t + 0.4, h)
        B.arm(gus, 1, (0.0, -1.0, 0.10 + 0.22 * B.welle(t, 2.4)), w=g * (1 - ran))
        B.faust(gus, t, 0, B.weich(t, 1.9, 2.2))
        gus.wurzel.location.z += 0.10 * abs(B.welle(t, 1.7)) * g * (1 - ran)
        if not mit_gans:
            B.verschraenken(haendler, (1 - h) * (1 - ran))
            B.arm(haendler, 0, (0.0, -1.0, 0.05 + 0.22 * B.welle(t, 2.1)), w=h * (1 - ran))
            B.bruellen(haendler, t, max(ran, 0.8 * h))
            B.glotzen(haendler, 0.7 * h * (1 - ran))
        B.bruellen(gus, t, max(ran, 0.8 * min(1.0, g)))
        B.huepfen(gus, t, 2.2, 0.3, g * (1 - ran))
        for f in (gus,) if mit_gans else (gus, haendler):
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
        # Federn schweben in Boegen herunter, immer neue
        for i, o in enumerate(federn):
            r = k - 0.05 - 0.13 * i
            o.hide_render = r <= 0
            r = max(0.0, r) % 2.4
            a = i * 2.399
            raus = 1.1 + 1.0 * B.weich(r, 0, 0.5)
            o.location = (math.cos(a) * raus * 1.15 + 0.22 * B.welle(r, 0.9, a),
                          1.2 + 0.5 * math.sin(a),
                          1.6 + 2.2 * B.weich(r, 0, 0.45) + 0.7 * math.sin(a) - 1.75 * max(0, r - 0.45))
            o.rotation_euler = (0.5 * B.welle(r, 0.9, a), 0.9 * B.welle(r, 0.9, a + 1) + a, 0)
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
