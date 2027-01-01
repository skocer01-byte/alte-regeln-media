"""Bausteine fuer Folge 8 bis 14, in jede vorhandene Kulisse einsetzbar.
Nach dem Bauen der Kulisse aufrufen. Was sich bewegt, gibt eine Funktion
setzen(t, an) zurueck, an blendet von 0 bis 1."""
import math, random
import figur as F, raum as R, bewegung as B, leute, gans
import formen, party

SCHWARZ, GOLD = (0.07, 0.07, 0.10, 1), (0.95, 0.74, 0.22, 1)


def _sichtbar(teile, ja):
    for o in teile:
        o.hide_render = o.hide_viewport = not ja


# ------------------------------------------------------------ Boden ist Lava
def gluehboden(breite=9.0, vorn=-6.0, hinten=8.6, seed=0, blasen=12, kachel=0.8, licht=90, hoch=0.09):
    """Der Boden glueht. Liegt knapp ueber dem vorhandenen Boden, hoch
    deckt auch Teppiche zu. setzen(t, an):
    an=0 normaler Boden, 1 volle Glut. Blasen steigen auf und platzen."""
    rnd = random.Random(1100 + seed)
    toene = ((0.90, 0.13, 0.02, 1), (1.0, 0.24, 0.02, 1), (1.0, 0.42, 0.04, 1))
    gruppen = []
    for g, c in enumerate(toene):
        gruppen.append((F.leer("glut"), c, 0.55 + 0.25 * g))
    grund = F.klotz("glutgrund", (0, (vorn + hinten) / 2, 0.012), (breite, (hinten - vorn) / 2, 0.01), (1.0, 0.50, 0.06, 1), bevel=0, glut=1.0)
    for ix in range(int(2 * breite / kachel)):
        for iy in range(int((hinten - vorn) / kachel)):
            h, c, gl = gruppen[rnd.choice((0, 0, 1, 1, 2))]
            s = kachel * rnd.uniform(0.36, 0.48)
            F.klotz("glutkachel", (-breite + (ix + 0.5) * kachel, vorn + (iy + 0.5) * kachel, 0.03), (s, s * rnd.uniform(0.8, 1.1), 0.03),
                    c, bevel=0.0, eltern=h, glut=gl)
    netze = [formen.kopie(formen.netz(h), name="glut") for h, _, _ in gruppen]
    for o in netze:
        o.visible_shadow = False
    F.beweglich(netze)
    bl = [(F.kugel("blase", (0, 0, -1), 1.0, toene[i % 3], 3, glut=0.9), rnd.uniform(-min(3.2, breite), min(3.2, breite)),
           rnd.uniform(vorn + 2, hinten - 1), rnd.uniform(0.14, 0.36), rnd.random()) for i in range(blasen)]
    lampen = [R.lichtquelle((x, y, 0.7), 0, (1.0, 0.42, 0.10)) for x in (-2.6, 2.6) for y in (0.5, hinten - 2.5)]

    def setzen(t, an=1.0):
        _sichtbar(netze + [grund], an > 0.02)
        for i, o in enumerate(netze):
            o.location.z = hoch - (hoch + 0.09) * (1 - an) + 0.035 * B.welle(t, 0.45, i * 2.1) * an
        grund.location.z = hoch + 0.012 - (hoch + 0.06) * (1 - an)
        for l in lampen:
            l.data.energy = licht * an * (1 + 0.15 * B.welle(t, 0.7, l.location.x))
        for o, x, y, r, ph in bl:
            k = (t * 0.55 + ph) % 1
            w = B.weich(k, 0.0, 0.8) * an
            _sichtbar([o], an > 0.5 and k < 0.84)
            o.location = (x, y, hoch + 0.02 + 0.35 * r * w)
            o.scale = [max(0.001, r * w)] * 3
    setzen(0, 0)
    return setzen


def hausschuh(loc=(0, 0, 0), farbe=(0.98, 0.56, 0.72, 1), eltern=None):
    h = F.leer("hausschuh", loc, eltern)
    F.klotz("sohle", (0, 0, 0.05), (0.24, 0.42, 0.05), (0.96, 0.92, 0.86, 1), bevel=0.04, eltern=h)
    F.klotz("kappe", (0, -0.14, 0.18), (0.24, 0.27, 0.13), farbe, bevel=0.09, eltern=h)
    F.kugel("puschel", (0, -0.20, 0.34), 0.11, (1, 1, 1, 1), 2, h)
    return h


