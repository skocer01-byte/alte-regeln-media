"""Folge 15: glaub nie dem Internet. Das ganze Internet ist eine Gans."""
import random
from regie import *
import formen, party, lava, geburtstag, klasse, wahl, besprechung
from gans import Gans

HAUT_GUS = F.HAUT[G.AUSSEHEN["haut"]]


def _fass(g):
    """Gus im Holzfass mit Traegern, ohne Hose, der linke Schuh fehlt."""
    for o in g.teile:
        n = o.name.split(".")[0]
        if n == "bein":
            o.data.materials[0] = F.mat("gusbein", HAUT_GUS)
    links = [o for o in g.hueften[0].children_recursive if o.name.startswith("schuh")]
    for o in links:
        o.data.materials[0] = F.mat("gusfuss", HAUT_GUS)
    w = g.wurzel
    t = []
    for i in range(14):
        a = i * math.tau / 14
        t.append(F.klotz("fassdaube", (0.72 * math.cos(a), 0.60 * math.sin(a), 1.45), (0.17, 0.05, 0.72), L.streu((0.62, 0.40, 0.22, 1), random.Random(i)), bevel=0.02, eltern=w, rot=(0, 0, a + PI / 2)))
        for z in (0.95, 1.95):
            t.append(F.klotz("fassreif", (0.765 * math.cos(a), 0.645 * math.sin(a), z), (0.18, 0.03, 0.07), (0.42, 0.44, 0.50, 1), bevel=0.01, eltern=w, rot=(0, 0, a + PI / 2)))
    for sx in (-1, 1):
        t.append(F.klotz("fasstraeger", (sx * 0.33, -0.36, 2.42), (0.07, 0.03, 0.40), (0.42, 0.28, 0.18, 1), bevel=0.01, eltern=w))
        t.append(F.klotz("fasstraeger", (sx * 0.33, 0.0, 2.76), (0.07, 0.38, 0.03), (0.42, 0.28, 0.18, 1), bevel=0.01, eltern=w))
    g.teile.extend(t)
    return g


def _mayo(g):
    """Weisser Schnauzer aus Mayonnaise ueber dem echten, und Kleckse."""
    c = (0.99, 0.97, 0.88, 1)
    t = [F.kugel("mayo", (sx * (0.10 + 0.13 * i), -0.80, -0.20 - 0.05 * i * i * 0.5), 0.13 - 0.015 * i, c, 2, g.kopf) for sx in (-1, 1) for i in range(4)]
    t += [F.kugel("mayo", p, r, c, 2, g.kopf) for p, r in (((0.5, -0.68, 0.25), 0.09), ((-0.55, -0.68, -0.45), 0.10), ((0.2, -0.3, 0.68), 0.16))]
    g.teile.extend(t)


def _briefkasten(x=1.2, y=3.4, s=1.0):
    blau = (0.20, 0.42, 0.84, 1)
    h = F.leer("briefkasten", (x, y, 0))
    h.scale = (s,) * 3
    F.klotz("bkfuss", (0, 0, 0.25), (0.62, 0.52, 0.25), (0.16, 0.20, 0.30, 1), bevel=0.04, eltern=h)
    F.klotz("bkkasten", (0, 0, 1.75), (0.95, 0.70, 1.30), blau, bevel=0.16, seg=4, eltern=h)
    F.klotz("bkschlitz", (0, -0.70, 2.25), (0.72, 0.03, 0.30), (0.04, 0.05, 0.10, 1), bevel=0.05, eltern=h)
    kl = F.klotz("bkklappe", (0, -0.78, 2.60), (0.78, 0.04, 0.10), (0.84, 0.86, 0.92, 1), bevel=0.02, eltern=h)
    F.klotz("bkschild", (0, -0.71, 1.35), (0.70, 0.02, 0.26), (1, 1, 1, 1), bevel=0.03, eltern=h)
    formen.text("INTERNET", (0, -0.75, 1.35), 0.27, blau, h)
    return h


def _hose(eltern=None, c=None):
    c = c or G.AUSSEHEN["hose"]
    h = F.leer("hose", (0, 0, 0), eltern)
    F.klotz("hosenbund", (0, 0, 0.55), (0.50, 0.30, 0.20), c, bevel=0.05, eltern=h)
    for sx in (-1, 1):
        F.klotz("hosenbein", (sx * 0.27, 0, -0.08), (0.23, 0.28, 0.55), c, bevel=0.05, eltern=h)
    return h


def _boot(eltern=None, loc=(0, 0, 0), s=1.0):
    """Spielzeugboot, ein Bug nach -x, rund 2 lang bei s=1."""
    h = F.leer("boot", loc, eltern)
    h.scale = (s,) * 3
    formen.prisma("rumpf", [(-1.1, 0), (-0.6, -0.42), (0.9, -0.42), (0.9, 0.42), (-0.6, 0.42)], 0.0, 0.42, (0.90, 0.24, 0.22, 1), h, 0.05)
    formen.prisma("deck", [(-1.0, 0), (-0.55, -0.36), (0.84, -0.36), (0.84, 0.36), (-0.55, 0.36)], 0.42, 0.47, R.HOLZ_HELL, h, 0.01)
    F.klotz("kajuete", (0.25, 0, 0.70), (0.38, 0.26, 0.24), (1, 1, 1, 1), bevel=0.05, eltern=h)
    for x in (0.08, 0.42):
        F.klotz("bullauge", (x, -0.27, 0.73), (0.10, 0.02, 0.10), (0.30, 0.66, 0.96, 1), bevel=0.03, eltern=h)
    F.klotz("schornstein", (0.30, 0, 1.12), (0.12, 0.12, 0.22), (1.0, 0.78, 0.22, 1), bevel=0.03, eltern=h)
    F.klotz("mast", (-0.35, 0, 0.95), (0.025, 0.025, 0.50), R.HOLZ, bevel=0, eltern=h)
    F.klotz("wimpel", (-0.17, 0, 1.33), (0.17, 0.01, 0.10), (0.24, 0.56, 0.92, 1), bevel=0, eltern=h)
    return h


