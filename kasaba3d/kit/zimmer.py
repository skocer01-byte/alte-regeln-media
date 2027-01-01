"""Folge 7: Raeume sind Angestellte. Der Flur mit der Tuer, das Zimmer mit
seinen lebenden Moebeln, die Wiese, auf der es einmal stand."""
import math, random
import bpy
import figur as F, raum as R, leben as L, bewegung as B, gus as G, kevin as K, leute
import szenen as S, formen, party
from kueche import staub

BLAU = (0.48, 0.74, 0.92, 1)
ORT = (0.0, 6.0, 0)


# ------------------------------------------------------------ Moebel als Figur
def moebelfigur(name, bauen, farbe, pos=(0, 0, 0), drehung=0.0, beine=True, ausdruck="neutral", gross=1.0, gesicht=1.0):
    """Figur, deren Koerper ein Moebel ist. Arme, Beine und Gesicht bleiben
    und lassen sich wie bei jeder Figur bewegen. bauen(wurzel, kopf) baut das
    Moebel und gibt die Teile zurueck."""
    f = F.figur(name=name, pos=pos, drehung=drehung, haut="hell", hemd=farbe, hose=farbe, ausdruck=ausdruck, gross=gross)
    raus = ("torso", "hals", "kopf", "haar_kappe", "haar_pony") + (() if beine else ("bein", "schuh"))
    weg = [o for o in f.teile if o.name.split(".")[0] in raus]
    f.teile[:] = [o for o in f.teile if o not in weg]
    # Der Kopf traegt das Gesicht, er verliert nur sein Netz
    for o in weg:
        if o is not f.kopf:
            bpy.data.objects.remove(o)
    f.kopf.data = bpy.data.meshes.new("leer")
    f.kopf.modifiers.clear()
    f.teile.extend(bauen(f.wurzel, f.kopf))
    f.kopf.scale = (gesicht,) * 3
    f.grundstellung()
    return f


def stuhlfigur(**kw):
    """Der Stuhl, der "Ma'am." sagt (Stimme chair)."""
    c, d = R.HOLZ_HELL, R.HOLZ

    def bau(w, k):
        t = [F.klotz("sitz", (0, -0.25, 1.50), (0.80, 0.75, 0.10), c, bevel=0.04, eltern=w),
             F.klotz("lehne", (0, 0.10, 0.05), (0.82, 0.10, 0.62), c, bevel=0.06, eltern=k),
             F.klotz("lehnenholm", (0, 0.10, -0.90), (0.62, 0.08, 0.10), d, bevel=0.03, eltern=k)]
        for sx in (-1, 1):
            t.append(F.klotz("holm", (sx * 0.72, 0.40, 2.2), (0.09, 0.09, 0.90), d, bevel=0.03, eltern=w))
            t.append(F.klotz("stuhlbein", (sx * 0.68, -0.85, 0.72), (0.09, 0.09, 0.72), d, bevel=0.03, eltern=w))
            t.append(F.klotz("stuhlbein", (sx * 0.68, 0.40, 0.72), (0.09, 0.09, 0.72), d, bevel=0.03, eltern=w))
        for o in k.children:
            if o.name.split(".")[0] in ("auge_w", "pupille", "braue", "mund"):
                o.location.y += 0.52
        return t
    return moebelfigur("chair", bau, d, beine=False, **kw)


def sesselfigur(name="sessel", **kw):
    """Gus' Sessel. Hat ihn ausgesperrt und bereut nichts."""
    c, h = (0.72, 0.24, 0.30, 1), (0.86, 0.34, 0.38, 1)

    def bau(w, k):
        t = [F.klotz("sesselkoerper", (0, 0.10, 1.45), (1.00, 0.62, 0.52), c, bevel=0.16, eltern=w),
             F.klotz("sesselkissen", (0, -0.42, 1.80), (0.72, 0.42, 0.22), h, bevel=0.14, eltern=w),
             F.klotz("sessellehne", (0, 0.12, -0.05), (1.02, 0.42, 0.95), c, bevel=0.22, eltern=k),
             F.klotz("sesselpolster", (0, -0.36, -0.02), (0.78, 0.12, 0.74), h, bevel=0.12, eltern=k)]
        for sx in (-1, 1):
            t.append(F.klotz("armlehne", (sx * 0.98, -0.30, 1.95), (0.20, 0.55, 0.24), c, bevel=0.12, eltern=w))
        for o in k.children:
            if o.name.split(".")[0] in ("auge_w", "pupille", "braue", "mund"):
                o.location.y += 0.16
        return t
    return moebelfigur(name, bau, c, **kw)


def lampenfigur(**kw):
    c = (0.98, 0.78, 0.34, 1)

    def bau(w, k):
        t = [F.klotz("lampenfuss", (0, 0, 0.08), (0.50, 0.50, 0.08), R.HOLZ, bevel=0.04, eltern=w),
             F.klotz("lampenstiel", (0, 0, 1.45), (0.09, 0.09, 1.35), R.MESSING, bevel=0.03, eltern=w)]
        for i in range(5):
            b = 0.90 - 0.09 * i
            t.append(F.klotz("schirm", (0, 0.08, -0.55 + i * 0.27), (b, b * 0.88, 0.145), c, bevel=0.04, eltern=k, glut=0.55))
        return t
    return moebelfigur("lampe", bau, (0.70, 0.52, 0.26, 1), beine=False, **kw)


def telefon(eltern, loc=(0, -0.05, -1.02)):
    h = F.leer("telefon", loc, eltern)
    F.klotz("hoerer", (0, 0, 0), (0.07, 0.07, 0.34), (0.86, 0.18, 0.22, 1), bevel=0.04, eltern=h)
    for s in (-1, 1):
        F.klotz("hoerer", (0, -0.09, s * 0.30), (0.10, 0.10, 0.09), (0.86, 0.18, 0.22, 1), bevel=0.04, eltern=h)
    return h


