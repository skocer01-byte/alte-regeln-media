"""Folge 13, neue Fassung: Gus gegen das peinliche Wetter."""
import random
from regie import *
import formen, party, zimmer, gegner, winken, kueche as KU, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

WOLKE, DUNKEL = (0.58, 0.62, 0.74, 1), (0.46, 0.50, 0.62, 1)
LILA = (0.52, 0.34, 0.66, 1)
WASSER = (0.34, 0.66, 0.98, 1)
BLITZ = (1.0, 0.90, 0.28, 1)


def wolkenfigur(**k):
    """Die Wolke, um die es geht. Sie nimmt es persoenlich."""
    def bau(w, kopf):
        t = [F.klotz("wolkenbauch", (0, 0.15, 2.35), (1.15, 0.72, 0.85), WOLKE, bevel=0.45, seg=5, eltern=w)]
        for x, y, z, r in ((-1.05, 0.15, 2.0, 0.62), (1.05, 0.15, 2.0, 0.62), (-0.85, 0.2, 2.9, 0.66), (0.85, 0.2, 2.9, 0.66), (0.0, 0.25, 3.35, 0.78), (-0.45, 0.1, 1.65, 0.58),
                           (0.45, 0.1, 1.65, 0.58), (0.0, 0.5, 2.3, 1.0)):
            t.append(F.kugel("wolkenball", (x, y, z), r, WOLKE if z > 1.8 else DUNKEL, 3, w))
        gegner._vor(kopf, 0.08)
        return t
    return zimmer.moebelfigur("wolke", bau, WOLKE, **{"ausdruck": "wut", **k})


def tornadofigur(**k):
    """Der Tornado sieht aus wie die Tante und winkt."""
    haar = F.HAARFARBE["rot"] if hasattr(F, "HAARFARBE") and "rot" in F.HAARFARBE else (0.78, 0.32, 0.16, 1)

    def bau(w, kopf):
        t = []
        for i in range(9):                                   # Trichter aus Scheiben
            r = 0.16 + 0.085 * i + 0.006 * i * i
            o = formen.prisma("trichter", formen.scheibe(r, 18), -0.13, 0.13, (LILA, (0.66, 0.50, 0.80, 1))[i % 2], w, 0.05)
            o.location = (0.10 * math.sin(i * 1.3), 0.10 * math.cos(i * 1.3), 0.15 + 0.265 * i)
            t.append(o)
        t.append(F.klotz("tornadokopf", (0, 0, 0), (0.78, 0.68, 0.65), F.HAUT["hell"], bevel=0.14, seg=4, eltern=kopf))
        t.append(F.klotz("tornadohaar", (0, 0.06, 0.66), (0.86, 0.74, 0.22), haar, bevel=0.10, eltern=kopf))
        for sx in (-1, 1):
            t.append(F.klotz("tornadohaar", (sx * 0.84, 0.12, -0.05), (0.12, 0.58, 0.72), haar, bevel=0.07, eltern=kopf))
        for i in range(7):                                   # steht im Wind ab
            t.append(F.klotz("straehne", (-0.72 + 0.24 * i, 0.1, 1.05 + 0.16 * (i % 3)), (0.09, 0.30, 0.34), haar, bevel=0.05, eltern=kopf, rot=(0, -0.5 + 0.17 * i, 0)))
        return t
    f = zimmer.moebelfigur("tornado", bau, LILA, beine=False, **{"ausdruck": "froh", **k})
    return f


def _trichter(f, t, tempo=1.0):
    """Dreht den Trichter, nach dem Posieren aufrufen."""
    i = 0
    for o in f.teile:
        if o.name.startswith("trichter"):
            a = t * 9 * tempo - i * 0.7
            o.location.x, o.location.y = 0.16 * math.sin(a) * (1 - i / 11), 0.16 * math.cos(a) * (1 - i / 11)
            o.rotation_euler.z = a
            i += 1


def schirm(s=1.0, farbe=(0.94, 0.26, 0.32, 1)):
    """Aufgespannter Schirm, Griff unten, Mitte am Stiel."""
    h = F.leer("schirm")
    h.scale = (s,) * 3
    F.klotz("schirmstiel", (0, 0, 0), (0.04, 0.04, 0.85), R.HOLZ, bevel=0.01, eltern=h)
    F.klotz("schirmgriff", (0.10, 0, -0.84), (0.14, 0.05, 0.05), R.HOLZ, bevel=0.02, eltern=h)
    for i, (r, z) in enumerate(((1.10, 0.52), (0.86, 0.66), (0.58, 0.78), (0.28, 0.87))):
        formen.prisma("schirmdach", formen.scheibe(r, 8), z - 0.07, z + 0.08, farbe if i % 2 == 0 else (1, 0.96, 0.90, 1), h, 0.02)
    F.kugel("schirmspitze", (0, 0, 1.0), 0.07, farbe, 2, h)
    return h


