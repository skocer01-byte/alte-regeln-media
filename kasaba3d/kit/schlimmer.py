"""Folge 14: es koennte schlimmer sein. Linda nimmt das als Bestellung."""
import random
from regie import *
import formen, party, besprechung, klasse, lava, anrufe, kueche as KU

ROTREGEN = (0.90, 0.20, 0.12, 1)
PAPIER = (1, 1, 0.96, 1)


def _schirm(eltern=None):
    """Gus' neuer Regenschirm. setzen(auf, um): 0 zu, 1 aufgespannt; um=1
    nach oben umgeklappt."""
    h = F.leer("regenschirm", (0, 0, 0), eltern)
    F.klotz("schirmstock", (0, 0, 0.9), (0.035, 0.035, 0.9), R.HOLZ, bevel=0.01, eltern=h)
    F.klotz("schirmgriff", (0.08, 0, 0.0), (0.11, 0.04, 0.04), R.HOLZ, bevel=0.02, eltern=h)
    k = F.leer("schirmkrone", (0, 0, 1.55), h)
    for i in range(8):
        a = i * math.tau / 8
        b = F.leer("segment", (0, 0, 0), k, rot=(0, 0, a))
        formen.prisma("bahn", [(0, 0), (-0.50, -1.22), (0, -1.32), (0.50, -1.22)], 0, 0.05, ((0.96, 0.30, 0.34, 1), (1, 1, 1, 1))[i % 2], b, 0.01)

    def setzen(auf=1.0, um=0.0):
        for b in k.children:
            b.rotation_euler.x = B.misch(1.45, 0.42, auf) - 1.35 * um
    setzen()
    return h, setzen


