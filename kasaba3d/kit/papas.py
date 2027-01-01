"""Folge 7: Papas Fritas am Strand. Ergaenzt die Szenen aus gusstrand und die
Postkarte aus zimmer, die alten Dateien bleiben, wie sie sind."""
from regie import *
import formen, gusstrand, zimmer, gusfries as FR

ROT, WEISS = FR.ROT, (1, 1, 1, 1)
GELB = (1.0, 0.80, 0.20, 1)
BRAUN = (0.96, 0.54, 0.14, 1)
TAKT = 148 / 60                                  # Tempo der Folge


def bude(x, y, s=1.0, d=0.0, hoch=0.0):
    """Pommesbude mit Schild, 3.4 breit. hoch setzt das Schild auf Stangen,
    damit es ueber den Koepfen davor zu lesen ist."""
    h = F.leer("pommesbude", (x, y, 0), rot=(0, 0, d))
    h.scale = (s,) * 3
    for i in range(7):
        F.klotz("budenbrett", ((i - 3) * 0.46, -0.80, 0.80), (0.225, 0.08, 0.80), (ROT, WEISS)[i % 2], bevel=0.02, eltern=h)
    F.klotz("budenwand", (0, 0.85, 1.9), (1.62, 0.08, 1.9), (0.98, 0.72, 0.36, 1), bevel=0.02, eltern=h)
    for sx in (-1, 1):
        F.klotz("budenwand", (sx * 1.56, 0, 1.9), (0.08, 0.86, 1.9), (0.98, 0.88, 0.62, 1), bevel=0.02, eltern=h)
    F.klotz("budentheke", (0, -0.90, 1.66), (1.80, 0.34, 0.08), R.HOLZ_HELL, bevel=0.03, eltern=h)
    for i in range(7):                            # Markise
        F.klotz("markise", ((i - 3) * 0.50, -1.02, 3.28), (0.25, 0.52, 0.06), (ROT, WEISS)[i % 2], bevel=0.02, eltern=h, rot=(0.38, 0, 0))
        F.klotz("markise", ((i - 3) * 0.50, -1.50, 2.98), (0.25, 0.04, 0.13), (ROT, WEISS)[i % 2], bevel=0.03, eltern=h)
    F.klotz("budendach", (0, 0, 3.70), (1.80, 1.0, 0.10), ROT, bevel=0.04, eltern=h)
    for sx in (-1, 1) if hoch else ():
        F.klotz("schildstange", (sx * 1.2, -0.3, 3.9 + hoch / 2), (0.08, 0.08, 0.3 + hoch / 2), WEISS, bevel=0.02, eltern=h)
    F.klotz("budenschild", (0, -0.72, 4.42 + hoch), (1.95, 0.10, 0.62), GELB, bevel=0.10, eltern=h, glut=0.15)
    F.klotz("budenschild", (0, -0.66, 4.42 + hoch), (2.05, 0.08, 0.72), ROT, bevel=0.10, eltern=h)
    for i, tx in enumerate(("PAPAS", "FRITAS")):
        formen.text(tx, (0, -0.85, 4.70 + hoch - 0.55 * i), 0.62, (0.78, 0.10, 0.12, 1), h)
    FR.pommes(2.0, 13, 2, h, (0, -0.55, 5.62 + hoch))
    for i, px in enumerate((-1.15, 0.0, 1.15)):
        FR.pommes(0.95, 9, i, h, (px, -0.90, 1.98))
    return h


