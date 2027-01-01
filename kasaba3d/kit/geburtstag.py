"""Folge 10: das Geburtstagslied. Opa wird sechs."""
import random
from regie import *
import formen, klasse, besprechung, party, zimmer, gegner, uhren, kueche as KU

GRAU, BRAUN = (0.80, 0.80, 0.82, 1), (0.28, 0.17, 0.11, 1)


def haarfarbe(f):
    """Gibt setzen(w) zurueck: 0 die alte Farbe, 1 grau."""
    for o in f.teile:                      # eigenes Material, sonst ergrauen alle Braunhaarigen
        if o.name.startswith("haar"):
            o.data.materials[0] = o.data.materials[0].copy()
    k = [o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"] for o in f.teile if o.name.startswith("haar")]
    alt = [tuple(i.default_value) for i in k]

    def setzen(w):
        for i, a in zip(k, alt):
            i.default_value = tuple(B.misch(a[j], GRAU[j], w) for j in range(3)) + (1,)
    return setzen


def _tisch(opa=True, kerzen=True, leute_=True):
    KU.raum()
    d = KU.tafelrunde(extra=None, erzaehler=False) if leute_ else {}
    if leute_:
        for o in d["extra"].children_recursive:
            o.hide_render = o.hide_viewport = True
        for o in list(bpy.data.objects):
            if o.name.split(".")[0] in ("thronsitz", "thronfuss", "thronlehne", "thronpolster", "krone", "kronenstein"):
                bpy.data.objects.remove(o)
        for i, n in enumerate(("papa", "schwester", "mom")):
            party.huetchen(d[n], party.BUNT[i])
    party.girlande()
    if opa:
        d["opa"] = P("opa", KU.PLATZ["thron"] + 0.15, 5.1, 0, "froh")
        F.klotz("hocker", (KU.PLATZ["thron"] + 0.15, 5.1, 0.45), (0.45, 0.4, 0.45), R.HOLZ, bevel=0.05)
    to, _ = party.torte((0.25, 2.75, KU.OBEN + 0.02), s=1.15)
    return d, to, X.kerzen(to) if kerzen else None


def _sitzt(d, t):
    KU._sitzen(d, t)
    o = d.get("opa")
    if o:
        o.zuruecksetzen()
        B.sitzen(o, 0.98)
        B.leben(o, t, 1.7)


def _singt(f, t, ph=0.0, w=1.0):
    B.bruellen(f, 0, w * (0.25 + 0.35 * abs(B.welle(t, 1.1, ph))))
    f.wurzel.rotation_euler.y += 0.07 * B.welle(t, 0.55) * w


NAH = kam(0.1, -4.9, 4.2, 1.42, 35)
NAMEN = ("papa", "schwester", "mom", "opa")


def kueche10(aktion="mund"):
    """mund     alle singen, bei "klappt" gehen alle Muender zu
    boden    alle starren auf den Boden, keiner blinzelt
    onkel    der Onkel mit elf Torten, auf jeder steht 39, Gus geht draussen
             mit eigener Torte vorbei
    pusten   Mama pustet bei "pustet" die Kerzen aus, Opa wischt sich die Augen
    weiter   alle starren auf den Boden, Opa singt weiter, bei "fahren" fahren
             alle Koepfe herum
    you      Opa mit ausgebreiteten Armen (spricht als grandpa)
    torten   Torten fliegen ab "fliegt" durchs Fenster
    regen    Karten und Socken regnen
    knie     Mama mit grauen Haaren haelt sich das Knie (mom)
    vertrag  die Torte nah, mit Unterschriftenzeile, bei "schreibt" kommt das X"""
    if aktion == "onkel":
        return _onkel()
    if aktion == "vertrag":
        return _vertrag()
    d, to, ke = _tisch()
    o = d["opa"]
    KLAPPT, PUSTET, FAHREN, FLIEGT = 1.1, 1.0, 1.3, 0.3
    grau = haarfarbe(d["mom"])
    rnd = random.Random(10)
    zeug = []
    traene = F.kugel("traene", (0, 0, 0), 0.09, (0.40, 0.74, 1.0, 1), 2, o.kopf) if aktion in ("pusten", "weiter", "you") else None
    if aktion == "torten":
        for i in range(11):
            h, _ = party.torte((0, 0, 0), s=0.95)
            formen.text("39", (0, -0.64, 0.17), 0.26, (1, 1, 1, 1), h)
            ziel = ((-2.65, 2.9, 1.9), (1.9, 2.8, 1.9), (-1.2, 2.7, 1.9), (-2.2, 2.7, 2.5), (1.3, 2.5, 2.5), (-3.0, 2.6, 3.0), (2.6, 2.6, 2.4),
                    (-0.4, 1.0, 0.1), (1.9, 0.6, 0.1), (-2.0, 0.4, 0.1), (0.7, 0.2, 0.1))[i]
            zeug.append((h, B.Vector((0.9 * (rnd.random() - 0.5), 12.5, 5.2)), B.Vector(ziel), FLIEGT + 0.16 * i, rnd.uniform(-1, 1)))
    if aktion == "regen":
        for i in range(34):
            x, y = rnd.uniform(-3, 3), rnd.uniform(0.3, 4.2)
            if i % 2:
                h = zimmer.socke(party.BUNT[i % 5], (1, 1, 1, 1))
            else:
                h = F.leer("karte")
                F.klotz("karte", (0, 0, 0), (0.34, 0.02, 0.46), party.BUNT[i % 5], bevel=0.01, eltern=h)
                formen.text("YOU ARE OLD", (0, -0.03, 0.15), 0.1, (1, 1, 1, 1), h)
                F.klotz("kartentorte", (0, -0.03, -0.12), (0.16, 0.01, 0.10), (1.0, 0.94, 0.86, 1), bevel=0.01, eltern=h)
            zeug.append((h, x, y, rnd.random(), rnd.uniform(-1, 1)))
    if aktion == "knie":
        d["mom"].wurzel.location = (0.9, 3.2 - 1.9, 0)
        d["mom"].grundstellung()

    def posieren(t):
        _sitzt(d, t)
        an = 1.0
        if aktion == "pusten":
            an = 1 - B.weich(t, PUSTET, PUSTET + 0.15)
        elif aktion in ("torten", "regen", "knie", "weiter", "you", "boden"):
            an = 0.0
        ke(t, an)
        grau(1.0 if aktion in ("knie", "regen") else 0.6 * B.weich(t, 1.0, 2.2) if aktion == "torten" else 0.0)
        fs = [d[n] for n in NAMEN]
        if aktion == "mund":
            for i, f in enumerate(fs):
                zu = B.weich(t, KLAPPT, KLAPPT + 0.06)
                if t < KLAPPT:
                    _singt(f, t, i * 0.2, 1)
                    beide(f, (0.5, -0.5, 0.2), (0.2, -0.4, 1.0), 0.8 if i != 3 else 0)
                B.glotzen(f, zu)
        elif aktion == "boden":
            for i, f in enumerate(fs):
                f.zuruecksetzen()
                B.sitzen(f, (0.80, 1.10, 0.84, 0.98)[i])
                f.kopf.rotation_euler.x += 0.42
                f.kopf.location.z -= 0.08
                B.glotzen(f, 0.5)
        elif aktion == "pusten":
            m = d["mom"]
            w = B.weich(t, PUSTET - 0.5, PUSTET - 0.1)
            b = B.weich(t, PUSTET - 0.05, PUSTET) * (1 - B.weich(t, PUSTET + 0.4, PUSTET + 0.6))
            B.kopf_drehen(m, -0.75, 0)
            m.wurzel.rotation_euler.x += -0.12 * w * (1 - b) + 0.22 * b
            m.wurzel.rotation_euler.y -= 0.12 * b
            B.bruellen(m, 0, 0.35 * b)
            for i in (0, 1):                          # Opa wischt sich die Augen
                B.arm(o, i, (0.3, -0.8, 0.1), (-0.5, -0.45, 0.75 + 0.15 * B.welle(t, 1.6, i)), 1.0 if i == 0 else 0.0)
            for f in fs[:2]:
                _singt(f, t, 0, 1)
        elif aktion in ("weiter", "you"):
            r = t - FAHREN if aktion == "weiter" else 5
            for i, f in enumerate(fs[:3]):
                w = B.weich(r, 0.06 * i, 0.06 * i + 0.1)
                f.kopf.rotation_euler.x += 0.42 * (1 - w)
                B.kopf_drehen(f, (1 if f.wurzel.location.x < 0.3 else -1) * 1.05 * w)
                B.glotzen(f, w)
            _singt(o, t, 0, 1)
            for g in o.augen:
                g.scale.z *= 0.18
            if aktion == "weiter":
                B.arm(o, 1, (0.3, -0.7, -0.4), (-0.7, -0.6, 0.2))
            else:
                beide(o, (1.0, -0.25, 0.25), (1.0, -0.2, 0.5))
                o.wurzel.location.z += 1.45 * B.weich(t, 0, 0.2)
                B.bruellen(o, t, 0.9)
                o.kopf.rotation_euler.x -= 0.12
        elif aktion == "torten":
            for i, f in enumerate(fs):
                B.glotzen(f, B.weich(t, FLIEGT, FLIEGT + 0.1))
                beide(f, (0.7, -0.4, 0.8), (-0.2, -0.3, 1.0), B.weich(t, FLIEGT + 0.1, FLIEGT + 0.3))
                B.bruellen(f, t, 0.5 * B.weich(t, FLIEGT, FLIEGT + 0.2))
            for h, a, z, t0, dr in zeug:
                k = (t - t0) / 0.55
                for c in h.children_recursive:
                    c.hide_render = c.hide_viewport = k <= 0
                k = max(0.0, min(1.0, k))
                h.location = a.lerp(z, k) + B.Vector((0, 0, 0.9 * math.sin(PI * k)))
                h.rotation_euler = (dr * 3 * (1 - k), dr * 2 * (1 - k), dr * 6 * (1 - k))
                e = max(0.0, t - t0 - 0.55)
                h.scale.z = h.scale.x * (1 - 0.35 * math.exp(-e * 9) * (k >= 1))
        elif aktion == "regen":
            for i, f in enumerate(fs):
                B.kopf_drehen(f, 0.3 * B.welle(t, 0.5, i), -0.25)
                beide(f, (0.8, -0.3, 0.4), (-0.3, -0.3, 1.0))
            for h, x, y, ph, dr in zeug:
                k = (t * 0.55 + ph) % 1.0
                h.location = (x + 0.25 * B.welle(t, 0.8, ph * 6), y, 8.2 - 8.4 * k)
                h.rotation_euler = (dr * 1.5 + t * dr * 2, t * dr * 3, dr * 0.8 + 0.6 * B.welle(t, 0.5, ph * 9))
        elif aktion == "knie":
            m = d["mom"]
            m.zuruecksetzen()
            B.leben(m, t, 0.5)
            m.wurzel.rotation_euler.x += 0.28
            m.hueften[0].rotation_euler.x += -1.1 - 0.25 * max(0, B.welle(t, 1.3))
            beide(m, (0.05, -0.75, -0.8), (-0.15, -0.7, -0.7))
            B.kopf_drehen(m, 0.0, 0.05)
            for f in (d["papa"], d["schwester"], o):
                blick(f, 0.9, 1.3)
                B.glotzen(f, 0.8)
        if traene:
            a = (t * 0.8) % 1.0
            traene.location = (-0.42 - 0.1 * a, -0.74, 0.05 - 0.9 * a)
            traene.scale.z = 1.4
    marken = dict(mund=dict(klappt=KLAPPT), pusten=dict(pustet=PUSTET), weiter=dict(fahren=FAHREN), torten=dict(fliegt=FLIEGT)).get(aktion)
    k = {"you": kam(0.35, -3.6, 4.6, 1.52, 36), "knie": kam(0.5, -6.0, 3.8, 1.46, 36), "torten": kam(0.1, -6.0, 4.6, 1.40, 35)}.get(aktion, NAH)
    return Szene(*k, posieren, 3.0, marken)


def _onkel():
    KU.raum()
    party.girlande()
    f = P("nachbar3", 1.55, 4.9, 0, "platt", haar_stil="stacheln", haar_farbe="rot", hemd=(0.98, 0.56, 0.24, 1))
    party.huetchen(f, party.BUNT[1])
    for i in range(11):
        x, y, z = ((-2.4, -1.2, 0.0, 1.2, 2.4)[i % 5] * (1 if i < 5 else 0.96), 2.7 + 0.6 * (i >= 5 and i < 10), KU.OBEN + 0.02)
        if i >= 5:
            x, y, z = (-2.9, -2.0, 2.0, 2.9, -2.45, 2.45)[i - 5], 3.5, KU.OBEN + (0.05 if i < 9 else 0.75)
        h, _ = party.torte((x, y, z), s=0.80)
        F.klotz("topper", (0, -0.1, 0.72), (0.42, 0.03, 0.25), party.BUNT[i % 5], bevel=0.03, eltern=h)
        F.klotz("topperstab", (0, -0.1, 0.45), (0.02, 0.02, 0.1), (1, 1, 1, 1), bevel=0, eltern=h)
        formen.text("39", (0, -0.14, 0.72), 0.42, (1, 1, 1, 1), h)
    gus = G.bauen(pos=(-3, 10.3, 2.6), tun="lurking", drehung=0.9)
    gt, _ = party.torte((0, 0, 0), gus.wurzel, s=0.75)
    gt.location = (0, -0.85, 2.05)
    ke = X.kerzen(gt)

    def posieren(t):
        ruhe([f], t)
        for g in f.augen:
            g.scale.z *= 1
        B.kopf_drehen(f, 0.45 * B.welle(t, 0.3))
        B.arm(f, 1, (0.5, -0.6, -0.2), (-0.1 + 0.3 * B.welle(t, 2), -0.5, 1.0))
        gus.zuruecksetzen()
        gus.wurzel.location.x = -2.6 + 1.5 * t
        gus.wurzel.rotation_euler.z = 0.9
        B.gehen(gus, t, 1.7, arme=(False, False))
        beide(gus, (0.0, -0.9, -0.45), (-0.1, -1.0, 0.0))
        ke(t)
    return Szene(*kam(0.1, -5.4, 4.1, 1.44, 35), posieren, 3.0)


def _vertrag():
    KU.raum()
    h = F.leer("torte", (0, 2.9, KU.OBEN))
    formen.prisma("tortenplatte", formen.scheibe(1.75, 32), 0, 0.05, (0.96, 0.96, 0.98, 1), h, 0.01)
    for z0, z1, c in ((0.05, 0.45, party.TEIG), (0.45, 0.55, party.CREME), (0.55, 0.95, party.TEIG), (0.95, 1.10, party.CREME)):
        formen.prisma("tortenlage", formen.scheibe(1.55, 32), z0, z1, c, h, 0.03)
    for i in range(16):
        a = i * math.tau / 16
        F.kugel("sahne", (1.38 * math.cos(a), 1.38 * math.sin(a), 1.14), 0.15, party.ROSA, 2, h)
    flach = (0, 0, 0)
    formen.text("HAPPY BIRTHDAY", (0, 0.62, 1.12), 0.24, (0.90, 0.14, 0.20, 1), h, rot=flach)
    formen.text("SIGN HERE", (-0.45, 0.02, 1.12), 0.22, (0.35, 0.20, 0.12, 1), h, rot=flach)
    F.klotz("linie", (0, -0.50, 1.115), (0.95, 0.022, 0.01), (0.35, 0.20, 0.12, 1), bevel=0, eltern=h)
    x = [F.klotz("kreuz", (0.40, -0.25, 1.13), (0.26, 0.035, 0.015), (0.90, 0.14, 0.20, 1), bevel=0.01, eltern=h, rot=(0, 0, s * 0.8)) for s in (-1, 1)]
    sp = F.leer("spritztuete", (0, 0, 0), h)
    formen.prisma("tuete", formen.scheibe(0.30, 12), 0.3, 1.0, (0.98, 0.98, 1, 1), sp, 0.05)
    formen.prisma("tuelle", formen.scheibe(0.09, 12), 0.0, 0.3, (0.7, 0.72, 0.78, 1), sp, 0.02)
    F.klotz("haendchen", (0.05, -0.05, 0.75), (0.40, 0.36, 0.22), (0.92, 0.78, 0.66, 1), bevel=0.1, eltern=sp)
    F.klotz("aermelchen", (0.95, 0.05, 0.95), (0.60, 0.28, 0.24), leute.OPA["hemd"], bevel=0.08, eltern=sp, rot=(0, -0.25, 0))
    T = 0.8

    def posieren(t):
        a = B.weich(t, T, T + 0.25)
        b = B.weich(t, T + 0.35, T + 0.6)
        for o, w, s in zip(x, (a, b), (-1, 1)):
            o.scale.x = max(0.001, w)
            o.location.x = 0.40
        if t < T + 0.3:
            px, py = B.misch(0.22, 0.58, a), B.misch(-0.07, -0.43, a)
        else:
            px, py = B.misch(0.22, 0.58, b), B.misch(-0.43, -0.07, b)
        sp.location = (px, py, 1.16 + 0.5 * (1 - B.weich(t, T - 0.3, T)) + 0.9 * B.weich(t, T + 0.7, T + 1.0))
        sp.rotation_euler = (-0.2, 0.3, 0)
    return Szene((0, -0.6, 6.0), 38, (0.78, 0, 0), posieren, 2.5, dict(schreibt=T))


# ------------------------------------------------------------ Kapelle
CHOR = (dict(haut="hell", haar_stil="lang", haar_farbe="blond"), dict(haut="dunkel", haar_farbe="schwarz"), dict(haut="warm", haar_stil="lang", haar_farbe="schwarz"),
        dict(haut="mittel", haar_farbe="braun"), dict(haut="hell", haar_stil="stacheln", haar_farbe="rot"), dict(haut="warm", haar_stil="lang", haar_farbe="grau"))
ROBE = (0.56, 0.20, 0.52, 1)


def _kapelle(dunkel=False):
    S._leer(((0.55, 0.45, 0.85, 1), 0.28) if dunkel else S.RAUMLICHT)
    wand = (0.74, 0.66, 0.92, 1)
    S._waende(11, 9, 7.6, wand, seed=5)
    L.dielenboden(11, 9, (0.70, 0.46, 0.30, 1), seed=5, brett=0.6)
    for x in (-3.2, 3.2):
        for i, c in enumerate(party.BUNT):
            F.klotz("buntglas", (x, 8.72, 2.6 + i * 0.75), (0.62, 0.05, 0.34), c, bevel=0.02, glut=0.5)
        F.klotz("glasrahmen", (x, 8.78, 4.1), (0.76, 0.05, 2.05), R.HOLZ_HELL, bevel=0.03)
    R.teppich(0.0, 2.2, b=1.1, t_=5.0, farbe=(0.80, 0.24, 0.30, 1))
    if not dunkel:
        for x in (-2.4, 2.4):
            R.deckenlampe(x=x, y=4.4, z=6.4, an=True)
    for i, y in enumerate((6.0, 7.5)):
        F.klotz("chorstufe", (0, y + 0.3 * i, 0.22 + 0.30 * i), (4.2, 0.85, 0.22 + 0.30 * i), R.HOLZ, bevel=0.04)


def _chor(drehung, n=10):
    fs = []
    for i in range(n):
        hinten = i >= 5
        kw = CHOR[(i * 5 + hinten) % 6]
        f = F.figur(name="chor%d" % i, pos=((i % 5 - 2) * 1.55 + 0.35 * hinten - 0.17, 6.0 if not hinten else 7.6, 0.44 if not hinten else 1.04),
                    drehung=drehung, hemd=ROBE, hose=ROBE, gross=0.82, **kw)
        F.klotz("kragen", (0, -0.335, 2.58), (0.28, 0.02, 0.10), (1, 1, 1, 1), bevel=0.02, eltern=f.wurzel)
        fs.append(f)
    return fs


def kapelle10(aktion="rueckwaerts"):
    """rueckwaerts  der Chor von hinten, der Chorleiter dirigiert zu uns
    dreht        dramatisches Licht, bei "dreht" dreht sich der Chor um
    singt        alle singen, Mamas Haare werden ab "braun" wieder braun, Gus
                 schleicht in die letzte Reihe
    schrumpft    Opa schrumpft neben Mama in fuenf Stufen ab "schrumpft"
    saft         der winzige Opa stampft auf (spricht als grandpa)"""
    dunkel = aktion == "dreht"
    _kapelle(dunkel)
    T = dict(dreht=0.8, singt=1.0, schrumpft=0.5).get(aktion, 0)
    ch = _chor(PI if aktion in ("rueckwaerts",) else 0)
    le = None
    if aktion == "rueckwaerts":
        # Kamera hinter dem Chor: die Saenger vorn, der Chorleiter dahinter
        for i, f in enumerate(ch):
            h = i >= 5
            f.wurzel.location = ((i % 5 - 2) * 1.6 + 0.35 * h, 3.4 if h else 4.8, 0)
            f.grundstellung()
        le = gegner.chorleiter(pos=(0, 7.2, 1.05), ausdruck="schreck")
    lampen = []
    if dunkel:
        for x in (-2.2, 0, 2.2):
            lampen.append(R.lichtquelle((x, 3.4, 6.4), 0, (1.0, 0.86, 0.60)))
    m = o = gus = None
    if aktion in ("singt", "schrumpft", "saft"):
        m = P("mom", -1.15, 3.2, 0.15, "froh")
        grau = haarfarbe(m)
    if aktion == "schrumpft":
        o = P("opa", 1.05, 3.2, -0.15, "froh")
        o2 = X.opa_klein(pos=(1.05, 3.2, 0), drehung=-0.15)
    if aktion == "saft":
        o = X.opa_klein(pos=(0.5, 2.3, 0), ausdruck="wut", gross=0.62)
        m.wurzel.location = (-1.3, 4.2, 0)
        m.grundstellung()
    if aktion == "singt":
        gus = G.bauen(pos=(5, 7.7, 1.04), tun="lurking", drehung=0)

    def posieren(t):
        ruhe(ch, t)
        for i, f in enumerate(ch):
            if aktion == "saft":
                B.glotzen(f, 0.7)
                blick(f, 0.5, 2.3)
                continue
            if aktion == "schrumpft" and t > T + 1.9:
                B.glotzen(f, 1)
                continue
            dr = PI * (1 - B.weich(t, T + 0.03 * i, T + 0.2 + 0.03 * i)) if dunkel else None
            if dunkel:
                f.wurzel.rotation_euler.z = dr
            _singt(f, t, (i % 3) * 0.5, 1.0 if not dunkel or t > T + 0.4 else 0.0)
            f.wurzel.location.z += 0.06 * abs(B.welle(t, 1.1, i)) * (aktion != "dreht")
            beide(f, (0.15, -0.75, -0.4), (-0.25, -0.8, 0.4))
        for l in lampen:
            l.data.energy = 8 + 300 * B.weich(t, T, T + 0.15)
        if le:
            le.zuruecksetzen()
            B.leben(le, t, 0.3)
            beide(le, (0.7, -0.5, 0.2 + 0.5 * B.welle(t, 1.1)), (0.3 * B.welle(t, 1.1), -0.5, 1.0))
            B.kopf_drehen(le, 0.25 * B.welle(t, 0.5))
        if m:
            m.zuruecksetzen()
            B.leben(m, t, 0.5)
            grau(1 - B.weich(t, T, T + 0.9) if aktion == "singt" else 0.0)
            if aktion == "singt":
                w = B.weich(t, T + 0.9, T + 1.1)
                B.arm(m, 1, (0.9, -0.2, 0.5), (-0.8, -0.1, 0.7), B.weich(t, T, T + 0.2))
                B.arm(m, 0, (0.3, -0.5, 1.0), w=w)
                B.huepfen(m, t, 2.0, 0.25, w)
            else:
                blick(m, 0.9, 2.6, B.weich(t, T + 1.2, T + 1.5) if aktion == "schrumpft" else 1.0, -0.25)
                B.glotzen(m, B.weich(t, T + 1.6, T + 1.7) if aktion == "schrumpft" else 0.5)
        if aktion == "schrumpft":
            k = min(5, max(0, int((t - T) / 0.4) + 1)) if t >= T else 0
            r = (t - T) % 0.4 if 0 < k < 5 or t < T + 2.0 else 1
            klein = k >= 5
            o.zeigen(not klein)
            o2.zeigen(klein)
            for f in (o, o2):
                f.zuruecksetzen()
                B.leben(f, t, 1.3)
                _singt(f, t, 0, 1.0 if not klein else 0.0)
            s = (1.0, 0.94, 0.87, 0.81, 0.75, 1.0)[k] * (1 + (0.07 * math.exp(-r * 12) if t >= T else 0))
            o.wurzel.scale = [v * s for v in o.wurzel.scale]
            if klein:
                B.kopf_drehen(o2, 0.5 * B.welle(t, 1.0), 0)
                B.glotzen(o2, 1)
        if aktion == "saft":
            ruhe([o], t)
            z = abs(B.welle(t, 1.6))
            o.hueften[0].rotation_euler.x -= 0.9 * z
            o.wurzel.location.z += 0.06 * z
            beide(o, (0.35, 0.1, -1.0), (0.2, -0.2, -0.8 + 0.5 * z))
            o.kopf.rotation_euler.x -= 0.10
        if gus:
            gus.zuruecksetzen()
            a = min(1.0, t / 2.2)
            B.leben(gus, t, 0.2)
            gus.wurzel.location.x = B.misch(5.2, 1.95, a)
            gus.wurzel.location.y = 8.3
            gus.wurzel.rotation_euler.z = -1.3 * (1 - B.weich(a, 0.92, 1.0))
            if a < 1:
                B.gehen(gus, t, 2.0)
            B.kopf_drehen(gus, 0.7 * B.welle(t, 1.0) * (a < 1))
            _singt(gus, t, 0, 1.0 * (a >= 1))
    marken = dict(dreht=dict(dreht=T), singt=dict(braun=T), schrumpft=dict(schrumpft=T)).get(aktion)
    k = dict(rueckwaerts=kam(0, -4.6, 4.2, 1.50, 35), saft=kam(0.1, -3.6, 3.0, 1.52, 35)).get(aktion, kam(0, -5.0, 3.8, 1.49, 35))
    return Szene(*k, posieren, 3.5 if aktion == "schrumpft" else 3.0, marken)


# ------------------------------------------------------------ Schule
def _zimmer10():
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (0.98, 0.84, 0.50, 1), seed=15)
    L.fliesenboden(13, 9, a=(0.94, 0.90, 0.80, 1), b=(0.46, 0.66, 0.84, 1), seed=15, kachel=1.2, vorn=-7.0)
    klasse._tafel()
    R.deckenlampe(x=-2.8, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.8, y=4.6, z=6.4, an=True)