def schule(aktion="dach"):
    """dach   der Wal liegt auf dem Schuldach und spritzt
    faellt  bei "faellt" kracht er aufs Dach, Gus steht genau darunter, bei
            "klappt" klappt sein Schirm um
    frei    danach: Dach leer, nur eine Delle"""
    D.tag(seed=35)
    wand = (0.99, 0.72, 0.42, 1)
    F.klotz("schule", (0, 11.0, 2.7), (5.4, 2.4, 2.7), wand, bevel=0.03)
    F.klotz("schuldach", (0, 11.0, 5.5), (5.7, 2.7, 0.18), (0.80, 0.34, 0.30, 1), bevel=0.04)
    F.klotz("eingang", (0, 8.5, 1.5), (1.25, 0.15, 1.5), R.HOLZ, bevel=0.03)
    F.klotz("tuer", (0, 8.33, 1.4), (1.0, 0.05, 1.35), (0.30, 0.56, 0.80, 1), bevel=0.03)
    F.klotz("tuerspalt", (0, 8.27, 1.4), (0.03, 0.03, 1.35), R.HOLZ, bevel=0)
    F.klotz("schulschild", (0, 8.45, 4.2), (1.7, 0.08, 0.46), (1, 1, 1, 1), bevel=0.05)
    formen.text("SCHOOL", (0, 8.34, 4.2), 0.66, (0.80, 0.22, 0.22, 1))
    for x in (-4.1, -2.5, 2.5, 4.1):
        for z in (1.6, 3.6):
            F.klotz("schulfenster", (x, 8.55, z), (0.58, 0.06, 0.62), (1, 1, 1, 1), bevel=0.02)
            F.klotz("schulscheibe", (x, 8.48, z), (0.48, 0.04, 0.52), (0.55, 0.80, 0.98, 1), bevel=0)
    for x in (-8.5, 8.5):
        R.haus(x, 13, b=2.2, h=6.0, tiefe=1.6, reihen=3, seed=int(x), wand=party.BUNT[x > 0], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    if aktion == "frei":
        def posieren(t):
            pass
        for i in range(5):
            F.klotz("delle", (-1.5 + i * 0.75, 9.6, 5.70), (0.3, 0.5, 0.02), (0.60, 0.24, 0.22, 1), bevel=0)
        return Szene(*kam(0, -9.5, 4.6, 1.51, 34), posieren, 2.0)
    w = X.Wal((0.45, 10.2, 5.65), s=1.12)
    FA, KL = 0.5, 1.05
    g, sch, stellen = None, None, None
    st = []
    if aktion == "faellt":
        g = G.bauen(pos=(0.2, 6.2, 0), tun="lurking", drehung=0)
        sch, stellen = _schirm(g.wurzel)
        rnd = random.Random(2)
        st = [(F.klotz("dachziegel", (0, 0, 0), (0.2, 0.14, 0.05), (0.80, 0.34, 0.30, 1), bevel=0.02), rnd.uniform(-1, 1), rnd.uniform(0.3, 1), rnd.uniform(-1, 1)) for _ in range(18)]
    k = (kam(0, -9.5, 4.9, 1.53, 34))

    def posieren(t):
        w.leben(t)
        if aktion == "dach":
            w.spritzen(t, 1)
            w.wurzel.location.z = 5.65 + 0.06 * abs(B.welle(t, 0.5))
            return
        r = t - FA
        a = B.weich(r, 0, 0.35) ** 2 if r > 0 else 0.0
        w.spritzen(t, B.weich(t, FA + 1.0, FA + 1.2))
        nach = math.exp(-max(0, r - 0.35) * 5) * (r > 0.35)
        w.wurzel.location.z = B.misch(17, 5.6, a) + 0.5 * abs(math.sin(max(0, r - 0.35) * 9)) * nach
        w.wurzel.scale = (1.12 * (1 + 0.12 * nach), 1.12, 1.12 * (1 - 0.16 * nach))
        g.zuruecksetzen()
        B.leben(g, t)
        B.arm(g, 1, (0.15, -0.7, -0.15), (-0.1, -0.5, 1.0))
        um = B.weich(t, KL, KL + 0.08)
        stellen(1, um)
        sch.location = (0.35, -0.72, 2.75)
        if t < KL:
            g.kopf.rotation_euler.x -= 0.10
        B.glotzen(g, um)
        g.wurzel.location.z += 0.22 * math.sin(PI * B.weich(t, FA + 0.33, FA + 0.6))
        for o, x, z, y in st:
            q = t - FA - 0.33
            o.hide_render = o.hide_viewport = not 0 <= q < 1.4
            q = max(0.0, q)
            o.location = (x * (2.2 + 3.0 * q), 8.2 - 2.0 * q * abs(y), 5.4 + 4.0 * z * q - 7 * q * q)
            o.rotation_euler = (q * 7 * x, q * 6 * y, 0)
    return Szene(*k, posieren, 3.0, dict(faellt=FA, klappt=KL) if aktion == "faellt" else None)


GRUPPE = [("nachbar", -1.75, 3.0, 0.15), ("nachbarin", 0.0, 2.5, 0.0), ("nachbar2", 1.75, 3.0, -0.15), ("nachbarin2", -2.5, 5.2, 0.2), ("papa", -0.85, 5.0, 0.05),
          ("oma", 0.95, 5.0, -0.05), ("nachbar3", 2.6, 5.2, -0.2)]


def strasse14(aktion="suppe"):
    """mund     einer setzt an, bei "zu" halten ihm zehn Haende den Mund zu
    suppe    alle bruellen gleichzeitig (SOUP), Gus spannt bei "schirm" hinten
             stolz seinen Schirm auf
    tassen   der Boden glueht, Tassen marschieren ueber die Moebel
    schreien alle rennen schreiend durcheinander
    regen    roter Regen, alle halten Schuesseln hoch
    salz     Oma probiert, bei "schaut" schaut sie streng nach oben (grandma)"""
    M = None
    k = kam(0, -5.6, 3.9, 1.47, 35)
    if aktion == "tassen":
        glut = lava._szenerie(5)
        X.sofa((-1.9, 4.2, 0.1), 0.1, (0.44, 0.50, 0.90, 1))
        hoehen = []
        for i, (x, y, h) in enumerate(((-2.9, 1.4, 1.0), (-1.3, 1.7, 1.2), (0.3, 1.9, 1.0), (1.8, 2.2, 1.3), (3.2, 2.6, 1.1))):
            lava._kommode(x, y, h, party.BUNT[i], 0.72)
        F.klotz("planke", (0.1, 1.95, 1.36), (4.2, 0.35, 0.05), R.HOLZ_HELL, bevel=0.02, rot=(0, 0, 0.19))
        me = [klasse.tassennetz(1.25, c) for c in ((0.98, 0.97, 0.94, 1), party.BUNT[0], party.BUNT[1], party.BUNT[2])]
        ts = [formen.kopie(me[i % 4], name="tasse") for i in range(16)]
        F.beweglich(ts)

        def posieren(t):
            glut(t, 1)
            for i, o in enumerate(ts):
                hinten = i >= 9
                u = ((i % 9) * 0.95 + t * 1.15) % 8.2 - 4.1
                hop = abs(B.welle(t, 1.5, 0))
                if hinten:
                    u = ((i - 9) * 0.55 + t * 0.9) % 3.0 - 3.3
                    o.location = (u, 3.9 + 0.1 * u, 1.05 + 0.25 * hop)
                else:
                    o.location = (u, 1.95 + 0.19 * u, 1.42 + 0.28 * hop)
                o.rotation_euler = (0, 0.16 * B.welle(t, 0.75), 0.2)
        return Szene(*kam(0, -4.6, 3.9, 1.42, 35), posieren, 3.0)
    suppe = aktion in ("regen", "salz")
    if suppe:
        D.tag(himmel=(1.0, 0.72, 0.60, 1), licht=((1.0, 0.86, 0.80, 1), 0.75), seed=36)
    else:
        D.tag(seed=36)
    D.hausreihe(seed=9)
    if aktion == "mund":
        f = P("nachbar", 0, 3.0, 0, "froh")
        M = dict(zu=1.1)
        rnd = random.Random(7)
        ha = []
        toene = ("hell", "mittel", "dunkel", "warm")
        for i in range(10):
            a = [-0.35, 0.1, 0.5, 2.65, 3.05, 3.5, 4.0, 5.3, 4.45, 4.9][i]
            h = F.leer("haltearm")
            F.klotz("haltehand", (0.0, 0, 0), (0.30, 0.16, 0.24), F.HAUT[toene[i % 4]], bevel=0.08, eltern=h)
            F.klotz("halteaermel", (1.55, 0.0, 0), (1.3, 0.17, 0.20), party.BUNT[i % 5], bevel=0.06, eltern=h)
            ha.append((h, a, 0.16 * math.cos(i * 2.2), 0.13 * math.sin(i * 1.7), 0.10 * (i % 3)))

        def posieren(t):
            ruhe([f], t)
            r = t - M["zu"]
            B.arm(f, 1, (0.4, -0.7, 0.1), (0.1, -0.5, 1.0), B.weich(t, 0.2, 0.4) * (1 - B.weich(r, 0, 0.1)))
            B.reden(f, t, 0.8 * (r < 0))
            B.glotzen(f, B.weich(r, 0, 0.1))
            for i, (h, a, dx, dz, dy) in enumerate(ha):
                w = B.weich(r, -0.15 + 0.015 * i, 0.02 + 0.015 * i)
                d = 5.0 * (1 - w)
                h.location = (dx * 1.6 + d * math.cos(a), 1.95 - dy, 3.02 + dz + d * math.sin(a))
                h.rotation_euler = (0, -a, 0)
        return Szene(*kam(0, -2.6, 3.6, 1.53, 36), posieren, 2.4, M)
    if aktion == "salz":
        o = P("oma", 0, 2.7, 0, "platt")
        s = F.leer("schuessel", (0, -0.95, 1.55), o.wurzel)
        _schuessel(s)
        lo = F.leer("loeffel")
        F.klotz("loeffelstiel", (0, 0, 0), (0.03, 0.34, 0.02), (0.85, 0.86, 0.92, 1), bevel=0.01, eltern=lo)
        F.klotz("loeffelkelle", (0, 0.42, 0), (0.12, 0.13, 0.03), (0.85, 0.86, 0.92, 1), bevel=0.02, eltern=lo)
        re = X.regen((0, 3.2), r=4.0, hoehe=7.5, farbe=ROTREGEN, n=120, wolke=False)[1]
        M = dict(schaut=1.3)

        def posieren(t):
            re(t, 1)
            ruhe([o], t)
            w = B.weich(t, 0.2, 0.5) * (1 - B.weich(t, M["schaut"] - 0.2, M["schaut"]))
            B.arm(o, 0, (0.15, -0.75, -0.5), (-0.2, -1.0, 0.1))
            B.arm(o, 1, (0.3, -0.75, -0.35 + 0.35 * w), (-0.45, -0.75, 0.2 + 0.5 * w))
            p = hand(o, 1)
            lo.location = (p.x - 0.05, p.y - 0.05, p.z + 0.1)
            lo.rotation_euler = (0.25, 0, 0.5)
            v = B.weich(t, M["schaut"], M["schaut"] + 0.25)
            o.kopf.rotation_euler.x -= 0.42 * v
            B.reden(o, t, 0.5 * (0.6 < t < 1.1))
            for g in o.augen:
                g.scale.z *= 1 - 0.35 * v
        return Szene(*kam(0, -3.6, 3.6, 1.50, 35), posieren, 2.5, M)
    fs = [P(n, x, y, d, "froh" if suppe else "schreck" if aktion == "schreien" else "neutral") for n, x, y, d in GRUPPE]
    g = None
    if aktion == "suppe":
        g = G.bauen(pos=(1.0, 8.0, 1.0), tun="lurking", drehung=0)
        F.klotz("stufe", (1.0, 8.0, 0.5), (0.7, 0.5, 0.5), (0.78, 0.74, 0.70, 1), bevel=0.03)
        sch, stellen = _schirm(g.wurzel)
        M = dict(schirm=0.9)
    if aktion == "regen":
        re = X.regen((0, 4.0), r=4.6, hoehe=8.0, farbe=ROTREGEN, n=190, wolke=False)[1]
        sl = []
        for f in fs:
            s = F.leer("schuessel", (0, -0.15, 4.24), f.wurzel)
            _schuessel(s)
            sl.append(s)

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            if aktion == "suppe":
                w = B.weich(t, 0.15, 0.25)
                B.bruellen(f, t, w * (0.85 + 0.15 * B.welle(t, 3, i)))
                beide(f, (0.5, -0.6, 0.6), (0.0, -0.3, 1.0), w)
                f.wurzel.location.z += 0.16 * abs(B.welle(t, 1.8)) * w
                f.kopf.rotation_euler.x -= 0.16 * w
            elif aktion == "schreien":
                s = (-1) ** i
                x = ((-3.6 + 4.8 * t * (0.85 + 0.06 * i) + i * 1.25) % 8.0) - 4.0
                f.wurzel.location.x = x * s
                f.wurzel.location.y = (1.7, 2.7, 3.7, 4.6, 5.4, 6.2, 2.2)[i]
                f.wurzel.rotation_euler.z = s * 1.15
                B.gehen(f, t + i * 0.13, 3.3, arme=(False, False))
                beide(f, (0.55, -0.1, 1.0), (0.5 * B.welle(t, 3.4, i), 0, 1.0))
                B.bruellen(f, t, 1)
            else:
                beide(f, (0.45, -0.15, 1.0), (-0.35, 0.0, 1.0))
                f.kopf.rotation_euler.x -= 0.12
                f.wurzel.location.z += 0.12 * abs(B.welle(t, 1.5, i * 0.7))
        if aktion == "regen":
            re(t, 1)
        if g:
            g.zuruecksetzen()
            B.leben(g, t)
            B.arm(g, 1, (0.15, -0.7, -0.15), (-0.1, -0.5, 1.0))
            sch.location = (0.35, -0.72, 2.75)
            a = B.weich(t, M["schirm"], M["schirm"] + 0.18)
            stellen(a, 0)
            g.kopf.rotation_euler.x -= 0.12 * a
    return Szene(*(kam(0, -6.6, 4.6, 1.46, 35) if aktion == "regen" else k), posieren, 3.0, M)


def _schuessel(h, c=(0.36, 0.62, 0.92, 1)):
    formen.prisma("schuesselboden", formen.scheibe(0.32, 16), 0, 0.12, c, h, 0.02)
    formen.prisma("schuesselrand", formen.scheibe(0.52, 16), 0.12, 0.34, c, h, 0.03)
    formen.prisma("suppe", formen.scheibe(0.45, 16), 0.34, 0.355, (0.92, 0.28, 0.14, 1), h, 0)


def wetter():
    """Der Wettermann steht vor der Karte und schwitzt. Sagt nichts."""
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.4, (0.50, 0.62, 0.90, 1), seed=15)
    L.fliesenboden(13, 9, a=(0.90, 0.92, 0.96, 1), b=(0.62, 0.70, 0.88, 1), seed=15, kachel=1.2, vorn=-7.0)
    R.deckenlampe(x=-2.8, y=4.6, z=6.6, an=True)
    R.deckenlampe(x=2.8, y=4.6, z=6.6, an=True)
    F.klotz("kartenrahmen", (-0.3, 8.6, 4.1), (2.7, 0.06, 2.1), (1, 1, 1, 1), bevel=0.04)
    F.klotz("karte", (-0.3, 8.52, 4.1), (2.55, 0.03, 1.95), (0.42, 0.76, 0.98, 1), bevel=0)
    for x, z, b, h in ((-1.0, 4.4, 1.1, 0.9), (0.4, 3.7, 1.2, 0.7), (-0.3, 4.0, 1.0, 1.1), (1.1, 4.9, 0.5, 0.4)):
        F.klotz("land", (x, 8.47, z), (b, 0.02, h), (0.48, 0.80, 0.40, 1), bevel=0.0)
    for x, z in ((-1.5, 4.9), (0.9, 4.0), (-0.5, 3.3)):
        F.kugel("sonne", (x, 8.40, z), 0.27, (1.0, 0.82, 0.2, 1), 3, glut=0.5).scale.y = 0.1
        for i in range(8):
            a = i * math.tau / 8
            F.klotz("strahl", (x + 0.40 * math.cos(a), 8.40, z + 0.40 * math.sin(a)), (0.08, 0.02, 0.025), (1.0, 0.82, 0.2, 1), bevel=0, rot=(0, -a, 0), glut=0.5)
    formen.text("?", (1.5, 8.38, 4.9), 0.8, (0.9, 0.2, 0.2, 1))
    f = P("nachbar2", 1.1, 4.3, -0.15, "schreck", hemd=(0.22, 0.30, 0.52, 1), hose=(0.18, 0.22, 0.36, 1))
    F.klotz("hemdbrust", (0, -0.325, 2.3), (0.15, 0.02, 0.38), (1, 1, 1, 1), bevel=0.01, eltern=f.wurzel)
    F.klotz("schlips", (0, -0.35, 2.25), (0.06, 0.02, 0.32), (0.9, 0.24, 0.24, 1), bevel=0.01, eltern=f.wurzel)
    F.klotz("zeigestock", (0, -0.1, -1.5), (0.025, 0.025, 0.85), R.HOLZ, bevel=0, eltern=f.ellenbogen[0])
    tr = [(F.kugel("schweiss", (0, 0, 0), 0.08, (0.44, 0.78, 1.0, 1), 2, f.kopf), (-0.62, -0.3, 0.05, 0.38, 0.64)[i % 5], i * 0.137) for i in range(15)]

    def posieren(t):
        ruhe([f], t)
        B.arm(f, 0, (0.9, 0.35, 0.25 + 0.05 * B.welle(t, 7)))
        B.glotzen(f, 0.5)
        f.wurzel.location.x += 0.02 * B.welle(t, 9)
        B.kopf_drehen(f, 0.35 * B.welle(t, 0.6))
        for o, x, ph in tr:
            a = (t * 0.75 + ph) % 1.0
            o.location = (x * (1 + 0.15 * a), -0.74, 0.62 - 1.5 * a)
            o.scale = (0.8, 0.8, 1.4)
    return Szene(*kam(0.1, -3.2, 3.8, 1.53, 35), posieren, 2.5)