def _blitz(s=1.0):
    h = F.leer("blitz")
    h.scale = (s,) * 3
    for x, z, r in ((0.12, 0.42, 0.42), (0.0, 0.0, -0.9), (-0.14, -0.42, 0.42)):
        F.klotz("blitz", (x, 0, z), (0.09, 0.05, 0.34 if abs(z) > 0.1 else 0.24), BLITZ, bevel=0.01, eltern=h, rot=(0, r, 0), glut=1.6)
    return h


S.STREITER["wolke"] = dict(wer=wolkenfigur, farben=(WOLKE, DUNKEL), ding=lambda: schirm(0.6), fetzen=((0.05, 0.05, 0.16), WASSER))
S.STREITER["tornado"] = dict(wer=tornadofigur, farben=(LILA, LILA), ding=lambda: schirm(0.6), fetzen=((0.10, 0.03, 0.10), LILA))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    if helm:
        GG._helm(g)
    return g


def _flipflops(g):
    for h in g.hueften:
        F.klotz("flipflop", (0, -0.10, -1.30), (0.27, 0.42, 0.05), (1.0, 0.36, 0.62, 1), bevel=0.03, eltern=h)
        F.klotz("riemen", (0, -0.30, -1.10), (0.25, 0.06, 0.06), (1.0, 0.84, 0.24, 1), bevel=0.02, eltern=h)


def _grau(seed=28):
    winken._grau(seed)
    D.hausreihe(seed=seed % 23)


def _regen(n=130):
    """Regen ueberall, schraeg moeglich."""
    rnd = random.Random(7)
    st = [(F.klotz("regenstab", (0, 0, 0), (0.018, 0.018, rnd.uniform(0.16, 0.30)), (0.84, 0.93, 1.0, 1), bevel=0, glut=0.35), rnd.uniform(-4, 4), rnd.uniform(0.2, 7.5), rnd.random()) for _ in range(n)]

    def setzen(t, an=1.0, wind=0.0):
        for i, (o, x, y, ph) in enumerate(st):
            k = (t * 1.9 + ph) % 1
            _zeigen(o, i < n * an)
            o.location = (x + wind * 6 * (k - 0.5), y, 7.5 * (1 - k))
            o.rotation_euler = (0, -math.atan(wind * 0.8), 0)
    return setzen


def _hinwerfen():
    """Einer hebt die Hand, bei "hand" liegen alle flach."""
    D.tag(seed=91)
    D.hausreihe(seed=5)
    w_ = P("nachbar", 0.0, 4.4, 0, "froh")
    fs = [P(n, x, y, 0, "schreck") for n, x, y in (("nachbarin", -1.55, 2.5), ("nachbar2", 1.55, 2.7), ("papa", -2.5, 5.0), ("oma", 2.45, 5.2), ("nachbar3", -1.2, 6.6), ("nachbarin2", 1.3, 6.8))]
    st = [KU.staub((f.wurzel.location.x, f.wurzel.location.y - 0.4, 0.2), n=6, seed=i) for i, f in enumerate(fs)]
    HA = 0.55

    def posieren(t):
        ruhe([w_] + fs, t)
        w = B.weich(t, HA - 0.2, HA)
        B.arm(w_, 1, (0.6, -0.1, 0.9), (0.45 * B.welle(t, 2.0), -0.1, 1.0), w)
        v = B.weich(t, HA + 0.9, HA + 1.0)
        B.glotzen(w_, v)
        for i, f in enumerate(fs):
            a = HA + 0.06 + 0.05 * i
            k = B.weich(t, a, a + 0.28)
            s = (-1, 1)[i % 2]
            B.bruellen(f, t, B.weich(t, HA, HA + 0.08))
            beide(f, (0.5, -0.3, 1.0), (0.1, -0.1, 1.0), B.weich(t, HA, HA + 0.1))
            f.wurzel.rotation_euler = (0, s * 1.5 * k, 0)
            f.wurzel.location.x -= s * 1.6 * k
            f.wurzel.location.z += 0.45 * k + 1.1 * math.sin(PI * k)
            st[i](t - a - 0.26)
    return Szene(*kam(0, -6.6, 5.2, 1.37, 34), posieren, 2.4, dict(hand=HA))


