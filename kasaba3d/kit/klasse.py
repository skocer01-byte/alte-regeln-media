"""Folge 5: Klassenzimmer, Babyzimmer, Rathaus 1962 und sehr viele Tassen."""
import math, random
import figur as F, raum as R, leben as L, bewegung as B, gus as G, leute
import szenen as S, formen
from besprechung import kind

LEHRERIN = dict(haut="warm", haar_stil="lang", haar_farbe="schwarz", hemd=(0.30, 0.58, 0.54, 1), hose=(0.30, 0.26, 0.36, 1))


def tassennetz(s=1.0, farbe=(0.98, 0.97, 0.94, 1)):
    return formen.netz(S.tasse(s=s, farbe=farbe))


def _tafel(y=8.6, z=4.3, b=3.2, h=1.5, x=0.0):
    F.klotz("tafelrahmen", (x, y, z), (b + 0.12, 0.06, h + 0.12), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tafel", (x, y - 0.06, z), (b, 0.03, h), (0.13, 0.36, 0.27, 1), bevel=0)
    F.klotz("kreideleiste", (x, y - 0.18, z - h - 0.12), (b, 0.14, 0.05), R.HOLZ_HELL, bevel=0.02)


def klassenzimmer(aktion="drehen"):
    """drehen      neun Kinder, bei "dreht" drehen alle gleichzeitig den Kopf
       zwillinge   zwei gleiche Kinder nah, schauen sich an
       was         die Lehrerin ruft (teacher), bei "was" reissen alle Kinder
                   gleichzeitig den Mund auf
       namen       Tafel mit viel zu langen Namen
       erzaehler   der Erzaehler steht mit dem Ruecken zu uns vor der Klasse
       schwester   die Schwester nah, bei "nicht" hebt sie einen Finger
       baby        das Baby auf dem Pult zwischen Tassen (spricht als chair)"""
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (0.98, 0.84, 0.50, 1), seed=15)
    L.fliesenboden(13, 9, a=(0.94, 0.90, 0.80, 1), b=(0.46, 0.66, 0.84, 1), seed=15, kachel=1.2, vorn=-7.0)
    _tafel()
    for i in range(7):
        F.klotz("zeichnung", (-6.0 + (i % 3) * 0.95 + (8.9 if i > 3 else 0), 8.7, 3.4 + (i % 2) * 1.2), (0.36, 0.02, 0.44),
                ((0.98, 0.62, 0.58, 1), (0.60, 0.80, 0.98, 1), (0.98, 0.96, 0.86, 1), (0.66, 0.88, 0.60, 1))[i % 4], bevel=0.02, rot=(0, 0.06 * (-1) ** i, 0))
    R.deckenlampe(x=-2.8, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.8, y=4.6, z=6.4, an=True)
    kreide = (0.96, 0.97, 0.94, 1)
    if aktion == "namen":
        for i, z in enumerate((5.35, 4.72, 4.09, 3.46)):
            formen.text(("SAM THUNDER LASAGNA III", "SAM DO NOT TOUCH THAT", "SAM WHO ATE THE GLUE AGAIN", "SAM (THE OTHER ONE)")[i],
                        (0, 8.49, z), 0.40, kreide, breit=6.0)
        k = kind(2, pos=(2.7, 6.9, 0), drehung=math.pi - 0.4)

        def posieren(t):
            k.zuruecksetzen()
            B.leben(k, t)
            B.arm(k, 0, (0.3, -0.6, 0.8), (0.2 + 0.2 * B.welle(t, 3), -0.7, 0.7))
        return S.Szene((0.0, -1.4, 4.0), 36, (1.545, 0, 0), posieren, 3.0)
    for i in range(4):
        formen.text("SAM", (-2.2 + i * 1.45, 8.49, 4.6 - 0.5 * (i % 2)), 0.52, kreide, rot=(math.pi / 2, 0.12 * (-1) ** i, 0))

    if aktion == "zwillinge":
        z = [kind(4, pos=(sx * 0.82, 3.0, 0), ausdruck="neutral") for sx in (-1, 1)]

        def posieren(t):
            for i, f in enumerate(z):
                f.zuruecksetzen()
                B.leben(f, t, 0.0)
                B.blinzeln(f, t, 0.0, 2.0)
                B.kopf_drehen(f, (-1, 1)[i] * -0.85 * (B.weich(t, 0.8, 0.95) - B.weich(t, 1.7, 1.85)))
        return S.Szene((0, -3.2, 3.0), 36, (1.49, 0, 0), posieren, 3.0)

    if aktion in ("erzaehler", "schwester", "baby"):
        if aktion == "erzaehler":
            f = F.figur(name="erzaehler", pos=(0, 3.4, 0), drehung=math.pi, **leute.ERZAEHLER)
        elif aktion == "schwester":
            f = F.figur(name="schwester", pos=(0, 3.4, 0), ausdruck="platt", **leute.SCHWESTER)
        else:
            F.klotz("pultplatte", (0, 3.2, 1.55), (2.1, 0.8, 0.08), R.HOLZ_HELL, bevel=0.03)
            F.klotz("pult", (0, 3.4, 0.75), (1.9, 0.5, 0.75), R.HOLZ, bevel=0.04)
            f = leute.baby(pos=(0, 3.2, 1.10))
            for i, x in enumerate((-1.6, -1.1, 1.1, 1.62)):
                S.tasse((x, 2.9 + 0.3 * (i % 2), 1.63), s=1.25)

        def posieren(t):
            f.zuruecksetzen()
            if aktion == "baby":
                B.sitzen(f, 0.55)
            B.leben(f, t, 0.4)
            if aktion == "erzaehler":
                # Held: Faeuste in die Hueften, dann Arm in die Luft
                h = B.weich(t, 0.9, 1.1)
                for i in (0, 1):
                    B.arm(f, i, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45), 1 - h * i)
                B.arm(f, 1, (0.9, -0.1, 0.9), (0.35, 0, 1.0), h)
                f.wurzel.scale.z *= 1 + 0.05 * h
            elif aktion == "schwester":
                w = B.weich(t, 0.7, 0.85)
                B.arm(f, 1, (0.5, -0.6, -0.4), (0.15 + 0.35 * B.welle(t, 2.4), -0.3, 1.0), w)
                B.kopf_drehen(f, 0.22 * B.welle(t, 1.2) * w)
            else:
                B.glotzen(f, 0.35)
        nah = aktion == "baby"
        return S.Szene((0, -2.6 if nah else -5.4, 3.0 if nah else 3.4), 36, (1.52 if nah else 1.49, 0, 0), posieren, 3.0,
                       dict(nicht=0.7) if aktion == "schwester" else None)

    kinder = []
    for r in range(3):
        for c in range(3):
            x, y, hh = (c - 1) * 2.05, 6.9 - r * 2.0, 2.05 - r * 0.62
            F.klotz("pultplatte", (x, y - 0.95, hh + 0.72), (0.78, 0.36, 0.05), R.HOLZ_HELL, bevel=0.02)
            for sx in (-1, 1):
                F.klotz("pultbein", (x + sx * 0.66, y - 0.95, (hh + 0.7) / 2), (0.05, 0.05, (hh + 0.7) / 2), (0.40, 0.44, 0.52, 1), bevel=0.01)
            F.klotz("schulstuhl", (x, y, hh / 2), (0.36, 0.34, hh / 2), (0.86, 0.44, 0.34, 1), bevel=0.04)
            kinder.append((kind(r * 3 + c, pos=(x, y, 0), ausdruck="neutral"), hh, c - 1))
    lehrerin = None
    if aktion == "was":
        lehrerin = F.figur(name="lehrerin", pos=(-1.55, -0.2, 0), drehung=math.pi - 0.95, ausdruck="froh", **LEHRERIN)
    DREHT = 0.8

    def posieren(t):
        w = B.weich(t, DREHT, DREHT + 0.14)
        for i, (f, hh, sp) in enumerate(kinder):
            f.zuruecksetzen()
            B.sitzen(f, hh)
            B.blinzeln(f, t, 0.0, 2.6)
            for k in (0, 1):
                B.arm(f, k, (0.15, -0.65, -0.70), (-0.3, -1.0, 0.10))
            if aktion == "drehen":
                # Vorher schaut jedes irgendwohin, danach alle dich an
                B.kopf_drehen(f, (0.9 if (i * 7) % 3 else -0.8) * (1 - w), 0)
                B.glotzen(f, 0.4 * w)
            else:
                B.bruellen(f, 0.0, 0.95 * w * (1 - B.weich(t, 1.7, 1.9)))
                f.wurzel.location.z += 0.12 * w * (1 - B.weich(t, DREHT + 0.14, DREHT + 0.3))
        if lehrerin:
            lehrerin.zuruecksetzen()
            B.leben(lehrerin, t, 0.3)
            B.arm(lehrerin, 1, (0.5, -0.7, 0.2), (0.0, -0.8, 0.7))

    return S.Szene((0.0, -7.4, 5.0), 35, (1.40, 0, 0), posieren, 3.0, dict(dreht=DREHT) if aktion == "drehen" else dict(was=DREHT))


