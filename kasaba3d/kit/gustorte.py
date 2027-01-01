"""Folge 10, neue Fassung: Gus gegen die Geburtstagstorte."""
import random
from regie import *
import formen, party, zimmer, klasse, kueche as KU, geburtstag as GB, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

ROSA, CREME, TEIG = (0.98, 0.52, 0.68, 1), (1.0, 0.95, 0.84, 1), (0.86, 0.58, 0.32, 1)
BART = (0.86, 0.86, 0.88, 1)


def _rund(name, r, z0, z1, c, eltern, y=0.0, bevel=0.06):
    return formen.prisma(name, [(x, y + q) for x, q in formen.scheibe(r, 24)], z0, z1, c, eltern, bevel)


def _kerzenkranz(eltern, z, r=0.5, n=6, s=1.0, y=0.15):
    """Kerzen mit Flammen, gibt setzen(t, an) zurueck."""
    fl = []
    for i in range(n):
        a = i * math.tau / n + 0.3
        p = (r * math.cos(a), y + r * math.sin(a))
        F.klotz("kerze", (*p, z + 0.22 * s), (0.07 * s, 0.07 * s, 0.24 * s), party.BUNT[i % 5], bevel=0.02, eltern=eltern)
        fl.append(F.kugel("flamme", (*p, z + 0.62 * s), 0.12 * s, (1.0, 0.72, 0.18, 1), 2, eltern, glut=3.0))

    def setzen(t, an=1.0):
        for i, o in enumerate(fl):
            o.hide_render = o.hide_viewport = an < 0.05
            o.scale = (an, an, an * (1.5 + 0.3 * B.welle(t, 5, i * 1.7)))
    return setzen


def tortenfigur(**k):
    def bau(w, kopf):
        t = [_rund("tortenboden", 1.05, 0.75, 1.75, CREME, w, 0.15), _rund("tortenstock", 0.84, 1.75, 3.95, ROSA, w, 0.15),
             _rund("tortenguss", 0.90, 3.72, 4.02, CREME, w, 0.15)]
        for i in range(12):
            a = i * math.tau / 12
            t.append(F.kugel("gusstropfen", (0.84 * math.cos(a), 0.15 + 0.84 * math.sin(a), 3.70 - 0.14 * (i % 3)), 0.17, CREME, 3, w))
            t.append(F.kugel("sahnetupf", (1.0 * math.cos(a), 0.15 + 1.0 * math.sin(a), 1.80), 0.17, ROSA if i % 2 else (1, 1, 1, 1), 3, w))
        return t
    f = zimmer.moebelfigur("torte", bau, CREME, **{"ausdruck": "wut", **k})
    for e in f.ellenbogen:                      # Faeuste aus Sahne
        for i, (x, y, z, r) in enumerate(((0, 0, -0.85, 0.36), (0.14, -0.12, -1.06, 0.22), (-0.14, -0.10, -1.04, 0.22), (0, 0.08, -0.62, 0.26))):
            f.teile.append(F.kugel("sahnefaust", (x, y, z), r, (1, 1, 1, 1), 3, e))
    f.flammen = _kerzenkranz(f.wurzel, 4.0, 0.48)
    f.flammen(0, 1)
    return f


S.STREITER["torte"] = dict(wer=tortenfigur, farben=(CREME, ROSA), ding=lambda: party.tortenstueck(s=1.6), fetzen=((0.09, 0.09, 0.07), (1, 1, 1, 1)))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    return g, GG._helm(g) if helm else None


