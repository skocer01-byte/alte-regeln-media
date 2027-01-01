"""Folge 11: der Boden ist Lava."""
import random
from regie import *
import formen, party, besprechung, geburtstag


def _hydrant(x, y, s=1.0):
    h = F.leer("hydrant", (x, y, 0))
    h.scale = (s,) * 3
    rot = (0.92, 0.20, 0.18, 1)
    F.klotz("hydrantfuss", (0, 0, 0.08), (0.42, 0.42, 0.08), rot, bevel=0.03, eltern=h)
    F.klotz("hydrant", (0, 0, 0.65), (0.30, 0.30, 0.52), rot, bevel=0.10, eltern=h)
    F.klotz("hydrantkopf", (0, 0, 1.20), (0.36, 0.36, 0.10), (0.98, 0.78, 0.24, 1), bevel=0.05, eltern=h)
    for sx in (-1, 1):
        F.klotz("stutzen", (sx * 0.36, 0, 0.80), (0.12, 0.13, 0.13), (0.98, 0.78, 0.24, 1), bevel=0.04, eltern=h)
    return h


def _kommode(x, y, h=1.0, c=R.HOLZ_HELL, b=0.75):
    F.klotz("kommode", (x, y, h / 2), (b, 0.5, h / 2), c, bevel=0.05)
    for z in (0.3, 0.7):
        F.klotz("schublade", (x, y - 0.51, h * z), (b * 0.85, 0.02, h * 0.15), R.mix_hell(c), bevel=0.02)
        F.kugel("knopf", (x, y - 0.56, h * z), 0.05, R.MESSING, 2)


def _szenerie(seed=4):
    D.tag(himmel=(1.0, 0.74, 0.52, 1), licht=((1.0, 0.80, 0.70, 1), 0.48), seed=seed)
    D.hausreihe(seed=seed)
    return X.gluehboden(9.0, -6.5, 9.0, seed=seed, licht=60, kachel=1.1)


def _stuhlgus(x, y, d=0.3):
    g = G.bauen(pos=(x, y, 0.95), tun="lurking", drehung=d)
    st = besprechung.stuhl(x, y, d, farbe=(0.30, 0.56, 0.86, 1), hoehe=0.95)
    return g, st