def sofa(loc=(0, 0, 0), drehung=0.0, farbe=(0.26, 0.62, 0.66, 1)):
    """Zweisitzer, schaut nach -y, Sitzflaeche 0.95."""
    h = F.leer("sofa", loc, rot=(0, 0, drehung))
    hell = tuple(min(1, z * 1.2) for z in farbe[:3]) + (1,)
    F.klotz("sofakoerper", (0, 0, 0.42), (1.75, 0.75, 0.32), farbe, bevel=0.10, eltern=h)
    F.klotz("sofalehne", (0, 0.58, 1.15), (1.75, 0.24, 0.70), farbe, bevel=0.15, eltern=h)
    for sx in (-1, 1):
        F.klotz("sofaarm", (sx * 1.70, -0.05, 0.85), (0.22, 0.72, 0.42), farbe, bevel=0.12, eltern=h)
        F.klotz("sofakissen", (sx * 0.74, -0.12, 0.82), (0.72, 0.60, 0.15), hell, bevel=0.10, eltern=h)
    return h


def buerostuhl(loc=(0, 0, 0), drehung=0.0, eltern=None):
    """Fuenf Rollen, Sitzflaeche 1.15."""
    h = F.leer("buerostuhl", loc, eltern, rot=(0, 0, drehung))
    c = (0.20, 0.24, 0.34, 1)
    F.klotz("sitz", (0, 0, 1.05), (0.60, 0.56, 0.10), c, bevel=0.08, eltern=h)
    F.klotz("lehne", (0, 0.58, 1.95), (0.54, 0.09, 0.62), c, bevel=0.08, eltern=h)
    F.klotz("lehnenstab", (0, 0.60, 1.25), (0.08, 0.05, 0.25), SCHWARZ, bevel=0.02, eltern=h)
    F.klotz("saeule", (0, 0, 0.60), (0.07, 0.07, 0.38), (0.6, 0.62, 0.68, 1), bevel=0.02, eltern=h)
    for i in range(5):
        a = i * math.tau / 5
        F.klotz("fusskreuz", (0.27 * math.cos(a), 0.27 * math.sin(a), 0.24), (0.28, 0.05, 0.04), SCHWARZ, bevel=0.02, eltern=h, rot=(0, 0, a))
        F.kugel("rolle", (0.55 * math.cos(a), 0.55 * math.sin(a), 0.11), 0.11, SCHWARZ, 2, h)
    return h


# ------------------------------------------------------------ Regen
def regen(loc=(0, 0), r=1.1, hoehe=6.5, farbe=(0.86, 0.94, 1.0, 1), n=70, wolke=True, seed=0):
    """Regen aus Staeben, nur ueber einer Stelle. Fuer ueberall r=5 und
    wolke=False. Rot: farbe=(0.90, 0.20, 0.12, 1). Gibt (halter, setzen), den
    Halter kann man einer Figur nachfuehren."""
    rnd = random.Random(1300 + seed)
    h = F.leer("regen", (*loc, 0))
    st = []
    for _ in range(n):
        a, d = rnd.uniform(0, math.tau), r * math.sqrt(rnd.random())
        st.append((F.klotz("regenstab", (d * math.cos(a), d * math.sin(a) * 0.7, 0), (0.018, 0.018, rnd.uniform(0.14, 0.26)), farbe, bevel=0, eltern=h, glut=0.35), rnd.random()))
    w = []
    if wolke:
        for i in range(7):
            w.append(F.kugel("regenwolke", ((i - 3) * r * 0.36, 0.2 * (i % 2), hoehe + 0.25 * math.sin(i * 2.1)), rnd.uniform(0.45, 0.66), (0.48, 0.52, 0.62, 1), 3, h))
    spritzer = [(F.kugel("spritzer", (0, 0, 0), 0.05, farbe, 1, h), rnd.uniform(-r, r), rnd.uniform(-r, r) * 0.6, rnd.random()) for _ in range(14)]

    def setzen(t, an=1.0):
        _sichtbar(w, an > 0.02)
        for i, (o, ph) in enumerate(st):
            k = (t * 1.9 + ph) % 1
            o.location.z = hoehe * (1 - k)
            _sichtbar([o], i < n * an)
        for o, x, y, ph in spritzer:
            k = (t * 2.6 + ph) % 1
            o.location = (x, y, 0.05 + 0.9 * k * (1 - k))
            _sichtbar([o], an > 0.3)
    setzen(0, 1)
    return h, setzen


