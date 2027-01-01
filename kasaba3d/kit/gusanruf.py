"""Folge 12, neue Fassung: Gus gegen Gus."""
import random
from regie import *
import formen, zimmer, gegner, kueche as KU, anrufe, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

SCHAUM = (0.97, 0.99, 1.0, 1)


def handyfigur(**k):
    """Ein Handy mit Armen, auf dem ME steht."""
    def bau(w, kopf):
        t = [F.klotz("handyleib", (0, 0.05, 2.15), (1.02, 0.22, 1.72), (0.16, 0.17, 0.24, 1), bevel=0.14, seg=4, eltern=w),
             F.klotz("handyglas", (0, -0.18, 2.20), (0.90, 0.02, 1.52), (0.34, 0.66, 0.98, 1), bevel=0.04, eltern=w, glut=0.6)]
        t.append(formen.text("ME", (0, -0.22, 1.62), 0.72, (0.05, 0.08, 0.26, 1), w))
        for sx, c in ((-1, (0.92, 0.20, 0.20, 1)), (1, (0.24, 0.82, 0.38, 1))):
            o = F.kugel("handyknopf", (sx * 0.42, -0.20, 1.02), 0.22, c, 3, w)
            o.scale.y = 0.2
            t.append(o)
        gegner._vor(kopf, 0.50)
        return t
    return zimmer.moebelfigur("handy", bau, (0.16, 0.17, 0.24, 1), **{"ausdruck": "wut", **k})


S.STREITER["handy"] = dict(wer=handyfigur, farben=((0.34, 0.66, 0.98, 1), (0.16, 0.17, 0.24, 1)), ding=lambda: X.handy(s=0.6)[0],
                           fetzen=((0.07, 0.03, 0.07), (0.34, 0.66, 0.98, 1)))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, name="gus"):
    """Noch ein Gus. Nur der echte bleibt als gus angemeldet, damit genau
    sein Mund zum Ton laeuft."""
    alt = F.ALLE.get("gus")
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    GG._helm(g)
    if name != "gus":
        F.ALLE[name] = g
        if alt:
            F.ALLE["gus"] = alt
        else:
            F.ALLE.pop("gus", None)
    return g


def _hoerer(eltern=None):
    h = F.leer("telefonhoerer", (0, 0, 0), eltern)
    c = (0.14, 0.14, 0.18, 1)
    F.klotz("hoerergriff", (0, 0, 0), (0.10, 0.10, 0.36), c, bevel=0.05, eltern=h)
    for s in (-1, 1):
        F.klotz("hoererende", (0, -0.10, s * 0.34), (0.15, 0.18, 0.13), c, bevel=0.06, eltern=h)
    return h


def _am_ohr(g, h):
    """Hoerer am Kopf, Hand dran."""
    B.arm(g, 1, (0.55, -0.45, 0.10), (-0.05, -0.05, 1.0))
    bpy.context.view_layer.update()
    h.matrix_world = g.kopf.matrix_world @ B.Matrix.Translation((0.92, -0.18, -0.10)) @ B.Matrix.Rotation(0.15, 4, 'X')


def _stadt(seed, hoch=False):
    D.tag(seed=seed)
    D.hausreihe(y=13.0 if hoch else 9.0, seed=seed % 23)
    if hoch:
        F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)


def _platzt():
    """Die Wand, die Telefonzelle auf dem Ruecken."""
    sz = GG.gusgegen("platzt", "handy")
    g = F.ALLE["gus"]
    h, _ = X.telefonzelle((0, 1.05, 0.75), 0.0, 0.62)
    h.parent = g.wurzel
    for sx in (-1, 1):
        F.klotz("gurt", (sx * 0.42, -0.02, 2.0), (0.09, 0.50, 0.60), (0.34, 0.20, 0.14, 1), bevel=0.03, eltern=g.wurzel)
    return sz


