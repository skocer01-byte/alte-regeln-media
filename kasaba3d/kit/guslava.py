"""Folge 11, neue Fassung: Gus gegen die Lava."""
import random
from regie import *
import formen, party, zimmer, lava, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

GLUT = ((0.96, 0.22, 0.03, 1), (1.0, 0.36, 0.04, 1), (1.0, 0.55, 0.08, 1))
KRUSTE = (0.26, 0.12, 0.12, 1)
TEPPICH = ((0.22, 0.34, 0.72, 1), (0.98, 0.80, 0.30, 1), (0.84, 0.22, 0.34, 1))
RUSS = (0.10, 0.09, 0.10, 1)


def lavafigur(umhang=True, **k):
    """Der Boden steht auf. Traegt den Teppich als Umhang."""
    def bau(w, kopf):
        t = [F.klotz("lavabauch", (0, 0.05, 1.45), (1.12, 0.66, 0.70), GLUT[0], bevel=0.22, seg=4, eltern=w, glut=0.55),
             F.klotz("lavabrust", (0, 0.05, 2.35), (1.00, 0.68, 0.55), GLUT[1], bevel=0.20, seg=4, eltern=w, glut=0.55),
             F.klotz("lavakopf", (0, 0.05, 3.20), (0.92, 0.70, 0.66), GLUT[1], bevel=0.18, seg=4, eltern=w, glut=0.50)]
        for x, z, b, h in ((-0.62, 1.35, 0.26, 0.20), (0.42, 1.08, 0.34, 0.16), (0.72, 1.75, 0.20, 0.22), (-0.30, 1.92, 0.24, 0.10)):
            t.append(F.klotz("kruste", (x, -0.60, z), (b, 0.07, h), KRUSTE, bevel=0.04, eltern=w, rot=(0, 0.2 * x, 0)))
        for i, (x, y, r) in enumerate(((-0.55, 0.1, 0.26), (0.0, 0.0, 0.34), (0.50, 0.15, 0.24), (0.25, 0.3, 0.2))):
            t.append(F.kugel("lavahaar", (x, y, 3.86), r, GLUT[2], 3, w, glut=0.9))
        for i, (x, z) in enumerate(((-0.88, 2.0), (0.90, 1.35), (0.15, 0.80), (-0.5, 0.82))):
            t.append(F.kugel("lavatropfen", (x, -0.45, z), 0.18, GLUT[2], 2, w, glut=0.9))
        if umhang:
            for i in range(7):
                t.append(F.klotz("teppich", ((i - 3) * 0.46, 0.84 + 0.05 * (i % 2), 1.62), (0.235, 0.06, 1.42), TEPPICH[(0, 1, 2, 0, 2, 1, 0)[i]], bevel=0.02, eltern=w))
                t.append(F.klotz("franse", ((i - 3) * 0.46, 0.84, 0.16), (0.16, 0.03, 0.14), (1, 0.96, 0.86, 1), bevel=0.01, eltern=w))
            t.append(F.klotz("kragen", (0, 0.10, 2.72), (1.16, 0.82, 0.10), TEPPICH[0], bevel=0.05, eltern=w))
            t.append(F.kugel("brosche", (0, -0.74, 2.70), 0.17, TEPPICH[1], 3, w))
        return t
    return zimmer.moebelfigur("lava", bau, GLUT[1], **{"ausdruck": "wut", **k})


def _kachel():
    h = F.leer("lavaklumpen")
    F.kugel("klumpen", (0, 0, 0), 0.42, GLUT[1], 3, h, glut=0.8)
    for a in range(4):
        F.klotz("kruste", (0.32 * math.cos(a * 1.57), -0.1, 0.32 * math.sin(a * 1.57)), (0.14, 0.14, 0.1), KRUSTE, bevel=0.04, eltern=h)
    return h


S.STREITER["lava"] = dict(wer=lavafigur, farben=(GLUT[1], GLUT[0]), ding=_kachel, fetzen=((0.10, 0.10, 0.10), GLUT[2]))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    GG._helm(g)
    return g


def _russ(g, k=1.0):
    """Schwarzes Gesicht, Augen und Mund bleiben frei."""
    F.klotz("russgesicht", (0, 0, -0.10), (0.79, 0.690, 0.555), RUSS, bevel=0.06, eltern=g.kopf)
    for sx in (-1, 1):
        F.klotz("russbraue", (sx * 0.36, -0.70, 0.34), (0.15, 0.03, 0.03), (0.98, 0.60, 0.20, 1), bevel=0.01, eltern=g.kopf, glut=0.6, rot=(0, sx * 0.25, 0))


