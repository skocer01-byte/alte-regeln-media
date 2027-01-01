"""Folge 9: niemand darf gewinnen."""
from regie import *
import formen, klasse, besprechung, party, kueche as KU
from gans import Gans


def sieg():
    """Die Schwester mit Faust in der Luft, bei "hut" faellt ihr der Zylinder
    auf den Kopf und rutscht ueber die Augen."""
    wohnzimmer()
    s = P("schwester", 0, 2.6, 0, "froh")
    h, _ = X.zylinder(s.kopf, (0, 0, 0.84), 1.15)
    HUT = 0.7

    def posieren(t):
        ruhe([s], t)
        jubel = 1 - B.weich(t, HUT, HUT + 0.1)
        B.arm(s, 1, (0.3, -0.1, 1.0), (0.05, 0, 1.0), 0.3 + 0.7 * jubel)
        B.arm(s, 0, (0.8, -0.2, 0.2), (0.2, -0.3, 1.0), jubel)
        B.huepfen(s, t, 2.2, 0.35, jubel)
        r = t - HUT
        h.location.z = 0.84 + (4.5 * max(0, -r) * 3 if r < 0 else 0.10 * math.exp(-r * 6) * math.cos(r * 20)) - 0.24 * B.weich(r, 0.35, 0.5)
        h.rotation_euler.y = 0.10 * B.weich(r, 0.35, 0.5)
        s.wurzel.scale.z *= 1 - 0.14 * (B.weich(r, -0.02, 0.05) - B.weich(r, 0.1, 0.3))
    return Szene(*kam(0, -3.6, 3.6, 1.50, 35), posieren, 2.5, dict(hut=HUT))