def _ruft():
    """In der Zelle: er waehlt, es tutet, bei "dran" geht jemand ran."""
    _stadt(81)
    h, ho = X.telefonzelle((0, 3.9, 0), 0.0, 1.08)
    _zeigen(ho, False)
    g = _gus(0, 3.5, 0.0, 0.14)
    hr = _hoerer()
    tu = [formen.text(w, (0, 0, 0), 0.42, c) for w, c in (("RING", (0.90, 0.24, 0.30, 1)), ("RING", (1.0, 0.72, 0.16, 1)), ("RING", (0.24, 0.52, 0.92, 1)))]
    DR = 1.9

    def posieren(t):
        ruhe([g], t)
        _am_ohr(g, hr)
        w = B.weich(t, DR, DR + 0.08)
        # trommelt ungeduldig
        B.arm(g, 0, (0.55, -0.6, -0.55), (-0.35, -0.9, 0.05 + 0.25 * abs(B.welle(t, 3.5))))
        B.glotzen(g, w)
        B.bruellen(g, t, w)
        g.hueften[0].rotation_euler.x -= 0.25 * abs(B.welle(t, 2.4)) * (1 - w)
        h.rotation_euler.y = 0.02 * B.welle(t, 11) * (1 - w)
        for i, o in enumerate(tu):
            r = (t - 0.15 - 0.55 * i) / 0.5
            _zeigen(o, 0 < r < 1 and t < DR)
            k = max(0.01, min(1.0, r))
            o.location = ((1.55, -1.55, 1.6)[i], 2.2, 4.4 + 0.6 * k)
            o.scale = (0.5 + 0.7 * math.sin(PI * k * 0.6),) * 3
            o.rotation_euler = (PI / 2, 0.25 * (-1) ** i, 0)
    return Szene(*kam(0, -4.7, 3.5, 1.52, 35), posieren, 2.6, dict(dran=DR))


def _schreien():
    """Geteiltes Bild: oben Gus, unten Gus aus der Zukunft."""
    S._leer(S.RAUMLICHT)
    D.sonne(1.4)
    F.klotz("hinten", (0, 6.2, 4), (9, 0.1, 9), (0.12, 0.14, 0.20, 1), bevel=0)
    HW, HH = 3.15, 5.65
    fs, hr = [], []
    for i, (z, tx) in enumerate(((4 + HH / 2, "GUS"), (4 - HH / 2, "FUTURE GUS"))):
        anrufe._zelle(0, z, HW, HH / 2 - 0.02, (anrufe.ZF[0], anrufe.ZF[4])[i], tx)
        hh = HH / 2
        s = 2 * hh * 0.72 / 2.8
        g = _gus(name=("gus", "gus_zukunft")[i])
        g.wurzel.location = (0, 5.0, 4 + (z - hh - 4) * 1.077 - 1.25 * s)
        g.wurzel.scale = (s, s * 0.7, s)
        g.wurzel.rotation_euler = (0, 0, 0)
        g.grundstellung()
        ohne_beine([g])
        fs.append(g)
        hr.append(_hoerer())
    DU = 1.1

    def posieren(t):
        ruhe(fs, t)
        for i, g in enumerate(fs):
            an = (1 - B.weich(t, DU, DU + 0.08)) if i == 0 else B.weich(t, DU, DU + 0.08)
            an = max(an, 0.0 if t < DU + 0.8 else 1.0)
            _am_ohr(g, hr[i])
            B.faust(g, t, 0, an)
            B.bruellen(g, t, an)
            g.wurzel.rotation_euler.x += 0.10 * an
            g.wurzel.location.x += 0.05 * B.welle(t, 9) * an
            B.glotzen(g, 1 - an)
            g.kopf.rotation_euler.x += (0.10, -0.10)[i]
    return Szene((0, -6.95, 4.0), 36, (PI / 2, 0, 0), posieren, 2.8, dict(zukunft=DU))