def _rauch(n=10, farbe=(0.42, 0.40, 0.44, 1), r=0.17):
    o = [F.kugel("qualm", (0, 0, 0), r, farbe, 2) for _ in range(n)]

    def setzen(t, ort, an=True, hoch=1.6, breit=0.4):
        for i, k in enumerate(o):
            q = (t * 0.9 + i / n) % 1
            k.hide_render = k.hide_viewport = not an
            k.location = B.Vector(ort) + B.Vector((breit * math.sin(i * 2.4) * (0.3 + q), -0.1, hoch * q))
            k.scale = (0.4 + 1.1 * q - 0.9 * q ** 4,) * 3
    return setzen


def _te(g):
    """Auszeit, gut lesbar: zwei grosse Haende werden vor der Brust ein T.
    setzen(w) blendet von der jetzigen Haltung."""
    c = F.HAUT["hell"]
    o = []
    for i, d in enumerate(((0.15, 0.13, 0.34), (0.44, 0.15, 0.12))):
        h = F.leer("tehand", (0, 0, 0), g.wurzel)
        F.klotz("tehand", (0, 0, 0), d, c, bevel=0.06, seg=3, eltern=h)
        o.append(h)
    ziel = (B.Vector((0, -0.95, 1.86)), B.Vector((0, -0.95, 2.29)))
    griff = (B.Vector((-0.06, -0.80, 1.66)), B.Vector((0.36, -0.84, 2.27)))

    def greifen(i, w):                                # Ellbogen ausrechnen
        s_, p, a, b = g.schultern[i].location, griff[i], 0.52, 0.75
        v = p - s_
        d = min(v.length, a + b - 0.01)
        e = v.normalized()
        q = (a * a - b * b + d * d) / (2 * d)
        pol = B.Vector(((-1, 1)[i], 0.0, -0.5))
        pol = (pol - e * pol.dot(e)).normalized()
        el = e * q + pol * math.sqrt(max(0.0, a * a - q * q))
        sx = (-1, 1)[i]
        u = v - el
        B.arm(g, i, (el.x * sx, el.y, el.z), (u.x * sx, u.y, u.z), w)

    def setzen(w):
        for i, h in enumerate(o):
            greifen(i, w)
            p = hand(g, i)
            von = g.wurzel.matrix_world.inverted() @ p
            k = w ** 3
            _zeigen(h, w > 0.45)
            h.location = von.lerp(ziel[i], k)
            h.rotation_euler = (0, (0.9, -0.9)[i] * (1 - k), 0)
            h.scale = (0.45 + 0.55 * k,) * 3
    return setzen


def _platzt():
    """Die bekannte Wand, Gus hat den Staubsauger vorneweg."""
    sz = GG.gusgegen("platzt", "lava")
    g = F.ALLE["gus"]
    a = g.ellenbogen[1]
    c = (0.90, 0.24, 0.30, 1)
    F.klotz("saugrohr", (0, 0, -1.55), (0.07, 0.07, 0.85), (0.82, 0.84, 0.90, 1), bevel=0.03, eltern=a)
    F.klotz("saugduese", (0, 0, -2.45), (0.46, 0.18, 0.12), (0.20, 0.20, 0.26, 1), bevel=0.05, eltern=a)
    F.klotz("sauger", (0, 0.80, 1.95), (0.50, 0.34, 0.62), c, bevel=0.14, seg=4, eltern=g.wurzel)
    for sx in (-1, 1):
        F.kugel("saugerrad", (sx * 0.52, 0.80, 1.45), 0.22, (0.20, 0.20, 0.26, 1), 3, g.wurzel).scale.x = 0.5
    F.klotz("saugerknopf", (0, 1.13, 2.2), (0.16, 0.04, 0.16), (1, 0.86, 0.30, 1), bevel=0.03, eltern=g.wurzel)
    for i in range(8):                                # Schlauch ueber die Schulter
        q = i / 7
        F.kugel("saugschlauch", (0.30 + 0.45 * math.sin(PI * q), 0.75 - 0.75 * q, 2.45 + 0.35 * math.sin(PI * q)), 0.12, (0.34, 0.34, 0.42, 1), 2, g.wurzel)
    return sz