def _tornado():
    """Der Tornado kommt, sieht aus wie die Tante und winkt mit beiden Armen."""
    _grau(28)
    e = tornadofigur(pos=(0, 5.0, 0))
    e.wurzel.scale = [q * 1.45 for q in e.wurzel.scale]
    e.grundstellung()
    T = P("tante", -2.0, 2.4, 0.9, "schreck")
    rnd = random.Random(4)
    sa = [X.brokkoli(s=0.5) if i % 3 == 0 else F.klotz("truemmer", (0, 0, 0), (0.16, 0.16, 0.16), party.BUNT[i % 5], bevel=0.03) for i in range(12)]
    re = _regen(70)

    def posieren(t):
        re(t, 1, 0.5)
        ruhe([e, T], t)
        e.wurzel.location.x = 0.8 + 0.7 * B.welle(t, 0.5)
        e.wurzel.location.y = B.misch(9.5, 4.6, B.weich(t, 0, 0.9))
        beide(e, (0.8, -0.15, 0.8), (0.55 * B.welle(t, 2.4), -0.1, 1.0))
        e.wurzel.rotation_euler.y += 0.12 * B.welle(t, 1.1)
        _trichter(e, t)
        B.glotzen(T, 1)
        blick(T, 0.8, 5, 0.7)
        beide(T, (0.5, -0.3, 0.9), (-0.4, -0.1, 0.8))
        for i, o in enumerate(sa):
            a = t * 5 + i * 0.52
            r = 1.3 + 0.13 * i
            o.location = (e.wurzel.location.x + r * math.cos(a), e.wurzel.location.y + r * 0.8 * math.sin(a), 0.5 + 0.42 * i + 0.3 * B.welle(t, 1, i))
            o.rotation_euler = (a, a * 0.7, 0)
    return Szene(*kam(0, -5.4, 4.0, 1.51, 34), posieren, 2.6)


def _rennt():
    """Gus rennt gegen den Sturm, in Flipflops."""
    _grau(30)
    g = _gus(0, 3.0, 1.1)
    _flipflops(g)
    re = _regen(110)
    wi = [(F.klotz("wind", (0, 0, 0), (0.6, 0.02, 0.025), (1, 1, 1, 1), bevel=0, glut=0.4) if i % 3 else F.klotz("blatt", (0, 0, 0), (0.13, 0.02, 0.10), ((0.90, 0.46, 0.14, 1), (0.52, 0.72, 0.22, 1))[i % 2], bevel=0.01), i) for i in range(20)]
    FL = 1.5

    def posieren(t):
        re(t, 1, -1.1)
        ruhe([g], t)
        x = -1.6 + 0.9 * t
        g.wurzel.location.x = x
        B.gehen(g, t, 4.2, 1.2, 1.0, arme=(False, False))
        g.wurzel.rotation_euler.x += 0.42 + 0.04 * B.welle(t, 7)
        beide(g, (0.25, 0.75, -0.35), (0.1, 0.9, 0.1 + 0.2 * B.welle(t, 6)))
        B.bruellen(g, t, 1)
        for o, i in wi:
            k = (t * 1.9 + i * 0.37) % 1
            o.location = (4.0 - 8.0 * k, 2.0 + (i % 5), 0.7 + 0.28 * i)
            if i % 3 == 0:
                o.rotation_euler = (9 * k, 7 * k + i, 0)
    return Szene(*kam(0, -5.0, 3.3, 1.50, 35), posieren, 2.5)


def _schirm():
    """Er wirft den Schirm hoch, bei "zurueck" kommt er schneller zurueck."""
    _grau(31)
    g = _gus(-1.2, 2.9, 0.75)
    e = wolkenfigur(pos=(1.15, 5.4, 2.1), drehung=-0.45)
    ohne_beine([e])
    s = schirm(0.85)
    re = _regen(60)
    WU, ZU, TR = 0.45, 1.15, 1.45
    oben = B.Vector((1.0, 4.4, 4.6))

    def posieren(t):
        re(t, 1, 0.2)
        ruhe([g, e], t)
        e.wurzel.location.z += 0.2 * B.welle(t, 0.8)
        w = an_aus(t, WU - 0.1, WU + 0.2, 0.1)
        B.arm(g, 1, (0.4, 0.5, 0.8), (0.2, 0.3, 1.0), 1 - B.weich(t, WU - 0.1, WU))
        B.arm(g, 1, (0.0, -0.9, 0.7), w=w)
        B.faust(g, t, 0, 1)
        B.bruellen(g, t, 1)
        bpy.context.view_layer.update()
        ha = hand(g, 1)
        f = B.weich(t, ZU - 0.15, ZU)
        B.arm(e, 0, (0.4, 0.5, 0.9), (0.2, 0.2, 1.0), an_aus(t, WU + 0.35, ZU - 0.1, 0.1))
        B.arm(e, 0, (0.1, -1.0, -0.2), w=f)
        r = t - TR
        kopf = B.Vector((-1.2, 2.85, 3.5))
        if t < WU:
            s.location, s.rotation_euler = ha + B.Vector((0, 0, 0.5)), (0, 0.3, 0)
        elif t < WU + 0.35:
            k = (t - WU) / 0.35
            s.location, s.rotation_euler = ha.lerp(oben, k), (0, 0.9, 0)
        elif t < ZU:
            s.location, s.rotation_euler = oben + B.Vector((-0.6, -0.2, 0.6)), (0, 0.3 * B.welle(t, 3), 0)
        else:
            k = min(1.0, (t - ZU) / (TR - ZU))
            s.location, s.rotation_euler = oben.lerp(kopf, k), (0, 0.8 * (1 - k) + 0.08 * B.welle(t, 3) * (k >= 1), 0)
        if r > 0:                                    # steckt bis zum Hals im Schirm
            g.wurzel.scale.z *= 1 - 0.14 * math.exp(-r * 6)
            B.glotzen(g, 1)
            B.bruellen(g, t, 0)
            beide(g, (0.9, 0, -0.2), (0.7, -0.2, -0.3))
            s.location.z = 3.5 + 0.35 * math.exp(-r * 6)
    return Szene(*kam(0, -5.6, 3.9, 1.52, 34), posieren, 2.4, dict(wirft=WU, zurueck=ZU, trifft=TR))