def _klettert():
    """Gus aus der Zukunft quetscht sich aus dem Hoerer."""
    _stadt(82)
    g = _gus(-1.35, 3.1, 0.75)
    z = _gus(0, 3.1, 0.0, name="gus_zukunft")
    hr = _hoerer()
    s0 = z.wurzel.scale.copy()
    st = [F.kugel("funke", (0, 0, 0), 0.09, (1.0, 0.86, 0.24, 1), 2, glut=0.8) for _ in range(16)]
    KO, LA = 0.4, 1.5

    def posieren(t):
        ruhe([g, z], t)
        B.arm(g, 1, (0.1, -0.9, 0.15), (0.0, -1.0, 0.25))
        B.arm(g, 0, (0.9, 0.0, 0.5), (0.3, 0, 1.0), B.weich(t, KO, KO + 0.1))
        B.glotzen(g, B.weich(t, KO, KO + 0.1))
        B.bruellen(g, t, 0.9 * B.weich(t, KO + 0.1, KO + 0.2))
        p = hand(g, 1)
        hr.location = p + B.Vector((0.05, 0, 0.1))
        hr.rotation_euler = (0, 1.57 + 0.15 * B.welle(t, 8) * (KO - 0.3 < t < LA), 0)
        aus = B.Vector((p.x + 0.42, p.y, p.z + 0.1))
        k, l = B.weich(t, KO, LA - 0.1), B.weich(t, LA - 0.15, LA + 0.05)
        _zeigen(z.wurzel, k > 0.01)
        # erst duenn und quer, dann ploppt er auf volle Groesse
        q = 0.10 + 0.28 * k + 0.62 * l
        wab = 0.18 * B.welle(t, 5) * (1 - l) * k
        z.wurzel.scale = (s0.x * q * (1 + wab), s0.y * q, s0.z * (0.10 + 0.45 * k + 0.45 * l) * (1 - wab))
        z.wurzel.rotation_euler = (0, 1.45 * (1 - l), -0.55 * l)
        z.wurzel.location = B.Vector((aus.x - 0.1, aus.y, aus.z)).lerp(B.Vector((1.45, 3.1, 0)), l)
        z.wurzel.location.z += 0.9 * math.sin(PI * l)
        beide(z, (0.5, -0.2, 1.0), (0.1, 0, 1.0), (1 - l))
        B.verschraenken(z, B.weich(t, LA + 0.1, LA + 0.25))
        B.bruellen(z, t, (1 - l) * 0.8)
        r = max(0.0, t - LA)
        for i, o in enumerate(st):
            a = i * 2.4
            _zeigen(o, 0 < r < 0.5)
            o.location = (1.45 + math.cos(a) * 4 * r, 2.8, 2.2 + math.sin(a) * 4 * r)
    return Szene(*kam(0, -5.4, 3.7, 1.50, 35), posieren, 2.7, dict(kommt=KO, steht=LA))


def _schlag():
    """Gus schlaegt, der andere duckt sich schon vorher, zweimal. Dann
    tippt er auf die Uhr."""
    _stadt(83)
    g = _gus(-1.05, 3.1, 1.25)
    z = _gus(1.0, 3.3, -0.85, name="gus_zukunft")
    wi = [F.klotz("wind", (0, 0, 0), (0.30, 0.02, 0.03), (1, 1, 1, 1), bevel=0, glut=0.4) for _ in range(6)]
    H = (0.65, 1.35)

    def posieren(t):
        ruhe([g, z], t)
        B.faust(g, t, 0, 1)
        B.faust(g, t, 1, 1)
        B.bruellen(g, t, 1)
        d = 0.0
        for i, a in enumerate(H):
            s = an_aus(t, a, a + 0.16, 0.08)
            B.arm(g, (1, 0)[i], (0.0, -1.0, 0.12), w=s)
            g.wurzel.location.x += 0.35 * s
            g.wurzel.rotation_euler.x += 0.18 * s
            d = max(d, an_aus(t, a - 0.28, a + 0.22, 0.12))     # duckt sich vorher
            for j, o in enumerate(wi[i * 3:i * 3 + 3]):
                r = (t - a) / 0.25
                _zeigen(o, 0 < r < 1)
                o.location = (0.3 + 1.3 * max(0, r), 2.6, 2.55 + 0.18 * (j - 1))
        z.wurzel.location.z -= 1.15 * d
        for q in z.hueften:
            q.rotation_euler.x -= 1.25 * d
        z.wurzel.scale.z *= 1 - 0.06 * d
        u = B.weich(t, 1.85, 2.0)
        beide(z, (0.3, -0.4, -0.9), (-0.2, -0.5, -0.8), 1 - u)
        # laessig: Haende in die Hueften, Kopf schief
        beide(z, (0.9, 0.1, -0.5), (-0.8, -0.3, -0.4), u)
        z.kopf.rotation_euler.y += 0.18 * u + 0.1 * B.welle(t, 1.2) * u
        for a in z.augen:
            a.scale.z *= 0.6
        B.glotzen(g, 0.9 * u)
    return Szene(*kam(0, -5.0, 3.6, 1.50, 35), posieren, 2.6, dict(schlag1=H[0], schlag2=H[1]))


