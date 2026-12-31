"""Hush bei Tag: Strasse vor den Haeusern, Bushaltestelle."""
import math, random
import bpy
import figur as F, raum as R, leben as L, bewegung as B, gus as G, gans, leute
from szenen import Szene, _leer, HAUSFARBEN, _fassade, _schild, _buszeichen
from kueche import staub

TAGLICHT = ((0.62, 0.80, 1.0, 1), 0.70)
HIMMELBLAU = (0.36, 0.72, 0.98, 1)
KAMERA = ((0.0, -8.4, 3.5), 34, (1.500, 0, 0))


def sonne(energie=2.1, farbe=(1.0, 0.94, 0.82), rot=(0.85, 0.25, 0.5)):
    d = bpy.data.lights.new("sonne", 'SUN')
    d.energy, d.color, d.angle = energie, farbe, 0.05
    o = bpy.data.objects.new("sonne", d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    return o


def tag(himmel=HIMMELBLAU, licht=TAGLICHT, wolken=True, boden=True, seed=0):
    _leer(licht)
    rnd = random.Random(400 + seed)
    # Selbstleuchtend, sonst haengt die Himmelsfarbe vom Sonnenstand ab
    F.klotz("tageshimmel", (0, 40, 10), (60, 0.3, 30), himmel, bevel=0, glut=0.30)
    if wolken:
        for x, z in ((-9, 17), (4.5, 20), (12, 16.5)):
            for i in range(4):
                F.kugel("wolke", (x + (i - 1.5) * 1.5, 38, z + (0.6 if i in (1, 2) else 0)), rnd.uniform(1.1, 1.7), (1, 1, 1, 1), 3, glut=0.5).visible_shadow = False
    if boden:
        # Grund unter den Fugen, sonst scheint der Himmel durch
        F.klotz("grund", (0, 6, -0.45), (30, 34, 0.05), (0.62, 0.54, 0.46, 1), bevel=0)
        L.fliesenboden(13, 14, a=(0.80, 0.70, 0.56, 1), b=(0.70, 0.58, 0.46, 1), seed=21, kachel=1.4, vorn=-6)
    sonne()
    return rnd


def hausreihe(y=11.0, seed=0):
    """Bunte Haeuser nebeneinander mit Tueren, dazu Buesche."""
    rnd = random.Random(410 + seed)
    for i in range(6):
        x = (i - 2.5) * 4.3
        h = rnd.uniform(5.2, 6.8)
        R.haus(x, y, b=1.95, h=h, tiefe=1.7, reihen=3, seed=30 + i, wand=HAUSFARBEN[(i + seed) % 6], fenster_an=0,
               glas=(0.55, 0.80, 0.98, 1))
        F.klotz("haustuer", (x, y - 1.75, 0.95), (0.46, 0.06, 0.95), HAUSFARBEN[(i + seed + 3) % 6], bevel=0.04)
        F.kugel("tuerknauf", (x + 0.30, y - 1.84, 0.95), 0.06, R.MESSING)
    for x in (-6.4, -2.15, 2.15, 6.4):
        for k in range(3):
            F.kugel("busch", (x + (k - 1) * 0.42, y - 1.9, 0.42), rnd.uniform(0.42, 0.60), (0.34, 0.72, 0.30, 1))
    F.klotz("bordstein", (0, y - 3.2, 0.05), (14, 0.14, 0.12), (0.92, 0.90, 0.86, 1), bevel=0.03)


# ----------------------------------------------------------- Haltestelle
def haltestelle(aktion="gus", dale_da=True):
    """Bushaltestelle mit Dale, Bart bis zum Boden, seit 1974.

    gus     Gus will auf den Bus warten und schimpft auf Dale ein, der steht
            im Weg und ruehrt sich nicht. Bei "zeigt" zeigt er auf ihn.
    allein  Dale allein, ein Vogel sitzt auf seinem Kopf. Zum Rauszoomen.
    bus     Folge 6: siehe kit/verkehr.py"""
    tag(seed=1)
    hausreihe(12.0, seed=1)
    gelb, rahmen = (0.98, 0.76, 0.16, 1), (0.26, 0.52, 0.80, 1)
    # Unterstand, um Dale herum gebaut
    for sx in (-1, 1):
        F.klotz("pfosten", (0.35 + sx * 2.35, 5.4, 2.45), (0.09, 0.09, 2.45), rahmen, bevel=0.03)
        F.klotz("pfosten", (0.35 + sx * 2.35, 3.4, 2.45), (0.09, 0.09, 2.45), rahmen, bevel=0.03)
    F.klotz("haltedach", (0.35, 4.3, 5.0), (2.75, 1.45, 0.12), gelb, bevel=0.05)
    F.klotz("rueckscheibe", (0.35, 5.45, 2.7), (2.25, 0.03, 1.7), (0.72, 0.90, 0.98, 1), bevel=0)
    F.klotz("sitzbank", (1.45, 4.9, 0.95), (0.95, 0.34, 0.07), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("bankfuss", (1.45 + sx * 0.7, 4.9, 0.45), (0.06, 0.26, 0.45), rahmen, bevel=0.02)
    s = _schild(gelb, _buszeichen)
    s.location, s.scale = (-2.75, 3.2, 0), (1.9, 1.9, 1.9)
    d = leute.dale(pos=(0.0, 4.0, 0)) if dale_da else None
    vogel = None
    if d:
        # Nest und Vogel auf dem Kopf, Spinnweben an den Schultern
        for i in range(8):
            a = i * math.tau / 8
            F.klotz("nest", (math.cos(a) * 0.30, math.sin(a) * 0.30, 0.95), (0.17, 0.05, 0.06), (0.56, 0.38, 0.20, 1),
                    bevel=0.02, eltern=d.kopf, rot=(0.2, 0.1, a + 1.57))
        vogel = F.leer("vogel", (0, 0, 1.10), d.kopf)
        F.kugel("vogelleib", (0, 0, 0), 0.19, (0.96, 0.42, 0.36, 1), eltern=vogel)
        F.kugel("vogelkopf", (0, -0.10, 0.22), 0.12, (0.96, 0.42, 0.36, 1), eltern=vogel)
        F.klotz("vogelschnabel", (0, -0.24, 0.21), (0.03, 0.06, 0.025), (0.98, 0.76, 0.2, 1), bevel=0.01, eltern=vogel)
        for sx in (-1, 1):
            F.kugel("vogelauge", (sx * 0.05, -0.20, 0.26), 0.02, (0.05, 0.05, 0.06, 1), eltern=vogel)
    gus = G.bauen(pos=(-1.75, 2.6, 0), tun="lurking", drehung=0.95) if aktion == "gus" else None
    ZEIGT = 0.8

    def posieren(t):
        if d:
            d.zuruecksetzen()
            B.blinzeln(d, t, 0.2, 3.7)
            d.kopf.location.z += 0.015 * B.welle(t, 0.2)
            hop = abs(B.welle(t, 1.5)) if t % 2.6 < 0.67 else 0
            vogel.location.z = 1.10 + 0.12 * hop
            vogel.rotation_euler.z = 0.9 * (1 if t % 5.2 > 2.6 else -0.4)
        if gus:
            gus.zuruecksetzen()
            B.leben(gus, t, 0.3)
            v = B.weich(t, ZEIGT - 0.2, ZEIGT)
            B.bruellen(gus, t, 0.3 + 0.7 * abs(B.welle(t, 0.8)))
            B.huepfen(gus, t, 2.1, 0.26, v)
            B.arm(gus, 0, (0.0, -1.0, 0.25 + 0.25 * B.welle(t, 2.3)), w=v)
            B.faust(gus, t, 1, B.weich(t, 2.0, 2.3))

    return Szene(*KAMERA, posieren, 4.0, dict(zeigt=ZEIGT) if gus else None)


# ----------------------------------------------------------- Strasse
def strasse(aktion="stopp"):
    """Strasse am Tag.

    stopp    zwei Nachbarn reden, bei "geht" laeuft der linke mitten im Satz
             davon, der andere bleibt mit offenem Mund stehen
    fenster  das eigene Haus: in der Tuer reden Papa und die Gans, davor steht
             Gus' Schubkarre quer. Schwester und Mama klettern aus dem Fenster
    weg      der Erzaehler von hinten, bei "weg" ist er weg, nur Staub"""
    return {"stopp": _stopp, "fenster": _fenster, "weg": _weg}[aktion]()


def _stopp():
    tag()
    hausreihe()
    a = F.figur(name="nachbar", pos=(-1.15, 3.2, 0), drehung=0.95, ausdruck="froh", haut="warm", haar_stil="stacheln",
                haar_farbe="schwarz", hemd=(0.98, 0.62, 0.20, 1), hose=(0.28, 0.36, 0.58, 1))
    b = F.figur(name="nachbarin", pos=(1.15, 3.3, 0), drehung=-0.95, ausdruck="neutral", haut="mittel", haar_stil="lang",
                haar_farbe="blond", hemd=(0.36, 0.70, 0.84, 1), hose=(0.40, 0.30, 0.46, 1))
    GEHT = 1.8

    def posieren(t):
        a.zuruecksetzen()
        b.zuruecksetzen()
        B.leben(b, t, 1.7)
        w = B.weich(t, GEHT, GEHT + 0.15)
        if t < GEHT:
            B.leben(a, t, 0.4)
            B.reden(a, t)
            B.arm(a, 0, (0.3, -0.8, -0.2), (0.4 + 0.3 * B.welle(t, 1.6), -0.8, 0.5))
        else:
            B.weg(a, (-1.15, 3.2), (-6.5, 1.8), (t - GEHT) / 2.2)
            B.gehen(a, t, 1.7)
        B.kopf_drehen(b, 0.25 * B.weich(t, GEHT + 0.6, GEHT + 1.0))
        B.glotzen(b, B.weich(t, GEHT + 0.5, GEHT + 0.6))
        B.bruellen(b, 0.0, 0.55 * w)

    return Szene(*KAMERA, posieren, 4.0, dict(geht=GEHT))


def _weg():
    tag(seed=2)
    hausreihe(seed=2)
    e = F.figur(name="erzaehler", pos=(0, 2.2, 0), drehung=math.pi, **leute.ERZAEHLER)
    WEG = 1.6
    puff = staub((0.0, 2.2, 0.3), n=12, seed=3)

    def posieren(t):
        e.zuruecksetzen()
        B.leben(e, t, 0.4)
        B.arm(e, 1, (0.6, -0.4, -0.3), (0.5, -0.3, 0.8 + 0.2 * B.welle(t, 1.5)), 1 - B.weich(t, 1.2, 1.4))
        r = t - WEG
        # Holt kurz Schwung und ist weg
        e.wurzel.location.x += 0.22 * B.weich(r, -0.3, -0.05) if r < 0 else -46 * r
        e.wurzel.rotation_euler.y += 0.18 * B.weich(r, -0.3, -0.05)
        e.zeigen(r < 0.25)
        puff(r)

    return Szene(*KAMERA, posieren, 4.0, dict(weg=WEG))


def _fenster():
    tag(seed=3)
    # Hausfront mit zwei Loechern: Tuer links, Fenster rechts
    farbe = (0.99, 0.80, 0.42, 1)
    R.wand_mit_loechern(9, 9.0, 6.0, farbe, [(-1.75, 0, 4.4, 1.05), (1.75, 2.0, 4.5, 1.10)])
    rnd = random.Random(5)
    for i in range(26):                                       # Putzstreifen
        F.klotz("latte", (rnd.choice((-1, 1)) * rnd.uniform(3.2, 7.5), 5.73, 0.4 + (i % 13) * 0.68), (rnd.uniform(0.5, 1.1), 0.02, 0.05),
                L.streu((0.95, 0.72, 0.34, 1), rnd), bevel=0)
    for dx in (-1.13, 1.13):
        F.klotz("tuerrahmen", (-1.75 + dx, 5.72, 2.25), (0.10, 0.12, 2.25), R.HOLZ_HELL, bevel=0.03)
        F.klotz("rahmen", (1.75 + dx * 1.04, 5.72, 3.25), (0.10, 0.12, 1.35), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (-1.75, 5.72, 4.5), (1.23, 0.12, 0.12), R.HOLZ_HELL, bevel=0.03)
    for z in (1.95, 4.55):
        F.klotz("rahmen", (1.75, 5.68, z), (1.28, 0.20, 0.09), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerblatt", (-2.95, 5.1, 2.2), (0.07, 0.95, 2.15), (0.90, 0.32, 0.30, 1), bevel=0.04)
    F.klotz("innenwand", (0, 9.5, 4.5), (9, 0.1, 4.5), (0.98, 0.66, 0.34, 1), bevel=0, glut=0.25)
    F.klotz("innenboden", (0, 7.8, -0.02), (9, 1.8, 0.05), R.DIELE, bevel=0)
    L.markise(-1.75, 5.2, 5.2, b=1.5)
    for x in (4.3, -4.6):
        for k in range(3):
            F.kugel("busch", (x + (k - 1) * 0.45, 5.0, 0.45), 0.55, (0.34, 0.72, 0.30, 1))
    papa = F.figur(name="papa", pos=(-1.15, 7.2, 0), drehung=-0.75, ausdruck="froh", **leute.PAPA)
    leute.bart(papa, 0.9, (0.13, 0.12, 0.13, 1))
    g = gans.Gans((-2.2, 6.7, 0), drehung=0.75, gross=1.30)
    # Gus' Schubkarre quer davor
    karre = F.leer("schubkarre", (-1.75, 4.1, 0))
    F.klotz("wanne", (0, 0, 0.85), (0.95, 0.50, 0.32), (0.26, 0.62, 0.40, 1), bevel=0.10, eltern=karre)
    F.klotz("ladung", (0, 0, 1.12), (0.82, 0.40, 0.12), (0.52, 0.34, 0.20, 1), bevel=0.05, eltern=karre)
    F.kugel("rad", (-1.05, 0, 0.36), 0.36, (0.14, 0.14, 0.16, 1), 3, karre).scale.y = 0.30
    for sy in (-1, 1):
        F.klotz("griff", (1.15, sy * 0.36, 0.95), (0.60, 0.045, 0.045), R.HOLZ, bevel=0.02, eltern=karre)
        F.klotz("stuetze", (0.55, sy * 0.36, 0.28), (0.05, 0.05, 0.28), (0.3, 0.3, 0.34, 1), bevel=0.02, eltern=karre)
    kind = F.figur(name="schwester", pos=(1.75, 6.2, 0), ausdruck="platt", **leute.SCHWESTER)
    mom = F.figur(name="mom", pos=(1.75, 7.6, 0), ausdruck="neutral", **leute.MAMA)
    RAUS = 1.0

    def posieren(t):
        for f, ph in ((papa, 2.0), (kind, 0.8), (mom, 2.6)):
            f.zuruecksetzen()
            B.leben(f, t, ph)
        g.zuruecksetzen()
        g.leben(t)
        B.reden(papa, t, 0.8)
        g.schnabel(0.6 * abs(B.welle(t, 1.2)) * (B.welle(t, 0.4) > 0))
        # Schwester klettert heraus: hoch, kopfueber rueber, plumps, steht auf, geht
        a = t - RAUS
        W = kind.wurzel
        hoch = B.weich(a, 0.0, 0.5)
        kipp = B.weich(a, 0.4, 0.9)
        steh = B.weich(a, 1.4, 1.8)
        W.location = (1.75, B.misch(6.6, 4.6, kipp), B.misch(0.3, 1.7, hoch) * (1 - B.weich(a, 0.8, 1.1)) + 0.30 * B.weich(a, 0.8, 1.1) * (1 - steh))
        W.rotation_euler.x += 1.57 * kipp * (1 - steh)
        for i in (0, 1):
            B.arm(kind, i, (0.3, -0.4, 1.0), w=hoch * (1 - steh))
        if a > 1.9:
            B.weg(kind, (1.75, 4.6), (6.5, 2.2), (a - 1.9) / 2.2)
            B.gehen(kind, t, 1.6)
        # Mama steht schon dahinter an und schaut auf die Uhr
        B.arm(mom, 0, (0.2, -0.8, -0.5), (-0.6, -0.7, 0.25), 1 - B.weich(a, 1.6, 1.9))
        mom.wurzel.location.y -= 0.9 * B.weich(a, 1.6, 2.2)
        mom.wurzel.location.z += 0.6 * B.weich(a, 2.0, 2.6)

    return Szene((0.0, -7.6, 3.6), 34, (1.500, 0, 0), posieren, 4.5, dict(raus=RAUS))


# ----------------------------------------------------------- Beige
class Beige:
    """Faerbt die ganze Kulisse nach Beige um. setzen(w) mit w von 0 bis 1.
    Greift an den Materialien an und haelt damit auch nach zusammenfassen.py.
    Nach dem Bauen der Kulisse anlegen, was danach kommt, bleibt bunt."""
    ZIEL = (0.98, 0.76, 0.46)

    def __init__(self):
        self.m = []
        for m in bpy.data.materials:
            if m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
                k = m.node_tree.nodes["Principled BSDF"].inputs
                c = tuple(k["Base Color"].default_value)
                g = 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2]
                self.m.append((m, k, c, tuple(z * (0.34 + 0.58 * g) for z in self.ZIEL) + (1,)))

    def setzen(self, w):
        for m, k, c, b in self.m:
            f = tuple(p + (q - p) * w for p, q in zip(c, b))
            k["Base Color"].default_value = f
            k["Emission Color"].default_value = f
            m.diffuse_color = f


def stadttag(aktion="glocke"):
    """Hush von weitem, am Tag.

    glocke  Kirchturm. Bei "vogel" setzt sich eine Taube dazu, die Glocke
            fuehlt sich angegriffen und rastet aus
    beige   bei "beige" kippt alles von bunt nach beige
    schon   alles ist die ganze Zeit beige"""
    nah = aktion == "glocke"
    rnd = tag(seed=4)
    for ry, (y, h, b) in enumerate(((7.0, 4.4, 1.8), (13.5, 6.4, 2.3))):
        n = 6 + ry
        for i in range(n):
            x = (i - (n - 1) / 2) * b * 2.4
            if ry == 0 and abs(x) < 2.3:
                x += math.copysign(0.9, x)
            R.haus(x, y + (i % 2) * 0.7, b=b * rnd.uniform(0.9, 1.1), h=h * rnd.uniform(0.85, 1.15), tiefe=b * 0.9,
                   reihen=2 + i % 2, seed=60 + ry * 10 + i, wand=HAUSFARBEN[(i + ry * 2) % 6], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    # Kirchturm mit offener Glockenstube
    tx, ty, creme = 0.0, 6.0, (0.98, 0.92, 0.80, 1)
    F.klotz("turm", (tx, ty, 3.2), (1.35, 1.35, 3.2), creme, bevel=0.05)
    F.klotz("kirchentuer", (tx, ty - 1.37, 1.0), (0.55, 0.06, 1.0), (0.62, 0.30, 0.24, 1), bevel=0.05)
    F.klotz("gesims", (tx, ty, 6.45), (1.55, 1.55, 0.12), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("saeule", (tx + sx * 1.2, ty + sy * 1.2, 7.7), (0.17, 0.17, 1.2), creme, bevel=0.03)
    F.klotz("gesims", (tx, ty, 8.95), (1.6, 1.6, 0.12), R.HOLZ_HELL, bevel=0.03)
    for i in range(6):
        F.klotz("turmdach", (tx, ty, 9.25 + i * 0.36), (1.5 - i * 0.24, 1.5 - i * 0.24, 0.19), (0.88, 0.34, 0.30, 1), bevel=0.03)
    gold = (0.98, 0.76, 0.22, 1)
    g = F.leer("glocke", (tx, ty - 0.35, 8.75))
    for z, r in ((-0.35, 0.34), (-0.62, 0.50), (-0.92, 0.62), (-1.16, 0.74)):
        F.klotz("glockenteil", (0, 0, z), (r, r, 0.17), gold, bevel=0.10, eltern=g)
    kl = F.leer("kloeppel", (0, 0, -0.7), g)
    F.kugel("kloeppel", (0, -0.1, -0.75), 0.20, (0.52, 0.38, 0.16, 1), 3, kl)
    # Ein Gesicht, das eindeutig beleidigt ist
    for sx in (-1, 1):
        F.kugel("glockenauge", (sx * 0.24, -0.62, -0.80), 0.15, (1, 1, 1, 1), 3, g)
        F.kugel("glockenpupille", (sx * 0.21, -0.75, -0.80), 0.07, (0.05, 0.05, 0.07, 1), 3, g)
        F.klotz("braue", (sx * 0.24, -0.76, -0.60), (0.17, 0.04, 0.035), (0.36, 0.22, 0.10, 1), bevel=0.01, eltern=g, rot=(0, sx * 0.42, 0))
    v = F.leer("taube", (0, 0, 0))
    F.kugel("taubenleib", (0, 0, 0.22), 0.24, (0.70, 0.74, 0.84, 1), 3, v)
    F.kugel("taubenkopf", (-0.16, 0, 0.50), 0.14, (0.44, 0.52, 0.66, 1), 3, v)
    F.klotz("taubenschnabel", (-0.33, 0, 0.49), (0.07, 0.03, 0.03), (0.98, 0.7, 0.2, 1), bevel=0.01, eltern=v)
    be = Beige() if not nah else None
    VOGEL, KIPPT = 0.9, 1.0

    def posieren(t):
        if be:
            be.setzen(1.0 if aktion == "schon" else B.weich(t, KIPPT, KIPPT + 0.55))
        a = B.weich(t, VOGEL - 0.6, VOGEL)
        v.location = (B.misch(4.5, 1.2, a), ty - 1.35, B.misch(10.0, 6.57, a) + (0 if t < VOGEL + 0.5 else (t - VOGEL - 0.5) * 7))
        if t > VOGEL + 0.5:
            v.location.x += (t - VOGEL - 0.5) * 5
        w = B.weich(t, VOGEL + 0.1, VOGEL + 0.3) if nah else 0.0
        g.rotation_euler = (0.18 * w * B.welle(t, 3.1), 0.62 * w * B.welle(t, 2.4) + 0.03 * B.welle(t, 0.4), 0)
        kl.rotation_euler.y = -0.9 * w * B.welle(t, 2.4, 0.6)
        g.location.x = tx + 0.07 * w * B.welle(t, 11)

    if nah:
        return Szene((0.0, -6.2, 6.4), 36, (1.655, 0, 0), posieren, 3.5, dict(vogel=VOGEL))
    return Szene((0.0, -13.5, 5.6), 30, (1.500, 0, 0), posieren, 4.0, dict(beige=KIPPT))


# ----------------------------------------------------------- Sandwich
def sandwich_in_hand(f, i=1, s=1.15, halb=False):
    import szenen
    h = szenen.sandwich((0, -0.02, -1.02), f.ellenbogen[i], s=s, halb=halb)
    h.rotation_euler = (1.57, 0, 0)
    return h


def halten(f, i=1, w=1.0):
    B.arm(f, i, (0.20, -0.55, -0.80), (-0.10, -1.0, 0.18), w)


def kauen(f, t, i=1, hz=1.5, phase=0.0):
    """Alle zwei Sekunden abbeissen, dazwischen kauen. phase 0 heisst im Takt."""
    k = (t + phase) % 2.0
    ran = B.weich(k, 0.0, 0.25) - B.weich(k, 0.45, 0.7)
    halten(f, i)
    B.arm(f, i, (0.35, -0.75, -0.25), (-0.42, -0.62, 0.85), ran)
    B.reden(f, t + phase, 0.55 if ran < 0.3 else 1.0, hz=hz)
    f.kopf.rotation_euler.x += 0.10 * ran


VOLK = (("nachbar", dict(haut="warm", haar_stil="stacheln", haar_farbe="schwarz", hemd=(0.98, 0.62, 0.20, 1), hose=(0.28, 0.36, 0.58, 1))),
        ("nachbarin", dict(haut="mittel", haar_stil="lang", haar_farbe="blond", hemd=(0.36, 0.70, 0.84, 1), hose=(0.40, 0.30, 0.46, 1))),
        ("papa", leute.PAPA), ("mom", leute.MAMA), ("schwester", leute.SCHWESTER), ("haendler", leute.HAENDLER), ("tante", leute.TANTE))


def _sandwichleute(aktion):
    """alle: jeder haelt eins und starrt in die Kamera. kauen: alle im Takt."""
    tag(seed=5)
    hausreihe(seed=5)
    plaetze = ((-2.3, 4.6), (0.0, 5.0), (2.3, 4.6), (-1.2, 2.9), (1.15, 2.7), (-3.3, 6.6), (3.3, 6.6))
    fs = []
    for (n, kw), (x, y) in zip(VOLK, plaetze):
        fs.append(F.figur(name=n, pos=(x, y, 0), ausdruck="platt" if aktion == "sandwich" else "neutral", drehung=-0.05 * x, **kw))
        sandwich_in_hand(fs[-1])

    def posieren(t):
        for i, f in enumerate(fs):
            f.zuruecksetzen()
            if aktion == "sandwich":
                B.blinzeln(f, t, 0.0, 2.2)         # alle gleichzeitig, das ist unheimlich albern
                halten(f)
                f.wurzel.location.z += 0.10 * abs(B.welle(t, 0.5)) * 0
                B.kopf_drehen(f, 0, 0.03 * B.welle(t, 0.4))
            else:
                kauen(f, t)
                f.wurzel.scale.z *= 1 + 0.025 * B.welle(t, 1.5)

    return Szene(*KAMERA, posieren, 4.0)


def _baeckerei():
    """Die Baeckerei mit ihrer falschen Uhr, daneben die Schule. Gus bruellt
    die Uhr an, bei "springt" springt der Zeiger vor Schreck zurueck."""
    import uhren as U
    tag(seed=6)
    hausreihe(13.0, seed=2)
    _fassade((0.55, 1.6, 1.1, 1.0), y=6.6, breite=2.9, hoehe=6.2, wand=(0.99, 0.72, 0.52, 1), seed=3)
    F.klotz("backstube", (0.55, 8.4, 2.5), (2.4, 0.1, 2.5), (1.0, 0.86, 0.56, 1), bevel=0, glut=0.4)
    F.klotz("regalbrett", (0.55, 7.2, 1.0), (1.1, 0.4, 0.05), R.HOLZ_HELL, bevel=0.02)
    for i in range(5):
        F.kugel("brot", (-0.25 + i * 0.40, 7.0, 1.20), 0.20, (0.90, 0.60, 0.28, 1), 3).scale = (0.19, 0.27, 0.16)
    L.markise(0.55, 6.3, 2.95, b=1.45)
    F.klotz("baeckertuer", (-1.75, 6.3, 1.25), (0.62, 0.07, 1.25), (0.60, 0.34, 0.22, 1), bevel=0.04)
    F.kugel("knauf", (-1.32, 6.2, 1.2), 0.07, R.MESSING)
    # Brezel als Ladenschild
    for a in range(10):
        w = a * math.tau / 10
        F.kugel("brezel", (-1.9 + 0.42 * math.cos(w), 6.1, 4.0 + 0.32 * math.sin(w)), 0.13, (0.72, 0.42, 0.18, 1), 2)
    F.kugel("brezel", (-1.9, 6.05, 4.0), 0.14, (0.72, 0.42, 0.18, 1), 2)
    u = U.Uhr((0.55, 6.15, 4.75), 0.95, (0.90, 0.28, 0.24, 1), 7.85)
    for x, z, r, ze in ((-4.4, 5.0, 0.5, 2.3), (4.6, 4.4, 0.55, 10.6)):
        U.Uhr((x, 11.0, z), r, U.FARBEN[1], ze)
    gus = G.bauen(pos=(-0.9, 3.4, 0), tun="lurking", drehung=0.55)
    SPRINGT = 1.9

    def posieren(t):
        gus.zuruecksetzen()
        B.leben(gus, t, 0.3)
        B.kopf_drehen(gus, 0.35, 0.30)
        B.bruellen(gus, t, 0.3 + 0.7 * abs(B.welle(t, 0.9)))
        B.huepfen(gus, t, 2.0, 0.25)
        B.arm(gus, 0, (0.15, -0.8, 0.75))
        B.faust(gus, t, 1)
        d = t - SPRINGT
        weg_ = 0 if d < 0 else 1 - math.exp(-d * 7) * math.cos(d * 26)
        u.stellen(7.85 + 0.01 * B.welle(t, 1) - 0.15 * weg_)
        u.halter.rotation_euler.y = 0.05 * B.welle(t, 9) * abs(B.welle(t, 0.9))

    return Szene(*KAMERA, posieren, 4.0, dict(springt=SPRINGT))


def _laptop():
    """Monday laeuft mit seinem Laptop herum, alle verstecken sich. Gus nicht,
    der isst. Bei "guckt" schaut Monday direkt in die Kamera."""
    import szenen
    tag(seed=7)
    hausreihe(seed=3)
    m = leute.monday(pos=(0, 2.4, 0))
    lap, _ = szenen.laptop((0, -1.18, 2.02), m.wurzel, 0.85, offen=1.9)
    lap.rotation_euler.z = math.pi
    gus = G.bauen(pos=(2.05, 3.6, 0), tun="lurking", drehung=-0.2)
    sandwich_in_hand(gus)
    F.klotz("muelltonne", (-2.6, 5.4, 0.85), (0.62, 0.55, 0.85), (0.30, 0.62, 0.44, 1), bevel=0.08)
    deckel = F.leer("tonnendeckel", (-2.6, 5.9, 1.72))
    F.klotz("tonnendeckel", (0, -0.5, 0.06), (0.68, 0.60, 0.07), (0.24, 0.52, 0.38, 1), bevel=0.04, eltern=deckel)
    kopf = F.figur(name="schwester", pos=(-2.6, 5.55, -1.1), ausdruck="glotz", **leute.SCHWESTER)
    kopf.wurzel.scale = [z * 0.8 for z in kopf.wurzel.scale]
    versteckt = []
    for x, y, n, kw in ((-0.2, 8.4, *VOLK[0]), (0.6, 8.7, *VOLK[1])):
        versteckt.append(F.figur(name=n, pos=(x, y, -2.2), ausdruck="schreck", **kw))
    for k in range(5):
        F.kugel("busch", (-0.75 + k * 0.5, 7.6, 0.6), 0.72, (0.34, 0.72, 0.30, 1), 3)
    GUCKT = 2.2

    def posieren(t):
        m.zuruecksetzen()
        x = B.misch(-4.3, 0.0, min(1.0, t / GUCKT))
        steh = B.weich(t, GUCKT, GUCKT + 0.2)
        m.wurzel.location.x = x
        m.wurzel.rotation_euler.z += 1.25 * (1 - steh)
        if steh < 1:
            B.gehen(m, t, 1.8, 1 - steh, arme=(False, False))
        for i in (0, 1):
            B.arm(m, i, (0.35, -0.45, -0.85), (-0.05, -1.0, 0.05))
        B.kopf_drehen(m, 0.7 * B.welle(t, 0.8) * (1 - steh))
        B.blinzeln(m, t, 0.4)
        gus.zuruecksetzen()
        B.leben(gus, t, 0.6)
        kauen(gus, t)
        # Deckel auf, Augen raus, Deckel zu, wenn Monday sich dreht
        auf = max(0.0, B.welle(t, 0.55, 0.6)) * (1 - steh)
        kopf.zuruecksetzen()
        kopf.wurzel.location.z += 0.75 * auf
        kopf.zeigen(auf > 0.02)
        deckel.rotation_euler.x = 0.62 * min(1, auf * 1.4)
        for i, f in enumerate(versteckt):
            f.zuruecksetzen()
            f.wurzel.location.z += 0.55 * max(0.0, B.welle(t, 0.6, i * 1.4)) * (1 - steh)

    return Szene(*KAMERA, posieren, 4.0, dict(guckt=GUCKT))


_ALT = strasse


def strasse(aktion="stopp", **kw):
    neu = {"baeckerei": _baeckerei, "laptop": _laptop, "sandwich": lambda: _sandwichleute("sandwich"),
           "kauen": lambda: _sandwichleute("kauen")}
    return neu[aktion](**kw) if aktion in neu else _ALT(aktion)


strasse.__doc__ = _ALT.__doc__ + """

    baeckerei  Folge 4: Gus bruellt die Uhr der Baeckerei an, Marke "springt"
    sandwich   alle halten ein Sandwich und starren in die Kamera
    kauen      dieselben Leute kauen im Takt
    laptop     Monday sucht, alle verstecken sich, Gus isst. Marke "guckt" """


# ----------------------------------------------------------- Folge 5
def _kinderherde():
    """Eine Mutter ruft Sam, bei "ruft" rennt der ganze Spielplatz mit ihr
    heim. Der Postbote gibt Gus hinten ein Paeckchen."""
    from besprechung import kind
    tag(seed=11)
    hausreihe(seed=4)
    m = F.figur(name="mom", pos=(-0.4, 2.6, 0), ausdruck="froh", **leute.MAMA)
    herde = [kind(i, pos=(0, 0, 0), ausdruck="froh") for i in range(12)]
    post = leute.postbote(pos=(-3.0, 6.0, 0), drehung=0.9)
    gus = G.bauen(pos=(-1.4, 6.2, 0), tun="lurking", drehung=-0.9)
    paket = F.klotz("paket", (-2.2, 5.9, 2.1), (0.34, 0.30, 0.28), (0.80, 0.60, 0.36, 1), bevel=0.03)
    RUFT = 0.9

    def posieren(t):
        a = max(0.0, t - RUFT)
        lauf = 2.2 * a
        m.zuruecksetzen()
        if a > 0.25:
            m.wurzel.rotation_euler.z = -1.35
            m.wurzel.location.x -= lauf - 0.55
            B.gehen(m, t, 1.8)
        else:
            B.leben(m, t, 0.3)
            for i in (0, 1):
                B.arm(m, i, (0.6, -0.6, 0.2), (-0.65, -0.35, 0.7))
            B.bruellen(m, t, 0.7)
        for i, k in enumerate(herde):
            k.zuruecksetzen()
            x = 3.2 + (i % 4) * 1.15 + 0.3 * (i // 4) - max(0.0, a - 0.05 * (i % 5)) * 3.6
            halt = m.wurzel.location.x + 1.5 + (i % 4) * 1.05 + 0.25 * (i // 4)
            k.wurzel.location = (max(x, halt), 1.5 + (i // 4) * 1.15, 0)
            k.wurzel.rotation_euler.z = -1.35 if a > 0 else 0.4 * (i % 3 - 1)
            if a > 0:
                B.gehen(k, t + i * 0.13, 2.6)
                for j in (0, 1):
                    B.arm(k, j, (0.6, -0.2, 0.9), w=0.9)
                B.huepfen(k, t + i * 0.1, 2.6, 0.15)
            else:
                B.leben(k, t, i)
        post.zuruecksetzen()
        B.leben(post, t, 0.8)
        gus.zuruecksetzen()
        B.leben(gus, t, 0.2)
        ueber = B.weich(t, 0.5, 0.8)
        paket.location.x = B.misch(-2.4, -2.0, ueber)
        B.arm(post, 1, (0.0, -1.0, -0.2), w=1 - ueber)
        for i in (0, 1):
            B.arm(gus, i, (0.0, -1.0, -0.2), w=ueber)
        B.arm(post, 0, (0.2, -1.0, -0.2), w=1 - ueber)
    return Szene(*KAMERA, posieren, 4.0, dict(ruft=RUFT))


def _veranda(aktion):
    """tasse  Gus wirft hinten seine Tasse ueber den Zaun, bei "landet" steht
              sie bei der Tante vor der Tuer und wackelt aus
       berg   die Tante oeffnet, Tassen bis zum Dach, bei "mehr" doppelt so viele"""
    import klasse, szenen
    tag(seed=12)
    F.klotz("hausfront", (0, 8.0, 3.2), (3.4, 0.3, 3.2), (0.72, 0.56, 0.90, 1), bevel=0.04)
    for i in range(9):
        F.klotz("latte", (0, 7.68, 0.5 + i * 0.70), (3.4, 0.03, 0.03), (0.62, 0.46, 0.80, 1), bevel=0)
    F.klotz("vordach", (0, 6.9, 6.5), (3.8, 1.5, 0.14), (0.88, 0.38, 0.34, 1), bevel=0.04, rot=(0.12, 0, 0))
    for sx in (-1, 1):
        F.klotz("verandapfosten", (sx * 3.2, 5.8, 3.1), (0.13, 0.13, 3.1), (1, 1, 1, 1), bevel=0.03)
    F.klotz("veranda", (0, 6.4, 0.12), (3.6, 1.4, 0.14), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (0, 7.62, 2.35), (1.12, 0.08, 2.3), (1, 1, 1, 1), bevel=0.04)
    F.klotz("tuerloch", (0, 7.56, 2.25), (0.96, 0.05, 2.1), (0.98, 0.72, 0.36, 1) if aktion == "berg" else (0.30, 0.62, 0.58, 1), bevel=0.02)
    if aktion != "berg":
        F.kugel("tuerknauf", (0.72, 7.42, 2.1), 0.09, R.MESSING)
    F.klotz("fussmatte", (0, 6.2, 0.29), (0.95, 0.45, 0.03), (0.50, 0.66, 0.36, 1), bevel=0.02)
    for x in (-2.2, 2.2):
        F.klotz("fensterchen", (x, 7.6, 3.4), (0.62, 0.05, 0.80), (0.55, 0.80, 0.98, 1), bevel=0.02)
        F.klotz("fensterkreuz", (x, 7.52, 3.4), (0.66, 0.03, 0.04), (1, 1, 1, 1), bevel=0)
    for i in range(16):
        x = -7.6 + i * 0.62
        if abs(x) > 3.7:
            F.klotz("zaun", (x if x < 0 else x + 1, 6.6, 1.0), (0.22, 0.05, 1.0), (1, 1, 1, 1), bevel=0.03)
    if aktion == "tasse":
        import szenen
        gus = G.bauen(pos=(-1.75, 3.0, 0), tun="lurking", drehung=2.3)
        tas = szenen.tasse(s=1.7)
        WURF, LANDET = 0.4, 1.0

        def posieren(t):
            gus.zuruecksetzen()
            B.leben(gus, t, 0.1)
            aus = B.weich(t, 0.05, WURF - 0.1)
            los = B.weich(t, WURF - 0.08, WURF + 0.03)
            B.arm(gus, 1, (0.4, 0.5, 0.8), w=aus * (1 - los))
            B.arm(gus, 1, (0.1, -0.9, 0.5), w=los * (1 - B.weich(t, 1.0, 1.4)))
            a = min(1.0, max(0.0, (t - WURF) / (LANDET - WURF)))
            weg_ = B.weich(t, 1.3, 1.5)
            if t > 1.3:
                B.weg(gus, (-1.75, 3.0), (-6.5, 1.0), min(1.0, (t - 1.3) / 1.4))
                B.gehen(gus, t, 2.2, stampfen=0.8)
            tas.location = (B.misch(-1.6, 0.0, a), B.misch(3.4, 6.0, a), B.misch(4.0, 0.33, a) + 4 * 1.3 * a * (1 - a))
            r = t - LANDET
            tas.rotation_euler = (0, a * math.tau if a < 1 else 0.35 * math.exp(-r * 3.5) * math.sin(r * 22), 0)
        return Szene((0.0, -5.4, 3.2), 36, (1.51, 0, 0), posieren, 3.0, dict(wurf=WURF, landet=LANDET))

    n = klasse.tassennetz()
    tante = F.figur(name="tante", pos=(0, 6.9, 0.2), ausdruck="schreck", **leute.TANTE)
    rnd = random.Random(400)
    tassen = []
    # Zwei Haufen links und rechts der Tuer, bis unters Dach, Schicht um Schicht
    for sx in (-1, 1):
        for lage in range(13):
            breite = 5 - lage // 4
            for i in range(breite):
                for j in range(2):
                    if rnd.random() < 0.08:
                        continue
                    x = sx * (1.15 + i * 0.44 + 0.2 * (lage % 2)) + rnd.uniform(-0.04, 0.04)
                    tassen.append((formen_kopie(n, (x, 5.6 + j * 0.62 + rnd.uniform(-0.05, 0.05), 0.27 + lage * 0.41),
                                                (0, 0, rnd.uniform(-0.6, 0.6)), 1.02), lage, rnd.random()))
    for i in range(40):
        x = rnd.uniform(-3.3, 3.3)
        tassen.append((formen_kopie(n, (x, rnd.uniform(2.2, 4.6), 0.0), (0, 0, rnd.uniform(-0.8, 0.8)), 1.1), i / 4, rnd.random()))
    MEHR = 0.8

    def posieren(t):
        tante.zuruecksetzen()
        B.leben(tante, t, 0.3)
        B.kopf_drehen(tante, 0.7 * B.welle(t, 0.7), 0.1)
        B.glotzen(tante, B.weich(t, MEHR, MEHR + 0.15))
        B.bruellen(tante, t, B.weich(t, MEHR, MEHR + 0.15))
        for i in (0, 1):
            B.arm(tante, i, (0.7, -0.4, 0.2), (-0.4, -0.3, 1.0), B.weich(t, MEHR, MEHR + 0.2))
        for o, lage, z in tassen:
            da = B.weich(t, MEHR + lage * 0.045 + z * 0.05, MEHR + lage * 0.045 + z * 0.05 + 0.10) if lage > 2 else 1.0
            o.scale = [max(0.001, da)] * 3
            o.hide_render = da <= 0.01
    return Szene((0.0, -5.6, 3.9), 34, (1.490, 0, 0), posieren, 3.5, dict(mehr=MEHR))


def formen_kopie(*a):
    import formen
    return formen.kopie(*a)


def _tassenauto():
    """Eine Tasse am Steuer. Sie faehrt vorbildlich."""
    import verkehr, szenen
    tag(seed=13)
    hausreihe(16.0, seed=2)
    a = verkehr.auto((0.96, 0.50, 0.62, 1), (0, 3.8, 0), drehung=0.22, offen=True)
    szenen.tasse((0, 0.10, 1.40), s=3.3, eltern=a)
    lenk = F.leer("lenkrad", (0, -0.90, 1.75), a, rot=(0.9, 0, 0))
    for i in range(10):
        w = i * math.tau / 10
        F.klotz("lenkrad", (0.36 * math.cos(w), 0.36 * math.sin(w), 0), (0.05, 0.13, 0.05), (0.16, 0.16, 0.18, 1), bevel=0.02, eltern=lenk, rot=(0, 0, w))
    streifen = [F.klotz("strassenstrich", (x, 0, 0.02), (0.10, 0.75, 0.01), (1, 1, 1, 1), bevel=0) for x in (-2.7, 2.7) for _ in range(5)]
    F.beweglich(streifen)

    def posieren(t):
        a.location.z = 0.06 * abs(B.welle(t, 2.6))
        a.rotation_euler.y = 0.025 * B.welle(t, 1.7)
        a.location.x = 0.25 * B.welle(t, 0.5)
        lenk.rotation_euler.z = 0.5 * B.welle(t, 0.5)
        verkehr.rollen(a, -t * 7)
        for i, o in enumerate(streifen):
            o.location.y = -4 + ((i % 5) * 3.0 + t * 7) % 15.0
    return Szene((0.0, -5.6, 4.2), 36, (1.45, 0, 0), posieren, 3.0)


def _gustasse():
    """Gus zeigt seine Tasse her. Darauf steht SAM. Er heisst Gus."""
    import szenen
    tag(seed=14)
    hausreihe(seed=1)
    gus = G.bauen(pos=(0, 2.6, 0), tun="lurking", drehung=0.0)
    tas = szenen.tasse(s=1.9)

    def posieren(t):
        gus.zuruecksetzen()
        B.leben(gus, t, 0.1)
        B.bruellen(gus, t, 0.35 + 0.65 * abs(B.welle(t, 0.9)))
        B.huepfen(gus, t, 2.2, 0.22)
        B.arm(gus, 1, (0.25, -0.9, -0.25), (0.0, -1.0, 0.25))
        B.arm(gus, 0, (0.1, -0.6, -0.4), (-0.75, -0.75, 0.15 + 0.15 * B.welle(t, 3.0)))      # zeigt auf die Schrift
        bpy.context.view_layer.update()
        h = gus.ellenbogen[1].matrix_world @ B.Vector((0, 0, -1.0))
        tas.location = (h.x + 0.05, h.y - 0.28, h.z - 0.35)
        tas.rotation_euler = (0, 0.06 * B.welle(t, 3.0), 0)
    return Szene((0.0, -4.4, 3.4), 36, (1.50, 0, 0), posieren, 3.0)


_ALT5 = strasse


def strasse(aktion="stopp", **kw):
    neu = {"herde": _kinderherde, "tasse": lambda: _veranda("tasse"), "berg": lambda: _veranda("berg"),
           "tassenauto": _tassenauto, "gustasse": _gustasse}
    return neu[aktion](**kw) if aktion in neu else _ALT5(aktion, **kw)


strasse.__doc__ = _ALT5.__doc__ + """

    herde       Folge 5: der ganze Spielplatz rennt mit heim, Marke "ruft"
    tasse       eine Tasse vor der Tuer, Marken "wurf", "landet"
    berg        Tassen bis zum Dach, Marke "mehr"
    tassenauto  eine Tasse am Steuer
    gustasse    Gus mit seiner SAM Tasse"""


def lawine():
    """Vier Millionen Tassen rollen in die Stadt, bei "kommt"."""
    import klasse
    rnd = tag(seed=15)
    for i in range(6):
        x = (i - 2.5) * 4.4
        R.haus(x + (1.4 if x > 0 else -1.4), 9.0 + (i % 2) * 0.8, b=1.9, h=rnd.uniform(4.6, 6.2), tiefe=1.7, reihen=2 + i % 2, seed=80 + i,
               wand=HAUSFARBEN[i], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    n = klasse.tassennetz()
    m = leute.buergermeister(pos=(0, 0.4, 0), ausdruck="schreck")
    KOMMT = 0.7
    ts = []
    for i in range(420):
        reihe = i / 420
        ts.append((formen_kopie(n, (0, 0, 0), (0, 0, 0), rnd.uniform(1.6, 2.3)), rnd.uniform(-1, 1), reihe, rnd.uniform(0, 1), rnd.uniform(-1, 1)))

    def posieren(t):
        a = t - KOMMT
        m.zuruecksetzen()
        B.leben(m, t, 0.2)
        dreh = B.weich(a, 0.1, 0.3) - B.weich(a, 0.8, 0.95)
        B.kopf_drehen(m, 1.2 * dreh)
        rennt = max(0.0, a - 1.0)
        B.glotzen(m, B.weich(a, 0.25, 0.4))
        if rennt > 0:
            m.wurzel.location.y -= rennt * 3.2
            m.wurzel.location.x += rennt * 2.6
            m.wurzel.rotation_euler.z += 0.6
            B.gehen(m, t, 3.0)
            B.bruellen(m, t, 1)
            for i in (0, 1):
                B.arm(m, i, (0.6, -0.1, 1.0))
        for o, x, r, h, d in ts:
            # Front kommt nach vorn, hinten tuermt es sich
            s = a * 9.5 - r * 13
            y = 16.0 - max(0.0, s)
            o.hide_render = s <= 0
            tief = max(0.0, s)
            hoch = 0.2 + h * min(4.2, 0.62 * (a * 6.5) * (1 - max(0, (12 - y)) / 22))
            o.location = (x * (2.2 + 0.32 * max(0.0, 14 - y)), max(y, -7.0), hoch + 0.35 * abs(B.welle(t, 1.6, h * 9)))
            o.rotation_euler = (d * 6 * t, tief * 0.9 * d, d * 3)
    return Szene((0.0, -10.5, 5.2), 32, (1.460, 0, 0), posieren, 3.5, dict(kommt=KOMMT))


_STADTTAG = stadttag


def stadttag(aktion="glocke"):
    return lawine() if aktion == "lawine" else _STADTTAG(aktion)


stadttag.__doc__ = _STADTTAG.__doc__ + """
    lawine  Folge 5: vier Millionen Tassen, Marke "kommt" """