def socke(farbe, streifen, loc=(0, 0, 0), eltern=None, drehung=0.0):
    """Eine verlorene Socke mit Augen, Hoehe rund 0.95."""
    h = F.leer("socke", loc, eltern, rot=(0, 0, drehung))
    F.klotz("sockenbein", (0, 0.08, 0.55), (0.21, 0.17, 0.40), farbe, bevel=0.09, eltern=h)
    F.klotz("sockenfuss", (0, -0.17, 0.17), (0.21, 0.38, 0.17), farbe, bevel=0.10, eltern=h)
    for z in (0.62, 0.80):
        F.klotz("sockenstreif", (0, 0.08, z), (0.222, 0.182, 0.045), streifen, bevel=0.02, eltern=h)
    for sx in (-1, 1):
        F.kugel("sockenauge", (sx * 0.09, -0.12, 0.97), 0.10, (1, 1, 1, 1), 3, h)
        F.kugel("sockenpupille", (sx * 0.09, -0.21, 0.97), 0.045, (0.05, 0.05, 0.07, 1), 2, h)
    return h


# ------------------------------------------------------------ Flur
def flur(aktion="klopfen", tuer="zimmer"):
    """Vor der Tuer.

    klopfen   der Erzaehler (von hinten) klopft dreimal, ab "klopf"
    rumpeln   innen werden Moebel gerueckt: ab "rumpel" bebt die Tuer, bei
              "ruhe" ist es still
    oma       Oma rennt an, bei "auf" fliegt die Tuer auf. Sie hat nicht
              geklopft.
    tuer="schrank" oder "kueche" aendert Farbe und Form der Tuer"""
    S._leer(S.RAUMLICHT)
    wand = (0.98, 0.72, 0.54, 1)
    farbe, breit, hoch = dict(zimmer=((0.34, 0.60, 0.88, 1), 1.25, 5.0), schrank=((0.66, 0.44, 0.28, 1), 0.95, 4.3), kueche=((0.90, 0.32, 0.30, 1), 1.25, 5.0))[tuer]
    R.wand_mit_loechern(11, 7.4, 6.5, wand, [(0, 0, hoch - 0.05, breit)])
    F.klotz("decke", (0, 2.5, 7.6), (11, 5, 0.2), R.mix_hell(wand), bevel=0)
    L.dielenboden(11, 6, (0.66, 0.46, 0.32, 1), seed=22, brett=0.6)
    F.klotz("laeufer", (0, 0.5, 0.02), (1.6, 5.4, 0.02), (0.74, 0.26, 0.34, 1), bevel=0)
    # Dahinter: ein blaues Zimmer
    F.klotz("hinten", (0, 11.0, 3.7), (6, 0.1, 3.7), BLAU, bevel=0)
    F.klotz("hintenboden", (0, 8.8, -0.02), (6, 2.4, 0.05), (0.60, 0.42, 0.28, 1), bevel=0)
    licht = R.lichtquelle((0, 8.6, 4.6), 220, (1.0, 0.92, 0.76))
    for dx in (-1, 1):
        F.klotz("tuerrahmen", (dx * (breit + 0.10), 6.18, hoch / 2), (0.13, 0.14, hoch / 2), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (0, 6.18, hoch + 0.05), (breit + 0.23, 0.14, 0.13), R.HOLZ_HELL, bevel=0.03)
    angel = F.leer("tuerangel", (-breit, 6.30, 0))
    F.klotz("tuerblatt", (breit, 0, hoch / 2), (breit - 0.02, 0.08, hoch / 2 - 0.02), farbe, bevel=0.04, eltern=angel)
    hell = tuple(min(1, z * 1.15) for z in farbe[:3]) + (1,)
    for z in (0.27, 0.72):
        F.klotz("tuerfeld", (breit, -0.09, hoch * z), (breit * 0.62, 0.03, hoch * 0.17), hell, bevel=0.04, eltern=angel)
    F.kugel("tuerknauf", (breit * 1.78, -0.20, 2.3), 0.12, R.MESSING, 3, angel)
    for x, z, c in ((-3.0, 4.4, (0.42, 0.72, 0.62, 1)), (3.0, 4.6, (0.98, 0.80, 0.36, 1))):
        F.klotz("bildrahmen", (x, 6.20, z), (0.62, 0.05, 0.78), R.HOLZ, bevel=0.03)
        F.klotz("bildflaeche", (x, 6.14, z), (0.50, 0.02, 0.66), c, bevel=0)
    R.deckenlampe(x=0.0, y=2.6, z=6.8, an=True)
    e = F.figur(name="erzaehler", pos=(0.55, 4.0, 0), drehung=math.pi, **leute.ERZAEHLER) if aktion == "klopfen" else None
    o = leute.handtasche(F.figur(name="oma", pos=(0, -4.0, 0), ausdruck="froh", **leute.OMA)) if aktion == "oma" else None
    KLOPF, RUMPEL, RUHE, AUF = 0.8, 0.3, 2.3, 1.1
    puffs = [staub((x, 6.0, 0.2), n=6, seed=30 + i) for i, x in enumerate((-0.7, 0.8, 0.1))] if aktion == "rumpeln" else []

    def posieren(t):
        if e:
            e.zuruecksetzen()
            B.leben(e, t, 0.3)
            k = (t - KLOPF) / 0.32
            schlag = 0.0
            if 0 <= k < 3:
                schlag = 1 - B.weich(k % 1, 0.0, 0.35) + B.weich(k % 1, 0.6, 1.0) if k > 0.01 else 1
            da = B.weich(t, 0.2, 0.55) * (1 - B.weich(t, KLOPF + 1.1, KLOPF + 1.4))
            B.arm(e, 0, (0.15, -0.9, 0.15), (0.0, -0.85, 0.75 - 0.7 * schlag), da)
            angel.rotation_euler.z = 0.012 * schlag
            # Wartet drei Sekunden, wippt auf den Zehen
            w = B.weich(t, KLOPF + 1.4, KLOPF + 1.6)
            e.wurzel.location.z += 0.08 * abs(B.welle(t, 0.7)) * w
        if aktion == "rumpeln":
            an = B.weich(t, RUMPEL, RUMPEL + 0.1) * (1 - B.weich(t, RUHE - 0.05, RUHE))
            stoss = max(0.0, B.welle(t, 1.6)) ** 3
            angel.rotation_euler.z = 0.03 * an * abs(B.welle(t, 9)) + 0.10 * an * stoss
            angel.location.x = -breit + 0.03 * an * B.welle(t, 13)
            licht.data.energy = 220 * (1 - 0.7 * an * (B.welle(t, 3.7) > 0.3))
            for i, p in enumerate(puffs):
                p((t - RUMPEL - 0.2 - 0.55 * i))
        if o:
            o.zuruecksetzen()
            a = min(1.0, t / AUF)
            B.weg(o, (0.2, -5.5), (0.0, 5.6), a) if a < 1 else None
            if a >= 1:
                o.wurzel.location = (0.0, 5.6 + min(2.6, (t - AUF) * 5), 0)
                o.wurzel.rotation_euler.z = math.pi
            lauf = 1 - B.weich(t, AUF + 0.5, AUF + 0.6)
            B.gehen(o, t, 2.8, lauf)
            B.huepfen(o, t, 2.8, 0.25, lauf)
            for i in (0, 1):
                B.arm(o, i, (0.7, -0.1, 0.9), w=lauf)
            r = t - AUF
            angel.rotation_euler.z = 0 if r < 0 else 1.9 * B.weich(r, 0, 0.12) + 0.2 * math.exp(-r * 4) * math.sin(r * 26)

    marken = dict(klopfen=dict(klopf=KLOPF), rumpeln=dict(rumpel=RUMPEL, ruhe=RUHE), oma=dict(auf=AUF))[aktion]
    return S.Szene((0.0, -6.2, 3.6), 36, (1.49, 0, 0), posieren, 3.5, marken)