def _neunzig(aktion):
    """neunzig: alle pruegeln sich. erstarrt: alle still, einer hebt den
    Finger, alle drehen sich zu ihm."""
    _stadt(84, hoch=True)
    rnd = random.Random(90)
    # zwei Haltungen als Kopiervorlage
    netze = []
    for i in range(3):
        v = _gus(0, 0, 0, name="vorlage%d" % i)
        if i == 0:
            beide(v, (0.5, -0.5, 0.9), (0.1, -0.3, 1.0))
        elif i == 1:
            B.arm(v, 1, (0.1, -1.0, 0.2))
            B.arm(v, 0, (0.8, 0.3, 0.3), (0.2, 0, 1.0))
        else:
            beide(v, (0.95, -0.2, 0.3))
        B.bruellen(v, 0, 0.8)
        bpy.context.view_layer.update()
        netze.append((formen.netz(v.wurzel), v))
    for _, v in netze:
        for n in [n for n, f in F.ALLE.items() if f is v]:
            F.ALLE.pop(n)
    ko = []
    for r in range(9):
        n = 8 + r
        for i in range(n):
            y = 6.6 + 1.35 * r
            x = (i - (n - 1) / 2) * 1.15 + rnd.uniform(-0.25, 0.25)
            o = formen.kopie(netze[rnd.randrange(3)][0], (x, y, 0), (0, 0, rnd.uniform(-1.4, 1.4)), 1.0, name="gus_kopie")
            ko.append((o, x, y, o.rotation_euler.z, rnd.random() * 6, rnd.uniform(0.5, 1.3)))
    F.beweglich([k[0] for k in ko])
    st = aktion == "erstarrt"
    g = _gus(0, 2.7, 0.0)
    vo = [_gus(x, y, d, name="gus_%d" % i) for i, (x, y, d) in enumerate(((-1.75, 3.9, 0.9), (1.75, 3.9, -0.9), (-0.9, 5.2, 0.5), (1.0, 5.2, -0.6)))]
    bi = F.leer("birne", (0, 0, 1.75), g.kopf)
    F.kugel("gluehlampe", (0, 0, 0.18), 0.27, (1.0, 0.90, 0.35, 1), 3, bi, glut=2.0)
    F.klotz("lampensockel", (0, 0, -0.14), (0.11, 0.11, 0.10), (0.7, 0.72, 0.78, 1), bevel=0.02, eltern=bi)
    ST, FI = 0.35, 1.0

    def posieren(t):
        u = min(t, ST) if st else t
        for o, x, y, d, ph, h in ko:
            s = abs(math.sin(u * 7 + ph))
            o.location = (x + 0.25 * math.sin(u * 5 + ph), y, h * s)
            w = B.weich(t, FI + 0.02 * y, FI + 0.15 + 0.02 * y) if st else 0.0
            zu = math.atan2(-x, y - 2.0) if st else d
            o.rotation_euler = (0, 0.25 * math.sin(u * 6 + ph) * (1 - w), B.misch(d + 0.5 * math.sin(u * 4 + ph), zu, w))
            if st:
                o.location.z *= 1 - w
        ruhe(vo, u)
        for i, v in enumerate(vo):
            B.faust(v, u + 0.2 * i, i % 2, 1)
            B.arm(v, 1 - i % 2, (0.0, -1.0, 0.15 + 0.3 * B.welle(u, 2.4, i)))
            B.bruellen(v, u, 1)
            B.huepfen(v, u + 0.1 * i, 2.5, 0.3)
            if st:
                w = B.weich(t, FI, FI + 0.15)
                beide(v, (0.15, -0.1, -1.0), w=w)
                blick(v, 0, 2.7, 0.9 * w)
                B.glotzen(v, w)
        ruhe([g], t)
        w = B.weich(t, FI, FI + 0.1) if st else 0.0
        v = 1 - B.weich(t, ST, ST + 0.05) if st else 1.0
        B.faust(g, u, 0, 1 - w)
        B.arm(g, 1, (0.1, -0.9, 0.2 + 0.2 * B.welle(u, 2)), w=1 - w)
        B.bruellen(g, t, v)
        B.huepfen(g, u, 2.3, 0.3 * v)
        B.arm(g, 1, (0.9, -0.3, 0.6), (0.25, -0.1, 1.0), w)
        B.glotzen(g, w)
        _zeigen(bi, w > 0.1)
        bi.scale = (max(0.01, w),) * 3
    return Szene(*(kam(0, -6.4, 6.2, 1.36, 33)), posieren, 2.6, dict(still=ST, finger=FI) if st else None)