def klasse10(aktion="opa"):
    """opa       winziger Opa mit Schulranzen lacht viel zu laut
    kalender  die Lehrerin laechelt neben einem Kalender von 1969 (teacher)
    sams      Opa sitzt zwischen lauter Sams, alle schauen ihn an"""
    _zimmer10()
    kreide = (0.96, 0.97, 0.94, 1)
    if aktion == "kalender":
        f = F.figur(name="lehrerin", pos=(1.25, 5.0, 0), drehung=-0.1, ausdruck="froh", **klasse.LEHRERIN)
        F.klotz("kalender", (-1.35, 8.4, 4.2), (1.15, 0.05, 1.5), (0.95, 0.90, 0.74, 1), bevel=0.02)
        F.klotz("kalenderkopf", (-1.35, 8.33, 5.25), (1.15, 0.03, 0.42), (0.88, 0.24, 0.22, 1), bevel=0.01)
        formen.text("JULY 1969", (-1.35, 8.28, 5.25), 0.38, (1, 1, 1, 1))
        for i in range(28):
            F.klotz("tag", (-2.22 + (i % 7) * 0.29, 8.33, 4.55 - (i // 7) * 0.40), (0.11, 0.02, 0.15), (1, 0.98, 0.9, 1) if i != 19 else (0.98, 0.72, 0.2, 1), bevel=0)
        F.kugel("spinnwebe", (-0.4, 8.3, 5.6), 0.05, (1, 1, 1, 1), 1)

        def posieren(t):
            ruhe([f], t)
            B.arm(f, 0, (0.9, 0.3, 0.1), w=B.weich(t, 0.2, 0.4))
            beide(f, (0.1, -0.8, -0.5), (-0.2, -0.9, 0.0), 0.0)
            f.kopf.rotation_euler.y += 0.08 * B.welle(t, 0.5)
            # Auge zuckt
            f.augen[0].scale.z *= 1 - 0.55 * (B.welle(t, 3.5) > 0.3) * (B.welle(t, 0.4) > 0)
        return Szene(*kam(0, -3.4, 3.7, 1.53, 35), posieren, 2.5)
    o = X.opa_klein(pos=(0, 2.6 if aktion == "opa" else 3.4, 0))
    ks = []
    if aktion == "opa":
        pl = [(-2.0, 5.2), (2.0, 5.2), (-0.9, 6.9), (1.0, 6.9)]
        ks = [besprechung.kind(i, pos=(x, y, 0), drehung=-0.1 * x, ausdruck="platt") for i, (x, y) in enumerate(pl)]
        formen.text("WELCOME SAM", (0, 8.49, 4.6), 0.62, kreide, breit=5.4)
    else:
        formen.text("SAM SAM SAM SAM", (0, 8.49, 5.1), 0.55, kreide, breit=5.6)
        formen.text("SAM SAM SAM SAM", (0, 8.49, 4.3), 0.55, kreide, breit=5.6)
        n = 0
        for r, y in enumerate((3.4, 4.9, 6.3, 7.6)):
            for k in range(5):
                x = (k - 2) * 1.55 + 0.3 * (r % 2)
                F.klotz("pult", (x, y - 0.85, 0.95 + 0.12 * r), (0.62, 0.34, 0.05), R.HOLZ_HELL, bevel=0.02)
                F.klotz("pultbein", (x, y - 0.75, 0.47), (0.06, 0.06, 0.47 + 0.1 * r), R.HOLZ, bevel=0.01)
                if r == 0 and k == 2:
                    continue
                f = besprechung.kind(n * 5 + r, pos=(x, y, 0.12 * r), ausdruck="platt")
                ks.append(f)
                n += 1

    def posieren(t):
        ruhe([o] + ks, t)
        if aktion == "opa":
            l = abs(B.welle(t, 2.2))
            B.bruellen(o, 0, 0.6 + 0.4 * l)
            o.kopf.rotation_euler.x -= 0.25 + 0.08 * l
            o.wurzel.location.z += 0.10 * l
            beide(o, (0.35, -0.5, -0.8), (-0.6, -0.6, -0.1))
            for g in o.augen:
                g.scale.z *= 0.30
            for k in ks:
                B.glotzen(k, 0.5)
                blick(k, 0, 2.6)
        else:
            w = B.weich(t, 0.7, 0.85)
            for i, k in enumerate(ks):
                blick(k, 0, 3.4, w)
            beide(o, (0.1, -0.7, -0.7), (-0.2, -1.0, 0.0))
            B.arm(o, 1, (0.2, -0.3, 1.0), (0.3 * B.welle(t, 2.4), 0, 1.0), B.weich(t, 1.0, 1.2))
            B.huepfen(o, t, 2.0, 0.15, B.weich(t, 1.0, 1.2))
    return Szene(*(kam(0, -3.0, 2.9, 1.53, 35) if aktion == "opa" else kam(0, -4.6, 4.2, 1.45, 35)), posieren, 3.0)


def uhrmann():
    """Eine Uhr mit Armen und Beinen nickt stolz und kassiert den Applaus."""
    S._leer(S.RAUMLICHT)
    S._waende(11, 9, 7.4, (0.44, 0.74, 0.78, 1), seed=8)
    L.dielenboden(11, 9, (0.70, 0.46, 0.30, 1), seed=5, brett=0.6)
    R.deckenlampe(x=-2.4, y=4.6, z=6.3, an=True)
    R.deckenlampe(x=2.4, y=4.6, z=6.3, an=True)
    rnd = random.Random(4)
    for i in range(11):
        uhren.Uhr(((i % 4 - 1.5) * 2.1 + 0.4 * (i // 4 % 2), 8.6, 3.0 + 1.5 * (i // 4)), 0.5 + 0.12 * rnd.random(), party.BUNT[i % 5], rnd.uniform(0, 12))
    uh = []

    def bau(w, k):
        u = uhren.Uhr((0, 0.25, 0.0), 1.35, (0.95, 0.74, 0.24, 1), 10.2, eltern=k)
        uh.append(u)
        t = [o for o in u.halter.children_recursive if o.type == 'MESH']
        for sx in (-1, 1):
            t.append(F.kugel("glocke", (sx * 0.75, 0.25, 1.30), 0.40, (0.95, 0.74, 0.24, 1), 3, k))
        t.append(F.klotz("rumpf", (0, 0, 2.0), (0.42, 0.25, 0.55), (0.90, 0.30, 0.28, 1), bevel=0.12, eltern=w))
        for o in k.children:
            if o.name.split(".")[0] in ("auge_w", "pupille", "braue", "mund"):
                o.location.y += 0.52
        return t
    f = zimmer.moebelfigur("uhr", bau, (0.90, 0.30, 0.28, 1), pos=(0, 3.0, 0), ausdruck="froh")

    def posieren(t):
        ruhe([f], t)
        uh[0].stellen(10.2 + t * 0.25)
        beide(f, (0.9, 0.1, -0.5), (-0.8, -0.3, -0.45))           # Haende in die Hueften
        n = 0.5 + 0.5 * B.welle(t, 0.9)
        f.kopf.rotation_euler.x += 0.20 * n - 0.12
        B.arm(f, 1, (0.7, -0.5, -0.3), (-1.0, -0.5, 0.2), B.weich(t, 1.3, 1.5))   # Hand aufs Herz
        for g in f.augen:
            g.scale.z *= 0.6
    return Szene(*kam(0, -3.8, 3.5, 1.51, 35), posieren, 2.5)


def flur10(aktion="schwelle"):
    """schwelle  kleine Fuesse an der Schwelle, der Boden glueht ab "glueht"
    schaut    der kleine Opa vor dem Glutboden dreht den Kopf zu uns"""
    S._leer(S.RAUMLICHT)
    for y in (1.0, 6.0):
        R.deckenlampe(x=0, y=y, z=6.2, an=True)
    S._waende(5.0, 12, 7.0, (0.98, 0.66, 0.58, 1), seed=9)
    L.fliesenboden(5.0, 12, a=(0.94, 0.90, 0.80, 1), b=(0.56, 0.72, 0.62, 1), seed=9, kachel=1.2, vorn=-7.0)
    for sx in (-1, 1):
        for i in range(4):
            F.klotz("spind", (sx * 4.5, 3.4 + i * 2.0, 2.3), (0.4, 0.9, 2.3), party.BUNT[(i + (sx > 0) * 2) % 5], bevel=0.06)
    nah = aktion == "schwelle"
    y0 = 1.6
    F.klotz("schwelle", (0, y0, 0.06), (5.0, 0.22, 0.08), R.HOLZ_HELL, bevel=0.03)
    glut = X.gluehboden(5.0, y0 + 0.3, 11.5, seed=3, licht=70)
    o = X.opa_klein(pos=(0, y0 - 0.6, 0), drehung=PI, ausdruck="neutral")
    T = 0.8 if nah else -1
    DREHT = 0.9

    def posieren(t):
        glut(t, B.weich(t, T, T + 0.5))
        ruhe([o], t)
        if nah:
            z = B.weich(t, 0.2, 0.4) * (1 - B.weich(t, T + 0.2, T + 0.35))
            o.hueften[1].rotation_euler.x -= 0.55 * z
            o.wurzel.location.y -= 0.5 * B.weich(t, T + 0.25, T + 0.4)
        else:
            w = B.weich(t, DREHT, DREHT + 0.5)
            o.wurzel.rotation_euler.z = PI * (1 - w)
            B.glotzen(o, w * 0.5)
            o.wurzel.location.y = y0 - 0.9
    if nah:
        return Szene(*kam(0, -2.4, 0.95, 1.50, 38), posieren, 2.5, dict(glueht=T))
    return Szene(*kam(0, -4.6, 2.8, 1.53, 35), posieren, 2.5, dict(dreht=DREHT))
