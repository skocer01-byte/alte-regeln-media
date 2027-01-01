"""Folge 14, neue Fassung: Gus gegen Wale, Klaviere und Linda."""
import random
from regie import *
import formen, party, besprechung, mond, schlimmer as SL, kueche as KU, gusgegen as GG

def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an

SCHWARZ = (0.12, 0.12, 0.16, 1)
WAL = (0.20, 0.44, 0.78, 1)


def _gus(x=0.0, y=3.0, d=0.0, z=0.0):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    GG._helm(g)
    return g


def klavier(s=1.0, wal=False, farbe=SCHWARZ):
    """Klavier, Tasten nach -y, Ursprung unten. wal: mit Flosse und Augen."""
    h = F.leer("klavier")
    h.scale = (s,) * 3
    c = WAL if wal else farbe
    F.klotz("klavierkasten", (0, 0.25, 1.25), (1.25, 0.42, 1.25), c, bevel=0.06, eltern=h)
    F.klotz("klavierdeckel", (0, 0.22, 2.53), (1.34, 0.50, 0.06), c, bevel=0.03, eltern=h)
    F.klotz("klavierbrett", (0, -0.42, 1.05), (1.22, 0.36, 0.09), c, bevel=0.03, eltern=h)
    for i in range(12):
        F.klotz("taste", (-1.05 + i * 0.191, -0.45, 1.16), (0.085, 0.28, 0.035), (1, 1, 0.96, 1), bevel=0.01, eltern=h)
    for i in (0, 1, 3, 4, 5, 7, 8, 10):
        F.klotz("taste", (-0.955 + i * 0.191, -0.36, 1.21), (0.045, 0.17, 0.04), (0.05, 0.05, 0.07, 1), bevel=0.01, eltern=h)
    for sx in (-1, 1):
        F.klotz("klavierbein", (sx * 1.1, -0.62, 0.48), (0.08, 0.08, 0.48), c, bevel=0.02, eltern=h)
    if wal:
        F.klotz("walbauch", (0, -0.18, 0.55), (1.0, 0.04, 0.40), (0.84, 0.92, 0.98, 1), bevel=0.02, eltern=h)
        for sx in (-1, 1):
            F.klotz("walauge", (sx * 0.55, -0.20, 1.95), (0.24, 0.03, 0.22), (1, 1, 1, 1), bevel=0.04, eltern=h)
            F.klotz("walpupille", (sx * 0.50, -0.24, 1.93), (0.10, 0.02, 0.11), SCHWARZ, bevel=0.02, eltern=h)
            F.klotz("walflosse", (sx * 1.60, 0.20, 1.35), (0.48, 0.30, 0.10), WAL, bevel=0.07, eltern=h, rot=(0, sx * 0.5, 0))
            F.klotz("fluke", (sx * 0.48, 0.55, 3.15), (0.55, 0.28, 0.11), WAL, bevel=0.08, eltern=h, rot=(0, -sx * 0.45, 0))
        F.klotz("walstiel", (0, 0.50, 2.80), (0.22, 0.22, 0.35), WAL, bevel=0.10, eltern=h)
    else:
        F.klotz("notenpult", (0, -0.20, 1.75), (0.55, 0.03, 0.30), (0.96, 0.95, 0.90, 1), bevel=0.01, eltern=h)
    return h


def _wal_augen(w):
    return [o for o in w.wurzel.children if o.name.split(".")[0] in ("walauge", "walpupille")]


def _schule(hoch=True):
    """Schule ohne Wal, mit hohem Himmel."""
    SL.schule("frei")
    for o in list(bpy.data.objects):
        if o.name.startswith("delle"):
            bpy.data.objects.remove(o)
    if hoch:
        F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)