# ------------------------------------------------------------ Zimmer lebt
def _stube(neue_tuer=False, seed=3):
    S._leer(S.RAUMLICHT)
    rnd = random.Random(58)
    S._waende(11, 9, 7.0, BLAU, seed=3)
    L.dielenboden(11, 9, (0.60, 0.42, 0.28, 1), seed=3, brett=0.58)
    for i in range(9):
        F.klotz("tapetenstreifen", (-9.0 + i * 2.3, 8.73, 3.6), (0.14, 0.02, 3.4), L.streu((0.40, 0.66, 0.88, 1), rnd, h=0.02, v=0.07), bevel=0)
    R.teppich(0.0, 3.0, b=2.7, t_=1.9)
    R.deckenlampe(x=-2.6, y=4.6, z=6.1, an=True)
    R.deckenlampe(x=2.6, y=4.6, z=6.1, an=True)


def kommode(loc=(0, 0, 0), eltern=None):
    h = F.leer("kommode", loc, eltern)
    F.klotz("kommode", (0, 0, 1.05), (1.25, 0.55, 0.95), R.HOLZ, bevel=0.06, eltern=h)
    F.klotz("kommodenplatte", (0, 0, 2.04), (1.35, 0.62, 0.06), R.HOLZ_HELL, bevel=0.03, eltern=h)
    for i in range(3):
        F.klotz("schublade", (0, -0.56, 0.48 + i * 0.58), (1.10, 0.05, 0.24), R.HOLZ_HELL, bevel=0.03, eltern=h)
        for sx in (-1, 1):
            F.kugel("schubknauf", (sx * 0.5, -0.65, 0.48 + i * 0.58), 0.07, R.MESSING, 2, h)
    return h


def bettfigur(loc):
    """Bett laengs im Bild, Kopfteil rechts. Der Drehpunkt sind die Fuesse
    links. Gibt (halter, arme, augen) zurueck."""
    h = F.leer("bettfigur", loc)
    F.klotz("bettgestell", (2.4, 0, 0.62), (2.4, 1.05, 0.26), R.HOLZ, bevel=0.06, eltern=h)
    F.klotz("matratze", (2.4, 0, 1.00), (2.32, 1.0, 0.18), (0.98, 0.96, 0.92, 1), bevel=0.09, eltern=h)
    F.klotz("bettdecke", (1.75, 0, 1.18), (1.65, 1.06, 0.13), (0.42, 0.52, 0.86, 1), bevel=0.08, eltern=h)
    F.klotz("kissen", (4.05, 0, 1.32), (0.45, 0.74, 0.17), (1, 1, 1, 1), bevel=0.12, eltern=h)
    F.klotz("kopfteil", (4.86, 0, 1.35), (0.14, 1.1, 1.05), R.HOLZ, bevel=0.07, eltern=h)
    F.klotz("fussteil", (0.0, 0, 0.85), (0.12, 1.1, 0.55), R.HOLZ, bevel=0.07, eltern=h)
    F.klotz("schweissband", (4.86, 0, 2.05), (0.17, 1.13, 0.16), (0.92, 0.22, 0.26, 1), bevel=0.04, eltern=h)
    augen = []
    for dx in (3.55, 4.15):
        F.kugel("bettauge", (dx, -1.05, 0.95), 0.24, (1, 1, 1, 1), 3, h)
        augen.append(F.kugel("bettpupille", (dx, -1.25, 0.95), 0.11, (0.05, 0.05, 0.07, 1), 3, h))
        F.klotz("bettbraue", (dx, -1.24, 1.25), (0.22, 0.05, 0.045), (0.26, 0.16, 0.10, 1), bevel=0.01, eltern=h, rot=(0, 0.35 if dx < 4 else -0.35, 0))
    F.klotz("bettmund", (3.85, -1.07, 0.56), (0.24, 0.03, 0.05), (0.30, 0.08, 0.10, 1), bevel=0.02, eltern=h)
    arme = []
    for sy in (-1, 1):
        a = F.leer("bettarm", (0, 0, 0))
        F.klotz("bettarm", (0, 0, -0.5), (0.13, 0.13, 0.5), (0.94, 0.78, 0.64, 1), bevel=0.05, eltern=a)
        F.klotz("betthand", (0.06, 0, 0), (0.0001, 0.0001, 0.0001), (0.94, 0.78, 0.64, 1), bevel=0, eltern=a)
        hand = F.klotz("betthand", (loc[0] + 4.0, loc[1] + sy * 0.95 - 0.12, 0.09), (0.24, 0.17, 0.09), (0.94, 0.78, 0.64, 1), bevel=0.04)
        arme.append((a, sy, hand))
    return h, arme, augen


