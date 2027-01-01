"""Folge 7, neue Fassung: das Zimmer macht Urlaub am Strand, Gus will es holen."""
import random
from regie import *
import formen, party, gegner, zimmer, kueche as KU, gusgegen as GG, gustasse as GT

SAND = (0.99, 0.86, 0.56, 1)
GEGENSTAND = dict(farben=((0.80, 0.58, 0.36, 1), (0.58, 0.38, 0.22, 1)))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True, **kw):
    g = F.figur(name="gus", pos=(x, y, z), drehung=d, **{**G.AUSSEHEN, **kw}) if kw else G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    return g, GG._helm(g) if helm else None


def _palme(x, y, s=1.0, d=1):
    h = F.leer("palme", (x, y, 0))
    h.scale = (s * d, s, s)
    for i in range(8):
        F.klotz("stamm", (0.022 * i * i, 0, 0.35 + i * 0.66), (0.24 - 0.012 * i, 0.24 - 0.012 * i, 0.36), ((0.66, 0.46, 0.26, 1), (0.74, 0.54, 0.32, 1))[i % 2], bevel=0.06, eltern=h, rot=(0, 0.045 * i, 0))
    kr = F.leer("palmkrone", (1.25, 0, 5.5), h)
    for i in range(8):
        a = i * math.tau / 8
        w = F.leer("wedel", (0, 0, 0), kr, rot=(0, 0, a))
        for j in range(3):
            F.klotz("wedel", (0.55 + 0.72 * j, 0, 0.22 - 0.16 * j * j), (0.44, 0.24 - 0.05 * j, 0.05), ((0.30, 0.70, 0.32, 1), (0.36, 0.78, 0.36, 1))[i % 2], bevel=0.04, eltern=w, rot=(0, -0.1 + 0.38 * j, 0))
    for i in range(3):
        F.kugel("kokosnuss", (0.25 * math.cos(i * 2.1), 0.25 * math.sin(i * 2.1) - 0.1, -0.15), 0.19, (0.44, 0.28, 0.16, 1), 2, kr)
    return h


def _strand(abend=False, palmen=((-3.4, 8.0, 1), (3.9, 9.5, -1)), seed=1):
    """Sand, Meer, Palmen, Sonne."""
    D.tag(himmel=(1.0, 0.56, 0.30, 1) if abend else D.HIMMELBLAU, licht=((1.0, 0.72, 0.54, 1), 0.70) if abend else D.TAGLICHT, boden=False, seed=seed)
    F.klotz("sand", (0, 2, -0.1), (30, 10.5, 0.1), SAND, bevel=0)
    F.klotz("meer", (0, 28, -0.15), (60, 16, 0.1), (0.96, 0.50, 0.36, 1) if abend else (0.16, 0.62, 0.90, 1), bevel=0)
    ga = [F.klotz("gischt", (0, 12.5 + i * 2.6, 0.0), (30, 0.10 + 0.04 * (1 - i), 0.05), (1, 0.90, 0.80, 1) if abend else (1, 1, 1, 1), bevel=0) for i in range(3)]
    if abend:
        F.kugel("abendsonne", (0.0, 37, 4.0), 4.6, (1.0, 0.86, 0.36, 1), 4, glut=1.5).visible_shadow = False
    for x, y, d in palmen:
        _palme(x, y, 1.0, d)
    rnd = random.Random(seed)
    for i in range(50):
        F.kugel("sandkorn", (rnd.uniform(-6, 6), rnd.uniform(-2, 10), 0.0), 0.05, (0.92, 0.74, 0.42, 1), 1)

    def wellen(t):
        for i, o in enumerate(ga):
            o.location.y = 12.5 + i * 2.6 + 0.5 * B.welle(t, 0.35, i * 1.3)
    return wellen


def _brille(f, y=-0.78):
    for sx in (-1, 1):
        F.klotz("sonnenbrille", (sx * 0.32, y, 0.08), (0.28, 0.05, 0.19), (0.06, 0.06, 0.09, 1), bevel=0.05, eltern=f.kopf)
    F.klotz("sonnenbrille", (0, y, 0.14), (0.12, 0.04, 0.04), (0.06, 0.06, 0.09, 1), bevel=0.01, eltern=f.kopf)


