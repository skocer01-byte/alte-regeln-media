"""Folge 13: nie zurueckwinken. Die Tante heisst jetzt Carl."""
import random
from regie import *
import formen, party, verkehr, gegner, kueche as KU, wahl, anrufe

HAARE = ((0.98, 0.80, 0.34, 1), (0.16, 0.12, 0.12, 1), (0.86, 0.34, 0.20, 1), (0.52, 0.30, 0.18, 1), (0.94, 0.52, 0.76, 1), (0.84, 0.84, 0.88, 1))
GRAUHIMMEL = (0.56, 0.62, 0.70, 1)


def _grau(seed=28):
    D.tag(himmel=GRAUHIMMEL, licht=((0.74, 0.82, 0.95, 1), 0.62), seed=seed)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.data.energy *= 0.35


def _carl(**kw):
    f = P("tante", **kw)
    X.schnauzer(f)
    return f


def _ich(f, w=1.0):
    """Zeigt auf sich selbst."""
    B.arm(f, 1, (0.45, -0.60, -0.60), (-0.90, -0.30, 0.40), w)


def _fliege():
    h = F.leer("fliege")
    F.klotz("fliegenleib", (0, 0, 0), (0.07, 0.10, 0.06), (0.08, 0.08, 0.10, 1), bevel=0.03, eltern=h)
    fl = [F.klotz("fliegenfluegel", (sx * 0.10, 0.02, 0.05), (0.09, 0.05, 0.008), (0.84, 0.92, 1.0, 1), bevel=0, eltern=h) for sx in (-1, 1)]

    def setzen(t, ort):
        h.location = B.Vector(ort) + B.Vector((0.35 * B.welle(t, 1.1), 0.1 * B.welle(t, 0.9), 0.22 * B.welle(t, 1.7)))
        for sx, o in zip((-1, 1), fl):
            o.rotation_euler.y = sx * 0.7 * B.welle(t, 9)
    return setzen


def _klatscht(g, t):
    """Gus schlaegt nach der Fliege, sieht aus wie Winken."""
    B.arm(g, 1, (0.55, -0.3, 0.8), (0.6 * B.welle(t, 2.3), -0.25, 1.0))