def moebel(aktion="bett"):
    """Was Zimmer tun, wenn keiner guckt.

    sandwich  halbes Sandwich auf der Kommode, bei "klaut" holt es sich eine
              Hand durchs Fenster (Gus). nah=True ist nur das Sandwich
    bett      Liegestuetze
    lampe     telefoniert mit ihrem Ex
    socken    alle verlorenen Socken im Stuhlkreis, eine redet
    stuhl     der Stuhl nah, bei "neigt" neigt er sich vor (spricht als chair)
    pause     alle stehen stramm, bei "pause" faellt die Haltung ab, Kaffee
    tuer      eine neue Tuer in der Wand, bei "klopft" klopft es von innen
    kevin     Kevin nah, schuettelt den Kopf (spricht als kevin)"""
    _stube()
    if aktion == "sandwich":
        kommode((0, 5.6, 0))
        R.fenster(x=2.35, z=4.0, b=1.0, h=1.4, tiefe=9)
        sw = S.sandwich((0, 5.35, 2.12), s=1.6, halb=True)
        F.klotz("zettel", (-0.75, 5.10, 2.30), (0.24, 0.01, 0.18), (1, 0.98, 0.86, 1), bevel=0, rot=(-0.3, 0, 0.2))
        formen.text("TIP", (-0.75, 5.075, 2.30), 0.17, (0.86, 0.20, 0.22, 1), rot=(math.pi / 2 - 0.3, 0, 0.2))
        gus = G.bauen(pos=(5.2, 4.9, 0), tun="lurking", drehung=-1.45)
        KLAUT = 1.8
        greifer = next(o for o in gus.teile if o.name.split(".")[0] == "hand" and o.parent == gus.ellenbogen[0])

        def posieren(t):
            a = t - KLAUT
            rein = B.weich(a, -0.7, -0.15) * (1 - B.weich(a, 0.15, 0.6))
            gus.zuruecksetzen()
            gus.wurzel.location.x = 5.2 - 1.95 * rein
            gus.wurzel.location.z += 0.45
            for i in (0, 1):
                B.arm(gus, i, (0.0, -1.0, -0.10), w=rein)
                gus.schultern[i].scale = (1, 1, 1 + 1.5 * rein)          # der Arm ist laenger als das Haus erlaubt
            B.kopf_drehen(gus, 0.8 * B.weich(a, -0.4, -0.3) * (1 - B.weich(a, -0.1, 0.0)))
            bpy.context.view_layer.update()
            if a > 0:
                h = greifer.matrix_world.translation
                sw.location = (h.x, h.y - 0.1, h.z + 0.05)
            else:
                sw.location = (0, 5.35, 2.12)
        return S.Szene((0.3, -2.0, 3.9), 36, (1.46, 0, 0), posieren, 3.0, dict(klaut=KLAUT))
    if aktion == "bett":
        h, arme, augen = bettfigur((-2.75, 5.0, 0.0))
        R.bild(x=0.0, z=4.9, tiefe=9, b=0.8, h=0.6)
        tropfen = [F.kugel("schweiss", (0, 0, 0), 0.07, (0.50, 0.80, 1.0, 1), 2) for _ in range(5)]

        def posieren(t):
            hoch = 0.5 - 0.5 * math.cos(t * math.tau * 0.9)
            h.rotation_euler.y = -0.05 - 0.27 * hoch
            bpy.context.view_layer.update()
            for a, sy, hand in arme:
                s = h.matrix_world @ B.Vector((3.9, sy * 0.9 - 0.12, 0.45))
                z = B.Vector(hand.location) + B.Vector((0, 0, 0.05))
                a.location, d = s, z - s
                a.rotation_euler = B.UNTEN.rotation_difference(d.normalized()).to_euler()
                a.scale = (1, 1, d.length)
            for i, o in enumerate(tropfen):
                r = (t * 1.1 + i * 0.2) % 1
                p = h.matrix_world @ B.Vector((4.5 + 0.1 * i, -1.1, 2.0))
                o.location = (p.x + (0.5 + 0.25 * i) * r, p.y - 0.2, p.z + 1.2 * r - 2.6 * r * r)
        return S.Szene((-0.3, -5.6, 3.5), 34, (1.49, 0, 0), posieren, 3.0)
    if aktion == "lampe":
        f = lampenfigur(pos=(0, 4.2, 0), ausdruck="traurig")
        telefon(f.ellenbogen[1])
        kommode((-2.6, 7.6, 0))
        R.bild(x=2.6, z=4.3, tiefe=9, b=0.7, h=0.9)

        def posieren(t):
            f.zuruecksetzen()
            B.leben(f, t, 0.2)
            B.arm(f, 1, (1.0, -0.35, 0.1), (-0.15, -0.35, 1.0))
            g = B.welle(t, 1.1)
            B.arm(f, 0, (0.7, -0.5, -0.2), (0.6, -0.6, 0.5 + 0.5 * g))
            B.reden(f, t, 1.0)
            B.kopf_drehen(f, 0.25 * B.welle(t, 0.5), 0.10 * B.welle(t, 0.8))
            f.wurzel.rotation_euler.y += 0.06 * B.welle(t, 0.6)
        return S.Szene((0.0, -3.2, 3.3), 36, (1.50, 0, 0), posieren, 3.0)
    if aktion == "socken":
        from besprechung import stuhl
        F.klotz("flipchart", (0, 7.6, 2.9), (1.1, 0.06, 0.9), (0.99, 0.99, 0.97, 1), bevel=0.03)
        for sx in (-1, 1):
            F.klotz("staender", (sx * 0.8, 7.7, 1.2), (0.05, 0.05, 1.2), (0.4, 0.4, 0.46, 1), bevel=0.01)
        formen.text("WHO IS LEFT?", (0, 7.52, 3.2), 0.30, (0.16, 0.18, 0.30, 1), breit=1.9)
        so = []
        for i in range(8):
            a = (i - 3.5) * 0.56
            x, y = 2.45 * math.sin(a), 3.0 + 2.6 * math.cos(a)
            c = party.BUNT[i % 5]
            F.klotz("schemel", (x, y, 0.35), (0.42, 0.42, 0.35), R.HOLZ_HELL, bevel=0.05)
            so.append(socke(c, party.BUNT[(i + 2) % 5], (x, y - 0.02, 0.70), drehung=-a * 0.75))
        chef = socke((0.20, 0.24, 0.36, 1), (1, 1, 1, 1), (0, 2.7, 0), drehung=0.4)
        chef.scale = (1.35, 1.35, 1.35)
        F.klotz("krawatte", (0, -0.12, 0.62), (0.05, 0.02, 0.17), (0.90, 0.18, 0.22, 1), bevel=0.01, eltern=chef)

        def posieren(t):
            for i, h in enumerate(so):
                h.location.z = 0.70 + 0.07 * abs(B.welle(t, 1.0, i * 0.8))
                h.rotation_euler.x = 0.18 * max(0, B.welle(t, 0.8, i * 0.8))
            chef.rotation_euler = (0.12 * B.welle(t, 2.2), 0.12 * B.welle(t, 1.1), 0.4 + 1.0 * B.welle(t, 0.35))
            chef.location.z = 0.12 * abs(B.welle(t, 2.2))
        return S.Szene((0.0, -4.0, 3.9), 36, (1.42, 0, 0), posieren, 3.0)
    if aktion == "stuhl":
        f = stuhlfigur(pos=(0, 4.0, 0), ausdruck="platt")
        NEIGT = 0.7

        def posieren(t):
            f.zuruecksetzen()
            B.blinzeln(f, t, 0.3)
            w = B.weich(t, NEIGT, NEIGT + 0.35)
            f.wurzel.rotation_euler.x += 0.16 * w
            for i in (0, 1):
                B.arm(f, i, (0.15, -0.5, -0.85), (-0.85, -0.5, 0.05), 1 - w if i else 1)
            # Tippt sich an den Hut, den er nicht hat
            B.arm(f, 1, (0.9, -0.4, 0.3), (-0.5, -0.4, 0.9), w * (1 - B.weich(t, NEIGT + 0.9, NEIGT + 1.2)))
        return S.Szene((0.0, -2.2, 3.1), 36, (1.52, 0, 0), posieren, 2.5, dict(neigt=NEIGT))
    if aktion == "pause":
        l = lampenfigur(pos=(-2.0, 5.0, 0), ausdruck="platt")
        st = stuhlfigur(pos=(0.1, 4.2, 0), ausdruck="platt", gross=0.9)
        se = sesselfigur(pos=(2.15, 5.0, 0), ausdruck="platt")
        alle = (l, st, se)
        tas = [S.tasse((0, -0.25, -1.0), s=0.95, eltern=f.ellenbogen[1], schrift=False) for f in alle]
        for h in tas:
            h.rotation_euler = (1.57, 0, 0)
        PAUSE = 1.2

        def posieren(t):
            w = B.weich(t, PAUSE, PAUSE + 0.2)
            for i, f in enumerate(alle):
                f.zuruecksetzen()
                if w > 0:
                    B.leben(f, t, i * 1.2)
                    f.wurzel.scale.z *= 1 - 0.07 * w
                    f.wurzel.rotation_euler.y += (0.10, -0.08, 0.08)[i] * w
                    schluck = B.weich((t + i * 0.5) % 1.8, 0.3, 0.5) - B.weich((t + i * 0.5) % 1.8, 0.9, 1.1)
                    B.arm(f, 1, (0.35, -0.8, -0.5), (-0.1, -0.95, 0.25 + 0.5 * schluck), w)
                    B.reden(f, t + i * 0.4, 0.8 * w * (B.welle(t, 0.5, i * 2.1) > 0))
                    B.kopf_drehen(f, (0.4, 0.3 * B.welle(t, 0.5), -0.4)[i] * w)
                for o in tas[i].children_recursive:
                    o.hide_render = o.hide_viewport = w < 0.5
        return S.Szene((0.0, -5.4, 3.7), 34, (1.48, 0, 0), posieren, 3.5, dict(pause=PAUSE))
    if aktion == "tuer":
        F.klotz("tuerrahmen", (0, 8.62, 2.2), (1.25, 0.14, 2.35), (0.20, 0.14, 0.30, 1), bevel=0.05)
        F.klotz("tuerspalt", (0, 8.50, 2.15), (1.06, 0.03, 2.15), (0.98, 0.86, 0.36, 1), bevel=0, glut=1.8)
        tb = F.klotz("tuerblatt", (0, 8.42, 2.15), (0.99, 0.06, 2.08), (0.46, 0.26, 0.66, 1), bevel=0.05)
        F.kugel("tuerknauf", (0.72, -0.18, -0.1), 0.12, R.MESSING, 3, tb)
        for z in (-1.0, 0.95):
            F.klotz("tuerfeld", (0, -0.08, z), (0.66, 0.03, 0.72), (0.56, 0.34, 0.78, 1), bevel=0.05, eltern=tb)
        R.lichtquelle((0, 7.4, 1.2), 90, (1.0, 0.82, 0.36))
        for i in range(4):
            F.klotz("putz", (-1.6 + i * 1.05, 8.1 - 0.1 * (i % 2), 0.08), (0.16, 0.12, 0.08), BLAU, bevel=0.03, rot=(0, 0, i))
        KLOPFT = 1.0

        def posieren(t):
            k = (t - KLOPFT) / 0.30
            s = math.exp(-(k % 1) * 5) if 0 <= k < 3 else 0
            tb.location.y = 8.42 - 0.12 * s
            tb.rotation_euler.y = 0.02 * s * (-1) ** int(max(0, k))
            bpy.context.scene.camera
        return S.Szene((0.0, -3.4, 3.1), 36, (1.52, 0, 0), posieren, 3.0, dict(klopft=KLOPFT))
    k = K.bauen((0, 4.2, 0))

    def posieren(t):
        k.zuruecksetzen()
        B.leben(k, t, 0.4)
        B.kopf_drehen(k, 0.42 * B.welle(t, 0.75))
        for i in (0, 1):
            B.arm(k, i, (0.55, -0.7, -0.1), (0.35 + 0.35 * B.welle(t, 1.5, i * math.pi), -0.55, 0.9))
    return S.Szene((0.0, -2.6, 3.2), 36, (1.52, 0, 0), posieren, 2.5)