def _bart(g, n=14):
    """Bart aus Kloetzen am Kinn. setzen(l) macht ihn l lang (1 = Boden), ab
    1 waechst an der Spitze noch einer."""
    t = []
    for i in range(n):
        b = 0.48 - 0.018 * i
        t.append(F.klotz("bart", (0, -0.62 - 0.02 * (i % 2), -0.58 - 0.22 * i), (b, 0.15, 0.15), BART if i % 2 else (0.94, 0.94, 0.96, 1), bevel=0.07, seg=3, eltern=g.kopf))
    for sx in (-1, 1):
        t.insert(0, F.klotz("bart", (sx * 0.58, -0.45, -0.40), (0.14, 0.28, 0.24), BART, bevel=0.06, eltern=g.kopf))
    zwei = F.leer("bartbart", (0, -0.62, -0.58 - 0.22 * (n - 1)), g.kopf)
    for i in range(7):
        F.klotz("bart", (0, -0.30 - 0.24 * i, 0.02), (0.30 - 0.02 * i, 0.14, 0.12), BART if i % 2 else (0.94, 0.94, 0.96, 1), bevel=0.06, seg=3, eltern=zwei)
    # Der Bart hat eigene Augen, er wundert sich selbst
    for sx in (-1, 1):
        F.kugel("bartauge", (sx * 0.13, -0.20, 0.16), 0.11, (1, 1, 1, 1), 2, zwei)
        F.kugel("bartpupille", (sx * 0.13, -0.29, 0.17), 0.05, (0.05, 0.05, 0.07, 1), 2, zwei)
    orte = [o.location.copy() for o in t]

    def setzen(t_, l):
        for i, (o, p) in enumerate(zip(t, orte)):
            k = max(0.0, min(1.0, l * n - max(0, i - 2)))
            o.hide_render = o.hide_viewport = k < 0.05
            o.scale = (1, 1, 1)
            o.location = p + B.Vector((0.06 * B.welle(t_, 0.9, i * 0.5) * i / n, 0, 0.2 * (1 - k)))
        k = max(0.0, min(1.0, (l - 1.0) * 2))
        _zeigen(zwei, k > 0.03)
        zwei.scale = (k, k, k)
    return setzen


def _stadt(seed):
    D.tag(seed=seed)
    D.hausreihe(seed=seed % 25)


def _platzt():
    """Gus bricht aus einer Torte, die keiner bestellt hat."""
    d, to, _ = GB._tisch(opa=False, kerzen=False)
    _zeigen(to, False)
    X0, Y0, Z0 = 0.15, 3.1, KU.OBEN
    h = F.leer("riesentorte", (X0, Y0, Z0))
    _rund("tortenplatte", 1.35, 0.0, 0.05, (0.96, 0.96, 0.98, 1), h)
    _rund("tortenboden", 1.15, 0.05, 0.62, CREME, h)
    _rund("tortenstock", 0.95, 0.62, 1.30, ROSA, h)
    for i in range(12):
        a = i * math.tau / 12
        F.kugel("sahnetupf", (1.05 * math.cos(a), 1.05 * math.sin(a), 0.66), 0.14, (1, 1, 1, 1), 2, h)
    de = F.leer("tortendeckel", (X0, Y0, Z0 + 1.30))
    _rund("tortenguss", 0.98, 0.0, 0.16, CREME, de)
    for i in range(5):
        F.klotz("kerze", (0.5 * math.cos(i * 1.257), 0.5 * math.sin(i * 1.257), 0.33), (0.05, 0.05, 0.18), party.BUNT[i], bevel=0.01, eltern=de)
    g, _ = _gus(X0, Y0, 0, 0)
    stu = [F.klotz("tortenbrocken", (0, 0, 0), (0.10 + 0.03 * (i % 4), 0.10, 0.08 + 0.02 * (i % 3)), (ROSA, CREME, TEIG, (1, 1, 1, 1))[i % 4], bevel=0.04) for i in range(34)]
    PL = 0.6

    def posieren(t):
        GB._sitzt(d, t)
        r = t - PL
        w = B.weich(t, PL, PL + 0.15)
        for n in ("papa", "schwester", "mom"):
            B.glotzen(d[n], w)
            B.bruellen(d[n], t, 0.7 * w)
            beide(d[n], (0.7, -0.4, 0.5), (0.2, -0.2, 1.0), w)
        h.rotation_euler.y = 0.05 * B.welle(t, 6) * (r < 0) * (t > 0.2)
        ruhe([g], t)
        g.wurzel.location.z = Z0 - 2.6 + 1.75 * w + 0.2 * math.exp(-max(0, r) * 5) * math.sin(max(0, r) * 16)
        _zeigen(g.wurzel, r > 0)
        for q in g.hueften:
            _zeigen(q, False)
        beide(g, (0.75, -0.1, 0.9), (0.2, -0.1, 1.0), w)
        B.bruellen(g, t, w)
        k = max(0.0, r)
        de.location = (X0 + 1.2 * k, Y0 + 0.4 * k, Z0 + 1.30 + 6.5 * k - 5 * k * k)
        de.rotation_euler = (2 * k, 5 * k, 0)
        for i, o in enumerate(stu):
            a = i * 2.4
            o.hide_render = o.hide_viewport = not 0 < r < 1.0
            o.location = (X0 + math.cos(a) * (0.5 + (1.8 + i % 3) * k), Y0 + math.sin(a) * (0.5 + 1.8 * k), Z0 + 1.2 + (3 + i % 4) * k - 7 * k * k)
            o.rotation_euler = (k * 8, k * 6 + i, 0)
    return Szene(*kam(0.1, -4.9, 4.4, 1.47, 35), posieren, 2.4, dict(platzt=PL))