def strasse11(aktion="moebel"):
    """moebel   der Boden glueht, alle stehen auf Moebeln auf der Strasse
    sofas    Sofas auf dem Gehweg, Gus huepft mit seinem Stuhl
    te       alle machen ein T mit den Haenden
    umschau  alle Koepfe schauen sich um: wer war es?
    rennen   die ganze Stadt huepft von Moebel zu Moebel zu Opa
    opa      der kleine Opa auf dem Hydranten (grandpa), bei "arme"
             verschraenkt er die Arme
    knapp    Kamera knapp ueber der Glut, zum Schluss
    stadt    Glut ueber der ganzen Stadt"""
    glut = _szenerie()
    fs, g, st, o = [], None, None, None
    ARME = 1.0
    if aktion == "stadt":
        for i in range(4):
            R.haus(-7.5 + i * 5, 3.0 if i % 3 else 2.0, b=1.5, h=3.2, tiefe=1.2, reihen=2, seed=20 + i, wand=party.BUNT[i], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))

        def posieren(t):
            glut(t, 1)
        return Szene((0, -11.5, 11.0), 32, (1.10, 0, 0), posieren, 3.0)
    if aktion == "opa":
        _hydrant(0, 2.6, 1.25)
        o = X.opa_klein(pos=(0, 2.6, 1.62))

        def posieren(t):
            glut(t, 1)
            ruhe([o], t)
            w = B.weich(t, ARME, ARME + 0.15)
            beide(o, (0.6, -0.2, -0.9), (0.9, -0.4, 0.2), 1 - w)
            B.verschraenken(o, w)
            o.kopf.rotation_euler.x -= 0.14 * w
            B.kopf_drehen(o, 0.35 * B.welle(t, 0.6) * (1 - w))
        return Szene(*kam(0, -3.4, 3.7, 1.51, 35), posieren, 3.0, dict(arme=ARME))
    if aktion == "rennen":
        _hydrant(1.5, 5.6, 1.0)
        o = X.opa_klein(pos=(1.5, 5.6, 1.3), drehung=-0.25)
        plaetze = [(-3.0, 1.2, 0.9), (-1.7, 2.4, 1.0), (-0.5, 3.4, 0.9), (0.35, 4.8, 1.0), (2.9, 1.8, 1.0), (2.6, 3.6, 0.9), (-2.4, 4.6, 1.0), (-0.9, 5.9, 0.9)]
        for i, (x, y, h) in enumerate(plaetze):
            if i % 2:
                besprechung.stuhl(x, y, 0.3 * (-1) ** i, farbe=party.BUNT[i % 5], hoehe=h)
            else:
                _kommode(x, y, h, party.BUNT[i % 5], 0.55)
        wege = [(0, 1, 2), (1, 2, 3), (4, 5, 3), (6, 7, 7), (5, 3, 3)]
        fs = [P(n, 0, 0, 0, "schreck", gross=0.9) for n in ("nachbar", "nachbarin", "mom", "papa", "nachbar2")]

        def posieren(t):
            glut(t, 1)
            ruhe([o] + fs, t)
            B.verschraenken(o)
            B.kopf_drehen(o, 0.25 * B.welle(t, 0.4))
            for i, f in enumerate(fs):
                a = (t * 1.1 + i * 0.37) % 2.0
                k = int(a)
                p, q = plaetze[wege[i][k]], plaetze[wege[i][min(2, k + 1)]]
                fl = B.weich(a - k, 0.35, 0.9)
                f.wurzel.location = (B.misch(p[0], q[0], fl), B.misch(p[1], q[1], fl), B.misch(p[2], q[2], fl) + 1.3 * math.sin(PI * fl))
                f.wurzel.rotation_euler.z = math.atan2(1.5 - f.wurzel.location.x, -(5.6 - f.wurzel.location.y))
                if 0.02 < fl < 0.98:
                    beide(f, (1.0, -0.2, 0.5), (0.6, -0.2, 0.9))
                    f.hueften[0].rotation_euler.x -= 0.9
                    f.hueften[1].rotation_euler.x += 0.7
                B.bruellen(f, t, 0.8)
        return Szene(*kam(0, -6.6, 5.2, 1.37, 34), posieren, 3.0)
    X.sofa((-1.55, 3.6, 0.1), 0.15, (0.96, 0.52, 0.36, 1))
    _kommode(1.7, 3.0, 1.15, (0.36, 0.66, 0.86, 1))
    besprechung.stuhl(0.5, 5.4, 0.1, farbe=party.BUNT[2], hoehe=1.1)
    X.sofa((3.4, 6.0, 0.1), -0.25, (0.50, 0.44, 0.84, 1))
    fs = [P("nachbar", -2.3, 3.5, 0.15, "froh", z=1.0), P("nachbarin", -0.85, 3.6, -0.05, "froh", z=1.0), P("nachbar2", 1.7, 3.0, -0.15, "froh", z=1.15),
          P("oma", 0.5, 5.4, 0, "platt", z=1.1)]
    if aktion in ("sofas", "moebel"):
        g, st = _stuhlgus(1.35, 0.9, -0.3)
    if aktion == "knapp":
        sl = X.hausschuh((0.6, 0.2, 0.25))

    def posieren(t):
        glut(t, 1)
        ruhe(fs, t)
        for i, f in enumerate(fs):
            if aktion == "moebel":
                beide(f, (0.9, -0.1, 0.1 + 0.3 * B.welle(t, 1.6, i)))
                f.wurzel.rotation_euler.y += 0.10 * B.welle(t, 0.8, i * 1.3)
                blick(f, f.wurzel.location.x * 0.6, -3, 1, 0)
                f.kopf.rotation_euler.x += 0.18
                B.glotzen(f, 0.6)
            elif aktion == "sofas":
                if i < 2:
                    B.sitzen(f, 0.10)
                    f.wurzel.location.z += 0.0
                B.arm(f, 1, (0.5, -0.4, 0.5), (0.3 * B.welle(t, 1.8, i), -0.1, 1.0), 1.0 * (i != 1))
            elif aktion == "te":
                te(f, B.weich(t, 0.3 + 0.12 * i, 0.45 + 0.12 * i))
                f.kopf.rotation_euler.x += 0.10 * an_aus(t, 0.8 + 0.1 * i, 1.0 + 0.1 * i)
            elif aktion == "umschau":
                s = [-1, 1, -1, 1][i]
                B.kopf_drehen(f, s * 0.9 * (B.weich(t, 0.3, 0.5) - 2 * B.weich(t, 1.0 + 0.1 * i, 1.25 + 0.1 * i) + B.weich(t, 1.9, 2.1)))
                B.glotzen(f, 0.5)
                if i == 2:
                    zucken(f, an_aus(t, 1.5, 2.3))
            elif aktion == "knapp":
                f.kopf.rotation_euler.x += 0.25
                beide(f, (0.9, -0.1, 0.2))
        if g:
            # huepft mit dem Stuhl unter sich, Zentimeter fuer Zentimeter
            a = (t * 1.7) % 1.0
            h = 0.28 * math.sin(PI * min(1, a / 0.6)) if a < 0.6 else 0
            x = 1.35 - 0.10 * (int(t * 1.7) + B.weich(a, 0.1, 0.5))
            g.zuruecksetzen()
            g.wurzel.location = (x, 0.9, h)
            B.sitzen(g, 0.95 + 0.10)
            g.wurzel.location.z += h * 0.2
            beide(g, (0.25, 0.1, -1.0), (0.1, -0.1, -1.0))
            B.leben(g, t)
            st.location = (x, 0.9, 0.08 + h)
        if aktion == "knapp":
            sl.location.z = 0.22 - 0.05 * t + 0.03 * B.welle(t, 0.6)
            sl.rotation_euler.y = 0.3 + 0.1 * B.welle(t, 0.5)
    k = kam(0, -7.2, 4.4, 1.45, 35) if aktion != "knapp" else kam(0, -4.2, 1.1, 1.58, 32)
    return Szene(*k, posieren, 3.0)


