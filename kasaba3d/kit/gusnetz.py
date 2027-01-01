"""Folge 15, neue Fassung: Gus gegen das Internet."""
import random
from regie import *
import formen, party, wahl, zimmer, gegner, internet as I, kueche as KU, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

ZIEGEL = (0.80, 0.34, 0.28, 1)
WAND = (0.98, 0.80, 0.46, 1)
KABEL = (0.20, 0.62, 1.0, 1)


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, fass=False, mayo=False):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    if fass:
        I._fass(g)
    if mayo:
        I._mayo(g)
    GG._helm(g)
    return g


def rechnerfigur(**k):
    """Ein alter Rechner mit Armen, sehr von sich ueberzeugt."""
    def bau(w, kopf):
        b = (0.90, 0.86, 0.74, 1)
        t = [F.klotz("rechner", (0, 0.20, 1.15), (0.95, 0.60, 0.38), b, bevel=0.07, eltern=w),
             F.klotz("monitorgehaeuse", (0, 0.15, 2.85), (1.15, 0.72, 1.05), b, bevel=0.14, seg=4, eltern=w),
             F.klotz("monitorhals", (0, 0.20, 1.65), (0.30, 0.30, 0.20), b, bevel=0.04, eltern=w),
             F.klotz("monitorglas", (0, -0.585, 2.90), (0.95, 0.02, 0.80), (0.30, 0.62, 0.98, 1), bevel=0.05, eltern=w, glut=0.5),
             F.klotz("laufwerk", (0.35, -0.41, 1.25), (0.38, 0.02, 0.05), (0.2, 0.2, 0.24, 1), bevel=0.01, eltern=w),
             F.kugel("lampe", (-0.65, -0.42, 1.25), 0.07, (0.24, 0.90, 0.36, 1), 2, w, glut=1.5)]
        gegner._vor(kopf, 0.06)
        return t
    return zimmer.moebelfigur("rechner", bau, (0.90, 0.86, 0.74, 1), **{"ausdruck": "wut", **k})


def _maus():
    h = F.leer("maus")
    F.klotz("maus", (0, 0, 0), (0.24, 0.36, 0.14), (0.90, 0.86, 0.74, 1), bevel=0.10, seg=4, eltern=h)
    F.klotz("mauskabel", (0, 0.75, 0), (0.03, 0.45, 0.03), (0.3, 0.3, 0.34, 1), bevel=0.01, eltern=h)
    return h


S.STREITER["rechner"] = dict(wer=rechnerfigur, farben=((0.90, 0.86, 0.74, 1), (0.30, 0.62, 0.98, 1)), ding=_maus, fetzen=((0.08, 0.05, 0.08), (0.90, 0.86, 0.74, 1)))


# ------------------------------------------------------------ Haus mit Dach
def _dach(s=1.0):
    """Hausdach, Ursprung Mitte unten, 7 breit."""
    h = F.leer("hausdach")
    h.scale = (s,) * 3
    for sx in (-1, 1):
        q = F.leer("dachseite", (0, 0, 2.15), h, rot=(0, sx * 0.53, 0))
        F.klotz("dachflaeche", (sx * 2.05, 0, 0), (2.15, 2.1, 0.12), ZIEGEL, bevel=0.03, eltern=q)
        for i in range(5):
            F.klotz("ziegelreihe", (sx * (0.35 + 0.85 * i), 0, 0.14), (0.10, 2.14, 0.06), (0.66, 0.25, 0.22, 1), bevel=0.02, eltern=q)
    gi = formen.prisma("giebel", [(-3.3, 0.15), (3.3, 0.15), (0, 2.05)], -0.05, 0.05, WAND, h, 0.0)
    gi.rotation_euler, gi.location = (PI / 2, 0, 0), (0, -1.75, 0)
    F.klotz("schornstein", (1.5, 0.3, 2.0), (0.28, 0.28, 0.75), (0.72, 0.40, 0.34, 1), bevel=0.03, eltern=h)
    return h


