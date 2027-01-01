"""Folge 9, neue Fassung: Gus gegen die Buergermeisterin Schwester."""
import random
from regie import *
import besprechung, formen, gans, mond, wahl, kueche as KU, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an


def _mayor(**k):
    f = F.figur(name="schwester", **{**leute.SCHWESTER, "ausdruck": "wut", **k})
    f.teile.extend(X.zylinder(f.kopf, (0, 0, 0.84), 1.0)[1])
    return f


# Hier angemeldet statt in szenen.py, damit fertige Folgen nicht neu rendern
S.STREITER["buergermeisterin"] = dict(wer=_mayor, farben=(F.HAUT["hell"], leute.SCHWESTER["hose"]), ding=lambda: X.brokkoli(s=0.8),
                                      fetzen=((0.07, 0.07, 0.07), (0.22, 0.56, 0.24, 1)))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    GG._helm(g)
    return g


def _sis(x=0.0, y=3.0, d=0.0, a="froh", hut=True):
    s = P("schwester", x, y, d, a)
    h = X.zylinder(s.kopf, (0, 0, 0.84), 1.0)[0] if hut else None
    return s, h


def _publikum(y=6.4, xs=(-2.9, -1.3, 1.3, 2.9)):
    return [P(n, x, y, 0, "froh") for n, x in zip(("nachbar", "nachbarin", "nachbar2", "tante"), xs)]


def _tisch(y=3.0, h=1.75, b=0.95):
    F.klotz("ringtisch", (0, y, h), (b, 0.75, 0.08), R.HOLZ_HELL, bevel=0.03)
    F.klotz("ringtischbein", (0, y, h / 2), (0.16, 0.16, h / 2), R.HOLZ, bevel=0.03)


def _arm():
    """Armdruecken, sie gewinnt mit dem kleinen Finger."""
    wahl._saal()
    _tisch()
    g, (s, h) = _gus(-1.55, 3.1, 0.95), _sis(1.5, 3.1, -0.95)
    s.wurzel.location.z = 0.45
    s.grundstellung()
    F.klotz("kiste", (1.5, 3.1, 0.22), (0.6, 0.6, 0.22), R.HOLZ, bevel=0.03)
    pu = _publikum()
    schw = [F.kugel("schweiss", (0, 0, 0), 0.07, (0.40, 0.74, 1.0, 1), 2, g.kopf) for _ in range(5)]
    KN = 1.3

    def posieren(t):
        ruhe(pu + [g, s], t)
        r = t - KN
        w = B.weich(t, KN, KN + 0.1)
        m = B.Vector((0.0 + 0.05 * B.welle(t, 8) * (1 - w), 2.9, 2.55))
        if r < 0.06:
            B.arm_zu(g, 1, m)
            B.arm_zu(s, 0, m)
            g.wurzel.rotation_euler.y += 0.05 * B.welle(t, 9)
            B.bruellen(g, t, 1)
            B.glotzen(g, 0.5)
        else:
            B.arm(s, 0, (0.3, -0.9, 0.0), (-0.3, -0.9, -0.3))
            a = min(1.0, r / 0.55)
            g.wurzel.location.x = -1.55 - 1.3 * a
            g.wurzel.location.z = 2.0 * math.sin(PI * a)
            GG._trudeln(g, -math.tau * a)
            beide(g, (0.9, -0.2, 0.7))
            B.glotzen(g, 1)
            if a >= 1:
                B.umfallen(g, 1.0)
        # Sie schaut sich derweil die Fingernaegel an
        B.arm(s, 1, (0.45, -0.7, -0.1), (-0.3, -0.5, 0.9), 1 - w)
        B.arm(s, 1, (0.4, -0.1, 1.0), (0.05, 0, 1.0), w)
        blick(s, 2.4, 1.0, 0.8 * (1 - w), -0.1)
        for i, o in enumerate(schw):
            a = (t * 1.6 + i / 5) % 1
            o.hide_render = o.hide_viewport = r > 0
            o.location = (0.7 + 0.5 * a, -0.5, 0.2 + 0.5 * a - a * a)
        for i, f in enumerate(pu):
            jubeln(f, t + 0.2 * i, w, 2.0)
    return Szene(*kam(0, -5.2, 3.9, 1.49, 35), posieren, 2.6, dict(knallt=KN))