def badewanne():
    """Der Versicherungsmann schlaeft mit zwei Helmen in der Badewanne."""
    S._leer(S.RAUMLICHT)
    S._waende(10, 9, 7.2, (0.62, 0.88, 0.90, 1), seed=17)
    L.fliesenboden(10, 9, a=(0.96, 0.97, 1.0, 1), b=(0.50, 0.76, 0.84, 1), seed=17, kachel=0.9, vorn=-6.0)
    R.deckenlampe(x=-2.4, y=4.6, z=6.3, an=True)
    R.deckenlampe(x=2.4, y=4.6, z=6.3, an=True)
    for iz in range(4):
        for ix in range(14):
            F.klotz("wandfliese", (-6.2 + ix * 0.95, 8.70, 0.9 + iz * 0.95), (0.45, 0.03, 0.45), ((0.98, 0.99, 1, 1), (0.84, 0.95, 0.97, 1))[(ix + iz) % 2], bevel=0.02)
    weiss = (0.98, 0.98, 1.0, 1)
    F.klotz("wannevorn", (0, 3.0, 1.0), (2.35, 0.14, 0.85), weiss, bevel=0.10)
    F.klotz("wannehinten", (0, 5.0, 1.0), (2.35, 0.14, 0.85), weiss, bevel=0.10)
    for sx in (-1, 1):
        F.klotz("wanneseite", (sx * 2.3, 4.0, 1.0), (0.14, 1.1, 0.85), weiss, bevel=0.10)
        F.klotz("wannenfuss", (sx * 1.8, 3.0, 0.1), (0.2, 0.25, 0.14), R.MESSING, bevel=0.06)
    F.klotz("hahn", (1.9, 5.0, 2.3), (0.09, 0.09, 0.5), R.MESSING, bevel=0.03)
    F.klotz("auslauf", (1.9, 4.7, 2.75), (0.09, 0.35, 0.08), R.MESSING, bevel=0.03)
    rnd = random.Random(3)
    for i in range(46):
        F.kugel("schaum", (rnd.uniform(-2.0, 2.0), rnd.uniform(3.2, 4.8), 1.55 + rnd.uniform(0, 0.25)), rnd.uniform(0.18, 0.42), (0.97, 0.99, 1.0, 1), 2)
    f = P("nachbar3", -0.2, 4.2, 0, "platt", z=-0.55, hemd=(0.36, 0.48, 0.72, 1))
    F.klotz("schwimmweste", (0, -0.34, 2.2), (0.46, 0.06, 0.42), (1.0, 0.52, 0.14, 1), bevel=0.05, eltern=f.wurzel)
    for i, (c, s, z) in enumerate((((0.92, 0.24, 0.22, 1), 1.0, 0.62), ((1.0, 0.80, 0.20, 1), 1.12, 1.02))):
        F.kugel("helm", (0, 0, z), 0.98 * s, c, 3, f.kopf).scale = (0.98 * s, 0.90 * s, 0.52 * s)
        F.klotz("helmrand", (0, -0.05, z), (1.0 * s, 0.92 * s, 0.07), c, bevel=0.03, eltern=f.kopf)
        F.klotz("helmstreif", (0, 0, z + 0.27 * s), (0.10, 0.80 * s, 0.27 * s), (1, 1, 1, 1), bevel=0.05, eltern=f.kopf)
    F.klotz("kinnriemen", (0, -0.02, -0.15), (0.80, 0.10, 0.60), (0.16, 0.16, 0.20, 1), bevel=0.02, eltern=f.kopf)
    en = F.leer("quietscheente", (1.15, 3.4, 1.85))
    F.klotz("entenleib", (0, 0, 0.12), (0.26, 0.18, 0.14), (1.0, 0.82, 0.22, 1), bevel=0.07, eltern=en)
    F.klotz("entenkopf", (-0.16, 0, 0.36), (0.15, 0.14, 0.14), (1.0, 0.82, 0.22, 1), bevel=0.06, eltern=en)
    F.klotz("entenschnabel", (-0.34, 0, 0.33), (0.08, 0.08, 0.03), (0.98, 0.5, 0.12, 1), bevel=0.01, eltern=en)
    F.klotz("entenhelm", (-0.16, 0, 0.53), (0.17, 0.16, 0.06), (0.92, 0.24, 0.22, 1), bevel=0.04, eltern=en)
    zz = [formen.text("Z", (0, 0, 0), 0.55 + 0.15 * i, (0.20, 0.36, 0.80, 1)) for i in range(3)]

    def posieren(t):
        ruhe([f], t)
        a = B.welle(t, 0.35)
        f.wurzel.location.z += 0.06 * a
        f.kopf.rotation_euler.y += 0.16
        for g in f.augen:
            g.scale.z *= 0.06
        B.bruellen(f, 0, 0.12 + 0.10 * a)
        en.rotation_euler.y = 0.10 * B.welle(t, 0.5)
        for i, o in enumerate(zz):
            k = (t * 0.45 + i / 3) % 1
            o.location = (1.1 + 0.9 * k, 3.6, 3.9 + 1.9 * k)
            o.scale = [max(0.001, math.sin(PI * k))] * 3
    return Szene(*kam(0, -3.6, 3.9, 1.47, 35), posieren, 2.6)