def bus11():
    """Der Bus von innen voller Kissen, zwei schauen gerade noch heraus."""
    S._leer(S.RAUMLICHT)
    gelb, glas = (0.98, 0.78, 0.26, 1), (0.60, 0.86, 1.0, 1)
    S._waende(3.9, 9, 6.0, gelb, seed=2)
    F.klotz("busboden", (0, 2, -0.1), (4, 8, 0.1), (0.5, 0.52, 0.58, 1), bevel=0)
    for x in (-1.9, 1.9):
        F.klotz("scheibe", (x, 8.68, 4.1), (1.5, 0.05, 0.95), glas, bevel=0.05, glut=0.5)
    for sx in (-1, 1):
        for i in range(4):
            F.klotz("fenster", (sx * 3.6, 0.8 + i * 2.1, 4.0), (0.05, 0.85, 0.85), glas, bevel=0.05, glut=0.5)
        F.klotz("haltestange", (sx * 1.5, 3.6, 5.3), (0.05, 5.0, 0.05), (0.9, 0.9, 0.94, 1), bevel=0.02)
    R.deckenlampe(x=0, y=3.6, z=5.8, an=True)
    rnd = random.Random(11)
    k = []
    for i in range(150):
        x, y = rnd.uniform(-3.3, 3.3), rnd.uniform(0.8, 8.2)
        z = rnd.uniform(0.2, 1.0 + 0.24 * y)
        o = F.klotz("kissen", (x, y, z), (0.55, 0.42, 0.20), L.streu(party.BUNT[i % 5], rnd), bevel=0.16, rot=(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3)))
        k.append((o, z, rnd.random() * 6))
    fs = [P("nachbarin2", -1.2, 4.6, 0.1, "froh", z=-0.6), P("nachbar3", 1.3, 5.8, -0.1, "platt", z=-0.1), P("oma", 0.1, 7.2, 0, "froh", z=0.6)]

    def posieren(t):
        ruhe(fs, t)
        ruck = 0.07 * abs(B.welle(t, 1.6))
        for o, z, ph in k:
            o.location.z = z + ruck * (1 + 0.5 * math.sin(ph))
        for i, f in enumerate(fs):
            f.wurzel.location.z += ruck
            f.wurzel.rotation_euler.y += 0.06 * B.welle(t, 0.8)
            B.arm(f, i % 2, (0.4, -0.2, 1.0), (0.05, 0, 1.0))
    return Szene(*kam(0, -4.0, 3.7, 1.50, 34), posieren, 2.5)