def _giesst():
    """Gus kippt Wasser auf die Lava, der schmeckt es."""
    wohnzimmer(fernseher=False)
    glut = X.gluehboden(10.0, -6.5, 8.6, seed=7, licht=60, hoch=0.14)
    F.klotz("hocker", (-1.35, 3.4, 0.62), (0.62, 0.55, 0.62), (0.40, 0.66, 0.88, 1), bevel=0.06)
    g = _gus(-1.35, 3.4, 0.9, 1.24)
    e = lavafigur(umhang=False, pos=(1.0, 3.1, -2.1), drehung=-0.35, ausdruck="froh")
    h = F.leer("eimer")
    formen.prisma("eimer", formen.scheibe(0.42, 20), -0.35, 0.35, (0.72, 0.76, 0.84, 1), h, 0.04)
    formen.prisma("eimerwasser", formen.scheibe(0.36, 20), 0.34, 0.37, (0.36, 0.70, 0.98, 1), h, 0.0)
    tr = [F.kugel("wasser", (0, 0, 0), 0.15 + 0.03 * (i % 3), (0.34, 0.70, 1.0, 1), 2) for i in range(26)]
    dampf = _rauch(8, (1, 1, 1, 1), 0.16)
    zu = F.klotz("zunge", (0.16, -0.78, -0.42), (0.15, 0.05, 0.14), (0.98, 0.44, 0.56, 1), bevel=0.05, eltern=e.kopf)
    KI, MM = 0.35, 1.35

    def posieren(t):
        glut(t, 1)
        ruhe([g, e], t)
        k = B.weich(t, KI, KI + 0.2)
        aus = B.weich(t, MM - 0.15, MM)
        beide(g, (0.12, -0.9, 0.25), (-0.2, -0.9, 0.35))
        bpy.context.view_layer.update()
        p = (hand(g, 0) + hand(g, 1)) / 2
        h.location = p + B.Vector((0.15, -0.1, 0.1))
        h.rotation_euler = (0, 2.0 * k, 0)
        von = h.location + B.Vector((0.45, 0, 0))
        nach = B.Vector((1.0, 2.9, 1.95))
        for i, o in enumerate(tr):
            q = (t * 2.0 + i / 26) % 1
            _zeigen(o, k > 0.9 and aus < 0.5)
            o.location = von.lerp(nach, q) + B.Vector((0.10 * math.sin(i * 2.4), 0.10 * math.cos(i * 1.7), 0.5 * math.sin(PI * q)))
        dampf(t, (1.0, 2.9, 1.9), 0.7 < t < 2.0, 1.8, 0.7)
        # schmatzt genuesslich, Gus kann es nicht fassen
        s = B.weich(t, MM, MM + 0.1)
        e.wurzel.location.z += 0.10 * B.welle(t, 2.4) * s + 0.25 * s
        e.wurzel.rotation_euler.y += 0.10 * B.welle(t, 1.2) * s
        for a in e.augen:
            a.scale.z *= 1 - 0.75 * s
        _zeigen(zu, s > 0.5)
        zu.location.x = 0.20 * B.welle(t, 1.6)
        beide(e, (0.8, -0.3, 0.3), (0.2, -0.4, 1.0), s)
        B.glotzen(g, s)
        B.bruellen(g, t, max(1 - s, 0.4) if k else 0)
        blick(g, 1.0, 2.9, 0.5)
        g.kopf.rotation_euler.x += 0.2
    return Szene(*kam(0, -4.7, 3.5, 1.49, 35), posieren, 2.6, dict(kippt=KI, mmm=MM))


def _tief():
    """Gus bis zum Helm in der Lava, daneben das Lavagesicht."""
    wohnzimmer(fernseher=False)
    glut = X.gluehboden(10.0, -6.5, 8.6, seed=7, licht=60, hoch=0.14)
    g = _gus(-0.95, 2.6, 0.25)
    e = lavafigur(umhang=False, pos=(0.95, 3.1, -2.0), drehung=-0.3, ausdruck="froh")
    bpy.context.view_layer.update()
    tief = 0.14 + 0.40 - g.kopf.matrix_world.translation.z
    zu = F.klotz("zunge", (0.16, -0.78, -0.42), (0.15, 0.05, 0.14), (0.98, 0.44, 0.56, 1), bevel=0.05, eltern=e.kopf)
    bl = [F.kugel("lavablase", (0, 0, 0), 0.16, GLUT[1 + i % 2], 2, glut=0.9) for i in range(9)]
    qu = _rauch(8, (1, 1, 1, 1), 0.13)
    MM = 1.2

    def posieren(t):
        glut(t, 1)
        ruhe([g, e], t)
        g.wurzel.location.z = tief + 0.05 * B.welle(t, 0.9)
        beide(g, (0.2, 0, -1.0))
        s = B.weich(t, MM, MM + 0.1)
        # erst schielt er zu ihr hinueber, dann stiert er in die Kamera
        blick(g, 1.05, 2.0, 0.4 * (1 - s))
        B.glotzen(g, s)
        k = B.welle(t, 1.6) * s
        e.wurzel.location.z += 0.06 * B.welle(t, 1.0) + 0.05 * abs(B.welle(t, 2.4)) * s
        e.wurzel.rotation_euler.z = -0.3 + 0.30 * k              # noe, noe
        e.wurzel.rotation_euler.y += 0.07 * B.welle(t, 0.8) * s
        blick(e, -0.95, 2.6, 0.6 * (1 - s))
        for a in e.augen:
            a.scale.z *= 1 - 0.55 * s
        B.reden(e, t, 0.8 * s, 2.4)
        _zeigen(zu, t > MM and B.welle(t - MM, 1.2) > 0.1)
        zu.location.x = 0.18 * B.welle(t, 1.2)
        for i, o in enumerate(bl):
            q = (t * 0.9 + i / 9) % 1
            a = i * 2.4
            o.location = (-0.95 + 1.15 * math.cos(a), 2.5 + 0.9 * math.sin(a) - 0.3, 0.10 + 0.22 * q)
            o.scale = (1.3 * q if q < 0.85 else 0.01,) * 3
        qu(t, (-0.95, 2.7, 1.25), True, 1.3, 0.8)
    return Szene(*kam(0, -4.3, 2.0, 1.47, 35), posieren, 2.6, dict(mmm=MM))