def tanzpommes(plaetze):
    """Riesige Pommes mit Beinchen. setzen(t) laesst sie im Takt tanzen."""
    al = []
    for i, (x, y, z, s) in enumerate(plaetze):
        h = F.leer("tanzpommes", (x, y, z))
        h.scale = (s,) * 3
        c = FR.POMMES[i % 3]
        teile = []
        eltern = h
        for j in range(4):                       # vier Glieder, damit sie sich biegt
            g = F.leer("pommesglied", (0, 0, 0.36 if j == 0 else 0.44), eltern)
            F.klotz("pommes", (0, 0, 0.22), (0.235, 0.235, 0.27), c, bevel=0.05, eltern=g)
            teile.append(g)
            eltern = g
        kopf = teile[3]
        for sx in (-1, 1):
            F.klotz("pommesauge", (sx * 0.11, -0.24, 0.20), (0.085, 0.02, 0.10), WEISS, bevel=0.02, eltern=kopf)
            F.klotz("pommespupille", (sx * 0.11, -0.265, 0.20), (0.035, 0.01, 0.05), (0.06, 0.05, 0.08, 1), bevel=0.01, eltern=kopf)
        F.klotz("pommesmund", (0, -0.245, 0.02), (0.09, 0.015, 0.045), (0.60, 0.14, 0.12, 1), bevel=0.02, eltern=kopf)
        glied = []
        for sx in (-1, 1):
            a = F.leer("pommesarm", (sx * 0.24, 0, 0.16), teile[2])
            F.klotz("pommesarm", (0, 0, -0.28), (0.045, 0.045, 0.30), (0.62, 0.34, 0.10, 1), bevel=0.02, eltern=a)
            b = F.leer("pommesbein", (sx * 0.12, 0, 0.40), h)
            F.klotz("pommesbein", (0, 0, -0.18), (0.045, 0.045, 0.20), (0.62, 0.34, 0.10, 1), bevel=0.02, eltern=b)
            F.klotz("pommesschuh", (0, -0.06, -0.37), (0.085, 0.14, 0.05), ROT, bevel=0.03, eltern=b)
            glied.append((a, b, sx))
        al.append((h, teile, glied, (x, y, z)))

    def setzen(t):
        for i, (h, te, gl, (x, y, z)) in enumerate(al):
            s = B.welle(t, TAKT / 2, (i % 2) * PI)
            k = abs(B.welle(t, TAKT / 2, PI / 2))
            h.location = (x + 0.12 * s, y, z + 0.22 * k)
            for g in te:
                g.rotation_euler = (0, 0.15 * s, 0)
            for a, b, sx in gl:
                a.rotation_euler = (0, -sx * (1.9 + 0.7 * s * sx), 0)       # Arme hoch, abwechselnd
                b.rotation_euler = (0.5 * s * sx, 0, 0)
    return setzen


def _note(x, y, z, s, c):
    """Achtelnote, schwebt beim Singen nach oben."""
    h = F.leer("musiknote", (x, y, z))
    h.scale = (s,) * 3
    k = F.kugel("notenkopf", (0, 0, 0), 0.20, c, 3, h)
    k.scale = (1.15, 0.5, 0.85)
    F.klotz("notenhals", (0.18, 0, 0.42), (0.035, 0.05, 0.42), c, bevel=0.01, eltern=h)
    F.klotz("notenfahne", (0.32, 0, 0.74), (0.16, 0.05, 0.07), c, bevel=0.02, eltern=h, rot=(0, 0.5, 0))
    return h