def _cocktail(eltern=None, loc=(0, 0, 0), s=1.0, farbe=(1.0, 0.56, 0.24, 1)):
    h = F.leer("cocktail", loc, eltern)
    F.klotz("glas", (0, 0, 0), (0.17, 0.17, 0.28), farbe, bevel=0.05, eltern=h)
    F.klotz("strohhalm", (0.06, 0, 0.42), (0.025, 0.025, 0.30), (0.96, 0.30, 0.40, 1), bevel=0, eltern=h, rot=(0, 0.25, 0))
    for i in range(3):
        F.klotz("schirmchen", (-0.10, -0.02, 0.44 + 0.06 * i), (0.24 - 0.08 * i, 0.24 - 0.08 * i, 0.035), ((0.36, 0.70, 0.96, 1), (1, 1, 1, 1))[i % 2], bevel=0.01, eltern=h)
    h.scale = (s, s, s)
    return h


def _stuhl(x=0.0, y=3.2, d=0.0, a="platt", **kw):
    return zimmer.stuhlfigur(pos=(x, y, 0), drehung=d, ausdruck=a, **kw)


# ------------------------------------------------------------ Anreise
def _wanne():
    D.tag(seed=92, boden=False)
    w = F.leer("badewanne", (0, 3.4, 2.6))
    c = (0.99, 0.99, 1.0, 1)
    F.klotz("wannenboden", (0, 0, -0.55), (1.75, 0.78, 0.22), c, bevel=0.18, seg=4, eltern=w)
    for sy in (-1, 1):
        F.klotz("wannenwand", (0, sy * 0.80, 0.0), (1.95, 0.12, 0.62), c, bevel=0.10, seg=4, eltern=w)
        F.klotz("wannenwand", (sy * 1.90, 0, 0.0), (0.12, 0.85, 0.62), c, bevel=0.10, seg=4, eltern=w)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.kugel("wannenfuss", (sx * 1.4, sy * 0.6, -0.86), 0.19, R.MESSING, 2, w)
    F.klotz("hahn", (1.80, 0, 0.90), (0.06, 0.06, 0.30), R.MESSING, bevel=0.02, eltern=w)
    F.klotz("hahn", (1.60, 0, 1.18), (0.26, 0.07, 0.07), R.MESSING, bevel=0.02, eltern=w)
    rnd = random.Random(6)
    for i in range(38):
        F.kugel("schaum", (rnd.uniform(-1.6, 1.5), rnd.uniform(-0.6, 0.6), 0.50 + rnd.uniform(0, 0.2)), rnd.uniform(0.16, 0.34), (1, 1, 1, 1), 2, w)
    en = F.leer("ente", (-1.35, -0.45, 0.95), w)
    F.kugel("ente", (0, 0, 0), 0.24, (1.0, 0.84, 0.20, 1), 3, en)
    F.kugel("ente", (-0.10, 0, 0.28), 0.17, (1.0, 0.84, 0.20, 1), 3, en)
    F.klotz("entenschnabel", (-0.28, -0.02, 0.26), (0.09, 0.07, 0.04), (0.98, 0.48, 0.14, 1), bevel=0.02, eltern=en)
    g, _ = _gus(0.1, 0, 0, -1.55)
    g.wurzel.parent = w
    ohne_beine([g])
    F.klotz("tiefhimmel", (0, 38, -20), (60, 0.3, 32), D.HIMMELBLAU, bevel=0, glut=0.30)
    ru = [F.leer("ruder") for _ in (0, 1)]
    for r in ru:
        F.klotz("ruderstiel", (0, 0, -0.5), (0.055, 0.055, 1.5), R.HOLZ_HELL, bevel=0.02, eltern=r)
        F.klotz("ruderblatt", (0, 0, -2.1), (0.25, 0.05, 0.42), (0.92, 0.28, 0.30, 1), bevel=0.04, eltern=r)
    wo = [(formen.kopie, x, y, z, s) for x, y, z, s in ((-4, 9, 1.0, 1.3), (3, 11, 0.2, 1.6), (-1, 14, 6.5, 1.2), (5, 8, 5.4, 1.0), (1, 8, -1.2, 1.5), (-5, 12, 4.0, 1.1))]
    wk = []
    for _, x, y, z, s in wo:
        h = F.leer("flugwolke", (x, y, z))
        for i in range(5):
            F.kugel("flugwolke", ((i - 2) * 0.62 * s, 0, 0.2 * s * (i % 2)), (0.62 + 0.2 * (i == 2)) * s, (1, 1, 1, 1), 3, h)
        wk.append((h, x, s))

    def posieren(t):
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        w.location = (0.25 * B.welle(t, 0.5), 3.4, 2.7 + 0.25 * B.welle(t, 0.8))
        w.rotation_euler = (0.06, 0.10 * B.welle(t, 0.8, 1), 0.12)
        s = B.welle(t, 1.3)
        beide(g, (0.70, -0.35 - 0.45 * s, 0.10), (0.55, -0.5 - 0.3 * s, 0.35))
        g.wurzel.rotation_euler.x += 0.14 * s
        B.bruellen(g, t, 0.7)
        bpy.context.view_layer.update()
        for i, r in enumerate(ru):
            r.location = hand(g, i)
            r.rotation_euler = (0.55 * s, (0.75, -0.75)[i], 0)
        for h, x, k in wk:
            h.location.x = (x + 7 - 2.6 * t) % 14 - 7
    return Szene(*kam(0, -5.6, 3.5, 1.52, 35), posieren, 3.0)