# ------------------------------------------------------------ Tueren
TUERFARBEN = ((0.90, 0.32, 0.30, 1), (0.28, 0.58, 0.90, 1), (1.0, 0.76, 0.24, 1), (0.38, 0.72, 0.46, 1), (0.66, 0.42, 0.84, 1))


def freie_tuer(loc=(0, 0, 0), drehung=0.0, farbe=TUERFARBEN[0], eltern=None, s=1.0):
    """Tuer samt Rahmen, steht ueberall. Gibt (halter, angel), die Angel um z
    gedreht oeffnet: -1.9 ist weit offen nach vorn."""
    h = F.leer("freietuer", loc, eltern, rot=(0, 0, drehung))
    h.scale = (s, s, s)
    for sx in (-1, 1):
        F.klotz("rahmen", (sx * 1.05, 0, 2.25), (0.12, 0.16, 2.25), R.HOLZ_HELL, bevel=0.03, eltern=h)
    F.klotz("rahmen", (0, 0, 4.58), (1.17, 0.16, 0.12), R.HOLZ_HELL, bevel=0.03, eltern=h)
    a = F.leer("angel", (-0.93, -0.05, 0), h)
    F.klotz("blatt", (0.93, 0, 2.23), (0.91, 0.07, 2.20), farbe, bevel=0.03, eltern=a)
    hell = tuple(min(1, z * 1.18) for z in farbe[:3]) + (1,)
    for z in (1.2, 3.2):
        F.klotz("feld", (0.93, -0.08, z), (0.60, 0.03, 0.75), hell, bevel=0.04, eltern=a)
    F.kugel("knauf", (1.66, -0.16, 2.1), 0.10, GOLD, 3, a)
    return h, a


def tuerwald(plaetze, s=1.0):
    """Viele geschlossene Tueren, je Farbe ein gemeinsames Netz. plaetze sind
    (x, y) oder (x, y, drehung). Gibt die Objekte zurueck, zum Wackeln um y."""
    netze = [formen.netz(freie_tuer(farbe=c)[0]) for c in TUERFARBEN]
    return [formen.kopie(netze[(i * 2) % 5], (p[0], p[1], 0), (0, 0, p[2] if len(p) > 2 else 0), s, name="tuer") for i, p in enumerate(plaetze)]


def zuverkaufen(loc, text="FOR SALE", eltern=None, rot=(0, 0, 0), s=1.0):
    h = F.leer("verkaufsschild", loc, eltern, rot=rot)
    h.scale = (s, s, s)
    F.klotz("schild", (0, 0, 0), (0.72, 0.03, 0.26), (1, 0.98, 0.90, 1), bevel=0.03, eltern=h)
    formen.text(text, (0, -0.04, 0), 0.26, (0.88, 0.16, 0.18, 1), h, breit=1.25)
    return h


# ------------------------------------------------------------ Figuren
def zylinder(eltern=None, loc=(0, 0, 0), s=1.0):
    """Amtshut des Buergermeisters. Auf einen Kopf: loc=(0, 0, 0.84)."""
    h = F.leer("zylinder", loc, eltern)
    h.scale = (s, s, s)
    t = [F.klotz("krempe", (0, 0, 0.05), (1.02, 0.92, 0.05), SCHWARZ, eltern=h),
         F.klotz("hutrohr", (0, 0, 0.48), (0.64, 0.58, 0.42), SCHWARZ, bevel=0.05, eltern=h),
         F.klotz("hutband", (0, 0, 0.18), (0.66, 0.60, 0.08), (0.80, 0.20, 0.22, 1), eltern=h)]
    return h, t


def gans_im_amt(pos=(0, 0, 0), drehung=0.0, gross=1.35):
    """Die Gans ab Folge 9, mit Zylinder."""
    g = gans.Gans(pos, drehung=drehung, gross=gross)
    zylinder(g.kopf, (0, 0.02, 0.24), 0.36)
    return g