def _kueche(aktion):
    """turm: Gus erklaert es vor den Tellern. spuelt: er schrubbt, bei
    plopp1 bis plopp3 verschwinden die anderen."""
    GG._ohne_tisch()
    sp = (0.72, 0.76, 0.84, 1)
    F.klotz("spuele", (0, 2.7, 0.85), (2.6, 0.75, 0.85), (0.96, 0.60, 0.44, 1), bevel=0.05)
    F.klotz("spuelplatte", (0, 2.7, 1.75), (2.75, 0.85, 0.08), sp, bevel=0.03)
    for i in range(14):
        F.kugel("schaum", (-0.55 + 1.1 * ((i * 5) % 14) / 13, 2.45 + 0.07 * (i % 5), 1.90 + 0.05 * (i % 3)), 0.20 + 0.03 * (i % 4), SCHAUM, 2)
    g = _gus(0, 4.0, 0, 0.35)
    F.klotz("tritt", (0, 4.0, 0.17), (0.7, 0.45, 0.17), R.HOLZ, bevel=0.03)
    X.tellerturm((-1.65, 2.75, 1.83), 24, 1)
    X.tellerturm((1.65, 2.75, 1.83), 30 if aktion == "turm" else 7, 2)
    an = []
    if aktion == "spuelt":
        an = [_gus(x, y, d, name="gus_%d" % i) for i, (x, y, d) in enumerate(((-1.9, 6.6, 0.2), (1.9, 6.6, -0.2), (-0.75, 7.6, 0.1), (0.85, 7.6, -0.1)))]
    st = [F.kugel("plopp", (0, 0, 0), 0.20, (1, 1, 1, 1), 2) for _ in range(40)]
    te_ = F.leer("spuelteller")
    for o in R.teller(0, 0, 0, eltern=te_):
        o.scale = (1.1, 1.1, 0.14)
    bl = [F.kugel("seifenblase", (0, 0, 0), 0.07 + 0.03 * (i % 4), (0.80, 0.94, 1.0, 1), 2) for i in range(12)]
    P_ = (0.7, 1.2, 1.7, 2.1)

    def posieren(t):
        ruhe([g] + an, t)
        if aktion == "turm":
            _zeigen(te_, False)
            B.arm(g, 1, (0.55, -0.5, 0.45), (0.1 * B.welle(t, 2), -0.15, 1.0))
            B.arm(g, 0, (0.75, -0.6, 0.05), (0.5, -0.5, 0.35 + 0.2 * B.welle(t, 1.5)))
            B.bruellen(g, t, 1)
        else:
            q = t * 2.6 * math.tau
            beide(g, (0.15, -0.85, -0.35), (-0.45, -0.8, 0.15))
            B.arm(g, 1, (0.2 + 0.15 * math.cos(q), -0.85, -0.25), (-0.5 + 0.25 * math.cos(q), -0.8, 0.2 + 0.25 * math.sin(q)))
            p = hand(g, 0)
            te_.location = p + B.Vector((0.32, -0.25, 0.12))
            te_.rotation_euler = (1.25, 0, 0)
            g.kopf.rotation_euler.x += 0.10
            for a in g.augen:
                a.scale.z *= 0.75
        for i, f in enumerate(an):
            r = t - P_[i]
            _zeigen(f.wurzel, r < 0.02)
            B.glotzen(f, B.weich(r, -0.25, -0.1))
            beide(f, (0.8, -0.2, 0.4), (0.3, -0.2, 1.0), B.weich(r, -0.25, -0.1))
            f.wurzel.scale.z *= 1 + 0.15 * B.weich(r, -0.12, 0)
            f.wurzel.scale.x *= 1 + 0.25 * B.weich(r, -0.08, 0)
            x, y = ((-1.9, 6.6), (1.9, 6.6), (-0.75, 7.6), (0.85, 7.6))[i]
            for j in range(10):
                o = st[i * 10 + j]
                _zeigen(o, 0 < r < 0.35)
                a = j * 0.628
                k = min(1.0, max(0.0, r) / 0.35)
                o.location = (x + math.cos(a) * (0.4 + 1.1 * k), y - 0.8, 2.3 + math.sin(a) * (0.7 + 1.2 * k))
                o.scale = (1.3 * (1 - k ** 3),) * 3
        if not an:
            for o in st:
                _zeigen(o, False)
        for i, o in enumerate(bl):
            k = (t * 0.45 + i / 12) % 1
            o.location = (1.6 * math.sin(i * 2.4) + 0.15 * B.welle(t, 0.8, i), 2.3, 2.0 + 2.8 * k)
    return Szene(*kam(0, -4.0, 4.0, 1.45, 35), posieren, 2.8, dict(plopp1=P_[0], plopp2=P_[1], plopp3=P_[2], plopp4=P_[3]) if an else None)