def kueche14(aktion="keks"):
    """keks    der Glueckskeks ist offen, auf dem Zettel steht nichts
    drehen  ab "drehen" drehen sich alle zu Mama
    achsel  Mama zuckt mit den Schultern (mom), alle starren sie an"""
    if aktion == "keks":
        KU.raum()
        c, c2 = (0.95, 0.74, 0.38, 1), (0.86, 0.60, 0.26, 1)
        for sx in (-1, 1):
            h = F.leer("keks", (sx * 1.0, 2.8, KU.OBEN), rot=(0, 0, sx * 0.3))
            formen.prisma("keks", [(0.62 * math.cos(a), 0.62 * math.sin(a)) for a in [PI * i / 12 for i in range(13)]], 0.05, 0.42, c, h, 0.10)
            formen.prisma("keksinnen", [(0.45 * math.cos(a), 0.45 * math.sin(a)) for a in [PI * i / 12 for i in range(13)]], 0.42, 0.46, c2, h, 0.02)
        rnd = random.Random(1)
        for i in range(16):
            F.klotz("kruemel", (rnd.uniform(-1.6, 1.6), rnd.uniform(2.3, 3.3), KU.OBEN + 0.03), (0.05, 0.04, 0.03), c, bevel=0.01, rot=(0, 0, i))
        z = F.leer("zettel")
        F.klotz("zettel", (0, 0, 0), (1.25, 0.01, 0.26), PAPIER, bevel=0, eltern=z)
        ha = F.leer("halter", (0, 0, 0), z)
        for sx in (-1, 1):
            F.klotz("fingerhand", (sx * 1.35, 0.0, -0.16), (0.24, 0.18, 0.22), anrufe.HAUT, bevel=0.08, eltern=ha)
            F.klotz("daumen", (sx * 1.14, -0.14, -0.06), (0.12, 0.06, 0.08), anrufe.HAUT, bevel=0.03, eltern=ha)
            F.klotz("aermel", (sx * 1.75, 0.15, -0.85), (0.22, 0.20, 0.62), leute.SCHWESTER["hemd"], bevel=0.06, eltern=ha, rot=(0, -sx * 0.5, 0))

        def posieren(t):
            a = B.weich(t, 0.1, 0.5)
            dreh = B.weich(t, 1.2, 1.45)
            z.location = (0, 1.9, B.misch(KU.OBEN + 0.4, 3.45, a) + 0.02 * B.welle(t, 1))
            z.rotation_euler = (-0.15, 0.04 * B.welle(t, 0.7), 0.0)
            z.children[0].rotation_euler.x = PI * dreh          # umgedreht: auch leer
        return Szene(*kam(0, -2.8, 4.1, 1.38, 36), posieren, 2.5)
    d = anrufe._kueche()
    d["mom"].wurzel.location.x = 0.45
    d["mom"].grundstellung()
    d["opa"] = X.opa_klein(pos=(2.3, 4.75, 0))
    F.klotz("stuhl", (2.3, 4.95, 0.75), (0.48, 0.42, 0.35), R.HOLZ, bevel=0.03)
    F.klotz("stuhl", (0.45, 4.95, 0.75), (0.48, 0.42, 0.07), R.HOLZ, bevel=0.03)
    DR = 0.5

    def posieren(t):
        KU._sitzen(d, t)
        o, m = d["opa"], d["mom"]
        o.zuruecksetzen()
        B.sitzen(o, 1.12)
        B.leben(o, t, 0.4)
        for i, (f, s) in enumerate(((d["papa"], 1), (d["schwester"], 1), (o, -1))):
            w = B.weich(t, DR + 0.08 * i, DR + 0.25 + 0.08 * i) if aktion == "drehen" else 1.0
            B.kopf_drehen(f, s * 1.1 * w)
            B.glotzen(f, w)
        if aktion == "achsel":
            zucken(m, an_aus(t, 0.3, 1.7))
            m.kopf.rotation_euler.y += 0.14 * an_aus(t, 0.3, 1.7)
    return Szene(*kam(0.2, -4.0, 4.1, 1.43, 35), posieren, 2.5, dict(drehen=DR) if aktion == "drehen" else None)