def _seil():
    """Der Tornado zieht Gus am Seil durch die Stadt, Wasserski in Flipflops."""
    winken._grau(32)
    vor = set(bpy.data.objects)
    D.hausreihe(seed=9)
    zug = F.leer("haeuserzug")
    for o in [o for o in bpy.data.objects if o not in vor and o is not zug and o.parent is None]:
        o.parent = zug
    F.beweglich([zug])
    e = tornadofigur(pos=(1.45, 3.9, 0), drehung=0.35)
    g = _gus(-1.55, 3.0, 1.2)
    _flipflops(g)
    c = (0.90, 0.70, 0.40, 1)
    se = [F.klotz("seil", (0, 0, 0), (0.06, 0.06, 0.5), c, bevel=0.02) for _ in range(6)]
    sl = formen.prisma("schlinge", formen.scheibe(0.60, 20), -0.08, 0.08, c, None, 0.04)
    sp = [F.kugel("wasserspritzer", (0, 0, 0), 0.08 + 0.03 * (i % 3), (0.84, 0.93, 1.0, 1), 2) for i in range(22)]
    wi = [F.klotz("wind", (0, 0, 0), (0.55, 0.02, 0.025), (1, 1, 1, 1), bevel=0, glut=0.4) for _ in range(12)]
    re = _regen(70)

    def posieren(t):
        re(t, 1, -0.9)
        ruhe([e, g], t)
        zug.location.x = 5.0 - 4.0 * t
        kurve = B.welle(t, 0.55)
        beide(e, (0.85, -0.1, 0.8), (0.5 * B.welle(t, 2.6), -0.1, 1.0))
        e.wurzel.location.x += 0.25 * kurve
        e.wurzel.location.z += 0.12 * abs(B.welle(t, 2))
        e.wurzel.rotation_euler.y += 0.16
        _trichter(e, t, 1.3)
        g.wurzel.location.y += 0.5 * kurve
        hops = max(0.0, B.welle(t, 0.9, 1.0)) ** 2
        g.wurzel.location.z += 0.9 * hops
        g.wurzel.rotation_euler.x -= 0.38 + 0.06 * B.welle(t, 4)       # haengt nach hinten
        for q in g.hueften:
            q.rotation_euler.x -= 0.45
        beide(g, (-0.10, -1.0, 0.0))
        B.bruellen(g, t, 1)
        B.glotzen(g, 0.9)
        bpy.context.view_layer.update()
        h = (hand(g, 0) + hand(g, 1)) / 2
        m = B.Vector((e.wurzel.location.x, 3.9, 1.35 + e.wurzel.location.z))
        sl.location = m
        for i, s in enumerate(se):
            p, n = h.lerp(m, i / 6), h.lerp(m, (i + 1) / 6)
            d = n - p
            s.location = (p + n) / 2
            s.scale.z = d.length / 0.98
            s.rotation_euler = B.Vector((0, 0, 1)).rotation_difference(d).to_euler()
        fu = g.hueften[0].matrix_world @ B.Vector((0.2, 0, -1.3))
        for i, o in enumerate(sp):
            k = (t * 2.2 + i / 22) % 1
            _zeigen(o, hops < 0.4)
            o.location = (fu.x - 1.6 * k, fu.y - 0.4 + 0.1 * (i % 7), 0.1 + (1.5 + 0.4 * (i % 4)) * k - 2.0 * k * k)
        for i, o in enumerate(wi):
            k = (t * 1.8 + i * 0.37) % 1
            o.location = (4.0 - 8.0 * k, 5.5 + (i % 3), 0.8 + 0.45 * i)
    return Szene(*kam(0, -7.4, 3.8, 1.50, 34), posieren, 2.8)