def _sahne():
    _stadt(61)
    g, _ = _gus(0, 3.0)
    for i, (x, z, r) in enumerate(((-0.32, -0.20, 0.17), (-0.12, -0.17, 0.15), (0.12, -0.18, 0.16), (0.33, -0.21, 0.17), (-0.50, 0.30, 0.12), (0.56, -0.48, 0.13), (0.0, -0.62, 0.14))):
        F.kugel("schnauzersahne", (x, -0.80 if abs(z) < 0.3 else -0.72, z), r, (1, 1, 1, 1), 3, g.kopf).scale = (1.25, 0.8, 0.9)
    F.kugel("helmkirsche", (0.0, 0, 1.06), 0.17, (0.88, 0.14, 0.20, 1), 3, g.kopf)
    F.kugel("helmsahne", (0.0, 0, 0.92), 0.26, (1, 1, 1, 1), 3, g.kopf).scale.z = 0.6

    def posieren(t):
        ruhe([g], t)
        B.arm(g, 1, (0.05, -1.0, 0.15 + 0.2 * B.welle(t, 2.6)))
        B.faust(g, t, 0, 0.8)
        B.bruellen(g, t, 1)
        B.huepfen(g, t, 2.3, 0.12)
    return Szene(*kam(0, -2.6, 3.7, 1.53, 35), posieren, 2.2)