def _kuchen():
    """Kuchenessen: bei ihr stapeln sich leere Formen, Gus steckt fest."""
    wahl._saal()
    F.klotz("langtisch", (0, 3.0, 1.45), (2.9, 0.75, 0.08), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tischtuch", (0, 2.26, 1.15), (2.9, 0.02, 0.36), (1, 1, 1, 1), bevel=0)
    g, (s, h) = _gus(-1.35, 4.1), _sis(1.75, 4.1)
    s.wurzel.location.z = 0.4
    s.grundstellung()
    alu, teig = (0.80, 0.83, 0.90, 1), (0.90, 0.64, 0.32, 1)
    def form(x, z, voll=True):
        h_ = F.leer("kuchenform", (x, 2.95, z))
        formen.prisma("form", formen.scheibe(0.52), 0, 0.13, alu, h_, 0.02)
        if voll:
            formen.prisma("kuchen", formen.scheibe(0.48), 0.10, 0.20, teig, h_, 0.03)
            F.kugel("sahne", (0, 0, 0.26), 0.16, (1, 1, 1, 1), 2, h_)
        return h_
    st = [form(0.35 + 0.03 * (-1) ** i, 1.55 + 0.15 * i, False) for i in range(15)]
    for i in range(3):
        form(-2.35, 1.55 + 0.32 * i)
    eins = form(-1.35, 1.55)
    kl = [F.kugel("sahneklecks", ((-0.35, 0.1, 0.38, -0.1)[i], -0.76, (-0.1, -0.35, -0.25, 0.12)[i]), 0.16 - 0.02 * i, (1, 1, 1, 1), 2, g.kopf) for i in range(4)]
    pu = _publikum(6.8)
    HO = 1.1

    def posieren(t):
        ruhe(pu + [g, s], t)
        for i, o in enumerate(st):
            _zeigen(o, t > 0.1 + 0.11 * i)
        w = B.weich(t, HO, HO + 0.15)
        g.wurzel.rotation_euler.x += 0.62 * (1 - w)
        g.wurzel.location.z -= 0.15 * (1 - w)
        for o in kl:
            o.hide_render = o.hide_viewport = w < 0.2
        beide(g, (0.9, -0.2, -0.2), (0.3, -0.5, 0.5))
        B.glotzen(g, 0.9 * w)
        fertig = t > 1.85
        k = max(0.0, B.welle(t, 4.5))
        beide(s, (0.35, -0.7, -0.1), (-0.4, -0.5 - 0.2 * k, 0.8 - 0.4 * k))
        B.reden(s, t, 1.0 * (not fertig), 4.5)
        if fertig:
            B.arm(s, 1, (0.4, -0.1, 1.0), (0.05, 0, 1.0))
    return Szene(*kam(0, -4.6, 4.2, 1.46, 35), posieren, 2.6, dict(hoch=HO))


def _sumo():
    """Sie wirft ihn durch die Decke, oben bleibt ein Loch wie Gus."""
    wahl._saal()
    formen.prisma("ringmatte", [(x, y + 3.6) for x, y in formen.scheibe(2.7, 28)], 0, 0.10, (0.96, 0.84, 0.56, 1))
    for i in range(28):
        a = i * math.tau / 28
        F.klotz("ringseil", (2.6 * math.cos(a), 3.6 + 2.6 * math.sin(a), 0.16), (0.31, 0.10, 0.10), ((0.90, 0.26, 0.28, 1), (1, 1, 1, 1))[i % 2], bevel=0.06, rot=(0, 0, a + PI / 2))
    g, (s, h) = _gus(-1.1, 3.4, 1.0, 0.1), _sis(1.1, 3.4, -1.0)
    s.wurzel.location.z = 0.1
    s.grundstellung()
    for f, c in ((g, (1, 1, 1, 1)), (s, (0.90, 0.26, 0.28, 1))):
        F.klotz("sumogurt", (0, 0, 1.62), (0.60, 0.42, 0.17), c, bevel=0.05, eltern=f.wurzel)
        F.klotz("sumogurt", (0, -0.42, 1.35), (0.16, 0.05, 0.24), c, bevel=0.03, eltern=f.wurzel)
    pu = _publikum(7.0)
    # Loch in der Decke in Gus' Umriss
    loch = F.leer("deckenloch", (-0.1, 3.0, 7.52))
    schwarz = (0.45, 0.85, 1.0, 1)
    for (x, y), (b, t_) in (((0, 0.95), (0.75, 0.62)), ((0, -0.2), (0.52, 0.6)), ((-0.95, 0.15), (0.5, 0.2)), ((0.95, 0.15), (0.5, 0.2)), ((-0.28, -1.15), (0.22, 0.5)), ((0.28, -1.15), (0.22, 0.5))):
        F.klotz("loch", (x, y, 0), (b, t_, 0.03), schwarz, bevel=0.02, eltern=loch, glut=1.2)
    br = [F.klotz("putz", (0, 0, 0), (0.13 + 0.03 * (i % 4), 0.12, 0.08), (0.94, 0.90, 0.84, 1), bevel=0.02) for i in range(18)]
    WI, DU = 0.9, 1.15

    def posieren(t):
        ruhe(pu + [g, s], t)
        r = t - WI
        st = 1 - B.weich(t, WI - 0.35, WI - 0.15)
        # Stampfen wie die Grossen
        for f, ph in ((g, 0), (s, PI)):
            f.wurzel.rotation_euler.y += 0.14 * B.welle(t, 1.5, ph) * st
            beide(f, (0.75, -0.4, -0.5), (-0.4, -0.6, -0.2), st)
        B.bruellen(g, t, 1)
        if r < 0:
            g.wurzel.location.x = -1.1 + 1.0 * B.weich(t, WI - 0.3, WI - 0.05)
            beide(s, (0.2, -1.0, 0.1), w=1 - st)
        else:
            a = r / (DU - WI)
            g.wurzel.location = (-0.1, 3.2, 0.1 + 5.5 * a)
            g.wurzel.rotation_euler = (0, 0, 9 * r)
            beide(g, (0.5, 0, 1.0))
            _zeigen(g.wurzel, a < 1.1)
            beide(s, (0.35, -0.1, 1.0), (0.05, 0, 1.0))
            s.kopf.rotation_euler.x -= 0.3 * (t < DU + 0.5)
            beide(s, (0.25, -0.7, -0.2), (-0.5, -0.5, 0.3 + 0.3 * B.welle(t, 3)), B.weich(t, DU + 0.45, DU + 0.6))
        _zeigen(loch, t >= DU)
        for i, o in enumerate(br):
            a = max(0.0, t - DU)
            an = i * 2.4
            o.hide_render = o.hide_viewport = t < DU
            o.location = (-0.1 + math.cos(an) * (0.9 + 0.7 * a), 3.0 + math.sin(an) * (0.9 + 0.5 * a), max(0.18, 7.3 - (1 + i % 3) * a - 9 * a * a))
            o.rotation_euler = (a * 6, a * 4 + i, 0) if 7.3 - 9 * a * a > 0.18 else (0, 0, i)
        for i, f in enumerate(pu):
            f.kopf.rotation_euler.x -= 0.35 * an_aus(t, WI, DU + 0.6)
            jubeln(f, t + 0.15 * i, B.weich(t, DU + 0.6, DU + 0.75), 2.0)
    return Szene(*kam(0, -7.0, 3.6, 1.60, 30), posieren, 2.8, dict(wirft=WI, decke=DU))


def _flug():
    D.tag(seed=98, boden=False)
    F.klotz("tiefhimmel", (0, 38, -20), (60, 0.3, 32), D.HIMMELBLAU, bevel=0, glut=0.30)
    g = _gus(0, 3.2)
    rnd = random.Random(4)
    st = [(F.klotz("fahrtwind", (0, 0, 0), (0.025, 0.02, rnd.uniform(0.5, 1.3)), (1, 1, 1, 1), bevel=0, glut=0.5), rnd.uniform(-3, 3), rnd.uniform(3, 7), rnd.random()) for _ in range(26)]
    wk = []
    for i in range(6):
        h = F.leer("flugwolke")
        for j in range(5):
            F.kugel("flugwolke", ((j - 2) * 0.7, 0, 0.25 * (j % 2)), 0.72 + 0.2 * (j == 2), (1, 1, 1, 1), 3, h)
        wk.append((h, (-3.6, 3.4, -1.5, 4.2, -4.4, 1.5)[i], 8 + i, i / 6))
    vo = F.leer("vogel", (1.75, 3.0, 0))
    F.kugel("vogel", (0, 0, 0), 0.3, (0.98, 0.52, 0.30, 1), 3, vo)
    F.klotz("vogelschnabel", (-0.05, -0.32, 0.0), (0.07, 0.12, 0.05), (1, 0.8, 0.2, 1), bevel=0.02, eltern=vo)
    for sx in (-1, 1):
        F.kugel("vogelauge", (sx * 0.11, -0.24, 0.12), 0.09, (1, 1, 1, 1), 2, vo)
        F.kugel("vogelpupille", (sx * 0.11, -0.32, 0.12), 0.04, (0.05, 0.05, 0.07, 1), 2, vo)
    fl = [F.klotz("vogelfluegel", (sx * 0.34, 0.05, 0.02), (0.22, 0.13, 0.04), (0.90, 0.40, 0.22, 1), bevel=0.03, eltern=vo) for sx in (-1, 1)]

    def posieren(t):
        ruhe([g], t)
        g.wurzel.location.z = 1.1 + 0.2 * B.welle(t, 1.5)
        g.wurzel.rotation_euler.y = 0.18 * B.welle(t, 0.9)
        g.wurzel.rotation_euler.z = 0.25 * B.welle(t, 0.5)
        beide(g, (0.45, -0.1, 1.0), (0.1 * B.welle(t, 4), 0, 1.0))
        B.arm(g, 1, (0.6, -0.5, 0.4), (-0.2, -0.5, 1.0))
        B.bruellen(g, t, 1)
        for o, x, y, ph in st:
            o.location = (x, y, 9 - ((t * 1.7 + ph) % 1) * 14)
        for h, x, y, ph in wk:
            h.location = (x, y, 11 - ((t * 0.55 + ph) % 1) * 18)
        vo.location.z = 7.5 - 3.6 * t
        for i, o in enumerate(fl):
            o.rotation_euler.y = (-1, 1)[i] * 0.8 * B.welle(t, 6)
    return Szene(*kam(0, -4.6, 3.6, 1.55, 35), posieren, 2.2)


def _tritt():
    """Landet auf dem Mond und tritt ihn, alles kippt weg."""
    mond.mondboden(erde=(1.6, 6.6))
    g = _gus(0, 3.2)
    st = KU.staub((0, 3.0, 0.1), n=9, seed=6)
    risse = [F.klotz("riss", (0.35 * math.cos(a) * (1 + i % 3), 2.6 + 0.35 * math.sin(a) * (1 + i % 3), 0.01), (0.24, 0.035, 0.012), (0.10, 0.10, 0.14, 1), bevel=0, rot=(0, 0, a + 0.3 * (-1) ** i))
             for i, a in enumerate([k * 0.7 for k in range(18)])]
    LA, TR = 0.3, 1.25

    def posieren(t):
        ruhe([g], t)
        g.wurzel.location.z += 7 * max(0.0, 1 - t / LA)
        d = math.exp(-max(0, t - LA) * 8) * (t > LA)
        g.wurzel.scale.z *= 1 - 0.30 * d
        st(t - LA)
        B.bruellen(g, t, B.weich(t, LA + 0.1, LA + 0.2))
        beide(g, (0.6, -0.4, -0.4), (-0.2, -0.6, 0.6))
        aus = an_aus(t, TR - 0.35, TR - 0.05, 0.1)
        g.hueften[1].rotation_euler.x += -1.3 * aus
        g.wurzel.rotation_euler.x -= 0.15 * aus
        r = t - TR
        for i, o in enumerate(risse):
            o.hide_render = o.hide_viewport = r < 0.02 * i
        if r > 0:
            g.wurzel.location.z += 0.30 * math.exp(-r * 4) * abs(math.sin(r * 18))
            B.glotzen(g, B.weich(r, 0.3, 0.4))
            beide(g, (0.95, 0, 0.1), (0.9, 0, 0.3 * B.welle(t, 4)), B.weich(r, 0.35, 0.5))
            g.wurzel.rotation_euler.y += 0.12 * B.welle(t, 2.5) * B.weich(r, 0.35, 0.5)
    return Szene(*kam(0, -4.8, 3.4, 1.53, 35), posieren, 2.6, dict(landet=LA, tritt=TR))


def _buero(aktion):
    """Der Mond kracht durchs Dach (mondfall), sie sitzt drauf (danke)."""
    wahl._saal()
    fall = aktion == "mondfall"
    m = mond.mondkugel(1.75, (0, 5.2, 1.7))
    s, h = _sis(-2.0 if fall else 0, 3.0 if fall else 5.0, 0.3 if fall else 0, "neutral" if fall else "froh")
    br = [F.klotz("dachbrocken", (0, 0, 0), (0.16 + 0.05 * (i % 4), 0.16, 0.10 + 0.03 * (i % 3)), ((0.94, 0.90, 0.84, 1), (0.80, 0.40, 0.32, 1))[i % 2], bevel=0.02) for i in range(26)]
    pa = [F.klotz("akte", (0, 0, 0), (0.20, 0.01, 0.27), (1, 1, 1, 1), bevel=0) for _ in range(12)]
    st = KU.staub((0, 4.0, 0.3), n=12, seed=8)
    KR = 0.6

    def posieren(t):
        ruhe([s], t)
        r = (t - KR) if fall else t + 5
        m.location.z = 1.7 + 12 * max(0.0, -r) + 0.25 * math.exp(-max(0, r) * 5) * abs(math.sin(max(0, r) * 14))
        m.rotation_euler.y = 0.25 * B.weich(r, 0, 0.6)
        st(r)
        for i, o in enumerate(br + pa):
            a = max(0.0, r)
            an = i * 2.4
            o.hide_render = o.hide_viewport = r < 0
            z0 = 6.5 if i < 26 else 1.0
            v = -1.0 if i < 26 else 5.0
            z = z0 + v * a - 6 * a * a * (1 if i < 26 else 0.5)
            k = min(a, 0.9)
            o.location = (math.cos(an) * (1.4 + 1.6 * k), 4.6 + math.sin(an) * (1.0 + 1.3 * k), max(0.10, z))
            o.rotation_euler = (a * 5 + i, a * 4, i) if z > 0.1 else (0.1, 0.1, i)
        if fall:
            s.wurzel.location.z += 0.5 * math.sin(PI * min(1, max(0, r / 0.3)))
            B.glotzen(s, B.weich(r, 0, 0.1) * (1 - B.weich(r, 0.9, 1.0)))
            blick(s, 0, 5.2, 0.8 * B.weich(r, 0, 0.1))
            jubeln(s, t, B.weich(r, 0.9, 1.05), 2.2)
        else:
            s.wurzel.location.z = 2.95
            B.sitzen(s, 0.45)
            s.wurzel.location.z = 2.75
            for i in (0, 1):
                s.hueften[i].rotation_euler.x += 0.25 * B.welle(t, 1.3, i * PI)
            beide(s, (0.55, -0.1, 0.9), (0.2 * B.welle(t, 1.6), 0, 1.0))
    return Szene(*(kam(0, -6.0, 3.9, 1.52, 33) if fall else kam(0, -4.4, 4.6, 1.50, 35)), posieren, 2.6, dict(kracht=KR) if fall else None)


def _hutsprung():
    """Papier schlaegt Stein: der Hut springt zur Gans hinueber."""
    wahl._saal()
    s, h = _sis(1.35, 3.4, -0.6, "schreck")
    e = gans.Gans((-1.35, 3.3, 0), 0.6, 1.5)
    o = _publikum(6.8)
    SP = 0.8
    hut = X.zylinder(None, (0, 0, 0), 0.82)[0]

    def posieren(t):
        ruhe([s] + o, t)
        e.zuruecksetzen()
        e.leben(t)
        _zeigen(h, t < SP)
        _zeigen(hut, t >= SP)
        B.arm(s, 0, (0.3, -0.9, 0.0), (-0.1, -0.9, 0.3))
        bpy.context.view_layer.update()
        von, nach = s.kopf.matrix_world @ B.Vector((0, 0, 0.84)), e.kopf.matrix_world @ B.Vector((0, 0.02, 0.26))
        w = B.weich(t, SP, SP + 0.45)
        hut.location = von.lerp(nach, w) + B.Vector((0, 0, 1.6 * math.sin(PI * w)))
        hut.scale = [(0.82 - 0.28 * w) * 1.0] * 3
        hut.rotation_euler = (0, -math.tau * w, 0.6 * w)
        n = B.weich(t, SP + 0.45, SP + 0.55)
        B.glotzen(s, B.weich(t, SP, SP + 0.1))
        blick(s, -1.35, 3.3, 0.8 * B.weich(t, SP, SP + 0.15))
        e.flattern(t, 0.8 * n, 4)
        for i, f in enumerate(o):
            B.glotzen(f, n * (1 - B.weich(t, SP + 1.0, SP + 1.1)))
            jubeln(f, t + 0.15 * i, B.weich(t, SP + 1.0, SP + 1.15), 2.0)
    return Szene(*kam(0, -5.0, 3.7, 1.49, 35), posieren, 2.8, dict(springt=SP))


def _sauber():
    """Alles glaenzt, alle sind gluecklich, in der Mitte die Gans aus Gold."""
    D.tag(seed=99)
    D.hausreihe(seed=12)
    gold = (1.0, 0.80, 0.22, 1)
    F.klotz("denkmal", (0, 6.0, 0.9), (1.1, 0.9, 0.9), (0.98, 0.97, 0.94, 1), bevel=0.06)
    formen.text("MAYOR", (0, 5.06, 0.95), 0.50, (0.62, 0.46, 0.16, 1))
    e = gans.Gans((0, 6.0, 1.8), 0, 1.5)
    for o in e.teile:
        if o.type == 'MESH' and o.name.split(".")[0] not in ("gansauge",):
            o.data.materials.clear()
            o.data.materials.append(F.klotz("goldprobe", (0, 50, -5), (0.01, 0.01, 0.01), gold, bevel=0).data.materials[0])
    X.zylinder(e.kopf, (0, 0.02, 0.26), 0.36)
    fs = [P("nachbar", -2.1, 3.6, 0.35, "froh"), P("tante", 2.1, 3.6, -0.35, "froh"), P("opa", -3.1, 6.0, 0.4, "froh"), P("nachbarin", 3.1, 6.0, -0.4, "froh")]
    be = F.leer("besen", (0, -0.1, -0.9), fs[0].ellenbogen[1])
    F.klotz("besenstiel", (0, 0, -0.2), (0.05, 0.05, 1.1), R.HOLZ_HELL, bevel=0.01, eltern=be)
    F.klotz("besenkopf", (0, 0, -1.4), (0.40, 0.14, 0.16), (0.98, 0.78, 0.30, 1), bevel=0.03, eltern=be)
    fk = []
    rnd = random.Random(8)
    for i in range(16):
        h = F.leer("glanzstern", (rnd.uniform(-3.4, 3.4), rnd.uniform(2.5, 8), rnd.uniform(0.4, 6)))
        for r_ in (0, PI / 2):
            F.klotz("glanz", (0, 0, 0), (0.22, 0.01, 0.035), (1, 1, 1, 1), bevel=0, eltern=h, rot=(0, r_, 0), glut=2.5)
        fk.append((h, rnd.random()))

    def posieren(t):
        ruhe(fs, t)
        B.arm(fs[0], 1, (0.4, -0.5, -0.5), (0.2 * B.welle(t, 1.8), -0.4, -0.7))
        for i, f in enumerate(fs[1:]):
            jubeln(f, t + 0.25 * i, 1.0, 1.4)
        for h, ph in fk:
            k = max(0.0, math.sin(math.tau * (t * 0.9 + ph)))
            h.scale = (max(0.01, k),) * 3
            h.rotation_euler.y = 0.6 * k
    return Szene(*kam(0, -6.2, 4.2, 1.51, 35), posieren, 2.8)


def _fuenfzig():
    """Gus spielt weiter gegen die Gans, die Wand ist voller Striche."""
    wahl._saal(wand=(0.66, 0.78, 0.94, 1))
    F.klotz("tafelrahmen", (0, 8.7, 4.7), (3.5, 0.06, 1.75), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tafel", (0, 8.62, 4.7), (3.35, 0.03, 1.6), (0.13, 0.36, 0.27, 1), bevel=0)
    formen.text("GOOSE", (-1.7, 8.55, 5.75), 0.50, (1, 1, 1, 1))
    formen.text("GUS", (2.2, 8.55, 5.75), 0.50, (1, 1, 1, 1))
    for i in range(45):
        k = i % 5
        x, z = -3.0 + (i // 5 % 5) * 0.72, 5.0 - (i // 25) * 0.75
        F.klotz("strich", (x + 0.11 * k if k < 4 else x + 0.17, 8.54, z), (0.022, 0.01, 0.24) if k < 4 else (0.30, 0.01, 0.022), (1, 1, 1, 1), bevel=0, rot=(0, 0.05 * (-1) ** i if k < 4 else -0.35, 0))
    formen.text("0", (2.2, 8.55, 4.7), 1.0, (1.0, 0.72, 0.66, 1))
    _tisch(3.1, 1.6, 1.0)
    g = _gus(-1.6, 3.3, 0.85)
    e = gans.Gans((1.65, 3.3, 0), -0.85, 1.45)
    X.zylinder(e.kopf, (0, 0.02, 0.26), 0.36)

    def posieren(t):
        ruhe([g], t)
        e.zuruecksetzen()
        e.leben(t)
        k = abs(math.sin(PI * t * 1.5))
        B.arm(g, 1, (0.2, -0.9, 0.3 * k - 0.1), (-0.1, -0.7, 0.9 * k - 0.1))
        B.faust(g, t, 0, 0.8)
        B.bruellen(g, t, 1)
        g.wurzel.location.z += 0.10 * k
        e.schauen(0.2 * B.welle(t, 0.4), 0.05)
        e.flattern(t, 0.15, 2)
    return Szene(*kam(0, -5.4, 3.9, 1.51, 35), posieren, 2.6)


def _pokal():
    """Keiner will gewinnen: vier Leute werfen sich den Pokal zu."""
    D.tag(seed=91)
    D.hausreihe(seed=6)
    gold = (1.0, 0.76, 0.16, 1)
    k = F.leer("pokal")
    formen.prisma("pokalfuss", formen.scheibe(0.34, 20), -0.62, -0.48, (0.36, 0.24, 0.20, 1), k, 0.03)
    formen.prisma("pokalstiel", formen.scheibe(0.10, 16), -0.50, -0.15, gold, k, 0.02)
    for r, a, b in ((0.26, -0.20, 0.0), (0.38, -0.02, 0.24), (0.45, 0.20, 0.56)):
        formen.prisma("pokalkelch", formen.scheibe(r, 24), a, b, gold, k, 0.05)
    formen.prisma("pokalloch", formen.scheibe(0.36, 24), 0.55, 0.575, (0.62, 0.38, 0.06, 1), k, 0.0)
    for sx in (-1, 1):
        for i in range(7):
            a = -PI / 2 + PI * i / 6
            F.kugel("henkel", (sx * (0.42 + 0.26 * math.cos(a)), 0, 0.22 + 0.25 * math.sin(a)), 0.075, gold, 2, k)
    formen.text("1", (0, -0.47, 0.36), 0.42, (0.90, 0.24, 0.30, 1), eltern=k)
    orte = [(-2.05, 3.3), (2.05, 3.3), (-0.78, 5.0), (0.80, 5.0)]
    fs = [P(n, x, y, 0, "schreck") for n, (x, y) in zip(("nachbar", "mom", "nachbarin", "papa"), orte)]
    wege = [0, 1, 2, 3, 0, 1, 3, 2, 0]                    # wer ihn nacheinander hat
    DT, FL = 0.27, 2.15
    m = B.Vector((0, 1.4, 0))

    def fang(i):
        p = B.Vector((*orte[i], 2.5 if i < 2 else 2.9))
        v = (m - p)
        v.z = 0
        return p + v.normalized() * 1.05

    def posieren(t):
        ruhe(fs, t)
        q = min(t, FL) / DT
        n = min(int(q), len(wege) - 2)
        a = min(1.0, q - n)
        f = B.weich(a, 0.25, 1.0)
        von, nach = wege[n], wege[n + 1]
        p = fang(von).lerp(fang(nach), f) + B.Vector((0, 0, 1.3 * math.sin(PI * f)))
        r = t - FL
        k.rotation_euler = (0.3 * B.welle(t, 1.7), math.tau * (n + f) * (1 if n % 2 else -1), 0)
        if r > 0:                                            # dem Zuschauer entgegen
            h = min(1.0, r / 0.5)
            p = fang(wege[-1]).lerp(B.Vector((0.0, -5.7, 3.8)), h * h) + B.Vector((0, 0, 0.9 * math.sin(PI * h)))
            k.rotation_euler = (-7 * h, 0.4 * h, 0)
        k.location = p
        _zeigen(k, r < 0.5)
        for i, g in enumerate(fs):
            x, y = orte[i]
            g.wurzel.rotation_euler.z = math.atan2(m.x - x, -(m.y - y)) * 0.55
            B.glotzen(g, 1)
            B.bruellen(g, t + 0.2 * i, 0.9)
            blick(g, p.x, p.y, 0.8 if r < 0 else 0.0)
            hat = (1 - f) * (i == von) + f * (i == nach) if r < 0 else 0.0
            wurf = an_aus(t, FL - 0.02, FL + 0.3, 0.06) * (i == wege[-1])
            # ohne Pokal: Haende weit weg, mit Pokal: bloss loswerden
            beide(g, (0.95, 0.1, 0.45 + 0.3 * B.welle(t, 5, i)), (0.3, 0.0, 1.0))
            beide(g, (0.15, -0.95, 0.15), (-0.1, -0.95, 0.35), max(hat, wurf))
            B.huepfen(g, t + 0.13 * i, 3.0, 0.22)
            g.wurzel.rotation_euler.x += 0.18 * max(hat, wurf) - 0.10 * (1 - hat) * (r < 0)
    return Szene(*kam(0, -6.3, 4.0, 1.47, 35), posieren, 2.9, dict(fliegt=FL))


def _mog():
    """Nase an Nase, Kinn vor, schmale Augen, keiner blinzelt."""
    wahl._saal()
    g, (s, h) = _gus(-0.98, 3.0, 1.12), _sis(0.98, 3.0, -1.12)
    k = F.klotz("kiste", (1.05, 3.1, 0.3), (0.75, 0.7, 0.3), R.HOLZ, bevel=0.03)
    bpy.context.view_layer.update()
    dz = g.kopf.matrix_world.translation.z - s.kopf.matrix_world.translation.z
    s.wurzel.location.z += dz
    s.grundstellung()
    k.scale.z = max(0.1, dz / 0.6)
    k.location.z = dz / 2
    pu = _publikum(7.0)
    bl = [F.klotz("blitz", (0, 0, 0), (0.17, 0.01, 0.035), (1.0, 0.88, 0.24, 1), bevel=0, glut=1.5) for _ in range(6)]

    def posieren(t):
        ruhe(pu + [g, s], t)
        v = B.weich(t, 0.0, 0.18)
        for f, sx in ((g, -1), (s, 1)):
            f.wurzel.location.x = sx * (1.35 - 0.37 * v)
            f.wurzel.rotation_euler.x += 0.07 * v
            f.kopf.rotation_euler.x -= 0.20 * v                  # Kinn vor
            f.kopf.rotation_euler.y += 0.02 * B.welle(t, 9, sx)
            for a in f.augen:
                a.scale.z *= 1 - 0.58 * v
            beide(f, (0.6, 0.15, -0.8), (0.1, -0.3, -0.9))
        for f in pu:
            B.glotzen(f, 1)
            blick(f, 0, 3.0, 0.8)
        for i, o in enumerate(bl):
            q = (t * 3.5 + i / 6) % 1
            _zeigen(o, t > 0.2)
            a = PI / 2 + (i - 2.5) * 0.42
            o.location = (math.cos(a) * (0.15 + 0.5 * q), 2.0, 3.6 + math.sin(a) * (0.15 + 0.9 * q))
            o.rotation_euler = (0, -a, 0)
            o.scale = (1 - q,) * 3
    return Szene(*kam(0, -3.0, 3.5, 1.53, 35), posieren, 1.4)


def _schach():
    """Mies gelauntes Kind vor dem Brett, Schild I HATE CHESS. Bei "kippt"
    schnippt es den Koenig um."""
    wahl._saal(wand=(0.98, 0.84, 0.50, 1))
    F.klotz("tisch", (0, 3.0, 1.45), (1.95, 0.85, 0.07), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tischfuss", (0, 3.2, 0.7), (0.9, 0.3, 0.7), R.HOLZ, bevel=0.04)
    for i in range(64):
        F.klotz("feld", ((i % 8 - 3.5) * 0.19 - 0.55, 2.9 + (i // 8 - 3.5) * 0.19, 1.54), (0.095, 0.095, 0.02), ((0.96, 0.92, 0.80, 1), (0.30, 0.22, 0.20, 1))[(i + i // 8) % 2], bevel=0)
    for i in range(12):
        c = (0.98, 0.96, 0.90, 1) if i < 6 else (0.14, 0.12, 0.14, 1)
        x, y = (-1 if i < 6 else 1) * (0.475 + 0.19 * (i % 2)) - 0.55, 2.9 + (i % 6 - 2.5) * 0.19
        F.klotz("figur_", (x, y, 1.66), (0.05, 0.05, 0.10), c, bevel=0.02)
        F.kugel("figurkopf", (x, y, 1.80), 0.055, c, 2)
    ko = F.leer("koenig", (-0.55, 2.45, 1.56))
    F.klotz("koenig", (0, 0, 0.17), (0.08, 0.08, 0.17), (0.98, 0.96, 0.90, 1), bevel=0.02, eltern=ko)
    for d in ((0.10, 0.03, 0.03), (0.03, 0.03, 0.10)):
        F.klotz("koenigskreuz", (0, 0, 0.44), d, (1.0, 0.78, 0.20, 1), bevel=0.01, eltern=ko)
    sch = F.leer("schild", (1.12, 2.55, 1.52))
    F.klotz("schildstiel", (0, 0.05, 0.3), (0.05, 0.04, 0.3), R.HOLZ, bevel=0.01, eltern=sch)
    F.klotz("schildfuss", (0, 0, 0.03), (0.3, 0.16, 0.03), R.HOLZ, bevel=0.01, eltern=sch)
    F.klotz("schildbrett", (0, 0, 1.05), (0.74, 0.04, 0.62), (1, 0.99, 0.94, 1), bevel=0.04, eltern=sch)
    for i, tx in enumerate(("I HATE", "CHESS")):
        formen.text(tx, (0, -0.06, 1.29 - 0.48 * i), 0.40, (0.88, 0.20, 0.24, 1), sch, breit=1.3)
    k = besprechung.kind(0, pos=(-0.55, 4.0, 0.4), drehung=0.08, ausdruck="wut")
    KI = 1.0

    def posieren(t):
        ruhe([k], t)
        w = an_aus(t, KI - 0.25, KI + 0.15, 0.1)
        beide(k, (0.45, -0.7, -0.1), (-0.5, -0.35, 0.75))         # Kopf in den Haenden
        B.arm(k, 1, (0.05, -0.9, -0.2), (-0.25, -1.0, -0.15), w)
        k.kopf.rotation_euler.x += 0.10
        k.kopf.rotation_euler.y += 0.10
        for a in k.augen:
            a.scale.z *= 0.55
        seufz = an_aus(t, 1.45, 1.85, 0.12)
        k.wurzel.location.z -= 0.10 * seufz
        B.reden(k, t, 0.5 * seufz, 1)
        f = B.weich(t, KI, KI + 0.22)
        ko.rotation_euler = (1.45 * f + 0.15 * math.exp(-max(0, t - KI - 0.2) * 8) * math.sin(30 * max(0, t - KI - 0.2)), 0, 0)
        ko.location.z = 1.56 + 0.08 * f
        sch.rotation_euler.y = 0.05 + 0.03 * B.welle(t, 0.8)
    return Szene(*kam(0.28, -3.7, 3.7, 1.45, 35), posieren, 2.4, dict(kippt=KI))


def schwester9(aktion="arm"):
    """arm       Armdruecken, bei "knallt" fliegt Gus vom Tisch (gus)
    kuchen    Kuchenessen, ihre leeren Formen stapeln sich, Gus kommt bei
              "hoch" mit Sahne im Gesicht hoch
    sumo      bei "wirft" wirft sie ihn hoch, bei "decke" ist er durch
    flug      Gus fliegt an Wolken und Vogel vorbei nach oben (gus)
    tritt     bei "landet" auf dem Mond, bei "tritt" tritt er zu (gus)
    mondfall  bei "kracht" kommt der Mond durchs Dach ins Rathaus
    danke     die Schwester sitzt jubelnd auf dem Mond (schwester)
    hutsprung bei "springt" springt der Zylinder zur Gans
    sauber    die Stadt glaenzt, goldenes Denkmal der Gans
    fuenfzig  Gus gegen die Gans, 45 zu 0 an der Tafel (gus)
    pokal    vier Leute werfen sich panisch den Pokal zu, bei "fliegt" kommt
             er in die Kamera
    mog       Gus und sie Nase an Nase, Kinn vor, schmale Augen
    schach    mieses Kind am Brett, Schild I HATE CHESS, "kippt" """
    return dict(mog=_mog, schach=_schach, arm=_arm, kuchen=_kuchen, sumo=_sumo, flug=_flug, tritt=_tritt, mondfall=lambda: _buero("mondfall"), danke=lambda: _buero("danke"),
                hutsprung=_hutsprung, sauber=_sauber, fuenfzig=_fuenfzig, pokal=_pokal)[aktion]()