def _surft():
    """Erst auf dem Kuehlschrank, der schmilzt, dann auf dem Ofen."""
    glut = lava._szenerie(5)
    kb = F.leer("kuehlbrett")
    c = (0.62, 0.86, 0.92, 1)
    F.klotz("kuehlschrank", (0, 0, 0), (1.75, 0.72, 0.34), c, bevel=0.12, seg=4, eltern=kb)
    F.klotz("kuehlfuge", (0.55, -0.73, 0), (0.025, 0.01, 0.33), (0.36, 0.56, 0.64, 1), bevel=0, eltern=kb)
    for x in (0.85, -0.2):
        F.klotz("kuehlgriff", (x, -0.3, 0.38), (0.28, 0.05, 0.05), (0.95, 0.96, 1, 1), bevel=0.02, eltern=kb)
    of = F.leer("ofenbrett")
    F.klotz("ofen", (0, 0, 0), (1.15, 0.80, 0.62), (0.94, 0.94, 0.98, 1), bevel=0.10, seg=4, eltern=of)
    F.klotz("ofenfenster", (0, -0.81, -0.14), (0.78, 0.03, 0.34), (0.16, 0.10, 0.12, 1), bevel=0.04, eltern=of)
    fl = [F.kugel("ofenflamme", (-0.55 + 0.22 * i, -0.84, -0.26), 0.13, GLUT[1 + i % 2], 2, of, glut=1.4) for i in range(6)]
    for sx in (-1, 1):                               # der Ofen hat Spass
        F.klotz("ofenauge", (sx * 0.36, -0.84, 0.36), (0.19, 0.03, 0.17), (1, 1, 1, 1), bevel=0.02, eltern=of)
        F.klotz("ofenpupille", (sx * 0.36, -0.88, 0.38), (0.08, 0.02, 0.09), (0.06, 0.05, 0.08, 1), bevel=0.01, eltern=of)
    g = _gus()
    sp = [F.kugel("lavaspritzer", (0, 0, 0), 0.13 + 0.04 * (i % 3), GLUT[i % 3], 2, glut=1.0) for i in range(22)]
    qu = _rauch(8)
    SM, OF = 1.1, 1.6

    def posieren(t):
        glut(t, 1)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        x = -1.5 + 0.75 * t
        wog = 0.20 * B.welle(t, 1.1)
        s, j = B.weich(t, SM, SM + 0.6), B.weich(t, SM + 0.25, OF)
        kb.location = (x - 0.3 * s, 3.0, 0.42 + wog - 0.95 * s)
        kb.rotation_euler = (0, 0.16 * B.welle(t, 1.1, 1.2) - 0.45 * s, 0.1)
        kb.scale = (1 - 0.35 * s, 1 + 0.2 * s, max(0.05, 1 - 0.8 * s))
        xo = B.misch(4.6, 0.55, B.weich(t, SM - 0.2, OF)) + 0.35 * max(0, t - OF)
        hopp = 0.45 * abs(B.welle(t, 0.9)) * (t > OF)
        of.location = (xo, 3.0, 0.60 + wog * 0.7 + hopp)
        of.rotation_euler = (0, 0.14 * B.welle(t, 1.1, 1.2), -0.15)
        z1, z2 = 0.76 + wog - 0.5 * s, 1.22 + wog * 0.7 + hopp
        g.wurzel.location = (B.misch(x, xo, j), 3.0, B.misch(z1, z2, j) + 1.5 * math.sin(PI * j))
        g.wurzel.rotation_euler = (0, 0.13 * B.welle(t, 1.1, 0.6) + 0.1, 0.55)
        g.hueften[0].rotation_euler.y += 0.34
        g.hueften[1].rotation_euler.y -= 0.34
        B.arm(g, 0, (0.95, -0.1, 0.25 + 0.3 * B.welle(t, 1.1)))
        B.arm(g, 1, (0.95, -0.1, 0.25 - 0.3 * B.welle(t, 1.1)))
        B.bruellen(g, t, 0.9)
        for i, o in enumerate(fl):
            o.scale = (0.8, 0.4, 1.3 + 0.5 * B.welle(t, 4, i * 1.3))
        bx = B.misch(x, xo, 1.0 if t > OF else 0.0)
        for i, o in enumerate(sp):
            q = (t * 1.7 + i / 22) % 1
            sx = -1 if i % 3 else 1
            o.location = (bx - sx * (-1.2) * 1.0 - 1.0 * (sx < 0) * q if sx > 0 else bx - 1.3 - 1.3 * q, 2.6 + 0.8 * ((i * 7) % 5) / 5, 0.2 + (1.6 + 0.5 * (i % 4)) * q - 2.4 * q * q)
        qu(t, (x - 0.3, 3, 0.3), s > 0.1, 1.6, 0.8)
    return Szene(*kam(0, -5.6, 3.5, 1.50, 35), posieren, 2.9, dict(schmilzt=SM, ofen=OF))


