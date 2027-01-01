"""Die Kueche der Familie, ein Raum mit zwei Blickfeldern.

Rechts der Esstisch (Kamera TISCH), links die Haustuer (Kamera TUER). Beides
ist derselbe Raum, eine Kamerafahrt von einem zum anderen geht also.

Fuer spaetere Folgen: raum() baut nur den Raum und gibt die beweglichen
Teile zurueck, tafelrunde() setzt die Familie an den Tisch.
"""
import math, random
import bpy
import figur as F, raum as R, leben as L, bewegung as B, gus as G, kevin as K, gans
import leute
from leute import SCHWESTER, ERZAEHLER, MAMA, PAPA
from szenen import Szene, _leer, RAUMLICHT, birnenkiste

TISCH = ((0.0, -8.4, 4.3), 36, (1.450, 0, 0))
TUER = ((-6.3, -8.0, 3.6), 36, (1.490, 0, 0))
WAND = 9.0
TX = -7.1            # Mitte der Tuer
FX = 0.0             # Mitte des Fensters
HOLZTISCH = (0.86, 0.52, 0.30, 1)


def raum():
    """Leere Kueche mit Tisch. Gibt die Tuerangel zurueck, Drehung um z
    oeffnet: 0 ist zu, -1.9 ist weit in den Raum aufgetreten."""
    _leer(RAUMLICHT)
    rnd = random.Random(121)
    farbe = (0.99, 0.80, 0.42, 1)
    R.wand_mit_loechern(12, 7.4, WAND, farbe, [(TX, 0, 4.9, 1.25), (FX, 4.15, 6.35, 1.55)])
    for sx in (-1, 1):
        F.klotz("wand", (sx * 12, 3.6, 3.7), (0.25, 5.4, 3.7), farbe, bevel=0)
    F.klotz("decke", (0, 3.6, 7.6), (12, 6.3, 0.2), R.mix_hell(farbe), bevel=0)
    F.klotz("sockel", (2.9, 8.68, 0.22), (8.7, 0.09, 0.22), R.HOLZ, bevel=0.03)
    F.klotz("sockel", (-10.2, 8.68, 0.22), (1.8, 0.09, 0.22), R.HOLZ, bevel=0.03)
    L.fliesenboden(12, 9, a=(0.96, 0.92, 0.82, 1), b=(0.36, 0.72, 0.66, 1), seed=12, kachel=1.2, vorn=-5.5)
    # Draussen: heller Abendhimmel und ein Nachbarhaus
    F.klotz("himmel", (0, 24, 8), (34, 0.2, 14), R.NACHT, bevel=0)
    F.klotz("gehweg", (0, 14, -0.12), (30, 5, 0.1), (0.50, 0.46, 0.66, 1), bevel=0)
    R.haus(TX - 0.6, 17.5, b=2.4, h=5.6, tiefe=1.6, reihen=3, seed=4, wand=(0.42, 0.78, 0.70, 1))
    # Fensterrahmen mit Bank, offen
    for dx, dz, sb, sh in ((0, 1.18, 1.67, 0.10), (0, -1.18, 1.67, 0.10), (1.62, 0, 0.10, 1.2), (-1.62, 0, 0.10, 1.2)):
        F.klotz("rahmen", (FX + dx, 8.72, 5.25 + dz), (sb, 0.10, sh), R.HOLZ_HELL, bevel=0.03)
    F.klotz("fensterbank", (FX, 8.60, 4.05), (1.85, 0.42, 0.07), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("vorhang", (FX + sx * 2.05, 8.55, 5.3), (0.40, 0.10, 1.45), (0.92, 0.36, 0.40, 1), bevel=0.07)
    # Kuechenzeile rechts, Bilder und Haken links
    F.klotz("schrank", (6.2, 8.1, 0.75), (2.8, 0.6, 0.75), (0.50, 0.60, 0.58, 1), bevel=0.05)
    F.klotz("platte", (6.2, 8.05, 1.56), (2.9, 0.7, 0.07), R.HOLZ_HELL, bevel=0.03)
    R.bild(x=-3.3, z=4.7, tiefe=WAND, b=0.55, h=0.7, motiv=(0.30, 0.62, 0.80, 1))
    R.bild(x=-4.6, z=5.1, tiefe=WAND, b=0.40, h=0.40, motiv=(0.92, 0.50, 0.40, 1))
    # Tuer
    for dx in (-1.33, 1.33):
        F.klotz("tuerrahmen", (TX + dx, 8.74, 2.5), (0.12, 0.14, 2.5), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (TX, 8.74, 5.0), (1.45, 0.14, 0.12), R.HOLZ_HELL, bevel=0.03)
    angel = F.leer("tuerangel", (TX - 1.2, 8.62, 0))
    F.klotz("tuerblatt", (1.2, 0, 2.42), (1.18, 0.08, 2.40), (0.90, 0.32, 0.30, 1), bevel=0.04, eltern=angel)
    for z in (1.35, 3.45):
        F.klotz("tuerfeld", (1.2, -0.09, z), (0.78, 0.03, 0.78), (0.98, 0.44, 0.38, 1), bevel=0.04, eltern=angel)
    F.klotz("klinke", (2.12, -0.16, 2.35), (0.15, 0.06, 0.05), R.MESSING, bevel=0.02, eltern=angel)
    F.klotz("fussmatte", (TX, 7.2, 0.03), (1.15, 0.65, 0.03), (0.62, 0.42, 0.26, 1), bevel=0.02)
    for x in (-6.4, -1.9, 1.9):
        R.deckenlampe(x=x, y=4.6, z=6.3, an=True, kabel=1.1)
    # Tisch
    F.klotz("tisch", (0, 3.2, 1.72), (3.45, 0.95, 0.08), HOLZTISCH, bevel=0.05)
    F.klotz("laeufer", (0, 3.2, 1.81), (3.44, 0.36, 0.012), (0.95, 0.38, 0.40, 1), bevel=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("tischbein", (sx * 3.2, 3.2 + sy * 0.72, 0.82), (0.10, 0.10, 0.82), R.HOLZ, bevel=0.03)
    return angel


# Plaetze hinter dem Tisch
PLATZ = dict(papa=-2.65, schwester=-1.20, thron=0.25, mom=1.85)
TELLER_Y = 2.85
OBEN = 1.83


def tafelrunde(auf_thron=None, extra="foto", erzaehler=True):
    """Familie am Tisch. Der Thron in der Mitte ist der beste Stuhl des
    Hauses und fuer den Teller, Papa sitzt auf dem Eimer. Gibt ein
    Verzeichnis zurueck: die Figuren und den Halter des Extratellers."""
    d = {}
    d["papa"] = F.figur(name="papa", pos=(PLATZ["papa"], 4.75, 0), ausdruck="neutral", **PAPA)
    d["schwester"] = F.figur(name="schwester", pos=(PLATZ["schwester"], 4.55, 0), ausdruck="platt", **SCHWESTER)
    d["mom"] = F.figur(name="mom", pos=(PLATZ["mom"], 4.75, 0), ausdruck="neutral", **MAMA)
    if erzaehler:
        # Von hinten, vorn rechts am Tisch. Sein Gesicht sieht man nie.
        d["erzaehler"] = F.figur(name="erzaehler", pos=(3.05, 1.35, 0), drehung=math.pi - 0.35, **ERZAEHLER)
        F.klotz("hocker", (3.05, 1.30, 0.86), (0.42, 0.42, 0.07), R.HOLZ, bevel=0.03)
        for sx in (-1, 1):
            for sy in (-1, 1):
                F.klotz("hockerbein", (3.05 + sx * 0.32, 1.30 + sy * 0.32, 0.40), (0.05, 0.05, 0.40), R.HOLZ, bevel=0.01)
    if auf_thron == "kevin":
        d["kevin"] = K.bauen((PLATZ["thron"], 4.80, 0))
    # Papas Eimer, umgedreht
    F.klotz("eimer", (PLATZ["papa"], 4.90, 0.40), (0.42, 0.42, 0.40), (0.42, 0.62, 0.86, 1), bevel=0.10)
    for n in ("schwester", "mom"):
        x = PLATZ[n]
        F.klotz("stuhl", (x, 4.95, 0.75), (0.48, 0.42, 0.07), R.HOLZ, bevel=0.03)
        F.klotz("lehne", (x, 5.40, 1.75), (0.48, 0.06, 0.95), R.HOLZ, bevel=0.04)
    # Thron: Gold, roter Samt, viel zu hoch
    x, gold, samt = PLATZ["thron"], (0.98, 0.76, 0.22, 1), (0.82, 0.12, 0.22, 1)
    F.klotz("thronsitz", (x, 5.0, 0.72), (0.62, 0.50, 0.12), samt, bevel=0.07)
    F.klotz("thronfuss", (x, 5.0, 0.30), (0.66, 0.54, 0.30), gold, bevel=0.05)
    F.klotz("thronlehne", (x, 5.62, 2.25), (0.66, 0.10, 1.55), gold, bevel=0.06)
    F.klotz("thronpolster", (x, 5.50, 2.25), (0.50, 0.06, 1.32), samt, bevel=0.06)
    for i in range(3):
        F.klotz("krone", (x + (i - 1) * 0.46, 5.62, 3.96 + (0.16 if i == 1 else 0)), (0.13, 0.10, 0.24), gold, bevel=0.05)
        F.kugel("kronenstein", (x + (i - 1) * 0.46, 5.62, 4.32 + (0.16 if i == 1 else 0)), 0.11,
                ((0.30, 0.62, 0.95, 1), (0.92, 0.20, 0.30, 1), (0.36, 0.82, 0.46, 1))[i])
    for n in ("papa", "schwester", "mom"):
        R.teller(PLATZ[n], TELLER_Y, OBEN, voll=True)
    R.teller(2.75, 2.55, OBEN, voll=True)
    h = d["extra"] = F.leer("extrateller", (PLATZ["thron"], TELLER_Y - 0.10, OBEN))
    for o in R.teller(0, 0, 0, eltern=h):
        o.scale = (1.25, 1.25, 0.12)
    F.klotz("untersetzer", (0, 0, 0.0), (0.52, 0.46, 0.012), gold, bevel=0, eltern=h)
    if extra:
        d["essen"] = R.lasagne((0, 0, 0.09), h, foto=extra == "foto", s=0.95)
    return d


def _sitzen(d, t):
    for n, ph in (("papa", 2.0), ("schwester", 0.8), ("mom", 2.9), ("erzaehler", 1.4), ("kevin", 0.4)):
        f = d.get(n)
        if not f:
            continue
        f.zuruecksetzen()
        B.sitzen(f, {"papa": 0.80, "schwester": 1.10, "kevin": 0.86, "erzaehler": 0.94}.get(n, 0.84))
        B.leben(f, t, ph)
        for i in (0, 1):
            B.arm(f, i, (0.15, -0.65, -0.75), (-0.15, -1.0, 0.05))


def staub(ort, n=9, seed=0):
    """Aufwirbelnder Staub. Gibt setzen(r) zurueck, r ist die Zeit seit dem
    Knall, vorher ist er unsichtbar."""
    rnd = random.Random(700 + seed)
    t = [(F.kugel("puff", ort, 1.0, (0.93, 0.90, 0.84, 1)), rnd.uniform(0, math.tau), rnd.uniform(0.7, 1.7),
          rnd.uniform(0.24, 0.46), rnd.uniform(0.2, 1.5)) for _ in range(n)]
    F.beweglich([o for o, *_ in t])

    def setzen(r):
        for o, a, weit, gr, h in t:
            o.hide_render = not 0 < r < 1.5
            if o.hide_render:
                continue
            w = 1 - math.exp(-r * 4)
            o.location = (ort[0] + math.cos(a) * weit * w * 1.4, ort[1] - 0.3 - abs(math.sin(a)) * weit * w,
                          ort[2] + h * w + 0.3 * r)
            o.scale = (gr * (0.4 + w) * (1 - B.weich(r, 0.5, 1.5)),) * 3
    return setzen


# ------------------------------------------------------------------ Szenen
def kueche(aktion="tisch"):
    """Folge 2.

    tisch       alle starren in die Kamera, der Extrateller steht vor dem
                Thron, Papa sitzt auf dem Eimer. Ab "salz" greift Gus
                draussen durchs Fenster und klaut den Salzstreuer.
    kevin       Kevin sitzt auf dem Thron und isst den Extrateller. "biss"
                erster Bissen, "salz" er setzt ab und redet, "schock" alle ausser Kevin erstarren
    laminiert   der Extrateller wird bei "kippen" schraeg gestellt, das Essen
                ist ein Blatt Papier
    pruefen     die Gans beugt sich bei "beugen" ueber den Teller und nickt
                bei "nicken"
    tuer        "tritt" Tuer fliegt auf, Staub, "gans" sie steht da
    gans        sie steht im Zimmer. "schluessel" frisst sie Mama den
                Autoschluessel aus der Hand und schaut dabei in die Kamera
    sofa        halb gefressenes Sofa, Gans mit Steuererklaerung
    abschied    sie geht zur Tuer, Papa winkt bei "winken", bei "stopp"
                bleibt sie stehen und dreht den Kopf

    Folge 3:
    besuch      die Gans isst mit, alle laecheln verkrampft
    haustuer    Papa haelt der Gans die Tuer auf. Bei "klaps" schlaegt sie
                sich mit dem Fluegel aufs Knie
    neuntage    dasselbe Bild neun Tage spaeter, Papa hat einen Bart
    pizza       dazu der Pizzabote, der nicht mehr wegkommt und nickt
    lockruf     der Erzaehler rennt bei "vorbei" durch die Tuer hinaus, Papa
                dreht sich um, bei "folgt" rennt er hinterher"""
    return {"tisch": _tisch, "kevin": _kevin, "laminiert": _laminiert, "pruefen": _pruefen,
            "tuer": _tuer, "gans": _gans, "sofa": _sofa, "abschied": _abschied, "besuch": _besuch,
            "haustuer": _haustuer, "neuntage": lambda: _haustuer(True), "pizza": lambda: _haustuer(True, True),
            "lockruf": _lockruf}[aktion]()


def _tisch():
    raum()
    d = tafelrunde()
    streuer = R.salzstreuer((1.20, 8.45, 4.12), s=1.35)
    gus = G.bauen(pos=(2.6, 10.3, 1.55), tun="lurking", drehung=0.25)
    SALZ = 2.0

    def posieren(t):
        _sitzen(d, t)
        # Nur der Blick wandert: erst alle nach vorn, dann alle zum Teller
        zum = B.weich(t, 1.0, 1.15)
        for n in ("papa", "schwester", "mom"):
            seite = -1 if PLATZ[n] > PLATZ["thron"] else 1
            B.kopf_drehen(d[n], 0.55 * seite * zum, -0.10 * zum)
        a = t - SALZ
        gus.zuruecksetzen()
        # Kommt von rechts ins Fenster, greift zu, taucht ab
        rein = B.weich(a, 0.0, 0.5)
        ab = B.weich(a, 1.5, 1.8)
        gus.wurzel.location = (B.misch(3.4, 0.85, rein), 10.2, 2.0 - 3.0 * ab)
        B.leben(gus, t, 0.3)
        greift = B.weich(a, 0.6, 0.9)
        B.arm(gus, 0, (0.1, -1.0, -0.15), w=greift)
        weg = B.weich(a, 1.0, 1.35)
        streuer.location = (1.20 - 0.45 * weg, 8.45 + 1.0 * weg, 4.12 + 0.35 * weg - 3.0 * ab)
        streuer.rotation_euler.y = 0.4 * weg
        B.kopf_drehen(gus, 0.5 * (B.weich(a, 0.45, 0.6) - 2 * B.weich(a, 0.75, 0.9)) * (1 - weg))

    return Szene(*TISCH, posieren, 4.0, dict(salz=SALZ, teller=1.0))


def _kevin():
    raum()
    d = tafelrunde(auf_thron="kevin", extra="foto")
    k = d["kevin"]
    BISS, SALZ, SCHOCK = 1.0, 2.3, 3.6
    im_mund = R.lasagne((0.0, -0.84, -0.50), k.kopf, foto=True, s=1.05)
    im_mund.rotation_euler = (0.15, 0, 0)
    # Mama rueckt ab, sonst ragt ihr Glotzauge in Kevins Gesicht
    d["mom"].wurzel.location.x += 0.40
    d["mom"].grundstellung()
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("stuhl", "lehne") and abs(o.location.x - PLATZ["mom"]) < 0.01:
            o.location.x += 0.40

    def posieren(t):
        _sitzen(d, t)
        s = B.weich(t, SCHOCK, SCHOCK + 0.1)
        for o in d["essen"].children:
            o.hide_render = t >= BISS
        for o in im_mund.children:
            o.hide_render = t < BISS
        # Beide Haende zum Mund, dann kaut er auf dem Foto herum
        hebt = B.weich(t, BISS - 0.5, BISS)
        ab = B.weich(t, SALZ - 0.2, SALZ)
        for i in (0, 1):
            B.arm(k, i, (0.40, -0.75, -0.35), (-0.55, -0.60, 0.75 - 0.55 * ab), hebt)
        kaut = B.welle(t, 1.6) if t > BISS else 0
        im_mund.rotation_euler.y = 0.12 * kaut
        im_mund.location = (0, -0.84 - 0.22 * ab, -0.50 + 0.03 * kaut - 0.42 * ab)
        k.kopf.rotation_euler.y += 0.07 * kaut
        B.schielen(k, B.weich(t, BISS + 0.8, BISS + 1.0) * (1 - s))
        B.kopf_drehen(d["schwester"], 0.6 * (1 - s))
        B.kopf_drehen(d["papa"], 0.55 * (1 - s))
        B.kopf_drehen(d["mom"], -0.55 * (1 - s))
        for n, ph in (("schwester", 0.0), ("papa", 1.0), ("mom", 2.0)):
            B.glotzen(d[n], B.weich(t, BISS + 0.2, BISS + 0.35))
            B.bruellen(d[n], t + ph, s)
            for i in (0, 1):
                B.arm(d[n], i, (0.75, -0.1, 0.5 + 0.3 * B.welle(t, 3.0, i + ph)), (0.1, -0.2, 1.0), s)

    return Szene(*TISCH, posieren, 5.0, dict(biss=BISS, salz=SALZ, schock=SCHOCK))


def _laminiert():
    raum()
    d = tafelrunde()
    KIPP = 1.2
    e = d["extra"]
    ort = e.location.copy()

    def posieren(t):
        _sitzen(d, t)
        w = B.weich(t, KIPP, KIPP + 0.35)
        auf = B.weich(t, KIPP + 1.3, KIPP + 1.6)
        # Teller hebt sich, kippt zur Kamera, dann klappt das Blatt weg wie Papier
        e.location = (ort.x, ort.y - 0.35 * w, ort.z + 0.75 * w)
        e.rotation_euler = (1.05 * w, 0, 0.10 * B.welle(t, 0.6) * w)
        blatt = d["essen"]
        blatt.rotation_euler = (0.9 * auf, 0.16 * B.welle(t, 2.2) * auf, 0)
        blatt.location.z = 0.09 + 0.16 * auf
        B.kopf_drehen(d["mom"], -0.55 * w, -0.05)
        # Mama haelt den Finger vor den Mund
        B.arm(d["mom"], 0, (0.25, -0.8, -0.2), (-0.65, -0.35, 0.80), B.weich(t, KIPP + 0.5, KIPP + 0.8))

    return Szene(*TISCH, posieren, 4.0, dict(kippen=KIPP, blatt=KIPP + 1.3))


def _pruefen():
    raum()
    d = tafelrunde(erzaehler=False)
    g = gans.Gans((-0.95, 1.55, 0), drehung=2.25, gross=1.45)
    BEUGE, NICK = 0.9, 2.6

    def posieren(t):
        _sitzen(d, t)
        g.zuruecksetzen()
        g.leben(t)
        w = B.weich(t, BEUGE, BEUGE + 0.5) * (1 - B.weich(t, NICK - 0.4, NICK - 0.1))
        g.hals.rotation_euler.x += 0.80 * w
        g.kopf.rotation_euler.x += 0.25 * w
        g.schauen(0.30 * B.welle(t, 0.9) * w)
        n = t - NICK
        if 0 < n < 1.0:
            g.kopf.rotation_euler.x += 0.42 * abs(math.sin(n * math.tau))
        # Alle halten die Luft an, danach sacken sie zusammen
        angst = B.weich(t, 0.3, 0.5) * (1 - B.weich(t, NICK + 0.9, NICK + 1.1))
        for i, name in enumerate(("papa", "schwester", "mom")):
            f = d[name]
            B.glotzen(f, angst)
            f.wurzel.location.x += 0.018 * angst * B.welle(t, 9.0, i)
            f.kopf.location.z += 0.07 * angst - 0.12 * B.weich(t, NICK + 0.9, NICK + 1.1)

    return Szene(*TISCH, posieren, 4.5, dict(beugen=BEUGE, nicken=NICK))


def _tuer():
    angel = raum()
    TRITT = 0.8
    puff = staub((TX, 8.0, 0.4), n=16, seed=1)
    g = gans.Gans((TX, 9.6, 0), gross=1.45)

    def posieren(t):
        r = t - TRITT
        auf = 0.0 if r < 0 else 1 - math.exp(-r * 16) * math.cos(r * 24)
        angel.rotation_euler.z = -1.95 * auf
        # Vorher wackelt sie schon einmal
        if -0.45 < r < -0.25:
            angel.rotation_euler.z = -0.05
        puff(r)
        g.zuruecksetzen()
        g.leben(t)
        # Sie steht noch mit erhobenem Fuss da und stellt ihn in Ruhe ab
        g.beine[1].rotation_euler.x = -1.35 * (1 - B.weich(r, 0.7, 1.2))
        geht = B.weich(r, 1.4, 2.6)
        g.wurzel.location.y = 9.6 - 2.6 * geht
        if 1.4 < r < 2.6:
            g.watscheln(t, 1.8)

    return Szene(*TUER, posieren, 5.0, dict(tritt=TRITT, gans=TRITT + 0.6))


def _gans():
    angel = raum()
    g = gans.Gans((TX + 0.55, 4.2, 0), gross=1.75)
    mom = F.figur(name="mom", pos=(-4.35, 4.6, 0), drehung=-0.75, ausdruck="schreck", **MAMA)
    KEY = 2.0
    bund = F.leer("schluessel", (0, 0, 0))
    F.kugel("ring", (0, 0, 0), 0.10, (0.92, 0.80, 0.34, 1), eltern=bund).scale.y = 0.35
    for i in range(2):
        F.klotz("schluesselbart", (0.06 - i * 0.12, 0, -0.24), (0.035, 0.02, 0.16), (0.80, 0.82, 0.86, 1),
                bevel=0.01, eltern=bund, rot=(0, 0.35 - i * 0.7, 0))
    F.klotz("anhaenger", (0, -0.02, -0.12), (0.08, 0.03, 0.09), (0.90, 0.22, 0.26, 1), bevel=0.02, eltern=bund)

    def posieren(t):
        angel.rotation_euler.z = -1.95
        g.zuruecksetzen()
        mom.zuruecksetzen()
        g.leben(t)
        B.leben(mom, t, 2.0)
        # Mom haelt zitternd die Schluessel hin
        halt = B.weich(t, 0.7, 1.1)
        B.arm(mom, 0, (0.30, -1.0, 0.02 + 0.05 * B.welle(t, 6)), w=halt)
        B.glotzen(mom, B.weich(t, KEY, KEY + 0.15))
        B.kopf_drehen(mom, -0.15)
        g.schauen(0.85 * B.weich(t, 0.3, 0.6) * (1 - B.weich(t, KEY - 0.1, KEY + 0.4)))
        # Hals schnellt vor, schnappt, geht zurueck. Dabei schaut sie zur Kamera.
        vor = B.weich(t, KEY - 0.25, KEY - 0.05) * (1 - B.weich(t, KEY + 0.1, KEY + 0.5))
        g.hals.rotation_euler.y += 0.62 * vor
        g.kopf.rotation_euler.y -= 0.40 * vor
        kaut = B.weich(t, KEY + 0.4, KEY + 0.6) * (1 - B.weich(t, KEY + 2.2, KEY + 2.4))
        g.schnabel(max(vor, kaut * abs(B.welle(t, 1.3))))
        schluck = t - KEY - 2.3
        if 0 < schluck < 0.6:
            g.hals.scale.z *= 1 + 0.12 * math.sin(schluck / 0.6 * math.pi)
        # Schluessel: in Moms Hand, dann im Schnabel, dann weg
        bpy.context.view_layer.update()
        if t < KEY:
            bund.location = mom.ellenbogen[0].matrix_world @ B.Vector((0, 0, -0.86))
        else:
            bund.location = g.kopf.matrix_world @ B.Vector((0.0, -0.62, 0.0))
        bund.rotation_euler.y = 0.25 * B.welle(t, 2.7)
        weg = t > KEY + 1.5
        for o in bund.children:
            o.hide_render = weg or t < 0.5

    return Szene((-5.75, -6.0, 3.5), 38, (1.495, 0, 0), posieren, 5.0, dict(schluessel=KEY, schluck=KEY + 2.3))


def _sofa():
    raum()
    blau = (0.32, 0.50, 0.92, 1)
    x0, y0 = -5.35, 6.4
    F.klotz("sofasitz", (x0, y0, 0.62), (1.30, 0.80, 0.42), blau, bevel=0.12)
    F.klotz("sofalehne", (x0, y0 + 0.75, 1.45), (1.30, 0.26, 0.95), blau, bevel=0.14)
    F.klotz("sofaarm", (x0 - 1.35, y0, 0.95), (0.24, 0.86, 0.72), blau, bevel=0.12)
    F.klotz("sofakissen", (x0 - 0.40, y0 + 0.30, 1.35), (0.42, 0.18, 0.40), (0.98, 0.72, 0.28, 1), bevel=0.12,
            rot=(0.2, 0.1, 0.1))
    # Bissrand: helle Fuellung, gezackt
    rnd = random.Random(7)
    for i in range(16):
        z = 0.30 + (i % 8) * 0.28
        y = y0 + (0.72 if z > 1.1 else rnd.uniform(-0.6, 0.6))
        F.kugel("fuellung", (x0 + 1.30 + rnd.uniform(-0.12, 0.10), y, z), rnd.uniform(0.17, 0.27), (0.99, 0.95, 0.80, 1))
    for i in range(9):
        F.kugel("fuellung", (x0 + 1.4 + rnd.uniform(0, 1.0), y0 + rnd.uniform(-1.4, 0.4), 0.08), rnd.uniform(0.07, 0.14),
                (0.99, 0.95, 0.80, 1))
    g = gans.Gans((-7.55, 4.4, 0), drehung=0.55, gross=1.75)
    # Schreibtisch: umgedrehte Kiste, Papierstapel, Taschenrechner
    F.klotz("kistentisch", (-6.35, 2.85, 0.48), (1.0, 0.55, 0.48), (0.84, 0.64, 0.34, 1), bevel=0.05)
    for i in range(14):
        F.klotz("formular", (-6.85 + rnd.uniform(-0.04, 0.04), 2.9 + rnd.uniform(-0.04, 0.04), 0.98 + i * 0.045),
                (0.30, 0.36, 0.018), (0.98, 0.98, 0.95, 1), bevel=0, rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    blatt = F.leer("steuerblatt", (-5.95, 2.75, 0.985))
    F.klotz("formular", (0, 0, 0), (0.36, 0.42, 0.012), (0.98, 0.98, 0.95, 1), bevel=0, eltern=blatt)
    for i in range(4):
        F.klotz("zeile", (0, 0.26 - i * 0.14, 0.014), (0.26, 0.018, 0.003), (0.45, 0.50, 0.62, 1), bevel=0, eltern=blatt)
    kreuz = [F.klotz("falsch", (0, 0, 0.03), (0.40, 0.055, 0.006), (0.92, 0.12, 0.14, 1), bevel=0, eltern=blatt,
                     rot=(0, 0, s * 0.8)) for s in (-1, 1)]
    stift = F.leer("stift", (0, -0.80, 0.02), g.kopf, rot=(0.5, 0.5, 0))
    F.klotz("stiftholz", (0, 0, -0.22), (0.035, 0.035, 0.30), (0.98, 0.78, 0.20, 1), bevel=0.01, eltern=stift)
    F.klotz("stiftspitze", (0, 0, -0.56), (0.02, 0.02, 0.05), (0.15, 0.13, 0.13, 1), bevel=0.01, eltern=stift)
    FALSCH = 2.2

    def posieren(t):
        g.zuruecksetzen()
        g.leben(t)
        # Schreibt eifrig, dann schaut sie auf, stolz
        w = 1 - B.weich(t, FALSCH - 0.4, FALSCH - 0.1)
        g.hals.rotation_euler.x += 0.55 * w
        g.kopf.rotation_euler.x += (0.10 + 0.10 * B.welle(t, 3.4)) * w
        g.kopf.rotation_euler.z += 0.14 * B.welle(t, 1.7) * w - 0.55 * (1 - w)
        steht = B.weich(t, FALSCH, FALSCH + 0.2)
        # Das Blatt klappt zur Kamera hoch, dicke rote Kreuze
        blatt.location = (-5.95, 2.75 - 0.3 * steht, 0.985 + 0.62 * steht)
        blatt.rotation_euler = (1.35 * steht, 0, 0)
        for i, o in enumerate(kreuz):
            o.hide_render = t < FALSCH + 0.35 + 0.18 * i

    return Szene((-5.9, -6.0, 3.5), 38, (1.465, 0, 0), posieren, 4.0, dict(falsch=FALSCH))


def _abschied():
    angel = raum()
    g = gans.Gans((-5.6, 3.4, 0), gross=1.45)
    papa = F.figur(name="papa", pos=(-4.55, 5.0, 0), drehung=-0.45, ausdruck="froh", **PAPA)
    WINK, STOPP = 1.6, 2.4

    def posieren(t):
        angel.rotation_euler.z = -1.95
        g.zuruecksetzen()
        papa.zuruecksetzen()
        g.leben(t)
        a = min(t, STOPP) / STOPP
        g.wurzel.location = (B.misch(-5.6, TX + 0.1, a), B.misch(3.4, 7.3, a), 0)
        g.wurzel.rotation_euler.z = math.pi + 0.36
        if t < STOPP:
            g.watscheln(t, 1.8)
        # Einfrieren, dann dreht sich nur der Kopf, sehr langsam
        g.schauen(-2.30 * B.weich(t, STOPP + 0.5, STOPP + 1.7))
        B.leben(papa, t, 2.0)
        w = B.weich(t, WINK - 0.3, WINK)
        starr = min(t, STOPP + 0.1)
        B.arm(papa, 1, (0.8, -0.2, 0.35), (0.25 + 0.55 * B.welle(starr, 2.4), -0.1, 1.0), w)
        B.huepfen(papa, starr, 1.8, 0.16, w * (t < STOPP + 0.1))
        B.glotzen(papa, B.weich(t, STOPP + 0.7, STOPP + 0.85))

    return Szene(*TUER, posieren, 5.0, dict(winken=WINK, stopp=STOPP, blick=STOPP + 0.5))


# ------------------------------------------------------------------ Folge 3
def _besuch():
    raum()
    d = tafelrunde(extra="echt")
    x = PLATZ["thron"]
    g = gans.Gans((x, 4.75, 0.86), gross=1.30)

    def posieren(t):
        _sitzen(d, t)
        g.zuruecksetzen()
        g.leben(t)
        for b in g.beine:
            b.rotation_euler.x = -1.4
        g.wurzel.location.z = 0.42
        # Pickt vornehm, schaut hoch, nickt
        p = max(0.0, B.welle(t, 0.45)) ** 3
        g.hals.rotation_euler.x += 0.62 * p
        g.kopf.rotation_euler.x += 0.35 * p
        for n in ("papa", "schwester", "mom"):
            seite = -1 if PLATZ[n] > x else 1
            B.kopf_drehen(d[n], 0.5 * seite * (B.welle(t, 0.3, PLATZ[n]) > 0.2))

    return Szene(*TISCH, posieren, 4.0)


def _haustuer(neun=False, pizza=False):
    angel = raum()
    g = gans.Gans((TX + 0.05, 7.1, 0), drehung=0.95, gross=1.55)
    papa = F.figur(name="papa", pos=(-4.45, 6.3, 0), drehung=-0.80, ausdruck="froh", **PAPA)
    if neun:
        leute.bart(papa, 0.9, (0.13, 0.12, 0.13, 1))
        # Spinnweben zwischen Tuer und Rahmen, Post auf dem Boden
        for i in range(5):
            F.klotz("spinnweb", (TX + 0.95 - i * 0.07, 8.45, 4.72 - i * 0.16), (0.34 - i * 0.05, 0.006, 0.010), (1, 1, 1, 1),
                    bevel=0, rot=(0, 0.75, 0))
        for i in range(9):
            F.klotz("brief", (TX - 0.5 + (i * 0.37) % 1.4, 5.7 - (i * 0.53) % 1.1, 0.05 + i * 0.006), (0.24, 0.15, 0.012),
                    (0.98, 0.95, 0.86, 1), bevel=0, rot=(0, 0, i * 1.3))
    bote = karton = None
    if pizza:
        bote = leute.pizzabote(pos=(-3.35, 7.7, 0), drehung=-0.55, ausdruck="platt")
        leute.bart(bote, 0.45, (0.12, 0.10, 0.10, 1))
        karton = F.klotz("pizzakarton", (0, -1.0, 2.05), (0.52, 0.50, 0.07), (0.96, 0.90, 0.78, 1), bevel=0.02, eltern=bote.wurzel)
        F.klotz("pizzakarton", (0, -1.0, 2.125), (0.24, 0.24, 0.006), (0.86, 0.22, 0.18, 1), bevel=0, eltern=bote.wurzel)
    KLAPS = 1.6

    def posieren(t):
        angel.rotation_euler.z = -1.95
        g.zuruecksetzen()
        g.leben(t)
        papa.zuruecksetzen()
        B.leben(papa, t, 2.0)
        if not neun:
            B.arm(papa, 0, (0.8, -0.3, 0.3), (0.25 + 0.5 * B.welle(t, 2.2), -0.1, 1.0), 1 - B.weich(t, 1.0, 1.3))
            w = B.weich(t, KLAPS - 0.5, KLAPS - 0.15) - B.weich(t, KLAPS - 0.08, KLAPS)
            unten = B.weich(t, KLAPS - 0.08, KLAPS)
            # Fluegel hoch, dann aufs Knie. Der ganze Koerper federt nach.
            g.fluegel[0].rotation_euler.y += 1.9 * w + 0.35 * unten
            g.fluegel[0].rotation_euler.x += 0.9 * unten
            nach = math.exp(-max(0, t - KLAPS) * 6) * math.sin(max(0, t - KLAPS) * 30) if t > KLAPS else 0
            g.wurzel.scale.z *= 1 + 0.06 * nach
            g.hals.rotation_euler.x += 0.18 * unten
            B.glotzen(papa, B.weich(t, KLAPS + 0.35, KLAPS + 0.5))
        else:
            # Reden abwechselnd, muede, aber hoeflich
            dran = B.welle(t, 0.45) > 0
            B.reden(papa, t, 1.0 if dran else 0.0)
            B.arm(papa, 0, (0.4, -0.7, -0.5), (0.4, -0.8, 0.3 + 0.2 * B.welle(t, 1.2)))
            g.schnabel(0 if dran else 0.7 * abs(B.welle(t, 1.4)))
            for o in papa.augen:
                o.scale.z *= 0.72
        g.schauen(-0.10)
        if bote:
            bote.zuruecksetzen()
            B.leben(bote, t, 1.1)
            for i in (0, 1):
                B.arm(bote, i, (0.10, -0.75, -0.65), (-0.05, -1.0, 0.0))
            bote.kopf.rotation_euler.x += 0.16 * max(0.0, B.welle(t, 0.9))

    return Szene((-5.3 if pizza else -6.0, -5.8 if pizza else -5.2, 3.5), 36, (1.490, 0, 0), posieren, 4.0, {} if neun else dict(klaps=KLAPS))


def _lockruf():
    angel = raum()
    g = gans.Gans((TX - 0.55, 7.3, 0), drehung=0.95, gross=1.55)
    papa = F.figur(name="papa", pos=(-4.45, 6.3, 0), drehung=-0.80, ausdruck="froh", **PAPA)
    leute.bart(papa, 0.9, (0.13, 0.12, 0.13, 1))
    e = F.figur(name="erzaehler", pos=(-3.0, 1.0, 0), **ERZAEHLER)
    VORBEI, FOLGT = 0.4, 2.6
    puff = staub((-4.45, 6.3, 0.3), n=9, seed=5)

    def posieren(t):
        angel.rotation_euler.z = -1.95
        g.zuruecksetzen()
        g.leben(t)
        papa.zuruecksetzen()
        e.zuruecksetzen()
        # Von vorn rechts, immer mit dem Ruecken zur Kamera, zur Tuer hinaus
        a = (t - VORBEI) / 1.3
        B.weg(e, (-3.9, -1.5), (TX + 0.55, 9.3), max(0.0, min(1.0, a)))
        B.gehen(e, t, 2.7, stampfen=0.6)
        if a > 1:
            e.wurzel.location.y = 9.3 + (a - 1) * 9
            e.wurzel.location.x = TX + 0.55 + (a - 1) * 5
        e.zeigen(0 <= a < 1.7)
        # Papa schaut ihm nach, will den Rest hoeren
        dreht = B.weich(t, VORBEI + 0.9, VORBEI + 1.2)
        papa.wurzel.rotation_euler.z += -1.15 * dreht
        B.kopf_drehen(papa, 0.95 * dreht * (1 - B.weich(t, FOLGT - 0.3, FOLGT)))
        B.glotzen(papa, B.weich(t, VORBEI + 1.0, VORBEI + 1.15))
        f = (t - FOLGT) / 1.1
        if f > 0:
            B.weg(papa, (-4.45, 6.3), (TX + 0.55, 9.6), min(1.0, f))
            B.gehen(papa, t, 2.7, stampfen=0.8)
            papa.wurzel.location.y += max(0.0, f - 1) * 8
        else:
            B.leben(papa, t, 2.0)
        puff(t - FOLGT)
        # Die Gans bleibt einfach stehen und schaut in die Kamera
        g.schauen(-0.95 * B.weich(t, FOLGT + 0.8, FOLGT + 1.3))

    return Szene((-5.9, -5.8, 3.6), 36, (1.485, 0, 0), posieren, 4.8, dict(vorbei=VORBEI, frage=1.7, folgt=FOLGT))