def strasse13(aktion="carl"):
    """carl      die Tante mit Schnauzer schaut in die Kamera
    erstarrt  bei "winkt" winkt einer, alle anderen erstarren
    ich       ein Mann schaut sich um, bei "zeigt" zeigt er auf sich
    zehn      zehn Leute zeigen auf sich, Spinnweben, Gus schlaegt nach einer
              Fliege
    nah       ein Gesicht ganz nah, blinzelt, zeigt immer noch auf sich
    haare     riesige Frisuren im Wind, Zeitlupe
    huepft    die Tante huepft vorbei
    winkt     ein Mann (von hinten) winkt, ab "zurueck" winkt die Tante mit
              beiden Armen
    alarm     rotes Licht kreist, alle rennen
    regen     grau, es regnet nur auf die Tante
    heben     grau, alle heben langsam eine Hand
    frisur    grau, bei "haare" wird aus dem Winken ein Griff ins Haar
    foehn     Carl foehnt sich mitten auf der Strasse
    sonne     bei "sonne" hoert der Regen auf und die Sonne knallt an (Carl)"""
    grau = aktion in ("regen", "heben", "frisur", "foehn")
    if grau:
        _grau()
    else:
        D.tag(seed=28)
    D.hausreihe(seed=7)
    M = dict(erstarrt=dict(winkt=0.5), ich=dict(zeigt=1.4), winkt=dict(zurueck=1.0), frisur=dict(haare=1.0), sonne=dict(sonne=0.7)).get(aktion)
    k = kam(0, -5.6, 3.9, 1.47, 35)
    if aktion in ("carl", "huepft", "regen", "foehn", "sonne"):
        c = _carl(x=0, y=2.6, a="froh" if aktion == "huepft" else "platt") if aktion != "huepft" else P("tante", 0, 3.0, 0, "froh")
        re, fo = None, None
        if aktion in ("regen", "sonne"):
            re = X.regen((0, 2.6), r=1.15, hoehe=6.2)[1]
        if aktion == "foehn":
            re = X.regen((0, 2.6), r=1.15, hoehe=6.2)[1]
            fo = X.foehn(c.ellenbogen[1])
            hh = X.frisur(c, HAARE[2], 1)
        sonnen = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
        kraft = [o.data.energy for o in sonnen]
        welt = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]
        w0 = welt.default_value
        pfuetze = F.kugel("pfuetze", (0, 2.5, 0.0), 1.0, (0.46, 0.68, 0.90, 1), 3) if aktion in ("regen", "foehn", "sonne") else None
        if pfuetze:
            pfuetze.scale = (1.5, 1.0, 0.025)

        def posieren(t):
            ruhe([c], t)
            if aktion == "carl":
                B.glotzen(c, 0.35)
                B.arm(c, 1, (0.5, -0.7, -0.5), (0.6, -0.6, 0.35), an_aus(t, 0.8, 1.9))
            elif aktion == "huepft":
                c.wurzel.location.x = -2.6 + 1.9 * t
                c.wurzel.rotation_euler.z = 0.8
                h = abs(B.welle(t, 1.25))
                c.wurzel.location.z += 0.75 * h
                c.hueften[int(t * 2.5) % 2].rotation_euler.x -= 1.1 * h
                beide(c, (0.8, 0.5 * B.welle(t, 1.25), 0.1))
            elif aktion == "regen":
                re(t, B.weich(t, 0.2, 0.3))
                c.kopf.rotation_euler.x += 0.14 * B.weich(t, 0.3, 0.6)
                B.kopf_drehen(c, 0.5 * (B.weich(t, 1.0, 1.2) - 2 * B.weich(t, 1.6, 1.8)))
            elif aktion == "foehn":
                re(t, 1 - 0.75 * B.weich(t, 1.0, 2.5))
                beide(c, (0.75, -0.2, 0.8), (-0.35, -0.3, 1.0))
                B.arm(c, 1, (0.9, -0.25, 0.75), (-0.5 + 0.35 * B.welle(t, 0.9), -0.3, 0.9))
                hh.rotation_euler.y = 0.14 * B.welle(t, 1.6)
                hh.scale.z = 1 + 0.08 * B.welle(t, 2.3)
                c.kopf.rotation_euler.x -= 0.12
                for g in c.augen:
                    g.scale.z *= 0.35
            else:
                s = B.weich(t, M["sonne"], M["sonne"] + 0.15)
                re(t, 1 - s)
                for o, e in zip(sonnen, kraft):
                    o.data.energy = e * (0.25 + 0.75 * s + 0.5 * math.exp(-max(0, t - M["sonne"]) * 4) * s)
                welt.default_value = w0 * (0.6 + 0.4 * s)
                beide(c, (0.7, -0.1, 0.9), (0.2, 0, 1.0), B.weich(t, M["sonne"] + 0.3, M["sonne"] + 0.45))
                c.kopf.rotation_euler.x -= 0.20 * s
        return Szene(*(kam(0, -3.4, 3.6, 1.50, 35) if aktion in ("carl",) else kam(0, -4.8, 4.0, 1.49, 35)), posieren, 3.0, M)
    if aktion == "nah":
        f = P("nachbar2", 0, 3.0, 0, "platt")
        sw = _web(f.kopf)
        fl = _fliege()

        def posieren(t):
            f.zuruecksetzen()
            _ich(f)
            zu = an_aus(t, 0.7, 0.85, 0.08) + an_aus(t, 1.5, 1.62, 0.08)
            for g in f.augen:
                g.scale.z *= 1 - 0.95 * min(1, zu)
            B.kopf_drehen(f, 0.10 * B.welle(t, 0.3))
            fl(t, (0.9, 1.6, 4.4))
        return Szene(*kam(0, -0.5, 3.5, 1.56, 38), posieren, 2.5)
    if aktion == "winkt":
        m = P("nachbar", -1.25, 0.9, PI - 0.1)
        c = P("tante", 0.75, 5.6, -0.1, "froh")

        def posieren(t):
            ruhe([m, c], t)
            B.arm(m, 1, (0.5, 0.0, 0.9), (0.45 * B.welle(t, 2.0), 0, 1.0), B.weich(t, 0.2, 0.35))
            w = B.weich(t, M["zurueck"], M["zurueck"] + 0.12)
            beide(c, (0.75, -0.1, 0.8), (0.55 * B.welle(t, 2.4), -0.1, 1.0), w)
            B.huepfen(c, t, 2.2, 0.30, w)
            B.bruellen(c, 0, 0.35 * w)
        return Szene(*kam(0, -4.6, 3.7, 1.50, 35), posieren, 2.6, M)
    # Gruppen
    leute_ = [("nachbar", -1.75, 2.8, 0.15), ("nachbarin", 0.0, 2.3, 0.0), ("nachbar2", 1.75, 2.8, -0.15), ("nachbarin2", -2.6, 5.0, 0.2), ("papa", -0.9, 4.8, 0.05),
              ("oma", 0.95, 4.8, -0.05), ("nachbar3", 2.7, 5.0, -0.2), ("haendler", -1.8, 7.0, 0.1), ("schwester", 0.1, 6.8, 0), ("tante", 1.9, 7.0, -0.1)]
    if aktion == "ich":
        leute_ = [("nachbar", 0.0, 2.6, 0)]
    elif aktion in ("haare", "heben", "frisur"):
        leute_ = [("nachbar", -2.35, 3.2, 0.1), ("nachbarin", 0.0, 2.4, 0), ("nachbar2", 2.35, 3.2, -0.1), ("nachbarin2", -1.25, 6.0, 0), ("nachbar3", 1.3, 6.0, 0)]
    elif aktion == "erstarrt":
        leute_ = leute_[:7]
    if aktion in ("zehn", "erstarrt", "heben"):
        k = kam(0, -7.4, 6.6, 1.31, 35)
    fs = [P(n, x, y, d, "platt" if aktion in ("zehn", "haare") else "neutral") for n, x, y, d in leute_]
    fr, web, gus, fl, la = [], [], None, None, None
    if aktion in ("haare", "frisur"):
        for i, f in enumerate(fs):
            fr.append(X.frisur(f, HAARE[i], (1, 0, 2, 1, 0)[i]))
        k = kam(0, -7.6, 5.4, 1.43, 35)
    if aktion == "zehn":
        web = [_web(f.kopf, i) for i, f in enumerate(fs[:7])]
        gus = G.bauen(pos=(3.3, 8.3, 0), tun="lurking", drehung=-0.3)
        gus.wurzel.location = (0.9, 8.8, 1.3)
        gus.grundstellung()
        F.klotz("stufe", (0.9, 8.8, 0.65), (0.7, 0.5, 0.65), (0.78, 0.74, 0.70, 1), bevel=0.03)
        fl = _fliege()
    if aktion == "alarm":
        la = [R.lichtquelle((x, 1.0, 5.0), 0, (1.0, 0.08, 0.05)) for x in (-3, 3)]
        F.klotz("sirenenmast", (2.9, 7.2, 2.6), (0.08, 0.08, 2.6), (0.5, 0.5, 0.56, 1), bevel=0.02)
        sir = F.klotz("sirene", (2.9, 7.2, 5.5), (0.45, 0.30, 0.30), (0.96, 0.16, 0.12, 1), bevel=0.10, glut=1.0)
        bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 0.45, 0.42, 1)
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN':
                o.data.energy *= 0.3

    def posieren(t):
        ruhe(fs, t)
        if aktion == "erstarrt":
            w = B.weich(t, M["winkt"], M["winkt"] + 0.1)
            for i, f in enumerate(fs):
                if i == 4:
                    B.arm(f, 1, (0.6, -0.1, 0.9), (0.45 * B.welle(t, 2.0), -0.1, 1.0), w)
                    B.huepfen(f, t, 1.8, 0.2, w)
                    continue
                if t > M["winkt"] + 0.3:
                    f.zuruecksetzen()
                beide(f, (0.45, -0.6, 0.0), (0.1, -0.5, 1.0), B.weich(t, M["winkt"] + 0.15, M["winkt"] + 0.25))
                B.glotzen(f, B.weich(t, M["winkt"] + 0.15, M["winkt"] + 0.25))
        elif aktion == "ich":
            f = fs[0]
            f.wurzel.rotation_euler.z += 2.6 * (B.weich(t, 0.3, 0.55) - B.weich(t, 1.0, 1.25))
            w = B.weich(t, M["zeigt"], M["zeigt"] + 0.12)
            _ich(f, w)
            B.glotzen(f, w)
            f.kopf.rotation_euler.y += 0.16 * w
        elif aktion == "zehn":
            for i, f in enumerate(fs):
                f.zuruecksetzen()
                B.blinzeln(f, t, i * 0.7, 2.4)
                _ich(f)
                B.kopf_drehen(f, 0.35 * (B.welle(t, 0.3, i * 1.9) > 0.5) * (-1) ** i)
        elif aktion in ("haare", "frisur", "heben"):
            z = t * 0.6
            for i, f in enumerate(fs):
                if aktion == "haare":
                    fr[i].rotation_euler.y = 0.16 * B.welle(z, 0.8, i) + 0.10
                    fr[i].scale.x = 1 + 0.06 * B.welle(z, 1.1, i)
                    B.kopf_drehen(f, 0.55 * B.welle(z, 0.35, i * 1.3), 0.08)
                    B.arm(f, 1, (0.8, 0.0, 0.8), (-0.7, 0.1, 0.9), 0.5 + 0.5 * B.welle(z, 0.35, i * 2))
                    for g in f.augen:
                        g.scale.z *= 0.6
                else:
                    auf = B.weich(t, 0.1 + 0.08 * i, 0.7 + 0.08 * i)
                    w = B.weich(t, M["haare"], M["haare"] + 0.6) if aktion == "frisur" else 0
                    B.arm(f, 1, (0.35, -0.65, 0.65), (0.35 * B.welle(t, 1.3, i) * (1 - w), -0.3, 1.0), auf)
                    B.arm(f, 1, (0.60, -0.55, 0.65), (-0.45, -0.10, 1.0), w)
                    B.glotzen(f, 0.6 * (1 - w))
                    if aktion == "frisur":
                        g_ = B.weich(t, M["haare"] + 0.3, M["haare"] + 0.9)
                        fr[i].scale = [max(0.001, g_ * (1 + 0.15 * math.sin(PI * g_)))] * 3
                        fr[i].rotation_euler.y = 0.15 * B.welle(t, 0.7, i) * w
                        B.kopf_drehen(f, 0.4 * w * (-1) ** i, 0.08 * w)
        elif aktion == "alarm":
            an = 0.5 + 0.5 * B.welle(t, 1.8)
            for j, l in enumerate(la):
                l.data.energy = 900 * (an if j else 1 - an)
            sir.rotation_euler.z = t * 9
            for i, f in enumerate(fs):
                s = (-1) ** i
                x = ((-3.8 + 4.2 * t * (0.8 + 0.07 * i) + i * 1.1) % 8.4) - 4.2
                f.wurzel.location.x = x * s
                f.wurzel.location.y = (1.6, 2.6, 3.6, 4.6, 5.4)[i % 5] + 0.4 * (i > 4)
                f.wurzel.rotation_euler.z = s * PI / 2 - s * 0.35
                B.gehen(f, t + i * 0.13, 3.0, arme=(False, False))
                beide(f, (0.6, -0.1, 1.0), (0.4 * B.welle(t, 3, i), 0, 1.0))
                B.bruellen(f, t, 0.9)
        if gus:
            gus.zuruecksetzen()
            B.leben(gus, t)
            _klatscht(gus, t)
            fl(t, (1.9, 8.2, 5.6))
    return Szene(*k, posieren, 3.0, M)