def _ruft():
    wellen = _strand()
    g, _ = _gus(0, 3.0)

    def posieren(t):
        wellen(t)
        ruhe([g], t)
        B.faust(g, t, 1, 1.0)
        B.arm(g, 0, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45))
        B.bruellen(g, t, 1)
        B.glotzen(g, 0.4)
        B.huepfen(g, t, 2.4, 0.15)
    return Szene(*kam(0, -3.4, 3.6, 1.53, 35), posieren, 2.4)


def _sonnt():
    wellen = _strand()
    b = gegner.bauen("bett", pos=(-1.35, 4.3, 0), drehung=0.15, ausdruck="froh")
    l = zimmer.lampenfigur(pos=(1.35, 4.0, 0), drehung=-0.15, ausdruck="froh")
    k = gegner.bauen("schrank", pos=(0.1, 7.2, 0), ausdruck="platt", gross=1.05)
    for f, y in ((b, -0.34), (l, -0.95), (k, -0.50)):
        _brille(f, y)
    c = [_cocktail(s=1.3), _cocktail(s=1.3, farbe=(0.96, 0.36, 0.56, 1))]
    F.kugel("wasserball", (2.2, 2.2, 0.45), 0.45, (0.96, 0.96, 0.92, 1), 3)
    for i in range(3):
        F.kugel("wasserballfleck", (2.2 + 0.30 * math.cos(i * 2.1 + 0.5), 1.88, 0.45 + 0.30 * math.sin(i * 2.1 + 0.5)), 0.17, party.BUNT[i], 2)

    def posieren(t):
        wellen(t)
        ruhe([b, l, k], t)
        for i, f in enumerate((b, l, k)):
            f.wurzel.rotation_euler.y += 0.07 * B.welle(t, 1.0, i)
            f.wurzel.location.z += 0.07 * abs(B.welle(t, 1.0, i))
        B.arm(b, 0, (0.55, -0.6, -0.1), (-0.1, -0.5, 0.9))
        B.arm(l, 1, (0.55, -0.6, -0.1), (-0.1, -0.5, 0.9))
        beide(k, (0.9, 0, 0.6), (0.2 * B.welle(t, 1), 0, 1))
        c[0].location = hand(b, 0) + B.Vector((0, -0.1, 0.3))
        c[1].location = hand(l, 1) + B.Vector((0, -0.1, 0.3))
    return Szene(*kam(0, -5.4, 3.9, 1.50, 35), posieren, 3.0)