def _anzeige(eltern, art, s=1.0):
    """Werbung auf einem Bildschirm, 1.6 breit und 2.4 hoch, nach -y."""
    if art == "boot":
        F.klotz("werbung", (0, 0, 0), (0.80 * s, 0.01, 1.20 * s), (0.50, 0.86, 1.0, 1), bevel=0, eltern=eltern, glut=0.5)
        F.klotz("werbewasser", (0, -0.015, -0.35 * s), (0.80 * s, 0.005, 0.28 * s), (0.10, 0.42, 0.86, 1), bevel=0, eltern=eltern)
        b = _boot(eltern, (0, -0.10, -0.34 * s), 0.46 * s)
        b.scale.y = 0.08
        formen.text("FREE", (0, -0.03, 0.88 * s), 0.52 * s, (0.90, 0.14, 0.20, 1), eltern)
        formen.text("BOAT!", (0, -0.03, 0.52 * s), 0.46 * s, (0.90, 0.14, 0.20, 1), eltern)
        kn = F.klotz("knopf", (0, -0.03, -0.90 * s), (0.58 * s, 0.03, 0.17 * s), (0.20, 0.78, 0.34, 1), bevel=0.05 * s, eltern=eltern)
        formen.text("YES!", (0, -0.075, -0.90 * s), 0.27 * s, (1, 1, 1, 1), eltern)
        return kn
    F.klotz("werbung", (0, 0, 0), (0.80 * s, 0.01, 1.20 * s), (1.0, 0.86, 0.36, 1), bevel=0, eltern=eltern, glut=0.4)
    formen.text("1 WEIRD", (0, -0.03, 0.92 * s), 0.34 * s, (0.86, 0.12, 0.18, 1), eltern)
    formen.text("TRICK", (0, -0.03, 0.60 * s), 0.38 * s, (0.86, 0.12, 0.18, 1), eltern)
    F.klotz("kopfbild", (0, -0.03, -0.20 * s), (0.46 * s, 0.01, 0.44 * s), HAUT_GUS, bevel=0.03, eltern=eltern)
    for sx in (-1, 1):
        F.klotz("bildauge", (sx * 0.2 * s, -0.05, -0.02 * s), (0.10 * s, 0.01, 0.10 * s), (1, 1, 1, 1), bevel=0.01, eltern=eltern)
        F.klotz("bildpupille", (sx * 0.2 * s, -0.065, -0.02 * s), (0.05 * s, 0.01, 0.05 * s), (0.05, 0.05, 0.07, 1), bevel=0.01, eltern=eltern)
    for z in (-0.24, -0.38):
        F.klotz("bildbart", (0, -0.06, z * s), (0.34 * s, 0.01, 0.055 * s), G.AUSSEHEN["schnauzer"], bevel=0.01, eltern=eltern)
    formen.text("x2", (0, -0.03, -0.90 * s), 0.42 * s, (0.86, 0.12, 0.18, 1), eltern)


