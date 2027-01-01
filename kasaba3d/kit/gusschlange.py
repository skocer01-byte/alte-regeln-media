"""Folge 6, neue Fassung: Gus gegen die Warteschlange, mit Oma unterm Arm."""
import random
from regie import *
import formen, party, klasse, kueche as KU, gusgegen as GG

LEUTE = ("papa", "nachbarin", "haendler", "tante", "nachbar2", "mom", "opa", "nachbar", "nachbarin2", "nachbar3")


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    h = GG._helm(g) if helm else None
    return g, h


def _oma(x=0.0, y=3.0, d=0.0, a="froh"):
    return leute.handtasche(P("oma", x, y, d, a))


def _stadt(seed, y=10.0):
    D.tag(seed=seed)
    D.hausreihe(y=y, seed=seed % 25)


def _bus(x, y):
    s = S._schild((0.98, 0.76, 0.16, 1), S._buszeichen)
    s.location, s.scale = (x, y, 0), (1.9, 1.9, 1.9)


def _brett(o, x, y, z, t=0.0):
    """Oma waagrecht wie ein Brett, Mitte bei x, y, z, Gesicht zu uns."""
    o.wurzel.rotation_euler = (0, PI / 2 + 0.05 * B.welle(t, 3), 0)
    o.wurzel.location = (x - 2.0, y, z)
    beide(o, (0.05, -0.1, -1.0), (0, -0.1, -1.0))


def _tragen(g, t):
    beide(g, (0.35, -0.05, 1.0), (0.05, 0, 1.0))


# ------------------------------------------------------------ auf der Strasse
def _reihe(y=4.4, n=7, ab=1.15, x0=None):
    x0 = -(n - 1) / 2 * ab if x0 is None else x0
    return [P(LEUTE[i % 10], x0 + i * ab, y, 0, "platt") for i in range(n)]


def _traegt():
    _stadt(82)
    _bus(3.0, 5.4)
    fs = _reihe(4.8, 6, 1.1, -3.3)
    g, _ = _gus(0, 2.6)
    o = _oma(a="schreck")
    AN = 1.6

    def posieren(t):
        ruhe(fs + [g, o], t)
        a = min(1.0, t / AN)
        x = B.misch(-5.0, 1.9, a)
        g.wurzel.location.x = x
        g.wurzel.rotation_euler.z = 1.1 * (1 - B.weich(t, AN, AN + 0.15))
        if a < 1:
            B.gehen(g, t, 3.2, 1.2, 1.0, arme=(False, False))
        _tragen(g, t)
        ab = B.weich(t, AN + 0.15, AN + 0.35)
        B.bruellen(g, t, 1 - 0.6 * ab)
        if ab < 1:
            _brett(o, x + 0.1, 2.6, 4.75 + 0.12 * abs(B.welle(t, 3.2)), t)
            o.wurzel.location.x = B.misch(o.wurzel.location.x, 1.0, ab)
            o.wurzel.location.z = B.misch(o.wurzel.location.z, 0.0, ab)
            o.wurzel.rotation_euler.y *= 1 - ab
        else:
            o.wurzel.location = (0.4, 1.9, 0)
            B.glotzen(o, 0.7)
        for i, f in enumerate(fs):
            f.wurzel.rotation_euler.z = 1.2
            blick(f, x, 2.6, B.weich(t, 0.25 + 0.16 * i, 0.4 + 0.16 * i))
            B.glotzen(f, 0.8 * B.weich(t, 0.3 + 0.16 * i, 0.45 + 0.16 * i))
    return Szene(*kam(-0.4, -6.6, 3.9, 1.52, 35), posieren, 2.8, dict(vorn=AN))


def _erste():
    _stadt(83)
    _bus(2.3, 4.6)
    fs = _reihe(6.0, 5, 1.2, -3.2)
    g, _ = _gus(-0.95, 3.0, 0.15)
    o = _oma(0.95, 2.9, -0.1)

    def posieren(t):
        ruhe(fs + [g, o], t)
        for f in fs:
            f.wurzel.rotation_euler.z = 1.2
        beide(g, (0.95, -0.2, 0.15), (0.8, -0.5, 0.25 + 0.2 * B.welle(t, 3)))
        B.bruellen(g, t, 1)
        jubeln(o, t, 1.0, 2.0)
    return Szene(*kam(0, -4.6, 3.8, 1.50, 36), posieren, 2.4)