def vertreter(**kw):
    """Tuervertreter: senfgelber Anzug, Hut, viel zu breites Grinsen (salesman)."""
    senf = (0.86, 0.64, 0.14, 1)
    f = F.figur(name="salesman", **{**dict(haut="warm", haar_farbe="braun", hemd=senf, hose=(0.74, 0.54, 0.12, 1), ausdruck="grins"), **kw})
    braun = (0.46, 0.28, 0.16, 1)
    f.teile.extend([
        F.klotz("hemdbrust", (0, -0.325, 2.38), (0.16, 0.02, 0.30), (1, 1, 1, 1), bevel=0.01, eltern=f.wurzel),
        F.klotz("schlips", (0, -0.35, 2.30), (0.06, 0.02, 0.30), (0.86, 0.20, 0.22, 1), bevel=0.01, eltern=f.wurzel),
        F.klotz("hutkrempe", (0, 0, 0.80), (1.02, 0.94, 0.05), braun, bevel=0.03, eltern=f.kopf),
        F.klotz("hutkrone", (0, 0, 1.02), (0.66, 0.58, 0.22), braun, bevel=0.10, eltern=f.kopf),
        F.klotz("hutband", (0, 0, 0.89), (0.68, 0.60, 0.05), SCHWARZ, bevel=0.02, eltern=f.kopf),
        F.klotz("koffer", (0, -0.05, -1.30), (0.13, 0.50, 0.34), (0.60, 0.34, 0.20, 1), bevel=0.05, eltern=f.ellenbogen[0]),
        F.klotz("koffergriff", (0, -0.05, -0.93), (0.04, 0.15, 0.05), SCHWARZ, bevel=0.02, eltern=f.ellenbogen[0])])
    return f


def linda(**kw):
    """Linda aus dem Keller: graue Hochsteckfrisur, Brille, Strickjacke."""
    f = F.figur(name="linda", **{**dict(haut="hell", haar_farbe="grau", hemd=(0.82, 0.74, 0.60, 1), hose=(0.36, 0.34, 0.40, 1), ausdruck="platt"), **kw})
    grau = (0.62, 0.62, 0.66, 1)
    t = [F.kugel("dutt", (0, 0.05, 1.12), 0.42, grau, 3, f.kopf), F.klotz("duttband", (0, 0.05, 0.84), (0.34, 0.32, 0.06), (0.60, 0.24, 0.34, 1), bevel=0.02, eltern=f.kopf)]
    for o in (x for x in f.augen):
        x, z = o.location.x, o.location.z
        for dx, dz, b, h in ((0, 0.25, 0.29, 0.025), (0, -0.25, 0.29, 0.025), (0.27, 0, 0.025, 0.26), (-0.27, 0, 0.025, 0.26)):
            t.append(F.klotz("brille", (x + dx, -0.80, z + dz), (b, 0.02, h), (0.70, 0.18, 0.26, 1), bevel=0.01, eltern=f.kopf))
    for i in range(3):
        t.append(F.klotz("knopf", (0, -0.335, 1.75 + i * 0.32), (0.045, 0.02, 0.045), (0.50, 0.38, 0.26, 1), bevel=0.01, eltern=f.wurzel))
    f.teile.extend(t)
    return f


def tuesday(**kw):
    """Der Dienstag. Wie Monday, nur grau und ohne Hoffnung."""
    grau = (0.56, 0.57, 0.60, 1)
    f = leute.monday(**{**dict(hemd=grau, hose=(0.44, 0.45, 0.48, 1), haar_farbe="grau", ausdruck="traurig"), **kw})
    return f


def opa_klein(**kw):
    """Opa ist sechs (ab Folge 10): gleicher Kopf, Schulranzen."""
    f = F.figur(name="opa", **{**leute.OPA, "gross": 0.70, "ausdruck": "froh", **kw})
    t = [F.klotz("ranzen", (0, 0.52, 2.05), (0.46, 0.20, 0.48), (0.90, 0.28, 0.26, 1), bevel=0.08, eltern=f.wurzel),
         F.klotz("ranzenklappe", (0, 0.66, 2.28), (0.47, 0.09, 0.26), (1.0, 0.78, 0.24, 1), bevel=0.05, eltern=f.wurzel)]
    for sx in (-1, 1):
        t.append(F.klotz("riemen", (sx * 0.34, -0.33, 2.30), (0.07, 0.03, 0.36), (0.70, 0.18, 0.18, 1), bevel=0.01, eltern=f.wurzel))
    f.teile.extend(t)
    return f


def schnauzer(f):
    """Carls Schnauzer fuer die Tante ab Folge 13. Kleiner als der von Gus."""
    t = [F.klotz("carlbart", (sx * 0.11, -0.76, -0.25), (0.12, 0.05, 0.045), SCHWARZ, bevel=0.03, eltern=f.kopf, rot=(0, sx * 0.25, 0)) for sx in (-1, 1)]
    f.teile.extend(t)
    return f