def _schlag():
    """Gus boxt die Torte, die Torte boxt zurueck."""
    _stadt(62)
    e = tortenfigur(pos=(1.25, 3.6, 0), drehung=-0.75)
    g, _ = _gus(-1.35, 3.2, 1.0)
    de = F.leer("delle", (-0.55, -0.68, 1.55), e.wurzel)
    F.kugel("delle", (0, 0, 0), 0.30, (0.72, 0.34, 0.48, 1), 3, de).scale.y = 0.2
    sp = [F.kugel("sahnespritzer", (0, 0, 0), 0.10, (1, 1, 1, 1), 2) for _ in range(16)]
    P1, P2 = 0.55, 1.35

    def posieren(t):
        ruhe([e, g], t)
        e.flammen(t, 1)
        a = an_aus(t, P1 - 0.12, P1 + 0.10, 0.1)
        b = an_aus(t, P2 - 0.10, P2 + 0.25, 0.1)
        g.wurzel.location.x += 0.55 * a
        B.faust(g, t, 1, 1 - a)
        B.arm(g, 1, (0.05, -1.0, 0.05), w=a)
        B.faust(g, t + 0.2, 0, 1)
        B.bruellen(g, t, 1)
        _zeigen(de, t > P1)
        e.wurzel.scale.x *= 1 - 0.12 * math.exp(-max(0, t - P1) * 6) * (t > P1)
        e.wurzel.rotation_euler.y += 0.10 * math.exp(-max(0, t - P1) * 5) * math.sin(max(0, t - P1) * 18)
        B.glotzen(e, 0.7 * an_aus(t, P1, P1 + 0.35, 0.05))
        # Holt aus, dann fliegt Gus
        B.arm(e, 0, (0.9, 0.5, 0.3), (0.3, 0.5, 0.8), an_aus(t, P1 + 0.35, P2 - 0.1, 0.12))
        B.arm(e, 0, (-0.1, -1.0, 0.1), w=b)
        e.wurzel.location.x -= 0.5 * b
        r = max(0.0, t - P2)
        if r > 0:
            k = min(1.0, r / 0.6)
            g.wurzel.location += B.Vector((-2.6 * k, 0.8 * k, 1.8 * math.sin(PI * k)))
            GG._trudeln(g, -math.tau * k)
            B.glotzen(g, 1)
            if k >= 1:
                B.umfallen(g, 1)
        for i, o in enumerate(sp):
            an = i * 2.4
            o.hide_render = o.hide_viewport = not 0 < r < 0.7
            o.location = (-0.9 + math.cos(an) * (1.2 + 0.5 * (i * 7 % 5)) * r, 2.9, 2.8 + math.sin(an) * (1.0 + 0.5 * (i * 3 % 5)) * r + 1.0 * r - 3 * r * r)
    return Szene(*kam(-0.1, -6.2, 3.9, 1.50, 35), posieren, 2.6, dict(gus=P1, torte=P2))


def _kerzen():
    """Er pustet sie aus, sie gehen wieder an, er wird immer roeter."""
    _stadt(63)
    e = tortenfigur(pos=(1.2, 3.8, 0), drehung=-0.45, ausdruck="grins")
    g, _ = _gus(-1.25, 3.0, 1.15, 0.0)
    F.klotz("kiste", (-1.25, 3.0, 0.45), (0.7, 0.6, 0.45), R.HOLZ, bevel=0.04)
    rot = F.klotz("rotkopf", (0, 0, 0), (0.79, 0.690, 0.655), (0.96, 0.26, 0.18, 1), bevel=0.06, eltern=g.kopf)
    wind = [F.klotz("puste", (0, 0, 0), (0.28, 0.02, 0.025), (1, 1, 1, 1), bevel=0, glut=0.4) for _ in range(9)]
    rauch = [F.kugel("rauch", (0, 0, 0), 0.14, (0.80, 0.80, 0.84, 1), 2) for _ in range(8)]
    Z = ((0.5, 0.95), (1.25, 1.65), (1.95, 2.35))

    def posieren(t):
        ruhe([e, g], t)
        g.wurzel.location.z += 0.9
        aus = max(an_aus(t, a, b, 0.06) for a, b in Z)
        pust = max(an_aus(t, a - 0.15, a + 0.15, 0.06) for a, b in Z)
        e.flammen(t, 1 - aus)
        g.wurzel.rotation_euler.x += 0.28 * pust - 0.12 * (1 - pust)
        beide(g, (0.6, 0.3, -0.6), (-0.3, -0.4, -0.7))
        B.bruellen(g, 0, 0.35 + 0.4 * pust)
        B.glotzen(g, 0.3 + 0.7 * B.weich(t, 1.0, 2.4))
        e.wurzel.location.z += 0.10 * abs(B.welle(t, 3)) * (1 - aus)
        k = sum(0.33 * B.weich(t, b, b + 0.2) for a, b in Z)     # steigt wie im Thermometer
        _zeigen(rot, k > 0.02)
        rot.scale.z, rot.location.z = max(0.01, k), -0.655 + 0.655 * k
        for i, o in enumerate(wind):
            k = (t * 3 + i / 9) % 1
            o.hide_render = o.hide_viewport = pust < 0.3
            o.location = (-0.3 + 1.6 * k, 2.7 + 0.5 * k, 4.2 + 0.35 * k + 0.12 * ((i * 3) % 5 - 2))
        for i, o in enumerate(rauch):
            k = (t * 1.2 + i / 8) % 1
            o.hide_render = o.hide_viewport = aus < 0.5
            o.location = (1.2 + 0.5 * math.sin(i * 2.4), 3.7, 4.6 + 1.2 * k)
            o.scale = (1 - 0.6 * k,) * 3
    return Szene(*kam(0, -5.6, 4.1, 1.50, 35), posieren, 2.7, dict(aus1=Z[0][0], an1=Z[0][1], aus2=Z[1][0], an2=Z[1][1], aus3=Z[2][0], an3=Z[2][1]))