def _dreht(lang=False):
    """Die ganze Schlange dreht sich um."""
    _stadt(84, 12.0)
    for x in (-5.0, 5.0):
        _bus(x, 5.0)
    fs = _reihe(4.6, 7, 1.22)
    g, _ = _gus(4.7, 2.9)
    o = _oma(a="schreck")
    zeiten = (0.9, 2.3) if lang else (0.8,)

    def posieren(t):
        ruhe(fs + [g, o], t)
        w = 1.0
        for z in zeiten:
            w *= 1 - 2 * B.weich(t, z, z + 0.14)
        for f in fs:
            f.wurzel.rotation_euler.z = 1.25 * w
            f.wurzel.location.z += 0.25 * sum(max(0.0, math.sin(PI * min(1, max(0, (t - z) / 0.2)))) for z in zeiten)
        if lang:
            # Rennt erst nach rechts, dann zurueck, dann wieder Umkehr
            p = (-2.9, 2.7, -2.9, 2.9)
            x = B.misch(p[0], p[1], min(1, t / 0.9)) if t < 1.15 else B.misch(p[1], p[2], min(1, (t - 1.15) / 1.15)) if t < 2.55 else B.misch(p[2], p[3], min(1, (t - 2.55) / 1.1))
            ri = 1 if t < 1.0 or t > 2.4 else -1
            rennt = t < 0.9 or 1.15 < t < 2.3 or t > 2.55
            g.wurzel.location.x = x
            g.wurzel.location.y = 2.4
            g.wurzel.rotation_euler.z = 1.1 * ri
            if rennt:
                B.gehen(g, t, 3.4, 1.2, 1.0, arme=(False, False))
            _tragen(g, t)
            _brett(o, x, 2.4, 4.75 + 0.12 * abs(B.welle(t, 3.4)), t)
            B.bruellen(g, t, 1)
            B.glotzen(g, 0.8 * (not rennt))
        else:
            # Gus und Oma stehen rechts vorn, ploetzlich sind sie hinten
            g.wurzel.location.x, o.wurzel.location.x = 2.0, 0.7
            g.wurzel.location.y = o.wurzel.location.y = 2.2
            n = B.weich(t, 0.95, 1.1)
            g.wurzel.rotation_euler.z = o.wurzel.rotation_euler.z = 0.2 - 0.9 * n
            B.glotzen(g, n)
            B.glotzen(o, n)
            beide(g, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45), 1 - n)
            beide(g, (0.9, -0.2, 0.3), (0.4, -0.3, 1.0), n)
            B.bruellen(g, t, n)
    return Szene(*kam(0, -7.4, 4.5, 1.48, 33), posieren, 3.6 if lang else 2.4, dict(dreht=zeiten[0], wieder=zeiten[1]) if lang else dict(dreht=zeiten[0]))


def _kreis():
    _stadt(85, 13.0)
    n = 14
    fs = [P(LEUTE[i % 10], 0, 0, 0, "platt") for i in range(n - 1)] + [_oma(a="platt")]
    g, _ = _gus(0, 4.0)

    def posieren(t):
        ruhe(fs + [g], t)
        for i, f in enumerate(fs):
            a = i * math.tau / n + 0.35 * t
            f.wurzel.location.x, f.wurzel.location.y = 2.75 * math.cos(a), 4.0 + 2.75 * math.sin(a)
            f.wurzel.rotation_euler.z = a + PI
            B.gehen(f, t, 1.6, 0.6)
        beide(g, (0.95, 0.1, -0.7), (-0.8, -0.35, -0.45))
        g.kopf.rotation_euler.x += 0.10 * B.welle(t, 1.5) - 0.35
        g.wurzel.rotation_euler.z = 0.3 * B.welle(t, 0.4)
    return Szene(*kam(0, -3.6, 11.6, 0.62, 32), posieren, 3.0)


def _setz(f, p, ri, s, aus):
    """Figur mit der Laengsachse entlang ri, Mitte bei p, Gesicht nach aus."""
    z = ri.normalized()
    y = -(aus - z * aus.dot(z)).normalized()
    x = y.cross(z)
    from mathutils import Matrix
    m = Matrix((x, y, z)).transposed()
    f.wurzel.rotation_euler = m.to_euler()
    f.wurzel.scale = (s, s, s)
    f.wurzel.location = p - z * 2.0 * s


def _menschen(kurve, n, s, kopf_s=None):
    fs = [P(LEUTE[(i * 3) % 10], 0, 0, 0, "wut") for i in range(n)]

    def stellen(t, aus=B.Vector((0, -1, 0.05))):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            u = (i + 0.5) / n
            p, q = kurve(u - 0.3 / n, t), kurve(u + 0.3 / n, t)
            _setz(f, (p + q) / 2, q - p, s if i < n - 1 or not kopf_s else kopf_s, aus if not callable(aus) else aus((p + q) / 2))
            beide(f, (0.25, -0.1, 1.0), (0, 0, 1.0))
            B.gehen(f, t + 0.1 * i, 2.2, 0.35, arme=(False, False))
    return fs, stellen