def _beisst():
    """Gus beisst dem Riesen in den Knoechel. Der Knoechel ist heiss."""
    D.tag(seed=71)
    D.hausreihe(seed=14)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    be = F.leer("riesenbein", (1.55, 4.4, 0))
    F.klotz("riesenfuss", (0, -0.5, 0.55), (1.35, 1.7, 0.55), GLUT[0], bevel=0.25, seg=4, eltern=be, glut=0.55)
    F.klotz("riesenbein", (0, 0, 5.0), (1.0, 0.95, 4.6), GLUT[1], bevel=0.25, seg=4, eltern=be, glut=0.50)
    for i, (x, z) in enumerate(((-0.4, 2.6), (0.45, 3.8), (-0.2, 5.0), (0.3, 1.7), (0.5, 6.2))):
        F.klotz("kruste", (x, -0.94, z), (0.34, 0.08, 0.2), KRUSTE, bevel=0.05, eltern=be, rot=(0, 0.3 * (-1) ** i, 0))
    for i in range(3):
        F.klotz("zehe", (-0.85 + 0.85 * i, -2.2, 0.35), (0.34, 0.30, 0.32), GLUT[2], bevel=0.12, eltern=be, glut=0.6)
    g = _gus(-0.75, 3.4, 1.35)
    rot = F.klotz("rotkopf", (0, 0, 0), (0.79, 0.690, 0.655), (0.98, 0.30, 0.16, 1), bevel=0.06, eltern=g.kopf, glut=0.15)
    qu, oh = _rauch(12), _rauch(10, (0.9, 0.9, 0.92, 1), 0.13)
    BI, HE = 0.35, 1.05

    def posieren(t):
        ruhe([g], t)
        b = B.weich(t, BI - 0.15, BI)
        h = B.weich(t, HE, HE + 0.12)
        an = b * (1 - h)
        g.wurzel.location.x += 0.10 * an - 0.55 * h
        g.wurzel.rotation_euler.x += 0.30 * an
        g.wurzel.rotation_euler.z = 1.35 - 1.1 * h
        g.kopf.rotation_euler.y += 0.10 * B.welle(t, 7) * an
        beide(g, (0.3, -1.0, 0.1), (0.0, -1.0, 0.1), an)
        beide(g, (0.9, -0.2, 0.5 + 0.3 * B.welle(t, 6)), (0.2, -0.2, 1.0), h)
        B.bruellen(g, t, max(1 - b, 0.25 * an, h))
        B.glotzen(g, h)
        B.huepfen(g, t, 3.2, 0.45, h)
        k = B.weich(t, BI + 0.15, HE)
        _zeigen(rot, k > 0.02)
        rot.scale.z, rot.location.z = max(0.01, k), -0.655 + 0.655 * k
        bpy.context.view_layer.update()
        p = g.kopf.matrix_world @ B.Vector((0, -0.9, -0.3))
        qu(t, p, h > 0.3, 1.7, 0.5)
        oh(t, g.kopf.matrix_world @ B.Vector((0, 0, 0.8)), 0.1 < b and h < 0.3, 1.2, 0.8)
        be.location.z = 0.35 * math.sin(PI * B.weich(t, BI, BI + 0.4))
        be.rotation_euler.y = 0.05 * B.welle(t, 5) * an
    return Szene(*kam(0.2, -5.4, 3.3, 1.52, 35), posieren, 2.4, dict(biss=BI, heiss=HE))