# ------------------------------------------------------------ Das Zimmer unterwegs
class Wanderzimmer:
    """Das ganze Zimmer als Lebewesen: Kasten, vorn offen, auf zwei Beinen."""
    def __init__(self, pos=(0, 0, 0), drehung=0.0, braun=False, brille=False, eltern=None, s=1.0):
        w = self.wurzel = F.leer("wanderzimmer", pos, eltern, rot=(0, 0, drehung))
        w.scale = (s, s, s)
        self.pos = pos
        k = self.kasten = F.leer("kasten", (0, 0, 1.25), w)
        wand = (0.74, 0.46, 0.26, 1) if braun else BLAU
        F.klotz("zboden", (0, 0, 0), (1.75, 1.15, 0.12), (0.60, 0.42, 0.28, 1), bevel=0.04, eltern=k)
        F.klotz("zrueck", (0, 1.05, 1.55), (1.75, 0.12, 1.55), wand, bevel=0.03, eltern=k)
        for sx in (-1, 1):
            F.klotz("zseite", (sx * 1.65, 0, 1.55), (0.12, 1.15, 1.55), wand, bevel=0.03, eltern=k)
        F.klotz("zdach", (0, 0, 3.15), (1.85, 1.25, 0.12), (0.90, 0.88, 0.84, 1), bevel=0.04, eltern=k)
        F.klotz("zbett", (-0.80, 0.2, 0.32), (0.62, 0.72, 0.20), (0.42, 0.52, 0.86, 1), bevel=0.07, eltern=k)
        F.klotz("zkissen", (-0.80, 0.70, 0.55), (0.42, 0.18, 0.09), (1, 1, 1, 1), bevel=0.05, eltern=k)
        F.klotz("zkommode", (0.95, 0.65, 0.48), (0.42, 0.26, 0.36), R.HOLZ, bevel=0.04, eltern=k)
        self.pup = []
        for sx in (-1, 1):
            F.klotz("zauge", (sx * 0.52, 0.86, 2.15), (0.34, 0.08, 0.40), (1, 1, 1, 1), bevel=0.06, eltern=k)
            self.pup.append(F.klotz("zpupille", (sx * 0.52, 0.76, 2.10), (0.15, 0.04, 0.19), (0.05, 0.05, 0.07, 1), bevel=0.04, eltern=k))
        self.mund = F.klotz("zmund", (0, 0.84, 1.42), (0.42, 0.06, 0.08), (0.36, 0.08, 0.10, 1), bevel=0.03, eltern=k)
        if brille:
            for sx in (-1, 1):
                F.klotz("brillenglas", (sx * 0.52, 0.62, 2.18), (0.45, 0.05, 0.32), (0.06, 0.06, 0.10, 1), bevel=0.08, eltern=k)
            F.klotz("brillensteg", (0, 0.62, 2.38), (0.95, 0.05, 0.06), (0.06, 0.06, 0.10, 1), bevel=0.02, eltern=k)
        self.beine = []
        for sx in (-1, 1):
            b = F.leer("zbein", (sx * 0.75, 0, 1.25), w)
            F.klotz("zbein", (0, 0, -0.6), (0.20, 0.20, 0.58), wand, bevel=0.06, eltern=b)
            F.klotz("zschuh", (0, -0.14, -1.13), (0.26, 0.40, 0.12), (0.92, 0.26, 0.28, 1), bevel=0.05, eltern=b)
            self.beine.append(b)

    def gehen(self, t, hz=1.4, w=1.0, schleichen=0.0):
        s = B.welle(t, hz)
        for i, b in enumerate(self.beine):
            b.rotation_euler.x = (1, -1)[i] * 0.6 * s * w
            b.location.z = 1.25 + 0.25 * schleichen * max(0, (1, -1)[i] * B.welle(t, hz, 0.8)) * w
        self.kasten.rotation_euler = (0, 0.07 * s * w, 0)
        self.kasten.location.z = 1.25 + 0.07 * abs(s) * w