# ------------------------------------------------------------ Feld
def wiese(aktion="spiel"):
    """spiel  0 : 0, alle hechten vor dem Ball weg, bei "pfiff" bruellt Gus am
           Rand und der Ball bleibt vor der Torlinie liegen
    ziel   Laeufer knien vor der Ziellinie und binden ewig Schuhe"""
    D.tag(seed=22, boden=False)
    F.klotz("rasen", (0, 14, -0.1), (40, 30, 0.1), (0.40, 0.74, 0.34, 1), bevel=0)
    for i in range(9):
        F.klotz("streifen", (0, -4 + i * 4.0, 0.005), (40, 1.0, 0.006), (0.46, 0.80, 0.38, 1), bevel=0)
    for i in range(6):
        F.kugel("baum", (-12 + i * 4.8, 26, 2.2), 2.6, (0.30, 0.64, 0.30, 1), 3)
    PFIFF = 1.5
    if aktion == "ziel":
        for i in range(24):
            F.klotz("ziellinie", (-4.6 + (i % 12) * 0.8, 1.2 + 0.4 * (i // 12), 0.015), (0.4, 0.2, 0.012), ((1, 1, 1, 1), (0.1, 0.1, 0.12, 1))[(i + i // 12) % 2], bevel=0)
        for sx in (-1, 1):
            F.klotz("pfosten", (sx * 3.3, 1.5, 2.7), (0.10, 0.10, 2.7), (0.9, 0.9, 0.94, 1), bevel=0.02)
        F.klotz("banner", (0, 1.5, 5.3), (3.4, 0.05, 0.55), (0.92, 0.26, 0.28, 1), bevel=0.03)
        formen.text("FINISH", (0, 1.43, 5.3), 0.85, (1, 1, 1, 1))
        fs = [P(n, x, y, 0.15 * (-1) ** i, "platt") for i, (n, x, y) in enumerate((("nachbar", -2.5, 3.0), ("nachbarin", 0.0, 3.2), ("nachbar2", 2.5, 3.0), ("nachbarin2", -1.0, 5.6), ("nachbar3", 1.1, 5.6)))]
        for i, f in enumerate(fs):
            F.klotz("startnummer", (0, -0.34, 1.95), (0.30, 0.02, 0.24), (1, 1, 1, 1), bevel=0.01, eltern=f.wurzel)
            formen.text("0", (0, -0.37, 1.95), 0.36, (0.1, 0.1, 0.12, 1), f.wurzel)

        def posieren(t):
            ruhe(fs, t)
            for i, f in enumerate(fs):
                f.wurzel.location.z -= 1.0
                f.hueften[0].rotation_euler.x += -1.35
                f.hueften[1].rotation_euler.x += 1.45
                f.wurzel.rotation_euler.x += 0.22
                w = B.welle(t, 2.2, i)
                for k in (0, 1):
                    B.arm(f, k, (0.1, -0.8, -0.8 + 0.1 * w * (-1) ** k), (-0.3, -0.6, -0.8))
                B.kopf_drehen(f, 0.6 * B.welle(t, 0.35, i * 2.1), -0.05)
        return Szene(*kam(0, -8.6, 3.9, 1.47, 35), posieren, 3.0)
    X.anzeigetafel((0, 13.5, 1.6), s=1.5)
    # Tor rechts, der Ball rollt von links darauf zu
    for y in (3.0, 7.0):
        F.klotz("pfosten", (3.0, y, 1.5), (0.08, 0.08, 1.5), (1, 1, 1, 1), bevel=0.02)
    F.klotz("latte", (3.0, 5.0, 3.0), (0.08, 2.08, 0.08), (1, 1, 1, 1), bevel=0.02)
    F.klotz("torlinie", (3.0, 5.0, 0.012), (0.07, 2.0, 0.01), (1, 1, 1, 1), bevel=0)
    fs = [P("nachbar", -1.6, 4.0, 1.2, "schreck"), P("nachbarin", 0.1, 5.6, 1.0, "schreck", hemd=(0.92, 0.3, 0.3, 1)),
          P("nachbar2", 1.5, 4.2, 1.1, "schreck"), P("nachbar3", -2.4, 7.4, 1.2, "schreck", hemd=(0.92, 0.3, 0.3, 1))]
    zeiten = (0.15, 0.65, 1.0, 9)
    gus = G.bauen(pos=(-2.1, 2.4, 0), tun="lurking", drehung=0.9)
    ball = F.leer("ball")
    F.kugel("ball", (0, 0, 0), 0.34, (1, 1, 1, 1), 3, ball)
    for i in range(8):
        a, c = i * 2.4, -0.8 + i * 0.23
        q = math.sqrt(1 - c * c)
        F.kugel("ballfleck", (0.30 * q * math.cos(a), 0.30 * q * math.sin(a), 0.30 * c), 0.09, (0.08, 0.08, 0.1, 1), 1, ball)

    def posieren(t):
        ruhe(fs, t)
        bx = B.misch(-3.4, 2.45, min(1, t / PFIFF) ** 0.8)
        ball.location = (bx, 4.4, 0.34)
        ball.rotation_euler = (0, (bx + 3.4) / 0.34, 0)
        for i, f in enumerate(fs):
            r = t - zeiten[i]
            s = 1 if i != 1 else -1
            w = B.weich(r, 0, 0.35)
            f.wurzel.location.z += 1.1 * math.sin(PI * w) + 0.25 * w
            f.wurzel.location.y -= s * 1.1 * w
            f.wurzel.rotation_euler.x += 1.35 * w * s * 0 + 0
            f.wurzel.rotation_euler.y += 1.4 * w * (1 if s > 0 else -1)
            beide(f, (0.5, -0.3, 1.0), w=max(w, 0.0))
            B.glotzen(f, 1)
        gus.zuruecksetzen()
        B.leben(gus, t, 0.4)
        p = B.weich(t, PFIFF - 0.1, PFIFF)
        B.arm(gus, 1, (0.2, -0.8, 0.1), (-0.6, -0.5, 0.6), p)
        B.arm(gus, 0, (0.1, -0.5, 1.0), (0.05, -0.1, 1.0), B.weich(t, PFIFF + 0.15, PFIFF + 0.3))
        B.huepfen(gus, t, 2.4, 0.2, p)
        B.bruellen(gus, t, p)
    return Szene(*kam(0.2, -7.4, 5.0, 1.41, 35), posieren, 3.0, dict(pfiff=PFIFF))


# ------------------------------------------------------------ Klasse
def klub(aktion="pokal"):
    """pokal   Pokalschrank, blitzsauber und komplett leer
    schach  zwei Kinder vor dem Brett, Traenen laufen"""
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (0.98, 0.84, 0.50, 1), seed=15)
    L.fliesenboden(13, 9, a=(0.94, 0.90, 0.80, 1), b=(0.46, 0.66, 0.84, 1), seed=15, kachel=1.2, vorn=-7.0)
    R.deckenlampe(x=-2.8, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.8, y=4.6, z=6.4, an=True)
    if aktion == "pokal":
        F.klotz("rueckwand", (0, 8.5, 2.9), (2.7, 0.08, 2.5), (0.98, 0.94, 0.84, 1), bevel=0)
        for sx in (-1, 1):
            F.klotz("schrankseite", (sx * 2.75, 7.95, 2.9), (0.12, 0.65, 2.65), R.HOLZ, bevel=0.03)
        for z in (0.3, 1.9, 3.5, 5.5):
            F.klotz("schrankbrett", (0, 7.95, z), (2.75, 0.65, 0.07 if z < 5 else 0.14), R.HOLZ_HELL, bevel=0.02)
        for i in range(6):
            x, z = (i % 3 - 1) * 1.65, (3.57, 1.97)[i // 3]
            F.klotz("sockel", (x, 7.9, z + 0.12), (0.42, 0.34, 0.12), (0.22, 0.20, 0.24, 1), bevel=0.03)
        F.klotz("schild", (0, 7.25, 5.95), (1.7, 0.05, 0.34), (0.95, 0.74, 0.22, 1), bevel=0.04)
        formen.text("WINNERS", (0, 7.18, 5.95), 0.52, (0.35, 0.16, 0.10, 1))
        k = P("schwester", 1.0, 4.4, PI - 0.25)
        sp = F.klotz("spinne", (0, 0, 0), (0.10, 0.08, 0.08), (0.12, 0.10, 0.14, 1), bevel=0.03)
        fa = F.klotz("faden", (0, 0, 0), (0.008, 0.008, 1.0), (1, 1, 1, 1), bevel=0)

        def posieren(t):
            ruhe([k], t)
            B.kopf_drehen(k, 0.5 * B.welle(t, 0.35))
            z = 4.6 + 0.35 * B.welle(t, 0.3)
            sp.location = (-1.65, 7.6, z)
            fa.location, fa.scale.z = (-1.65, 7.6, (z + 5.4) / 2), (5.4 - z) / 2
        return Szene(*kam(0, -4.2, 3.6, 1.55, 35), posieren, 2.5)
    F.klotz("tisch", (0, 3.6, 1.45), (1.9, 0.85, 0.07), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tischfuss", (0, 3.8, 0.7), (0.9, 0.3, 0.7), R.HOLZ, bevel=0.04)
    for i in range(64):
        F.klotz("feld", ((i % 8 - 3.5) * 0.19, 3.5 + (i // 8 - 3.5) * 0.19, 1.54), (0.095, 0.095, 0.02), ((0.96, 0.92, 0.80, 1), (0.30, 0.22, 0.20, 1))[(i + i // 8) % 2], bevel=0)
    for i in range(12):
        c = (0.98, 0.96, 0.90, 1) if i < 6 else (0.14, 0.12, 0.14, 1)
        x, y = (-1 if i < 6 else 1) * (0.475 + 0.19 * (i % 2)), 3.5 + (i % 6 - 2.5) * 0.19
        F.klotz("figur_", (x, y, 1.66), (0.05, 0.05, 0.10), c, bevel=0.02)
        F.kugel("figurkopf", (x, y, 1.80), 0.055, c, 2)
    ks = [besprechung.kind(i, pos=((-1.35, 1.35)[i], 4.6, 0.45), drehung=(0.35, -0.35)[i], ausdruck="traurig") for i in (0, 1)]
    tr = [(ks[i % 2], F.kugel("traene", (0, 0, 0), 0.085, (0.40, 0.74, 1.0, 1), 2, ks[i % 2].kopf), (-1, 1)[i // 2 % 2], i * 0.29) for i in range(12)]

    def posieren(t):
        ruhe(ks, t)
        for i, k in enumerate(ks):
            beide(k, (0.2, -0.8, -0.3), (-0.3, -0.7, 0.5))
            k.wurzel.location.z += 0.05 * abs(B.welle(t, 2.4, i))
            B.bruellen(k, t, 0.45 + 0.3 * B.welle(t, 1.1, i))
            B.kopf_drehen(k, 0, -0.10)
        for k, o, s, ph in tr:
            a = (t * 0.9 + ph) % 1.0
            o.location = (s * (0.34 + 0.30 * a), -0.72 - 0.25 * a, 0.30 + 0.25 * a - 1.9 * a * a)
            o.scale.z = 1.3
    return Szene(*kam(0, -3.0, 3.6, 1.42, 35), posieren, 3.0)


# ------------------------------------------------------------ Gasse
def _busch(x, y, s=1.0):
    h = F.leer("busch", (x, y, 0))
    h.scale = (s,) * 3
    for i in range(7):
        a = i * 2.4
        F.kugel("laub", (0.75 * math.cos(a), 0.45 * math.sin(a), 0.75 + 0.35 * (i % 3)), 0.72, ((0.30, 0.68, 0.30, 1), (0.38, 0.76, 0.34, 1))[i % 2], 3, h)
    return h


def strasse9(aktion="fenster"):
    """fenster   alle rufen gleichzeitig aus den Fenstern (fuer "best of three")
    busch     Busch raschelt, bei "raus" kommt der Buergermeister heraus
              (mayor), erleichtert
    rennt     bei "hut" setzt er ihr den Hut auf, dann rennt er in den Wald
              und wird winzig
    schlange  lange Schlange vor der Schwester, jeder verliert und freut sich"""
    if aktion == "fenster":
        D.tag(seed=5)
        farbe = (0.98, 0.66, 0.58, 1)
        plaetze = [(x, z) for z in (1.0, 5.2, 9.4) for x in (-2.0, 2.0)]
        # Hauswand aus Stuecken um sechs Fenster herum
        for x, b in ((-5.1, 1.7), (0, 0.6), (5.1, 1.7)):
            F.klotz("wand", (x, 7.0, 6.5), (b, 0.25, 6.5), farbe, bevel=0)
        for sx in (-1, 1):
            for z0, z1 in ((0, 1.9), (4.6, 6.1), (8.8, 10.3), (13.0, 13.2)):
                F.klotz("wand", (sx * 2.0, 7.0, (z0 + z1) / 2), (1.4, 0.25, (z1 - z0) / 2), farbe, bevel=0)
            for z in (1.9, 6.1, 10.3):
                F.klotz("fensterbank", (sx * 2.0, 6.65, z), (1.55, 0.22, 0.09), (1, 1, 1, 1), bevel=0.03)
                F.klotz("innen", (sx * 2.0, 9.0, z + 1.3), (2.2, 0.1, 2.2), (0.99, 0.82, 0.46, 1), bevel=0, glut=0.2)
                for s2 in (-1, 1):
                    F.klotz("laden", (sx * 2.0 + s2 * 1.62, 6.66, z + 1.35), (0.20, 0.06, 1.35), (0.30, 0.62, 0.72, 1), bevel=0.03)
        namen = ("nachbar", "nachbarin", "nachbar2", "nachbarin2", "nachbar3", "oma")
        fs = [P(n, (-2.0, 2.0)[i % 2], 7.5, 0, "froh", z=(-0.55, 3.65, 7.85)[i // 2]) for i, n in enumerate(namen)]
        ohne_beine(fs)

        def posieren(t):
            ruhe(fs, t)
            for i, f in enumerate(fs):
                f.wurzel.location.y -= 0.35
                B.bruellen(f, t, 0.75 + 0.25 * B.welle(t, 2.6, i))
                B.arm(f, i % 2, (0.3, -0.6, 0.9), (0.1, -0.3 + 0.2 * B.welle(t, 2.4, i), 1.0))
                f.wurzel.location.z += 0.10 * abs(B.welle(t, 2.2, i))
        return Szene(*kam(0, -8.6, 5.0, 1.58, 35), posieren, 3.0)
    D.tag(seed=24)
    RAUS, HUT = 0.9, 0.35
    if aktion in ("busch", "rennt"):
        for i in range(16):
            x, y = -11 + (i * 5.3) % 22, 21 + (i * 2.7) % 7
            F.klotz("stamm", (x, y, 1.4), (0.28, 0.28, 1.4), R.HOLZ, bevel=0.04)
            for k in range(3):
                F.kugel("krone", (x, y, 3.0 + k * 1.3), 1.9 - 0.45 * k, ((0.26, 0.60, 0.32, 1), (0.34, 0.68, 0.34, 1))[i % 2], 2)
        F.klotz("wiese", (0, 24, -0.04), (40, 14, 0.06), (0.42, 0.74, 0.34, 1), bevel=0)
        m = leute.buergermeister(pos=(0.5, 5.2, 0), ausdruck="froh")
        s = P("schwester", -1.5, 3.2, PI - 0.6 if aktion == "busch" else 0.5)
        hut = [o for o in m.kopf.children if o.name.split(".")[0] in ("krempe", "zylinder", "hutband")]
        zs, zt = X.zylinder(s.kopf, (0, 0, 0.62), 1.1)
        bu = _busch(0.6, 4.7, 1.45) if aktion == "busch" else None

        def posieren(t):
            ruhe([m, s], t)
            for o in zt:
                o.hide_render = o.hide_viewport = aktion == "busch" or t < HUT
            for o in hut:
                o.hide_render = o.hide_viewport = aktion == "rennt" and t >= HUT
            if aktion == "busch":
                r = t - RAUS
                wa = (1 - B.weich(r, 0.2, 0.5)) * (B.welle(t, 0.9) > -0.3)
                bu.rotation_euler.y = 0.10 * B.welle(t, 6) * wa
                hoch = B.weich(r, -0.1, 0.15)
                m.wurzel.location.z += -3.6 * (1 - hoch) + 0.4 * math.sin(PI * B.weich(r, -0.1, 0.3))
                m.wurzel.location.y -= 2.2 * B.weich(r, 0.35, 0.8)
                m.wurzel.location.z += 1.2 * math.sin(PI * B.weich(r, 0.35, 0.8))
                beide(m, (0.25, -0.6, -0.5), (-0.5, -0.6, 0.5), B.weich(r, 0.8, 1.0))
                m.kopf.rotation_euler.x -= 0.20 * B.weich(r, 0.8, 1.0)
                blick(s, 0.6, 5)
                B.glotzen(s, B.weich(r, 0, 0.1))
            else:
                a = B.weich(t, HUT, HUT + 0.1)
                s.wurzel.scale.z *= 1 - 0.12 * (a - B.weich(t, HUT + 0.1, HUT + 0.3))
                B.glotzen(s, a)
                if t < HUT + 0.1:
                    m.wurzel.location = (-0.15, 3.6, 0)
                    m.wurzel.rotation_euler.z = -1.1
                    B.arm(m, 0, (-0.2, -1.0, 0.3), w=1)
                else:
                    g = min(1.0, (t - HUT - 0.1) / 2.3)
                    B.weg(m, (-0.15, 3.8), (1.2, 27.0), g)
                    B.gehen(m, t, 3.6, arme=(False, False))
                    beide(m, (0.6, 0.1, 1.0), (0.3 * B.welle(t, 3), 0, 1.0))
                    m.wurzel.location.z += 0.25 * abs(B.welle(t, 3.6))
                    m.zeigen(g < 0.98)
        return Szene(*kam(0, -6.0, 3.8, 1.49, 35), posieren, 3.0, dict(raus=RAUS) if aktion == "busch" else dict(hut=HUT))
    D.hausreihe(seed=6)
    s = P("schwester", 1.45, 2.2, -1.2, "platt")
    X.zylinder(s.kopf, (0, 0, 0.66), 1.1)
    namen = ("nachbar", "nachbarin", "nachbar2", "nachbarin2", "nachbar3", "papa", "oma", "tante", "mom", "haendler")
    fs = [P(n, -0.55 - 0.28 * i, 2.3 + 1.25 * i, 1.2 - 0.05 * i, "froh") for i, n in enumerate(namen)]

    def posieren(t):
        ruhe([s] + fs, t)
        B.arm(s, 0, (0.0, -1.0, -0.1 + 0.25 * abs(B.welle(t, 1.5))))
        k = int(t / 0.9)
        for i, f in enumerate(fs):
            a = (t % 0.9) / 0.9
            if i == 0:                       # verliert, jubelt
                B.arm(f, 1, (0.0, -1.0, -0.1), w=1 - B.weich(a, 0.35, 0.45))
                jubeln(f, t, B.weich(a, 0.35, 0.5) * (1 - B.weich(a, 0.9, 1.0)), 2.4)
            else:
                f.wurzel.location.z += 0.10 * abs(B.welle(t, 1.5, i * 0.8))
                B.kopf_drehen(f, 0.4 * B.welle(t, 0.5, i * 1.7))
    return Szene(*kam(0.2, -5.4, 3.8, 1.48, 34), posieren, 3.0)


# ------------------------------------------------------------ Rathaus
def _saal(wand=(0.86, 0.52, 0.46, 1), tuer=False):
    S._leer(S.RAUMLICHT)
    S._waende(12, 9, 7.6, wand, seed=18)
    L.fliesenboden(12, 9, a=(0.96, 0.93, 0.86, 1), b=(0.62, 0.60, 0.66, 1), seed=18, kachel=1.3, vorn=-7.0)
    for x in (-4.2, 4.2):
        F.klotz("saeule", (x, 7.8, 3.8), (0.42, 0.42, 3.8), (0.98, 0.96, 0.92, 1), bevel=0.12)
        F.klotz("saeulenfuss", (x, 7.8, 0.25), (0.62, 0.62, 0.25), (0.98, 0.96, 0.92, 1), bevel=0.05)
    R.deckenlampe(x=-2.7, y=4.4, z=6.8, an=True)
    R.deckenlampe(x=2.7, y=4.4, z=6.8, an=True)


def _pult(y=4.4, s=1.0):
    F.klotz("schreibtisch", (0, y, 0.95), (2.5, 0.85, 0.95), R.HOLZ, bevel=0.05)
    F.klotz("schreibtischplatte", (0, y - 0.05, 1.97), (2.7, 1.0, 0.08), R.HOLZ_HELL, bevel=0.03)
    F.klotz("wappen", (0, y - 0.88, 1.0), (1.05, 0.04, 0.42), (0.96, 0.76, 0.24, 1), bevel=0.05)
    formen.text("MAYOR", (0, y - 0.94, 1.0), 0.52, (0.35, 0.16, 0.10, 1))


def _stuhl(y=6.2):
    samt, gold = (0.74, 0.12, 0.20, 1), (0.96, 0.76, 0.24, 1)
    F.klotz("amtsstuhl", (0, y, 1.3), (0.85, 0.65, 0.14), samt, bevel=0.06)
    F.klotz("amtslehne", (0, y + 0.62, 3.2), (0.95, 0.10, 1.9), gold, bevel=0.08)
    F.klotz("amtspolster", (0, y + 0.50, 3.2), (0.75, 0.06, 1.65), samt, bevel=0.06)
    F.klotz("amtsfuss", (0, y, 0.6), (0.7, 0.5, 0.6), gold, bevel=0.04)


def _bild(x, z, motiv, b=1.0, h=1.2, y=8.6):
    hh = F.leer("portraet", (x, y, z))
    F.klotz("goldrahmen", (0, 0, 0), (b + 0.14, 0.06, h + 0.14), (0.95, 0.74, 0.24, 1), bevel=0.05, eltern=hh)
    F.klotz("leinwand", (0, -0.07, 0), (b, 0.02, h), (0.34, 0.46, 0.52, 1), bevel=0, eltern=hh)
    f = F.figur(name="ahn%d" % int(x * 10 + 50), **dict(motiv, ausdruck="traurig", gross=1.0))
    ohne_beine([f])
    f.wurzel.parent = hh
    f.wurzel.location = (0, -0.16, -2.05)
    f.wurzel.scale = (0.62, 0.16, 0.62)
    f.grundstellung()
    return hh, f


def amt(aktion="hut"):
    """hut       riesiger Schreibtisch, nur der Zylinder der Schwester schaut
              heraus, bei "stempelt" knallt ein Stempel
    mond      sie steht auf dem Tisch und zeigt nach oben (sister), zwei
              Maenner tragen eine Leiter vorbei
    portraets die Vorgaenger: einer mit Bohnenglas, einer mit Fisch
    traurig   dieselben nah, sie seufzen und schauen traurig
    gans      bei "auf" geht die Tuer auf, Gans im Gegenlicht
    fuss      bei "tappt" knallt ein riesiger Gaensefuss auf den Tisch
    regiert   die Gans mit Zylinder unterschreibt mit dem Fuss
    stuhl     leerer Stuhl, bei "fliegt" fliegt der Zylinder auf uns zu"""
    _saal((0.66, 0.78, 0.94, 1) if aktion in ("portraets", "traurig") else (0.86, 0.52, 0.46, 1))
    KAM = kam(0, -4.6, 3.9, 1.48, 35)
    if aktion in ("hut", "mond"):
        _pult()
        _stuhl()
        s = P("schwester", 0, 5.9, 0, "platt", z=-0.95) if aktion == "hut" else P("schwester", 0, 4.6, 0, "wut", z=2.05)
        X.zylinder(s.kopf, (0, 0, 0.62), 1.15)
        ST = 0.9
        if aktion == "hut":
            st = F.leer("stempel", (1.25, 3.9, 2.4))
            F.klotz("stempelfuss", (0, 0, 0.10), (0.36, 0.26, 0.10), (0.16, 0.16, 0.20, 1), bevel=0.03, eltern=st)
            F.klotz("stempelgriff", (0, 0, 0.45), (0.10, 0.10, 0.28), R.HOLZ, bevel=0.04, eltern=st)
            F.klotz("gesetz", (1.25, 3.9, 2.07), (0.7, 0.5, 0.01), (1, 1, 0.96, 1), bevel=0)
            tx = formen.text("NO BEDTIME", (-0.9, 3.72, 2.62), 0.34, (0.84, 0.14, 0.16, 1))
            F.klotz("gesetzschild", (-0.9, 3.78, 2.55), (1.15, 0.03, 0.42), (1, 1, 0.96, 1), bevel=0.02)

            def posieren(t):
                ruhe([s], t)
                B.kopf_drehen(s, 0.5 * B.welle(t, 0.5))
                s.wurzel.location.z += 0.10 * abs(B.welle(t, 1.2))
                a = (t - ST) % 0.9
                st.location.z = 2.10 + 1.1 * B.weich(a, 0.15, 0.5) * (1 - B.weich(a, 0.78, 0.9))
            return Szene(*KAM, posieren, 3.0, dict(stempelt=ST))
        ms = [P("nachbar", 0, 2.6, 0, "schreck"), P("nachbar2", 0, 2.6, 0, "schreck")]
        le = F.leer("leiter")
        for sy in (-1, 1):
            F.klotz("holm", (0, 0, sy * 0.28), (2.6, 0.05, 0.06), R.HOLZ_HELL, bevel=0.01, eltern=le)
        for i in range(9):
            F.klotz("sprosse", (-2.3 + i * 0.575, 0, 0), (0.04, 0.04, 0.26), R.HOLZ, bevel=0.01, eltern=le)

        def posieren(t):
            ruhe([s], t)
            B.arm(s, 1, (0.15, -0.35, 1.0), (0.02, -0.15, 1.0))
            B.arm(s, 0, (0.9, 0.1, -0.5), (-0.8, -0.3, -0.4))
            s.kopf.rotation_euler.x -= 0.10
            x = -4.4 + 2.3 * t
            for i, m in enumerate(ms):
                m.zuruecksetzen()
                m.wurzel.location = (x + (-1.5, 1.5)[i], 2.3, 0)
                m.wurzel.rotation_euler.z = PI / 2
                B.gehen(m, t + i * 0.2, 2.4, arme=(False, False))
                beide(m, (0.2, -0.3, 1.0), (0, 0, 1.0))
            le.location = (x, 2.2, 4.75 + 0.06 * B.welle(t, 2.4))
        return Szene(*kam(0, -6.2, 4.3, 1.48, 35), posieren, 3.0)
    if aktion in ("portraets", "traurig"):
        bo, fi = dict(leute.BUERGERMEISTER), dict(leute.BUERGERMEISTER, haut="dunkel", haar_farbe="grau")
        for d in (bo, fi):
            d.pop("name", None)
            d.pop("ausdruck", None)
        a, fa = _bild(-1.65, 4.2, bo)
        b, fb = _bild(1.65, 4.2, fi)
        # Bohnenglas und Goldfisch
        F.klotz("glas", (0.55, -0.30, -0.78), (0.28, 0.10, 0.34), (0.80, 0.92, 0.96, 1), bevel=0.05, eltern=a)
        for i in range(14):
            F.kugel("bohne", (0.55 + 0.085 * (i % 5 - 2), -0.41, -1.00 + 0.13 * (i // 5)), 0.055, ((0.84, 0.30, 0.24, 1), (0.98, 0.78, 0.30, 1), (0.46, 0.70, 0.34, 1))[i % 3], 1, a)
        F.klotz("fischglas", (0.52, -0.30, -0.74), (0.36, 0.10, 0.36), (0.44, 0.78, 0.96, 1), bevel=0.10, eltern=b)
        fisch = F.leer("fisch", (0.52, -0.42, -0.72), b)
        F.klotz("fischleib", (0, 0, 0), (0.17, 0.03, 0.11), (1.0, 0.56, 0.16, 1), bevel=0.05, eltern=fisch)
        F.klotz("fischschwanz", (0.21, 0, 0), (0.07, 0.02, 0.09), (1.0, 0.46, 0.12, 1), bevel=0.02, eltern=fisch, rot=(0, 0.5, 0))
        F.kugel("fischauge", (-0.08, -0.035, 0.03), 0.045, (1, 1, 1, 1), 2, fisch)
        F.kugel("fischpupille", (-0.10, -0.075, 0.03), 0.02, (0, 0, 0, 1), 1, fisch)
        for x, s in ((-1.65, "1981 - 1994"), (1.65, "1975 - 1981")):
            F.klotz("plakette", (x, 8.55, 2.55), (0.85, 0.04, 0.16), (0.95, 0.74, 0.24, 1), bevel=0.02)
            formen.text(s, (x, 8.49, 2.55), 0.22, (0.3, 0.16, 0.1, 1))

        def posieren(t):
            for i, f in enumerate((fa, fb)):
                f.zuruecksetzen()
                B.blinzeln(f, t, i * 1.3, 2.3)
                se = B.weich(t, 0.5 + i * 0.4, 0.9 + i * 0.4) if aktion == "traurig" else 0
                f.kopf.location.z -= 0.10 * se
                B.kopf_drehen(f, (0.35, -0.35)[i] * (B.welle(t, 0.35) * 0.5 + 0.5) * (1 if aktion == "portraets" else 0.3), -0.18 * se)
            fisch.rotation_euler.z = 0
            fisch.location.x = 0.52 + 0.05 * B.welle(t, 0.5)
        return Szene(*(kam(0, -4.6, 4.0, 1.57, 36) if aktion == "portraets" else kam(0, -2.0, 4.3, 1.57, 36)), posieren, 2.5)
    if aktion == "gans":
        AUF = 0.6
        F.klotz("licht", (0, 8.7, 2.4), (1.5, 0.05, 2.4), (1.0, 0.94, 0.70, 1), bevel=0, glut=2.6)
        fl = []
        for sx in (-1, 1):
            a = F.leer("fluegelangel", (sx * 1.5, 8.5, 0))
            F.klotz("fluegeltuer", (-sx * 0.75, 0, 2.4), (0.74, 0.07, 2.4), R.HOLZ, bevel=0.04, eltern=a)
            F.klotz("griff", (-sx * 1.3, -0.12, 2.3), (0.05, 0.05, 0.3), R.MESSING, bevel=0.02, eltern=a)
            F.klotz("tuerrahmen", (sx * 1.66, 8.55, 2.5), (0.15, 0.2, 2.5), (0.98, 0.96, 0.92, 1), bevel=0.03)
            fl.append((a, sx))
        F.klotz("tuerrahmen", (0, 8.55, 5.05), (1.8, 0.2, 0.18), (0.98, 0.96, 0.92, 1), bevel=0.03)
        g = Gans((0, 7.9, 0), 0, 1.55)
        la = R.lichtquelle((0, 8.2, 3.6), 0, (1.0, 0.92, 0.66))
        fs = [P("papa", -2.2, 4.2, PI + 0.6), P("nachbarin", 2.3, 4.4, PI - 0.6)]

        def posieren(t):
            w = B.weich(t, AUF, AUF + 0.12)
            for a, sx in fl:
                a.rotation_euler.z = sx * 1.75 * w
            la.data.energy = 700 * w
            g.zuruecksetzen()
            g.leben(t)
            g.zeigen(t > AUF - 0.05)
            if t > AUF + 0.7:
                g.watscheln(t, 1.3)
                g.wurzel.location.y -= 1.3 * (t - AUF - 0.7)
            ruhe(fs, t)
            for f in fs:
                blick(f, 0, 7.9)
                beide(f, (0.8, 0.1, 0.6), (0.2, 0, 1.0), w)
        return Szene(*kam(0, -3.6, 2.9, 1.55, 35), posieren, 3.0, dict(auf=AUF))
    if aktion == "fuss":
        _pult(4.6)
        T = 0.6
        h = F.leer("riesenfuss", (0.35, 4.3, 2.05))
        o_ = (0.98, 0.56, 0.12, 1)
        F.klotz("stelze", (0, 0.35, 3.0), (0.26, 0.26, 2.85), o_, bevel=0.08, eltern=h)
        for a in (-0.62, 0, 0.62):
            F.klotz("zeh", (-0.62 * math.sin(a) * 1.1, -0.45 * math.cos(a), 0.14), (0.16, 0.78, 0.13), o_, bevel=0.07, eltern=h, rot=(0, 0, -a))
        formen.prisma("schwimmhaut", [(0, 0.35), (-0.95, -0.85), (0, -1.1), (0.95, -0.85)], 0.05, 0.17, (0.99, 0.66, 0.24, 1), h)
        fau = F.klotz("faust", (-1.35, 4.0, 2.35), (0.30, 0.34, 0.28), (0.94, 0.80, 0.68, 1), bevel=0.09)
        F.klotz("aermel", (-2.3, 4.0, 2.35), (0.66, 0.26, 0.26), leute.SCHWESTER["hemd"], bevel=0.06)

        def posieren(t):
            r = t - T
            h.location.z = 2.05 + (9 * -r if r < 0 else 0)
            h.scale = (1 + 0.15 * math.exp(-max(0, r) * 7) * (r > 0), 1, 1)
            z = 0.35 * math.exp(-max(0, r) * 5) * abs(math.sin(max(0, r) * 16))
            fau.location = (-1.35, 4.0, 2.35 + z)
        return Szene(*kam(-0.2, -2.2, 4.4, 1.28, 36), posieren, 2.0, dict(tappt=T))
    if aktion == "regiert":
        _pult()
        _stuhl()
        g = X.gans_im_amt((0, 4.9, 2.03), 0, 1.35)
        pa = F.klotz("erlass", (-0.35, 3.95, 2.07), (0.55, 0.36, 0.01), (1, 1, 0.96, 1), bevel=0)
        ab = [F.klotz("abdruck", (-0.35 + 0.16 * (i - 1), 3.85 - 0.06 * (i == 1), 2.085), (0.03, 0.12, 0.004), (0.84, 0.14, 0.16, 1), bevel=0, rot=(0, 0, 0.35 * (1 - i))) for i in range(3)]
        fs = [P("papa", -2.35, 5.0, 0.8, "froh"), P("nachbarin", 2.35, 5.0, -0.8, "froh")]
        T = 0.8

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            a = (t - T) % 1.2
            hoch = B.weich(a, 0.3, 0.6) * (1 - B.weich(a, 1.08, 1.2))
            g.beine[0].rotation_euler.x = -0.55 - 0.7 * hoch
            g.beugen(0.25 * hoch)
            for o in ab:
                o.hide_render = o.hide_viewport = t < T
            ruhe(fs, t)
            for i, f in enumerate(fs):
                beide(f, (0.1, -0.8, 0.1), (-0.5 + 0.35 * B.welle(t, 3.4, i), -0.7, 0.3))      # klatscht
                blick(f, 0, 4.9)
        return Szene(*KAM, posieren, 3.0, dict(tappt=T))
    _pult()
    _stuhl()
    FL = 0.9
    h, _ = X.zylinder(None, (0, 4.3, 2.05), 0.9)

    def posieren(t):
        r = max(0.0, t - FL)
        a = min(1.0, r / 0.7)
        zit = 0.06 * B.welle(t, 7) * (t < FL) * B.weich(t, 0.4, 0.6)
        h.location = (0, B.misch(4.3, -2.6, a * a), 2.05 + 1.9 * math.sin(PI / 2 * a) + abs(zit))
        h.rotation_euler = (1.35 * a + zit, zit, 3.0 * a)
    return Szene(*KAM, posieren, 2.0, dict(fliegt=FL))


# ------------------------------------------------------------ Rest
def haltestelle9(aktion="brokkoli"):
    """Der Brokkoli mit Koeferchen steigt in den Bus, Gus salutiert hinten."""
    import verkehr
    D.tag(seed=1)
    D.hausreihe(13.0, seed=1)
    gelb, glas = (0.98, 0.74, 0.16, 1), (0.66, 0.88, 0.98, 1)
    b = F.leer("bus", (2.6, 6.6, 0))
    F.klotz("bus", (1.4, 0, 2.7), (4.2, 1.5, 2.1), gelb, bevel=0.20, eltern=b)
    F.klotz("busstreifen", (1.4, -1.5, 1.5), (4.21, 0.03, 0.14), (0.9, 0.28, 0.28, 1), bevel=0, eltern=b)
    F.klotz("busloch", (-1.6, -1.49, 2.2), (0.75, 0.04, 1.55), (0.24, 0.20, 0.30, 1), bevel=0, eltern=b)
    F.klotz("busstufe", (-1.6, -1.7, 0.55), (0.75, 0.3, 0.10), (0.3, 0.3, 0.36, 1), bevel=0.03, eltern=b)
    for i in range(3):
        F.klotz("busfenster", (0.4 + i * 1.5, -1.5, 3.3), (0.62, 0.04, 0.66), glas, bevel=0.03, eltern=b)
    for x in (-0.3, 3.9):
        F.kugel("rad", (x, -1.3, 0.55), 0.55, (0.14, 0.14, 0.16, 1), 3, b).scale.y = 0.35
    F.klotz("zielschild", (-1.6, -1.52, 4.3), (0.9, 0.03, 0.26), (0.1, 0.1, 0.12, 1), bevel=0.02, eltern=b)
    formen.text("AWAY", (-1.6, -1.58, 4.3), 0.40, (1.0, 0.76, 0.2, 1), b)
    s = S._schild(gelb, S._buszeichen)
    s.location, s.scale = (-2.3, 3.6, 0), (1.7,) * 3
    br = X.brokkoli((-1.6, 3.0, 0), 0.5, 1.35)
    gus = G.bauen(pos=(-1.55, 8.2, 0), tun="lurking", drehung=0.3)
    EIN = 1.6

    def posieren(t):
        a = min(1.0, t / EIN)
        h = abs(B.welle(t, 1.6))
        rein = B.weich(t, EIN, EIN + 0.5)
        br.location = (B.misch(-1.6, 0.9, a), 3.0 + 1.1 * a + 1.3 * rein, 0.28 * h * (a < 1) + 0.65 * rein)
        br.rotation_euler = (0, 0.10 * B.welle(t, 1.6), B.misch(0.9, 0.15, B.weich(t, EIN - 0.3, EIN)))
        gus.zuruecksetzen()
        B.leben(gus, t, 0.2)
        B.arm(gus, 1, (0.9, -0.2, 0.55), (-0.75, -0.25, 0.55))           # Salut
        b.location.z = 0.03 * B.welle(t, 5)
    return Szene(*kam(0.3, -5.6, 3.5, 1.49, 34), posieren, 2.6, dict(ein=EIN))


def kueche9():
    """Torte auf dem Tisch, bei "dreht" drehen alle langsam den Kopf zu uns."""
    KU.raum()
    d = KU.tafelrunde(extra=None, erzaehler=False)
    for o in d["extra"].children_recursive:
        o.hide_render = o.hide_viewport = True
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("thronsitz", "thronfuss", "thronlehne", "thronpolster", "krone", "kronenstein"):
            bpy.data.objects.remove(o)
    party.girlande()
    g = X.gans_im_amt((KU.PLATZ["thron"], 4.9, 1.0), 0, 1.15)
    to, _ = party.torte((KU.PLATZ["thron"], 2.75, KU.OBEN + 0.02), s=1.25)
    ke = X.kerzen(to)
    T = 0.9

    def posieren(t):
        KU._sitzen(d, t)
        ke(t)
        g.zuruecksetzen()
        g.leben(t)
        w = B.weich(t, T, T + 0.8)
        for n in ("papa", "schwester", "mom"):
            x = KU.PLATZ[n]
            B.kopf_drehen(d[n], (1 if x < 0.25 else -1) * 0.95 * (1 - w), -0.12 * (1 - w))
            B.glotzen(d[n], w)
        g.schauen(0, 0.25 * (1 - w))
    return Szene(*kam(0.1, -4.8, 4.2, 1.42, 35), posieren, 3.0, dict(dreht=T))