def _web(kopf, seed=0):
    """Spinnweben zwischen Kopf und Schulter."""
    h = F.leer("spinnweben", (0.78, -0.2, 0.55), kopf)
    w = (0.97, 0.97, 1.0, 1)
    for i in range(5):
        a = -1.57 + 0.18 * i + 0.35
        F.klotz("webfaden", (0.42 * math.cos(a), 0, 0.42 * math.sin(a)), (0.45, 0.008, 0.010), w, bevel=0, eltern=h, rot=(0, -a, 0))
    for r in (0.3, 0.55, 0.8):
        for i in range(4):
            a = -1.22 + 0.18 * (i + 0.5)
            F.klotz("webring", (r * math.cos(a), 0, r * math.sin(a)), (0.09 * r, 0.008, 0.010), w, bevel=0, eltern=h, rot=(0, -a + 1.57, 0))
    return h


def haltestelle13(aktion="bus"):
    """bus     die Tante winkt noch, bei "merkt" steht der Bus hinter ihr
    fahrer  der Busfahrer schuettelt langsam den Kopf, bei "zurueck" winkt er
            Gus zu, der draussen nach der Fliege schlaegt"""
    D.tag(seed=1)
    D.hausreihe(13.0, seed=1)
    if aktion == "bus":
        gelb, glas = (0.98, 0.74, 0.16, 1), (0.66, 0.88, 0.98, 1)
        h = F.leer("bus", (0, 7.6, 0))
        F.klotz("bus", (0, 0, 3.0), (4.6, 1.5, 2.4), gelb, bevel=0.20, eltern=h)
        F.klotz("busstreifen", (0, -1.5, 1.5), (4.61, 0.03, 0.14), (0.9, 0.28, 0.28, 1), bevel=0, eltern=h)
        for i in range(4):
            F.klotz("busfenster", (-2.9 + i * 1.95, -1.5, 3.6), (0.80, 0.04, 0.80), glas, bevel=0.03, eltern=h)
        for x in (-2.6, 2.6):
            F.kugel("rad", (x, -1.3, 0.55), 0.55, (0.14, 0.14, 0.16, 1), 3, h).scale.y = 0.35
        gaeste = [P(n, -2.9 + i * 1.95, 6.35, 0, "platt", gross=0.62, z=1.85) for i, n in enumerate(("nachbar", "nachbarin2", "nachbar3", "nachbar2"))]
        ohne_beine(gaeste)
        for g in gaeste:
            g.wurzel.scale.y *= 0.4
            g.wurzel.location.y = 6.02
            g.grundstellung()
        c = P("tante", 0, 2.8, 0, "froh")
        MERKT = 1.0

        def posieren(t):
            a = B.weich(t, 0.0, 0.7)
            h.location.x = 9.5 * (1 - a)
            ruhe([c] + gaeste, t)
            for i, g in enumerate(gaeste):
                g.wurzel.location.x += h.location.x
                blick(g, 0, 2.8, 0.7)
            w = 1 - B.weich(t, MERKT + 0.5, MERKT + 1.0)
            beide(c, (0.75, -0.1, 0.8), (0.55 * B.welle(t, 2.4) * (t < MERKT), -0.1, 1.0), w)
            r = B.weich(t, MERKT, MERKT + 0.35)
            c.wurzel.rotation_euler.z += 0.0
            B.kopf_drehen(c, 1.15 * (r - B.weich(t, MERKT + 0.9, MERKT + 1.1)))
            B.glotzen(c, B.weich(t, MERKT + 0.3, MERKT + 0.4))
        return Szene(*kam(0, -5.0, 3.8, 1.49, 35), posieren, 2.6, dict(merkt=MERKT))
    # Blick durch die Frontscheibe
    gelb = (0.98, 0.74, 0.16, 1)
    F.klotz("busfront", (0, 3.0, 1.1), (3.2, 0.3, 1.15), gelb, bevel=0.15)
    F.klotz("busstirn", (0, 3.0, 5.9), (3.2, 0.3, 0.8), gelb, bevel=0.15)
    for sx in (-1, 1):
        F.klotz("holm", (sx * 2.95, 3.0, 3.6), (0.25, 0.3, 1.8), gelb, bevel=0.08)
        F.kugel("licht", (sx * 2.1, 2.7, 1.1), 0.32, (1.0, 0.96, 0.76, 1), 3, glut=0.8)
    F.klotz("zielschild", (0, 2.66, 5.75), (1.6, 0.05, 0.34), (0.1, 0.1, 0.12, 1), bevel=0.04)
    formen.text("NO.", (0, 2.58, 5.75), 0.50, (1.0, 0.76, 0.2, 1))
    f = gegner.busfahrer(pos=(-0.7, 4.3, 0.35), ausdruck="platt")
    l = F.leer("lenkrad", (-0.7, 3.5, 2.55), rot=(0.5, 0, 0))
    formen.prisma("lenkrad", formen.scheibe(0.62, 20), 0, 0.10, (0.16, 0.16, 0.20, 1), l, 0.03)
    l.rotation_euler = (0.9, 0, 0)
    g = G.bauen(pos=(2.05, 7.6, 0.6), tun="lurking", drehung=-0.5)
    fl = _fliege()
    Z = 1.9

    def posieren(t):
        ruhe([f], t)
        w = B.weich(t, Z, Z + 0.15)
        B.kopf_drehen(f, 0.55 * math.sin(t * 2.6) * (1 - w) + 0.5 * w)
        beide(f, (0.1, -0.8, -0.35), (-0.1, -1.0, 0.1))
        B.arm(f, 1, (0.6, -0.2, 0.7), (0.4 * B.welle(t, 2), -0.1, 1.0), w)
        g.zuruecksetzen()
        B.leben(g, t)
        _klatscht(g, t)
        fl(t, (2.7, 7.0, 5.0))
    return Szene(*kam(0, -2.6, 3.8, 1.55, 35), posieren, 3.0, dict(zurueck=Z))