# ------------------------------------------------------------ Strasse
def strasse15(aktion="fass"):
    """fass     Gus im Holzfass schaut gluecklich in den Himmel
    hose     Gus steht schon im Fass, bei "weg" verschwindet die Hose im
             Briefkasten
    stopfen  bei "tuer", "sofa" und "schuh" fliegen Tuer, Sofa und Schuh hinein
    allein   weit weg, Gus allein im Fass mit Mayonnaise, eine Grille huepft
    like     Kevin lehnt neben Gus, bei "daumen" Daumen hoch (kevin)
    luft     alle holen Luft, bis "luft" ist voll
    gans     die Gans stolziert in Gus' Hose vorbei, Zeitlupe
    schiff   ab "kommt" wirft ein riesiges Schiff Schatten, Gus breitet die
             Arme aus
    finger   das Boot steht auf Gus' Finger, es ist winzig
    ducken   bei "duck" werfen sich alle hin"""
    D.tag(seed=40)
    D.hausreihe(seed=10)
    M = None
    if aktion in ("fass", "allein", "schiff", "like", "finger"):
        g = _fass(G.bauen(pos=(0, 2.8, 0), tun="lurking", drehung=0))
        k = kam(0, -4.2, 3.5, 1.50, 35)
        kv = schiff = gr = bo = None
        if aktion in ("allein", "like", "schiff", "finger"):
            _mayo(g)
        if aktion == "allein":
            g.wurzel.location = (0.3, 6.6, 0)
            g.grundstellung()
            gr = F.leer("grille")
            F.klotz("grille", (0, 0, 0.10), (0.20, 0.09, 0.09), (0.24, 0.52, 0.22, 1), bevel=0.03, eltern=gr)
            F.klotz("grillenkopf", (-0.22, 0, 0.16), (0.07, 0.07, 0.07), (0.24, 0.52, 0.22, 1), bevel=0.02, eltern=gr)
            for sy in (-1, 1):
                F.klotz("grillenbein", (0.12, sy * 0.10, 0.20), (0.03, 0.02, 0.15), (0.20, 0.44, 0.18, 1), bevel=0.01, eltern=gr, rot=(0, 0.5, 0))
            k = kam(0, -12.0, 4.6, 1.49, 36)
        if aktion == "like":
            g.wurzel.location = (-0.95, 3.0, 0)
            g.grundstellung()
            kv = K.bauen((1.25, 3.1, 0))
            dau = F.klotz("daumen", (0, -0.24, -0.66), (0.055, 0.14, 0.06), (0.16, 0.10, 0.24, 1), bevel=0.02, eltern=kv.ellenbogen[1])
            k = kam(0.1, -4.4, 3.6, 1.50, 35)
            M = dict(daumen=0.6)
        if aktion == "schiff":
            sonne = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
            ri = sonne[0].rotation_euler.to_matrix() @ B.Vector((0, 0, 1))
            schiff = _boot(None, (0, 0, 0), 8.0)
            M = dict(kommt=0.4)
            k = kam(0, -6.4, 3.9, 1.49, 34)
        if aktion == "finger":
            bo = _boot(None, s=0.24)
            k = kam(0.45, -2.9, 3.3, 1.52, 36)

        def posieren(t):
            g.zuruecksetzen()
            B.leben(g, t, 0.3)
            for o in g.kopf.children:            # er schimpft ausnahmsweise nicht
                if o.name.startswith("braue"):
                    o.rotation_euler.y = 0
            if aktion in ("fass", "allein"):
                g.kopf.rotation_euler.x -= 0.36
                beide(g, (0.35, -0.55, -0.55), (-0.75, -0.5, 0.45))
                g.wurzel.rotation_euler.y += 0.05 * B.welle(t, 0.5)
            if gr:
                h = abs(math.sin(PI * ((t * 0.9) % 1))) * ((t * 0.9) % 2 < 1)
                gr.location = (2.2 - 0.55 * (int(t * 0.45) + min(1, (t * 0.9) % 2)), 0.5, 0.9 * h)
            if kv:
                g.kopf.rotation_euler.x -= 0.25
                beide(g, (0.35, -0.55, -0.55), (-0.75, -0.5, 0.45))
                kv.zuruecksetzen()
                B.leben(kv, t, 0.7)
                kv.wurzel.rotation_euler.y -= 0.16
                B.arm(kv, 0, (1.0, 0.0, 0.05))
                w = B.weich(t, M["daumen"], M["daumen"] + 0.12)
                B.arm(kv, 1, (0.5, -0.75, -0.25), (0.1, -0.45, 1.0), w)
            if schiff:
                a = B.weich(t, M["kommt"], M["kommt"] + 1.6)
                schiff.location = B.Vector((B.misch(22, 0.5, a), 3.0, 0)) + ri * 24
                w = B.weich(t, M["kommt"] + 0.9, M["kommt"] + 1.3)
                beide(g, (1.0, -0.1, 0.35), (1.0, -0.1, 0.6), w)
                g.kopf.rotation_euler.x -= 0.38 * w
                B.glotzen(g, 0.4 * w)
                B.huepfen(g, t, 2.0, 0.15, w)
            if bo:
                B.arm(g, 1, (0.95, -0.75, -0.15), (0.45, -0.55, 0.9))
                p = hand(g, 1)
                bo.location = (p.x, p.y - 0.02, p.z + 0.14)
                bo.rotation_euler.z = 0.25
                blick(g, p.x, p.y, 0.8, -0.10)
                B.glotzen(g, 0.35)
                B.schielen(g, 1.0)
        return Szene(*k, posieren, 3.0, M)
    if aktion in ("hose", "stopfen"):
        _briefkasten(1.05, 3.6, 1.15)
        g = _fass(G.bauen(pos=(-1.25, 3.1, 0), tun="lurking", drehung=0.6)) if aktion == "hose" else None
        loch = B.Vector((1.05, 2.6, 2.6))
        dinge = []
        if aktion == "hose":
            M = dict(weg=1.1)
            h = _hose()
        else:
            M = dict(tuer=0.5, sofa=1.2, schuh=1.9)
            a, _ = X.freie_tuer((0, 0, 0), farbe=X.TUERFARBEN[1])
            b = X.sofa((0, 0, 0), 0, (0.72, 0.24, 0.30, 1))
            c = F.leer("schuh_")
            F.klotz("schuhsohle", (0, 0, 0.05), (0.24, 0.40, 0.06), (0.9, 0.9, 0.88, 1), bevel=0.03, eltern=c)
            F.klotz("schuhleder", (0, 0.05, 0.22), (0.22, 0.34, 0.15), (0.30, 0.20, 0.14, 1), bevel=0.06, eltern=c)
            dinge = [(a, 0.5, B.Vector((-2.8, 2.0, 0.6)), 1.0), (b, 1.2, B.Vector((-3.2, 1.6, 1.4)), 0.9), (c, 1.9, B.Vector((-2.4, 1.2, 0.8)), 1.3)]
            g = _fass(G.bauen(pos=(-1.55, 3.9, 0), tun="lurking", drehung=0.5))

        def posieren(t):
            g.zuruecksetzen()
            B.leben(g, t, 0.3)
            if aktion == "hose":
                a = B.weich(t, 0.1, M["weg"])
                w = B.weich(t, M["weg"], M["weg"] + 0.3)
                h.location = B.Vector((-0.1, 1.9, 2.3)).lerp(loch, a) + B.Vector((0, 0.9 * w, 0))
                h.rotation_euler = (0, 0.3 * (1 - a) + 0.1 * B.welle(t, 3) * (1 - w), 1.2 * (1 - a) * 0)
                s = 1 - 0.95 * w
                h.scale = (s, max(0.05, s), s)
                for o in h.children:
                    o.hide_render = o.hide_viewport = w >= 1
                B.arm(g, 1, (0.25, -0.9, 0.05), w=1 - B.weich(t, M["weg"] + 0.2, M["weg"] + 0.4))
                B.arm(g, 1, (0.5, -0.5, -0.4), (-0.3, -0.6, 0.8), B.weich(t, M["weg"] + 0.5, M["weg"] + 0.7))
            else:
                schub = 0
                for o, t0, von, s0 in dinge:
                    r = t - t0
                    a = max(0.0, min(1.0, (r + 0.45) / 0.45))
                    w = B.weich(r, 0.0, 0.30)
                    zit = 0.06 * B.welle(t, 11) * (0 < w < 1)
                    o.location = von.lerp(loch + B.Vector((0, -0.4, -0.9 if s0 == 1.0 else -0.4)), a) + B.Vector((zit, 0.9 * w, 0.9 * math.sin(PI * a) + 0.7 * w))
                    s = s0 * (1 - 0.94 * w)
                    o.scale = (s, s, s)
                    o.rotation_euler = (0, 0.5 * a * (1 - w), 0.4 * a)
                    for q in o.children_recursive:
                        q.hide_render = q.hide_viewport = w >= 1 or r < -0.45
                    schub += an_aus(t, t0 - 0.15, t0 + 0.2, 0.1)
                beide(g, (0.2, -0.95, 0.1), w=min(1, schub))
                B.huepfen(g, t, 2.4, 0.15, 0.6)
        return Szene(*kam(0, -5.0, 3.7, 1.49, 35), posieren, 2.8, M)
    if aktion == "gans":
        g = Gans((0, 3.0, 0), 0.9, 1.5)
        c = G.AUSSEHEN["hose"]
        F.klotz("gansbund", (0, 0.10, 0.74), (0.47, 0.60, 0.17), c, bevel=0.06, eltern=g.wurzel)
        for b in g.beine:
            F.klotz("ganshosenbein", (0, 0, -0.22), (0.15, 0.17, 0.26), c, bevel=0.04, eltern=b)
        X.zylinder(g.kopf, (0, 0.02, 0.24), 0.36)
        zu = [P("nachbarin", -1.9, 6.0, 0.2, "schreck"), P("papa", 1.9, 6.0, -0.2, "schreck")]

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            z = t * 0.55
            g.watscheln(z, 1.3)
            g.wurzel.location.x = -2.3 + 1.5 * t
            g.wurzel.rotation_euler.z = 1.05
            g.schauen(-0.9 * B.weich(t, 1.2, 1.8))
            ruhe(zu, t)
            for f in zu:
                blick(f, g.wurzel.location.x, 3.0)
                B.glotzen(f, 0.6)
        return Szene(*kam(0, -4.0, 3.0, 1.52, 35), posieren, 3.2)
    fs = [P(n, x, y, d, "neutral") for n, x, y, d in (("nachbar", -2.0, 3.2, 0.15), ("nachbarin", 0.0, 2.5, 0.0), ("nachbar2", 2.0, 3.2, -0.15), ("oma", -1.1, 6.0, 0.1), ("papa", 1.1, 6.0, -0.1))]
    M = dict(luft=1.1) if aktion == "luft" else dict(duck=0.5)

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            if aktion == "luft":
                a = B.weich(t, 0.1, M["luft"])
                f.wurzel.scale = (f.wurzel.scale.x * (1 + 0.14 * a), f.wurzel.scale.y * (1 + 0.14 * a), f.wurzel.scale.z * (1 + 0.05 * a))
                f.kopf.rotation_euler.x -= 0.24 * a
                B.bruellen(f, 0, 0.45 * an_aus(t, 0.1, M["luft"]))
                beide(f, (0.8, 0.2, -0.3 + 0.5 * a), (0.4, -0.2, -0.8), a)
                f.wurzel.location.x += 0.02 * B.welle(t, 11, i) * B.weich(t, M["luft"], M["luft"] + 0.2)
                B.glotzen(f, 0.5 * a)
            else:
                r = t - M["duck"] - 0.03 * i
                a = B.weich(r, 0.0, 0.22)
                B.glotzen(f, B.weich(r, -0.3, -0.2))
                f.wurzel.rotation_euler.x += 1.50 * a                 # Baeuchlings nach vorn
                f.wurzel.location.y += 3.2 * a
                f.wurzel.location.z += 0.55 * math.sin(PI * a) + 0.34 * a
                beide(f, (0.35, 0.05, 1.0), (-0.9, 0.0, 0.75), a)
    return Szene(*kam(0, -7.6, 5.6, 1.38, 35), posieren, 2.4, M)