def _judo():
    wellen = _strand(palmen=((-4.3, 9.0, 1), (4.3, 9.0, -1)))
    b = gegner.bauen("bett", pos=(0.55, 3.8, 0), drehung=-0.35)
    F.klotz("judoguertel", (0, 0.12, 1.15), (1.00, 0.30, 0.10), (0.08, 0.08, 0.10, 1), bevel=0.02, eltern=b.wurzel)
    F.klotz("judoguertel", (-0.15, -0.20, 0.90), (0.07, 0.03, 0.28), (0.08, 0.08, 0.10, 1), bevel=0.01, eltern=b.wurzel, rot=(0, 0.25, 0))
    g, _ = _gus(-1.5, 3.2, 0.9)
    st = KU.staub((1.9, 2.3, 0.1), n=9, seed=3)
    WI, LAN = 0.9, 1.35

    def posieren(t):
        wellen(t)
        ruhe([b, g], t)
        a = B.weich(t, 0.0, 0.5)
        w = max(0.0, min(1.0, (t - WI) / (LAN - WI)))
        g.wurzel.location.x = -3.2 + 2.3 * a
        if t < WI:
            B.gehen(g, t, 3, 1 - a, 1, arme=(False, False))
            beide(g, (0.15, -1.0, 0.1))
            B.bruellen(g, t, 1)
            beide(b, (0.3, -0.9, 0.0), w=a)
        else:
            # Im Bogen ueber den Kopf, landet auf dem Ruecken
            ph = PI * w
            g.wurzel.rotation_euler = (0, 1.9 * PI * w if w < 1 else PI * 1.5, 0)
            mitte = B.Vector((0.55 - 1.5 * math.cos(ph), 2.9 - 0.5 * w, 2.3 + 3.3 * math.sin(ph) - 1.75 * w))
            g.wurzel.location = mitte - g.wurzel.rotation_euler.to_matrix() @ B.Vector((0, 0, 2.2))
            beide(g, (0.9, -0.2, 0.5))
            B.glotzen(g, 1)
            B.bruellen(g, 0, 1)
            beide(b, (0.3 + 0.5 * w, -0.5, 1.0 - 1.2 * w))
            b.wurzel.rotation_euler.y += 0.28 * math.sin(ph)
        st(t - LAN)
        v = B.weich(t, LAN + 0.35, LAN + 0.55) * (1 - B.weich(t, LAN + 0.9, LAN + 1.1))
        b.wurzel.rotation_euler.x += 0.40 * v          # Verbeugung
        if t > LAN + 0.3:
            beide(b, (0.1, -0.1, -1), (0, 0, -1))
    return Szene(*kam(0, -6.4, 4.0, 1.50, 34), posieren, 2.8, dict(wirft=WI, landet=LAN))


def _jacken():
    wellen = _strand(palmen=((-4.2, 9.0, 1),), seed=3)
    k = gegner.bauen("schrank", pos=(1.1, 5.0, 0), drehung=-0.35, gross=1.15)
    ball = F.leer("jackenkugel")
    rnd = random.Random(8)
    for i in range(30):
        th, ph = math.acos(1 - 2 * (i + 0.5) / 30), i * 2.4
        v = B.Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        o = F.klotz("jacke", v * 0.95, (0.52, 0.40, 0.18), party.BUNT[i % 5] if i % 3 else (0.24, 0.30, 0.50, 1), bevel=0.12, seg=3, eltern=ball)
        o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        if i % 4 == 0:
            F.kugel("jackenknopf", v * 1.16, 0.07, R.MESSING, 2, ball)
    g, _ = _gus(0, 0)
    g.wurzel.parent = ball
    bein = []
    for sx in (-1, 1):
        for zz in (1, -1):
            n = F.leer("aermel", (sx * 1.0, 0, 0.45 * zz), ball, rot=(0, sx * (1.1 if zz > 0 else 2.0), 0))
            F.klotz("aermel", (0, 0, 0.55), (0.20, 0.20, 0.60), party.BUNT[(sx + 1) % 5 + (zz > 0)], bevel=0.08, eltern=n)
            F.kugel("aermelhand", (0, 0, 1.22), 0.19, F.HAUT["hell"], 2, n)
            bein.append(n)
    SP = 1.2

    def posieren(t):
        wellen(t)
        k.zuruecksetzen()
        B.leben(k, t)
        r = t - SP
        if r < 0:                     # es rumpelt im Schrank
            k.wurzel.rotation_euler.y += 0.07 * B.welle(t, 5)
            k.wurzel.scale.x *= 1 + 0.06 * B.welle(t, 7)
        B.bruellen(k, 0, 1.3 * an_aus(t, SP - 0.15, SP + 0.4))
        k.wurzel.rotation_euler.x += 0.25 * an_aus(t, SP - 0.1, SP + 0.25)
        GG._zeigen(ball, r > 0)
        a = min(1.0, max(0.0, r) / 0.8)
        ball.location = (1.0 - 1.5 * a, 4.0 - 2.9 * a, 2.0 - 0.45 * a + 1.3 * math.sin(PI * a))
        ball.rotation_euler = (0, -math.tau * 1.5 * (1 - B.weich(a, 0, 1)), 0)
        ball.scale = (0.4 + 0.6 * min(1, a * 3),) * 3
        g.zuruecksetzen()
        g.wurzel.location = (0, -0.72, -2.80)
        B.bruellen(g, t, 1)
        B.glotzen(g, 0.6)
        beide(g, (0.02, 0.5, -1))
        for i, n in enumerate(bein):
            n.rotation_euler.x = 0.4 * B.welle(t, 3, i)
    kopf = {g.kopf, *g.kopf.children_recursive}
    for o in g.wurzel.children_recursive:          # nur der Kopf schaut heraus
        if o not in kopf and o.type == 'MESH':
            o.scale = (0.001,) * 3
    return Szene(*kam(0, -6.0, 3.9, 1.50, 35), posieren, 3.0, dict(spuckt=SP))