def _zahlen(n=16):
    """Jahreszahlen zum Herumfliegen."""
    z = ("39", "40", "52", "63", "71", "88", "29", "47")
    return [formen.text(z[i % 8], (0, 0, -50), 0.9, party.BUNT[i % 5]) for i in range(n)]


def _riese(rueck=False):
    """Elf Stockwerke neben der Kirche, rueck: er schrumpft wieder."""
    _stadt(64)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    GG._kirche(-3.6, 16.5)
    N = 7
    st = []
    for i in range(N):
        h = F.leer("stockwerk", (1.0, 17.0, 0))
        r = 4.1 - 0.16 * i
        _rund("stockwerk", r, 0, 1.0, (CREME, ROSA)[i % 2], h)
        for j in range(18):
            a = j * math.tau / 18
            F.kugel("stocktupf", (r * math.cos(a), r * math.sin(a), 1.0), 0.33, (ROSA, (1, 1, 1, 1))[i % 2], 2, h)
        st.append(h)
    e = tortenfigur(pos=(1.0, 17.0, 0), drehung=-0.08, ausdruck="wut")
    e.wurzel.scale = [q * 2.9 for q in e.wurzel.scale]
    e.grundstellung()
    g, _ = _gus(-0.9, 3.2, PI - 1.2 if not rueck else 0.0)
    za = _zahlen()
    W0, DT = 0.25, 0.13

    def posieren(t):
        ruhe([e, g], t)
        e.flammen(t, 1)
        hoch = 0.0
        for i, h in enumerate(st):
            w = B.weich(t, W0 + DT * i, W0 + DT * i + 0.12)
            if rueck:
                w = 1 - B.weich(t, 0.5 + 0.22 * (N - 1 - i), 0.5 + 0.22 * (N - 1 - i) + 0.12)
            h.location.z = hoch - 0.3
            h.scale = (1, 1, max(0.01, w))
            _zeigen(h, w > 0.02)
            hoch += 1.0 * w
        e.wurzel.location.z = hoch - 2.1
        for q in e.hueften:
            _zeigen(q, False)
        if rueck:
            B.glotzen(e, 0.9)
            beide(e, (0.9, -0.3, 0.3 + 0.3 * B.welle(t, 4)), (0.5, -0.3, 1.0))
            # Gus singt, die Zahlen fliegen aus ihm heraus
            beide(g, (0.8, -0.3, 0.5), (0.5, -0.2, 0.9))
            B.bruellen(g, 0, 0.5 + 0.4 * abs(B.welle(t, 1.3)))
            g.wurzel.rotation_euler.y += 0.10 * B.welle(t, 0.7)
        else:
            beide(e, (0.9, -0.3, 0.4 + 0.3 * B.welle(t, 2)), (0.3, -0.4, 1.0))
            B.bruellen(e, t, 0.9)
            g.kopf.rotation_euler.x -= 0.38
            B.faust(g, t, 1, 1)
            B.bruellen(g, t, 1)
            B.huepfen(g, t, 2.4, 0.3)
        for i, o in enumerate(za):
            k = (t * 0.75 + i / len(za)) % 1
            an = i * 2.4
            if rueck:
                o.location = (-0.9 + math.cos(an) * 4.2 * k, 2.6 + 0.5 * k, 2.9 + (0.6 + abs(math.sin(an))) * 6 * k)
                o.scale = (0.35 + 0.5 * k,) * 3
            else:
                q = B.Vector((1.0 + 1.5 * math.cos(an), 13.0, hoch + 8)).lerp(B.Vector((-0.9 + 0.6 * math.cos(an), 3.0, 3.4)), k)
                o.location = q
                o.scale = (1.5 - 1.1 * k,) * 3
            o.rotation_euler = (PI / 2, 0.5 * B.welle(t, 1, i), 0)
    return Szene(*kam(0.1, -7.6, 2.3, 1.76, 27), posieren, 3.0, dict(schrumpft=0.5) if rueck else dict(waechst=W0))