def _gary():
    """Der Blitz schreibt G, A, R, Y an den Himmel. Gus liest mit."""
    _grau(33)
    g = _gus(0, 2.7, PI - 0.25)
    bu = [formen.text(c, (-2.25 + 1.5 * i, 7.2, 7.3 + 0.25 * (-1) ** i), 2.5, BLITZ, rot=(PI / 2, 0.10 * (-1) ** i, 0)) for i, c in enumerate("GARY")]
    F.klotz("gewitter", (0, 12.5, 14), (24, 0.1, 14), (0.16, 0.18, 0.34, 1), bevel=0, glut=0.15)
    bl = [_blitz(1.9) for _ in range(4)]
    la = R.lichtquelle((0, 3.0, 7.0), 0, (1.0, 0.95, 0.7))
    re = _regen(70)
    T_ = (0.3, 0.65, 1.0, 1.35)

    def posieren(t):
        re(t, 1, 0.15)
        ruhe([g], t)
        hell = 0.0
        for i, a in enumerate(T_):
            r = t - a
            _zeigen(bu[i], r > 0)
            bu[i].scale = (1 + 0.5 * math.exp(-max(0, r) * 9),) * 3
            _zeigen(bl[i], -0.02 < r < 0.18)
            bl[i].location = (-2.25 + 1.5 * i, 6.8, 7.4)
            if r > 0:
                hell = max(hell, math.exp(-r * 8))
        la.data.energy = 2200 * hell
        g.kopf.rotation_euler.x -= 0.30
        w = B.weich(t, T_[3] + 0.2, T_[3] + 0.3)
        beide(g, (0.9, -0.1, 0.5), (0.4, -0.1, 1.0), w)
        g.wurzel.location.z += 0.25 * abs(B.welle(t, 2.4)) * w
    return Szene(*kam(0, -5.6, 3.4, 1.66, 31), posieren, 2.6, dict(g=T_[0], a=T_[1], r=T_[2], y=T_[3]))


def _nass():
    """Gus nah, klatschnass, bruellt in den Himmel."""
    _grau(34)
    g = _gus(0, 3.0)
    re = _regen(120)
    tr = [F.kugel("tropfen", (0, 0, 0), 0.055, WASSER, 2) for _ in range(14)]

    def posieren(t):
        re(t, 1, 0.1)
        ruhe([g], t)
        g.kopf.rotation_euler.x -= 0.10
        B.faust(g, t, 1, 1)
        B.bruellen(g, t, 1)
        g.wurzel.location.x += 0.03 * B.welle(t, 9)
        for i, o in enumerate(tr):
            k = (t * 1.3 + i * 0.37) % 1
            o.location = (-0.95 + 1.9 * i / 13, 1.95, 3.52 - 2.4 * k * k)
            o.scale = (0.8, 0.8, 1 + 1.2 * k)
    return Szene(*kam(0, -1.9, 3.5, 1.56, 35), posieren, 2.3)


def _weint():
    """Gus boxt die Wolke, ab "heult" weint sie, das Wasser steigt."""
    _grau(35)
    e = wolkenfigur(pos=(0.95, 5.0, 1.7), drehung=-0.35, ausdruck="schreck")
    e.wurzel.scale = [q * 1.2 for q in e.wurzel.scale]
    e.grundstellung()
    ohne_beine([e])
    g = _gus(-1.15, 3.1, 0.9)
    wa = F.klotz("flut", (0, 4.5, -0.6), (14, 9, 0.6), WASSER, bevel=0, glut=0.15)
    tr = [(F.kugel("traene", (0, 0, 0), 0.15, WASSER, 2, glut=0.2), i) for i in range(44)]
    en = F.leer("ente")
    F.kugel("entenleib", (0, 0, 0.12), 0.30, (1.0, 0.84, 0.20, 1), 3, en).scale = (1.25, 0.9, 0.8)
    F.kugel("entenkopf", (-0.25, 0, 0.45), 0.20, (1.0, 0.84, 0.20, 1), 3, en)
    F.klotz("entenschnabel", (-0.48, 0, 0.42), (0.10, 0.08, 0.04), (1.0, 0.50, 0.12, 1), bevel=0.02, eltern=en)
    BO, HE = 0.45, 0.85

    def posieren(t):
        ruhe([g, e], t)
        b = an_aus(t, BO, BO + 0.15, 0.08)
        h = B.weich(t, HE, HE + 0.15)
        fl = 2.15 * B.weich(t, HE + 0.2, 3.0)
        g.wurzel.location.z += 1.0 * math.sin(PI * B.weich(t, BO - 0.3, BO + 0.35)) + max(0, fl - 1.1) + 0.08 * B.welle(t, 1.2) * h
        g.wurzel.location.x += 0.5 * b
        B.faust(g, t, 1, 1 - b)
        B.arm(g, 1, (0.0, -1.0, 0.35), w=b)
        B.bruellen(g, t, 1 - h)
        B.glotzen(g, h)
        beide(g, (0.95, -0.2, 0.1 + 0.2 * B.welle(t, 1.5)), (0.6, -0.5, 0.2), h)
        e.wurzel.location.x += 0.25 * b
        e.wurzel.location.z += 0.10 * B.welle(t, 5) * h
        B.bruellen(e, 0, h * (0.7 + 0.3 * B.welle(t, 2.5)))
        e.kopf.rotation_euler.x -= 0.15 * h
        beide(e, (0.5, -0.5, 0.6), (-0.5, -0.5, 0.5), h * 0.9)
        for a in e.augen:
            a.scale.z *= 1 - 0.75 * h
        bpy.context.view_layer.update()
        for o, i in tr:
            k = (t * 1.5 + i / 44) % 1
            _zeigen(o, h > 0.5)
            sx = (-1, 1)[i % 2]
            p = e.kopf.matrix_world @ B.Vector((sx * 0.45, -0.85, 0.0))
            o.location = p + B.Vector((sx * 1.5 * k + 0.08 * math.sin(i), -0.9 * k, 0.9 * k - 5.5 * k * k))
        wa.location.z = -0.62 + fl
        en.location = (2.6 - 0.9 * t, 2.2, -0.05 + fl + 0.05 * B.welle(t, 1.4))
        _zeigen(en, fl > 0.3)
    return Szene(*kam(0, -5.8, 4.0, 1.50, 34), posieren, 3.0, dict(boxt=BO, heult=HE))