def _urlaub():
    wellen = _strand()
    s = _stuhl()
    _brille(s, -0.28)
    c = _cocktail(s=1.5)

    def posieren(t):
        wellen(t)
        ruhe([s], t)
        B.arm(s, 1, (0.5, -0.7, -0.2), (-0.2, -0.5, 0.85))
        c.location = hand(s, 1) + B.Vector((0, -0.12, 0.35))
        s.kopf.rotation_euler.y += 0.06 * B.welle(t, 0.8)
    return Szene(*kam(0, -3.4, 3.5, 1.49, 36), posieren, 2.6)


def _kampf():
    wellen = _strand(seed=4)
    _, wirbeln = G.keilerei(pos=(0, 3.0, 0), groesse=1.45, seed=2, gegner=GEGENSTAND["farben"])
    st = [F.klotz("stuhlteil", (0, 0, 0), (0.09, 0.09, 0.6), R.HOLZ_HELL, bevel=0.02) for _ in range(5)]
    an = P("nachbar3", 2.35, 4.4, -0.6, "platt", hemd=(0.20, 0.22, 0.32, 1), hose=(0.16, 0.18, 0.26, 1))
    F.klotz("anwaltschlips", (0, -0.36, 2.15), (0.10, 0.03, 0.45), (0.86, 0.18, 0.22, 1), bevel=0.02, eltern=an.wurzel)
    ko = F.klotz("aktenkoffer", (0, -0.05, -1.15), (0.14, 0.52, 0.34), (0.44, 0.28, 0.18, 1), bevel=0.05, eltern=an.ellenbogen[1])
    F.klotz("anwaltsbrille", (0, -0.78, 0.06), (0.60, 0.03, 0.03), (0.08, 0.08, 0.1, 1), bevel=0, eltern=an.kopf)
    uh = F.leer("sonnenuhr", (-2.4, 8.5, 6.8))
    F.kugel("lauf", (0, 0, 0), 0.8, (1.0, 0.84, 0.26, 1), 3, uh, glut=1.2)

    def posieren(t):
        wellen(t)
        wirbeln(t)
        for i, o in enumerate(st):
            a = (t * 1.3 + i / 5) % 1
            ph = i * 1.9
            o.location = (1.2 * math.cos(ph) * (1 + a), 2.4, 1.9 + 1.5 * math.sin(ph) * 0.5 + 2.2 * a - 2.6 * a * a)
            o.rotation_euler = (a * 9, a * 7 + i, 0)
        ruhe([an], t)
        B.arm(an, 0, (0.3, -0.8, 0.1), (-0.5, -0.5, 0.85), 1.0)        # Zeigefinger, Einspruch
        B.reden(an, t, 0.9)
        # Die Sonne rast neunmal ueber den Himmel
        k = (t * 1.5) % 1
        uh.location = (-4.6 + 9.2 * k, 14, 6.0 + 2.6 * math.sin(PI * k))
    return Szene(*kam(0.25, -6.6, 3.9, 1.50, 34), posieren, 3.0)