def _neun():
    """Neun Wale fallen nacheinander auf die Schule, sauber gestapelt."""
    _schule()
    ws = []
    for i in range(9):
        r, s = ((0, i) if i < 4 else (1, i - 4) if i < 7 else (2, i - 7))
        n = (4, 3, 2)[r]
        x = (s - (n - 1) / 2) * 2.55 + 0.25
        ws.append((X.Wal((x, 10.0 + 0.25 * r, 5.65), 0.0 if i % 2 else 0.0, 0.52), x, 5.66 + 1.42 * r, 0.25 + 0.17 * i))
    st = KU.staub((0, 8.2, 5.6), n=12, seed=3)

    def posieren(t):
        ruck = 0.0
        for i, (w, x, z, a) in enumerate(ws):
            r = t - a
            k = min(1.0, max(0.0, r / 0.22))
            n = math.exp(-max(0, r - 0.22) * 7) * (r > 0.22)
            ruck = max(ruck, n)
            w.leben(t + i)
            w.wurzel.location.z = B.misch(20, z, k * k) + 0.25 * abs(math.sin(max(0, r - 0.22) * 14)) * n
            w.wurzel.scale = (0.52 * (1 + 0.15 * n), 0.52, 0.52 * (1 - 0.2 * n))
            w.spritzen(t + 0.3 * i, 1.0 if r > 1.2 and i > 6 else 0.0)
            _zeigen(w.wurzel, r > 0) if r <= 0 else None
            for o in w.wurzel.children_recursive:
                if r > 0 and not o.name.startswith("walwasser"):
                    o.hide_render = o.hide_viewport = False
        st(t - 0.45)
    return Szene(*kam(0.1, -9.5, 5.6, 1.56, 33), posieren, 2.6, dict(erster=0.47, letzter=0.25 + 0.17 * 8 + 0.22))


def _dach(aktion):
    """schiebt: Gus auf dem Dach stemmt sich mit dem Kopf gegen den Wal.
    runter: Gus nah, bruellt ihn an. blinzelt: das Walauge, riesig."""
    _schule()
    for x, c in ((-9.5, party.BUNT[2]), (9.5, party.BUNT[3])):
        F.klotz("hinterhaus", (x, 22, 4), (3.5, 2, 4), c, bevel=0.05)
    w = X.Wal((1.75, 10.6, 5.68), 0.0, 0.92)
    au = _wal_augen(w)
    gr = [o.scale.z for o in au]
    x0 = {"schiebt": -3.05, "runter": -1.3, "blinzelt": -3.05}[aktion]
    g = _gus(x0, 10.2 if aktion != "runter" else 8.9, PI / 2 if aktion != "runter" else 0.7, 5.68)
    sw = [F.kugel("schweiss", (0, 0, 0), 0.07, (0.44, 0.78, 1.0, 1), 2) for _ in range(10)]
    BL = 1.0

    def posieren(t):
        w.leben(t)
        zu = an_aus(t, BL, BL + 0.18, 0.10) if aktion == "blinzelt" else an_aus(t, 1.5, 1.62, 0.07)
        for o, q in zip(au, gr):
            o.scale.z = q * (1 - 0.93 * zu)
        ruhe([g], t)
        if aktion == "runter":
            B.arm(g, 1, (0.75, -0.3, 0.1 + 0.15 * B.welle(t, 3)), (1.0, -0.1, 0.1))
            B.faust(g, t, 0, 1)
            B.bruellen(g, t, 1)
            B.huepfen(g, t, 2.4, 0.2)
        else:
            d = abs(B.welle(t, 1.6))
            g.wurzel.rotation_euler.x += 0.62 + 0.05 * d
            g.wurzel.location.x += 0.10 * d - 0.15
            for i, q in enumerate(g.hueften):
                q.rotation_euler.x += 0.75 * B.welle(t, 3.4, i * PI) - 0.2
            beide(g, (0.55, 0.55, -0.4), (0.2, 0.5, 0.5 + 0.2 * B.welle(t, 3.4)))
            B.bruellen(g, t, 0.9)
            w.wurzel.rotation_euler.y += 0.015 * d
        for i, o in enumerate(sw):
            k = (t * 1.6 + i * 0.31) % 1
            _zeigen(o, aktion != "runter")
            o.location = (g.wurzel.location.x - 0.3 - 1.2 * k, 9.6, 9.0 + (0.6 + 0.2 * (i % 4)) * k - 2.0 * k * k)
    k = dict(schiebt=kam(-0.5, -1.6, 8.4, 1.52, 34), runter=kam(-0.5, 2.6, 9.2, 1.50, 35), blinzelt=kam(-0.9, 2.6, 7.5, 1.545, 35))[aktion]
    return Szene(*k, posieren, 2.4, dict(blinzelt=BL) if aktion == "blinzelt" else None)