def _nah(aktion):
    """russ: schwarzes Gesicht, er denkt nach. hand: die Haende werden ein T."""
    D.tag(himmel=(1.0, 0.74, 0.52, 1), seed=72)
    D.hausreihe(seed=15)
    g = _gus(0, 3.0)
    _russ(g)
    tz = _te(g)
    qu = _rauch(7, (0.50, 0.48, 0.52, 1), 0.12)
    ID = 1.3

    def posieren(t):
        ruhe([g], t)
        if aktion == "russ":
            tz(0)
            z = max(an_aus(t, a, a + 0.07, 0.04) for a in (0.4, 0.75))
            for a in g.augen:
                a.scale.z *= 1 - 0.92 * z
            w = B.weich(t, ID, ID + 0.1)
            B.glotzen(g, 0.8 * w)
            g.kopf.rotation_euler.y += 0.16 * (1 - w)
            g.wurzel.location.z += 0.12 * math.sin(PI * B.weich(t, ID, ID + 0.25))
        else:
            w = B.weich(t, 0.2, 2.0)
            beide(g, (0.95, -0.25, 0.2), (0.6, -0.5, 0.6), 1)
            tz(w)
            B.glotzen(g, 0.5)
            g.kopf.rotation_euler.x += 0.14 * w
        bpy.context.view_layer.update()
        qu(t, g.kopf.matrix_world @ B.Vector((0.25, 0, 0.9)), True, 1.3, 0.5)
    return Szene(*(kam(0, -1.9, 3.6, 1.53, 35) if aktion == "russ" else kam(0, -2.7, 3.3, 1.51, 35)), posieren, 2.5, dict(idee=ID) if aktion == "russ" else None)


def _timeout():
    """T im Bild, der Riese friert mitten im Schlag ein."""
    D.tag(seed=73)
    D.hausreihe(y=13.0, seed=16)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    e = lavafigur(pos=(0.9, 11.0, 0), drehung=-0.05)
    e.wurzel.scale = [q * 2.3 for q in e.wurzel.scale]
    e.grundstellung()
    g = _gus(-0.55, 2.6, 0.0)
    _russ(g)
    tz = _te(g)
    ST = 0.6

    def posieren(t):
        u = min(t, ST)
        ruhe([g], t)
        ruhe([e], u)
        w = B.weich(t, ST - 0.15, ST)
        tz(w)
        B.bruellen(g, t, 1)
        B.arm(e, 0, (0.5, -0.5, 0.9), (0.2, -0.6, 1.0))
        B.arm(e, 1, (0.5, -0.6, 0.9 - 0.3 * u), (0.0, -0.9, 0.7))
        B.bruellen(e, u, 1)
        e.wurzel.rotation_euler.x += 0.10 + 0.14 * u
        e.hueften[1].rotation_euler.x -= 0.7
        if t > ST:
            B.glotzen(e, 1)
            zi = math.exp(-(t - ST) * 4) * math.sin((t - ST) * 50)
            e.wurzel.rotation_euler.y += 0.03 * zi
            # nur die Augen wandern noch
            e.kopf.rotation_euler.z += 0.0
    return Szene(*kam(0.1, -4.6, 2.9, 1.64, 29), posieren, 2.4, dict(stopp=ST))