def rathaus13():
    """Die Gans stempelt bei "stempelt" mit dem Fuss, bei "bart" sitzt der
    Schnauzer, bei "schein" bekommt Carl den Angelschein."""
    wahl._saal()
    wahl._pult(4.9)
    g = X.gans_im_amt((-1.05, 5.3, 2.03), 0.35, 1.2)
    c = P("tante", 1.15, 2.7, 0.0, "schreck")
    ba = [F.klotz("carlbart", (sx * 0.11, -0.76, -0.25), (0.12, 0.05, 0.045), (0.06, 0.06, 0.08, 1), bevel=0.03, eltern=c.kopf, rot=(0, sx * 0.25, 0)) for sx in (-1, 1)]
    sc = F.leer("angelschein")
    F.klotz("schein", (0, 0, 0), (0.80, 0.02, 0.52), (0.72, 0.90, 1.0, 1), bevel=0.02, eltern=sc)
    formen.text("FISHING", (0, -0.035, 0.30), 0.25, (0.12, 0.30, 0.62, 1), sc)
    formen.text("LICENSE", (0, -0.035, 0.08), 0.25, (0.12, 0.30, 0.62, 1), sc)
    formen.text("CARL", (0.22, -0.035, -0.26), 0.32, (0.84, 0.14, 0.16, 1), sc)
    F.klotz("foto", (-0.50, -0.03, -0.22), (0.18, 0.01, 0.20), (0.94, 0.80, 0.68, 1), bevel=0.01, eltern=sc)
    F.klotz("fotobart", (-0.50, -0.045, -0.24), (0.10, 0.01, 0.03), (0.06, 0.06, 0.08, 1), bevel=0, eltern=sc)
    ST, BA, SC = 0.5, 1.0, 1.6

    def posieren(t):
        g.zuruecksetzen()
        g.leben(t)
        a = (t - ST) % 0.9
        hoch = B.weich(a, 0.3, 0.5) * (1 - B.weich(a, 0.8, 0.9))
        g.beine[0].rotation_euler.x = -0.55 - 0.7 * hoch
        ruhe([c], t)
        B.glotzen(c, 1 - B.weich(t, SC, SC + 0.3))
        for i, o in enumerate(ba):
            o.hide_render = o.hide_viewport = t < BA
            k = 1 + 0.9 * math.exp(-max(0, t - BA) * 9)
            o.scale = (k, 1, k)
        c.wurzel.scale.z *= 1 - 0.08 * (B.weich(t, BA, BA + 0.05) - B.weich(t, BA + 0.05, BA + 0.25))
        s = B.weich(t, SC, SC + 0.25)
        B.arm(c, 0, (0.1, -0.9, -0.15), (-0.2, -0.8, 0.4), s)
        sc.location = (B.misch(-3.6, 0.15, s), 1.55, B.misch(3.6, 1.75, s))
        sc.rotation_euler = (-0.05, 0.8 * (1 - s) + 0.06, 0)
    return Szene(*kam(0.1, -4.2, 3.9, 1.47, 35), posieren, 2.6, dict(stempelt=ST, bart=BA, schein=SC))