def _riese():
    _stadt(86, 12.0)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    P0 = [B.Vector(v) for v in ((4.6, 9.5, 0.6), (1.5, 9.0, 1.0), (-2.6, 8.0, 1.6), (-3.2, 7.4, 4.0), (-0.6, 7.2, 6.2), (2.0, 6.6, 8.0), (1.5, 5.4, 9.6), (-0.2, 3.9, 8.6))]

    def spline(u):
        u = max(0.0, min(0.9999, u)) * (len(P0) - 1)
        i = int(u)
        f = u - i
        a, b, c, d = (P0[max(0, min(len(P0) - 1, i + k))] for k in (-1, 0, 1, 2))
        return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)

    AUF = 0.9

    def kurve(u, t):
        w = B.weich(t, 0.2, AUF)
        p = spline(u)
        flach = B.Vector((4.6 - 8.0 * u, 9.5 - 3.5 * u, 0.6))
        q = flach.lerp(p, w)
        return q + B.Vector((0.35 * u * math.sin(3.2 * t + 7 * u), 0, 0.15 * u * math.sin(4 * t)))
    fs, stellen = _menschen(kurve, 13, 0.74)
    k = P("papa", 0, 0, 0, "wut")
    ohne_beine([k])
    GG._zeigen(fs[-1].wurzel, False)
    g, _ = _gus(-0.9, 2.6, PI - 0.5)

    def posieren(t):
        stellen(t)
        k.zuruecksetzen()
        e = kurve(0.97, t)
        zi = B.weich(t, AUF + 0.6, AUF + 0.8)
        k.wurzel.scale = (1.35,) * 3
        k.wurzel.rotation_euler = (0.55 + 0.15 * zi, 0.06 * B.welle(t, 2), -0.1)
        m = k.wurzel.rotation_euler.to_matrix() @ B.Vector((0, 0, 2.6 * 1.35))
        k.wurzel.location = e - m + B.Vector((0, -0.6 * zi, -0.3 * zi))
        beide(k, (0.9, -0.3, 0.9), (0.2, -0.6, 0.8))
        B.bruellen(k, t, 1)
        B.glotzen(k, 0.8)
        ruhe([g], t)
        g.kopf.rotation_euler.x -= 0.35
        B.faust(g, t, 1, 1.0)
        B.huepfen(g, t, 2.2, 0.3)
    return Szene(*kam(0, -8.2, 3.0, 1.72, 27), posieren, 3.2, dict(hoch=AUF, zischt=AUF + 0.6))


def _gepackt():
    _stadt(87)
    g, _ = _gus(0, 4.0, 0, 0.9)

    def kurve(u, t):
        a = u * 2.6 * math.tau + 0.5 * t - 1.0
        r = 1.45 + 0.05 * math.sin(5 * t)
        return B.Vector((r * math.cos(a), 4.0 + r * math.sin(a), 0.55 + 2.65 * u))
    fs, stellen = _menschen(kurve, 15, 0.42)
    o = _oma(2.3, 5.6, -0.4, "schreck")

    def posieren(t):
        stellen(t, lambda p: p - B.Vector((0, 4.0, p.z)))
        ruhe([g, o], t)
        g.wurzel.location.x += 0.06 * B.welle(t, 5)
        beide(g, (0.05, -0.1, -1), (0, -0.1, -1))
        B.kopf_drehen(g, 0.3 * B.welle(t, 0.9))
        g.kopf.rotation_euler.y += 0.08 * B.welle(t, 2.3)
        beide(o, (0.6, 0, 1.0), (-0.6, -0.1, 0.5))
        B.glotzen(o, 0.8)
    return Szene(*kam(0, -4.4, 4.4, 1.48, 36), posieren, 2.8)


def _wirft():
    """Gus fliegt durchs Schaufenster der Baeckerei."""
    D.tag(seed=88)
    ro = (0.94, 0.52, 0.46, 1)
    y = 7.0
    for x in (-3.9, 3.9):
        F.klotz("ladenwand", (x, y, 3.4), (1.7, 0.3, 3.4), ro, bevel=0.03)
    F.klotz("ladenwand", (0, y, 0.55), (2.3, 0.3, 0.55), ro, bevel=0.03)
    F.klotz("ladenwand", (0, y, 5.9), (2.3, 0.3, 0.9), ro, bevel=0.03)
    F.klotz("innen", (0, y + 3.0, 3.4), (5.5, 0.1, 3.4), (1.0, 0.80, 0.50, 1), bevel=0, glut=0.25)
    for z in (2.0, 3.2, 4.3):
        F.klotz("regalbrett", (0, y + 2.6, z), (2.4, 0.4, 0.06), R.HOLZ, bevel=0.02)
        for i in range(6):
            F.kugel("brot", (-1.9 + i * 0.75, y + 2.5, z + 0.25), 0.3, (0.86, 0.56, 0.26, 1), 3).scale = (0.34, 0.26, 0.22)
    for i in range(9):
        F.klotz("markise", (-4.8 + i * 1.2, y - 0.9, 5.3), (0.6, 0.85, 0.07), ((0.96, 0.96, 0.92, 1), (0.90, 0.26, 0.28, 1))[i % 2], bevel=0.02, rot=(0.35, 0, 0))
    formen.text("BAKERY", (0, y - 0.36, 6.15), 1.0, (1, 1, 1, 1))
    gl = F.klotz("scheibe", (0, y, 3.05), (2.2, 0.04, 1.95), (0.70, 0.92, 1.0, 1), bevel=0)
    rnd = random.Random(4)
    sch = [(F.klotz("scherbe", (0, 0, 0), (rnd.uniform(0.08, 0.3), 0.02, rnd.uniform(0.08, 0.3)), (0.74, 0.94, 1.0, 1), bevel=0), rnd.uniform(-2, 2), rnd.uniform(-1.8, 1.8), rnd.uniform(-3, 1.5), rnd.random()) for _ in range(44)]
    g, _ = _gus(0, 0)
    KL = 0.75

    def posieren(t):
        ruhe([g], t)
        a = t / KL
        r = t - KL
        g.wurzel.rotation_euler = (-9 * t, 0, 0.3)
        m = g.wurzel.rotation_euler.to_matrix() @ B.Vector((0, 0, 2.3))
        g.wurzel.location = B.Vector((-0.6 * (1 - a), -7 + 14.0 * a, 3.2 + 1.2 * math.sin(PI * min(1, a)))) - m
        beide(g, (0.9, -0.1, 0.7 + 0.3 * B.welle(t, 5)))
        B.bruellen(g, t, 1)
        GG._zeigen(g.wurzel, r < 0.25)
        gl.hide_render = gl.hide_viewport = r > 0
        for o, x, z, v, ph in sch:
            o.hide_render = o.hide_viewport = r < 0
            rr = max(0.0, r)
            h = max(0.03, 3.05 + z + 1.8 * rr * (0.3 + ph) - 6 * rr * rr)
            o.location = (x + 1.2 * x * min(rr, 0.8), y - min(rr, 0.8) * (2.5 + 3 * ph) , h)
            o.rotation_euler = (9 * min(rr, 0.8) * ph, 7 * min(rr, 0.8), ph * 6)
    return Szene(*kam(0, -6.6, 3.9, 1.52, 33), posieren, 2.2, dict(klirrt=KL))