def _sofa(aktion):
    """sofa: Gus sinkt aufs Sofa, bei "klingelt" leuchtet das Handy.
    past: Handy nah, PAST GUS. nah: er bruellt ins Handy."""
    so, _ = wohnzimmer(fernseher=False)
    if aktion == "past":
        F.klotz("couchtisch", (0, 2.8, 0.9), (2.4, 1.0, 0.08), R.HOLZ_HELL, bevel=0.04)
        h, kl = X.handy((0, 2.7, 2.55), s=1.75, anzeige="PAST GUS")
        g = _gus(0, 5.0, 0, 0)

        def posieren(t):
            kl(t, 1)
            ruhe([g], t)
            h.location.x = 0.75
            g.wurzel.location.x = -1.15
            g.wurzel.location.z += 0.95
            B.glotzen(g, 1)
            blick(g, 0.75, 2.7, 0.5)
            beide(g, (0.3, -0.5, 0.7), (-0.3, -0.1, 1.0))
        return Szene(*kam(0, -3.2, 3.2, 1.52, 35), posieren, 2.3)
    if aktion == "nah":
        g = _gus(0, 3.2, 0)
        h, kl = X.handy((0, 0, 0), s=0.62, anzeige="PAST GUS")

        def posieren(t):
            kl(t, 0)
            ruhe([g], t)
            B.arm(g, 1, (0.35, -0.9, 0.0), (-0.15, -0.8, 0.7))
            B.faust(g, t, 0, 1)
            B.bruellen(g, t, 1)
            g.wurzel.location.x -= 0.25
            g.kopf.rotation_euler.z += 0.25
            g.wurzel.rotation_euler.x += 0.10 + 0.05 * B.welle(t, 6)
            h.location = hand(g, 1) + B.Vector((0.05, -0.05, 0.35))
            h.rotation_euler = (0.2, 0, PI - 0.7)
        return Szene(*kam(0, -2.3, 3.6, 1.52, 35), posieren, 2.3)
    F.klotz("couchtisch", (0, 2.5, 0.75), (1.6, 0.7, 0.07), R.HOLZ_HELL, bevel=0.04)
    for sx in (-1, 1):
        F.klotz("tischbein", (sx * 1.4, 2.5, 0.35), (0.07, 0.5, 0.35), R.HOLZ, bevel=0.02)
    h, kl = X.handy((0.45, 2.45, 1.32), s=0.62, anzeige="?")
    g = _gus(0, 5.0, 0, 0)
    SI, KL = 0.2, 1.5

    def posieren(t):
        w = B.weich(t, SI, SI + 0.35)
        k = B.weich(t, KL, KL + 0.08)
        kl(t, 1.0 if t > KL else 0.0)
        g.zuruecksetzen()
        if w > 0.5:
            B.sitzen(g, 1.05)
            g.wurzel.location.z -= 0.15 * math.sin(PI * min(1, (t - SI - 0.17) / 0.3)) * (t < SI + 0.47)
        else:
            g.wurzel.location.z += 0.6 * math.sin(PI * w)
            g.wurzel.location.y -= 0.9 * (1 - 2 * w)
        B.leben(g, t)
        beide(g, (0.95, 0.15, 0.15), (0.8, 0, 0.1), w * (1 - k))
        g.kopf.rotation_euler.x -= 0.22 * w * (1 - k)
        for a in g.augen:
            a.scale.z *= 1 - 0.8 * w * (1 - k)
        B.glotzen(g, k)
        g.kopf.rotation_euler.x += 0.18 * k
        beide(g, (0.3, -0.5, 0.5), (-0.1, -0.1, 1.0), k)
    return Szene(*kam(0, -4.6, 3.7, 1.47, 35), posieren, 2.6, dict(klingelt=KL))