def kueche13(aktion="carl"):
    """carl       Mama nickt Carl sachlich zu (mom)
    schlimmer  Mama ist zufrieden (mom), ab "drehen" drehen sich alle
               langsam zu ihr um"""
    if aktion == "carl":
        KU.raum()
        m, c = P("mom", -1.15, 2.2 + 4.0, 0.5, "platt"), _carl(x=1.2, y=6.0, d=-0.35, a="platt")
        for o in list(bpy.data.objects):          # ohne Tisch
            if o.name.split(".")[0] in ("tisch", "laeufer", "tischbein"):
                bpy.data.objects.remove(o)
        N = 0.3

        def posieren(t):
            ruhe([m, c], t)
            blick(m, 1.2, 6.0, 0.7)
            m.kopf.rotation_euler.x += 0.22 * an_aus(t, N, N + 0.25, 0.15)
            B.arm(m, 0, (0.2, -0.75, -0.5), (-0.1, -0.9, 0.3))
            blick(c, -1.15, 6.2, 0.6 * B.weich(t, 0.8, 1.0))
        return Szene(*kam(0, -2.0, 3.8, 1.50, 35), posieren, 2.2, dict(nickt=N))
    d = anrufe._kueche()
    d["mom"].wurzel.location.x = 0.3
    d["mom"].grundstellung()
    c = d["carl"] = _carl(x=2.15, y=4.75, d=0, a="neutral")
    F.klotz("stuhl", (2.15, 4.95, 0.75), (0.48, 0.42, 0.07), R.HOLZ, bevel=0.03)
    F.klotz("stuhl", (0.3, 4.95, 0.75), (0.48, 0.42, 0.07), R.HOLZ, bevel=0.03)
    DR = 0.8

    def posieren(t):
        KU._sitzen(d, t)
        c.zuruecksetzen()
        B.sitzen(c, 0.84)
        B.leben(c, t, 0.6)
        m = d["mom"]
        B.arm(m, 0, (0.3, -0.55, -0.6), (-0.9, -0.3, -0.1))
        B.arm(m, 1, (0.3, -0.55, -0.6), (-0.9, -0.3, -0.1))
        for g in m.augen:
            g.scale.z *= 1 - 0.55 * (1 - B.weich(t, DR + 1.3, DR + 1.5))
        m.kopf.rotation_euler.y += 0.05 * B.welle(t, 0.7)
        for i, (f, s) in enumerate(((d["papa"], 1), (d["schwester"], 1), (c, -1))):
            w = B.weich(t, DR + 0.15 * i, DR + 1.0 + 0.15 * i)
            B.kopf_drehen(f, s * (1.15 * w - 0.25 * (1 - w)))
            B.glotzen(f, w)
    return Szene(*kam(0, -4.4, 4.1, 1.43, 35), posieren, 3.0, dict(drehen=DR))