def frisur(f, farbe, art=0):
    """Riesenfrisur als Aufsatz. art 0 Turm, 1 Foehnwelle, 2 Kugel. Gibt den
    Halter zurueck, zum Wehen um y drehen."""
    h = F.leer("frisur", (0, 0, 0.78), f.kopf)
    if art == 0:
        t = [F.klotz("turm", (0.05 * (-1) ** i, 0.04, 0.22 + i * 0.36), (0.80 - 0.07 * i, 0.70 - 0.06 * i, 0.21), farbe, bevel=0.10, eltern=h) for i in range(6)]
    elif art == 1:
        t = [F.klotz("welle", (0.17 * i, 0.06, 0.25 + 0.60 * math.sin((i + 3) * 0.30)), (0.34, 0.70, 0.50 - 0.02 * i), farbe, bevel=0.14, eltern=h, rot=(0, 0.12 * i, 0)) for i in range(-4, 8)]
    else:
        t = [F.kugel("krause", (0.85 * math.cos(a) * math.cos(b), 0.60 * math.sin(a) * math.cos(b) + 0.15, 0.30 + 0.85 * math.sin(b)), 0.50, farbe, 2, h)
             for b in (0.0, 0.7, 1.4) for a in [k * math.tau / 7 for k in range(7)]]
    f.teile.extend(t)
    return h


class Hund:
    """Braun, vier Kloetze, schaut immer ernst. Schaut nach -y."""
    def __init__(self, pos=(0, 0, 0), drehung=0.0, gross=1.0):
        c, d = (0.56, 0.36, 0.20, 1), (0.36, 0.22, 0.13, 1)
        F._AN_FIGUR = True
        w = self.wurzel = F.leer("hund", pos, rot=(0, 0, drehung))
        w.scale = (gross,) * 3
        F.klotz("hundeleib", (0, 0.15, 0.88), (0.36, 0.72, 0.32), c, bevel=0.10, eltern=w)
        k = self.kopf = F.leer("hundekopf", (0, -0.62, 1.30), w)
        F.klotz("hundekopf", (0, -0.08, 0.10), (0.38, 0.34, 0.34), c, bevel=0.09, eltern=k)
        F.klotz("schnauze", (0, -0.50, -0.02), (0.20, 0.17, 0.15), (0.78, 0.58, 0.38, 1), bevel=0.06, eltern=k)
        F.klotz("nase", (0, -0.68, 0.08), (0.09, 0.04, 0.06), SCHWARZ, bevel=0.03, eltern=k)
        for sx in (-1, 1):
            F.klotz("schlappohr", (sx * 0.42, -0.02, 0.08), (0.07, 0.17, 0.28), d, bevel=0.05, eltern=k)
            F.klotz("hundeauge", (sx * 0.18, -0.43, 0.22), (0.10, 0.02, 0.09), (1, 1, 1, 1), bevel=0.02, eltern=k)
            F.klotz("hundepupille", (sx * 0.16, -0.455, 0.20), (0.05, 0.01, 0.06), SCHWARZ, bevel=0.01, eltern=k)
            F.klotz("hundebraue", (sx * 0.18, -0.445, 0.33), (0.12, 0.02, 0.03), d, bevel=0.01, eltern=k, rot=(0, sx * 0.25, 0))
        self.beine = []
        for sx in (-1, 1):
            for y in (-0.38, 0.68):
                b = F.leer("hundebein", (sx * 0.24, y, 0.62), w)
                F.klotz("hundebein", (0, 0, -0.31), (0.11, 0.12, 0.31), c, bevel=0.04, eltern=b)
                F.klotz("pfote", (0, -0.05, -0.56), (0.13, 0.17, 0.06), d, bevel=0.03, eltern=b)
                self.beine.append(b)
        self.schwanz = F.leer("schwanz", (0, 0.84, 1.10), w, rot=(-0.6, 0, 0))
        F.klotz("schwanz", (0, 0.24, 0), (0.07, 0.26, 0.07), d, bevel=0.04, eltern=self.schwanz)
        F._AN_FIGUR = False

    def leben(self, t, gehen=0.0):
        """Wedelt sachlich. gehen blendet das Laufen ein."""
        self.schwanz.rotation_euler.z = 0.4 * B.welle(t, 1.6)
        self.kopf.rotation_euler.y = 0.10 * B.welle(t, 0.25)
        for i, b in enumerate(self.beine):
            b.rotation_euler.x = 0.6 * gehen * B.welle(t, 2.0, (0, math.pi, math.pi, 0)[i])