def _faellt(aktion):
    """klaviere: sie fallen auf die Strasse. wale: dieselben mit Flossen.
    mond: er kommt naeher, bei jeder Marke ein Ruck."""
    D.tag(seed=101)
    D.hausreihe(seed=12)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    fs = [P(n, x, y, 0, "schreck") for n, x, y in (("nachbar", -1.6, 6.4), ("nachbarin", 1.8, 6.8), ("oma", 0.2, 7.4))]
    if aktion == "mond":
        m = mond.mondkugel(3.0, (0, 20, 16))
        for sx in (-1, 1):                                # er kann auch nichts dafuer
            F.klotz("mondauge", (sx * 0.75, -2.95, 0.35), (0.42, 0.10, 0.36), (1, 1, 1, 1), bevel=0.08, eltern=m)
            F.klotz("mondpupille", (sx * 0.70, -3.06, 0.22), (0.17, 0.04, 0.18), SCHWARZ, bevel=0.03, eltern=m)
        F.klotz("mondmund", (0, -2.95, -0.75), (0.34, 0.08, 0.14), (0.24, 0.16, 0.22, 1), bevel=0.05, eltern=m)
        g = _gus(0.0, 3.0, PI - 0.3)
        T_ = (0.3, 0.95, 1.6)

        def posieren(t):
            a = sum(B.weich(t, q, q + 0.14) for q in T_) / 3
            m.location = (0.3, B.misch(26, 11.5, a), B.misch(13.5, 9.5, a))
            m.rotation_euler = (0.25 * a, 0.05 * B.welle(t, 2), 0)
            ruhe([g] + fs, t)
            g.kopf.rotation_euler.x -= 0.25 * a
            beide(g, (0.9, -0.1, 0.1 + 0.5 * a), (0.4, 0, 1.0), a)
            for i, f in enumerate(fs):
                B.bruellen(f, t, 1)
                B.glotzen(f, 1)
                f.wurzel.scale.z *= 1 - 0.25 * a
                beide(f, (0.5, -0.3, 1.0), (-0.3, -0.2, 0.9))
        return Szene(*kam(0, -6.4, 3.4, 1.68, 30), posieren, 2.4, dict(ruck1=T_[0], ruck2=T_[1], ruck3=T_[2]))
    wal = aktion == "wale"
    orte = [(-1.35, 3.2, 0.35, 0.35), (1.35, 3.7, 0.85, -0.3), (0.0, 2.4, 1.35, 0.12), (-2.5, 5.2, 1.65, 0.5), (2.6, 5.4, 1.85, -0.5)]
    ks = [(klavier(1.0, wal, (SCHWARZ, (0.46, 0.24, 0.14, 1), (0.92, 0.92, 0.96, 1))[i % 3]), *o) for i, o in enumerate(orte)]
    sta = [KU.staub((x, y - 0.8, 0.2), n=7, seed=i) for i, (x, y, _, _) in enumerate(orte)]
    no = [formen.text("PLONK", (0, 0, 0), 0.42, party.BUNT[i % 5]) for i in range(5)]
    ta = [(F.klotz("flugtaste", (0, 0, 0), (0.06, 0.20, 0.03), (1, 1, 0.96, 1), bevel=0.01), i) for i in range(40)]

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            s = (-1) ** i
            f.wurzel.location.x += s * 1.3 * B.welle(t, 0.45, i)
            f.wurzel.rotation_euler.z = s * 0.9 * (1 if math.cos(t * 2.8 + i) > 0 else -1)
            B.gehen(f, t, 3.2, arme=(False, False))
            beide(f, (0.55, -0.1, 1.0), (0.4 * B.welle(t, 3.4, i), 0, 1.0))
            B.bruellen(f, t, 1)
        for i, (h, x, y, a, d) in enumerate(ks):
            r = t - a
            k = max(0.0, min(1.0, 1 + r / 0.35))
            n = math.exp(-max(0, r) * 6) * (r > 0)
            _zeigen(h, k > 0)
            h.location = (x, y, B.misch(13, 0, k * k) + 0.35 * abs(math.sin(max(0, r) * 15)) * n)
            h.rotation_euler = (0, 0.35 * (1 - k) + 0.12 * math.sin(max(0, r) * 22) * n, d)
            h.scale = (1 + 0.15 * n, 1, 1 - 0.18 * n)
            sta[i](r)
            o = no[i]
            _zeigen(o, 0 < r < 0.55)
            q = max(0.0, r)
            o.location = (x * 0.8, y - 1.2, 3.3 + 1.1 * q)
            o.scale = (0.4 + 0.9 * B.weich(q, 0, 0.1),) * 3
            o.rotation_euler = (PI / 2, 0.2 * (-1) ** i, 0)
        for o, i in ta:
            _, x, y, a, _ = ks[i % 5]
            r = t - a
            _zeigen(o, 0 < r < 0.9)
            r = max(0.0, r)
            w = i * 2.4
            o.location = (x + math.cos(w) * (0.5 + 2.4 * r), y - 0.9 - abs(math.sin(w)) * r, max(0.05, 1.2 + (3 + i % 4) * r - 7 * r * r))
            o.rotation_euler = (9 * r + i, 7 * r, 0)
    return Szene(*kam(0, -5.9, 4.2, 1.50, 34), posieren, 2.6, dict(k1=0.35, k2=0.85, k3=1.35, k4=1.65, k5=1.85))