# ------------------------------------------------------------ Feld
def feld13(aktion="wueste"):
    """wueste  frueher: ein Kellner serviert, der Buergermeister sagt es, bei
            "donnert" blitzt es und er friert ein
    see     bei Regen steigt der See, eine Ente schwimmt vorbei
    mais    Mais und ein sehr stolzer Bauer"""
    M = None
    if aktion == "wueste":
        D.tag(himmel=(0.98, 0.84, 0.60, 1), licht=((1.0, 0.94, 0.82, 1), 0.85), boden=False, seed=31)
        sand = (0.94, 0.76, 0.48, 1)
        F.klotz("sand", (0, 14, -0.1), (40, 30, 0.1), sand, bevel=0)
        for i in range(6):
            F.kugel("duene", (-14 + i * 5.5, 22 + 3 * (i % 2), -2.0), 5.0, (0.90, 0.70, 0.42, 1), 3).scale.z = 0.8
        for x, y, s in ((-3.6, 9, 1.0), (3.9, 11, 1.25)):
            g = (0.36, 0.64, 0.36, 1)
            F.klotz("kaktus", (x, y, 1.6 * s), (0.35 * s, 0.35 * s, 1.6 * s), g, bevel=0.15)
            for sx in (-1, 1):
                F.klotz("kaktusarm", (x + sx * 0.65 * s, y, (1.6 + 0.2 * sx) * s), (0.35 * s, 0.2 * s, 0.18 * s), g, bevel=0.1)
                F.klotz("kaktusarm", (x + sx * 0.95 * s, y, (2.0 + 0.2 * sx) * s), (0.17 * s, 0.18 * s, 0.5 * s), g, bevel=0.1)
        m = leute.buergermeister(pos=(-1.15, 3.6, 0), ausdruck="froh")
        k = P("nachbar2", 1.45, 3.2, -0.6, "froh", hemd=(0.98, 0.98, 1, 1), hose=(0.12, 0.12, 0.16, 1))
        F.klotz("fliege", (0, -0.34, 2.55), (0.14, 0.03, 0.07), (0.1, 0.1, 0.13, 1), bevel=0.02, eltern=k.wurzel)
        F.klotz("tischplatte", (-1.15, 2.2, 1.5), (1.1, 0.6, 0.06), (1, 1, 1, 1), bevel=0.03)
        F.klotz("tischfuss", (-1.15, 2.3, 0.75), (0.1, 0.1, 0.75), R.HOLZ, bevel=0.02)
        R.teller(-1.15, 2.1, 1.56, voll=True)
        ta = F.leer("tablett")
        formen.prisma("tablett", formen.scheibe(0.55, 20), 0, 0.05, (0.84, 0.86, 0.92, 1), ta, 0.01)
        F.klotz("glas", (0, 0, 0.25), (0.11, 0.11, 0.2), (0.70, 0.90, 1.0, 1), bevel=0.03, eltern=ta)
        bl = R.lichtquelle((0, -1, 7), 0, (0.85, 0.9, 1.0))
        welt = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]
        w0 = welt.default_value
        M = dict(donnert=1.5)

        def posieren(t):
            r = t - M["donnert"]
            ruhe([m, k], t if r < 0.1 else M["donnert"] + 0.1)
            B.arm(k, 0, (0.3, -0.75, -0.1), (0.0, -0.6, 0.55))
            ta.location = hand(k, 0) + B.Vector((0, -0.05, 0.16))
            zeigt = B.weich(t, 0.5, 0.65)
            B.arm(m, 1, (0.3, -0.85, 0.0), (0.35, -1.0, 0.15), zeigt)
            B.reden(m, t, 1.0 * (0.5 < t < M["donnert"]))
            blick(m, 1.45, 3.2, 0.8)
            blitz = (1.0 if 0 <= r < 0.07 or 0.16 <= r < 0.26 else 0)
            bl.data.energy = 2600 * blitz
            welt.default_value = w0 * (1 - 0.45 * B.weich(r, 0.05, 0.3))
            B.glotzen(m, B.weich(r, 0.05, 0.12))
            B.glotzen(k, B.weich(r, 0.05, 0.12))
        return Szene(*kam(0, -5.2, 3.8, 1.49, 35), posieren, 3.0, M)
    if aktion == "see":
        D.tag(himmel=GRAUHIMMEL, licht=((0.74, 0.82, 0.95, 1), 0.72), boden=False, seed=31)
        F.klotz("sand", (0, 14, -0.1), (40, 30, 0.1), (0.94, 0.76, 0.48, 1), bevel=0)
        for i in range(6):
            F.kugel("duene", (-14 + i * 5.5, 22 + 3 * (i % 2), -2.0), 5.0, (0.90, 0.70, 0.42, 1), 3).scale.z = 0.8
        wa = F.klotz("see", (0, 14, 0), (40, 30, 0.02), (0.24, 0.58, 0.90, 1), bevel=0)
        we = [F.klotz("welle", (0, 0, 0), (0.45, 0.05, 0.012), (0.72, 0.90, 1.0, 1), bevel=0) for _ in range(26)]
        rnd = random.Random(5)
        wo = [(rnd.uniform(-4, 4), rnd.uniform(-1, 14), rnd.random() * 6) for _ in we]
        re = X.regen((0, 3.5), r=3.4, hoehe=8.5, n=170, wolke=False)[1]
        sch = F.leer("schild", (1.9, 6.2, 0))
        F.klotz("pfahl", (0, 0.05, 1.2), (0.08, 0.08, 1.2), R.HOLZ, bevel=0.02, eltern=sch)
        F.klotz("brett", (0, 0, 2.5), (0.95, 0.06, 0.38), R.HOLZ_HELL, bevel=0.04, eltern=sch)
        formen.text("DESERT", (0, -0.08, 2.5), 0.40, (0.45, 0.22, 0.12, 1), sch)
        en = F.leer("ente")
        gelb = (1.0, 0.82, 0.22, 1)
        F.klotz("entenleib", (0, 0, 0.35), (0.72, 0.42, 0.34), gelb, bevel=0.18, seg=4, eltern=en)
        F.klotz("entenschwanz", (-0.72, 0, 0.62), (0.16, 0.24, 0.10), gelb, bevel=0.06, eltern=en, rot=(0, 0.5, 0))
        F.klotz("entenkopf", (0.55, 0, 1.05), (0.36, 0.34, 0.34), gelb, bevel=0.14, seg=4, eltern=en)
        F.klotz("entenschnabel", (1.0, 0, 0.98), (0.18, 0.18, 0.06), (0.98, 0.50, 0.12, 1), bevel=0.03, eltern=en)
        F.klotz("entenauge", (0.68, -0.34, 1.14), (0.07, 0.02, 0.09), (0.05, 0.05, 0.07, 1), bevel=0.02, eltern=en)

        def posieren(t):
            re(t, 1)
            h = 0.02 + 0.55 * min(3.0, t)
            wa.location.z = h
            for o, (x, y, ph) in zip(we, wo):
                o.location = (x + 0.3 * B.welle(t, 0.3, ph), y, h + 0.03)
                o.scale.x = 0.6 + 0.4 * B.welle(t, 0.7, ph)
            en.location = (-3.6 + 1.5 * t, 3.2, h - 0.05 + 0.05 * B.welle(t, 1.2))
            en.rotation_euler = (0.06 * B.welle(t, 0.9), 0.07 * B.welle(t, 1.2), -0.25)
        return Szene(*kam(0, -5.6, 4.2, 1.45, 35), posieren, 3.2)
    D.tag(boden=False, seed=32)
    F.klotz("wiese", (0, 14, -0.1), (40, 30, 0.1), (0.52, 0.70, 0.32, 1), bevel=0)
    halme = []
    for r in range(7):
        for i in range(11):
            x, y = (i - 5) * 1.05 + 0.5 * (r % 2), 4.6 + r * 1.5
            if r == 0 and abs(x) < 0.9:
                continue
            halme.append((X.maishalm((x, y, 0), 1.25 + 0.15 * ((i * 7 + r) % 3)), x + y))
    f = P("haendler", 0, 2.6, 0, "froh", hemd=(0.88, 0.32, 0.28, 1), hose=(0.26, 0.40, 0.66, 1))
    for sx in (-1, 1):
        F.klotz("traeger", (sx * 0.26, -0.335, 2.3), (0.06, 0.02, 0.42), (0.26, 0.40, 0.66, 1), bevel=0.01, eltern=f.wurzel)
    F.klotz("strohkrempe", (0, 0, 0.80), (1.15, 1.05, 0.05), (0.96, 0.82, 0.44, 1), bevel=0.03, eltern=f.kopf)
    F.klotz("strohhut", (0, 0, 1.02), (0.66, 0.60, 0.22), (0.96, 0.82, 0.44, 1), bevel=0.08, eltern=f.kopf)
    ko = F.leer("maiskolben")
    F.klotz("kolben", (0, 0, 0.35), (0.17, 0.17, 0.48), (1.0, 0.82, 0.24, 1), bevel=0.12, eltern=ko)
    for sx in (-1, 1):
        F.klotz("huelle", (sx * 0.15, 0, 0.05), (0.06, 0.15, 0.30), (0.36, 0.66, 0.26, 1), bevel=0.03, eltern=ko, rot=(0, sx * 0.25, 0))

    def posieren(t):
        for h, ph in halme:
            h.rotation_euler.y = 0.05 * B.welle(t, 0.5, ph * 0.6)
        ruhe([f], t)
        B.arm(f, 1, (0.45, -0.5, 0.75), (0.1, -0.25, 1.0))
        B.arm(f, 0, (0.9, 0.1, -0.5), (-0.8, -0.3, -0.45))
        ko.location = hand(f, 1) + B.Vector((0, -0.15, 0.05))
        ko.rotation_euler.y = 0.15 * B.welle(t, 1.0)
        f.wurzel.scale.z *= 1 + 0.03 * B.welle(t, 0.8)
        f.kopf.rotation_euler.x -= 0.12
    return Szene(*kam(0, -4.6, 3.8, 1.49, 35), posieren, 2.5)