# ------------------------------------------------------------ Zimmer
def zimmer15(aktion="misstrauen"):
    """misstrauen  alle starren mit schmalen Augen auf ein Handy
    oma         Oma mit Handy, blaues Licht im Gesicht
    gewonnen    bei "gewonnen" Konfetti aus dem Bildschirm, Oma jubelt
                (grandma)
    teilen      Omas Finger langsam zum Knopf SHARE, bei "drueckt" drauf
    werbung     Handy mit FREE BOAT direkt vor der Kamera"""
    M = None
    if aktion == "misstrauen":
        wohnzimmer(sofa=False, fernseher=False)
        F.klotz("hocker", (0, 3.4, 0.55), (0.55, 0.45, 0.55), R.HOLZ_HELL, bevel=0.05)
        h, kl = X.handy((0, 3.4, 1.98), s=1.0, anzeige="NEWS")
        fs = [P("papa", -1.75, 4.6, 0.6, "platt"), P("mom", 1.75, 4.6, -0.6, "platt"), P("schwester", -0.75, 6.0, 0.15, "platt"), P("nachbar", 0.9, 6.2, -0.15, "platt")]
        hu = X.Hund((2.0, 2.0, 0), -1.3, 0.9)

        def posieren(t):
            kl(t, 0 if t < 0.3 else 1)
            h.children[0].rotation_euler.y = 0
            ruhe(fs, t)
            for i, f in enumerate(fs):
                f.wurzel.rotation_euler.x += 0.14
                blick(f, 0, 3.4, 0.7, -0.22)
                for g in f.augen:
                    g.scale.z *= 0.45
                B.kopf_drehen(f, 0.10 * B.welle(t, 0.5, i))
            B.arm(fs[0], 1, (0.1, -0.9, -0.4), (0, -1, 0.1), an_aus(t, 1.0, 1.6, 0.25))
            hu.leben(t)
        return Szene(*kam(0, -3.6, 4.0, 1.44, 35), posieren, 2.5)
    wohnzimmer(fernseher=False)
    if aktion == "werbung":
        h = F.leer("werbehandy", (0, 2.6, 3.4))
        F.klotz("handygehaeuse", (0, 0.08, 0), (0.95, 0.07, 1.50), (0.14, 0.15, 0.20, 1), bevel=0.10, eltern=h)
        kn = _anzeige(h, "boot", 1.0)

        def posieren(t):
            h.location.y = 2.6 - 1.7 * B.weich(t, 0.2, 2.2)
            h.rotation_euler = (0, 0.05 * B.welle(t, 0.9), 0.10 * B.welle(t, 0.4))
            kn.scale = (1 + 0.08 * B.welle(t, 1.8),) * 3
        return Szene(*kam(0, -3.6, 3.4, PI / 2, 36), posieren, 2.5)
    if aktion == "teilen":
        F.klotz("couchtisch", (0, 2.6, 0.9), (2.2, 1.0, 0.08), R.HOLZ_HELL, bevel=0.04)
        h = F.leer("tablet", (0, 2.6, 1.05), rot=(-PI / 2, 0, 0))
        F.klotz("handygehaeuse", (0, 0.08, 0), (0.85, 0.07, 1.20), (0.14, 0.15, 0.20, 1), bevel=0.10, eltern=h)
        F.klotz("schirm", (0, 0, 0), (0.75, 0.01, 1.08), (0.92, 0.96, 1.0, 1), bevel=0, eltern=h, glut=0.3)
        formen.text("YOU WON!", (0, -0.03, 0.75), 0.28, (0.90, 0.14, 0.20, 1), h)
        b = _boot(h, (0, -0.08, 0.15), 0.42)
        b.scale.y = 0.06
        kn = F.klotz("knopf", (0, -0.05, -0.60), (0.55, 0.05, 0.22), (0.20, 0.56, 0.98, 1), bevel=0.05, eltern=h)
        formen.text("SHARE", (0, -0.115, -0.60), 0.28, (1, 1, 1, 1), h)
        fi = F.leer("omafinger")
        haut = F.HAUT["hell"]
        F.klotz("zeigehand", (0.30, 0, 0.42), (0.26, 0.22, 0.17), haut, bevel=0.08, eltern=fi)
        F.klotz("zeigefinger", (0.03, 0, 0.22), (0.07, 0.07, 0.26), haut, bevel=0.03, eltern=fi, rot=(0, 0.25, 0))
        F.klotz("omaaermel", (1.25, 0, 0.66), (0.80, 0.22, 0.20), leute.OMA["hemd"], bevel=0.06, eltern=fi, rot=(0, -0.25, 0))
        M = dict(drueckt=1.6)

        def posieren(t):
            a = B.weich(t, 0.0, M["drueckt"] - 0.15)
            d = an_aus(t, M["drueckt"] - 0.05, M["drueckt"] + 0.2, 0.08)
            fi.location = (B.misch(1.3, 0.05, a) + 0.015 * B.welle(t, 6), B.misch(2.4, 2.0, a), 1.55 - 0.32 * d)
            kn.location.y = -0.05 + 0.04 * d
        return Szene(*kam(0, -1.2, 4.6, 0.95, 36), posieren, 2.4, M)
    o = P("oma", -0.2, 4.6, 0, "froh")
    h, kl = X.handy((0, 0, 0), s=0.75, anzeige="WON!")
    for q in list(h.children_recursive):         # kein Anruf, also keine Knoepfe
        if q.name.startswith("handyknopf"):
            q.scale = (0.01,) * 3
    la = R.lichtquelle((-0.2, 3.1, 2.8), 0, (0.45, 0.75, 1.0))
    rnd = random.Random(15)
    kf = [(F.klotz("konfetti", (0, 0, 0), (0.07, 0.01, 0.05), party.BUNT[i % 5], bevel=0), rnd.uniform(-1, 1), rnd.uniform(0.5, 1.3), rnd.uniform(-1, 0.4), rnd.random()) for i in range(70)]
    M = dict(gewonnen=0.5) if aktion == "gewonnen" else None

    def posieren(t):
        ruhe([o], t)
        r = t - M["gewonnen"] if M else -1
        w = B.weich(r, 0.0, 0.15)
        beide(o, (0.10, -0.6, -0.8), (-0.35, -1.0, 0.05), 1 - w)
        B.huepfen(o, t, 2.2, 0.35, w)
        if M:
            B.arm(o, 0, (0.55, -0.1, 1.0), (0.1, 0, 1.0), w)
            B.arm(o, 1, (0.35, -0.55, 0.7), (0.1, -0.3, 1.0), w)
        B.bruellen(o, 0, 0.5 * w)
        p, q = hand(o, 0), hand(o, 1)
        h.location = ((p + q) / 2 + B.Vector((0, -0.10, 0.10))) if w < 0.5 else q + B.Vector((0, -0.1, 0.35))
        h.rotation_euler = (0.75, 0, PI) if w < 0.5 else (0, 0, 0)
        kl(t, 1)
        blick(o, -0.2, 3.0, 0.5 * (1 - w), -0.16 * (1 - w))
        la.data.energy = 55 * (1 - 0.6 * w) * (1 + 0.12 * B.welle(t, 3))
        for k, x, z, y, ph in kf:
            s = r - 0.3 * ph
            k.hide_render = k.hide_viewport = not (M and 0 < s < 3)
            s = max(0.0, s)
            k.location = (0.2 + x * 2.6 * min(1, s * 2.4), 3.6 + y * 1.2 * min(1, s * 2), 3.6 + z * 2.4 * min(1, s * 3) - 1.1 * s * s)
            k.rotation_euler = (s * 8 * x, s * 7 * y, ph * 6)
    return Szene(*kam(-0.1, -2.6, 3.6, 1.50, 35), posieren, 2.6, M)