def _sitzt(nah=False):
    wellen = _strand(abend=True, palmen=((-3.3, 9.0, 1),), seed=5)
    s = _stuhl(0, 3.6, 0, "neutral")
    g, _ = _gus(0, 1.9)
    SI = 0.9

    def posieren(t):
        wellen(t)
        ruhe([s, g], t)
        w = 1.0 if nah else B.weich(t, SI, SI + 0.35)
        g.wurzel.location.y = B.misch(1.7, 2.95, w)
        B.sitzen(g, 1.62, w)
        g.wurzel.rotation_euler.x += 0.10 * (1 - w)
        beide(g, (0.15, -0.35, -0.9), (-0.05, -0.8, -0.4), w)
        for a in g.augen:
            a.scale.z *= 1 - 0.45 * (1 if nah else B.weich(t, 0.1, 0.4))
        if nah:
            g.kopf.rotation_euler.y += 0.05 * B.welle(t, 0.5)
            B.kopf_drehen(g, 0.55 * B.weich(t, 1.2, 1.6), -0.1)
            for b in g.augen:
                b.scale.z *= 1 + 0.5 * B.weich(t, 1.2, 1.6)
        else:
            g.kopf.rotation_euler.x += 0.25 * (1 - B.weich(t, SI + 0.3, SI + 0.7))
            s.wurzel.scale.z *= 1 - 0.07 * math.exp(-max(0, t - SI - 0.3) * 8) * (t > SI + 0.3)
            B.glotzen(s, 0.7 * B.weich(t, SI + 0.35, SI + 0.5))
    return Szene(*(kam(0, -2.0, 4.6, 1.52, 36) if nah else kam(0, -6.4, 4.0, 1.49, 35)), posieren, 2.8, None if nah else dict(sitzt=SI))


def _lippe():
    wellen = _strand(abend=True, palmen=((3.4, 9.0, -1),), seed=6)
    s = _stuhl(0, 3.2, 0, "traurig")
    tr = [F.kugel("traene", (0, 0, 0), 0.10, GT.BLAU, 2, s.kopf) for _ in range(2)]
    TR = 1.1

    def posieren(t):
        wellen(t)
        ruhe([s], t)
        for o in s.kopf.children:
            if o.name.split(".")[0] == "mund":
                o.rotation_euler.y = 0.10 * B.welle(t, 9)
        B.glotzen(s, 0.5 * B.weich(t, 0.4, 0.7))
        s.kopf.rotation_euler.x += 0.10 * B.weich(t, 0.5, 1.0)
        for i, o in enumerate(tr):
            a = max(0.0, t - TR - 0.25 * i)
            o.hide_render = o.hide_viewport = a <= 0
            o.location = ((-0.34, 0.34)[i], -0.34 if a < 1 else -0.34, -0.16 - 0.38 * a)
            o.scale = (1, 1, 1.4)
    return Szene(*kam(0, -1.7, 3.5, 1.52, 36), posieren, 2.6, dict(traene=TR))