def montag():
    """Monday ist wieder da und winkt, neben ihm steht Tuesday, ganz grau."""
    besprechung._raum()
    m, d = leute.monday(pos=(-1.05, 3.8, 0), drehung=0.05), X.tuesday(pos=(1.15, 3.9, 0), drehung=-0.05)
    wo = F.leer("wolke", (1.15, 3.9, 6.0))
    for i in range(5):
        F.kugel("grauwolke", ((i - 2) * 0.42, 0, 0.12 * (i % 2)), 0.42, (0.50, 0.52, 0.58, 1), 3, wo)

    def posieren(t):
        ruhe([m], t)
        B.arm(m, 0, (0.7, -0.15, 0.8), (0.45 * B.welle(t, 1.8), -0.1, 1.0))
        B.huepfen(m, t, 1.5, 0.12)
        d.zuruecksetzen()
        B.leben(d, t * 0.5, 2.0)
        d.kopf.rotation_euler.x += 0.16
        d.wurzel.rotation_euler.x += 0.08 + 0.03 * B.welle(t, 0.3)
        B.arm(d, 1, (0.5, -0.6, -0.3), (0.3, -0.5, 0.4 + 0.05 * B.welle(t, 0.5)), an_aus(t, 0.9, 1.7, 0.4))   # winkt fast
        wo.location.x = 1.15 + 0.08 * B.welle(t, 0.3)
    return Szene(*kam(0, -3.6, 3.9, 1.52, 35), posieren, 2.6)