def kapelle15():
    """Der Pfarrer schaut mit der Lupe, bei "source" ganz nah, die Braut nickt."""
    geburtstag._kapelle()
    p = F.figur(name="pfarrer", pos=(0.0, 5.4, 0), ausdruck="platt", **leute.PRIESTER)
    F.klotz("kragen", (0, -0.33, 2.62), (0.16, 0.03, 0.07), (1, 1, 1, 1), bevel=0.01, eltern=p.wurzel)
    b = lava._braut(x=-1.65, y=3.9, d=0.7)
    br = P("nachbar2", 1.7, 3.9, -0.7, "schreck", hemd=(0.12, 0.12, 0.16, 1), hose=(0.12, 0.12, 0.16, 1))
    lu = F.leer("lupe")
    F.klotz("lupengriff", (0, 0, -0.70), (0.06, 0.06, 0.34), R.HOLZ, bevel=0.02, eltern=lu)
    for i in range(20):
        a = i * math.tau / 20
        F.klotz("lupenring", (0.42 * math.cos(a), 0, 0.42 * math.sin(a)), (0.075, 0.05, 0.05), R.MESSING, bevel=0.01, eltern=lu, rot=(0, -a + PI / 2, 0))
    # Das Auge dahinter, riesig
    F.kugel("lupenauge", (0, 0.03, 0), 0.38, (1, 1, 1, 1), 3, lu).scale.y = 0.05
    pu = F.kugel("lupenpupille", (0, -0.02, 0), 0.17, (0.05, 0.05, 0.07, 1), 3, lu)
    pu.scale.y = 0.04
    S_ = 0.7

    def posieren(t):
        ruhe([p, b, br], t)
        w = B.weich(t, S_ - 0.2, S_)
        p.wurzel.location.y -= 0.9 * w
        p.wurzel.rotation_euler.x += 0.14 * w
        B.arm(p, 1, (0.3, -0.75, -0.2), (-0.25, -0.4, 1.0), 0.5 + 0.5 * w)
        bpy.context.view_layer.update()
        m = p.kopf.matrix_world @ B.Vector((0.36, -1.05, 0.02))
        q = hand(p, 1)
        lu.location = q.lerp(m, w) + B.Vector((0, 0, 0.5 * (1 - w)))
        pu.location.x = 0.12 * B.welle(t, 0.9)
        blick(b, 0, 5, 0.5)
        b.kopf.rotation_euler.x += 0.10 * (1 - math.cos(max(0, t - S_ - 0.3) * 8)) * (t > S_ + 0.3)
        blick(br, 0, 5, 0.5)
        B.glotzen(br, w)
    return Szene(*kam(0, -4.0, 3.8, 1.50, 35), posieren, 2.6, dict(source=S_))


def babyzimmer15():
    """Zwei Zeugen mit Klemmbrett am Bettchen, bei "wort" sagt das Baby etwas
    (chair), beide schreiben hektisch mit."""
    S._leer(S.RAUMLICHT)
    S._waende(11, 9, 7.0, (0.70, 0.88, 0.72, 1), seed=16)
    L.dielenboden(11, 9, (0.78, 0.60, 0.42, 1), seed=16, brett=0.6)
    for i in range(8):
        for z in (3.4, 5.0):
            F.kugel("wandpunkt", (-6.3 + i * 1.8 + (0.9 if z > 4 else 0), 8.74, z), 0.18, (1.0, 0.94, 0.62, 1)).scale.y = 0.03
    R.teppich(0.0, 2.6, b=2.5, t_=1.7, farbe=(0.96, 0.62, 0.66, 1))
    R.deckenlampe(x=-2.6, y=4.6, z=6.2, an=True)
    R.deckenlampe(x=2.6, y=4.6, z=6.2, an=True)
    klasse._gitterbett(0.0, 5.0)
    b = leute.baby(pos=(0, 4.85, 0.95))
    fs = []
    for sx, n in ((-1, "nachbar"), (1, "nachbarin2")):
        f = P(n, sx * 2.05, 3.8, -sx * 0.75, "platt", hemd=(0.30, 0.34, 0.44, 1))
        br = F.leer("klemmbrett", (0.0, -0.14, -0.85), f.ellenbogen[0 if sx > 0 else 1], rot=(0.25, 0, 0))
        F.klotz("klemmbrett", (0, 0, 0), (0.34, 0.03, 0.46), R.HOLZ_HELL, bevel=0.02, eltern=br)
        F.klotz("klemmpapier", (0, 0.035, 0), (0.29, 0.01, 0.40), (1, 1, 1, 1), bevel=0, eltern=br)
        fs.append((f, 0 if sx > 0 else 1))
    W = 0.6

    def posieren(t):
        b.zuruecksetzen()
        B.blinzeln(b, t, 0.7)
        beide(b, (0.8, -0.3, 0.3), (0.2, -0.3, 1.0), an_aus(t, W, W + 0.7))
        b.wurzel.location.z += 0.08 * abs(B.welle(t, 1.5)) * (t > W)
        for i, (f, s) in enumerate(fs):
            f.zuruecksetzen()
            B.leben(f, t, i)
            w = B.weich(t, W + 0.2, W + 0.35)
            blick(f, 0, 4.9, 0.8 * (1 - w), -0.12)
            f.kopf.rotation_euler.x += 0.22 * w
            B.arm(f, s, (0.1, -0.75, -0.6), (-0.1, -1.0, 0.25))
            B.arm(f, 1 - s, (0.25, -0.75, -0.45), (-0.35, -0.9, 0.05 + 0.18 * B.welle(t, 4, i) * w))
    return Szene(*kam(0, -4.2, 3.7, 1.48, 35), posieren, 2.6, dict(wort=W))