def laden11():
    """Oma paddelt auf einem Buerostuhl mit dem Besen durch den Laden."""
    S._leer(S.RAUMLICHT)
    S._waende(11, 9, 7.4, (0.62, 0.84, 0.66, 1), seed=6)
    glut = X.gluehboden(10.5, -6.0, 8.8, seed=6, licht=60)
    F.klotz("grund", (0, 2, -0.1), (11, 8, 0.05), (0.8, 0.7, 0.6, 1), bevel=0)
    R.deckenlampe(x=-2.4, y=4.6, z=6.3, an=True)
    R.deckenlampe(x=2.4, y=4.6, z=6.3, an=True)
    rnd = random.Random(8)
    for x in (-3.2, 0.2, 3.6):
        F.klotz("regalrueck", (x, 8.3, 2.6), (1.6, 0.06, 2.6), R.HOLZ_HELL, bevel=0.02)
        for z in (0.9, 2.2, 3.5, 4.8):
            F.klotz("regalbrett", (x, 7.9, z), (1.6, 0.45, 0.06), R.HOLZ, bevel=0.02)
            for i in range(6):
                h = rnd.uniform(0.22, 0.42)
                F.klotz("ware", (x - 1.25 + i * 0.5, 7.75, z + 0.06 + h), (0.17, 0.15, h), L.streu(party.BUNT[rnd.randrange(5)], rnd), bevel=0.04)
    st = X.buerostuhl((0, 3, 0.05))
    o = P("oma", 0, 3, 0, "froh")
    korb = F.leer("korb", (0, -0.85, 1.35), o.wurzel)
    F.klotz("korb", (0, 0, 0), (0.42, 0.28, 0.20), (0.80, 0.58, 0.34, 1), bevel=0.05, eltern=korb)
    for i in range(4):
        F.kugel("apfel", (-0.24 + i * 0.16, 0, 0.24), 0.13, party.BUNT[i % 3], 2, korb)
    besen = F.leer("besen")
    F.klotz("besenstiel", (0, 0, 0), (0.045, 0.045, 1.45), R.HOLZ_HELL, bevel=0.01, eltern=besen)
    F.klotz("besenkopf", (0, 0, -1.5), (0.30, 0.10, 0.22), (0.96, 0.78, 0.30, 1), bevel=0.04, eltern=besen)

    def posieren(t):
        glut(t, 1)
        zug = B.welle(t, 0.75)
        x = -2.4 + 1.15 * t + 0.12 * B.welle(t, 0.75, 1.0)
        d = 0.55 + 0.25 * zug
        st.location, st.rotation_euler = (x, 3.0, 0.08), (0, 0, d)
        o.zuruecksetzen()
        o.wurzel.location = (x, 3.0, 0)
        o.wurzel.rotation_euler.z = d
        B.sitzen(o, 1.28)
        B.leben(o, t)
        B.arm(o, 0, (0.1, -0.8, 0.1), (0.3, -0.7, 0.2))
        B.arm(o, 1, (0.3, -0.8, -0.5), (0.3, -0.7, -0.4))
        besen.location = (x + 1.25, 2.1 + 0.25 * zug, 1.75)
        besen.rotation_euler = (0.45 * zug, 0.25, 0)
    return Szene(*kam(0, -5.6, 3.6, 1.50, 35), posieren, 3.0)


WEISS = (0.99, 0.98, 1.0, 1)


def _braut(**kw):
    f = P("nachbarin2", **{**dict(hemd=WEISS, hose=WEISS, a="froh"), **kw})
    t = [F.klotz("kleid", (0, 0, 0.72 + i * 0.28), (0.72 - 0.11 * i, 0.60 - 0.08 * i, 0.16), WEISS, bevel=0.06, eltern=f.wurzel) for i in range(4)]
    t += [F.klotz("schleier", (0, 0.66, -0.25), (0.72, 0.05, 1.05), (0.94, 0.95, 1.0, 1), bevel=0.03, eltern=f.kopf, rot=(-0.12, 0, 0))]
    for i in range(5):
        t.append(F.kugel("bluete", (-0.56 + i * 0.28, -0.35, 0.78), 0.14, party.BUNT[i], 2, f.kopf))
    f.teile.extend(t)
    return f


def hochzeit(aktion="wurf"):
    """wurf   ab "wirft" fliegt die Braut quer durch die Kapelle
    torte  sie steckt in der Hochzeitstorte, Daumen hoch"""
    geburtstag._kapelle()
    glut = X.gluehboden(10.5, -6.0, 5.1, seed=2, licht=60, hoch=0.13)
    f = _braut(x=0, y=3)
    W = 0.6
    if aktion == "wurf":
        gs = [P("papa", -2.5, 6.0, 0.6, "schreck", z=0.46), P("nachbar", -1.4, 6.4, 0.5, "schreck", z=0.46), P("nachbar2", 2.3, 6.2, -0.6, "froh", z=0.46, hemd=(0.12, 0.12, 0.16, 1), hose=(0.12, 0.12, 0.16, 1))]

        def posieren(t):
            glut(t, 1)
            ruhe([f] + gs, t)
            a = max(0.0, min(1.0, (t - W) / 1.1))
            w = B.weich(t, W - 0.15, W + 0.05)
            for g in gs[:2]:
                beide(g, (0.3, -0.9, -0.2 + 0.9 * w), (0.1, -0.6, 0.2 + 0.8 * w))
                blick(g, B.misch(-2, 2, a), 4)
            beide(gs[2], (0.1, -1.0, 0.0))
            blick(gs[2], B.misch(-2, 2, a), 4)
            W_ = f.wurzel
            W_.location = (B.misch(-3.1, 1.3, a), 4.2, 2.1 + 1.9 * math.sin(PI * a) - 0.2 * (1 - w))
            W_.rotation_euler = (0, 1.35, 0) if a < 1 else (0, 1.35, 0)
            W_.rotation_euler.x = 0.25 * B.welle(t, 1.2)
            beide(f, (0.35, -0.2, 1.0), (0.1, 0, 1.0))
            f.hueften[0].rotation_euler.x = 0.5 * B.welle(t, 3)
            f.hueften[1].rotation_euler.x = -0.5 * B.welle(t, 3)
            B.bruellen(f, t, 0.9 * w * (a < 1))
        return Szene(*kam(0, -4.8, 3.9, 1.50, 35), posieren, 2.2, dict(wirft=W))
    F.klotz("tortentisch", (0, 3.0, 0.55), (2.0, 1.1, 0.55), (0.96, 0.96, 1.0, 1), bevel=0.05)
    for i, (r, z) in enumerate(((1.55, 1.10), (1.15, 1.85))):
        h = F.leer("etage", (0, 3.0, z))
        formen.prisma("etage", formen.scheibe(r, 28), 0, 0.72, party.CREME, h, 0.06)
        for k in range(18):
            a = k * math.tau / 18
            F.kugel("sahne", (r * math.cos(a), r * math.sin(a), 0.72), 0.16, party.ROSA, 2, h)
    rnd = random.Random(3)
    for i in range(22):
        F.kugel("klecks", (rnd.uniform(-2.6, 2.6), rnd.uniform(1.6, 3.4), rnd.uniform(1.12, 1.2) if i % 2 else 0.25), rnd.uniform(0.07, 0.2), party.CREME, 2)
    f.wurzel.location = (0, 3.0, 1.15)
    f.grundstellung()
    k = [F.kugel("gesichtssahne", p, r, party.CREME, 2, f.kopf) for p, r in (((-0.45, -0.68, 0.30), 0.16), ((0.50, -0.68, -0.30), 0.13), ((0.1, -0.5, 0.62), 0.24))]
    f.teile.extend(k)
    dau = F.klotz("daumen", (0, -0.24, -0.66), (0.055, 0.14, 0.06), (0.95, 0.80, 0.68, 1), bevel=0.02, eltern=f.ellenbogen[1])

    def posieren(t):
        glut(t, 1)
        ruhe([f], t)
        w = B.weich(t, 0.4, 0.55)
        B.arm(f, 1, (0.55, -0.6, -0.1), (0.15, -0.35, 1.0), w)
        B.arm(f, 0, (0.9, 0, 0.1))
        f.wurzel.rotation_euler.y += 0.08 * B.welle(t, 0.8)
    return Szene(*kam(0, -4.2, 4.1, 1.47, 35), posieren, 2.2)