def _singen():
    """Drei Pommes gross im Bild singen und tanzen, bei "solo" springt die
    mittlere nach vorn und singt in die Kamera."""
    wellen = gusstrand._strand()
    bude(0.0, 11.5, 1.10, 0.0, 1.9)
    hinten = tanzpommes(((-3.0, 8.6, 0, 1.1), (3.0, 8.6, 0, 1.1)))
    X = (-1.22, 0.0, 1.22)
    vorn = [tanzpommes(((x, y, 0, g),)) for x, y, g in zip(X, (3.5, 2.9, 3.5), (1.55, 1.75, 1.55))]
    alle = [o for o in bpy.data.objects if o.name.split(".")[0] == "tanzpommes" and o.type == 'EMPTY']
    stars = sorted((o for o in alle if o.location.y < 5), key=lambda o: o.location.x)
    teil = lambda h, n: [o for o in h.children_recursive if o.name.split(".")[0] == n]
    gesicht = []
    for h in stars:
        m = teil(h, "pommesmund")[0]
        m.location.z = -0.05                     # Platz fuer den offenen Mund
        zu = F.klotz("pommeszunge", (0, -0.262, -0.10), (0.05, 0.01, 0.03), (1.0, 0.46, 0.48, 1), bevel=0.01, eltern=m.parent)
        gesicht.append((m, m.scale.copy(), zu, [(o, o.scale.copy()) for o in teil(h, "pommesauge") + teil(h, "pommespupille")]))
    noten = [(_note(0, 0, 0, 0.75, c), i) for i, c in enumerate(((1.0, 0.24, 0.42, 1), (0.50, 0.26, 0.90, 1), (1.0, 0.50, 0.10, 1), (0.10, 0.62, 0.40, 1)))]
    SO = 1.62                                    # vierter Schlag

    def posieren(t):
        wellen(t)
        hinten(t)
        w = B.weich(t, SO - 0.25, SO)
        for i, (f, h, (m, ms, zu, au)) in enumerate(zip(vorn, stars, gesicht)):
            f(t)                                 # alle in dieselbe Richtung, sonst verdecken sie sich
            # Silben: zweimal pro Schlag auf, jede Pommes etwas anders lang
            auf = abs(math.sin(PI * TAKT * t + 0.35 * i)) ** 0.7
            if i == 1:
                h.location.y -= 2.3 * w
                h.location.z += 0.9 * math.sin(PI * w) - 0.75 * w
                auf = auf * (1 - 0.3 * w) + 0.3 * w
            else:
                h.location.x += (-0.22, 0, 0.22)[i] * w
            h.rotation_euler = (0, 0, 0.25 * B.welle(t, TAKT / 4, i * 2.0))
            m.scale = (ms.x * (1.25 - 0.35 * auf), ms.y, ms.z * (0.35 + 2.1 * auf))
            zu.location.z = -0.05 - 0.06 * auf
            FR._zeigen(zu, auf > 0.55)
            lid = 0.18 if (t * TAKT + i) % 8 > 6.6 else 1.0          # Augen zu beim langen Ton
            for o, q in au:
                o.scale = (q.x, q.y, q.z * lid)
        for h, i in noten:
            k = (t * 0.55 + i * 0.25) % 1.0
            sx = (-1, 1)[i % 2]
            h.location = (sx * (1.45 + 0.12 * B.welle(t, 1.1, i)), 3.2, 3.1 + 2.6 * k)
            h.scale = (0.75 * math.sin(PI * k) ** 0.5 + 0.001,) * 3
            h.rotation_euler = (0, 0.3 * B.welle(t, 1.2, i), 0)
    return Szene((0, -5.0, 2.7), 36, (1.56, 0, 0), posieren, 3.6, dict(solo=SO))


