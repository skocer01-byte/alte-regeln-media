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