def _weinen():
    wellen = _strand(abend=True, palmen=((-4.0, 9.5, 1), (4.0, 9.5, -1)), seed=7)
    s = _stuhl(-0.1, 3.0, 0, "traurig")
    l = zimmer.lampenfigur(pos=(1.95, 3.6, 0), drehung=-0.3, ausdruck="traurig")
    b = gegner.bauen("bett", pos=(-2.1, 3.8, 0), drehung=0.3, ausdruck="traurig")
    k = gegner.bauen("schrank", pos=(0.3, 6.6, 0), ausdruck="traurig")
    so = [zimmer.socke(((0.96, 0.42, 0.52, 1), (0.40, 0.72, 0.96, 1))[i], (1, 1, 1, 1), ((-0.32, 0.32)[i] + 1.1, 1.3, 0), drehung=(0.9, -0.9)[i]) for i in (0, 1)]
    so0 = [(o[0] if isinstance(o, tuple) else o) for o in so]
    fs = [s, l, b, k]
    fl = [(f, F.kugel("traene", (0, 0, 0), 0.10, GT.BLAU, 2, f.kopf), (-1, 1)[j % 2], j * 0.27 + i * 0.13, y) for i, (f, y) in enumerate(((s, -0.30), (l, -0.95), (b, -0.36), (k, -0.44))) for j in range(6)]

    def posieren(t):
        wellen(t)
        ruhe(fs, t)
        for i, f in enumerate(fs):
            f.wurzel.scale.z *= 1 + 0.03 * B.welle(t, 2.4, i)
            f.kopf.rotation_euler.y += 0.10 * B.welle(t, 0.9, i)
            B.bruellen(f, t, 0.7)
        beide(l, (0.4, -0.75, 0.0), (-0.5, -0.4, 0.75))
        for f, o, sx, ph, y in fl:
            a = (t * 1.3 + ph) % 1
            o.location = (sx * (0.34 + 0.55 * a), y - 0.1 * a, 0.02 + 0.6 * a - 1.8 * a * a)
            o.scale = (1, 1, 1.3)
        for i, o in enumerate(so0):
            o.rotation_euler.y = (0.22, -0.22)[i] + 0.06 * B.welle(t, 2, i)
    return Szene(*kam(0, -6.2, 4.1, 1.48, 35), posieren, 3.0)


def _heim():
    D.tag(seed=93)
    D.hausreihe(seed=18)
    l = zimmer.lampenfigur(ausdruck="froh")
    b = gegner.bauen("bett", ausdruck="froh")
    k = gegner.bauen("schrank", ausdruck="froh")
    s = _stuhl(0, 0, 0, "froh")
    fs = [s, b, l, k]
    for f, y in ((s, -0.28), (b, -0.34), (l, -0.95), (k, -0.50)):
        _brille(f, y)
    kof = F.klotz("koffer", (0, -0.1, -1.25), (0.20, 0.55, 0.42), (0.90, 0.42, 0.30, 1), bevel=0.06, eltern=b.ellenbogen[0])

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            f.wurzel.location = (1.6 - 2.25 * i + 1.25 * t, 3.4 + 0.5 * (i % 2), 0.16 * abs(B.welle(t, 1.7, i * 0.6)))
            f.wurzel.rotation_euler.z = 0.55
            f.wurzel.rotation_euler.y = 0.07 * B.welle(t, 1.7, i * 0.6)
            if f is not s and f is not l:
                B.gehen(f, t, 1.7, 1.0, arme=(False, True))
            beide(f, (0.3, -0.5 * B.welle(t, 1.7), -0.9))
    return Szene(*kam(0, -7.0, 3.9, 1.50, 34), posieren, 3.4)


def _braun():
    F.HAUT["sonne"] = (0.66, 0.34, 0.16, 1)
    wellen = _strand(seed=8)
    F.klotz("handtuch", (0, 3.0, 0.03), (1.25, 2.3, 0.03), (0.98, 0.42, 0.46, 1), bevel=0.02, rot=(0, 0, 0))
    for i in range(4):
        F.klotz("handtuchstreif", (0, 1.3 + i * 1.1, 0.065), (1.25, 0.20, 0.01), (1, 1, 1, 1), bevel=0)
    g, _ = _gus(0, 2.4, haut="sonne", ausdruck="froh")
    _brille(g, -0.84)
    c = _cocktail(s=1.4)
    F.klotz("sonnenschirmstock", (-1.8, 4.6, 2.4), (0.06, 0.06, 2.4), (1, 1, 1, 1), bevel=0.01)
    for i in range(4):
        F.klotz("sonnenschirm", (-1.8, 4.6, 4.5 + 0.22 * i), (1.7 - 0.45 * i, 1.7 - 0.45 * i, 0.12), ((0.98, 0.42, 0.46, 1), (1, 1, 1, 1))[i % 2], bevel=0.05)

    def posieren(t):
        wellen(t)
        ruhe([g], t)
        B.sitzen(g, 0.10)
        g.wurzel.rotation_euler.x -= 0.30
        g.wurzel.location.y += 0.3
        g.kopf.rotation_euler.x += 0.22
        B.arm(g, 0, (0.7, 0.5, 0.5), (-0.6, 0.2, 0.7))
        B.arm(g, 1, (0.55, -0.6, -0.1), (-0.1, -0.4, 0.9))
        c.location = hand(g, 1) + B.Vector((0, -0.1, 0.32))
        g.hueften[1].rotation_euler.x += 0.10 * B.welle(t, 1.2)
    return Szene(*kam(0, -4.8, 3.1, 1.46, 35), posieren, 3.0)