# ------------------------------------------------------------ in der Baeckerei
def donut(s=1.0, loc=(0, 0, 0), eltern=None):
    """Donut aus Kloetzen, liegt flach, Radius 1."""
    h = F.leer("donut", loc, eltern)
    for i in range(18):
        a = i * math.tau / 18
        p = (0.68 * math.cos(a), 0.68 * math.sin(a))
        F.klotz("donutteig", (*p, 0.24), (0.30, 0.17, 0.24), (0.88, 0.60, 0.30, 1), bevel=0.11, seg=3, eltern=h, rot=(0, 0, a))
        F.klotz("donutguss", (*p, 0.40), (0.28 + 0.03 * (i % 3), 0.17, 0.13), (0.98, 0.46, 0.70, 1), bevel=0.08, seg=3, eltern=h, rot=(0, 0, a))
    rnd = random.Random(2)
    for i in range(34):
        a, r = rnd.uniform(0, math.tau), rnd.uniform(0.48, 0.90)
        F.klotz("streusel", (r * math.cos(a), r * math.sin(a), 0.545), (0.065, 0.02, 0.02), party.BUNT[i % 5], bevel=0, eltern=h, rot=(0, 0, rnd.uniform(0, 3)))
    h.scale = (s, s, s)
    return h


def _baeckerei(dunkel=False):
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (1.0, 0.78, 0.54, 1), seed=20)
    L.fliesenboden(13, 9, a=(0.96, 0.92, 0.82, 1), b=(0.86, 0.50, 0.40, 1), seed=20, kachel=1.2, vorn=-7.0)
    for z in (3.5, 4.8):
        F.klotz("regalbrett", (0, 8.4, z), (4.6, 0.45, 0.06), R.HOLZ, bevel=0.02)
        F.klotz("leerschild", (0, 7.93, z + 0.32), (0.62, 0.02, 0.20), (1, 1, 1, 1), bevel=0.02)
        formen.text("EMPTY", (0, 7.89, z + 0.32), 0.24, (0.86, 0.16, 0.18, 1))
    R.deckenlampe(x=-2.7, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.7, y=4.6, z=6.4, an=True)


def _sockel(y=4.2):
    F.klotz("sockel", (0, y, 0.85), (0.85, 0.6, 0.85), (0.98, 0.96, 0.92, 1), bevel=0.06)
    F.klotz("sockelplatte", (0, y, 1.75), (1.05, 0.78, 0.08), (0.98, 0.76, 0.22, 1), bevel=0.03)


def _donut():
    _baeckerei()
    _sockel()
    d = donut(1.05, (0, 4.2, 2.95))
    li = R.lichtquelle((0, 2.6, 6.6), 380, (1.0, 0.92, 0.66))
    fk = [F.kugel("funke", (0, 0, 0), 0.07, (1.0, 0.92, 0.50, 1), 2, glut=2.5) for _ in range(14)]

    def posieren(t):
        d.rotation_euler = (PI / 2 - 0.35, 0.0, 0.5 * math.sin(t * 1.2))
        d.location.z = 3.05 + 0.10 * B.welle(t, 0.5)
        li.data.energy = 380
        for i, o in enumerate(fk):
            a = i * 2.4 + 0.5 * t
            r = 1.5 + 0.5 * math.sin(i * 1.7)
            o.location = (r * math.cos(a), 3.9, 3.0 + r * 0.9 * math.sin(a))
            o.scale = (max(0.05, 0.5 + 0.5 * math.sin(t * 6 + i * 2)),) * 3
    return Szene(*kam(0, -3.6, 3.5, 1.50, 36), posieren, 3.0)


