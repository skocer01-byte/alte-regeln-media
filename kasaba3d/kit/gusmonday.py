"""Folge 4, neue Fassung: Gus gegen Monday und seine vierzig Kopien."""
import random
from regie import *
import formen, kueche as KU, gegner, gusgegen as GG, besprechung as BE, party

BLAU = (0.24, 0.48, 0.86, 1)


def _gus(x=0.0, y=3.2, d=0.0, helm=True, **kw):
    g = G.bauen(pos=(x, y, 0), tun="lurking", drehung=d)
    if helm:
        GG._helm(g)
    return g


def _schlips(g, band=False):
    """Krawatte fuer Gus, auf Wunsch mit Schluesselband."""
    h = F.leer("gusschlips", (0, -0.36, 2.62), g.wurzel)
    F.klotz("schlipsknoten", (0, 0, 0), (0.11, 0.05, 0.09), BLAU, bevel=0.03, eltern=h)
    F.klotz("schlipsband", (0, 0, -0.50), (0.13, 0.03, 0.44), BLAU, bevel=0.03, eltern=h)
    if band:
        for sx in (-1, 1):
            F.klotz("schluesselband", (sx * 0.20, -0.33, 2.28), (0.035, 0.02, 0.42), (0.95, 0.60, 0.15, 1), bevel=0.01, eltern=g.wurzel, rot=(0, sx * 0.42, 0))
        F.klotz("ausweis", (0.0, -0.41, 1.66), (0.19, 0.02, 0.14), (1, 1, 1, 1), bevel=0.02, eltern=g.wurzel)
    return h


def _liege():
    """Alle liegen in Liegestuehlen, vorn schleicht Monday vorbei."""
    D.tag(seed=70)
    D.hausreihe(seed=20)
    fs = []
    for i, n in enumerate(("nachbar", "opa", "nachbarin")):
        x = (i - 1) * 1.95
        st = F.leer("liege", (x, 3.1, 0))
        co = party.BUNT[i % 5]
        F.klotz("liegetuch", (0, -0.45, 0.72), (0.62, 0.85, 0.06), co, bevel=0.03, eltern=st, rot=(0.12, 0, 0))
        F.klotz("liegetuch", (0, 0.85, 1.45), (0.62, 0.06, 0.95), co, bevel=0.03, eltern=st, rot=(-0.55, 0, 0))
        for sx in (-1, 1):
            F.klotz("liegeholz", (sx * 0.66, 0, 0.45), (0.05, 1.2, 0.05), R.HOLZ_HELL, bevel=0.01, eltern=st, rot=(0.35, 0, 0))
        f = P(n, x, 3.1, 0, "froh")
        F.klotz("sonnenbrille", (0, -0.78, 0.10), (0.62, 0.06, 0.17), (0.06, 0.06, 0.09, 1), bevel=0.04, eltern=f.kopf)
        fs.append(f)
    m = leute.monday(pos=(0, 0.6, 0), drehung=0.9)

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            B.sitzen(f, 0.80)
            f.wurzel.rotation_euler.x -= 0.32
            beide(f, (0.55, 0.15, 0.9), (-0.7, 0.3, 0.45))
            f.kopf.rotation_euler.x += 0.12
        m.zuruecksetzen()
        # Drei lange Schleichschritte, dann Blick zu uns
        s = t * 1.1
        m.wurzel.location.x = -4.2 + 2.3 * (int(s) + B.weich(s % 1, 0.1, 0.6))
        m.wurzel.rotation_euler.x += 0.22
        B.gehen(m, s, 0.5, 1.2, 1.0, arme=(False, False))
        beide(m, (0.25, -0.7, 0.1), (-0.1, -0.3, -1.0))
        blick(m, 0, -8, 0.8 * (1 if (s % 1) > 0.6 else 0.2))
    return Szene(*kam(0, -7.0, 4.4, 1.46, 35), posieren, 3.2)


def _achsel():
    D.tag(seed=71)
    D.hausreihe(seed=21)
    fs = [P("nachbar2", -1.15, 3.0, 0.35, "platt"), P("tante", 1.15, 3.1, -0.35, "platt")]
    for f in fs:
        w = F.leer("armuhr", (0, -0.02, -0.55), f.ellenbogen[1])
        F.klotz("armuhr", (0, -0.26, 0), (0.18, 0.05, 0.18), (1.0, 0.82, 0.26, 1), bevel=0.04, eltern=w)

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            w = an_aus(t, 0.3 + 0.35 * i, 1.6 + 0.2 * i)
            zucken(f, w)
            f.wurzel.location.z += 0.12 * w
            B.kopf_drehen(f, (0.3, -0.3)[i] * w)
            f.kopf.rotation_euler.y += (0.22, -0.22)[i] * w
    return Szene(*kam(0, -4.8, 3.8, 1.49, 35), posieren, 2.4)