# ------------------------------------------------------------ Gegenstaende
def anzeigetafel(loc=(0, 0, 0), a="0", b="0", s=1.0):
    h = F.leer("anzeigetafel", loc)
    h.scale = (s, s, s)
    for sx in (-1, 1):
        F.klotz("tafelpfosten", (sx * 1.3, 0.1, 1.5), (0.09, 0.09, 1.5), (0.5, 0.52, 0.58, 1), bevel=0.02, eltern=h)
    F.klotz("tafelkasten", (0, 0, 3.5), (1.9, 0.14, 0.85), (0.13, 0.17, 0.24, 1), bevel=0.06, eltern=h)
    for sx, z in ((-1, a), (1, b)):
        F.klotz("ziffernfeld", (sx * 0.95, -0.15, 3.4), (0.62, 0.02, 0.60), SCHWARZ, bevel=0.02, eltern=h)
        formen.text(z, (sx * 0.95, -0.18, 3.4), 1.05, (1.0, 0.72, 0.16, 1), h)
    for z in (3.2, 3.62):
        F.klotz("doppelpunkt", (0, -0.16, z), (0.08, 0.02, 0.08), (1.0, 0.72, 0.16, 1), bevel=0.01, eltern=h, glut=1.0)
    return h


def brokkoli(loc=(0, 0, 0), drehung=0.0, s=1.0):
    """Ausgebuergertes Gemuese mit kleinem Koffer. Traurig, aber gefasst."""
    h = F.leer("brokkoli", loc, rot=(0, 0, drehung))
    h.scale = (s, s, s)
    st, kr = (0.62, 0.80, 0.40, 1), (0.22, 0.56, 0.24, 1)
    F.klotz("strunk", (0, 0, 0.75), (0.36, 0.32, 0.55), st, bevel=0.12, eltern=h)
    for i in range(9):
        a = i * 2.4
        F.kugel("roeschen", (0.42 * math.cos(a) * (i > 0), 0.34 * math.sin(a) * (i > 0), 1.55 + 0.18 * ((i * 3) % 4) / 2), 0.40, kr, 2, h)
    for sx in (-1, 1):
        F.klotz("bein", (sx * 0.16, 0, 0.12), (0.08, 0.10, 0.12), st, bevel=0.03, eltern=h)
        F.klotz("auge", (sx * 0.15, -0.33, 0.95), (0.10, 0.02, 0.12), (1, 1, 1, 1), bevel=0.02, eltern=h)
        F.klotz("pupille", (sx * 0.15, -0.355, 0.91), (0.05, 0.01, 0.06), SCHWARZ, bevel=0.01, eltern=h)
        F.klotz("braue", (sx * 0.16, -0.35, 1.13), (0.11, 0.02, 0.025), kr, bevel=0.01, eltern=h, rot=(0, sx * 0.35, 0))
        F.klotz("arm", (sx * 0.43, -0.05, 0.62), (0.07, 0.08, 0.24), st, bevel=0.03, eltern=h, rot=(0, -sx * 0.25, 0))
    F.klotz("mund", (0, -0.335, 0.68), (0.09, 0.015, 0.02), (0.30, 0.20, 0.14, 1), bevel=0.005, eltern=h)
    F.klotz("koeferchen", (0.55, -0.10, 0.24), (0.20, 0.10, 0.15), (0.66, 0.38, 0.22, 1), bevel=0.04, eltern=h)
    return h


def kerzen(torte_halter, n=6, r=0.42, z=0.42):
    """Kerzen auf eine Torte aus party.torte. Gibt setzen(t, an) fuer die
    Flammen zurueck, an=0 ist ausgepustet."""
    fl = []
    for i in range(n):
        a = i * math.tau / n
        x, y = r * 0.72 * math.cos(a), r * 0.72 * math.sin(a)
        F.klotz("kerze", (x, y, z + 0.10), (0.03, 0.03, 0.13), party.BUNT[i % 5], bevel=0.01, eltern=torte_halter)
        fl.append(F.kugel("flamme", (x, y, z + 0.30), 0.05, (1.0, 0.72, 0.18, 1), 2, torte_halter, glut=3.0))

    def setzen(t, an=1.0):
        for i, o in enumerate(fl):
            k = max(0.001, an * (1 + 0.15 * B.welle(t, 5, i * 1.7)))
            o.scale = (0.045 * k, 0.045 * k, 0.085 * k)
    return setzen