def feld(aktion="leer"):
    """leer       Wiese, wo das Zimmer war. Nur der Tuerrahmen steht noch. Der
                  Erzaehler von hinten
       oma        dasselbe, Oma steht daneben, zuckt mit den Schultern
       postkarte  Postkarte aus Spanien: das Zimmer mit Sonnenbrille am Strand
       lasagne    Oma stellt eine ganze Lasagne hin, bei "steht" (grandma)
       heim       Abendsonne, ab "kommt" laeuft das Zimmer braun gebrannt mit
                  Sonnenbrille heim"""
    import draussen as D
    gruen = (0.44, 0.76, 0.32, 1)
    if aktion == "postkarte":
        return _postkarte(D)
    abend = aktion == "heim"
    D.tag(himmel=(1.0, 0.56, 0.30, 1) if abend else D.HIMMELBLAU, licht=((1.0, 0.70, 0.52, 1), 0.65) if abend else D.TAGLICHT, boden=False, seed=16)
    if abend:
        F.kugel("abendsonne", (3.2, 36, 6.0), 3.4, (1.0, 0.86, 0.36, 1), 3, glut=1.4).visible_shadow = False
    F.klotz("wiese", (0, 14, -0.1), (40, 30, 0.1), gruen, bevel=0)
    rnd = random.Random(77)
    for i in range(5):
        F.kugel("huegel", (-14 + i * 7, 30, -1.2), 4.2 + (i % 2), (0.36, 0.66, 0.30, 1), 3).scale.z = 2.6
    for i in range(150):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-3, 20)
        F.klotz("gras", (x, y, 0.10), (0.03, 0.03, rnd.uniform(0.09, 0.2)), L.streu((0.36, 0.68, 0.26, 1), rnd), bevel=0, rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0))
        if i % 5 == 0:
            F.kugel("bluete", (x + 0.2, y, 0.24), 0.09, party.BUNT[i % 4], 1)
    F.klotz("abdruck", (0, 7.6, 0.01), (2.5, 2.2, 0.012), (0.58, 0.46, 0.30, 1), bevel=0)
    for dx in (-1, 1):
        F.klotz("tuerrahmen", (dx * 1.3, 5.4, 2.45), (0.14, 0.16, 2.45), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (0, 5.4, 5.0), (1.44, 0.16, 0.14), R.HOLZ_HELL, bevel=0.03)
    F.klotz("schwelle", (0, 5.4, 0.05), (1.3, 0.2, 0.06), R.HOLZ, bevel=0.02)
    F.klotz("schalterplatte", (1.3, 5.20, 2.5), (0.11, 0.03, 0.17), (0.95, 0.94, 0.90, 1), bevel=0.02)
    KAM = ((0.0, -6.4, 3.4), 36, (1.505, 0, 0))
    if aktion in ("leer", "oma"):
        o_ = leute.handtasche(F.figur(name="oma", pos=(1.15, 2.7, 0), drehung=-0.15, ausdruck="platt", **leute.OMA)) if aktion == "oma" else None
        e = F.figur(name="erzaehler", pos=(-0.9, 2.6, 0), drehung=math.pi - 0.2, **leute.ERZAEHLER)
        kuh = F.leer("schmetterling", (0, 0, 0))
        fl = [F.klotz("schmetterling", (sx * 0.16, 0, 0), (0.15, 0.01, 0.12), (0.98, 0.52, 0.80, 1), bevel=0.02, eltern=kuh) for sx in (-1, 1)]

        def posieren(t):
            e.zuruecksetzen()
            B.leben(e, t, 0.4)
            B.arm(e, 1, (0.9, 0.0, 0.7), (-0.9, 0.2, 0.55), B.weich(t, 0.8, 1.0))      # kratzt sich am Kopf
            if o_:
                o_.zuruecksetzen()
                B.leben(o_, t, 1.2)
                z_ = B.weich(t, 0.9, 1.05) * (1 - B.weich(t, 1.9, 2.1))
                for i in (0, 1):
                    B.arm(o_, i, (0.6, -0.2, -0.7), (0.9, -0.4, 0.35), z_)
                o_.wurzel.location.z += 0.05 * z_
                B.kopf_drehen(o_, -0.5 * (B.weich(t, 0.4, 0.6) - B.weich(t, 1.1, 1.3)))
            kuh.location = (0.8 * B.welle(t, 0.3), 5.0 - 0.6 * B.welle(t, 0.2), 3.0 + 0.5 * B.welle(t, 0.6))
            for sx, o in zip((-1, 1), fl):
                o.rotation_euler.z = sx * 0.9 * abs(B.welle(t, 4))
        return S.Szene(*KAM, posieren, 3.0)
    if aktion == "lasagne":
        o = F.figur(name="oma", pos=(0.0, 3.2, 0), ausdruck="froh", drehung=0.12, **leute.OMA)
        las = R.lasagne((0, 0, 0), s=2.0)
        STEHT = 1.2

        def posieren(t):
            o.zuruecksetzen()
            B.leben(o, t, 0.5)
            ab = B.weich(t, STEHT - 0.5, STEHT)
            auf = B.weich(t, STEHT + 0.2, STEHT + 0.6)
            beuge = ab * (1 - auf)
            o.wurzel.rotation_euler.x += 0.50 * beuge
            for i in (0, 1):
                B.arm(o, i, (0.05, -1.0, -0.25 - 0.6 * ab), w=1 - auf)
                B.arm(o, i, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45), auf)
            las.location = (-0.1, 1.72 - 0.05 * ab, B.misch(2.15, 0.06, ab))
        return S.Szene((0.0, -5.4, 3.3), 36, (1.48, 0, 0), posieren, 3.0, dict(steht=STEHT))
    z = Wanderzimmer((0, 16, 0), braun=True, brille=True, s=1.05)
    R.lasagne((1.75, 2.6, 0.06), s=1.6)
    KOMMT = 0.2

    def posieren(t):
        a = min(1.0, max(0.0, (t - KOMMT) / 2.6))
        z.wurzel.location = (-3.4 * (1 - a), B.misch(17.0, 3.6, a), 0)
        z.wurzel.rotation_euler.z = 0.25 * (1 - a)
        z.gehen(t, 1.5, 1 - B.weich(a, 0.95, 1.0))
        z.mund.scale = (1 + 0.5 * B.weich(a, 0.95, 1.0), 1, 1)
        if a >= 1:
            z.kasten.location.z = 1.25 + 0.05 * abs(B.welle(t, 1.0))
    return S.Szene((0.0, -7.4, 3.6), 36, (1.50, 0, 0), posieren, 4.0, dict(kommt=KOMMT))