# ------------------------------------------------------------ Rathaus
def _bildschirm(x, y, z, b=0.72, h=0.50, farbe=(0.50, 0.84, 1.0, 1), eltern=None, rot=(0, 0, 0)):
    w = F.leer("monitor", (x, y, z), eltern, rot=rot)
    F.klotz("monitor", (0, 0.05, 0), (b + 0.06, 0.06, h + 0.06), (0.14, 0.15, 0.20, 1), bevel=0.04, eltern=w)
    F.klotz("monitorbild", (0, -0.015, 0), (b, 0.01, h), farbe, bevel=0, eltern=w, glut=0.35)
    return w


def _gansbild(w, s=1.0, art=0):
    """Gans als flaches Bild auf einem Monitor, mit wechselnder Verkleidung."""
    weiss, gelb, sw = (1, 1, 1, 1), (0.98, 0.58, 0.14, 1), (0.05, 0.05, 0.07, 1)
    F.klotz("bildhals", (0, -0.035, -0.26 * s), (0.08 * s, 0.01, 0.22 * s), weiss, bevel=0, eltern=w)
    F.klotz("bildkopf", (0, -0.045, 0.08 * s), (0.20 * s, 0.01, 0.17 * s), weiss, bevel=0.01, eltern=w)
    F.klotz("bildschnabel", (0, -0.06, 0.02 * s), (0.11 * s, 0.01, 0.045 * s), gelb, bevel=0.01, eltern=w)
    for sx in (-1, 1):
        F.klotz("bildauge", (sx * 0.10 * s, -0.06, 0.13 * s), (0.032 * s, 0.01, 0.04 * s), sw, bevel=0, eltern=w)
    if art == 1:
        F.klotz("bildbart", (0, -0.075, -0.04 * s), (0.15 * s, 0.01, 0.025 * s), sw, bevel=0, eltern=w)
    elif art == 2:
        F.klotz("bildperuecke", (0, -0.055, 0.27 * s), (0.25 * s, 0.01, 0.08 * s), (0.96, 0.78, 0.26, 1), bevel=0.01, eltern=w)
    elif art == 3:
        F.klotz("bildbrille", (0, -0.08, 0.13 * s), (0.18 * s, 0.01, 0.055 * s), sw, bevel=0, eltern=w)
    elif art == 4:
        for i in (-1, 0, 1):
            F.klotz("bildkrone", (i * 0.11 * s, -0.055, 0.32 * s), (0.04 * s, 0.01, 0.08 * s), (1.0, 0.80, 0.2, 1), bevel=0, eltern=w)


def _krone(g):
    gold = (0.98, 0.76, 0.22, 1)
    h = F.leer("krone", (0, 0.0, 0.34), g.kopf)
    F.klotz("kronenreif", (0, 0, 0.05), (0.27, 0.26, 0.07), gold, bevel=0.02, eltern=h)
    for i in range(6):
        a = i * math.tau / 6
        F.klotz("kronenzacke", (0.22 * math.sin(a), -0.21 * math.cos(a), 0.18), (0.05, 0.03, 0.09), gold, bevel=0.01, eltern=h)
    F.kugel("kronenstein", (0, -0.27, 0.06), 0.045, (0.9, 0.16, 0.26, 1), 2, h)
    return h