def _knopf():
    """Handy gross mit drei Knoepfen. Papas Finger zittert und drueckt bei
    "drueckt" den lila Knopf."""
    wohnzimmer(fernseher=False)
    p = P("papa", 0.0, 5.0, 0, "schreck", z=1.75)
    h = F.leer("grosshandy", (0, 2.6, 2.55))
    F.klotz("gehaeuse", (0, 0, 0), (1.34, 0.12, 2.12), (0.14, 0.15, 0.20, 1), bevel=0.14, seg=4, eltern=h)
    F.klotz("schirm", (0, -0.12, 0), (1.22, 0.02, 1.98), (0.30, 0.62, 0.98, 1), bevel=0.02, eltern=h, glut=0.55)
    formen.text("ME", (0, -0.16, 1.28), 0.95, (0.04, 0.07, 0.24, 1), h)
    formen.text("IS CALLING", (0, -0.16, 0.68), 0.30, (0.04, 0.07, 0.24, 1), h)
    for sx, c, tx in ((-1, (0.20, 0.80, 0.34, 1), "ACCEPT"), (1, (0.92, 0.18, 0.20, 1), "DECLINE")):
        formen.prisma("rundknopf", formen.scheibe(0.34, 28), 0, 0.10, c, h, 0.03).matrix_local = B.Matrix.Translation((sx * 0.58, -0.13, -0.02)) @ B.Matrix.Rotation(PI / 2, 4, 'X')
        formen.text(tx, (sx * 0.58, -0.16, -0.53), 0.24, (1, 1, 1, 1), h)
    lila = F.leer("lilaknopf", (0, -0.20, -1.25), h)
    F.klotz("lilaknopf", (0, 0, 0), (1.05, 0.08, 0.36), (0.58, 0.18, 0.90, 1), bevel=0.07, seg=4, eltern=lila, glut=0.35)
    formen.text("SICNORP", (-0.12, -0.10, 0), 0.40, (1, 1, 1, 1), lila, breit=1.5)
    # Papas Hand kommt von rechts ums Handy, Zeigefinger nach links
    ha = F.leer("zeigehand")
    hk = F.HAUT[leute.PAPA["haut"]] if isinstance(leute.PAPA.get("haut"), str) else F.HAUT["mittel"]
    F.klotz("zeigefinger", (0.34, 0, 0), (0.34, 0.11, 0.11), hk, bevel=0.06, seg=3, eltern=ha)
    F.klotz("fingernagel", (0.09, -0.10, 0.02), (0.07, 0.02, 0.07), (1.0, 0.88, 0.82, 1), bevel=0.02, eltern=ha)
    F.klotz("faust", (0.92, 0, -0.10), (0.30, 0.24, 0.30), hk, bevel=0.10, seg=3, eltern=ha)
    F.klotz("daumen", (0.80, -0.05, 0.24), (0.22, 0.10, 0.10), hk, bevel=0.05, eltern=ha, rot=(0, 0.5, 0))
    F.klotz("aermel", (1.85, 0, -0.12), (0.68, 0.32, 0.36), leute.PAPA["hemd"], bevel=0.10, eltern=ha)
    R.lichtquelle((0, -1.5, 3.4), 160, (1.0, 0.96, 0.92))
    st = [F.klotz("druckstrich", (0, 0, 0), (0.16, 0.01, 0.035), (1.0, 0.88, 0.24, 1), bevel=0, glut=1.2) for _ in range(12)]
    sw = [F.kugel("schweiss", (0, 0, 0), 0.08, (0.40, 0.74, 1.0, 1), 2, p.kopf) for _ in range(4)]
    DR = 1.7

    def posieren(t):
        ruhe([p], t)
        beide(p, (0.2, 0.1, -1.0))
        B.glotzen(p, 1)
        p.kopf.rotation_euler.x += 0.22
        d = B.weich(t, DR - 0.10, DR)
        los = B.weich(t, DR + 0.12, DR + 0.30)
        ein = B.weich(t, 0.0, 0.25)
        kl = 1 - d
        h.rotation_euler.y = 0.025 * B.welle(t, 12) * kl * (B.welle(t, 0.9) > -0.4)
        # gruen, rot, dann lila
        ziel = B.Vector((-0.45, 0, 2.50)).lerp(B.Vector((0.68, 0, 2.50)), B.weich(t, 0.55, 0.75)).lerp(B.Vector((0.74, 0, 1.30)), B.weich(t, 1.05, 1.3))
        zi = (0.045 * B.welle(t, 11), 0.035 * B.welle(t, 13, 1))
        ha.location = (ziel.x + 2.6 * (1 - ein) + zi[0] * kl, 2.02 + 0.20 * d - 0.15 * los, ziel.z + zi[1] * kl)
        ha.rotation_euler = (0, 0.10, 0.10 * kl)
        lila.location.y = -0.20 + 0.09 * d * (1 - 0.5 * los)
        q = (t - DR) / 0.35
        for i, o in enumerate(st):
            _zeigen(o, 0 < q < 1)
            a = i * math.tau / 12
            k = max(0.0, min(1.0, q))
            o.location = (math.cos(a) * (1.15 + 0.5 * k), 2.1, 1.30 + math.sin(a) * (0.5 + 0.5 * k))
            o.rotation_euler = (0, -a, 0)
        p.wurzel.location.z = 1.95 + 0.30 * math.sin(PI * max(0.0, min(1.0, q)))
        B.bruellen(p, t, B.weich(t, DR, DR + 0.1))
        for i, o in enumerate(sw):
            a = (t * 1.3 + i / 4) % 1
            o.location = ((-1, 1)[i % 2] * (0.72 + 0.35 * a), -0.5, 0.35 + 0.4 * a - a * a)
    return Szene(*kam(0, -4.3, 3.5, 1.52, 35), posieren, 2.6, dict(drueckt=DR))