def _chips():
    """Auszeit: die Lava sitzt auf dem Sofa und isst Chips, Gus haelt das T."""
    wohnzimmer(fernseher=False)
    e = lavafigur(pos=(0.35, 4.6, 0), drehung=-0.05, ausdruck="froh")
    g = _gus(-2.0, 3.2, 0.75)
    _russ(g)
    tz = _te(g)
    tu = F.leer("chipstuete")
    F.klotz("tuete", (0, 0, 0), (0.44, 0.20, 0.52), (0.30, 0.74, 0.44, 1), bevel=0.10, eltern=tu)
    F.klotz("tuetenrand", (0, 0, 0.52), (0.46, 0.14, 0.05), (1, 0.88, 0.34, 1), bevel=0.02, eltern=tu)
    o = F.kugel("tuetenchip", (0, -0.20, 0.02), 0.25, (1.0, 0.80, 0.32, 1), 3, tu)
    o.scale.y = 0.2
    chip = F.kugel("chip", (0, 0, 0), 0.20, (1.0, 0.80, 0.32, 1), 2)
    kr = [F.kugel("kruemel", (0, 0, 0), 0.05, (1.0, 0.78, 0.30, 1), 1) for _ in range(12)]

    def posieren(t):
        ruhe([e, g], t)
        tz(1)
        blick(g, 0.35, 4.6, 0.5)
        B.sitzen(e, 1.05)
        B.arm(e, 0, (0.15, -0.75, -0.35), (-0.5, -0.7, 0.05))
        k = 0.5 - 0.5 * math.cos(t * math.tau * 1.1)
        B.arm(e, 1, (0.35, -0.8, -0.35 + 0.55 * k), (-0.55, -0.5 + 0.1 * k, 0.1 + 0.8 * k))
        bpy.context.view_layer.update()
        p = hand(e, 0)
        tu.location = p + B.Vector((0.15, -0.22, 0.0))
        tu.rotation_euler = (0.1, 0.1, 0)
        chip.location = hand(e, 1) + B.Vector((-0.05, -0.1, 0.2))
        chip.scale = (1, 0.3, 1)
        kau = (t * 1.1) % 1 < 0.5
        _zeigen(chip, kau)
        B.reden(e, t, 0.9 * (not kau))
        for a in e.augen:
            a.scale.z *= 0.65
        m = e.kopf.matrix_world @ B.Vector((0, -0.85, -0.4))
        for i, q_ in enumerate(kr):
            q = (t * 1.1 + 0.4 + i * 0.03) % 1
            _zeigen(q_, q < 0.5)
            q_.location = m + B.Vector((0.9 * math.sin(i * 2.4) * q, -0.1, -2.4 * q * q + 0.3 * q))
    return Szene(*kam(-0.35, -4.4, 3.5, 1.50, 35), posieren, 2.6)


