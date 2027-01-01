"""Folge 8, neue Fassung: Gus gegen den Tuervertreter."""
import random
from regie import *
import formen, party, kueche as KU, gusgegen as GG, mond


# Hier angemeldet statt in szenen.py, damit fertige Folgen nicht neu rendern
S.STREITER["vertreter"] = dict(wer=lambda **k: X.vertreter(**k), farben=(F.HAUT["warm"], (0.74, 0.54, 0.12, 1)),
                               ding=lambda: X.freie_tuer(s=0.5)[0], fetzen=((0.16, 0.01, 0.20), (1, 1, 1, 1)))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    if helm:
        GG._helm(g)
    return g


def _kuehl():
    """Gus knallt die Tuer zu, der Vertreter kommt aus dem Kuehlschrank."""
    GG._ohne_tisch()
    c = (0.62, 0.86, 0.90, 1)
    x, y = 1.25, 4.6
    F.klotz("kuehlrueck", (x, y + 0.9, 2.6), (1.25, 0.10, 2.6), c, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("kuehlseite", (x + sx * 1.2, y, 2.6), (0.10, 0.95, 2.6), c, bevel=0.03)
    for z in (0.1, 5.15):
        F.klotz("kuehlseite", (x, y, z), (1.3, 0.95, 0.12), c, bevel=0.04)
    F.klotz("kuehlinnen", (x, y + 0.78, 2.6), (1.1, 0.02, 2.5), (1, 1, 0.94, 1), bevel=0, glut=1.0)
    a = F.leer("kuehltuer", (x + 1.25, y - 0.95, 2.6))
    F.klotz("kuehltuer", (-1.25, 0, 0), (1.27, 0.10, 2.62), c, bevel=0.06, eltern=a)
    F.klotz("kuehlgriff", (-2.25, -0.16, 0.2), (0.06, 0.06, 0.6), (0.9, 0.92, 0.95, 1), bevel=0.03, eltern=a)
    v = X.vertreter(pos=(x, y + 0.1, 0.25), drehung=0)
    v.wurzel.scale = (0.94,) * 3
    v.grundstellung()
    F.klotz("milchkopf", (-0.25, 0, 1.42), (0.16, 0.16, 0.26), (1, 1, 1, 1), bevel=0.03, eltern=v.kopf)
    F.kugel("ei", (0.30, 0, 1.35), 0.14, (1, 0.96, 0.88, 1), 2, v.kopf)
    g = _gus(-1.35, 3.1, 0.5)
    AUF = 0.7

    def posieren(t):
        ruhe([g, v], t)
        w = B.weich(t, AUF, AUF + 0.12)
        a.rotation_euler.z = 1.9 * w + 0.1 * math.exp(-max(0, t - AUF - 0.12) * 6) * math.sin(max(0, t - AUF - 0.12) * 24)
        v.wurzel.location.y = y + 0.1 - 0.9 * w
        v.wurzel.rotation_euler.x += 0.16 * w
        B.arm(v, 1, (0.55, -0.4, 0.8), (0.2 + 0.3 * B.welle(t, 2), -0.2, 1.0), w)
        # Gus klopft sich die Haende ab, dann sieht er ihn
        k = 1 - w
        beide(g, (0.10, -0.9, -0.1 + 0.14 * B.welle(t, 3)), (-0.5, -0.7, 0.3), k)
        beide(g, (0.9, -0.2, 0.5), (0.4, -0.3, 1.0), w)
        blick(g, x, y, 0.9 * w)
        B.glotzen(g, w)
        B.bruellen(g, t, w)
        g.wurzel.location.z += 0.35 * math.sin(PI * min(1, max(0, (t - AUF) / 0.3)))
    return Szene(*kam(0.1, -4.8, 3.8, 1.50, 35), posieren, 2.6, dict(auf=AUF))


def _lasagne():
    GG._ohne_tisch()
    F.klotz("esstisch", (0, 3.4, 1.25), (2.9, 1.5, 0.10), R.HOLZ_HELL, bevel=0.03)
    for sx in (-1, 1):
        F.klotz("tischbein", (sx * 2.5, 2.4, 0.6), (0.12, 0.12, 0.6), R.HOLZ, bevel=0.02)
    F.klotz("form", (0, 3.4, 1.60), (1.75, 1.05, 0.30), (0.30, 0.52, 0.86, 1), bevel=0.08)
    F.klotz("sosse", (0, 3.4, 1.88), (1.60, 0.92, 0.06), (0.84, 0.22, 0.12, 1), bevel=0.02)
    rnd = random.Random(3)
    for i in range(16):
        F.klotz("kaese", (rnd.uniform(-1.4, 1.4), 3.4 + rnd.uniform(-0.7, 0.7), 1.95), (rnd.uniform(0.16, 0.34), rnd.uniform(0.12, 0.28), 0.04), (1.0, 0.74, 0.22, 1), bevel=0.03, rot=(0, 0, rnd.uniform(0, 3)))
    v = X.vertreter(pos=(0, 3.55, -2), drehung=0)
    F.klotz("nudelplatte", (0, 0, 1.28), (0.85, 0.72, 0.05), (0.98, 0.80, 0.42, 1), bevel=0.02, eltern=v.kopf, rot=(0.08, 0.12, 0.3))
    for sx in (-1, 1):
        F.klotz("kaesefaden", (sx * 0.70, -0.60, 0.85), (0.07, 0.05, 0.42), (1.0, 0.74, 0.22, 1), bevel=0.04, eltern=v.kopf)
    g = _gus(-2.0, 5.3, 0.35)
    p = P("papa", 2.0, 5.3, -0.35, "schreck")
    F.klotz("gabel", (0, -0.15, -1.05), (0.03, 0.03, 0.35), (0.8, 0.84, 0.9, 1), bevel=0.01, eltern=p.ellenbogen[0])
    spr = [F.kugel("sossenspritzer", (0, 0, 0), 0.10, (0.84, 0.22, 0.12, 1), 2) for _ in range(14)]
    ST = 0.7

    def posieren(t):
        ruhe([g, v, p], t)
        r = t - ST
        w = B.weich(t, ST, ST + 0.25)
        GG._zeigen(v.wurzel, t > ST)
        v.wurzel.location.z = -2.2 + 2.25 * w + 0.15 * math.exp(-max(0, r - 0.25) * 6) * math.sin(max(0, r - 0.25) * 18)
        for h in v.hueften:
            GG._zeigen(h, False)
        B.arm(v, 1, (0.6, -0.3, 0.9), (0.2 + 0.3 * B.welle(t, 2), -0.1, 1.0), w)
        B.arm(v, 0, (0.3, 0, -1), (0, -0.2, -1), w)
        for f in (g, p):
            B.glotzen(f, w)
            beide(f, (0.9, -0.2, 0.5), (0.3, -0.3, 1.0), w)
            f.wurzel.location.z += 0.35 * math.sin(PI * min(1, max(0, r / 0.3)))
            B.bruellen(f, t, w)
        B.arm(p, 0, (0.1, -0.9, -0.3), w=1 - w)
        for i, o in enumerate(spr):
            a = max(0.0, r)
            o.hide_render = o.hide_viewport = not 0 < r < 0.8
            an = i * 2.4
            o.location = (1.0 * math.cos(an) * (0.8 + 2.4 * a), 2.9 + 0.6 * math.sin(an), 2.1 + (3 + (i % 4)) * a - 6.5 * a * a)
    return Szene(*kam(0, -4.4, 4.5, 1.42, 35), posieren, 2.6, dict(steigt=ST))


def _eiffel(x, y, s=1.0):
    c, h = (0.56, 0.42, 0.34, 1), F.leer("turm", (x, y, 0))
    h.scale = (s, s, s)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(9):
                z, b = i * 0.55, 1.5 * (1 - i / 9.5) ** 1.6 + 0.14
                F.klotz("turmstrebe", (sx * b, sy * b * 0.6, z + 0.28), (0.13, 0.13, 0.36), c, bevel=0.02, eltern=h, rot=(0, -sx * 0.55 * (1 - i / 9) ** 1.2, 0))
    for z, b in ((1.15, 1.55), (2.45, 0.95), (4.9, 0.36)):
        F.klotz("turmplatte", (0, 0, z), (b, b * 0.75, 0.10), (0.66, 0.50, 0.40, 1), bevel=0.03, eltern=h)
    for i in range(7):
        a = PI * (i + 0.5) / 7
        F.klotz("turmbogen", (1.0 * math.cos(a), -0.75, 0.15 + 0.85 * math.sin(a)), (0.24, 0.06, 0.06), c, bevel=0.01, eltern=h, rot=(0, -a + PI / 2, 0))
    F.klotz("turmspitze", (0, 0, 5.9), (0.11, 0.11, 1.0), c, bevel=0.02, eltern=h)
    F.klotz("fahne", (0.0, 0, 6.9), (0.02, 0.02, 0.3), c, bevel=0, eltern=h)
    for i, co in enumerate(((0.16, 0.30, 0.72, 1), (1, 1, 1, 1), (0.90, 0.20, 0.24, 1))):
        F.klotz("fahne", (0.16 + 0.26 * i, 0, 7.05), (0.13, 0.02, 0.24), co, bevel=0, eltern=h)


def _kampf(ort):
    if ort == "paris":
        D.tag(seed=95)
        _eiffel(0.3, 11.0, 1.25)
        for i in range(7):
            x = (i - 3) * 3.6
            R.haus(x, 17.0, b=1.7, h=3.4 + 0.5 * (i % 3), tiefe=1.2, reihen=2, seed=40 + i, wand=((0.94, 0.88, 0.78, 1), (0.90, 0.80, 0.70, 1))[i % 2], fenster_an=0, glas=(0.55, 0.80, 0.98, 1))
        for i in range(3):
            F.klotz("baguette", (-2.5 + 0.16 * i, 2.6 + 0.2 * i, 0.12), (0.11, 0.6, 0.11), (0.88, 0.60, 0.28, 1), bevel=0.09, seg=3, rot=(0, 0, 0.3 * i))
        zu = [P("nachbarin2", -2.9, 5.2, 0.6, "schreck")]
        F.klotz("baskenmuetze", (0.06, 0, 0.86), (0.72, 0.66, 0.10), (0.86, 0.18, 0.22, 1), bevel=0.09, eltern=zu[0].kopf)
        F.kugel("baskenmuetze", (0.06, 0, 1.0), 0.09, (0.86, 0.18, 0.22, 1), 2, zu[0].kopf)
    else:
        mond.mondboden()
        zu = []
    _, wirbeln = G.keilerei(pos=(0, 3.0, 0 if ort == "paris" else 0.7), groesse=1.45, seed=4, gegner=(F.HAUT["warm"], (0.74, 0.54, 0.12, 1)))
    tu = [X.freie_tuer(s=0.34, farbe=X.TUERFARBEN[i % 5])[0] for i in range(4)]
    hu = F.leer("fliegerhut")
    F.klotz("hutkrempe", (0, 0, 0), (0.6, 0.55, 0.04), (0.46, 0.28, 0.16, 1), bevel=0.02, eltern=hu)
    F.klotz("hutkrone", (0, 0, 0.15), (0.4, 0.35, 0.15), (0.46, 0.28, 0.16, 1), bevel=0.06, eltern=hu)
    lang = 1.0 if ort == "paris" else 0.45

    def posieren(t):
        wirbeln(t)
        for i, o in enumerate(tu + [hu]):
            a = (t * 1.1 * lang + i / 5) % 1
            an = (i - 2) * 0.62
            o.location = (2.6 * math.sin(an) * (0.4 + a), 2.3, 2.0 + 4.6 * a - 4.9 * a * a)
            o.rotation_euler = (a * 6, a * 5 + i, a * 3)
        ruhe(zu, t)
        for f in zu:
            beide(f, (0.45, -0.6, 0.2), (-0.5, -0.3, 0.8))
            B.glotzen(f, 0.8)
    return Szene(*kam(0, -6.8, 3.9, 1.52, 34), posieren, 2.4)


def _aussicht():
    mond.mondboden(erde=(2.9, 7.0))
    v = X.vertreter(pos=(0.75, 3.0, 0), drehung=0.05)
    g = _gus(-1.55, 4.4, 0.6)

    def posieren(t):
        ruhe([v, g], t)
        v.wurzel.location.z += 0.25 * abs(B.welle(t, 0.5))
        g.wurzel.location.z += 0.9 + 0.35 * B.welle(t, 0.3)
        g.wurzel.rotation_euler.y += 0.35 * B.welle(t, 0.25) + 0.2
        beide(g, (0.9, -0.2, 0.2 + 0.2 * B.welle(t, 0.8)), (0.6, -0.3, 0.6))
        B.glotzen(g, 0.5)
        B.arm(v, 1, (0.55, 0.3, 0.9), (0.35, 0.1, 1.0), B.weich(t, 0.3, 0.45))
        B.kopf_drehen(v, 0.25 * B.welle(t, 0.5))
    return Szene(*kam(0.1, -4.8, 3.6, 1.54, 35), posieren, 2.8)


def _wald_mit_maennern(aktion):
    wohnzimmer(sofa=False, fernseher=False)
    pl = [(-2.75, 8.0, 0), (0.0, 8.2, 0), (2.75, 8.0, 0), (-3.3, 5.2, 0.35), (3.3, 5.2, -0.35), (-1.45, 6.3, 0.05), (1.45, 6.3, -0.05)]
    ts, vs = [], []
    for i, (x, y, d) in enumerate(pl):
        ts.append(X.freie_tuer((x, y, 0), d, X.TUERFARBEN[i % 5], s=0.95)[1])
        vs.append(X.vertreter(pos=(x, y + 0.7, 0), drehung=d))
    if aktion != "alle":
        g = _gus(-0.75 if aktion == "angebot" else 0, 2.6, 0.35 if aktion == "angebot" else 0)
    rnd = random.Random(5)
    bl = []
    for i in range(30 if aktion == "alle" else 0):
        h = F.leer("prospekt")
        F.klotz("prospekt", (0, 0, 0), (0.20, 0.008, 0.27), (1, 1, 1, 1), bevel=0, eltern=h)
        F.klotz("prospekttuer", (0, -0.015, -0.02), (0.09, 0.006, 0.16), X.TUERFARBEN[i % 5], bevel=0, eltern=h)
        bl.append((h, rnd.uniform(-3, 3), rnd.uniform(0.5, 5), rnd.random()))
    if aktion == "angebot":
        v1 = X.vertreter(pos=(1.35, 2.9, 0), drehung=-0.4)
        vs.append(v1)
        t1, _ = X.freie_tuer((0.15, 1.6, 0), 0.1, X.TUERFARBEN[1], s=0.62)
    AUF = 0.4

    def posieren(t):
        ruhe(vs, t)
        for i, (a, v) in enumerate(zip(ts, vs)):
            w = B.weich(t, AUF + 0.07 * i, AUF + 0.07 * i + 0.12) if aktion == "alle" else 1.0
            a.rotation_euler.z = -1.9 * w
            v.wurzel.location.y = pl[i][1] + 0.7 - 1.25 * w
            if aktion == "alle":
                B.arm(v, 1, (0.5, -0.7, 0.5), (0.1, -0.5, 1.0), w)
                v.wurzel.location.z += 0.12 * abs(B.welle(t, 2, i)) * w
            else:
                blick(v, 0, 2.6, 0.9)
        for h, x, y, ph in bl:
            k = (0.5 * (t - AUF) + ph) % 1
            GG._zeigen(h, t > AUF + 0.2)
            h.location = (x + 0.3 * B.welle(t, 0.8, ph * 9), y, 7 - 7 * k)
            h.rotation_euler = (1.2 * B.welle(t, 0.9, ph * 7), B.welle(t, 0.6, ph * 5), ph * 6)
        if aktion == "still":
            ruhe([g], 0)
            B.blinzeln(g, t, 0.3, 1.1)
            g.kopf.rotation_euler.x += 0.05
        elif aktion == "angebot":
            ruhe([g], t)
            B.arm(g, 1, (0.35, -0.85, -0.25), (0.0, -0.9, 0.2))
            B.arm(g, 0, (0.3, 0, -1))
            B.reden(g, t, 0.5)
            blick(g, 1.35, 2.9, 0.7)
            blick(vs[-1], -0.6, 1.4, 0.8 * B.weich(t, 0.6, 0.8), -0.15)
            B.glotzen(vs[-1], 0.8 * B.weich(t, 0.8, 0.9))
    return Szene(*kam(0, -5.6, 3.9, 1.50, 35), posieren, 2.8, dict(auf=AUF) if aktion == "alle" else None)


def _lippe():
    wohnzimmer(sofa=False, fernseher=False)
    v = X.vertreter(pos=(0, 3.1, 0), ausdruck="traurig")
    for o in v.teile:
        if o.name.split(".")[0] in ("koffer", "koffergriff"):
            o.hide_render = o.hide_viewport = True
    tr = [F.kugel("traene", (0, 0, 0), 0.10, (0.40, 0.74, 1.0, 1), 2, v.kopf) for _ in (0, 1)]
    TR = 1.1

    def posieren(t):
        ruhe([v], t)
        for o in v.kopf.children:
            if o.name.split(".")[0] == "mund":
                o.rotation_euler.y = 0.12 * B.welle(t, 9)
        B.glotzen(v, 0.5 * B.weich(t, 0.3, 0.6))
        beide(v, (0.30, -0.75, -0.25), (-0.55, -0.5, 0.35), B.weich(t, 0.5, 0.8))
        for i, o in enumerate(tr):
            a = max(0.0, t - TR - 0.25 * i)
            o.hide_render = o.hide_viewport = a <= 0
            o.location = ((-0.36, 0.36)[i], -0.78, -0.12 - 0.4 * a)
            o.scale = (1, 1, 1.4)
    return Szene(*kam(0, -1.7, 3.6, 1.55, 36), posieren, 2.6, dict(traene=TR))


def _kauft():
    D.tag(seed=96)
    D.hausreihe(seed=7)
    v = X.vertreter(pos=(0, 3.2, 0), ausdruck="froh")
    st = F.leer("tuerstapel")
    rnd = random.Random(6)
    for i in range(16):
        h, _ = X.freie_tuer((0, 0, 0), 0, X.TUERFARBEN[i % 5], eltern=st, s=0.62)
        h.location = (rnd.uniform(-0.12, 0.12) - 1.45, rnd.uniform(-0.08, 0.08), 0.24 * i)
        h.rotation_euler = (0, PI / 2, rnd.uniform(-0.15, 0.15))
    g = _gus(-2.2, 5.0, 0.6)

    def posieren(t):
        ruhe([v, g], t)
        x = -1.0 + 0.75 * t
        v.wurzel.location.x = x
        v.wurzel.rotation_euler.z = 0.5
        B.gehen(v, t, 1.8, 1.0, arme=(False, False))
        B.arm(v, 0, (0.35, -0.05, 1.0), (0.05, 0, 1.0))
        B.arm(v, 1, (0.75, -0.2, 0.6), (0.3 + 0.4 * B.welle(t, 2), -0.1, 1.0))
        st.location = (x, 3.2, 4.75 + 0.05 * abs(B.welle(t, 1.8)))
        st.rotation_euler = (0, 0.03 * B.welle(t, 1.8), 0.1)
        B.arm(g, 1, (0.6, -0.2, 0.7), (0.3 * B.welle(t, 2), 0, 1.0))
        B.glotzen(g, 0.4)
    return Szene(*kam(0, -6.4, 4.5, 1.53, 34), posieren, 3.0)


def _haus(nah=False):
    """Riesiges Haus ohne eine einzige Tuer, oben Gus mit Sonnenbrille."""
    D.tag(seed=97)
    wand, ro = (0.99, 0.93, 0.80, 1), (0.98, 0.78, 0.24, 1)
    F.klotz("villa", (0, 10, 3.6), (4.6, 2.2, 3.6), wand, bevel=0.06)
    for sx in (-1, 1):
        F.klotz("fluegel", (sx * 4.2, 9.2, 2.6), (1.5, 2.2, 2.6), (0.98, 0.86, 0.70, 1), bevel=0.06)
        F.klotz("fluegeldach", (sx * 4.2, 9.2, 5.35), (1.7, 2.4, 0.2), ro, bevel=0.05)
    F.klotz("villadach", (0, 10, 7.35), (4.9, 2.5, 0.2), ro, bevel=0.05)
    for i in range(5):
        F.klotz("saeule", (-3.0 + i * 1.5, 7.6, 3.4), (0.17, 0.17, 3.4), (1, 1, 1, 1), bevel=0.05)
    F.klotz("gebaelk", (0, 7.6, 6.9), (3.5, 0.4, 0.22), (1, 1, 1, 1), bevel=0.04)
    for z in (2.0, 4.9):
        for i in range(4):
            x = -2.25 + i * 1.5
            F.klotz("villafenster", (x, 7.77, z), (0.44, 0.04, 0.70), (0.55, 0.82, 0.98, 1), bevel=0.02)
            F.klotz("fensterbrett", (x, 7.70, z - 0.76), (0.54, 0.10, 0.06), (1, 1, 1, 1), bevel=0.02)
    for sx in (-1, 1):
        F.klotz("hecke", (sx * 3.3, 5.6, 0.55), (1.3, 0.4, 0.55), (0.32, 0.66, 0.34, 1), bevel=0.15)
        F.kugel("heckenkugel", (sx * 1.9, 5.5, 1.45), 0.5, (0.36, 0.72, 0.36, 1), 3)
    g = None
    if not nah:
        g = _gus(0, 8.6, 0, 7.55)
        for sx in (-1, 1):
            F.klotz("sonnenbrille", (sx * 0.32, -0.84, 0.04), (0.28, 0.05, 0.19), (0.06, 0.06, 0.09, 1), bevel=0.05, eltern=g.kopf)
        F.klotz("sonnenbrille", (0, -0.84, 0.10), (0.12, 0.04, 0.04), (0.06, 0.06, 0.09, 1), bevel=0.01, eltern=g.kopf)
        for i in range(3):
            F.klotz("goldkette", ((i - 1) * 0.22, -0.37, 2.40 - 0.14 * (i == 1)), (0.11, 0.03, 0.05), (1.0, 0.80, 0.22, 1), bevel=0.02, eltern=g.wurzel, rot=(0, (0.5, 0, -0.5)[i], 0))
    rnd = random.Random(2)
    sc = [(F.klotz("geldschein", (0, 0, 0), (0.30, 0.012, 0.15), (0.50, 0.80, 0.50, 1), bevel=0), rnd.uniform(-4, 4), rnd.uniform(4, 7), rnd.random()) for _ in range(0 if nah else 34)]

    def posieren(t):
        if g:
            ruhe([g], t)
            B.verschraenken(g)
            g.kopf.rotation_euler.x += 0.10 * B.welle(t, 1.4) + 0.12
        for o, x, y, ph in sc:
            k = (0.3 * t + ph) % 1
            o.location = (x + 0.4 * B.welle(t, 0.7, ph * 9), y, 12 - 12 * k)
            o.rotation_euler = (1.3 * B.welle(t, 0.9, ph * 7), B.welle(t, 0.7, ph * 5), ph * 6)
    return Szene(*(kam(0, -4.6, 2.6, 1.60, 36) if nah else kam(0, -10.5, 5.6, 1.56, 32)), posieren, 2.8)


def _drin():
    """Gus klebt von innen an der Scheibe."""
    S._leer(D.TAGLICHT)
    D.sonne()
    wand = (0.99, 0.93, 0.80, 1)
    R.wand_mit_loechern(9, 9.0, 5.0, wand, [(0.0, 1.75, 5.2, 1.55)])
    F.klotz("zimmerwand", (0, 9.5, 4), (6, 0.1, 4), (0.94, 0.58, 0.50, 1), bevel=0, glut=0.35)
    for dx in (-1, 1):
        F.klotz("fensterrahmen", (dx * 1.62, 4.95, 3.48), (0.11, 0.16, 1.85), (1, 1, 1, 1), bevel=0.03)
    for z in (1.68, 5.28):
        F.klotz("fensterrahmen", (0, 4.95, z), (1.75, 0.18, 0.12), (1, 1, 1, 1), bevel=0.03)
    for i in range(3):
        F.klotz("glanz", (-0.9 + i * 0.22, 5.0, 4.4 - 0.1 * i), (0.05, 0.01, 0.55), (1, 1, 1, 1), bevel=0, rot=(0, 0.5, 0), glut=0.6)
    g = _gus(0, 6.1, 0)
    for i in range(3):
        F.klotz("goldkette", ((i - 1) * 0.22, -0.37, 2.40 - 0.14 * (i == 1)), (0.11, 0.03, 0.05), (1.0, 0.80, 0.22, 1), bevel=0.02, eltern=g.wurzel, rot=(0, (0.5, 0, -0.5)[i], 0))

    def posieren(t):
        ruhe([g], t)
        s = [max(0.0, B.welle(t, 2.2, i * PI)) for i in (0, 1)]
        for i in (0, 1):
            B.arm(g, i, (0.75, -0.55, 0.35), (0.1, -0.55 - 0.3 * s[i], 1.0))
        g.kopf.location.y -= 0.02
        B.bruellen(g, t, 0.5 + 0.5 * abs(B.welle(t, 1.0)))
        B.glotzen(g, 0.6)
        g.wurzel.location.x += 0.03 * B.welle(t, 4.4)
    return Szene(*kam(0, -2.4, 3.6, 1.56, 35), posieren, 2.6)


def tuer8(aktion="kuehl"):
    """kuehl    bei "auf" geht der Kuehlschrank auf, der Vertreter schaut raus
             (salesman)
    lasagne  bei "steigt" kommt er aus der Lasagne (salesman)
    paris    Keilerei vor dem Turm, kleine Tueren fliegen
    mond     dieselbe Keilerei auf dem Mond, alles langsamer
    aussicht der Vertreter zeigt auf die Erde, Gus schwebt (salesman)
    alle     bei "auf" kommt aus jeder Tuer ein Vertreter, Prospekte regnen
    still    Gus steht still, alle warten (gus)
    angebot  Gus haelt dem Vertreter eine Tuer hin (gus)
    lippe    Vertreter nah, Lippe zittert, ab "traene" weint er (salesman)
    kauft    er traegt alle Tueren davon und winkt
    haus     Villa ohne Tuer, Gus auf dem Dach, Geld regnet
    waende   dieselbe Villa nah, nur Waende
    drin     Gus haemmert von innen an die Scheibe (gus)"""
    return dict(kuehl=_kuehl, lasagne=_lasagne, paris=lambda: _kampf("paris"), mond=lambda: _kampf("mond"), aussicht=_aussicht,
                alle=lambda: _wald_mit_maennern("alle"), still=lambda: _wald_mit_maennern("still"), angebot=lambda: _wald_mit_maennern("angebot"),
                lippe=_lippe, kauft=_kauft, haus=_haus, waende=lambda: _haus(True), drin=_drin)[aktion]()