def _bartszene():
    _stadt(65)
    g, _ = _gus(0, 3.2)
    b = _bart(g, 12)
    WA, ZW = 0.3, 1.5

    def posieren(t):
        ruhe([g], t)
        b(t, B.weich(t, WA, WA + 0.9) + 0.6 * B.weich(t, ZW, ZW + 0.3))
        w = B.weich(t, WA + 0.2, WA + 0.4)
        beide(g, (0.9, -0.3, 0.1), (0.4, -0.7, 0.7), w)
        g.kopf.rotation_euler.x += 0.10 * w
        B.glotzen(g, 0.7 * w)
        B.bruellen(g, t, w)
    return Szene(*kam(0, -4.8, 3.3, 1.49, 35), posieren, 2.6, dict(waechst=WA, zweiter=ZW))


def _alt(aktion="alt"):
    """Alter Gus mit Stock. auge: er schlaeft, ein Auge geht langsam auf."""
    _stadt(66)
    g, _ = _gus(0, 3.1, 0)
    b = _bart(g, 12)
    st = F.leer("stock", (0, 0, 0))
    F.klotz("stockstab", (0, 0, -1.0), (0.06, 0.06, 1.05), R.HOLZ, bevel=0.02, eltern=st)
    F.klotz("stockgriff", (0.10, 0, 0.06), (0.18, 0.07, 0.07), R.HOLZ, bevel=0.03, eltern=st)
    AU = 0.9

    def posieren(t):
        ruhe([g], t)
        b(t, 1.0)
        g.wurzel.rotation_euler.x += 0.22
        g.wurzel.location.x += 0.015 * B.welle(t, 9)
        B.arm(g, 1, (0.35, -0.75, -0.35), (0.0, -0.8, -0.1 if aktion == "auge" else 0.05))
        bpy.context.view_layer.update()
        st.location = hand(g, 1)
        st.location.z = 2.05 if aktion == "auge" else 2.05 + 0.5 * abs(B.welle(t, 1.6))
        st.location.y -= 0.1
        if aktion == "auge":
            g.kopf.rotation_euler.x += 0.05
            a = B.weich(t, AU, AU + 0.7)
            g.augen[0].scale.z *= 0.12
            g.augen[1].scale.z *= 0.12 + 0.95 * a
        else:
            B.arm(g, 0, (0.6, -0.5, 0.3), (0.2 * B.welle(t, 2), -0.5, 1.0))
            B.bruellen(g, t, 0.9)
            for a in g.augen:
                a.scale.z *= 0.7
    return Szene(*(kam(0, -1.5, 3.4, 1.53, 36) if aktion == "auge" else kam(0, -4.0, 3.3, 1.49, 35)), posieren, 2.6, dict(auge=AU) if aktion == "auge" else None)