def _essen():
    """Sandwiches fliegen in offene Muender, jeder springt danach auf."""
    D.tag(seed=72)
    D.hausreihe(seed=22)
    ns = ("nachbar", "nachbarin", "nachbar2", "opa", "tante")
    fs = [P(n, (-2.0, 0.0, 2.0, -1.05, 1.05)[i], (3.6, 3.0, 3.6, 6.2, 6.2)[i], 0, "platt", hemd=leute.BEIGE) for i, n in enumerate(ns)]
    bunt = [P(n + "", (-2.0, 0.0, 2.0, -1.05, 1.05)[i], (3.6, 3.0, 3.6, 6.2, 6.2)[i], 0, "froh") for i, n in enumerate(ns)]
    sw = [S.sandwich((0, 0, 0), s=1.5) for _ in ns]
    T0 = [0.35 + 0.28 * i for i in (1, 0, 2, 3, 4)]

    def posieren(t):
        ruhe(fs, t)
        ruhe(bunt, t)
        for i in range(5):
            r = t - T0[i]
            frei = r > 0.45
            GG._zeigen(fs[i].wurzel, not frei)
            GG._zeigen(bunt[i].wurzel, frei)
            f = bunt[i] if frei else fs[i]
            B.bruellen(f, 0, B.weich(r, 0.0, 0.15))
            if frei:
                jubeln(f, t, 1.0, 2.2)
            else:
                B.glotzen(f, B.weich(r, 0, 0.1))
            k = max(0.0, min(1.0, r / 0.45))
            p = fs[i].wurzel.location + B.Vector((0, -1.0, 2.9))
            start = B.Vector((0.4 * (-1) ** i, -7.0, 4.2))
            sw[i].location = start.lerp(p, k) + B.Vector((0, 0, 1.3 * math.sin(PI * k)))
            sw[i].rotation_euler = (8 * k, 3 * k, 0)
            GG._zeigen(sw[i], 0 < r < 0.45)
    return Szene(*kam(0, -7.4, 4.9, 1.43, 35), posieren, 2.8, dict(erster=min(T0) + 0.45))


def _sieg():
    """Alle tragen Gus auf den Schultern und jubeln (gus)."""
    D.tag(seed=73)
    D.hausreihe(seed=23)
    fs = [P("nachbar", -0.62, 3.9, 0, "froh"), P("nachbar2", 0.62, 3.9, 0, "froh"), P("nachbarin", -2.2, 3.5, 0.3, "froh"), P("tante", 2.2, 3.5, -0.3, "froh"),
          P("opa", -1.9, 6.4, 0.2, "froh"), P("mom", 1.9, 6.4, -0.2, "froh")]
    g = _gus(0, 3.9)
    _schlips(g)
    rnd = random.Random(3)
    kf = [(F.klotz("konfetti", (0, 0, 0), (0.07, 0.01, 0.05), party.BUNT[i % 5], bevel=0), rnd.uniform(-3.4, 3.4), rnd.uniform(1.5, 6), rnd.random()) for i in range(70)]

    def posieren(t):
        ruhe(fs, t)
        hz = 1.9
        hoch = 0.35 * abs(B.welle(t, hz / 2))
        for i, f in enumerate(fs):
            f.wurzel.location.z += hoch if i < 2 else 0
            if i >= 2:
                jubeln(f, t + 0.13 * i, 1.0, 2.0)
            else:
                beide(f, (0.15, -0.1, 1.0), (0, 0, 1))
                B.bruellen(f, 0, 0.5)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        B.sitzen(g, 0.3)
        g.wurzel.location.z += 3.75 + 1.25 * hoch
        beide(g, (0.55, -0.1, 1.0), (0.3 * B.welle(t, 2.2), 0, 1.0))
        B.bruellen(g, t, 0.9)
        for o, x, y, ph in kf:
            k = (t * 0.35 + ph) % 1
            o.location = (x + 0.2 * B.welle(t, 1, ph * 9), y, 9 - 9 * k)
            o.rotation_euler = (t * 5 + ph * 9, t * 4, 0)
    return Szene(*kam(0, -7.6, 4.8, 1.53, 34), posieren, 3.0)