# Bude (x, y, Groesse), dann die tanzenden Pommes (x, y, z, Groesse)
ORTE = dict(
    sonnt=((-0.5, 11.0, 1.12, 1.5), ((-3.6, 9.0, 0, 1.2), (1.0, 9.6, 0, 1.25), (2.5, 9.0, 0, 1.15), (3.5, 8.4, 0, 1.1))),
    judo=((0.0, 11.5, 1.10, 1.2), ((-2.9, 9.4, 0, 1.15), (-2.1, 9.9, 0, 1.0), (2.2, 9.9, 0, 1.05), (3.0, 9.3, 0, 1.15))),
    jacken=((-1.6, 11.0, 1.10), ((-3.4, 8.8, 0, 1.1), (-2.4, 8.8, 0, 1.2), (-1.4, 8.8, 0, 1.1), (3.0, 9.2, 0, 1.2))),
    urlaub=((1.55, 11.0, 1.0), ((-2.4, 8.4, 0, 1.2), (-1.55, 8.9, 0, 1.0), (1.6, 7.6, 0, 1.1), (2.5, 7.4, 0, 1.15))),
    kampf=((0.0, 11.0, 1.12, 0.9), ((-2.9, 8.8, 0, 1.2), (-2.0, 9.3, 0, 1.05), (1.9, 9.3, 0, 1.05), (2.9, 8.8, 0, 1.2))),
    sitzt=((1.9, 12.0, 1.0, 0.7), ((-1.9, 9.6, 0, 1.1), (2.0, 9.2, 0, 1.1), (3.0, 9.0, 0, 1.15))),
    nah=((1.7, 13.0, 1.0), ((-2.2, 9.5, 0, 1.1), (2.3, 9.2, 0, 1.15))),
    lippe=((-1.4, 11.0, 0.95), ((-1.8, 8.2, 0, 1.0), (1.7, 8.2, 0, 1.0))),
    weinen=((0.1, 12.0, 1.05, 1.3), ((-2.3, 10.0, 0, 1.1), (2.4, 10.0, 0, 1.1))),
    braun=((1.5, 11.0, 1.0), ((0.35, 8.4, 0, 1.0), (1.3, 8.1, 0, 1.1), (2.2, 8.5, 0, 1.0))),
    tuer=((0.05, 11.5, 0.80, 1.7), ((-2.4, 8.4, 0, 1.0), (2.0, 8.4, 0, 1.1), (2.8, 8.0, 0, 1.0))))


def strand(aktion="sonnt"):
    """Wie gusstrand.strand, ab "sonnt" stehen hinten die Bude PAPAS FRITAS
    und tanzende Pommes. urlaub: Pommestuete statt Cocktail. braun: Gus ist
    goldbraun, bei "landet" setzt sich die Moewe neben ihn und starrt (gus).
    singen: drei Pommes gross, Mund auf und zu, bei "solo" springt die
    mittlere nach vorn. Fuer die 3 Sekunden ohne Ton."""
    if aktion == "singen":
        return _singen()
    sz = gusstrand.strand(aktion)
    if aktion not in ORTE:
        return sz
    (x, y, s, *hoch), po = ORTE[aktion]
    bude(x, y, s, 0.06 * (-1 if x > 0 else 1), *hoch)
    tanz = tanzpommes(po)
    marken = dict(sz.marken)
    extra = lambda t: None
    if aktion in ("braun", "tuer"):
        g = F.ALLE["gus"]
        for o in g.wurzel.children_recursive:
            if o.type == 'MESH' and o.name.split(".")[0] in ("kopf", "hals", "hand"):
                o.data.materials.clear()
                o.data.materials.append(F.mat("goldhaut", BRAUN))
    if aktion == "urlaub":
        c = next(o for o in bpy.data.objects if o.name.split(".")[0] == "cocktail" and o.type == 'EMPTY')
        FR._zeigen(c, False)
        tu = FR.pommes(1.1, 13, 4)

        def extra(t):
            tu.location = c.location + B.Vector((0.12, -0.10, -0.05))
            tu.rotation_euler = (0, 0.12 * B.welle(t, TAKT / 2), 0)
    if aktion == "braun":
        m = FR.moewe(pos=(1.75, 2.6, 0), drehung=-0.75)
        m.wurzel.scale = [q * 0.62 for q in m.wurzel.scale]
        m.grundstellung()
        LA = 0.9
        marken["landet"] = LA

        def extra(t):
            ruhe([m], t, 1)
            w = B.weich(t, LA - 0.6, LA)
            m.wurzel.location = (1.60 + 1.2 * (1 - w), 2.3, 3.6 * (1 - w) + 0.06 * abs(B.welle(t, 2)) * (t < LA + 0.3))
            fl = B.welle(t, 4)
            beide(m, (1.0, 0.1, 0.2 + 0.6 * fl), (1.0, 0.1, 0.1 + 0.9 * fl), 1 - B.weich(t, LA, LA + 0.15))
            blick(m, 0.2, 2.4, 0.5 * B.weich(t, LA + 0.1, LA + 0.3))
            B.glotzen(m, 0.8 * B.weich(t, LA + 0.3, LA + 0.4))
            # Kopf kommt langsam naeher
            m.wurzel.rotation_euler.x += 0.20 * B.weich(t, LA + 0.5, LA + 1.4)

    def posieren(t):
        sz._posieren(t)
        tanz(t)
        extra(t)
    return Szene(sz.kam, sz.lens, sz.rot, posieren, sz.dauer, marken)