def _postkarte(D):
    S._leer(D.TAGLICHT)
    F.klotz("tisch", (0, 12, 0), (30, 0.2, 30), (0.94, 0.66, 0.44, 1), bevel=0)
    D.sonne()
    h = F.leer("postkarte", (0, 5.0, 4.0))
    F.klotz("kartenrand", (0, 0.35, 0), (2.75, 0.05, 3.45), (1, 1, 0.97, 1), bevel=0.03, eltern=h)
    F.klotz("kartenhimmel", (0, 0.27, 0.9), (2.5, 0.02, 2.3), (0.36, 0.76, 0.98, 1), bevel=0, eltern=h)
    F.klotz("kartenmeer", (0, 0.22, -0.72), (2.5, 0.02, 0.45), (0.14, 0.48, 0.86, 1), bevel=0, eltern=h)
    F.klotz("kartensand", (0, 0.10, -2.15), (2.5, 0.14, 1.03), (0.99, 0.86, 0.56, 1), bevel=0, eltern=h)
    F.kugel("kartensonne", (1.95, 0.22, 0.45), 0.42, (1.0, 0.84, 0.24, 1), 3, h).scale.y = 0.1
    # Palme
    for i in range(6):
        F.klotz("stamm", (-1.85 + 0.05 * i * i * 0.4, -0.1, -1.95 + i * 0.36), (0.12, 0.10, 0.20), (0.66, 0.46, 0.26, 1), bevel=0.03, eltern=h)
    for i in range(6):
        a = i * math.pi / 5
        F.klotz("wedel", (-1.35 + 0.55 * math.cos(a), -0.15, 0.22 + 0.22 * math.sin(a)), (0.46, 0.05, 0.09), (0.30, 0.70, 0.32, 1), bevel=0.04, eltern=h,
                rot=(0, -a * 0.6 + 0.9, 0))
    z = Wanderzimmer((0.25, -1.2, -2.75), brille=True, eltern=h, s=0.66)
    for i, (w, g, c) in enumerate((("I AM ROOM.", 0.72, (1, 1, 1, 1)), ("PREAURE", 0.95, (1.0, 0.84, 0.10, 1)), ("TO MEET YOU", 0.66, (1, 1, 1, 1)))):
        formen.text(w, (0, 0.0, 2.75 - 0.78 * i), g, c, h)          # der Tippfehler ist das Meme
    # Sangria
    F.klotz("glas", (1.75, -0.6, -2.0), (0.16, 0.16, 0.28), (0.92, 0.22, 0.28, 1), bevel=0.05, eltern=h)
    F.klotz("strohhalm", (1.82, -0.6, -1.6), (0.025, 0.025, 0.28), (1, 1, 1, 1), bevel=0, eltern=h, rot=(0, 0.3, 0))

    def posieren(t):
        r = B.weich(t, 0.0, 0.35)
        h.rotation_euler = (0, 0.9 * (1 - r) - 0.05 + 0.02 * B.welle(t, 0.3), 0)
        h.location.z = 4.0 + 7 * (1 - r)
        z.kasten.rotation_euler.y = 0.06 * B.welle(t, 1.0)
        z.mund.scale.x = 1.5
    return S.Szene((0.0, -7.6, 4.0), 36, (1.571, 0, 0), posieren, 3.0)