# ------------------------------------------------------------ Babyzimmer
def _gitterbett(x, y):
    weiss = (0.98, 0.97, 0.94, 1)
    F.klotz("gitterbettboden", (x, y, 0.85), (1.55, 0.80, 0.10), weiss, bevel=0.04)
    F.klotz("matratze", (x, y, 1.02), (1.45, 0.72, 0.10), (0.70, 0.86, 0.98, 1), bevel=0.05)
    for sy in (-1, 1):
        F.klotz("reling", (x, y + sy * 0.80, 2.05 if sy > 0 else 1.62), (1.62, 0.06, 0.07), weiss, bevel=0.03)
        for i in range(9):
            oben = 2.05 if sy > 0 else 1.62
            F.klotz("gitterstab", (x - 1.45 + i * 0.3625, y + sy * 0.80, (0.85 + oben) / 2), (0.04, 0.03, (oben - 0.85) / 2), weiss, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("bettpfosten", (x + sx * 1.62, y + sy * 0.80, 1.1), (0.09, 0.09, 1.1), weiss, bevel=0.03)


def babyzimmer(aktion="stolz"):
    """stolz    die Tante haelt das Baby hoch. Sie spricht als mom
       tassen   das Gitterbett ist voller Tassen, das Baby mittendrin, bei
                "mehr" kommen noch welche von oben
       baby     Baby nah, bei "wort" holt es Luft, spricht als chair"""
    S._leer(S.RAUMLICHT)
    S._waende(11, 9, 7.0, (0.70, 0.88, 0.72, 1), seed=16)
    L.dielenboden(11, 9, (0.78, 0.60, 0.42, 1), seed=16, brett=0.6)
    for i in range(8):
        for z in (3.4, 5.0):
            F.kugel("wandpunkt", (-6.3 + i * 1.8 + (0.9 if z > 4 else 0), 8.74, z), 0.18, (1.0, 0.94, 0.62, 1)).scale.y = 0.03
    R.fenster(x=2.8, z=4.2, b=1.2, h=1.5, tiefe=9, vorhang=(0.98, 0.72, 0.42, 1))
    R.teppich(0.0, 2.6, b=2.5, t_=1.7, farbe=(0.96, 0.62, 0.66, 1))
    R.deckenlampe(x=-2.6, y=4.6, z=6.2, an=True)
    R.deckenlampe(x=2.6, y=4.6, z=6.2, an=True)
    # Mobile ueber dem Bett
    mob = F.leer("mobile", (0.0 if aktion != "stolz" else 1.7, 5.4, 5.3))
    F.klotz("mobilefaden", (0, 0, 0.8), (0.01, 0.01, 0.8), (0.5, 0.5, 0.55, 1), bevel=0, eltern=mob)
    import party
    for i in range(4):
        a = i * math.tau / 4
        F.klotz("mobilearm", (0.35 * math.cos(a), 0.35 * math.sin(a), 0), (0.35, 0.02, 0.02), R.HOLZ_HELL, bevel=0, eltern=mob, rot=(0, 0, a))
        F.klotz("mobilefaden", (0.7 * math.cos(a), 0.7 * math.sin(a), -0.2), (0.006, 0.006, 0.2), (0.5, 0.5, 0.55, 1), bevel=0, eltern=mob)
        F.kugel("mobilestern", (0.7 * math.cos(a), 0.7 * math.sin(a), -0.5), 0.16, party.BUNT[i], 1, mob)
    _gitterbett(0.0 if aktion != "stolz" else 1.7, 5.4)
    if aktion == "stolz":
        t_ = F.figur(name="mom", pos=(-0.6, 3.0, 0), ausdruck="froh", **leute.TANTE)
        b = leute.baby()

        def posieren(t):
            t_.zuruecksetzen()
            B.leben(t_, t, 0.3)
            hoch = B.weich(t, 0.3, 0.6)
            for i in (0, 1):
                B.arm(t_, i, (0.15, -1.0, -1.0 + 0.30 * hoch), (-0.12, -1.0, -0.6 + 0.4 * hoch))
            b.zuruecksetzen()
            b.wurzel.location = (-0.6, 1.62, 0.35 + 0.42 * hoch + 0.06 * abs(B.welle(t, 1.0)))
            for i in (0, 1):
                B.arm(b, i, (0.9, -0.1, 0.1))
                b.hueften[i].rotation_euler.x += 0.15 * B.welle(t, 1.0, i * math.pi)
            B.blinzeln(b, t, 0.7)
            mob.rotation_euler.z = t * 0.5
        return S.Szene((-0.2, -6.4, 3.5), 36, (1.49, 0, 0), posieren, 3.0)
    b = leute.baby(pos=(0, 5.25, 0.95))
    netze = tassennetz()
    rnd = random.Random(62)
    lose = []
    if aktion == "tassen":
        for i in range(74):
            x, y = rnd.uniform(-1.38, 1.38), rnd.uniform(4.75, 6.0)
            if abs(x) < 0.52 and y < 5.6:
                continue
            formen.kopie(netze, (x, y, 1.08 + rnd.uniform(0, 0.62)), (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(-1.2, 1.2)), 0.95)
        for i in range(46):
            x = rnd.choice((-1, 1)) * rnd.uniform(1.0, 3.6)
            formen.kopie(netze, (x, rnd.uniform(2.6, 4.2), 0.02), (0, 0, rnd.uniform(-1.0, 1.0)), rnd.uniform(1.0, 1.3))
        for i in range(16):
            lose.append((formen.kopie(netze, name="fallend"), rnd.uniform(-1.3, 1.3), rnd.uniform(4.8, 5.9), i * 0.11, rnd.uniform(-3, 3)))
    MEHR, WORT = 1.0, 0.9

    def posieren(t):
        b.zuruecksetzen()
        B.sitzen(b, 0.10)
        b.wurzel.location.z = 0.95 + (0.42 if aktion == "tassen" else 0.12)
        B.blinzeln(b, t, 0.9)
        mob.rotation_euler.z = t * 0.5
        if aktion == "baby":
            luft = B.weich(t, WORT - 0.5, WORT - 0.1)
            b.wurzel.scale.z *= 1 + 0.06 * luft * (1 - B.weich(t, WORT, WORT + 0.15))
            B.glotzen(b, 0.5 * luft)
        for o, x, y, ab, dreh in lose:
            r = t - MEHR - ab
            o.hide_render = r <= 0
            z, tl = B.fallen(max(0, r), 7.2, 1.55)
            o.location = (x, y, z)
            o.rotation_euler = (dreh * min(max(r, 0), tl) * 1.3, dreh * min(max(r, 0), tl), dreh)

    nah = aktion == "baby"
    return S.Szene((0, 0.2 if nah else -4.2, 2.6 if nah else 3.6), 36, (1.52 if nah else 1.44, 0, 0), posieren, 3.0,
                   dict(wort=WORT) if nah else dict(mehr=MEHR))


# ------------------------------------------------------------ Rathaus
def rathaus(aktion="bestellung"):
    """bestellung  1962: der Buergermeister tippt EINE Tasse, bei "null" eine
                   Null zu viel, bei "kopf" schlaeft er auf der Null ein und die
                   Zahl auf dem Schild laeuft los. Gus will vorn sein Geld zurueck
       pizza       das Pizzastueck von 1994 auf dem Sockel, mit Briefkasten"""
    S._leer(S.RAUMLICHT)
    wand = (0.86, 0.52, 0.46, 1) if aktion == "bestellung" else (0.66, 0.78, 0.94, 1)
    S._waende(12, 9, 7.6, wand, seed=18)
    L.fliesenboden(12, 9, a=(0.96, 0.93, 0.86, 1), b=(0.62, 0.60, 0.66, 1), seed=18, kachel=1.3, vorn=-7.0)
    for x in (-4.2, 4.2):
        F.klotz("saeule", (x, 7.8, 3.8), (0.42, 0.42, 3.8), (0.98, 0.96, 0.92, 1), bevel=0.12)
        F.klotz("saeulenfuss", (x, 7.8, 0.25), (0.62, 0.62, 0.25), (0.98, 0.96, 0.92, 1), bevel=0.05)
    R.deckenlampe(x=-2.7, y=4.4, z=6.8, an=True)
    R.deckenlampe(x=2.7, y=4.4, z=6.8, an=True)
    if aktion == "pizza":
        return _pizza()
    F.klotz("schreibtisch", (0.3, 5.0, 0.85), (2.4, 0.8, 0.85), R.HOLZ, bevel=0.05)
    F.klotz("schreibtischplatte", (0.3, 4.95, 1.75), (2.55, 0.95, 0.07), R.HOLZ_HELL, bevel=0.03)
    m = leute.buergermeister(pos=(0.3, 6.35, 0), ausdruck="froh")
    F.klotz("tastatur", (0.3, 4.75, 1.92), (1.05, 0.48, 0.10), (0.36, 0.42, 0.52, 1), bevel=0.04)
    tasten = []
    for i in range(10):
        x, y = 0.3 + (i % 5 - 2) * 0.38, 4.95 - (i // 5) * 0.38
        tasten.append(F.klotz("taste", (x, y, 2.05), (0.15, 0.15, 0.05), (0.98, 0.96, 0.90, 1) if i != 7 else (0.95, 0.26, 0.24, 1), bevel=0.03))
    F.beweglich(tasten)
    # Anzeige vorn am Schreibtisch, sie zaehlt die Nullen mit
    F.klotz("anzeige", (0.3, 4.13, 0.95), (2.1, 0.05, 0.42), (0.10, 0.14, 0.12, 1), bevel=0.04)
    ziffern = [formen.text("4" if i == 0 else "0", (0, 4.05, 0.95), 0.58, (0.45, 1.0, 0.56, 1)) for i in range(8)]
    eins = formen.text("1", (0.3, 4.05, 0.95), 0.58, (0.45, 1.0, 0.56, 1))
    gus = G.bauen(pos=(-2.2, 2.9, 0), tun="lurking", drehung=0.75 + math.pi * 0.25)
    tas = S.tasse(s=1.2)
    formen.kopie  # Gus' Tasse steht nur in seiner Hand
    tas.parent = gus.ellenbogen[1]
    tas.location = (0, -0.1, -1.0)
    tas.rotation_euler = (1.57, 0, 0)
    NULL, KOPF = 1.0, 1.7

    def posieren(t):
        m.zuruecksetzen()
        B.leben(m, t, 0.4)
        k = B.weich(t, KOPF, KOPF + 0.16)
        if t < NULL + 0.3:
            for i in (0, 1):
                B.arm(m, i, (0.2, -0.8, -0.5), (-0.25, -0.9, -0.25 + 0.3 * max(0, B.welle(t, 3.0, i * math.pi))))
        # Nickt ein und knallt mit dem Gesicht auf die Taste
        muede = B.weich(t, NULL + 0.25, KOPF - 0.05)
        m.kopf.rotation_euler.x += 0.35 * muede * (1 - k)
        for g_ in m.augen:
            g_.scale.z *= 1 - 0.85 * max(muede, k)
        m.wurzel.rotation_euler.x += 0.42 * k
        m.wurzel.location.z -= 0.30 * k
        m.kopf.rotation_euler.y += 1.15 * k          # Backe auf der Taste, Gesicht zu uns
        m.kopf.location.z -= 0.25 * k
        if k >= 1:
            m.wurzel.scale.z *= 1 + 0.015 * B.welle(t, 0.5)
        tasten[7].location.z = 2.05 - 0.05 * max(k, B.weich(t, NULL - 0.06, NULL) - B.weich(t, NULL + 0.06, NULL + 0.12))
        # Stellen: erst "1", dann "10", ab dem Kopf laufen sie
        n = 1 if t < NULL else 2 if t < KOPF else min(7, 3 + int((t - KOPF) / 0.16))
        voll = n == 7            # beim Einrasten steht da 4000000, wie im Skript
        eins.hide_render = eins.hide_viewport = voll
        eins.location.x = 0.3 - (n - 1) * 0.24
        for i, o in enumerate(ziffern):
            o.hide_render = o.hide_viewport = (i == 0 and not voll) or i >= n
            o.location.x = 0.3 + (i - (n - 1) / 2) * 0.48
        gus.zuruecksetzen()
        B.leben(gus, t, 1.2)
        B.arm(gus, 1, (0.3, -0.7, 0.1), (0.0, -0.9, 0.5))
        B.huepfen(gus, t, 2.0, 0.15)
        B.faust(gus, t, 0, 0.8)

    return S.Szene((-0.2, -6.6, 4.4), 36, (1.42, 0, 0), posieren, 3.8, dict(null=NULL, kopf=KOPF))


def pizzastueck(loc=(0, 0, 0), eltern=None, s=1.0, breite=0.75):
    h = F.leer("pizzastueck", loc, eltern)
    formen.prisma("pizzateig", formen.keil(1.0, breite), 0, 0.07, (0.92, 0.70, 0.38, 1), h, 0.02)
    formen.prisma("kaese", [(x * 0.90, y * 0.90 - 0.02) for x, y in formen.keil(1.0, breite * 0.92)], 0.07, 0.11, (1.0, 0.80, 0.26, 1), h, 0.015)
    for i in range(5):
        a = -math.pi / 2 + breite * (i / 4 - 0.5) * 0.93
        F.kugel("kruste", (0.98 * math.cos(a), 0.98 * math.sin(a), 0.07), 0.115, (0.80, 0.52, 0.24, 1), 3, h)
    for x, y in ((-0.10, -0.62), (0.13, -0.76), (0.02, -0.40)):
        formen.prisma("salami", [(x + 0.085 * p, y + 0.085 * q) for p, q in formen.scheibe(1.0, 12)], 0.11, 0.135, (0.84, 0.22, 0.18, 1), h, 0.008)
    h.scale = (s, s, s)
    return h


def _pizza():
    marmor = (0.98, 0.96, 0.92, 1)
    for i, b in enumerate((1.7, 1.35, 1.0)):
        F.klotz("stufe", (0, 5.6, 0.14 + i * 0.28), (b, b * 0.8, 0.14), marmor, bevel=0.03)
    F.klotz("sockel", (0, 5.6, 1.75), (0.72, 0.60, 0.95), marmor, bevel=0.05)
    F.klotz("sockelplatte", (0, 5.6, 2.76), (0.90, 0.76, 0.08), (0.98, 0.76, 0.22, 1), bevel=0.03)
    p = pizzastueck((0, 5.6, 4.0), s=1.25)
    # Glashaube, nur die Kanten
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("haubenkante", (sx * 0.84, 5.6 + sy * 0.68, 3.95), (0.025, 0.025, 1.12), (0.80, 0.94, 1.0, 1), bevel=0)
    for z in (2.86, 5.07):
        for sx in (-1, 1):
            F.klotz("haubenkante", (sx * 0.84, 5.6, z), (0.025, 0.68, 0.025), (0.80, 0.94, 1.0, 1), bevel=0)
            F.klotz("haubenkante", (0, 5.6 + sx * 0.68, z), (0.84, 0.025, 0.025), (0.80, 0.94, 1.0, 1), bevel=0)
    formen.text("1994", (0, 4.98, 1.95), 0.44, (0.62, 0.46, 0.16, 1))
    # Briefkasten, eindeutig bewohnt
    F.klotz("briefkastenpfahl", (1.75, 4.4, 0.8), (0.07, 0.07, 0.8), R.HOLZ, bevel=0.02)
    F.klotz("briefkasten", (1.75, 4.4, 1.85), (0.36, 0.52, 0.28), (0.26, 0.50, 0.86, 1), bevel=0.12)
    F.klotz("briefschlitz", (1.75, 3.87, 1.95), (0.22, 0.02, 0.03), (0.10, 0.12, 0.2, 1), bevel=0)
    fahne = F.leer("fahne", (2.14, 4.4, 1.9))
    F.klotz("fahne", (0.02, 0, 0.28), (0.02, 0.04, 0.28), (0.92, 0.22, 0.20, 1), bevel=0, eltern=fahne)
    F.klotz("fahne", (0.02, 0.12, 0.48), (0.02, 0.15, 0.10), (0.92, 0.22, 0.20, 1), bevel=0, eltern=fahne)
    for i in range(4):
        F.klotz("brief", (1.75 + (i - 1.5) * 0.09, 3.80 - i * 0.02, 2.0 + 0.03 * i), (0.20, 0.012, 0.13), (0.98, 0.95, 0.88, 1), bevel=0, rot=(-0.5, 0.2 * (i - 1.5), 0))
    for x in (-1.75, 1.75):
        F.klotz("kordelpfosten", (x, 2.9, 0.75), (0.06, 0.06, 0.75), R.MESSING, bevel=0.02)
        F.kugel("kordelkopf", (x, 2.9, 1.56), 0.12, R.MESSING)
    F.klotz("kordel", (0, 2.9, 1.25), (1.7, 0.05, 0.05), (0.82, 0.14, 0.24, 1), bevel=0.02)
    R.lichtquelle((0, 3.4, 5.6), 240, (1.0, 0.90, 0.66))
    fliegen = [F.kugel("fliege", (0, 0, 0), 0.045, (0.1, 0.1, 0.12, 1)) for _ in range(2)]

    def posieren(t):
        p.rotation_euler = (1.25, 0, 0.35 * B.welle(t, 0.25))
        p.location.z = 4.35 + 0.06 * B.welle(t, 0.5)
        fahne.rotation_euler.x = 1.2 * (1 - B.weich(t, 0.6, 0.8))
        for i, o in enumerate(fliegen):
            o.location = (0.6 * B.welle(t, 0.7 + i * 0.2, i * 2), 4.6 + 0.2 * B.welle(t, 0.5, i), 4.4 + 0.5 * B.welle(t, 1.1, i * 3))
    return S.Szene((0.2, -4.6, 3.7), 36, (1.49, 0, 0), posieren, 3.0)