def strasse4(aktion="liege"):
    """liege   alle im Liegestuhl, vorn schleicht Monday
    achsel  zwei Leute zucken nacheinander mit den Schultern
    essen   Sandwiches fliegen in Muender, jeder wird bunt und springt, das
            erste landet bei "erster"
    sieg    Gus auf den Schultern, Konfetti (gus)"""
    return dict(liege=_liege, achsel=_achsel, essen=_essen, sieg=_sieg)[aktion]()


# ------------------------------------------------------------ Besprechung
def _mondays(orte, s=1.0):
    fs = []
    for x, y, d, *z in orte:
        z = z[0] if z else 0
        if z:
            F.klotz("stufe", (x, y + 0.1, z / 2), (0.9, 0.55, z / 2), (0.62, 0.48, 0.34, 1), bevel=0)
        m = leute.monday(pos=(x, y, z), drehung=d)
        if s != 1.0:
            m.wurzel.scale = [q * s for q in m.wurzel.scale]
            m.grundstellung()
        fs.append(m)
    F.ALLE["monday"] = fs[len(fs) // 2]
    return fs


def _handy_klein(text):
    return X.handy((0, 0, 0), s=0.8, anzeige=text)


def monday4(aktion="laptop"):
    """laptop     bei "wirft" fliegt der Laptop weg, bei "neu" hat Monday schon
               den naechsten (gus, monday)
    kalender   Gus kaut den Kalender, bei "klingelt" kommt das Handy mit dem
               neuen Termin (gus)
    kopierer   Gus und Monday fallen als Staubwolke hinein ("rein"), ab "raus"
               kommen Mondays heraus
    vierzig    vierzig Mondays laecheln und neigen gleichzeitig den Kopf
               (monday), bei "winkt" winken alle
    krawatte   bei "zu" zieht sich die Krawatte zu, Gus bruellt (gus)
    bauch      bei "knurrt" wackelt Gus' Bauch, alle schauen hin
    sandwich   bei "hoch" hebt Gus ein Sandwich ins Licht (gus)
    zu         bei "zu" klappen alle Laptops gleichzeitig zu
    schlips    Gus allein, Krawatte und Schluesselband, richtet sie bei
               "richtet" und laechelt ploetzlich (gus)
    team       Gus steht grinsend vor dem Stuhlkreis und winkt (gus)"""
    BE._raum()
    M = None
    k = kam(0, -6.0, 3.9, 1.49, 35)
    if aktion == "laptop":
        g, m = _gus(-1.35, 3.0, 0.6), leute.monday(pos=(1.35, 3.3, 0), drehung=-0.4)
        l1, l2 = S.laptop((0, 0, 0), s=1.0)[0], S.laptop((0, -1.0, 1.95), m.wurzel, 0.95)[0]
        l2.rotation_euler.z = PI
        WI, NE = 0.6, 1.3
        M = dict(wirft=WI, neu=NE)

        def posieren(t):
            ruhe([g, m], t)
            r = t - WI
            aus = B.weich(t, 0.1, WI - 0.1) * (1 - B.weich(r, -0.05, 0.05))
            beide(g, (0.35, 0.3, 1.0), (-0.1, 0.2, 1.0), aus)
            beide(g, (0.1, -1.0, 0.3), w=an_aus(r, -0.05, 0.4))
            B.bruellen(g, t, 0.9)
            a = max(0.0, r)
            q = (hand(g, 0) + hand(g, 1)) / 2
            l1.location = q if r < 0 else B.Vector((-0.9 + 1.0 * a, 1.6 - 9 * a, 3.6 + 2.5 * a - 3 * a * a))
            l1.rotation_euler = (7 * a, 4 * a, PI)
            GG._zeigen(l1, a < 0.9)
            n = B.weich(t, NE, NE + 0.08)
            GG._zeigen(l2, n > 0)
            l2.location.z = 1.95 + 0.25 * math.exp(-max(0, t - NE) * 8) * math.sin(max(0, t - NE) * 24)
            beide(m, (0.3, -0.5, -0.8), (-0.05, -1.0, 0.1), n)
            B.glotzen(g, B.weich(t, NE + 0.2, NE + 0.3))
    elif aktion == "kalender":
        g = _gus(0, 3.0, 0.05)
        ka = F.leer("kalender", (0.12, -1.02, -0.38), g.kopf, rot=(0.5, 0.15, 0))
        for i in range(4):
            F.klotz("kalenderblatt", (0.03 * i, -0.03 * i, -0.10), (0.44, 0.01, 0.48), (1, 1, 1, 1), bevel=0, eltern=ka, rot=(0, 0.14 * (i - 1.5), 0))
        F.klotz("kalenderkopf", (0.10, -0.13, 0.28), (0.44, 0.012, 0.11), (0.92, 0.22, 0.24, 1), bevel=0, eltern=ka)
        for i in range(12):
            F.klotz("kalendertag", (-0.16 + 0.17 * (i % 4), -0.125, 0.04 - 0.17 * (i // 4)), (0.05, 0.008, 0.05), (0.60, 0.66, 0.76, 1), bevel=0, eltern=ka)
        h, kl = _handy_klein("MEETING")
        KL = 1.1
        M = dict(klingelt=KL)

        def posieren(t):
            ruhe([g], t)
            n = B.weich(t, KL, KL + 0.15)
            f = max(0.05, 1 - 0.5 * t)
            ka.scale = (1, 1, f)
            GG._zeigen(ka, t < KL + 0.3)
            B.reden(g, t * 1.3, 1.0 * (1 - n))
            beide(g, (0.45, -0.7, -0.15), (-0.5, -0.5, 0.9), 1 - n)
            B.arm(g, 1, (0.55, -0.65, -0.15), (-0.1, -0.6, 1.0), n)
            h.location = hand(g, 1) + B.Vector((0.05, -0.12, 0.45)) if n > 0 else B.Vector((0, 0, -9))
            kl(t, 1)
            blick(g, 1.2, 1.4, 0.7 * n, 0)
            B.glotzen(g, 0.7 * n)
            B.bruellen(g, t, B.weich(t, KL + 0.5, KL + 0.6))
        k = kam(0, -3.6, 3.7, 1.51, 36)
    elif aktion == "kopierer":
        gr = (0.90, 0.90, 0.88, 1)
        F.klotz("kopierer", (0, 5.0, 1.5), (1.35, 1.2, 1.5), gr, bevel=0.12)
        F.klotz("kopiererglas", (0, 5.0, 3.02), (1.1, 0.95, 0.04), (0.50, 0.92, 0.70, 1), bevel=0.02, glut=1.2)
        dk = F.leer("kopiererdeckel", (0, 6.15, 3.05))
        F.klotz("kopiererdeckel", (0, -1.15, 0.10), (1.3, 1.15, 0.10), (0.42, 0.44, 0.52, 1), bevel=0.05, eltern=dk)
        F.klotz("kopiererschlitz", (0, 3.79, 1.5), (0.95, 0.03, 0.62), (0.08, 0.08, 0.12, 1), bevel=0.03)
        for i, co in enumerate(((0.28, 0.78, 0.40, 1), (0.92, 0.22, 0.24, 1))):
            F.kugel("kopiererknopf", (0.55 + 0.35 * i, 3.80, 2.55), 0.12, co, 3).scale.y = 0.4
        li = R.lichtquelle((0, 5.0, 4.2), 0, (0.55, 1.0, 0.75))
        g, m = _gus(-1.6, 3.4, 0.9), leute.monday(pos=(1.6, 3.4, 0), drehung=-0.9)
        _, wirbeln = G.keilerei(pos=(0, 2.6, 0), groesse=1.15, seed=5, gegner=(F.HAUT["hell"], leute.BEIGE))
        wolke = [o for o in bpy.data.objects if o.name.split(".")[0] in ("staub", "glied")]
        huelle = F.leer("wolkenhalter")
        for o in {(o.parent or o) for o in wolke}:
            if o.parent is None:
                o.parent = huelle
        ZU, REIN, RAUS = 0.35, 0.95, 1.45
        n_ = 8
        orte = [((-1) ** i * (0.75 + 0.62 * (i // 2)), 2.9 - 0.75 * (i // 2)) for i in range(n_)]
        ko = [leute.monday(pos=(0, 3.6, 0), drehung=0) for _ in range(n_)]
        M = dict(rein=REIN, raus=RAUS)

        def posieren(t):
            ruhe([g, m], t)
            a = B.weich(t, 0, ZU)
            g.wurzel.location.x += 1.1 * a
            m.wurzel.location.x -= 1.1 * a
            B.bruellen(g, t, 1)
            GG._zeigen(g.wurzel, t < ZU)
            GG._zeigen(m.wurzel, t < ZU)
            wirbeln(t)
            f = B.weich(t, REIN - 0.35, REIN)
            huelle.location = (0, 2.4 * f, 3.4 * f + 1.2 * math.sin(PI * f))
            for o in wolke:
                o.hide_render = o.hide_viewport = not ZU <= t < REIN
            d = B.weich(t, REIN, REIN + 0.1)
            dk.rotation_euler.x = -1.3 * (1 - d)
            bl = max(0.0, math.sin((t - REIN) * 14)) * (t > REIN)
            li.data.energy = 260 * bl
            for i, q in enumerate(ko):
                q.zuruecksetzen()
                B.leben(q, t, 0)
                r = t - RAUS - 0.16 * i
                w = B.weich(r, 0, 0.35)
                GG._zeigen(q.wurzel, r > 0)
                s = 0.25 + 0.55 * w
                q.wurzel.scale = [c * s for c in q.wurzel.scale]
                q.wurzel.location.x = orte[i][0] * w
                q.wurzel.location.y = B.misch(3.7, orte[i][1], w)
                q.wurzel.location.z += 0.5 * (1 - w) + 0.5 * math.sin(PI * w)
                B.arm(q, 1, (0.8, -0.2, 0.5), (0.3 + 0.3 * B.welle(t, 2), -0.1, 1.0), w)
        k = kam(0, -7.2, 4.5, 1.45, 35)
    elif aktion == "vierzig":
        orte = [((j - (2 + r % 2 * 0.5)) * 1.08, 2.4 + r * 0.95, 0, r * 0.52) for r in range(8) for j in range(5 + r % 2)][:40]
        fs = _mondays(orte, 0.70)
        WIN = 1.3
        M = dict(winkt=WIN)

        def posieren(t):
            for f in fs:
                f.zuruecksetzen()
                B.blinzeln(f, t, 0, 1.7)
                w = B.weich(t, 0.4, 0.5) - 2 * B.weich(t, 0.9, 1.0) + B.weich(t, WIN, WIN + 0.1)
                f.kopf.rotation_euler.y += 0.20 * w
                B.reden(f, t, 0.9)
                B.arm(f, 1, (0.55, -0.3, 0.9), (0.35 * B.welle(t, 2), -0.1, 1.0), B.weich(t, WIN, WIN + 0.1))
        k = kam(0, -6.2, 4.6, 1.49, 35)
    elif aktion in ("krawatte", "bauch", "sandwich"):
        g = _gus(0, 2.7)
        fs = _mondays([(-1.75, 3.6, 0.55), (1.75, 3.6, -0.55), (-2.3, 5.6, 0.3), (-0.85, 5.9, 0.1), (0.85, 5.9, -0.1), (2.3, 5.6, -0.3)])
        sl = _schlips(g)
        sw = S.sandwich((0, 0, 0), s=1.7)
        GG._zeigen(sw, aktion == "sandwich")
        li = R.lichtquelle((0, 1.6, 6.4), 0, (1.0, 0.92, 0.60))
        ZU, KN, HO = 0.8, 0.5, 0.5
        M = dict(krawatte=dict(zu=ZU), bauch=dict(knurrt=KN), sandwich=dict(hoch=HO))[aktion]
        bauch = [o for o in g.teile if o.name.split(".")[0] == "torso"]
        bs = [o.scale.copy() for o in bauch]

        def posieren(t):
            ruhe([g] + fs, t)
            w = B.weich(t, ZU, ZU + 0.1) if aktion == "krawatte" else 1.0
            sl.location.z = 2.30 + 0.32 * w
            if aktion == "krawatte":
                B.arm_zu(fs[0], 1, (0, 2.3, 2.5))
                B.arm_zu(fs[1], 0, (0, 2.3, 2.5))
                g.kopf.scale = [q * (1 + 0.10 * w) for q in (1, 1, 1)]
                B.bruellen(g, t, 1)
                beide(g, (0.9, -0.3, 0.5 + 0.4 * B.welle(t, 4)), (0.3, -0.3, 1.0))
                B.glotzen(g, w)
            elif aktion == "bauch":
                an = an_aus(t, KN, KN + 1.0, 0.05)
                for o, s in zip(bauch, bs):
                    o.scale = (s.x * (1 + 0.16 * an * abs(B.welle(t, 7))), s.y * (1 + 0.35 * an * abs(B.welle(t, 5))), s.z)
                for f in fs:
                    blick(f, 0, 2.7, 0.85 * B.weich(t, KN + 0.1, KN + 0.2), -0.30 * B.weich(t, KN + 0.1, KN + 0.2))
                g.kopf.rotation_euler.x += 0.38 * B.weich(t, KN + 0.2, KN + 0.35)
                B.glotzen(g, 0.5 * an)
            else:
                w = B.weich(t, HO, HO + 0.2)
                B.arm(g, 1, (0.45, -0.25, 1.0), (-0.20, -0.1, 1.0), w)
                sw.location = hand(g, 1) + B.Vector((0, 0, 0.25))
                sw.rotation_euler = (0, 0, t * 1.2)
                li.data.energy = 420 * w
                B.bruellen(g, t, 0.6 * w)
                for f in fs:
                    blick(f, 0.3, 2.5, 0.8 * w, 0.20 * w)
                    f.wurzel.location.y += 0.5 * w
                    beide(f, (0.7, -0.4, 0.5), (-0.5, -0.3, 1.0), w)
        k = kam(0, -4.6, 4.1, 1.50, 35)
    elif aktion == "zu":
        orte = [((j - 1.5 - 0.0) * 1.5, 2.8 + r * 1.9, 0, r * 1.0) for r in range(3) for j in range(4)]
        fs = _mondays(orte)
        la = []
        for f in fs:
            l, d = S.laptop((0, -1.05, 1.98), f.wurzel, 0.72, offen=1.9)
            l.rotation_euler.z = PI
            la.append(d)
        ZU = 0.7
        M = dict(zu=ZU)

        def posieren(t):
            z = B.weich(t, ZU, ZU + 0.08)
            for f, d in zip(fs, la):
                f.zuruecksetzen()
                B.blinzeln(f, t, 0, 1.9)
                beide(f, (0.3, -0.45, -0.85), (-0.05, -1.0, 0.1))
                d.rotation_euler.x = -1.9 * (1 - z)
                f.wurzel.location.z += 0.10 * math.exp(-max(0, t - ZU) * 8) * math.sin(max(0, t - ZU) * 20)
                ab = max(0.0, t - ZU - 0.7)
                f.wurzel.rotation_euler.z += 1.5 * B.weich(ab, 0, 0.1)
                f.wurzel.location.x += 4.0 * ab
                B.gehen(f, t, 2.2, 1.0 if ab > 0 else 0, arme=(False, False))
        k = kam(0, -5.8, 4.8, 1.45, 35)
    else:
        kw = dict(G.AUSSEHEN, ausdruck="grins")
        team = aktion == "team"
        g1 = _gus(0, 2.7, helm=False)
        g2 = F.figur(name="gus", pos=(-0.9 if team else 0, 2.7, 0), drehung=0.1 if team else 0, **kw)
        s1, s2 = _schlips(g1, True), _schlips(g2, True)
        fs = []
        if team:
            for i, n in enumerate(("nachbar", "opa", "nachbarin", "tante")):
                x, y = -2.7 + i * 1.8, 5.9 + 0.5 * (i in (1, 2))
                BE.stuhl(x, y)
                fs.append(P(n, x, y, 0, "platt"))
        RI = 0.9
        M = None if team else dict(richtet=RI)

        def posieren(t):
            ruhe([g1, g2] + fs, t)
            n = team or t > RI + 0.35
            GG._zeigen(g1.wurzel, not n)
            GG._zeigen(g2.wurzel, n)
            for f in fs:
                B.sitzen(f, 0.9)
                f.kopf.rotation_euler.x += 0.25
            z = an_aus(t, RI - 0.2, RI + 0.6)
            for g in (g1, g2):
                if team:
                    B.arm(g, 1, (0.8, -0.2, 0.5), (0.3 + 0.4 * B.welle(t, 2), -0.1, 1.0))
                else:
                    beide(g, (0.25, -0.65, -0.35), (-0.75, -0.5, 0.55), z)
                    g.kopf.rotation_euler.y += 0.10 * B.welle(t, 3) * z
            B.glotzen(g2, 0.3 if not team else 0)
        if not team:
            k = kam(0, -3.2, 3.8, 1.50, 36)
    return Szene(*k, posieren, 3.0, M)