def _haus():
    """Offenes Haus bei y=8, Oberkante 4.2."""
    y = 8.0
    F.klotz("hauswand", (0, y + 1.8, 2.1), (3.1, 0.12, 2.1), (0.84, 0.66, 0.38, 1), bevel=0)
    for sx in (-1, 1):
        F.klotz("hauswand", (sx * 3.0, y, 2.1), (0.12, 1.8, 2.1), WAND, bevel=0)
    F.klotz("hauswand", (0, y - 1.7, 2.1), (3.1, 0.12, 2.1), WAND, bevel=0.02)
    F.klotz("haustuer", (0, y - 1.85, 1.2), (0.62, 0.06, 1.2), (0.26, 0.56, 0.86, 1), bevel=0.03)
    F.kugel("knauf", (0.42, y - 1.95, 1.2), 0.08, R.MESSING, 2)
    for sx in (-1, 1):
        F.klotz("hausrahmen", (sx * 1.85, y - 1.84, 2.3), (0.62, 0.05, 0.66), (1, 1, 1, 1), bevel=0.02)
        F.klotz("hausscheibe", (sx * 1.85, y - 1.90, 2.3), (0.50, 0.03, 0.54), (0.55, 0.82, 0.98, 1), bevel=0)
    return y


def _stadt(seed, hoch=True):
    D.tag(seed=seed)
    if hoch:
        F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)