def _postkarte():
    """Postkarte mit Pommestuete: PAPAS FRITAS!! NOT COMING HOME. Faellt bei
    "landet" ins Bild."""
    zimmer.feld("leer")
    F.ALLE.pop("erzaehler", None)
    for o in list(bpy.data.objects):             # nur die Wiese bleibt
        if o.name.split(".")[0] in ("tuerrahmen", "schwelle", "schalterplatte", "schmetterling", "abdruck"):
            o.hide_render = o.hide_viewport = True
        if o.type == 'EMPTY' and o.name.split(".")[0] == "erzaehler":
            FR._zeigen(o, False)
    h = F.leer("postkarte", (0, 3.0, 3.4))
    F.klotz("postkarte", (0, 0.05, 0), (1.62, 0.03, 2.15), WEISS, bevel=0.03, eltern=h)
    F.klotz("postbild", (0, 0.0, 0), (1.50, 0.03, 2.03), (0.30, 0.76, 0.98, 1), bevel=0.0, eltern=h, glut=0.25)
    F.klotz("postsand", (0, -0.03, -1.45), (1.50, 0.02, 0.58), (1.0, 0.86, 0.50, 1), bevel=0, eltern=h)
    F.klotz("postmeer", (0, -0.03, -0.72), (1.50, 0.02, 0.16), (0.14, 0.56, 0.88, 1), bevel=0, eltern=h)
    so = F.kugel("postsonne", (1.05, -0.03, 0.72), 0.34, (1.0, 0.86, 0.28, 1), 3, h, glut=0.6)
    so.scale.y = 0.05
    formen.text("PAPAS", (0, -0.08, 1.62), 0.66, (0.86, 0.12, 0.14, 1), h)
    formen.text("FRITAS!!", (0, -0.08, 1.06), 0.62, (0.86, 0.12, 0.14, 1), h)
    formen.text("NOT COMING HOME", (0, -0.08, -1.62), 0.34, (0.14, 0.20, 0.46, 1), h, breit=2.75)
    tu = FR.pommes(1.95, 13, 6, h, (0, -0.36, -0.55))
    for sx in (-1, 1):
        F.klotz("postbrille", (sx * 0.145, -0.19, 0.08), (0.12, 0.02, 0.085), (0.06, 0.06, 0.09, 1), bevel=0.02, eltern=tu)
    F.klotz("postbrille", (0, -0.19, 0.11), (0.05, 0.02, 0.02), (0.06, 0.06, 0.09, 1), bevel=0.005, eltern=tu)
    LA = 0.35

    def posieren(t):
        k = B.weich(t, 0.0, LA)
        r = max(0.0, t - LA)
        h.location = (0.9 * (1 - k), 3.0, 3.4 + 5.0 * (1 - k) + 0.10 * math.exp(-5 * r) * math.sin(16 * r))
        h.rotation_euler = (0.06 * B.welle(t, 0.5), 0.9 * (1 - k) - 0.06 + 0.03 * B.welle(t, 0.7), 0.05 * B.welle(t, 0.4))
        tu.rotation_euler = (0, 0.10 * B.welle(t, TAKT / 2), 0)
        tu.location.z = -0.55 + 0.06 * abs(B.welle(t, TAKT / 2, PI / 2))
    return Szene((0, -5.0, 3.5), 36, (1.56, 0, 0), posieren, 2.6, dict(landet=LA))


def feld(aktion="leer"):
    """Wie zimmer.feld, postkarte zeigt jetzt die Pommestuete."""
    return _postkarte() if aktion == "postkarte" else zimmer.feld(aktion)