def _feiert(aktion="tanz"):
    """tanz: Mama tanzt, alle essen Torte. schrumpft: Gus singt weiter."""
    KU.raum()
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("tisch", "tischbein", "laeufer"):
            bpy.data.objects.remove(o)
    party.girlande()
    for i, p in enumerate(((-3.0, 6.4, 5.4), (3.1, 6.4, 5.6), (2.45, 6.9, 6.1))):
        party.ballon(p, party.BUNT[i])
    sch = aktion == "schrumpft"
    fs = [P("papa", -2.1, 4.9, 0.35, "froh"), P("schwester", 2.1, 4.6, -0.4, "froh"), P("opa", -0.9 if not sch else -2.9, 6.6, 0.1, "froh")]
    for i, f in enumerate(fs):
        party.huetchen(f, party.BUNT[i])
    m = P("mom", 0 if not sch else 1.0, 3.0 if not sch else 6.5, 0, "froh")
    te_ = []
    for f in fs:
        t_ = party.tortenstueck(s=0.8)
        te_.append((f, t_))
    g, he = _gus(0.0 if sch else 1.1, 3.2 if sch else 6.6)
    za = _zahlen(10) if sch else []
    SCH = (0.6, 1.1, 1.6, 2.1)
    bp = [o.scale.copy() for o in [g.wurzel]]

    def posieren(t):
        ruhe(fs + [m, g], t)
        for i, (f, q) in enumerate(te_):
            k = 0.5 + 0.5 * B.welle(t, 1.2, i * 1.4)
            B.arm(f, 1, (0.35, -0.75, -0.15 + 0.1 * k), (-0.35 * k, -0.7, 0.35 + 0.5 * k))
            q.location = hand(f, 1) + B.Vector((0, -0.12, 0.15))
            q.rotation_euler.z = 0.4
            B.reden(f, t, 0.8 * (1 - k))
        if sch:
            s = 1 - sum(0.145 * B.weich(t, a, a + 0.10) for a in SCH)
            g.wurzel.scale = [c * s for c in bp[0]]
            beide(g, (0.8, -0.3, 0.5), (0.5, -0.2, 0.9))
            B.bruellen(g, 0, 0.5 + 0.4 * abs(B.welle(t, 1.3)))
            g.wurzel.rotation_euler.y += 0.10 * B.welle(t, 0.7)
            for f in fs + [m]:
                blick(f, 0, 3.2, 0.9 * B.weich(t, 1.1, 1.25))
                B.glotzen(f, 0.8 * B.weich(t, 1.6, 1.7))
            for i, o in enumerate(za):
                k = (t * 0.8 + i / 10) % 1
                an = i * 2.4
                o.location = (math.cos(an) * 2.6 * k, 2.8, 2.8 * s + (0.8 + abs(math.sin(an))) * 3 * k)
                o.scale = (0.15 + 0.35 * k,) * 3
        else:
            B.tanzen(m, t)
            jubeln(g, t, 1.0, 1.9)
    return Szene(*kam(0, -5.6, 3.7 if not sch else 3.4, 1.49, 35), posieren, 2.9, dict(schrumpft=SCH[0]) if sch else None)