def _nah(wer):
    _baeckerei()
    f = _gus(0, 3.0)[0] if wer == "gus" else _oma(0, 3.0, 0, "traurig")

    def posieren(t):
        ruhe([f], t)
        s = -1 if wer == "gus" else 1
        # schaut erst zum Donut, dann langsam zum anderen
        B.kopf_drehen(f, s * (-0.35 + 0.75 * B.weich(t, 0.7, 1.2)), 0.05)
        for a in f.augen:
            a.scale.z *= 0.72
    return Szene(*kam(0, -1.3 if wer == "gus" else -1.5, 3.5, 1.56, 36), posieren, 2.4)


def _essen(aktion):
    _baeckerei()
    g, he = _gus(-0.2, 3.1, 0.1)
    o = _oma(2.1, 4.6, -0.4, "traurig")
    d = donut(0.62)
    AB, BISS = 0.6, 0.9
    kr = [F.kugel("kruemel", (0, 0, 0), 0.05, (0.88, 0.60, 0.30, 1), 1) for _ in range(10)]

    def posieren(t):
        ruhe([g, o], t)
        w = B.weich(t, AB, AB + 0.5) if aktion == "helmab" else 0
        ab = B.weich(t, BISS - 0.3, BISS) if aktion == "beisst" else 0
        r = t - BISS
        # Donut in der linken Hand
        B.arm(g, 1, (0.45, -0.80, -0.30), (0.10, -0.85, 0.35))
        B.arm(g, 1, (0.35, -0.85, -0.05), (-0.45, -0.55, 0.75), ab)
        mund = g.kopf.matrix_world @ B.Vector((0.10, -1.0, -0.62))
        d.location = (hand(g, 1) + B.Vector((0.0, -0.28, 0.25))).lerp(mund, ab)
        d.rotation_euler = (PI / 2 - 0.1, 0, 0.15)
        d.scale = (0.45 if aktion == "helmab" or r < 0 else 0.34,) * 3
        if aktion == "helmab":
            B.arm(g, 0, (0.60, -0.3, 0.9), (-0.3, -0.1, 1.0), an_aus(t, AB - 0.3, AB + 0.1, 0.2))
            B.arm(g, 0, (0.35, -0.75, -0.55), (-0.85, -0.45, 0.30), w)
            he.location = B.Vector((0, 0, 0.34)).lerp(B.Vector((-0.25, -0.72, -2.1)), w)
            he.rotation_euler = (0.9 * w, 0, 0)
            g.kopf.rotation_euler.x += 0.28 * B.weich(t, AB + 0.5, AB + 0.8)
            o.kopf.rotation_euler.x += 0.28 * B.weich(t, AB + 0.5, AB + 0.8)
        else:
            he.location = (0, 0, -99)
            GG._zeigen(he, False)
            B.bruellen(g, 0, an_aus(t, BISS - 0.3, BISS, 0.12))
            B.reden(g, t * 0.6, 0.8 * (r > 0.1))
            for a in g.augen:
                a.scale.z *= 1 - 0.75 * B.weich(r, 0.1, 0.3)
            beide(o, (0.45, -0.7, -0.1), (-0.55, -0.4, 0.8), B.weich(r, 0, 0.1))
            B.glotzen(o, 0.8 * B.weich(r, 0, 0.1))
        for i, q in enumerate(kr):
            a = max(0.0, r)
            q.hide_render = q.hide_viewport = aktion != "beisst" or not 0 < r < 0.7
            q.location = d.location + B.Vector((0.9 * a * math.cos(i * 2.4), -0.3, 0.3 + a * (1 + 0.2 * i) - 5 * a * a))
    return Szene(*kam(0.35, -3.9, 3.7, 1.50, 36), posieren, 2.8, dict(ab=AB) if aktion == "helmab" else dict(beisst=BISS))