def schatten():
    """Etwas sehr Grosses wirft ab "kommt" seinen Schatten auf die Stadt, alle
    schauen langsam nach oben."""
    D.tag(seed=33)
    D.hausreihe(seed=8)
    fs = [P(n, x, y, d) for n, x, y, d in (("mom", 0, 2.6, 0), ("papa", -1.7, 3.6, 0.1), ("schwester", 1.6, 3.4, -0.1), ("nachbar", -2.9, 5.6, 0.2), ("oma", 0.2, 5.4, 0), ("nachbarin", 2.8, 5.6, -0.2))]
    sonnen = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    kraft = [o.data.energy for o in sonnen]
    welt = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]
    w0 = welt.default_value
    # Der Wal selbst, hoch ueber dem Bild: nur sein Schatten ist zu sehen
    ri = sonnen[0].rotation_euler.to_matrix() @ B.Vector((0, 0, 1)) if sonnen else B.Vector((0, 0, 1))
    w = X.Wal((0, 0, 0), s=1.9)
    K = 0.4

    def posieren(t):
        a = B.weich(t, K, K + 1.7)
        w.wurzel.location = B.Vector((B.misch(16, 0.5, a), 4.0, 0.0)) + ri * 17
        for o, e in zip(sonnen, kraft):
            o.data.energy = e * (1 - 0.35 * a)
        welt.default_value = w0 * (1 - 0.40 * a)
        ruhe(fs, t)
        for i, f in enumerate(fs):
            h = B.weich(t, K + 0.8 + 0.12 * i, K + 1.5 + 0.12 * i)
            f.kopf.rotation_euler.x -= 0.42 * h
            B.glotzen(f, 0.8 * h)
    return Szene(*kam(0, -6.4, 4.2, 1.46, 34), posieren, 3.2, dict(kommt=K))