def _tanz(aktion):
    """still: Gus steht im Regen, bei "idee" hebt er den Kopf. tanzt: er
    tanzt furchtbar. alle: die Stadt macht mit, bei "sonne" knallt sie an."""
    _grau(36)
    g = _gus(0, 2.9)
    _flipflops(g)
    re = _regen(110)
    fs = []
    if aktion == "alle":
        fs = [P(n, x, y, 0, "froh") for n, x, y in (("nachbar", -1.9, 4.2), ("nachbarin", 1.9, 4.2), ("tante", -0.95, 5.8), ("oma", 1.0, 5.8), ("papa", -2.8, 6.8), ("mom", 2.8, 6.8), ("nachbar2", 0.1, 7.4))]
    so = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    kr = [o.data.energy for o in so]
    wl = bpy.context.scene.world.node_tree.nodes["Background"].inputs
    w0 = wl[1].default_value
    bo = F.leer("regenbogen", (0, 20, 1.0))
    if aktion == "alle":
        for j, c in enumerate(((0.95, 0.25, 0.28, 1), (1.0, 0.60, 0.16, 1), (1.0, 0.90, 0.28, 1), (0.34, 0.80, 0.42, 1), (0.26, 0.56, 0.96, 1), (0.60, 0.36, 0.84, 1))):
            r = 9.5 - 0.5 * j
            for i in range(30):
                a = PI * (i + 0.5) / 30
                F.klotz("bogen", (r * math.cos(a), 0, r * math.sin(a)), (r * PI / 60 + 0.03, 0.05, 0.26), c, bevel=0, eltern=bo, rot=(0, PI / 2 - a, 0), glut=0.35)
    hh = next((o for o in bpy.data.objects if o.name.startswith("himmel")), None)
    SO, ID = 1.2, 1.1

    def posieren(t):
        s = B.weich(t, SO, SO + 0.2) if aktion == "alle" else 0.0
        re(t, 1 - s, 0.1)
        ruhe([g] + fs, t)
        for o, e in zip(so, kr):
            o.data.energy = e * (1 + 1.9 * s + 1.0 * s * math.exp(-max(0, t - SO) * 4))
        wl[1].default_value = w0 * (1 + 0.4 * s)
        _zeigen(bo, s > 0.02)
        bo.scale = (1, 1, max(0.01, s))
        if aktion == "still":
            w = B.weich(t, ID, ID + 0.1)
            g.kopf.rotation_euler.x += 0.35 * (1 - w)
            beide(g, (0.1, 0, -1.0))
            B.glotzen(g, 0.9 * w)
            g.wurzel.location.z += 0.10 * math.sin(PI * B.weich(t, ID, ID + 0.25))
            return
        B.tanzen(g, t, 2.6)
        # furchtbar: Hueftkreisen, ein Bein weg, im Kreis
        g.wurzel.rotation_euler.z = math.tau * B.weich((t % 1.6), 1.0, 1.5)
        g.wurzel.rotation_euler.x += 0.16 * B.welle(t, 1.3)
        g.hueften[int(t * 2.6) % 2].rotation_euler.y += (-1, 1)[int(t * 2.6) % 2] * -0.9
        B.bruellen(g, t, 0.7)
        for i, f in enumerate(fs):
            B.tanzen(f, t + 0.08 * i, 2.6)
            f.hueften[(int(t * 2.6) + i) % 2].rotation_euler.x -= 0.6
            B.reden(f, t + i, 0.8)
    return Szene(*(kam(0, -6.6, 5.2, 1.43, 34) if aktion == "alle" else kam(0, -5.0, 3.5, 1.50, 35)), posieren, 2.8, dict(sonne=SO) if aktion == "alle" else dict(idee=ID) if aktion == "still" else None)