def kevin14():
    """Kevin, zum ersten Mal entsetzt. Bei "weg" faellt ihm das Grinsen runter."""
    wohnzimmer()
    k = K.bauen((0, 2.9, 0))
    F.klotz("router", (1.9, 3.4, 0.55), (0.6, 0.4, 0.55), R.HOLZ_HELL, bevel=0.04)
    F.klotz("kasten", (1.9, 3.3, 1.22), (0.42, 0.24, 0.10), (0.14, 0.15, 0.20, 1), bevel=0.03)
    la = [F.kugel("lampe", (1.65 + 0.17 * i, 3.04, 1.22), 0.045, (0.95, 0.16, 0.12, 1), 2, glut=2.0) for i in range(4)]
    for sx in (-1, 1):
        F.klotz("antenne", (1.9 + sx * 0.3, 3.4, 1.65), (0.03, 0.03, 0.36), (0.14, 0.15, 0.20, 1), bevel=0.01, rot=(0, sx * 0.2, 0))
    W = 0.5

    def posieren(t):
        k.zuruecksetzen()
        B.leben(k, t)
        w = B.weich(t, W, W + 0.1)
        for o in la:
            o.hide_render = o.hide_viewport = B.welle(t, 2) < 0
        beide(k, (0.7, -0.45, 0.35), (-0.55, -0.35, 1.0), w)
        B.glotzen(k, 0.55 * w)
        B.bruellen(k, t, 0.9 * w)
        k.wurzel.location.x += 0.03 * B.welle(t, 10) * w
        k.wurzel.scale.z *= 1 + 0.05 * w
    return Szene(*kam(0.15, -2.8, 3.6, 1.51, 35), posieren, 2.4, dict(weg=W))


# ------------------------------------------------------------ Lindas Buero
def _zettel(x, y, z, dreh=0.0, text="WORSE", eltern=None):
    h = F.leer("zettel", (x, y, z), eltern, rot=(0, 0, dreh))
    F.klotz("zettel", (0, 0, 0), (0.50, 0.36, 0.008), PAPIER, bevel=0, eltern=h)
    formen.text(text, (0, 0, 0.012), 0.26, (0.84, 0.14, 0.16, 1), h, rot=(0, 0, 0))
    return h