def rathaus15(aktion="laptop"):
    """laptop   Gans hinter dem Laptop, bei "zu" klappt sie ihn schnell zu
    schirme  die Gans vor einer Wand aus Bildschirmen, ueberall sie selbst
    zank     zwei grosse Bildschirme, auf beiden schimpft die Gans
    nah      die Gans ganz nah schaut in die Kamera (goose)
    prinz    die Gans mit Krone, bei "hose" steht sie in Gus' Hose da
    zurueck  alle bruellen, ab "zurueck" fliegen Tuer, Sofa und Schuh heraus"""
    wahl._saal((0.66, 0.78, 0.94, 1) if aktion in ("schirme", "zank") else (0.86, 0.52, 0.46, 1))
    M = None
    rnd = random.Random(21)
    bunt = ((0.50, 0.84, 1.0, 1), (1.0, 0.78, 0.40, 1), (0.98, 0.62, 0.72, 1), (0.60, 0.90, 0.62, 1), (0.80, 0.68, 0.98, 1))
    if aktion == "zank":
        ws = []
        for i, sx in enumerate((-1, 1)):
            w = _bildschirm(sx * 1.45, 5.0, 3.9, 1.22, 1.75, bunt[i * 2], rot=(0, 0, sx * 0.28))
            g = Gans((0, 0, 0), sx * -0.0, 1.0, name="goose" if i == 0 else "gans2")
            g.wurzel.parent = w
            g.wurzel.location, g.wurzel.scale = (0, -0.20, -2.30), (1.45, 0.45, 1.45)
            g.wurzel.rotation_euler.z = -sx * 0.55
            g.grundstellung()
            # Fuesse raus aus dem Bild
            for b in g.beine:
                for o in b.children:
                    o.hide_render = o.hide_viewport = True
            F.klotz("sockel", (sx * 1.45, 5.1, 1.0), (0.5, 0.3, 1.0), (0.2, 0.22, 0.28, 1), bevel=0.04)
            ws.append((w, g, sx))
            if i:
                for s2 in (-1, 1):
                    F.klotz("falscherbart", (s2 * 0.07, -0.74, -0.01), (0.08, 0.03, 0.03), (0.06, 0.06, 0.08, 1), bevel=0.01, eltern=g.kopf, rot=(0, s2 * 0.25, 0))

        def posieren(t):
            for i, (w, g, sx) in enumerate(ws):
                g.zuruecksetzen()
                g.leben(t)
                dran = B.welle(t, 0.7, i * PI) > 0
                g.schnabel(abs(B.welle(t, 4.5)) * dran)
                g.hals.rotation_euler.x += (0.30 * abs(B.welle(t, 2.2)) + 0.1) * dran
                g.flattern(t, 0.8 * dran)
                w.rotation_euler.y = 0.03 * B.welle(t, 6) * dran
        return Szene(*kam(0, -4.4, 3.9, 1.55, 35), posieren, 2.8)
    if aktion == "schirme":
        ws = []
        for i in range(24):
            sp, ze = i % 4, i // 4
            w = _bildschirm((sp - 1.5) * 1.62, 8.0 - 0.1 * rnd.random(), 1.1 + ze * 1.13, 0.72, 0.48, bunt[(i * 3 + ze) % 5], rot=(0, rnd.uniform(-0.04, 0.04), 0))
            _gansbild(w, 1.15, rnd.randrange(5))
            ws.append(w)
        wahl._pult(5.6)
        g = X.gans_im_amt((0, 6.0, 2.03), PI, 1.2)
        tx = S.laptop((0, 6.5, 2.05), s=1.6)
        tx[0].rotation_euler.z = 0

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            g.wurzel.rotation_euler.z = PI * (1 - B.weich(t, 1.3, 1.7))
            g.flattern(t, 0.5 * (t < 1.2), 6)
            for i, w in enumerate(ws):
                w.location.z = 1.1 + (i // 4) * 1.13 + 0.03 * B.welle(t, 2, i * 1.7)
        return Szene(*kam(0, -4.6, 4.0, 1.53, 35), posieren, 2.6)
    if aktion == "nah":
        g = X.gans_im_amt((0, 3.2, 0.9), 0, 1.5)
        for i in range(6):
            w = _bildschirm((i % 3 - 1) * 2.1, 7.6, 3.0 + 1.6 * (i // 3), 0.9, 0.6, bunt[i % 5])
            _gansbild(w, 1.4, i % 5)

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            g.schauen(-0.5 * (1 - B.weich(t, 0.2, 0.5)))
            g.hals.rotation_euler.x += 0.12 * B.weich(t, 0.5, 0.9)
        return Szene(*kam(0, -1.6, 4.2, 1.52, 38), posieren, 2.2)
    if aktion == "zurueck":
        M = dict(zurueck=0.9)
        wahl._pult(6.2)
        g = X.gans_im_amt((0, 6.5, 2.03), 0, 1.2)
        fs = [P("nachbar", -1.85, 2.2, PI + 0.35), P("mom", 0.0, 1.6, PI), P("papa", 1.85, 2.2, PI - 0.35)]
        a, _ = X.freie_tuer((0, 0, 0), farbe=X.TUERFARBEN[1])
        b = X.sofa((0, 0, 0), 0, (0.72, 0.24, 0.30, 1))
        c = F.leer("schuh_")
        F.klotz("schuhleder", (0, 0.05, 0.22), (0.22, 0.34, 0.15), (0.30, 0.20, 0.14, 1), bevel=0.06, eltern=c)
        dinge = [(a, 0.0, (-2.3, 0.8), 0.9, 2.3), (b, 0.25, (1.9, 0.9), 0.85, -2.0), (c, 0.45, (-0.3, 0.9), 1.6, 5.0)]

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            r = t - M["zurueck"]
            g.flattern(t, B.weich(r, -0.3, -0.1))
            g.schnabel(0.7 * B.weich(r, -0.2, 0))
            ruhe(fs, t)
            for i, f in enumerate(fs):
                B.bruellen(f, t, 1)
                beide(f, (0.5, -0.6, 0.6), (0.0, -0.3, 1.0))
                f.wurzel.location.z += 0.14 * abs(B.welle(t, 1.9))
                f.wurzel.rotation_euler.y += (-1, 0, 1)[i] * 0.5 * B.weich(r, 0.25, 0.4) * (1 - B.weich(r, 0.9, 1.1)) * 0.5
            for o, t0, (x, y), s0, dr in dinge:
                k = max(0.0, min(1.0, (r - t0) / 0.75))
                for q in o.children_recursive:
                    q.hide_render = q.hide_viewport = k <= 0 or k >= 1
                o.location = (x * k, B.misch(6.0, -3.5, k), B.misch(2.6, 2.4, k) + 1.6 * math.sin(PI * k))
                o.scale = [max(0.01, s0 * B.weich(k, 0, 0.35))] * 3
                o.rotation_euler = (1.2 * k, dr * k * 0.6, dr * k)
        return Szene(*kam(0, -4.8, 4.2, 1.47, 35), posieren, 2.6, M)
    wahl._pult()
    if aktion == "laptop":
        wahl._stuhl()
        g = X.gans_im_amt((0, 5.0, 2.03), 0, 1.3)
        h, d = S.laptop((0, 0, 0), s=2.0)
        h.rotation_euler.z = PI
        h.location = (0, 3.85, 2.05)
        li = R.lichtquelle((0, 4.3, 2.9), 0, (0.45, 0.78, 1.0))
        M = dict(zu=1.1)

        def posieren(t):
            g.zuruecksetzen()
            g.leben(t)
            w = B.weich(t, M["zu"], M["zu"] + 0.09)
            d.rotation_euler.x = -1.75 * (1 - w)
            li.data.energy = 60 * (1 - w)
            g.beugen(0.25 * (1 - w))
            g.flattern(t, 0.45 * (1 - w) + 0.9 * an_aus(t, M["zu"] - 0.08, M["zu"] + 0.1, 0.08), 6)
            g.schauen(1.0 * an_aus(t, M["zu"] + 0.5, M["zu"] + 1.0), 0)
        return Szene(*kam(0, -3.6, 3.9, 1.49, 35), posieren, 2.6, M)
    M = dict(hose=1.3)
    g = Gans((0, 4.6, 2.03), 0, 1.35)
    kr = _krone(g)
    c = G.AUSSEHEN["hose"]
    ho = [F.klotz("gansbund", (0, 0.10, 0.74), (0.47, 0.60, 0.17), c, bevel=0.06, eltern=g.wurzel)]
    for b in g.beine:
        ho.append(F.klotz("ganshosenbein", (0, 0, -0.22), (0.15, 0.17, 0.26), c, bevel=0.04, eltern=b))

    def posieren(t):
        g.zuruecksetzen()
        g.leben(t)
        an = t >= M["hose"]
        for o in ho:
            o.hide_render = o.hide_viewport = not an
        for o in kr.children:
            o.hide_render = o.hide_viewport = an
        r = t - M["hose"]
        g.wurzel.scale = [1.35 * (1 + (0.10 * math.exp(-r * 9) if an else 0))] * 3
        g.wurzel.rotation_euler.z = 0.5 * B.weich(r, 0.3, 0.6) - 1.0 * B.weich(r, 0.9, 1.2)
    return Szene(*kam(0, -3.0, 4.2, 1.49, 36), posieren, 2.8, M)


def gusfenster15(aktion="gross"):
    """gross  Gus riesig nah am Fenster, Handylicht, bei "leuchten" funkeln
           die Augen (gus)
    trick  die Werbung mit dem doppelten Schnauzer, Gus schaut sie an
    mayo   Gus mit weissem Schnauzer, sehr ernst"""
    S._leer(S.NACHTLICHT)
    S._fassade((0.0, 4.6, 1.75, 1.95), seed=1)
    for dx, dz, sb, sh in ((0, 2.0, 1.95, 0.12), (0, -2.0, 1.95, 0.12), (1.82, 0, 0.12, 2.0), (-1.82, 0, 0.12, 2.0)):
        F.klotz("rahmen", (dx, 2.7, 4.6 + dz), (sb, 0.14, sh), R.HOLZ_HELL, bevel=0.03)
    F.klotz("fensterbank", (0, 2.5, 2.5), (2.1, 0.34, 0.09), R.HOLZ_HELL, bevel=0.03)
    F.klotz("stubenwand", (0, 8.0, 4.6), (4, 0.1, 3.2), (0.80, 0.62, 0.40, 1), bevel=0)
    F.klotz("stubenboden", (0, 5.6, 1.9), (4, 2.4, 0.1), (0.62, 0.42, 0.26, 1), bevel=0)
    F.klotz("stubendecke", (0, 5.6, 7.6), (4, 2.4, 0.1), (0.86, 0.76, 0.58, 1), bevel=0)
    for sx in (-1, 1):
        F.klotz("stubenseite", (sx * 4, 5.6, 4.6), (0.1, 2.4, 3.2), (0.74, 0.58, 0.38, 1), bevel=0)
    R.deckenlampe(x=1.1, y=6.0, z=5.9, an=True, kabel=1.6)
    g = G.bauen(pos=(0 if aktion != "trick" else -0.72, 4.0, 1.75), tun="lurking", drehung=0 if aktion != "trick" else 0.45)
    M = None
    la = R.lichtquelle((0, 2.2, 3.6), 0, (0.50, 0.80, 1.0))
    st = []
    if aktion == "gross":
        M = dict(leuchten=0.5)
        for a in g.augen:
            for dx, dz in ((0.10, 0.12), (-0.08, -0.08)):
                st.append(F.kugel("funkeln", (a.location.x + dx, -0.86, a.location.z + dz), 0.055 if dx > 0 else 0.035, (1, 1, 1, 1), 2, g.kopf, glut=2.5))
    if aktion == "trick":
        h = F.leer("werbehandy", (0.95, 2.5, 4.55))
        h.scale = (0.72,) * 3
        F.klotz("handygehaeuse", (0, 0.08, 0), (0.90, 0.07, 1.34), (0.14, 0.15, 0.20, 1), bevel=0.10, eltern=h)
        _anzeige(h, "trick", 1.0)
    if aktion == "mayo":
        _mayo(g)
        la.data.color, la.data.energy = (1.0, 0.86, 0.62), 70

    def posieren(t):
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        if aktion == "gross":
            w = B.weich(t, M["leuchten"], M["leuchten"] + 0.15)
            B.glotzen(g, 0.55 * w)
            la.data.energy = 25 + 60 * w
            beide(g, (0.45, -0.6, 0.0), (-0.45, -0.5, 1.0), w)
            for o in st:
                o.hide_render = o.hide_viewport = w < 0.5
                o.location.y = -1.02
                o.scale = [max(0.01, w * (1 + 0.35 * B.welle(t, 2.2)))] * 3
            for o in g.kopf.children:
                if o.name.startswith("braue"):
                    o.rotation_euler.y *= 1 - w
                    o.location.z += 0.10 * w
        elif aktion == "trick":
            la.data.energy = 30
            h.rotation_euler = (0, 0.05 * B.welle(t, 0.8), -0.12)
            blick(g, 0.9, 2.3, 0.6)
            B.arm(g, 0, (0.4, -0.6, -0.1), (-0.55, -0.5, 0.8))
            B.glotzen(g, 0.5 * B.weich(t, 0.6, 0.8))
        else:
            B.kopf_drehen(g, 0.16 * B.welle(t, 0.3))
    k = dict(gross=kam(0, 0.15, 5.05, 1.57, 36), mayo=kam(0, -0.25, 4.95, 1.57, 36)).get(aktion, kam(0.05, -2.5, 4.75, 1.57, 36))
    return Szene(*k, posieren, 2.6, M)


def teich():
    """Die Gans sitzt am Teich und tippt, sie denkt sich alles aus."""
    D.tag(boden=False, seed=41)
    F.klotz("wiese", (0, 14, -0.1), (40, 30, 0.1), (0.46, 0.76, 0.34, 1), bevel=0)
    te = F.kugel("teich", (0.2, 7.4, 0.0), 1.0, (0.26, 0.62, 0.92, 1), 4)
    te.scale = (4.2, 2.6, 0.03)
    rnd = random.Random(6)
    for i in range(26):
        a = rnd.uniform(0, math.tau)
        x, y = 0.2 + 4.3 * math.cos(a), 7.4 + 2.7 * math.sin(a)
        if y < 5.4 and abs(x) < 2.5:
            continue
        h = rnd.uniform(0.7, 1.5)
        F.klotz("schilf", (x, y, h / 2), (0.04, 0.04, h / 2), (0.36, 0.62, 0.26, 1), bevel=0)
        F.klotz("kolben", (x, y, h), (0.08, 0.08, 0.20), (0.46, 0.28, 0.16, 1), bevel=0.05)
    for x, y in ((-1.4, 8.0), (1.7, 7.0), (2.6, 8.4)):
        F.kugel("seerose", (x, y, 0.04), 0.5, (0.34, 0.70, 0.32, 1), 3).scale.z = 0.05
        F.kugel("bluete", (x, y, 0.14), 0.16, (0.99, 0.62, 0.78, 1), 2)
    F.klotz("baumstumpf", (0, 3.4, 0.55), (0.85, 0.6, 0.55), R.HOLZ, bevel=0.10)
    g = Gans((0, 4.9, 0), 0, 1.55)
    h, d = S.laptop((0, 3.35, 1.12), s=1.7)
    h.rotation_euler.z = PI

    def posieren(t):
        g.zuruecksetzen()
        g.leben(t)
        g.beugen(0.16)
        for i, f in enumerate(g.fluegel):
            f.rotation_euler.x = -0.9
            f.rotation_euler.y = (-1, 1)[i] * -0.25
            f.rotation_euler.x += 0.28 * max(0, B.welle(t, 3.6, i * PI))
        g.schauen(0.35 * an_aus(t, 1.3, 1.9))
    return Szene(*kam(0, -3.4, 3.8, 1.46, 35), posieren, 2.6)