def _grinsen(g):
    """Ein Laecheln, das keiner sehen will. setzen(w)."""
    h = F.leer("grinsen", (0, -0.70, -0.33), g.kopf)
    F.klotz("grinsmund", (0, 0, 0), (0.56, 0.03, 0.17), (0.30, 0.06, 0.08, 1), bevel=0.06, seg=4, eltern=h)
    for i in range(7):
        F.klotz("grinszahn", (-0.45 + 0.15 * i, -0.03, 0.0), (0.066, 0.02, 0.125), (1, 1, 0.95, 1), bevel=0.015, eltern=h)
    for sx in (-1, 1):
        F.klotz("grinswinkel", (sx * 0.58, -0.01, 0.12), (0.05, 0.03, 0.13), (0.30, 0.06, 0.08, 1), bevel=0.03, eltern=h, rot=(0, sx * 0.3, 0))

    def setzen(w):
        _zeigen(h, w > 0.02)
        h.scale = (0.15 + 0.85 * w, 1, 0.3 + 0.7 * w)
    return setzen


def _buero(aktion):
    """tuer: Gus tritt die Kellertuer auf. laechelt: Gus laechelt Linda an.
    suppe: ganz nah, die Lampe flackert."""
    SL.buero("da")
    li = F.ALLE["linda"]
    la = [o for o in bpy.data.objects if o.type == 'LIGHT']
    en = [o.data.energy for o in la]
    if aktion == "tuer":
        tx = 2.15
        F.klotz("tuerloch", (tx, 8.60, 1.9), (0.95, 0.10, 1.95), (1.0, 0.90, 0.66, 1), bevel=0, glut=1.6)
        for dx, dz, b, h in ((0, 3.95, 1.1, 0.10), (-1.02, 1.9, 0.10, 2.0), (1.02, 1.9, 0.10, 2.0)):
            F.klotz("zarge", (tx + dx, 8.5, dz), (b, 0.15, h), R.HOLZ, bevel=0.02)
        bl = F.leer("tuerblatt", (tx - 0.95, 8.35, 1.9))
        F.klotz("tuerblatt", (0.95, 0, 0), (0.93, 0.07, 1.88), (0.40, 0.48, 0.46, 1), bevel=0.03, eltern=bl)
        formen.text("LINDA", (0.95, -0.09, 0.9), 0.42, (1, 1, 0.96, 1), bl)
        g = _gus(tx, 7.9, -0.4)
        st = KU.staub((tx, 7.6, 0.3), n=8, seed=3)
        TR = 0.5

        def posieren(t):
            ruhe([li, g], t)
            B.sitzen(li, 1.0)
            beide(li, (0.1, -0.75, -0.55), (-0.2, -1.0, 0.0))
            li.kopf.rotation_euler.x += 0.30
            r = t - TR
            w = B.weich(r, 0, 0.1)
            bl.rotation_euler.z = -1.9 * w - 0.15 * math.exp(-max(0, r - 0.1) * 6) * math.sin(max(0, r - 0.1) * 22)
            _zeigen(g.wurzel, r > 0)
            lauf = B.weich(t, TR + 0.1, TR + 0.9)
            g.wurzel.location = (tx - 0.1 * lauf, 7.9 - 1.5 * lauf, 0)
            if 0 < lauf < 1:
                B.gehen(g, t, 3.2, arme=(False, False))
            B.faust(g, t, 0, 1)
            B.arm(g, 1, (0.3, -0.9, 0.0 + 0.2 * B.welle(t, 2.5)), w=lauf)
            B.bruellen(g, t, 1)
            st(r)
        return Szene(*kam(0.75, -2.8, 4.3, 1.45, 34), posieren, 2.4, dict(tritt=TR))
    g = _gus(-0.9 if aktion == "laechelt" else 0.0, 1.5, 0.0)
    gr = _grinsen(g)
    R.lichtquelle((1.2, -1.6, 2.2), 70, (1.0, 0.82, 0.56))          # von unten, wie am Lagerfeuer
    LA = 0.7

    def posieren(t):
        ruhe([li, g], t)
        B.sitzen(li, 1.0)
        beide(li, (0.1, -0.75, -0.55), (-0.2, -1.0, 0.0))
        li.kopf.rotation_euler.x += 0.30
        w = B.weich(t, LA, LA + 0.9) if aktion == "laechelt" else 1.0
        gr(w)
        for a in g.augen:
            a.scale.z *= 1 - 0.35 * w
        beide(g, (0.25, -0.5, -0.8), (-0.5, -0.8, 0.15))
        g.kopf.rotation_euler.y += 0.12 * w
        g.kopf.rotation_euler.x += 0.10
        if aktion == "suppe":
            g.wurzel.location.y -= 0.35 * B.weich(t, 0, 2.2)
            fl = 1.0 if (int(t * 11) * 7) % 5 > 1 else 0.35
            for o, e in zip(la, en):
                o.data.energy = e * fl
        else:
            g.wurzel.rotation_euler.z = 0.25 * (1 - w)
    return Szene(*(kam(-0.3, -4.0, 3.7, 1.51, 36) if aktion == "laechelt" else kam(0, -2.7, 3.45, 1.54, 36)), posieren, 2.6, dict(laechelt=LA) if aktion == "laechelt" else None)