def bett():
    """Nachts im Bett: unter der Decke nur zwei weit offene Augen."""
    S._leer(((0.22, 0.26, 0.56, 1), 0.55))
    S._waende(10, 9, 7.2, (0.40, 0.48, 0.80, 1), seed=3)
    L.dielenboden(10, 9, (0.46, 0.34, 0.34, 1), seed=3, brett=0.6)
    F.klotz("fenster", (-2.2, 8.7, 5.0), (1.0, 0.05, 1.0), (0.10, 0.14, 0.40, 1), bevel=0.02, glut=0.4)
    F.kugel("mond", (-2.0, 8.6, 5.3), 0.42, (1.0, 0.96, 0.78, 1), 3, glut=1.6).scale.y = 0.1
    for a, b in ((1.0, 0.05), (0.05, 1.0)):
        F.klotz("kreuz", (-2.2, 8.6, 5.0), (a, 0.04, b), R.HOLZ_HELL, bevel=0)
    F.klotz("bettrahmen", (0.2, 4.8, 0.55), (2.0, 2.4, 0.35), R.HOLZ, bevel=0.08)
    F.klotz("kopfteil", (0.2, 7.2, 1.9), (2.1, 0.15, 1.5), R.HOLZ, bevel=0.10)
    F.klotz("matratze", (0.2, 4.7, 1.1), (1.9, 2.3, 0.28), (0.94, 0.95, 1.0, 1), bevel=0.12)
    F.klotz("kissen", (0.2, 6.5, 1.65), (1.2, 0.5, 0.35), (1, 1, 1, 1), bevel=0.2, seg=4)
    decke = (0.34, 0.66, 0.56, 1)
    F.klotz("decke_", (0.2, 3.9, 1.5), (1.98, 1.8, 0.30), decke, bevel=0.18, seg=4)
    hb = F.leer("hoehle", (0.2, 4.4, 1.55))
    F.klotz("deckenberg", (0, 0.3, 0.75), (1.30, 1.15, 1.05), decke, bevel=0.45, seg=5, eltern=hb)
    F.klotz("hoehlenloch", (0, -0.84, 0.62), (0.80, 0.08, 0.50), (0.03, 0.03, 0.07, 1), bevel=0.06, eltern=hb)
    au, pu = [], []
    for sx in (-1, 1):
        au.append(F.klotz("auge", (sx * 0.33, -0.94, 0.66), (0.23, 0.02, 0.25), (1, 1, 1, 1), bevel=0.03, eltern=hb, glut=0.7))
        pu.append(F.klotz("pupille", (sx * 0.33, -0.97, 0.66), (0.09, 0.02, 0.10), (0.04, 0.04, 0.06, 1), bevel=0.02, eltern=hb))
    R.lichtquelle((-2.6, 3.0, 5.6), 130, (0.62, 0.74, 1.0))

    def posieren(t):
        zu = max(0.0, an_aus(t, 0.9, 1.0, 0.06) + an_aus(t, 1.25, 1.33, 0.06))
        s = 0.07 * (B.weich(t, 0.4, 0.5) - 2 * B.weich(t, 1.6, 1.7) + B.weich(t, 2.3, 2.4))
        for sx, a, p in zip((-1, 1), au, pu):
            a.scale.z = p.scale.z = max(0.05, 1 - zu)
            p.location.x = sx * 0.33 + s
        hb.scale.z = 1 + 0.02 * B.welle(t, 0.5)
    return Szene(*kam(0.1, -2.6, 3.6, 1.44, 36), posieren, 3.0)