def _tuer():
    wellen = _strand(seed=9)
    for dx in (-1, 1):
        F.klotz("tuerrahmen", (dx * 1.25, 3.6, 2.45), (0.15, 0.18, 2.45), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tuerrahmen", (0, 3.6, 5.0), (1.40, 0.18, 0.15), R.HOLZ_HELL, bevel=0.03)
    bl = F.leer("tuerblatt", (-1.10, 3.55, 0))
    F.klotz("tuerblatt", (1.10, 0, 2.42), (1.08, 0.08, 2.38), X.TUERFARBEN[1], bevel=0.03, eltern=bl)
    for z in (1.4, 3.5):
        F.klotz("tuerfeld", (1.10, -0.09, z), (0.72, 0.03, 0.72), (0.36, 0.68, 1.0, 1), bevel=0.03, eltern=bl)
    F.kugel("tuerknauf", (1.95, -0.18, 2.3), 0.12, R.MESSING, 3, bl)
    F.HAUT["sonne"] = (0.66, 0.34, 0.16, 1)
    g, _ = _gus(0.35, 4.5, 0, haut="sonne")
    AUF = 0.35

    def posieren(t):
        wellen(t)
        ruhe([g], t)
        w = B.weich(t, AUF, AUF + 0.12)
        bl.rotation_euler.z = 1.75 * w + 0.08 * math.exp(-max(0, t - AUF - 0.12) * 6) * math.sin(max(0, t - AUF - 0.12) * 25)
        g.wurzel.location.y = 4.5 - 1.1 * w
        g.wurzel.rotation_euler.x += 0.18 * w
        beide(g, (0.95, -0.3, 0.3), (0.3, -0.5, 0.8), w)
        B.bruellen(g, t, w)
        B.glotzen(g, 0.7 * w)
    return Szene(*kam(0, -4.6, 3.8, 1.49, 35), posieren, 2.4, dict(auf=AUF))


def strand(aktion="sonnt"):
    """wanne   Gus rudert in der Badewanne durch die Wolken (gus)
    ruft    Gus nah am Strand, bruellt (gus)
    sonnt   Bett, Lampe und Schrank mit Sonnenbrillen und Cocktails
    judo    das Bett wirft Gus bei "wirft" ueber die Schulter, er landet bei
            "landet", dann verbeugt es sich (gus)
    jacken  es rumpelt im Schrank, bei "spuckt" kommt Gus als Jackenkugel
            heraus (gus)
    urlaub  Stuhl mit Sonnenbrille und Cocktail (chair)
    kampf   Keilerei im Sand, der Anwalt redet, die Sonne rast vorbei
    sitzt   Abendsonne, Gus sinkt bei "sitzt" auf den Stuhl (gus)
    nah     Gus nah auf dem Stuhl, zum ersten Mal leise (gus)
    lippe   Stuhl nah, Lippe zittert, ab "traene" weint er (chair)
    weinen  alle Moebel heulen, zwei Socken halten sich
    heim    die Moebel marschieren nach Hause
    braun   Gus braun gebrannt auf dem Handtuch (gus)
    tuer    Tuerrahmen im Sand, bei "auf" bruellt Gus heraus (gus)"""
    return dict(wanne=_wanne, ruft=_ruft, sonnt=_sonnt, judo=_judo, jacken=_jacken, urlaub=_urlaub, kampf=_kampf, sitzt=_sitzt,
                nah=lambda: _sitzt(True), lippe=_lippe, weinen=_weinen, heim=_heim, braun=_braun, tuer=_tuer)[aktion]()