def buero(aktion="da"):
    """Keller: ein Stuhl, eine Lampe, eine Linda.
    da        Linda schaut hoch (linda)
    stempelt  bei "stempelt" knallt der Stempel (linda)
    stapel    Zettel mit WORSE stapeln sich immer hoeher
    bilder    die Wand voller Bilder, auf allen ist Linda
    stift     Linda mit Stift, bereit zum Schreiben (linda)
    mappe     Mappe TOMORROW auf dem Tisch, langsam naeher
    kamera    Linda schaut uns an, Stift bereit"""
    bilder = aktion == "bilder"
    S._leer(((0.50, 0.56, 0.86, 1), 0.40 if bilder else 0.20))
    S._waende(9, 9, 7.0, (0.52, 0.62, 0.60, 1), seed=19)
    L.fliesenboden(9, 9, a=(0.66, 0.70, 0.68, 1), b=(0.44, 0.52, 0.52, 1), seed=19, kachel=1.3, vorn=-7.0)
    for x in (-3.4, 3.4):
        F.klotz("aktenschrank", (x, 8.0, 1.9), (0.8, 0.6, 1.9), (0.46, 0.52, 0.50, 1), bevel=0.04)
        for z in (0.7, 1.7, 2.7):
            F.klotz("lade", (x, 7.38, z), (0.68, 0.03, 0.42), (0.56, 0.62, 0.60, 1), bevel=0.02)
            F.klotz("ladengriff", (x, 7.32, z + 0.1), (0.16, 0.03, 0.03), R.MESSING, bevel=0.01)
    if bilder:
        rahmen = []
        for i in range(6):
            x, z = (i % 3 - 1) * 2.0, (5.2, 2.75)[i // 3]
            h = F.leer("lindabild", (x, 8.55, z))
            F.klotz("goldrahmen", (0, 0, 0), (0.88, 0.06, 1.05), (0.95, 0.74, 0.24, 1), bevel=0.05, eltern=h)
            F.klotz("leinwand", (0, -0.07, 0), (0.76, 0.02, 0.93), party.BUNT[i % 5], bevel=0, eltern=h)
            f = X.linda()
            f.wurzel.parent, f.wurzel.location, f.wurzel.scale = h, (0, -0.16, -1.72), (0.50, 0.14, 0.50)
            f.grundstellung()
            ohne_beine([f])
            F.klotz("jahr", (0, -0.20, -0.86), (0.42, 0.03, 0.13), (0.95, 0.74, 0.24, 1), bevel=0.02, eltern=h)
            formen.text(str(1970 + i * 11), (0, -0.25, -0.86), 0.20, (0.3, 0.16, 0.1, 1), h)
            rahmen.append(f)
        F.klotz("titel", (0, 8.6, 6.55), (2.4, 0.05, 0.24), (0.95, 0.74, 0.24, 1), bevel=0.03)
        formen.text("EMPLOYEE OF THE MONTH", (0, 8.52, 6.55), 0.30, (0.3, 0.16, 0.1, 1), breit=4.4)
        for x in (-2, 0, 2):
            R.lichtquelle((x, 5.5, 5.4), 130, (1.0, 0.90, 0.72))

        def posieren(t):
            for i, f in enumerate(rahmen):
                f.zuruecksetzen()
                B.blinzeln(f, t, i * 0.45, 2.0)
        return Szene(*kam(0, -4.4, 4.3, 1.59, 35), posieren, 2.4)
    F.klotz("schreibtisch", (0, 3.9, 0.9), (2.3, 0.85, 0.9), (0.52, 0.40, 0.30, 1), bevel=0.04)
    F.klotz("platte", (0, 3.85, 1.86), (2.45, 0.98, 0.07), (0.66, 0.50, 0.36, 1), bevel=0.03)
    # Schreibtischlampe, die einzige Lichtquelle
    F.klotz("lampenfuss", (-1.75, 4.2, 1.98), (0.28, 0.24, 0.05), (0.20, 0.50, 0.36, 1), bevel=0.02)
    F.klotz("lampenarm", (-1.75, 4.2, 2.65), (0.04, 0.04, 0.65), R.MESSING, bevel=0.01)
    F.klotz("lampenschirm", (-1.55, 4.0, 3.35), (0.46, 0.30, 0.17), (0.20, 0.56, 0.40, 1), bevel=0.08)
    F.klotz("lampenlicht", (-1.55, 4.0, 3.17), (0.38, 0.22, 0.02), (1.0, 0.90, 0.62, 1), bevel=0, glut=4.0)
    R.lichtquelle((-0.9, 2.6, 4.6), 260, (1.0, 0.86, 0.62))
    R.lichtquelle((-1.5, 3.8, 2.9), 60, (1.0, 0.86, 0.60))
    f = X.linda(pos=(0.15, 5.4, 0))
    besprechung.stuhl(0.15, 5.6, 0, farbe=(0.36, 0.40, 0.44, 1), hoehe=1.0)
    rnd = random.Random(70)
    M = None
    if aktion in ("da", "stift", "kamera"):
        for i in range(7):
            _zettel(1.35 + rnd.uniform(-0.08, 0.08), 3.7, 1.945 + i * 0.02, rnd.uniform(-0.2, 0.2))
    st, stift, ma, tm = None, None, None, []
    if aktion in ("stempelt", "stapel"):
        st = F.leer("stempel", (0.35, 3.4, 2.0))
        F.klotz("stempelfuss", (0, 0, 0.10), (0.36, 0.26, 0.10), (0.16, 0.16, 0.20, 1), bevel=0.03, eltern=st)
        F.klotz("stempelgriff", (0, 0, 0.42), (0.10, 0.10, 0.26), R.HOLZ, bevel=0.04, eltern=st)
        if aktion == "stempelt":
            M = dict(stempelt=0.8)
            z = _zettel(0.35, 3.4, 1.945, 0.05)
            M_ = z.children[1]
    if aktion == "stapel":
        for i in range(60):
            tm.append((_zettel((-0.75, 1.0, 1.75)[i % 3] + rnd.uniform(-0.1, 0.1), 3.5 + rnd.uniform(-0.05, 0.05), 1.945 + (i // 3) * 0.085, rnd.uniform(-0.3, 0.3)), i * 0.04))
        # Dicke Packen darunter, sonst schweben sie
        for h, _ in tm:
            F.klotz("packen", (0, 0, -0.045), (0.50, 0.36, 0.035), (0.94, 0.94, 0.88, 1), bevel=0, eltern=h)
    if aktion in ("stift", "kamera"):
        stift = F.klotz("stift", (0.05, -0.2, -0.78), (0.035, 0.035, 0.34), (0.96, 0.76, 0.2, 1), bevel=0.01, eltern=f.ellenbogen[1], rot=(0.5, 0, 0))
        F.klotz("blatt", (0.45, 3.3, 1.94), (0.50, 0.36, 0.01), PAPIER, bevel=0)
    if aktion == "mappe":
        ma = F.leer("mappe", (0.2, 3.35, 1.94), rot=(0, 0, 0.08))
        F.klotz("mappe", (0, 0, 0.05), (0.95, 0.62, 0.05), (0.96, 0.76, 0.36, 1), bevel=0.02, eltern=ma)
        F.klotz("mappenreiter", (0.55, 0.66, 0.05), (0.32, 0.10, 0.045), (0.96, 0.76, 0.36, 1), bevel=0.02, eltern=ma)
        F.klotz("etikett", (0, 0.05, 0.105), (0.78, 0.24, 0.006), PAPIER, bevel=0, eltern=ma)
        formen.text("TOMORROW", (0, 0.05, 0.118), 0.28, (0.84, 0.14, 0.16, 1), ma, rot=(0, 0, 0))
        f.zeigen(False)

    def posieren(t):
        if aktion == "mappe":
            return
        ruhe([f], t)
        B.sitzen(f, 1.0)
        beide(f, (0.1, -0.75, -0.55), (-0.2, -1.0, 0.0))
        if aktion == "da":
            hoch = B.weich(t, 0.7, 0.95)
            f.kopf.rotation_euler.x += 0.35 * (1 - hoch)
        elif aktion == "stempelt":
            a = (t - M["stempelt"]) % 1.1
            hz = B.weich(a, 0.15, 0.5) * (1 - B.weich(a, 1.0, 1.1))
            st.location.z = 1.95 + 1.0 * hz
            B.arm_zu(f, 1, (0.35, 3.75, 2.55 + 1.0 * hz))
            M_.hide_render = M_.hide_viewport = t < M["stempelt"]
            f.kopf.rotation_euler.x += 0.16
        elif aktion == "stapel":
            a = (t * 3.5) % 1
            hz = math.sin(PI * a)
            st.location.z = 1.95 + 0.7 * hz
            B.arm_zu(f, 1, (0.35, 3.75, 2.55 + 0.7 * hz))
            f.kopf.rotation_euler.x += 0.10
            for h, t0 in tm:
                for o in h.children:
                    o.hide_render = o.hide_viewport = t < t0
        else:
            B.arm(f, 1, (0.3, -0.75, -0.35), (-0.25, -0.75, 0.55))
            if aktion == "kamera":
                f.kopf.rotation_euler.y += 0.12 * B.weich(t, 0.8, 1.0)
                f.wurzel.rotation_euler.x += 0.10 * B.weich(t, 0.8, 1.1)
            else:
                f.kopf.rotation_euler.x += 0.10 * an_aus(t, 0.9, 1.3)
    if aktion == "mappe":
        return Szene((0.2, 0.6, 4.6), 36, (0.80, 0, 0), posieren, 3.0)
    k = dict(kamera=kam(0.1, -1.0, 3.8, 1.50, 36), stapel=kam(0.1, -3.4, 3.9, 1.47, 35)).get(aktion, kam(0, -2.6, 3.9, 1.46, 35))
    return Szene(*k, posieren, 3.0, M)


def formular():
    """Das Formular nah: ein Kaestchen ist leer, bei "schreibt" steht SOUP drin."""
    S._leer(S.RAUMLICHT)
    F.klotz("tisch", (0, 0, -0.1), (9, 9, 0.1), R.HOLZ_HELL, bevel=0)
    D.sonne(1.2)
    h = F.leer("formular", (0, 0, 0.02), rot=(0, 0, 0.03))
    F.klotz("blatt", (0, 0, 0), (2.0, 2.9, 0.012), PAPIER, bevel=0, eltern=h)
    fl, sw = (0, 0, 0), (0.14, 0.16, 0.24, 1)
    formen.text("FORM 1970", (0, 2.45, 0.02), 0.42, sw, h, rot=fl)
    F.klotz("strich", (0, 2.10, 0.016), (1.75, 0.02, 0.004), sw, bevel=0, eltern=h)
    for i, (a, b) in enumerate((("NAME", "MOM"), ("ORDER", "WORSE"))):
        y = 1.65 - 0.55 * i
        formen.text(a, (-1.15, y, 0.02), 0.26, sw, h, rot=fl)
        formen.text(b, (0.65, y, 0.02), 0.32, (0.84, 0.14, 0.16, 1), h, rot=fl)
        F.klotz("linie", (0.65, y - 0.24, 0.016), (1.0, 0.012, 0.004), sw, bevel=0, eltern=h)
    formen.text("WHAT WOULD YOU", (0, 0.20, 0.02), 0.29, sw, h, rot=fl)
    formen.text("LIKE INSTEAD?", (0, -0.20, 0.02), 0.29, sw, h, rot=fl)
    for dx, dy, a, b in ((0, 0.72, 1.55, 0.05), (0, -0.72, 1.55, 0.05), (1.5, 0, 0.05, 0.72), (-1.5, 0, 0.05, 0.72)):
        F.klotz("kasten", (dx, -1.45 + dy, 0.02), (a, b, 0.008), (0.84, 0.14, 0.16, 1), bevel=0, eltern=h)
    SB = 1.3
    so = formen.text("SOUP", (0, -1.45, 0.02), 0.95, (0.16, 0.34, 0.80, 1), h, rot=fl)
    sti = F.leer("stift")
    F.klotz("stiftholz", (0, 0, 0.95), (0.09, 0.09, 0.75), (0.96, 0.76, 0.2, 1), bevel=0.02, eltern=sti)
    F.klotz("stiftspitze", (0, 0, 0.12), (0.05, 0.05, 0.12), sw, bevel=0.02, eltern=sti)

    def posieren(t):
        so.hide_render = so.hide_viewport = t < SB + 0.35
        a = B.weich(t, SB - 0.3, SB)
        b = max(0.0, min(1.0, (t - SB) / 0.7))
        sti.location = (B.misch(3.2, -1.1, a) + 2.2 * b + 3 * B.weich(t, SB + 0.8, SB + 1.1), -1.5 + 0.28 * B.welle(t, 5) * (0 < b < 1), 0.05 + 0.5 * (1 - a))
        sti.rotation_euler = (0.25, 0.45, 0)
    return Szene((0, -1.2, 11.8), 42, (0.10, 0, 0), posieren, 2.6, dict(schreibt=SB))