def handy(loc=(0, 0, 0), eltern=None, anzeige="ME", s=1.0):
    """Handy, Bildschirm nach -y. Gibt (halter, setzen), setzen(t, an) laesst
    es klingeln: wackeln, leuchten, gruener und roter Knopf."""
    h = F.leer("handyort", loc, eltern)
    w = F.leer("handy", (0, 0, 0), h)
    h.scale = (s, s, s)
    F.klotz("handygehaeuse", (0, 0, 0), (0.46, 0.05, 0.86), (0.14, 0.15, 0.20, 1), bevel=0.05, eltern=w)
    hell = F.klotz("handyschirm", (0, -0.05, 0.02), (0.40, 0.012, 0.76), (0.30, 0.62, 0.98, 1), bevel=0, eltern=w, glut=0.9)
    dunkel = F.klotz("handyschirmaus", (0, -0.05, 0.02), (0.40, 0.012, 0.76), (0.05, 0.06, 0.10, 1), bevel=0, eltern=w)
    an_ = [hell, formen.text(anzeige, (0, -0.07, 0.32), 0.34, (0.04, 0.07, 0.24, 1), w, breit=0.70)]
    for sx, c in ((-1, (0.90, 0.20, 0.20, 1)), (1, (0.24, 0.80, 0.36, 1))):
        an_.append(F.kugel("handyknopf", (sx * 0.19, -0.06, -0.45), 0.12, c, 3, w))
        an_[-1].scale.y = 0.02

    def setzen(t, an=1.0):
        _sichtbar(an_, an > 0.5)
        _sichtbar([dunkel], an <= 0.5)
        k = an * (B.welle(t, 0.6) > -0.3)
        w.rotation_euler.y = 0.10 * k * B.welle(t, 12)
        w.location.x = 0.03 * k * B.welle(t, 15)
    setzen(0, 1)
    return h, setzen


class Wal:
    """Grosser blauer Klotz, schaut nach -x, 7 lang. Mitte unten ist der
    Drehpunkt. schwanz schlaegt, spritzen(t, an) ist die Fontaene."""
    def __init__(self, loc=(0, 0, 0), drehung=0.0, s=1.0):
        c, hell = (0.20, 0.44, 0.78, 1), (0.84, 0.92, 0.98, 1)
        w = self.wurzel = F.leer("wal", loc, rot=(0, 0, drehung))
        w.scale = (s, s, s)
        F.klotz("walleib", (-0.6, 0, 1.45), (2.6, 1.45, 1.30), c, bevel=0.45, seg=5, eltern=w)
        F.klotz("walbauch", (-0.8, 0, 0.55), (2.35, 1.38, 0.50), hell, bevel=0.30, seg=4, eltern=w)
        F.klotz("walmund", (-3.17, 0, 1.02), (0.05, 1.0, 0.045), (0.10, 0.18, 0.34, 1), bevel=0.02, eltern=w)
        for sy in (-1, 1):
            F.klotz("walauge", (-2.2, sy * 1.45, 1.70), (0.24, 0.04, 0.24), (1, 1, 1, 1), bevel=0.07, eltern=w)
            F.klotz("walpupille", (-2.28, sy * 1.49, 1.66), (0.11, 0.03, 0.13), SCHWARZ, bevel=0.03, eltern=w)
            F.klotz("walflosse", (-0.7, sy * 1.75, 0.70), (0.55, 0.50, 0.12), c, bevel=0.08, eltern=w, rot=(-sy * 0.45, 0, 0))
        self.schwanz = F.leer("walschwanz", (1.9, 0, 1.55), w)
        F.klotz("walstiel", (0.65, 0, 0.18), (0.80, 0.62, 0.50), c, bevel=0.22, seg=4, eltern=self.schwanz, rot=(0, -0.25, 0))
        for sy in (-1, 1):
            F.klotz("fluke", (1.55, sy * 0.72, 0.62), (0.42, 0.78, 0.13), c, bevel=0.09, eltern=self.schwanz, rot=(0, -0.45, sy * 0.35))
        self.tropfen = [(F.kugel("walwasser", (0, 0, 0), 0.15, (0.66, 0.88, 1.0, 1), 2, w), i / 20, i * 2.4) for i in range(20)]
        self.spritzen(0, 0)

    def leben(self, t):
        self.schwanz.rotation_euler.y = 0.22 * B.welle(t, 0.5)
        self.wurzel.rotation_euler.y = 0.03 * B.welle(t, 0.4)

    def spritzen(self, t, an=1.0):
        for o, ph, a in self.tropfen:
            k = (t * 0.9 + ph) % 1
            _sichtbar([o], an > 0.02)
            o.location = (-1.0 + 1.3 * k * math.cos(a), 1.0 * k * math.sin(a), 2.75 + an * (6.4 * k - 6.0 * k * k))