def _hebt():
    """Bei "hebt" fliegt das Dach weg, Oma winkt ihm froehlich nach."""
    _stadt(151)
    y = _haus()
    for x in (-7.2, 7.2):
        R.haus(x, 12, b=2.2, h=5.5, tiefe=1.6, reihen=2, seed=int(x), wand=party.BUNT[x > 0], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    d = _dach()
    o = P("oma", -0.9, y - 0.6, 0, "froh", z=1.7)
    a = P("papa", 1.1, y - 0.4, 0, "schreck", z=1.55)
    zi = [(F.klotz("ziegel", (0, 0, 0), (0.20, 0.14, 0.05), ZIEGEL, bevel=0.02), i) for i in range(20)]
    HE = 0.6

    def posieren(t):
        r = max(0.0, t - HE)
        v = B.weich(t, 0.1, HE) * (r == 0)
        d.location = (0.5 * r * r + 0.04 * B.welle(t, 12) * v, y, 4.2 + 0.1 * abs(B.welle(t, 7)) * v + 3.3 * r ** 1.3)
        d.rotation_euler = (0.10 * r, 0.22 * r + 0.05 * B.welle(t, 1.2) * min(1, r), 0.12 * r)
        ruhe([o, a], t)
        w = B.weich(t, HE + 0.3, HE + 0.45)
        B.arm(o, 1, (0.7, -0.1, 0.8), (0.55 * B.welle(t, 1.9), -0.1, 1.0), w)
        o.kopf.rotation_euler.x -= 0.20 * w
        B.huepfen(o, t, 1.9, 0.15, w)
        beide(a, (0.5, -0.3, 1.0), (-0.45, -0.1, 0.8), w)
        B.bruellen(a, t, w)
        B.glotzen(a, w)
        for k, i in zi:
            _zeigen(k, 0 < r < 1.3)
            x = -3 + 6 * ((i * 7) % 20) / 19
            k.location = (x * (1 + 0.5 * r), y - 2.2 - 1.2 * r, max(0.05, 4.3 + (0.8 + (i * 37 % 11) * 0.45) * r - 5 * r * r))
            k.rotation_euler = (7 * r, 5 * r + i, 0)
    return Szene(*kam(0, -7.0, 4.4, 1.59, 33), posieren, 2.6, dict(hebt=HE))


def _prinz():
    """Oma stopft das Dach in den Briefkasten, bei "daumen" kommt ein Daumen
    zurueck."""
    _stadt(152, False)
    D.hausreihe(seed=11)
    I._briefkasten(1.05, 3.6, 1.15)
    d = _dach()
    o = P("oma", -1.45, 3.3, 0.8, "froh")
    ha = F.leer("prinzenhand", (1.05, 2.9, 2.55))
    gold = (1.0, 0.78, 0.20, 1)
    F.klotz("prinzaermel", (0, 0.35, 0), (0.24, 0.45, 0.24), (0.52, 0.22, 0.66, 1), bevel=0.06, eltern=ha)
    F.klotz("prinzreif", (0, -0.08, 0), (0.28, 0.07, 0.28), gold, bevel=0.03, eltern=ha)
    F.klotz("prinzhand", (0, -0.38, 0), (0.24, 0.26, 0.22), F.HAUT["mittel"], bevel=0.08, eltern=ha)
    F.klotz("prinzdaumen", (0, -0.42, 0.38), (0.10, 0.11, 0.24), F.HAUT["mittel"], bevel=0.05, eltern=ha)
    F.klotz("prinzring", (0, -0.42, 0.34), (0.12, 0.13, 0.04), gold, bevel=0.01, eltern=ha)
    WE, DA = 0.9, 1.6
    loch = B.Vector((1.05, 2.6, 2.5))

    def posieren(t):
        ruhe([o], t)
        a, w = B.weich(t, 0.15, WE - 0.1), B.weich(t, WE - 0.1, WE + 0.25)
        d.location = B.Vector((-1.0, 2.9, 4.4)).lerp(loch + B.Vector((-0.1, -0.5, 0.2)), a) + B.Vector((0.05 * B.welle(t, 11) * (0 < w < 1), 0.9 * w, 0))
        s = (0.50 - 0.22 * a) * (1 - 0.92 * w)
        d.scale = (s * (1 - 0.3 * w * (1 - w)), s, s)
        d.rotation_euler = (0, 0.35 * a + 0.1 * B.welle(t, 2), 0.2 * a)
        for q in d.children_recursive:
            if q.type == 'MESH':
                q.hide_render = q.hide_viewport = w >= 1
        beide(o, (0.35, -0.5, 0.9), (0.0, -0.3, 1.0), 1 - a)
        beide(o, (0.15, -1.0, 0.15), w=a * (1 - B.weich(t, WE + 0.3, WE + 0.45)))
        k = B.weich(t, DA, DA + 0.10)
        ha.location.y = 3.7 - 1.25 * k - 0.08 * math.sin(PI * B.weich(t, DA + 0.1, DA + 0.3))
        _zeigen(ha, k > 0)
        jubeln(o, t, B.weich(t, DA + 0.15, DA + 0.3), 2.0)
    return Szene(*kam(0, -5.0, 3.8, 1.49, 35), posieren, 2.6, dict(weg=WE, daumen=DA))


def _login(aktion):
    """login: er haut mit Helm in die Tasten. sicher: Gus nah, blaues Licht.
    augen: die Werbung spiegelt sich in seinen Augen, ab "sieht"."""
    wohnzimmer(fernseher=False)
    F.klotz("schreibtisch", (0, 2.9, 1.72), (1.9, 0.75, 0.08), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("tischbein", (sx * 1.7, 2.9, 0.82), (0.09, 0.6, 0.82), R.HOLZ, bevel=0.02)
    X.buerostuhl((0, 4.35, 0.0), 0.0)
    g = _gus(0, 4.2, 0)
    la = R.lichtquelle((0, 1.9, 2.6), 22, (0.45, 0.75, 1.0))
    if aktion == "login":
        h, _ = S.laptop((0, 2.55, 1.80), s=1.5)
        h.rotation_euler.z = PI
        ta = [(F.klotz("flugtaste", (0, 0, 0), (0.07, 0.07, 0.04), ((0.2, 0.2, 0.25, 1), (0.9, 0.9, 0.94, 1))[i % 2], bevel=0.02), i) for i in range(18)]

        def posieren(t):
            g.zuruecksetzen()
            B.sitzen(g, 1.15)
            B.leben(g, t)
            for i in (0, 1):
                k = abs(B.welle(t, 4.5, i * PI / 2))
                B.arm(g, i, (0.25, -0.8, 0.15 + 0.35 * k), (-0.2, -0.95, -0.25 + 0.5 * k))
            g.wurzel.rotation_euler.x += 0.10
            B.bruellen(g, t, 0.8)
            la.data.energy = 22 * (1 + 0.3 * B.welle(t, 5))
            for o, i in ta:
                k = (t * 1.7 + i / 18) % 1
                a = i * 2.4
                o.location = (1.5 * math.cos(a) * k, 2.9 + 0.5 * math.sin(a) * k, 1.95 + (3.4 + i % 3) * k - 4.2 * k * k)
                o.rotation_euler = (9 * k, 7 * k, i)
        return Szene(*kam(0, -3.0, 3.9, 1.47, 35), posieren, 2.4)
    bi = []
    if aktion == "augen":
        for a in g.augen:
            h = F.leer("spiegelung", (a.location.x, -0.79, a.location.z - 0.09), g.kopf)
            I._anzeige(h, "boot", 0.19)
            bi.append(h)
    SI = 0.6

    def posieren(t):
        g.zuruecksetzen()
        B.sitzen(g, 1.15)
        B.leben(g, t, 0.3)
        if aktion == "sicher":
            B.verschraenken(g)
            for a in g.augen:
                a.scale.z *= 0.6
            g.kopf.rotation_euler.x -= 0.08
            B.kopf_drehen(g, 0.14 * B.welle(t, 0.5))
            B.bruellen(g, t, 0.9)
            return
        w = B.weich(t, SI, SI + 0.15)
        for a in g.augen:
            a.scale.x *= 1 + 0.45 * w
            a.scale.z *= 1 + 0.45 * w
        beide(g, (0.45, -0.6, 0.0), (-0.45, -0.5, 1.0), w)
        la.data.energy = 22 + 22 * w
        g.wurzel.location.y -= 0.35 * B.weich(t, SI, 2.4)
        for h in bi:
            _zeigen(h, w > 0.3)
            h.scale = (w * 0.95, 1, w * 0.95)
            h.location.y = -0.80
        for o in g.kopf.children:
            if o.name.startswith("braue"):
                o.rotation_euler.y *= 1 - w
                o.location.z += 0.10 * w
    return Szene(*(kam(0, -0.5, 3.75, 1.53, 35) if aktion == "sicher" else kam(0, 0.3, 3.55, 1.55, 36)), posieren, 2.5, dict(sieht=SI) if aktion == "augen" else None)


def _tunnel():
    """Gus im Fass rennt am leuchtenden Kabel entlang, auf uns zu."""
    S._leer(((0.20, 0.26, 0.60, 1), 0.35))
    for i in range(16):                                  # Ringe bis ganz hinten
        y = -4 + i * 3.0
        for j in range(12):
            a = j * math.tau / 12 + 0.26
            F.klotz("tunnelstein", (3.6 * math.cos(a), y, 3.2 + 3.6 * math.sin(a)), (0.16, 1.45, 0.96), ((0.20, 0.22, 0.42, 1), (0.25, 0.28, 0.52, 1))[(i + j) % 2], bevel=0.03, rot=(0, -a, 0))
    F.klotz("tunnelboden", (0, 18, 0.02), (2.6, 24, 0.12), (0.17, 0.18, 0.34, 1), bevel=0)
    F.kugel("tunnelende", (0, 44, 3.2), 3.0, (0.55, 0.85, 1.0, 1), 3, glut=2.0)
    F.klotz("kabel", (1.25, 18, 0.28), (0.16, 24, 0.16), KABEL, bevel=0.07, glut=0.9)
    for x, z, c in ((-3.0, 2.0, (0.95, 0.30, 0.34, 1)), (-3.15, 2.5, (1.0, 0.78, 0.22, 1)), (3.05, 2.2, (0.34, 0.86, 0.46, 1))):
        F.klotz("wandkabel", (x, 18, z), (0.08, 24, 0.08), c, bevel=0.03, glut=0.5)
    pa = [F.kugel("datenpaket", (0, 0, 0), 0.27, (0.85, 0.97, 1.0, 1), 2, glut=3.0) for _ in range(6)]
    sch = []
    for i, (tx, c) in enumerate((("CATS", party.BUNT[0]), ("LIES", party.BUNT[1]), ("MORE LIES", party.BUNT[2]), ("RECIPES", party.BUNT[3]))):
        h = F.leer("tunnelschild")
        F.klotz("schild", (0, 0, 0), (0.95, 0.05, 0.32), (0.96, 0.97, 1.0, 1), bevel=0.04, eltern=h, glut=0.3)
        formen.text(tx, (0, -0.07, 0), 0.36, (0.16, 0.20, 0.44, 1), h, breit=1.7)
        sch.append(h)
    li = [R.lichtquelle((0, y, 5.2), 200, (0.60, 0.80, 1.0)) for y in (1.0, 9.0, 18.0)]
    R.lichtquelle((-0.5, 0.2, 4.2), 170, (1.0, 0.90, 0.78))
    g = _gus(-0.25, 4.0, 0.0, 0.12, fass=True, mayo=True)

    def posieren(t):
        ruhe([g], t)
        g.wurzel.location.y = 4.6 - 0.5 * t
        B.gehen(g, t, 4.2, 1.1, 1.0, arme=(False, False))
        g.wurzel.rotation_euler.x += 0.18
        g.wurzel.rotation_euler.y += 0.10 * B.welle(t, 2.1)
        g.wurzel.location.z += 0.15 * abs(B.welle(t, 4.2))
        B.faust(g, t, 1, 1)
        B.arm(g, 0, (0.4, -0.8, 0.2 + 0.4 * B.welle(t, 2.1)), (0.1, -0.8, 0.6))
        B.bruellen(g, t, 1)
        for i, o in enumerate(pa):
            k = (t * 0.55 + i / 6) % 1
            o.location = (1.25, 40 - 44 * k, 0.34)
        for i, h in enumerate(sch):
            k = (t * 0.28 + i / 4 + 0.1) % 1
            h.location = ((-1.85, 1.9)[i % 2], 2.0 + 26 * k, 4.9)        # er laeuft an ihnen vorbei
            h.rotation_euler = (0, 0.04 * B.welle(t, 1, i), (0.25, -0.25)[i % 2])
    return Szene(*kam(0, -3.6, 3.3, 1.53, 32), posieren, 2.8)


def _ende(aktion):
    """Das Ende des Internets. gans: bei "dreht" dreht sich der Stuhl, sie hat
    seine Hose an. source: Gus bruellt, sie hebt die Fluegel."""
    wahl._saal((0.34, 0.40, 0.66, 1))
    rnd = random.Random(21)
    bunt = ((0.50, 0.84, 1.0, 1), (1.0, 0.78, 0.40, 1), (0.98, 0.62, 0.72, 1), (0.60, 0.90, 0.62, 1), (0.80, 0.68, 0.98, 1))
    ws = []
    for i in range(24):
        sp, ze = i % 4, i // 4
        w = I._bildschirm((sp - 1.5) * 1.62, 8.0 - 0.1 * rnd.random(), 1.1 + ze * 1.13, 0.72, 0.48, bunt[(i * 3 + ze) % 5], rot=(0, rnd.uniform(-0.04, 0.04), 0))
        I._gansbild(w, 1.15, rnd.randrange(5))
        ws.append(w)
    gx = 0.0 if aktion == "gans" else 1.25
    st = X.buerostuhl((gx, 5.0, 0))
    st.scale = (1.25, 1.25, 1.0)
    F.klotz("lehne", (0, 0.56, 1.95), (0.62, 0.08, 0.80), (0.20, 0.24, 0.34, 1), bevel=0.08, eltern=st)
    ga = X.gans_im_amt((gx, 5.0, 0), 0, 1.45)
    c = G.AUSSEHEN["hose"]
    F.klotz("gansbund", (0, 0.10, 0.74), (0.47, 0.68, 0.19), c, bevel=0.06, eltern=ga.wurzel)
    for b in ga.beine:
        F.klotz("ganshosenbein", (0, 0, -0.24), (0.18, 0.20, 0.30), c, bevel=0.04, eltern=b)
    for sx in (-1, 1):                                    # Kopfhoerer
        F.klotz("kopfhoerer", (sx * 0.30, -0.02, 0.10), (0.07, 0.14, 0.16), (0.92, 0.24, 0.34, 1), bevel=0.05, eltern=ga.kopf)
    g = _gus(-1.5 if aktion == "gans" else -1.25, 1.5 if aktion == "gans" else 3.2, PI - 0.55 if aktion == "gans" else 1.0, fass=True, mayo=True)
    DR = 0.7

    def posieren(t):
        for i, w in enumerate(ws):
            w.location.z = 1.1 + (i // 4) * 1.13 + 0.03 * B.welle(t, 2, i * 1.7)
        ga.zuruecksetzen()
        ga.leben(t)
        d = PI * (1 - B.weich(t, DR, DR + 0.7)) if aktion == "gans" else -0.55
        st.rotation_euler.z = d
        ga.wurzel.location = (gx, 5.0, 1.15)
        ga.wurzel.rotation_euler.z = d
        for i, b in enumerate(ga.beine):
            b.rotation_euler.x = -1.25 + 0.15 * B.welle(t, 1.2, i)
        ruhe([g], t)
        if aktion == "gans":
            ga.flattern(t, 0.5 * (t < DR), 6)
            ga.schnabel(0.6 * abs(B.welle(t, 2.5)) * (t > DR + 0.9))
            w = B.weich(t, DR + 0.5, DR + 0.65)
            beide(g, (0.9, -0.1, 0.6), (0.4, -0.1, 1.0), w)
            g.wurzel.location.z += 0.35 * math.sin(PI * B.weich(t, DR + 0.5, DR + 0.8))
        else:
            B.arm(g, 1, (0.05, -1.0, 0.15 + 0.12 * B.welle(t, 3)))
            B.faust(g, t, 0, 1)
            B.bruellen(g, t, 1)
            B.huepfen(g, t, 2.4, 0.25)
            w = B.weich(t, 0.45, 0.6)
            ga.flattern(t, 0.9 * w, 3)
            ga.hals.rotation_euler.x -= 0.25 * w
            ga.schnabel(0.7 * w)
            st.location.y = ga.wurzel.location.y = 5.0 + 0.6 * B.weich(t, 0.45, 1.2)
    return Szene(*kam(0, -4.6, 3.9, 1.52, 35), posieren, 2.6, dict(dreht=DR) if aktion == "gans" else None)


def _zurueck():
    """Alles fliegt zurueck: "sofa", "tuer", "hose" landet auf Gus' Kopf,
    "dach" sitzt wieder drauf."""
    _stadt(153)
    y = _haus()
    for x in (-7.2, 7.2):
        R.haus(x, 12, b=2.2, h=5.5, tiefe=1.6, reihen=2, seed=int(x), wand=party.BUNT[x > 0], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
    d = _dach()
    o = P("oma", -0.9, y - 0.6, 0, "froh", z=1.7)
    g = _gus(-0.9, 3.3, 0.15, fass=True, mayo=True)
    so = X.sofa((0, 0, 0), 0, (0.72, 0.24, 0.30, 1))
    tu, _ = X.freie_tuer((0, 0, 0), farbe=X.TUERFARBEN[1])
    ho = I._hose()
    SO, TU, HO, DA = 0.35, 0.65, 1.15, 1.6
    st = [KU.staub((1.9, 4.0, 0.2), n=7, seed=1), KU.staub((-2.7, 4.6, 0.2), n=7, seed=2), KU.staub((0, y - 2.2, 4.2), n=10, seed=3)]

    def fall(ob, t, a, von, nach, dreh, s=1.0):
        k = max(0.0, min(1.0, 1 + (t - a) / 0.4))
        n = math.exp(-max(0, t - a) * 6) * (t > a)
        ob.location = B.Vector(von).lerp(B.Vector(nach), k * k) + B.Vector((0, 0, 0.25 * abs(math.sin(max(0, t - a) * 14)) * n))
        ob.rotation_euler = (dreh[0] * (1 - k), dreh[1] * (1 - k), dreh[2])
        ob.scale = (s * (1 + 0.15 * n), s, s * (1 - 0.18 * n))
        for q in ob.children_recursive:
            if q.type == 'MESH':
                q.hide_render = q.hide_viewport = k <= 0

    def posieren(t):
        fall(so, t, SO, (4, 2, 11), (1.9, 4.2, 0), (2.5, 1.5, -0.3), 0.75)
        fall(tu, t, TU, (-5, 2, 12), (-2.75, 4.9, 0), (2.0, -1.5, 0.3), 0.85)
        fall(ho, t, HO, (0, 1, 11), (-0.9, 3.15, 4.15), (3, 2, 0.15), 1.25)
        fall(d, t, DA, (5, y, 17), (0, y, 4.2), (0.4, 0.8, 0), 1.0)
        for s, a in zip(st, (SO, TU, DA)):
            s(t - a)
        ruhe([o, g], t)
        h = B.weich(t, HO, HO + 0.08)
        beide(g, (0.9, -0.2, 0.6), (0.3, -0.1, 1.0), 1 - h)
        B.bruellen(g, t, 1 - h)
        g.wurzel.scale.z *= 1 - 0.10 * math.exp(-max(0, t - HO) * 7) * (t > HO)
        B.glotzen(g, h)
        jubeln(o, t, 1 - B.weich(t, DA - 0.1, DA))
        _zeigen(o.wurzel, t < DA - 0.02)
        for q in (z for z in o.wurzel.children_recursive if t >= DA - 0.02):
            q.hide_render = q.hide_viewport = True
    return Szene(*kam(0, -6.6, 4.3, 1.55, 33), posieren, 2.6, dict(sofa=SO, tuer=TU, hose=HO, dach=DA))


def _stern(aktion):
    """kampf: Gus gegen das winzige Boot, bei "trifft" trifft es. verloren:
    er liegt, das Boot steht auf seinem Bauch und tutet."""
    D.tag(seed=154)
    D.hausreihe(seed=10)
    g = _gus(-0.5 if aktion == "kampf" else 0.9, 3.0, 0.5, fass=True, mayo=True)
    b = I._boot(None, s=0.26)
    sp = [F.klotz("sternzacke", (0, 0, 0), (0.24, 0.02, 0.06), (1.0, 0.86, 0.24, 1), bevel=0, glut=0.9) for _ in range(9)]
    rau = [F.kugel("rauchwoelkchen", (0, 0, 0), 0.10, (1, 1, 1, 1), 2) for _ in range(6)]
    T_ = (0.55, 0.95, 1.35, 1.75)

    def posieren(t):
        ruhe([g], t)
        if aktion == "verloren":
            w = B.weich(t, 0.0, 0.25)
            g.wurzel.rotation_euler = (0, -1.5 * w, 0.0)
            g.wurzel.location = (1.5, 3.0, 0.75 * w)
            B.glotzen(g, 1)
            B.schielen(g, 1.0)
            beide(g, (0.9, -0.2, 0.2))
            hup = abs(B.welle(t, 1.8)) * (t > 0.5)
            b.location = (0.05, 2.9, 1.52 + 0.25 * hup)
            b.scale = (0.42,) * 3
            b.rotation_euler = (0, 0.15 * B.welle(t, 1.8), 0.2)
            for i, o in enumerate(rau):
                k = (t * 1.2 + i / 6) % 1
                o.location = (0.18 + 0.3 * k, 2.9, 2.15 + 1.2 * k)
                o.scale = (0.5 + 1.5 * k - 1.5 * k ** 6,) * 3
            for o in sp:
                _zeigen(o, False)
            return
        for o in rau:
            _zeigen(o, False)
        # Boot saust um ihn herum und rammt ihn
        gx = -0.5
        tref = 0.0
        pos = B.Vector((1.9, 2.2, 2.6))
        for i, a in enumerate(T_):
            s = (1, -1)[i % 2]
            k = (t - a) / 0.2
            if -1 <= k <= 1:
                u = 1 - abs(k)
                pos = B.Vector((gx + s * 2.3, 2.0, 2.6 + 0.5 * (-1) ** i)).lerp(B.Vector((gx + s * 0.75, 2.1, 3.0)), u)
                break
            if k > 1:
                pos = B.Vector((gx - s * 2.3 * min(1, (k - 1)) + s * 2.3 * (1 - min(1, k - 1)), 1.6, 2.6 + 0.9 * math.sin(PI * min(1, k - 1))))
        for i, a in enumerate(T_):
            s = (1, -1)[i % 2]
            n = math.exp(-max(0, t - a) * 7) * (t > a)
            tref = max(tref, n)
            g.kopf.rotation_euler.y -= s * 0.5 * n
            g.wurzel.location.x -= s * 0.35 * n
        b.location = pos
        b.rotation_euler = (0.3 * B.welle(t, 3), 0.3 * B.welle(t, 2.3), 0 if pos.x > gx else PI)
        B.faust(g, t, 0, 1)
        B.arm(g, 1, (0.5 * B.welle(t, 2.6), -0.9, 0.4 + 0.3 * B.welle(t, 3.3)))
        B.bruellen(g, t, 1)
        B.huepfen(g, t, 2.4, 0.2)
        fr = next((i for i, a in enumerate(T_) if 0 <= t - a < 0.16), None)
        for j, o in enumerate(sp):
            _zeigen(o, fr is not None)
            if fr is not None:
                s = (1, -1)[fr % 2]
                q = (t - T_[fr]) / 0.16
                an = j * math.tau / 9
                o.location = (gx + s * 0.85 + math.cos(an) * (0.3 + 0.7 * q), 1.9, 3.0 + math.sin(an) * (0.3 + 0.7 * q))
                o.rotation_euler = (0, -an, 0)
    return Szene(*(kam(0, -4.4, 3.5, 1.51, 35) if aktion == "kampf" else kam(0, -4.6, 3.0, 1.48, 35)), posieren, 2.3, dict(trifft=T_[0], trifft2=T_[1], trifft3=T_[2], trifft4=T_[3]) if aktion == "kampf" else None)


ALT = dict(hose="hose", stopfen="stopfen", allein="allein", schiff="schiff", finger="finger")


def netz15(aktion="hebt"):
    """hebt      bei "hebt" fliegt das Dach weg, Oma winkt
    prinz     Oma stopft das Dach in den Briefkasten ("weg"), bei "daumen"
              kommt ein Daumen heraus
    platzt    die Wand, Gegner ist ein Rechner mit Armen (gus)
    login     Gus haut mit Helm in die Tasten
    sicher    Gus nah, sehr sicher (gus)
    augen     ab "sieht" spiegelt sich FREE BOAT in den Augen (gus)
    hose, stopfen, allein, schiff, finger
              wie in internet.strasse15, aber mit Helm, gleiche Marken
    trick, mayo
              wie in internet.gusfenster15, mit Helm
    tunnel    Gus im Fass rennt am Kabel entlang (gus)
    gans      bei "dreht" dreht sie sich um, in seiner Hose (goose)
    source    Gus bruellt die Gans an (gus)
    zurueck   "sofa", "tuer", "hose", "dach" fliegen zurueck (gus)
    kampf     Gus gegen das winzige Boot, trifft, trifft2 bis trifft4 (gus)
    verloren  er liegt, das Boot auf dem Bauch (gus)"""
    if aktion == "platzt":
        return GG.gusgegen("platzt", "rechner")
    if aktion in ALT or aktion in ("trick", "mayo"):
        sz = I.strasse15(aktion) if aktion in ALT else I.gusfenster15(aktion)
        GG._helm(F.ALLE["gus"])
        return sz
    if aktion in ("login", "sicher", "augen"):
        return _login(aktion)
    if aktion in ("gans", "source"):
        return _ende(aktion)
    if aktion in ("kampf", "verloren"):
        return _stern(aktion)
    return dict(hebt=_hebt, prinz=_prinz, tunnel=_tunnel, zurueck=_zurueck)[aktion]()