def _klein(aktion="klein"):
    """Winziger Gus mit Schnauzer am Pult."""
    GB._zimmer10()
    F.klotz("pultplatte", (0, 2.9, 1.55), (1.15, 0.55, 0.07), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("pultbein", (sx * 1.0, 2.9, 0.75), (0.06, 0.06, 0.75), (0.40, 0.44, 0.52, 1), bevel=0.01)
    F.klotz("schulstuhl", (0, 3.9, 0.55), (0.45, 0.42, 0.55), (0.86, 0.44, 0.34, 1), bevel=0.04)
    g, he = _gus(0, 3.85, 0, 0)
    g.wurzel.scale = [q * 0.62 for q in g.wurzel.scale]
    g.wurzel.location.z = 0.62
    g.grundstellung()
    ki = [klasse.kind(i, pos=(x, y, 0), drehung=d) for i, x, y, d in ((1, -2.5, 4.6, 0.3), (4, 2.5, 4.6, -0.3), (6, -1.9, 6.9, 0.1), (2, 1.9, 6.9, -0.1))]
    sa = F.leer("saftpackung", (0.55, 2.75, 1.62))
    F.klotz("saft", (0, 0, 0.28), (0.20, 0.15, 0.28), (0.98, 0.56, 0.16, 1), bevel=0.02, eltern=sa)
    F.kugel("saftapfel", (0, -0.15, 0.28), 0.11, (0.90, 0.20, 0.20, 1), 2, sa).scale.y = 0.3
    F.klotz("strohhalm", (0.06, 0, 0.68), (0.022, 0.022, 0.18), (1, 1, 1, 1), bevel=0, eltern=sa, rot=(0, 0.2, 0))
    _zeigen(sa, aktion == "schluerft")
    HA, WI = 0.5, 0.5

    def posieren(t):
        ruhe(ki + [g], t)
        for f in ki:
            blick(f, 0, 3.85, 0.9)
            B.glotzen(f, 0.5)
        if aktion == "haut":
            k = sum(an_aus(t, HA + 0.4 * i, HA + 0.4 * i + 0.1, 0.08) for i in range(4))
            beide(g, (0.3, -0.7, 0.6 - 0.8 * k), (0.0, -0.7, 0.9 - 1.1 * k))
            B.bruellen(g, t, 1)
            g.wurzel.location.z += 0.08 * (1 - k)
        elif aktion == "schluerft":
            beide(g, (0.15, -0.85, -0.05), (-0.45, -0.6, 0.35))
            sa.location = (0, 2.72, 1.72)
            sa.rotation_euler = (-0.25, 0, 0)
            g.kopf.rotation_euler.x += 0.06
            for a in g.augen:
                a.scale.z *= 0.75 + 0.1 * B.welle(t, 2)
            sa.scale = (1 - 0.12 * abs(B.welle(t, 1.4)), 1, 1)
        else:
            beide(g, (0.35, -0.75, -0.25), (-0.75, -0.55, 0.1))
            w = B.weich(t, WI - 0.1, WI + 0.05)
            B.kopf_drehen(g, 0.3 * B.welle(t, 0.4) * (1 - w))
            s = B.welle(t - WI, 1.7)
            for i in (0, 1):                                  # wiegt ab, mal links, mal rechts
                q = s * (1, -1)[i]
                B.arm(g, i, (0.45, -0.75, -0.25 + 0.32 * q), (0.25, -0.9, 0.35 + 0.42 * q), w)
            g.wurzel.rotation_euler.y += 0.07 * s * w
            g.kopf.rotation_euler.y += 0.10 * s * w
            B.glotzen(g, 0.6 * w)
    return Szene(*(kam(0, -0.9, 3.1, 1.50, 36) if aktion == "schluerft" else kam(0, -3.4, 3.4, 1.49, 35)), posieren, 2.6, dict(haut=HA) if aktion == "haut" else dict(wiegt=WI) if aktion == "klein" else None)


def torte10(aktion="platzt"):
    """platzt    bei "platzt" bricht Gus aus einer Torte (gus)
    sahne     Gus nah, Sahne im Schnauzer (gus)
    schlag    bei "gus" boxt er die Torte, bei "torte" sie ihn (gus)
    kerzen    er pustet bei aus1, aus2, aus3, sie gehen bei an1 bis an3
              wieder an (gus)
    riese     ab "waechst" Stockwerk fuer Stockwerk, sie wirft mit Zahlen
    bart      ab "waechst" waechst ihm ein Bart, bei "zweiter" dem Bart (gus)
    alt       alter Gus mit Stock schimpft (gus)
    auge      er schlaeft fast, ab "auge" geht eins langsam auf
    rueck     er singt, Zahlen fliegen heraus, ab "schrumpft" schrumpft sie
    tanz      Mama tanzt, alle essen
    schrumpft Gus singt weiter und schrumpft ab "schrumpft" (gus)
    klein     winziger Gus am Pult, ab "wiegt" wiegt er beide Haende ab (gus)
    haut      er haut ab "haut" auf den Tisch (gus)
    schluerft er schluerft Saft, nah (gus)"""
    return dict(platzt=_platzt, sahne=_sahne, schlag=_schlag, kerzen=_kerzen, riese=_riese, bart=_bartszene, alt=_alt, auge=lambda: _alt("auge"),
                rueck=lambda: _riese(True), tanz=_feiert, schrumpft=lambda: _feiert("schrumpft"), klein=_klein, haut=lambda: _klein("haut"),
                schluerft=lambda: _klein("schluerft"))[aktion]()