def _mopp(eltern=None):
    h = F.leer("mopp", (0, 0, 0), eltern)
    F.klotz("moppstiel", (0, 0, 0), (0.045, 0.045, 1.5), (0.30, 0.56, 0.86, 1), bevel=0.01, eltern=h)
    for i in range(9):
        a = i * 0.7
        F.klotz("moppfaden", (0.20 * math.cos(a), 0.14 * math.sin(a), -1.62), (0.07, 0.07, 0.20), (0.94, 0.92, 0.86, 1), bevel=0.03, eltern=h, rot=(0.3 * math.sin(a), -0.35 * math.cos(a), 0))
    return h


def stube11(aktion="mopp"):
    """mopp      Mama steht auf dem Sofa, den Wischmopp wie ein Zepter (mom)
    tritt     ihr Fuss senkt sich in Zeitlupe, bei "beruehrt" ist er unten
    frisst    bei "schluckt" versinken die Hausschuhe
    tisch     bei "tisch" versinkt der Couchtisch, bei "lasagne" die Lasagne
    ruelpst   eine riesige Blase waechst und platzt bei "platzt"
    lampe     Mama haengt an der Deckenlampe (mom)
    krawatte  der Boden traegt Krawatte und schaut sehr professionell
    rennt     bei "aus" geht die Glut aus, Mama rennt, schnappt einen Schuh,
              bei "an" glueht es wieder. Gus schafft draussen einen Schritt
    handy     das Handy auf dem Sofa klingelt ab "klingelt", darauf steht ME"""
    so, _ = wohnzimmer(fernseher=False)
    glut = X.gluehboden(10.0, -6.5, 8.6, seed=7, licht=60, hoch=0.14)
    BER, SCH, TI, LA, PL, AUS, AN, KL = 1.3, 0.7, 0.5, 1.3, 1.5, 0.3, 2.1, 0.5
    m = P("mom", 0, 5.0, 0, "neutral", z=0.98) if aktion not in ("krawatte", "handy", "tisch", "ruelpst") else None
    if aktion == "mopp":
        mo = _mopp()

        def posieren(t):
            glut(t, 1)
            ruhe([m], t)
            B.arm(m, 1, (0.5, -0.7, -0.2), (0.3, -0.6, 0.5))
            p = hand(m, 1)
            mo.location = (p.x + 0.05, p.y - 0.05, p.z - 0.45 + 0.1 * abs(B.welle(t, 1.0)))
            mo.rotation_euler = (0, 0.05, 0)
            B.arm(m, 0, (0.9, 0.1, -0.5), (-0.8, -0.3, -0.45))
            m.kopf.rotation_euler.y += 0.07 * B.welle(t, 0.6)
        return Szene(*kam(0, -2.2, 4.0, 1.50, 35), posieren, 2.5)
    if aktion in ("tritt", "frisst"):
        sl = [X.hausschuh(eltern=None) for _ in (0, 1)]

        def posieren(t):
            glut(t, 1)
            ruhe([m], t)
            r = t - BER if aktion == "tritt" else 9
            a = B.weich(t, 0.2, BER) if aktion == "tritt" else 1.0
            m.wurzel.location = (0, 4.9 - 1.0 * a, 1.0 - 0.72 * a)
            m.hueften[1].rotation_euler.x -= 0.75 * math.sin(PI * a) * (aktion == "tritt")
            beide(m, (0.8, 0, -0.2))
            if aktion == "tritt":
                for i, s in enumerate(sl):
                    bpy.context.view_layer.update()
                    p = m.hueften[i].matrix_world @ B.Vector((0, -0.07, -1.28))
                    s.location = p
                    s.rotation_euler = (m.hueften[i].rotation_euler.x, 0, 0)
            else:
                hoch = B.weich(t, SCH - 0.15, SCH + 0.1)
                m.wurzel.location.z = 0.28 + 4.5 * hoch
                B.glotzen(m, 1)
                beide(m, (0.3, -0.3, 1.0), w=hoch)
                k = B.weich(t, SCH, SCH + 1.0)
                for i, s in enumerate(sl):
                    s.location = ((-0.27, 0.27)[i], 3.8, 0.22 - 0.55 * k)
                    s.rotation_euler = (0.9 * k * (-1) ** i, 0.5 * k, 0)
        return Szene(*(kam(0, -1.0, 2.0, 1.42, 38) if aktion == "tritt" else kam(0, -1.6, 2.2, 1.33, 36)), posieren, 2.5, dict(beruehrt=BER) if aktion == "tritt" else dict(schluckt=SCH))
    if aktion == "tisch":
        ti = F.leer("couchtisch", (0, 2.4, 0.1))
        F.klotz("platte", (0, 0, 1.0), (1.7, 0.85, 0.08), R.HOLZ_HELL, bevel=0.04, eltern=ti)
        for sx in (-1, 1):
            for sy in (-1, 1):
                F.klotz("bein", (sx * 1.45, sy * 0.65, 0.48), (0.08, 0.08, 0.48), R.HOLZ, bevel=0.02, eltern=ti)
        la = R.lasagne((0, 2.4, 1.2), s=1.9)

        def posieren(t):
            glut(t, 1)
            a, b = B.weich(t, TI, TI + 0.6), B.weich(t, LA, LA + 0.5)
            ti.location.z = 0.1 - 1.6 * a
            ti.rotation_euler = (0.25 * math.sin(PI * a), 0.35 * a, 0)
            la.location = (0, 2.4, 1.2 - 0.95 * a - 0.9 * b + 0.25 * math.sin(PI * B.weich(t, TI + 0.5, TI + 0.8)))
            la.rotation_euler.y = 0.15 * B.welle(t, 1.2) * a + 0.9 * b
        return Szene(*kam(0, -3.6, 3.6, 1.38, 35), posieren, 2.5, dict(tisch=TI, lasagne=LA))
    if aktion == "ruelpst":
        bl = F.kugel("grosseblase", (0, 2.8, 0), 1.0, (1.0, 0.36, 0.05, 1), 4, glut=0.9)
        rnd = random.Random(9)
        sp = [(F.kugel("spritzer", (0, 0, 0), rnd.uniform(0.07, 0.17), (1.0, 0.50, 0.08, 1), 2, glut=1.2), rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.5, 1.2)) for _ in range(26)]
        # was vom Abendessen uebrig ist
        ga = F.klotz("gabel", (0, 0, 0), (0.03, 0.02, 0.35), (0.85, 0.86, 0.92, 1), bevel=0.01)

        def posieren(t):
            glut(t, 1)
            r = t - PL
            a = B.weich(t, 0.1, PL)
            s = (0.1 + 1.55 * a) * (1 + 0.05 * B.welle(t, 4) * a)
            bl.hide_render = bl.hide_viewport = r >= 0
            bl.scale, bl.location = (s, s, s * (0.92 + 0.08 * B.welle(t, 3))), (0, 2.8, 0.1 + 0.55 * s)
            for o, x, y, z in sp + [(ga, 0.15, -0.3, 1.5)]:
                o.hide_render = o.hide_viewport = not 0 <= r < 1.2
                q = max(0.0, r)
                o.location = (x * (1.2 + 2.6 * q), 2.8 + y * (1.2 + 1.5 * q), 1.0 + z * (0.8 + 4.5 * q) - 6.5 * q * q)
            ga.rotation_euler = (0, 9 * max(0, r), 0)
        return Szene(*kam(0, -4.0, 3.3, 1.44, 35), posieren, 2.5, dict(platzt=PL))
    if aktion == "lampe":
        la = F.leer("lampe", (0, 3.4, 7.3))
        F.klotz("kabel", (0, 0, -0.65), (0.03, 0.03, 0.65), (0.2, 0.2, 0.24, 1), bevel=0, eltern=la)
        F.klotz("schirm", (0, 0, -1.5), (0.95, 0.95, 0.22), (0.96, 0.66, 0.26, 1), bevel=0.10, eltern=la)
        F.klotz("schirmoben", (0, 0, -1.2), (0.55, 0.55, 0.14), (0.96, 0.66, 0.26, 1), bevel=0.06, eltern=la)
        m.wurzel.parent = la
        m.wurzel.location = (0, -0.25, -6.0)
        m.grundstellung()

        def posieren(t):
            glut(t, 1)
            la.rotation_euler.y = 0.16 * B.welle(t, 0.5)
            m.zuruecksetzen()
            B.leben(m, t)
            beide(m, (0.35, 0.05, 1.0), (0.02, 0, 1.0))
            for i in (0, 1):
                m.hueften[i].rotation_euler.x += (-1) ** i * 0.5 * B.welle(t, 1.6)
        return Szene(*kam(0, -3.6, 3.6, 1.53, 35), posieren, 2.5)
    if aktion == "krawatte":
        h = F.leer("bodengesicht", (0, 1.9, 0.2))
        for sx in (-1, 1):
            F.klotz("bodenauge", (sx * 0.85, 1.9, 0.10), (0.55, 0.55, 0.05), (1, 1, 1, 1), bevel=0.04, eltern=h)
            F.klotz("bodenbraue", (sx * 0.85, 2.62, 0.14), (0.55, 0.10, 0.05), (0.35, 0.05, 0.02, 1), bevel=0.02, eltern=h)
        pu = [F.klotz("bodenpupille", (sx * 0.85, 1.75, 0.17), (0.24, 0.24, 0.03), (0.05, 0.05, 0.07, 1), bevel=0.02, eltern=h) for sx in (-1, 1)]
        F.klotz("bodenmund", (0, 0.85, 0.12), (0.55, 0.06, 0.04), (0.35, 0.05, 0.02, 1), bevel=0.02, eltern=h)
        blau = (0.14, 0.34, 0.80, 1)
        formen.prisma("knoten", [(-0.34, 0.30), (0.34, 0.30), (0.20, -0.14), (-0.20, -0.14)], 0.05, 0.24, blau, h, 0.04)
        sch = formen.prisma("schlips", [(-0.20, -0.16), (0.20, -0.16), (0.52, -2.3), (0, -2.9), (-0.52, -2.3)], 0.05, 0.18, blau, h, 0.04)
        for i in range(4):
            F.klotz("streifen", (0, -0.6 - 0.45 * i, 0.19), (0.24 + 0.055 * i, 0.06, 0.008), (0.98, 0.84, 0.3, 1), bevel=0, eltern=h, rot=(0, 0, 0.35))

        def posieren(t):
            glut(t, 1)
            h.location.z = 0.2 + 0.05 * B.welle(t, 0.5)
            s = 0.16 * (B.weich(t, 0.5, 0.6) - 2 * B.weich(t, 1.3, 1.4) + B.weich(t, 2.0, 2.1))
            for sx, o in zip((-1, 1), pu):
                o.location.x = sx * 0.85 + s
        return Szene((0, -3.4, 7.0), 35, (0.72, 0, 0), posieren, 2.5)
    if aktion == "rennt":
        g, st = G.bauen(pos=(2.4, 10.3, 2.0), tun="lurking", drehung=0.6), besprechung.stuhl(2.4, 10.35, 0.6, farbe=(0.30, 0.56, 0.86, 1), hoehe=1.1)
        st.location.z = 0.9
        sl = X.hausschuh((0.3, 2.9, 0.2))

        def posieren(t):
            an = 1 - B.weich(t, AUS, AUS + 0.12) + B.weich(t, AN, AN + 0.12)
            glut(t, an)
            m.zuruecksetzen()
            B.leben(m, t, 0.3)
            # Hinweg, greifen, Rueckweg, Sprung aufs Sofa
            hin, her = B.weich(t, AUS + 0.15, 1.05), B.weich(t, 1.25, 1.95)
            te(m, 1 - B.weich(t, AUS + 0.1, AUS + 0.2))
            x = B.misch(B.misch(0.0, 0.7, hin), 0.0, her)
            y = B.misch(B.misch(5.0, 3.6, hin), 5.0, her)
            runter = B.weich(t, AUS + 0.15, AUS + 0.35) * (1 - B.weich(t, 1.75, 1.95))
            m.wurzel.location = (x, y, 0.98 * (1 - runter) + 0.06)
            if runter > 0.9:
                m.wurzel.rotation_euler.z = 0.42 if her <= 0 else PI + 0.42
                B.gehen(m, t, 3.4)
            b = an_aus(t, 1.02, 1.2, 0.08)
            m.wurzel.rotation_euler.x += 0.6 * b
            B.arm(m, 0, (0.1, -0.9, -0.5), w=b)
            jub = B.weich(t, AN, AN + 0.15)
            B.arm(m, 0, (0.3, -0.2, 1.0), (0.05, 0, 1.0), jub)
            if t > 1.15:
                sl.location = hand(m, 0) + B.Vector((0, 0, 0.1))
            else:
                sl.location = (0.3, 2.9, 0.2)
            # Gus: springt los, ein Schritt, sofort zurueck auf den Stuhl
            g.zuruecksetzen()
            B.leben(g, t)
            s = B.weich(t, AUS + 0.2, AUS + 0.6) - B.weich(t, AN - 0.05, AN + 0.15)
            g.wurzel.location = (2.4 - 0.9 * s, 10.3, 2.0 - 1.1 * s)
            B.glotzen(g, B.weich(t, AN - 0.05, AN))
            if 0.05 < s and t < AN - 0.9:
                B.gehen(g, t, 2.5)
        return Szene(*kam(0.5, -6.2, 4.0, 1.47, 35), posieren, 3.0, dict(aus=AUS, an=AN))
    hy, setzen = X.handy((0, 4.35, 2.05), s=1.25)
    hy.rotation_euler.x = -0.25

    def posieren(t):
        glut(t, 1)
        setzen(t, 1.0 if t >= KL else 0.0)
    return Szene(*kam(0, -1.2, 3.3, 1.40, 36), posieren, 2.5, dict(klingelt=KL))