# ------------------------------------------------------------ Schnecke, Ziel
def _schnecke():
    _stadt(89)
    h = F.leer("schnecke", (1.15, 2.9, 0), rot=(0, 0, -0.12))
    h.scale = (0.82, 0.82, 0.82)
    gl = (0.98, 0.84, 0.52, 1)
    F.klotz("schneckenfuss", (0.2, 0, 0.26), (1.5, 0.46, 0.26), gl, bevel=0.2, seg=4, eltern=h)
    F.klotz("schneckenhals", (-1.05, 0, 0.95), (0.38, 0.38, 0.85), gl, bevel=0.2, seg=4, eltern=h)
    haus = F.leer("schneckenhaus", (0.55, 0, 1.45), h)
    for i in range(4):
        r = 1.15 - 0.27 * i
        k = F.kugel("windung", (-0.06 * i, 0, -0.04 * i), r, ((0.92, 0.42, 0.30, 1), (1.0, 0.72, 0.36, 1))[i % 2], 4, haus)
        k.scale = (1, (0.50 + 0.09 * i) / r, 1)
    kopf = F.leer("schneckenkopf", (-1.05, 0, 1.75), h)
    for sx in (-1, 1):
        F.klotz("stiel", (sx * 0.24, -0.1, 0.35), (0.06, 0.06, 0.38), gl, bevel=0.03, eltern=kopf)
        F.klotz("sonnenbrille", (sx * 0.27, -0.24, 0.80), (0.25, 0.06, 0.19), (0.06, 0.06, 0.09, 1), bevel=0.05, eltern=kopf)
    F.klotz("sonnenbrille", (0, -0.24, 0.88), (0.12, 0.05, 0.04), (0.06, 0.06, 0.09, 1), bevel=0.01, eltern=kopf)
    F.klotz("schneckenmund", (0.05, -0.40, -0.18), (0.18, 0.02, 0.035), (0.40, 0.12, 0.14, 1), bevel=0.01, eltern=kopf, rot=(0, -0.2, 0))
    F.klotz("startnummer", (0.05, -0.41, -0.75), (0.28, 0.02, 0.24), (1, 1, 1, 1), bevel=0.02, eltern=kopf)
    formen.text("1", (0.05, -0.44, -0.75), 0.40, (0.86, 0.16, 0.18, 1), kopf)
    zt = F.leer("autogramm", (-1.5, -0.75, 1.15), h)
    F.klotz("zettel", (0, 0, 0), (0.42, 0.02, 0.50), (1, 1, 1, 1), bevel=0, eltern=zt)
    formen.text("SNAIL", (0, -0.04, 0), 0.24, (0.20, 0.34, 0.86, 1), zt, rot=(PI / 2, -0.25, 0))
    stift = F.klotz("stift", (0, 0, 0), (0.035, 0.035, 0.34), (0.20, 0.34, 0.86, 1), bevel=0.01, eltern=h)
    fans = [klasse.kind((1, 6, 4)[i], pos=((-2.6, -0.9, 2.5)[i], (6.0, 5.4, 5.6)[i], 0), drehung=(0.5, 0.3, -0.5)[i], ausdruck="froh") for i in range(3)]
    o = _oma(-1.95, 3.6, 0.35, "traurig")

    def posieren(t):
        ruhe(fans + [o], t)
        for i, f in enumerate(fans):
            jubeln(f, t + 0.2 * i, 1.0, 2.2)
        o.wurzel.rotation_euler.x += 0.28
        o.wurzel.scale.z *= 1 + 0.03 * B.welle(t, 2.2)
        beide(o, (0.25, -0.7, -0.75), (0.1, -0.1, -1.0))
        B.bruellen(o, 0, 0.4 + 0.3 * B.welle(t, 2.2))
        kopf.rotation_euler.y = 0.10 * B.welle(t, 0.8)
        stift.location = (-1.45 + 0.25 * B.welle(t, 2.6), -0.85, 1.25 + 0.12 * B.welle(t, 5.2))
        stift.rotation_euler = (0.5, 0.4, 0)
        zt.rotation_euler = (-0.1, 0.04 * B.welle(t, 2.6), 0)
    return Szene(*kam(0, -6.4, 3.4, 1.51, 35), posieren, 3.0)


def _ziel():
    _stadt(90, 11.0)
    for sx in (-1, 1):
        F.klotz("zielpfosten", (sx * 2.6, 3.4, 2.7), (0.14, 0.14, 2.7), (0.90, 0.26, 0.28, 1), bevel=0.03)
    for i in range(12):
        for j in range(2):
            F.klotz("zielbanner", (-2.3 + i * 0.42, 3.4, 5.2 + j * 0.42), (0.21, 0.05, 0.21), ((1, 1, 1, 1), (0.08, 0.08, 0.1, 1))[(i + j) % 2], bevel=0)
    zu = [P(n, x, y, d, "froh") for n, x, y, d in (("nachbar", -3.3, 4.6, 0.6), ("tante", -3.0, 6.4, 0.6), ("nachbar3", 3.3, 4.6, -0.6), ("opa", 3.0, 6.4, -0.6))]
    o = _oma(0, 12)
    band = [F.klotz("zielband", (sx * 1.25, 3.3, 2.2), (1.25, 0.02, 0.13), (0.96, 0.30, 0.34, 1), bevel=0) for sx in (-1, 1)]
    rnd = random.Random(7)
    kf = [(F.klotz("konfetti", (0, 0, 0), (0.07, 0.01, 0.05), party.BUNT[i % 5], bevel=0), rnd.uniform(-3, 3), rnd.uniform(1, 5), rnd.random()) for i in range(60)]
    Z = 1.0

    def posieren(t):
        ruhe(zu + [o], t)
        for i, f in enumerate(zu):
            jubeln(f, t + 0.17 * i, 1.0, 2.0)
        r = t - Z
        o.wurzel.location.y = 3.6 - 6.5 * r if r < 0 else 3.6 - 2.4 * min(1, r * 1.4)
        if r < 0.7:
            B.gehen(o, t, 3.6, 1.2, 1.0, arme=(False, False))
        beide(o, (0.55, -0.1, 1.0), (0.2, -0.05, 1.0), B.weich(t, Z - 0.4, Z - 0.2))
        B.bruellen(o, 0, 0.8)
        for sx, b in zip((-1, 1), band):
            k = max(0.0, r)
            b.rotation_euler = (0, sx * 0.9 * min(1, k * 2), -sx * 1.1 * min(1, k * 4))
            b.location = (sx * (1.25 + 0.5 * min(1, k * 3)), 3.3 - 1.2 * min(1, k * 3), 2.2 - 1.5 * min(1, k * k * 3))
        for q, x, y, ph in kf:
            k = ((t - Z) * 0.45 + ph * 0.5)
            q.hide_render = q.hide_viewport = r < 0
            q.location = (x + 0.2 * B.welle(t, 1, ph * 9), y, 8 - 8 * (k % 1))
            q.rotation_euler = (t * 5 + ph * 9, t * 4, 0)
    return Szene(*kam(0, -6.0, 3.7, 1.51, 34), posieren, 2.8, dict(band=Z))