def _strasse(aktion):
    """schuhe: alle laufen wieder, Mama reisst die Hausschuhe hoch.
    steht: Gus allein mit dem T. nase: eine Fliege landet.
    glueht: es faengt unter seinen Fuessen wieder an."""
    D.tag(seed=74)
    D.hausreihe(seed=21)
    if aktion == "schuhe":
        m = P("mom", 0, 2.9, 0, "froh")
        sl = [X.hausschuh() for _ in (0, 1)]
        fs = [P(n, 0, y, 0, "froh") for n, y in (("nachbar", 5.0), ("nachbarin", 6.2), ("nachbar2", 7.2))]

        def posieren(t):
            ruhe([m] + fs, t)
            jubeln(m, t, 1.0, 1.9)
            beide(m, (0.55, -0.35, 0.95), (0.05, -0.2, 1.0))
            bpy.context.view_layer.update()
            for i, s in enumerate(sl):
                s.location = hand(m, i) + B.Vector((0, -0.05, 0.22))
                s.rotation_euler = (1.1, 0, 0.3 * B.welle(t, 1.9, i))
            for i, f in enumerate(fs):
                r = (1, -1, 1)[i]
                f.wurzel.location.x = r * (-3.2 + i * 0.7 + 1.9 * t)
                f.wurzel.rotation_euler.z = r * PI / 2
                B.gehen(f, t, 1.8, 0.8, 1.0)
                f.wurzel.location.z += 0.2 * abs(B.welle(t, 1.8))
        return Szene(*kam(0, -5.2, 3.8, 1.49, 35), posieren, 2.5)
    g = _gus(0, 3.0)
    _russ(g)
    tz = _te(g)
    if aktion == "nase":
        fl = F.leer("fliege")
        F.kugel("fliegenbauch", (0, 0, 0), 0.10, (0.36, 0.86, 0.30, 1), 3, fl).scale = (1, 1.3, 0.9)
        for sx in (-1, 1):
            F.kugel("fliegenauge", (sx * 0.06, -0.12, 0.05), 0.055, (0.92, 0.22, 0.24, 1), 2, fl)
        fg = [F.klotz("fluegel", (sx * 0.14, 0.05, 0.08), (0.12, 0.07, 0.01), (0.90, 0.96, 1.0, 1), bevel=0.01, eltern=fl) for sx in (-1, 1)]
        fl.scale = (1.9,) * 3
        LA = 0.7

        def posieren(t):
            ruhe([g], t)
            tz(1)
            a = B.weich(t, 0.0, LA)
            z = B.weich(t, LA, LA + 0.1)
            zu = B.welle(t, 7) * z * (B.welle(t, 0.8) > -0.3)
            g.kopf.rotation_euler.y += 0.07 * zu
            g.wurzel.location.x += 0.02 * zu
            B.glotzen(g, 0.9 * z)
            B.bruellen(g, t, 0.9 * B.weich(t, LA + 0.35, LA + 0.45))
            bpy.context.view_layer.update()
            p = g.kopf.matrix_world @ B.Vector((0, -0.86, 0.02))
            fl.location = p + B.Vector((1.3 * (1 - a) * math.cos(t * 9), -0.2 * (1 - a), 1.1 * (1 - a) * math.sin(t * 7) + 0.5 * (1 - a)))
            fl.rotation_euler = (0.9 * z, 0, 0.3 * B.welle(t, 2))
            for i, f in enumerate(fg):
                f.rotation_euler.y = (-1, 1)[i] * (0.4 + 0.7 * abs(B.welle(t, 11)) * (1 - 0.7 * z))
        return Szene(*kam(0, -1.5, 3.55, 1.53, 35), posieren, 2.5, dict(landet=LA))
    if aktion == "steht":
        fs = [P("papa", 0, 5.6, 0, "froh"), P("schwester", 0, 6.8, 0, "froh")]

        def posieren(t):
            ruhe([g] + fs, t)
            tz(1)
            B.kopf_drehen(g, 0.7 * B.welle(t, 0.35))
            B.glotzen(g, 0.3)
            for i, f in enumerate(fs):
                r = (1, -1)[i]
                f.wurzel.location.x = r * (-3.0 + 2.2 * t)
                f.wurzel.rotation_euler.z = r * PI / 2
                B.gehen(f, t, 1.8, 0.8, 1.0)
                B.arm(f, (1, 0)[i], (0.6, 0, 0.8), (0.3 * B.welle(t, 2), 0, 1.0))
        return Szene(*kam(0, -5.4, 3.3, 1.51, 35), posieren, 2.6)
    glut = X.gluehboden(9.0, -6.5, 9.0, seed=9, licht=60, kachel=1.1)
    fleck = [formen.prisma("glutfleck", formen.scheibe(r, 20), 0.0, 0.02 + 0.015 * i, GLUT[i], None, 0.0) for i, r in enumerate((1.0, 0.78, 0.5))]
    for o in fleck:
        o.location = (0, 2.9, 0.02)
    bl = [F.kugel("glutblase", (0, 0, 0), 0.18, GLUT[2], 3, glut=1.0) for _ in range(8)]
    AN, GA = 0.5, 1.6

    def posieren(t):
        a, w = B.weich(t, AN, GA + 0.2), B.weich(t, GA, GA + 0.5)
        glut(t, w)
        ruhe([g], t)
        tz(1 - 0.0 * w)
        g.kopf.rotation_euler.x += 0.35 * B.weich(t, AN + 0.3, AN + 0.45) * (1 - w)
        B.glotzen(g, B.weich(t, AN + 0.3, AN + 0.4))
        B.bruellen(g, t, w)
        for o in fleck:
            _zeigen(o, a > 0.01)
            o.scale = (0.15 + 3.0 * a, 0.15 + 2.2 * a, 1)
        for i, o in enumerate(bl):
            q = (t * 0.9 + i / 8) % 1
            _zeigen(o, a > 0.15 and q < 0.9)
            o.location = (2.6 * a * math.sin(i * 2.4), 2.3 + 1.2 * a * math.cos(i * 2.4), 0.05 + 0.1 * q)
            o.scale = (0.2 + q,) * 3
    return Szene(*kam(0, -5.2, 3.3, 1.44, 34), posieren, 2.9, dict(glueht=AN, ganz=GA))


def lava11(aktion="platzt"):
    """platzt   die Wand, Staubsauger voran, Gegner Lava (gus)
    giesst   ab "kippt" Wasser auf die Lava, ab "mmm" schmatzt sie
    tief     Gus bis zum Helm in der Lava, ab "mmm" schmatzt sie (gus)
    surft    auf dem Kuehlschrank, ab "schmilzt" weg, bei "ofen" auf dem Ofen
    beisst   bei "biss" in den Knoechel, bei "heiss" Qualm (gus)
    russ     Gus nah, schwarz, blinzelt, bei "idee" geht ihm was auf (gus)
    hand     die Haende werden langsam ein T (gus)
    timeout  bei "stopp" friert der Riese ein (gus)
    chips    die Lava sitzt auf dem Sofa und isst Chips, Gus haelt das T
    schuhe   alle laufen wieder, Mama mit den Hausschuhen (mom)
    steht    Gus allein mit dem T, hinten laufen sie
    nase     nah, bei "landet" sitzt die Fliege (gus)
    glueht   ab "glueht" unter seinen Fuessen, ab "ganz" ueberall (gus)"""
    return dict(platzt=_platzt, giesst=_giesst, tief=_tief, surft=_surft, beisst=_beisst, russ=lambda: _nah("russ"), hand=lambda: _nah("hand"), timeout=_timeout,
                chips=_chips).get(aktion, lambda: _strasse(aktion))()