def frueher(aktion="junge"):
    """Alles in braunen Erinnerungsfarben.
    junge  ein kleiner Junge springt bei "springt" auf einen Stuhl und bruellt
           (nur von hinten, wer es ist bleibt offen)
    weg    Junge weg, der Stuhl steht allein da"""
    braun = (0.72, 0.56, 0.38, 1)
    S._leer(((1.0, 0.86, 0.66, 1), 0.85))
    S._waende(10, 9, 7.2, braun, seed=3)
    L.dielenboden(10, 9, (0.50, 0.36, 0.24, 1), seed=3, brett=0.6)
    R.bild(x=-2.3, z=4.8, tiefe=9, b=0.6, h=0.75, motiv=(0.62, 0.48, 0.34, 1))
    F.klotz("radio", (2.6, 7.9, 1.5), (0.8, 0.4, 0.5), (0.46, 0.30, 0.18, 1), bevel=0.15)
    F.klotz("radiotisch", (2.6, 7.9, 0.5), (0.9, 0.45, 0.5), (0.40, 0.28, 0.18, 1), bevel=0.05)
    F.klotz("fenster", (0.2, 8.7, 4.8), (1.1, 0.05, 1.0), (1.0, 0.92, 0.72, 1), bevel=0.02, glut=0.7)
    F.klotz("fensterkreuz", (0.2, 8.62, 4.8), (0.05, 0.04, 1.0), (0.44, 0.30, 0.20, 1), bevel=0)
    besprechung.stuhl(0, 3.4, PI, farbe=(0.52, 0.36, 0.22, 1), hoehe=1.1)
    R.deckenlampe(x=-2.2, y=4.6, z=6.3, an=True)
    R.deckenlampe(x=2.2, y=4.6, z=6.3, an=True)
    SP = 0.5
    k = F.figur(name="junge", pos=(0, 3.4, 0), drehung=PI, haut="hell", haar_farbe="braun", hemd=(0.60, 0.46, 0.30, 1), hose=(0.42, 0.32, 0.22, 1), gross=0.66) if aktion == "junge" else None
    st = [F.kugel("staubkorn", (0, 0, 0), 0.03, (1.0, 0.94, 0.78, 1), 1, glut=0.6) for _ in range(16)]

    def posieren(t):
        for i, o in enumerate(st):
            o.location = (-2.5 + (i * 1.37) % 5 + 0.2 * B.welle(t, 0.2, i), 1.5 + (i * 0.83) % 5, 1.5 + ((i * 0.61 + t * 0.15) % 4.0))
        if k:
            k.zuruecksetzen()
            B.leben(k, t)
            a = B.weich(t, SP, SP + 0.35)
            k.wurzel.location = (1.6 * (1 - a), 3.0 + 0.4 * a - 1.0 * (1 - a), 1.1 * a + 1.0 * math.sin(PI * a))
            jubeln(k, t, B.weich(t, SP + 0.35, SP + 0.5), 1.8)
    return Szene(*kam(0, -3.6, 3.2, 1.52, 35), posieren, 2.5, dict(springt=SP) if k else None)