def _suppe(aktion):
    """regen: roter Regen, Gus vorn mit der Schuessel, alle jubeln.
    waermer: er probiert, sagt es, bei "erstarrt" stehen alle still."""
    D.tag(himmel=(1.0, 0.72, 0.60, 1), licht=((1.0, 0.86, 0.80, 1), 0.75), seed=103)
    D.hausreihe(seed=17)
    fs = [P(n, x, y, 0, "froh") for n, x, y in (("nachbar", -1.9, 4.4), ("nachbarin", 1.9, 4.4), ("papa", -0.95, 6.0), ("oma", 1.0, 6.0), ("schwester", -2.7, 7.0), ("nachbar2", 2.7, 7.0))]
    g = _gus(0, 2.8)
    sl = []
    for f in fs + [g]:
        s = F.leer("schuessel", (0, -0.15, 4.24), f.wurzel)
        SL._schuessel(s)
        sl.append(s)
    re = X.regen((0, 4.0), r=4.6, hoehe=8.0, farbe=SL.ROTREGEN, n=170, wolke=False)[1]
    lo = F.leer("loeffel")
    F.klotz("loeffelstiel", (0, 0, 0), (0.035, 0.34, 0.025), (0.85, 0.86, 0.92, 1), bevel=0.01, eltern=lo)
    F.klotz("loeffelkelle", (0, 0.42, 0), (0.13, 0.14, 0.04), (0.85, 0.86, 0.92, 1), bevel=0.02, eltern=lo)
    _zeigen(lo, aktion == "waermer")
    ER = 1.5

    def posieren(t):
        u = min(t, ER) if aktion == "waermer" else t
        re(u, 1)
        ruhe(fs, u)
        ruhe([g], t)
        for i, f in enumerate(fs):
            beide(f, (0.45, -0.15, 1.0), (-0.35, 0.0, 1.0))
            f.wurzel.location.z += 0.3 * abs(B.welle(u, 1.9, i * 0.7))
            B.bruellen(f, u, 0.7)
            if aktion == "waermer":
                w = B.weich(t, ER, ER + 0.08)
                B.glotzen(f, w)
                blick(f, 0, 2.8, 0.9 * w)
        if aktion == "regen":
            beide(g, (0.45, -0.15, 1.0), (-0.35, 0.0, 1.0))
            g.wurzel.location.z += 0.4 * abs(B.welle(t, 1.9))
            B.bruellen(g, t, 1)
            return
        B.arm(g, 0, (0.15, -0.75, -0.5), (-0.2, -1.0, 0.1))
        sl[-1].location = g.wurzel.matrix_world.inverted() @ hand(g, 0) + B.Vector((0.22, -0.22, -0.02))
        w = B.weich(t, 0.15, 0.4) * (1 - B.weich(t, 0.75, 0.95))
        B.arm(g, 1, (0.3, -0.75, -0.35 + 0.35 * w), (-0.55, -0.75, 0.05 + 0.30 * w))
        p = hand(g, 1)
        lo.location = (p.x - 0.05, p.y - 0.05, p.z + 0.1)
        lo.rotation_euler = (0.25, 0, 0.5)
        k = B.weich(t, ER + 0.35, ER + 0.45)
        for a in g.augen:
            a.scale.z *= 1 - 0.3 * (1 - k)
        B.glotzen(g, k)
        g.kopf.rotation_euler.y += 0.10 * B.weich(t, 0.8, 1.0) * (1 - k)
        B.kopf_drehen(g, 0.5 * (B.weich(t, ER + 0.5, ER + 0.65) - 2 * B.weich(t, ER + 0.9, ER + 1.05)))
    return Szene(*(kam(0, -6.4, 4.6, 1.46, 34) if aktion == "regen" else kam(0, -5.0, 3.8, 1.49, 35)), posieren, 2.8, dict(erstarrt=ER) if aktion == "waermer" else None)


def linda14(aktion="neun"):
    """neun      neun Wale fallen auf die Schule, "erster" bis "letzter"
    schiebt   Gus auf dem Dach, Kopf gegen den Wal (gus)
    runter    Gus bruellt den Wal an (gus)
    blinzelt  das riesige Walauge, bei "blinzelt" geht es zu
    tuer      bei "tritt" fliegt Lindas Tuer auf (gus)
    klaviere  bei k1 bis k5 knallen Klaviere auf die Strasse
    mond      bei ruck1, ruck2, ruck3 kommt der Mond naeher
    wale      wie klaviere, aber in den Klavieren stecken Wale
    laechelt  ab "laechelt" laechelt Gus sehr langsam (gus)
    suppe     ganz nah, Lampe flackert (gus)
    regen     Tomatensuppe, alle mit Schuesseln, Gus vorn (gus)
    waermer   er probiert (gus), bei "erstarrt" stehen alle still"""
    if aktion == "neun":
        return _neun()
    if aktion in ("schiebt", "runter", "blinzelt"):
        return _dach(aktion)
    if aktion in ("klaviere", "mond", "wale"):
        return _faellt(aktion)
    return _buero(aktion) if aktion in ("tuer", "laechelt", "suppe") else _suppe(aktion)