def gus12(aktion="platzt"):
    """platzt    die Wand, Telefonzelle auf dem Ruecken, Gegner ein Handy (gus)
    ruft      er ruft sich an, es klingelt, bei "dran" geht jemand ran (gus)
    schreien  geteiltes Bild, oben gus, ab "zukunft" bruellt der untere
              (gus_zukunft), am Ende beide
    klettert  ab "kommt" quetscht er sich aus dem Hoerer, bei "steht" da
    schlag    bei schlag1 und schlag2, der andere duckt sich vorher
    neunzig   lauter Gus, alle gegen alle
    erstarrt  ab "still" steht alles, bei "finger" begreift es einer (gus)
    turm      Gus erklaert es zwischen Tellertuermen (gus)
    spuelt    er schrubbt, bei plopp1 bis plopp4 verschwinden die anderen
    sofa      er sinkt aufs Sofa, ab "klingelt" klingelt das Handy
    past      Handy gross, PAST GUS, Gus starrt
    nah       er bruellt ins Handy (gus)
    knopf     Handy mit ACCEPT, DECLINE und SICNORP, bei "drueckt" lila"""
    return dict(knopf=_knopf, platzt=_platzt, ruft=_ruft, schreien=_schreien, klettert=_klettert, schlag=_schlag, neunzig=lambda: _neunzig("neunzig"),
                erstarrt=lambda: _neunzig("erstarrt"), turm=lambda: _kueche("turm"), spuelt=lambda: _kueche("spuelt")).get(aktion, lambda: _sofa(aktion))()