def maishalm(loc, s=1.0):
    h = F.leer("mais", loc)
    h.scale = (s, s, s)
    g = (0.36, 0.66, 0.26, 1)
    F.klotz("halm", (0, 0, 1.3), (0.06, 0.06, 1.3), g, bevel=0.02, eltern=h)
    for i in range(4):
        F.klotz("blatt", ((-1) ** i * 0.30, 0, 0.7 + i * 0.45), (0.36, 0.07, 0.03), g, bevel=0.02, eltern=h, rot=(0, (-1) ** i * -0.6, 0))
    F.klotz("kolben", (0.13, -0.10, 1.65), (0.12, 0.12, 0.32), (1.0, 0.82, 0.24, 1), bevel=0.08, eltern=h, rot=(0, 0.2, 0))
    return h


def foehn(eltern=None, loc=(0, -0.05, -0.95)):
    h = F.leer("foehn", loc, eltern)
    c = (0.96, 0.44, 0.62, 1)
    F.klotz("foehngriff", (0, 0, 0), (0.07, 0.07, 0.20), c, bevel=0.03, eltern=h)
    F.klotz("foehnrohr", (0, -0.14, -0.26), (0.13, 0.32, 0.13), c, bevel=0.06, eltern=h)
    F.klotz("foehnduese", (0, -0.48, -0.26), (0.09, 0.05, 0.09), SCHWARZ, bevel=0.02, eltern=h)
    return h


def tellerturm(loc, n=24, seed=0):
    """Schmutzige Teller, leicht schief. Gibt die Halter zurueck."""
    rnd = random.Random(seed)
    me = formen.netz(_teller())
    x = y = 0.0
    t = []
    for i in range(n):
        x, y = x * 0.9 + rnd.uniform(-0.05, 0.05), y * 0.9 + rnd.uniform(-0.05, 0.05)
        t.append(formen.kopie(me, (loc[0] + x, loc[1] + y, loc[2] + i * 0.11), (0, 0, rnd.uniform(0, 6)), name="teller"))
    return t


def _teller():
    h = F.leer("teller")
    formen.prisma("teller", formen.scheibe(0.34, 16), 0, 0.03, (0.97, 0.97, 0.98, 1), h, 0.01)
    formen.prisma("tellerrand", formen.scheibe(0.46, 16), 0.03, 0.07, (0.97, 0.97, 0.98, 1), h, 0.015)
    F.klotz("sosse", (0.10, 0.05, 0.08), (0.14, 0.09, 0.012), (0.82, 0.30, 0.16, 1), bevel=0.01, eltern=h)
    return h


def telefonzelle(loc=(0, 0, 0), drehung=0.0, s=1.0):
    """Rote Zelle, vorn offen. Gibt (halter, hoerer)."""
    h = F.leer("telefonzelle", loc, rot=(0, 0, drehung))
    h.scale = (s, s, s)
    c = (0.88, 0.18, 0.20, 1)
    F.klotz("zellenboden", (0, 0, 0.08), (1.05, 1.0, 0.08), c, bevel=0.03, eltern=h)
    F.klotz("zellendach", (0, 0, 4.95), (1.12, 1.07, 0.22), c, bevel=0.10, eltern=h)
    for sx in (-1, 1):
        for sy in (-1, 1):
            F.klotz("zellenpfosten", (sx * 0.97, sy * 0.92, 2.5), (0.08, 0.08, 2.4), c, bevel=0.02, eltern=h)
        for z in (1.0, 2.1, 3.2, 4.2):
            F.klotz("zellensprosse", (sx * 0.97, 0, z), (0.04, 0.88, 0.04), c, bevel=0.01, eltern=h)
    F.klotz("zellenwand", (0, 0.94, 2.5), (0.92, 0.03, 2.3), (0.70, 0.88, 0.96, 1), bevel=0, eltern=h)
    F.klotz("apparat", (0, 0.72, 2.7), (0.42, 0.18, 0.55), SCHWARZ, bevel=0.05, eltern=h)
    for i in range(9):
        F.klotz("waehltaste", (-0.12 + (i % 3) * 0.15, 0.53, 2.80 - (i // 3) * 0.15), (0.05, 0.02, 0.05), (0.92, 0.92, 0.90, 1), bevel=0.01, eltern=h)
    ho = F.klotz("hoerer", (-0.55, 0.62, 2.75), (0.08, 0.10, 0.36), (0.16, 0.16, 0.20, 1), bevel=0.05, eltern=h)
    formen.text("PHONE", (0, -1.09, 4.95), 0.30, (1, 1, 1, 1), h)
    return h, ho