# ------------------------------------------------------------ Schluss
def _netz(h, v, r=0.7, ecke=(1, -1)):
    """Spinnennetz-Viertel aus weissen Faeden."""
    w = (0.92, 0.94, 1.0, 1)
    sp = [(ecke[0] * r * math.cos(a), ecke[1] * r * math.sin(a)) for a in (0.0, 0.52, 1.05, 1.57)]
    n = F.leer("spinnennetz", v, h)
    def faden(p, q):
        dx, dz = q[0] - p[0], q[1] - p[1]
        F.klotz("faden", ((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2), (math.hypot(dx, dz) / 2, 0.008, 0.012), w, bevel=0, eltern=n, rot=(0, -math.atan2(dz, dx), 0))
    for p in sp:
        faden((0, 0), p)
    for k in (0.35, 0.65, 0.95):
        for a, b in zip(sp, sp[1:]):
            faden((a[0] * k, a[1] * k), (b[0] * k, b[1] * k))


def _wartet(frage=False):
    _stadt(91)
    _bus(3.1, 6.4)
    g, he = _gus(-1.3 if not frage else 0, 3.2 if not frage else 3.0, 0.0)
    fs = [P(LEUTE[i], 0.1 + i * 1.0, 4.0 + i * 0.5, 1.1, "platt") for i in range(4)]
    _netz(g.kopf, (0.78, -0.74, 0.30), 0.75, (1, -1))
    _netz(g.kopf, (-0.72, -0.80, -0.55), 0.55, (-1, -1))
    _netz(g.wurzel, (0.50, -0.38, 2.3), 0.62, (1, -1))
    _netz(g.wurzel, (-0.50, -0.38, 2.2), 0.66, (-1, -1))
    sp = F.leer("spinne", (0, 0, 0))
    F.kugel("spinne", (0, 0, 0), 0.15, (0.20, 0.16, 0.26, 1), 3, sp)
    for sx in (-1, 1):
        F.kugel("spinnenauge", (sx * 0.06, -0.13, 0.04), 0.045, (1, 1, 1, 1), 2, sp)
        for i in range(3):
            F.klotz("spinnenbein", (sx * 0.20, 0, 0.05 - 0.07 * i), (0.11, 0.012, 0.014), (0.20, 0.16, 0.26, 1), bevel=0, eltern=sp, rot=(0, sx * (0.5 - 0.5 * i), 0))
    fa = F.klotz("spinnenfaden", (0, 0, 0), (0.008, 0.008, 1.0), (1, 1, 1, 1), bevel=0)
    SCH = 0.5

    def posieren(t):
        ruhe(fs + [g], t)
        x = g.wurzel.location.x + 1.15
        y = g.wurzel.location.y - 0.9
        z = 2.9 + 0.35 * B.welle(t, 0.5)
        sp.location = (x, y, z)
        fa.location, fa.scale = (x, y, z + 3.0), (1, 1, 3.0)
        if frage:
            w = B.weich(t, SCH, SCH + 0.12)
            beide(g, (0.95, -0.2, 0.25), (0.6, -0.5, 0.7 + 0.3 * B.welle(t, 3)), w)
            B.bruellen(g, t, w)
            B.glotzen(g, 0.6 * w)
        else:
            g.wurzel.rotation_euler.z += 0.35
            g.kopf.rotation_euler.x += 0.18
            for a in g.augen:
                a.scale.z *= 0.45
            B.kopf_drehen(g, -0.3 + 0.1 * B.welle(t, 0.4))
    return Szene(*(kam(0, -3.6, 3.8, 1.50, 36) if frage else kam(0, -5.8, 3.8, 1.50, 35)), posieren, 3.0, dict(schreit=SCH) if frage else None)


def _hand():
    """Letztes Pizzastueck, von unten taucht Gus auf und greift."""
    KU.raum()
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("tisch", "tischbein", "laeufer"):
            bpy.data.objects.remove(o)
    F.klotz("esstisch", (0, 2.4, 1.9), (3.4, 1.15, 0.10), R.HOLZ_HELL, bevel=0.03)
    F.klotz("tischtuch", (0, 1.28, 1.55), (3.4, 0.03, 0.42), (0.92, 0.30, 0.32, 1), bevel=0)
    for z in range(2):
        R.teller(0, 2.3, 2.02)
    p = klasse.pizzastueck((0, 2.75, 2.12), s=0.95)
    g, _ = _gus(0.9, 4.1, -0.15)
    R.lichtquelle((0, 1.0, 5.2), 200, (1.0, 0.93, 0.74))
    AUF, HA = 0.5, 1.2

    def posieren(t):
        ruhe([g], t)
        w = B.weich(t, AUF, AUF + 0.5)
        g.wurzel.location.z = -3.2 + 2.35 * w + 0.85 * B.weich(t, HA - 0.3, HA)
        h = B.weich(t, HA, HA + 1.0)
        B.arm(g, 0, (0.45, -0.85, 0.25 - 0.20 * h), (0.25, -0.95, 0.35 - 0.50 * h), B.weich(t, HA - 0.3, HA))
        # Blick: Stueck, Kamera, Stueck
        B.kopf_drehen(g, 0.15 - 0.45 * (1 - an_aus(t, HA + 0.1, HA + 0.8)), -0.05 - 0.12 * (1 - an_aus(t, HA + 0.1, HA + 0.8)))
        p.location.y = 2.75
    return Szene(*kam(0, -3.0, 4.2, 1.36, 36), posieren, 3.0, dict(auf=AUF, greift=HA))


def _pizza_statt_torte(loc, eltern=None, da=range(8), s=1.0):
    """Gleiche Griffe wie party.torte, nur als Pizza."""
    h = F.leer("torte", loc, eltern)
    formen.prisma("tortenplatte", formen.scheibe(0.78), 0, 0.03, (0.96, 0.96, 0.98, 1), h, 0.01)
    st = []
    for i in da:
        a = (i + 0.5) * math.tau / 8
        t = F.leer("pizzahalter", (0.02 * math.sin(a), -0.02 * math.cos(a), 0.04), h, rot=(0, 0, a))
        klasse.pizzastueck((0, 0, 0), t, 0.72, 0.74)
        st.append(t)
    h.scale = (s, s, s)
    return h, st


def kueche6(aktion="oma"):
    """Wie kueche_party (letztes, oma, fragt, isst, kaut, leer), mit Pizza."""
    import feier
    alt = party.torte
    party.torte = _pizza_statt_torte
    try:
        sz = feier.kueche_party(aktion)
        if aktion == "leer":                  # eine einzelne Pupille blieb uebrig
            for o in bpy.data.objects:
                if o.name.split(".")[0] in ("pupille", "auge_w", "braue"):
                    o.hide_render = o.hide_viewport = True
        return sz
    finally:
        party.torte = alt


def schlange6(aktion="traegt"):
    """traegt    Gus rennt mit Oma wie ein Brett an allen vorbei, bei "vorn"
              stellt er sie ab (gus)
    erste     Gus und Oma nah ganz vorn, Oma jubelt (gus)
    dreht     bei "dreht" dreht sich die ganze Schlange um
    hinher    er rennt hin, sie dreht bei "dreht", er rennt zurueck, sie
              dreht bei "wieder"
    kreis     die Schlange als Kreis von oben, Gus stolz in der Mitte
    riese     Menschenschlange baeumt sich auf, oben bei "hoch", "zischt"
    gepackt   sie ist um Gus gewickelt, nur der Kopf schaut heraus (gus)
    wirft     Gus fliegt bei "klirrt" durchs Schaufenster der Baeckerei
    donut     der letzte Donut im Licht
    nahgus    Gus gross, dreht den Blick nach rechts (gus)
    nahoma    Oma gross, dreht den Blick nach links (grandma)
    helmab    bei "ab" nimmt Gus den Helm ab, beide senken den Kopf (gus)
    beisst    bei "beisst" ein Bissen (gus)
    schnecke  Schnecke mit Sonnenbrille gibt Autogramme, Oma keucht
    ziel      Oma durchs Zielband bei "band", Konfetti
    wartet    Gus ganz hinten voller Spinnweben (gus)
    frage     Gus nah mit Spinnweben, bruellt ab "schreit" (gus)
    hand      letztes Pizzastueck, Gus taucht bei "auf" hinterm Tisch auf,
              ab "greift" kommt seine Hand (gus)"""
    return dict(traegt=_traegt, erste=_erste, dreht=_dreht, hinher=lambda: _dreht(True), kreis=_kreis, riese=_riese, gepackt=_gepackt, wirft=_wirft,
                donut=_donut, nahgus=lambda: _nah("gus"), nahoma=lambda: _nah("oma"), helmab=lambda: _essen("helmab"), beisst=lambda: _essen("beisst"),
                schnecke=_schnecke, ziel=_ziel, wartet=_wartet, frage=lambda: _wartet(True), hand=_hand)[aktion]()