def _jubel(aktion):
    """winkt: alle klatschen, Gus winkt gross. hund: bei "schwenk" geht Gus
    zur Seite, hinter ihm macht der Hund einen Handstand. wolke: eine kleine
    Wolke schiebt sich ueber Gus, bei "regen" regnet sie."""
    D.tag(seed=97)
    D.hausreihe(seed=9)
    g = _gus(0, 2.7)
    _flipflops(g)
    if aktion == "wolke":
        h, re = X.regen((0, 2.7), r=0.95, hoehe=5.2, n=60)
        kl = F.leer("wolkengesicht", (0, 2.1, 5.3))
        for sx in (-1, 1):
            F.klotz("auge", (sx * 0.24, 0, 0), (0.15, 0.03, 0.13), (1, 1, 1, 1), bevel=0.02, eltern=kl)
            F.klotz("pupille", (sx * 0.24, -0.035, -0.05), (0.06, 0.02, 0.06), (0.05, 0.05, 0.08, 1), bevel=0.01, eltern=kl)
        F.klotz("mund", (0, 0, -0.24), (0.14, 0.03, 0.03), (0.16, 0.14, 0.22, 1), bevel=0.01, eltern=kl)
        RE = 1.1

        def posieren(t):
            ruhe([g], t)
            x = 3.8 * (1 - B.weich(t, 0.0, RE - 0.1))
            h.location.x = x
            kl.location.x = x
            re(t, B.weich(t, RE, RE + 0.1) if t > RE else 0.03)
            w = B.weich(t, RE - 0.35, RE - 0.25)
            B.arm(g, 1, (0.6, -0.1, 0.9), (0.2, -0.1, 1.0), 1 - B.weich(t, RE + 0.2, RE + 0.8))
            g.kopf.rotation_euler.x -= 0.25 * w * (1 - B.weich(t, RE + 0.3, RE + 0.4))
            for a in g.augen:
                a.scale.z *= 1 - 0.4 * B.weich(t, RE + 0.3, RE + 0.5)
        return Szene(*kam(0, -4.6, 3.9, 1.52, 34), posieren, 2.6, dict(regen=RE))
    hu = X.Hund((0.15, 5.0, 0), 0.9, 1.35)
    fs = [P(n, x, y, 0, "froh") for n, x, y in (("nachbar", -2.3, 5.2), ("nachbarin", 2.5, 5.2), ("tante", -2.0, 7.2), ("oma", 2.2, 7.2), ("nachbar2", 0.2, 8.0))]
    konf = [(F.klotz("konfetti", (0, 0, 0), (0.07, 0.01, 0.05), party.BUNT[i % 5], bevel=0), i) for i in range(40)]
    SW = 0.6

    def posieren(t):
        ruhe([g] + fs, t)
        s = B.weich(t, SW, SW + 0.35) if aktion == "hund" else 0.0
        v = B.weich(t, SW + 0.5, SW + 0.65) if aktion == "hund" else 0.0
        g.wurzel.location.x -= 1.55 * s
        B.arm(g, 1, (0.7, -0.1, 0.9), (0.5 * B.welle(t, 1.8), -0.1, 1.0), 1 - 0.0 * v)
        B.arm(g, 0, (0.9, -0.1, 0.2), (0.5, -0.1, 0.9), 1 - v)
        if v > 0:                                          # Hand bleibt oben haengen
            B.arm(g, 1, (0.7, -0.1, 0.7), (0.2, -0.1, 1.0), v)
            blick(g, 0.6, 5.0, 1.0 * v)
            B.glotzen(g, v)
        for i, f in enumerate(fs):
            k = 0.5 + 0.5 * B.welle(t, 3.2, i * 0.3)
            beide(f, (0.25, -0.8, 0.0), (-0.25 - 0.35 * k, -0.7, 0.55))
            blick(f, 0.15, 5.0, 0.8 if aktion == "hund" else 0.3)
            B.huepfen(f, t + 0.1 * i, 2.0, 0.15)
        _zeigen(hu.wurzel, aktion == "hund")
        hu.leben(t)
        # Handstand auf den Vorderpfoten
        kipp = 1.45 + 0.08 * B.welle(t, 1.3)
        hu.wurzel.rotation_euler = (kipp, 0, 0.9)
        hu.wurzel.location = (0.55, 5.0, 1.35)
        for i, b in enumerate(hu.beine):
            vorn = i % 2 == 0
            b.rotation_euler.x = -kipp if vorn else 0.5 * B.welle(t, 1.6, i) + 1.3
        hu.kopf.rotation_euler.x = -1.25
        for o, i in konf:
            k = (t * 0.5 + i * 0.137) % 1
            o.location = (3.2 * math.sin(i * 2.4), 3.0 + (i % 5), 6.6 * (1 - k))
            o.rotation_euler = (9 * k + i, 7 * k, i)
    return Szene(*kam(0, -5.4, 3.8, 1.49, 34), posieren, 2.6, dict(schwenk=SW) if aktion == "hund" else None)