# ------------------------------------------------------------ Strasse
def strasse7(aktion):
    """huepft     Oma huepft heim, Kevin gleitet ihr hinterher
       schleicht  das Zimmer schleicht auf Zehenspitzen an Gus vorbei, der
                  isst das Sandwich und merkt nichts
       gustuer    Gus haemmert an seine eigene Tuer, bei "guckt" schaut sein
                  Sessel aus dem Fenster und zieht den Vorhang zu"""
    import draussen as D
    D.tag(seed=17)
    if aktion == "huepft":
        D.hausreihe(seed=5)
        o = leute.handtasche(F.figur(name="oma", ausdruck="froh", **leute.OMA))
        k = K.bauen((0, 0, 0))

        def posieren(t):
            o.zuruecksetzen()
            k.zuruecksetzen()
            x = -3.6 + 1.9 * t
            o.wurzel.location = (x, 2.8, 0)
            o.wurzel.rotation_euler.z = 1.1
            B.huepfen(o, t, 1.7, 0.9)
            for i in (0, 1):
                B.arm(o, i, (0.8, -0.1 + 0.6 * B.welle(t, 1.7, i * math.pi), 0.8))
                o.hueften[i].rotation_euler.x += (0.7, -0.7)[i] * B.welle(t, 0.85)
            k.wurzel.location = (x - 1.9, 3.1, 0)
            k.wurzel.rotation_euler.z = 1.0
            B.gehen(k, t, 1.7)
            B.huepfen(k, t - 0.12, 1.7, 0.5)
        return S.Szene(*D.KAMERA, posieren, 3.5)
    if aktion == "schleicht":
        D.hausreihe(seed=6)
        gus = G.bauen(pos=(1.35, 2.2, 0), tun="lurking", drehung=0.25)
        D.sandwich_in_hand(gus, halb=True)
        z = Wanderzimmer((0, 5.2, 0), drehung=0.95)

        def posieren(t):
            n = t * 0.8
            z.wurzel.location.x = -4.2 + 1.55 * (int(n) + B.weich(n % 1, 0.25, 0.9)) * 1.0
            z.gehen(t, 0.8, 1.0, schleichen=1.0)
            # Schielt zu Gus hinueber, zuckt bei jedem Schritt
            for o in z.pup:
                o.location.x = (0.52 if o is z.pup[1] else -0.52) + 0.13 * B.welle(t, 0.7)
            z.mund.scale = (0.45, 1, 1.4)
            gus.zuruecksetzen()
            B.leben(gus, t, 0.3)
            D.kauen(gus, t)
        return S.Szene((0.0, -8.4, 3.9), 34, (1.490, 0, 0), posieren, 4.5)
    # gustuer
    R.wand_mit_loechern(9, 8.2, 6.3, (0.62, 0.78, 0.56, 1), [(1.75, 2.0, 4.6, 1.25)])
    for i in range(24):
        F.klotz("latte", (0 if i > 12 else 0, 6.03, 0.3 + i * 0.34), (9, 0.02, 0.02), (0.52, 0.68, 0.46, 1), bevel=0) if not 1.9 < 0.3 + i * 0.34 < 4.7 else None
    F.klotz("tuerrahmen", (-1.45, 6.0, 2.35), (1.15, 0.10, 2.4), (1, 1, 1, 1), bevel=0.04)
    tb = F.klotz("tuerblatt", (-1.45, 5.88, 2.25), (0.98, 0.07, 2.15), (0.62, 0.36, 0.22, 1), bevel=0.04)
    F.kugel("tuerknauf", (0.72, -0.16, 0.0), 0.10, R.MESSING, 3, tb)
    for dz in (-1.36, 1.36):
        F.klotz("rahmen", (1.75, 5.98, 3.3 + dz), (1.45, 0.16, 0.10), (1, 1, 1, 1), bevel=0.03)
    for dx in (-1.3, 1.3):
        F.klotz("rahmen", (1.75 + dx, 5.98, 3.3), (0.10, 0.12, 1.36), (1, 1, 1, 1), bevel=0.03)
    F.klotz("stubenwand", (1.75, 9.6, 3.3), (3.4, 0.1, 3.3), (0.99, 0.76, 0.42, 1), bevel=0, glut=0.4)
    vor = [F.klotz("vorhang", (0, 6.35, 3.3), (0.62, 0.06, 1.30), (0.90, 0.36, 0.40, 1), bevel=0.05) for _ in (0, 1)]
    F.beweglich(vor)
    ses = sesselfigur(pos=(1.75, 7.9, 0.9), ausdruck="platt")
    gus = G.bauen(pos=(-0.95, 4.2, 0), tun="lurking", drehung=2.55)
    GUCKT = 1.4

    def posieren(t):
        gus.zuruecksetzen()
        B.leben(gus, t, 0.2)
        s = [max(0.0, B.welle(t, 2.4, i * math.pi)) for i in (0, 1)]
        for i in (0, 1):
            B.arm(gus, i, (0.1, -0.9, 0.35), (0.0, -0.7 - 0.4 * s[i], 0.9 - 0.8 * s[i]))
        B.kopf_drehen(gus, -0.9 * (B.welle(t, 0.4) > -0.2))
        B.bruellen(gus, t, 0.4 + 0.6 * abs(B.welle(t, 0.9)))
        tb.location.y = 5.88 + 0.03 * max(s)
        tb.rotation_euler.y = 0.008 * B.welle(t, 4.8)
        auf = B.weich(t, GUCKT, GUCKT + 0.15) - B.weich(t, GUCKT + 1.3, GUCKT + 1.42)
        for sx, o in zip((-1, 1), vor):
            o.location.x = 1.75 + sx * (0.60 + 0.42 * auf)
            o.scale.x = 1 - 0.45 * auf
        ses.zuruecksetzen()
        B.blinzeln(ses, t, 0.4)
        B.verschraenken(ses, 1.0)
        B.kopf_drehen(ses, 0.25 * B.welle(t, 0.6))
    return S.Szene((0.0, -5.6, 3.7), 34, (1.490, 0, 0), posieren, 3.5, dict(guckt=GUCKT))