def _bett():
    """Gus liegt nachts wach, die kleine Wolke regnet ueber dem Bett."""
    S._leer(((0.22, 0.26, 0.56, 1), 0.60))
    S._waende(10, 9, 7.2, (0.40, 0.48, 0.80, 1), seed=3)
    L.dielenboden(10, 9, (0.46, 0.34, 0.34, 1), seed=3, brett=0.6)
    F.klotz("fenster", (-2.2, 8.7, 5.0), (1.0, 0.05, 1.0), (0.10, 0.14, 0.40, 1), bevel=0.02, glut=0.4)
    F.kugel("mond", (-2.0, 8.6, 5.3), 0.42, (1.0, 0.96, 0.78, 1), 3, glut=1.6).scale.y = 0.1
    F.klotz("bettrahmen", (0, 4.8, 0.55), (1.9, 2.5, 0.35), R.HOLZ, bevel=0.08)
    F.klotz("kopfteil", (0, 7.3, 1.9), (2.0, 0.15, 1.5), R.HOLZ, bevel=0.10)
    F.klotz("matratze", (0, 4.7, 1.1), (1.8, 2.4, 0.28), (0.94, 0.95, 1.0, 1), bevel=0.12)
    F.klotz("kissen", (0, 6.5, 2.0), (1.35, 0.35, 0.75), (1, 1, 1, 1), bevel=0.25, seg=4)
    g = _gus(0, 5.9, 0, 0.0)
    ohne_beine([g])
    F.klotz("bettdecke", (0, 3.9, 1.62), (1.88, 1.9, 0.45), (0.34, 0.66, 0.56, 1), bevel=0.25, seg=4)
    h, re = X.regen((0, 4.9), r=1.0, hoehe=5.6, n=60)
    R.lichtquelle((-2.6, 2.0, 5.6), 170, (0.62, 0.74, 1.0))

    def posieren(t):
        ruhe([g], t)
        re(t, 1)
        g.wurzel.location.z = 0.15
        beide(g, (0.35, -0.9, -0.3), (-0.3, -0.9, 0.0))
        B.glotzen(g, 1)
        g.kopf.rotation_euler.z = 0.12 * (B.weich(t, 0.8, 0.9) - 2 * B.weich(t, 1.6, 1.7))
    return Szene(*kam(0, -3.6, 4.3, 1.45, 35), posieren, 3.0)


def regen13(aktion="hinwerfen"):
    """hinwerfen bei "hand" winkt einer, alle werfen sich hin
    tornado   der Tornado mit Tantenhaaren winkt
    rennt     Gus gegen den Wind, Flipflops (gus)
    schirm    "wirft", "zurueck", bei "trifft" steckt der Schirm auf ihm (gus)
    seil      der Tornado zieht Gus am Seil durch die Stadt (gus)
    gary      bei g, a, r, y schreibt der Blitz GARY
    nass      Gus nah, klatschnass (gus)
    weint     "boxt", ab "heult" weint die Wolke, das Wasser steigt (gus)
    still     Gus im Regen, bei "idee" schaut er hoch (gus)
    tanzt     er tanzt furchtbar allein (gus)
    alle      die Stadt tanzt mit, bei "sonne" Sonne und Regenbogen (gus)
    winkt     alle klatschen, Gus winkt (gus)
    hund      ab "schwenk" sieht man den Hund im Handstand (gus)
    wolke     kleine Wolke ueber Gus, ab "regen" (gus)
    bett      Gus nachts wach, es regnet im Bett"""
    return dict(hinwerfen=_hinwerfen, tornado=_tornado, rennt=_rennt, schirm=_schirm, seil=_seil, gary=_gary, nass=_nass, weint=_weint, bett=_bett,
                still=lambda: _tanz("still"), tanzt=lambda: _tanz("tanzt"), alle=lambda: _tanz("alle")).get(aktion, lambda: _jubel(aktion))()
