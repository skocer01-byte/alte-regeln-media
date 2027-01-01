"""Figurenbaukasten fuer die Klotzfiguren.

Eine Figur besteht aus Quadern mit abgerundeten Kanten. Das Gesicht ist
KEINE Textur, sondern flache Plaettchen dicht vor der Kopfvorderseite.
Grund: Texturen brauchen Dateien und UV-Abwicklung, Plaettchen nicht, und
sie sehen in Workbench wie in EEVEE identisch aus.

Blickrichtung: die Figur schaut nach -Y, die Kamera steht also bei -Y.
Einheit: 1.0 entspricht grob 25 cm, eine erwachsene Figur ist rund 3.6 hoch.
"""
import bpy, math, colorsys

# ----------------------------------------------------------------- Material
_MATS = {}

def mat(name, rgba, rau=0.62, glut=0.0):
    """Ein Material je Farbe, nicht je Objekt. Spart bei 40 Objekten pro
    Szene ebenso viele Materialien und damit Speicher und Ladezeit."""
    key = (name, tuple(rgba), rau, glut)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = rgba
    n.inputs["Roughness"].default_value = rau
    if glut:
        # Selbstleuchten. Nur EEVEE und Cycles sehen das, Workbench nicht.
        n.inputs["Emission Color"].default_value = rgba
        n.inputs["Emission Strength"].default_value = glut
    m.diffuse_color = rgba          # Workbench greift hierauf zu
    _MATS[key] = m
    return m


# Kraeftigere Farben fuer die Kulisse. Eine Folge setzt das am Anfang, die
# Figuren bleiben ausgenommen: ihre Farben sind festgeschrieben.
KULISSE = dict(satt=1.0, hell=1.0)
_AN_FIGUR = False


def bunt(c):
    if _AN_FIGUR or (KULISSE["satt"] == 1.0 and KULISSE["hell"] == 1.0):
        return tuple(c)
    h, s, v = colorsys.rgb_to_hsv(*c[:3])
    return (*colorsys.hsv_to_rgb(h, min(1.0, s * KULISSE["satt"]),
                                 min(1.0, v * KULISSE["hell"])), 1)


_ECKEN = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
_FLAECHEN = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def klotz(name, loc, scale, farbe, bevel=0.035, seg=3, eltern=None, rot=None,
          glut=0.0):
    """Ein Quader mit gerundeten Kanten.

    Zwei Dinge sind hier wichtig und waren in der ersten Fassung falsch.

    Erstens stecken die Masse in den Netzdaten, nicht in der Skalierung. Sonst erbt jedes Kind die Skalierung des Elters, ein
    Auge am 0.80 tiefen Kopf wuerde also in der Tiefe gestaucht, und die
    Kantenrundung faellt an einem ungleich skalierten Quader ungleich breit
    aus, weil der Modifikator im lokalen Raum rechnet.

    Zweitens bekommt das Kind KEINE Eltern-Inverse. Damit zaehlt loc als
    Angabe im Elternsystem, nicht in Weltkoordinaten. Nur so lassen sich
    Gesichtsteile am Kopf und Koerperteile an der Wurzel in den kleinen,
    lesbaren Zahlen angeben, die hier ueberall stehen."""
    farbe = bunt(farbe)
    # Direkt ueber die Daten, nicht ueber bpy.ops: jeder Operator rechnet die
    # ganze Szene neu durch, bei tausend Objekten dauerte der Bau Minuten.
    sx, sy, sz = scale
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x * sx, y * sy, z * sz) for x, y, z in _ECKEN], [], _FLAECHEN)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("kante", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = 'ANGLE'
    o.data.materials.append(mat(name, farbe, glut=glut))
    o.color = farbe
    if eltern:
        o.parent = eltern
    return o


def leer(name, loc=(0, 0, 0), eltern=None, rot=None):
    """Unsichtbarer Drehpunkt."""
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if eltern:
        o.parent = eltern
    return o


def beweglich(teile):
    """Merkt Objekte vor, die sich im Clip bewegen oder die Farbe wechseln.
    leben.verfestigen() laesst sie dann beim Verbinden in Ruhe."""
    for o in teile:
        o["beweglich"] = True
    return teile


def kugel(name, loc, r, farbe, unterteilung=2, eltern=None, glut=0.0):
    """Runder Brocken, fuer Staub und Gluehbirnen."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=unterteilung,
                                          location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (r, r, r)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(name, farbe, glut=glut))
    o.color = farbe
    if eltern:
        o.parent = eltern
    return o


# ----------------------------------------------------------------- Paletten
HAUT = {
    "hell":   (0.98, 0.80, 0.62, 1),
    "mittel": (0.86, 0.64, 0.45, 1),
    "warm":   (0.72, 0.49, 0.32, 1),
    "dunkel": (0.45, 0.30, 0.20, 1),
    # Leicht geroetet, nicht knallrot. Die Wut traegt das Gesicht, nicht die
    # Hautfarbe: ein zu roter Kopf liest sich als Sonnenbrand oder Clown.
    # Der Schluessel heisst bewusst nicht "rot", das ist schon eine Haarfarbe.
    "geroetet": (0.95, 0.71, 0.55, 1),
}
HAAR = {
    "braun":   (0.26, 0.16, 0.10, 1),
    "schwarz": (0.10, 0.09, 0.10, 1),
    "blond":   (0.85, 0.68, 0.34, 1),
    "rot":     (0.62, 0.22, 0.12, 1),
    "grau":    (0.72, 0.71, 0.70, 1),
}

# Gesichtsausdruecke. Je Ausdruck: Augenhoehe, Pupillengroesse, Braue (Winkel
# und Hoehe), Mundform. Die Werte sind aus der Referenz abgelesen: Schreck
# heisst grosse runde Augen und kleiner offener Mund, nicht aufgerissener.
AUSDRUCK = {
    "neutral":   dict(auge=(0.22, 0.26), pupille=0.58, braue=(0.0, 0.0),  mund="strich"),
    "schreck":   dict(auge=(0.235, 0.30), pupille=0.46, braue=(0.0, 0.12), mund="o"),
    "angst":     dict(auge=(0.230, 0.29), pupille=0.44, braue=(0.24, 0.10), mund="wellig"),
    "traurig":   dict(auge=(0.22, 0.25), pupille=0.60, braue=(0.28, 0.03), mund="bogen_ab"),
    "froh":      dict(auge=(0.22, 0.16), pupille=0.66, braue=(-0.08, 0.05), mund="bogen_auf"),
    # Uebertrieben, fuer die lustigen Folgen
    "glotz":     dict(auge=(0.31, 0.36), pupille=0.26, braue=(0.10, 0.10), mund="maul"),
    "irre":      dict(auge=(0.29, 0.33), pupille=0.24, braue=(-0.20, 0.06), mund="grinsen"),
    # Bueromensch: Augen normal, Grinsen viel zu breit
    "grins":     dict(auge=(0.22, 0.25), pupille=0.52, braue=(0.10, 0.08), mund="grinsen"),
    "platt":     dict(auge=(0.24, 0.09), pupille=0.80, braue=(0.0, -0.01), mund="strich"),
    "wut":       dict(auge=(0.23, 0.22), pupille=0.58, braue=(-0.36, -0.02), mund="strich_schmal"),
}


# ----------------------------------------------------------------- Gesicht
def gesicht(kopf, ausdruck="neutral", blick=(0.0, 0.0), traene=False,
            kopf_b=0.78, kopf_t=0.68, kopf_h=0.65, schnauzer=None):
    """Flache Plaettchen dicht vor der Kopfvorderseite.

    kopf_b/t/h sind die Halbmasse des Kopfes. Alles wird an den Kopf
    gehaengt, damit eine Kopfdrehung das Gesicht mitnimmt. Die Plaettchen
    liegen gestaffelt, Weiss zuerst, Pupille davor, sonst verschwindet die
    Pupille im Weiss (z-fighting)."""
    a = AUSDRUCK[ausdruck]
    y0 = -kopf_t - 0.005                 # Vorderseite
    bw, bh = a["auge"]
    teile = []
    for sx in (-1, 1):
        x = sx * 0.345
        teile.append(klotz("auge_w", (x, y0, 0.02), (bw, 0.02, bh),
                           (0.97, 0.96, 0.95, 1), bevel=0.012, seg=2, eltern=kopf))
        px = x + blick[0] * bw * 0.45
        pz = 0.02 + blick[1] * bh * 0.45
        teile.append(klotz("pupille", (px, y0 - 0.020, pz),
                           (bw * a["pupille"], 0.02, bh * a["pupille"]),
                           (0.09, 0.08, 0.09, 1), bevel=0.008, seg=2, eltern=kopf))
        # Braue
        winkel, hoch = a["braue"]
        # Braue sitzt dicht ueber der Augenoberkante. Fest gesetzte Hoehen
        # verschwinden bei den grossen Augen unter der Haarkappe.
        teile.append(klotz("braue", (x, y0 - 0.004, 0.02 + bh + 0.065 + hoch),
                           (bw * 0.92, 0.02, 0.030), (0.22, 0.16, 0.12, 1),
                           bevel=0.01, seg=2, eltern=kopf,
                           rot=(0, sx * winkel, 0)))
    # Mund
    form = a["mund"]
    mz = -0.48
    mf = (0.52, 0.20, 0.18, 1)
    if form == "o":
        teile.append(klotz("mund", (0, y0 - 0.004, mz), (0.085, 0.02, 0.11),
                           mf, bevel=0.035, seg=4, eltern=kopf))
    elif form == "strich":
        teile.append(klotz("mund", (0, y0 - 0.004, mz), (0.13, 0.02, 0.022),
                           mf, bevel=0.01, seg=2, eltern=kopf))
    elif form == "strich_schmal":
        teile.append(klotz("mund", (0, y0 - 0.004, mz), (0.16, 0.02, 0.016),
                           mf, bevel=0.008, seg=2, eltern=kopf))
    elif form == "maul":
        # Weit offen, mit Zunge
        teile.append(klotz("mund", (0, y0 - 0.004, mz), (0.20, 0.02, 0.135),
                           (0.30, 0.06, 0.08, 1), bevel=0.05, seg=4, eltern=kopf))
        teile.append(klotz("zunge", (0, y0 - 0.016, mz - 0.07), (0.12, 0.02, 0.045),
                           (0.92, 0.42, 0.45, 1), bevel=0.03, seg=3, eltern=kopf))
    elif form == "grinsen":
        # Viel zu breites Zahnpastagrinsen
        teile.append(klotz("mund", (0, y0 - 0.004, mz + 0.01), (0.42, 0.02, 0.105),
                           (0.30, 0.06, 0.08, 1), bevel=0.05, seg=4, eltern=kopf))
        for i in range(6):
            teile.append(klotz("zahn", ((i - 2.5) * 0.125, y0 - 0.016, mz + 0.01),
                               (0.056, 0.02, 0.072), (0.98, 0.97, 0.92, 1),
                               bevel=0.012, seg=2, eltern=kopf))
    elif form in ("bogen_ab", "bogen_auf"):
        # Bogen aus drei Stuecken, die Aussenstuecke gekippt
        s = 1.0 if form == "bogen_auf" else -1.0
        teile.append(klotz("mund", (0, y0 - 0.004, mz), (0.075, 0.02, 0.022),
                           mf, bevel=0.01, seg=2, eltern=kopf))
        for sx in (-1, 1):
            teile.append(klotz("mund", (sx * 0.095, y0 - 0.004, mz + s * 0.028),
                               (0.055, 0.02, 0.022), mf, bevel=0.01, seg=2,
                               eltern=kopf, rot=(0, -sx * s * 0.33, 0)))
    elif form == "wellig":
        for i, sx in enumerate((-1.0, 0.0, 1.0)):
            teile.append(klotz("mund", (sx * 0.058, y0 - 0.004,
                                        mz + (0.020 if i == 1 else -0.010)),
                               (0.040, 0.02, 0.019), mf, bevel=0.008, seg=2,
                               eltern=kopf))
    if schnauzer:
        # Buschiger Schnauzbart ueber dem Mund, drei Stuecke mit Haengen an
        # den Enden. Macht eine Figur auf einen Blick wiedererkennbar, auch
        # klein im Hintergrund.
        c = HAAR[schnauzer] if isinstance(schnauzer, str) else schnauzer
        # EIN solides Stueck, dicht ueber dem Mund.
        # Die erste Fassung bestand aus drei Teilen mit gedrehten Enden. Bei
        # dieser Bildgroesse verschmolzen die Fugen zu einer Klammer und das
        # Ganze las sich als Zahnspange. Eine einzige breite Form ist bei
        # Figuren dieser Groesse immer lesbarer als eine zusammengesetzte.
        teile.append(klotz("schnauz", (0, y0 - 0.012, mz + 0.125),
                           (0.235, 0.048, 0.062), c, bevel=0.016, seg=2,
                           eltern=kopf))
    if traene:
        # Dicht unter der Augenunterkante, nicht auf Mundhoehe
        teile.append(klotz("traene", (-0.345, y0 - 0.02, 0.02 - bh - 0.075),
                           (0.030, 0.02, 0.055), (0.55, 0.78, 0.95, 1),
                           bevel=0.025, seg=3, eltern=kopf))
    return teile


def sonnenbrille(f):
    """Schwarze Sonnenbrille, haengt am Kopf. Gibt die Teile zurueck."""
    y = -0.68 - 0.07
    c = (0.03, 0.03, 0.05, 1)
    t = [klotz("brille", (sx * 0.36, y, 0.02), (0.30, 0.035, 0.20), c, bevel=0.05,
               eltern=f.kopf) for sx in (-1, 1)]
    t.append(klotz("brille", (0, y, 0.13), (0.74, 0.035, 0.05), c, bevel=0.02, eltern=f.kopf))
    for sx in (-1, 1):
        t.append(klotz("buegel", (sx * 0.83, -0.32, 0.13), (0.03, 0.42, 0.05), c,
                       bevel=0.01, eltern=f.kopf))
    f.teile.extend(t)
    return t


# ------------------------------------------------------------------- Haare
def haare(kopf, stil="kurz", farbe="braun", kopf_b=0.78, kopf_t=0.68, kopf_h=0.65):
    """Haare als Kappe, die den Kopf UMSCHLIESST.

    In der ersten Fassung lag ein Quader obenauf, das las sich als Hut.
    Jetzt greift die Kappe seitlich und hinten um den Kopf herum und reicht
    vorn bis dicht ueber die Brauen. Die Unterkante liegt bei 0.46 der
    Kopfhalbhoehe, darunter braucht die hoechste Braue (grosse Augen,
    gehobene Braue) noch Platz."""
    c = HAAR[farbe]
    t = []
    unten = kopf_h * 0.46
    oben = kopf_h + 0.22
    mitte = (unten + oben) * 0.5
    halb = (oben - unten) * 0.5
    if stil == "glatze":
        # Nur ein Kranz hinten und an den Seiten, oben frei
        t.append(klotz("haar_kranz", (0, kopf_t * 0.30, -kopf_h * 0.22),
                       (kopf_b * 1.01, kopf_t * 0.72, 0.09), c,
                       bevel=0.04, seg=3, eltern=kopf))
        return t
    # Grundkappe, minimal groesser als der Kopf
    t.append(klotz("haar_kappe", (0, 0, mitte),
                   (kopf_b * 1.03, kopf_t * 1.03, halb),
                   c, bevel=0.07, seg=3, eltern=kopf))
    if stil == "kurz":
        # Pony als schmales Band vorn, etwas tiefer als die Kappe
        # Fast buendig mit der Kopfvorderseite, ein Hauch davor gegen Flimmern. Stand der Pony vor, las sich die
        # Kappe als Schirmmuetze statt als Haar.
        t.append(klotz("haar_pony", (0, -kopf_t * 0.80, unten - 0.03),
                       (kopf_b * 1.015, kopf_t * 0.22, 0.08), c,
                       bevel=0.03, seg=3, eltern=kopf))
    elif stil == "stacheln":
        for i, dx in enumerate((-0.46, -0.16, 0.16, 0.46)):
            h = 0.26 if i in (1, 2) else 0.19
            t.append(klotz("haar_stachel", (dx * kopf_b, -0.06, oben + h * 0.55),
                           (0.15, 0.26, h), c, bevel=0.06, seg=3, eltern=kopf,
                           rot=(0.16 if i < 2 else -0.16, 0, 0)))
    elif stil == "lang":
        for sx in (-1, 1):
            t.append(klotz("haar_seite", (sx * kopf_b * 1.0, kopf_t * 0.12, -kopf_h * 0.30),
                           (0.09, kopf_t * 0.88, kopf_h * 0.78), c,
                           bevel=0.05, seg=3, eltern=kopf))
        t.append(klotz("haar_hinten", (0, kopf_t * 1.0, -kopf_h * 0.26),
                       (kopf_b * 1.0, 0.09, kopf_h * 0.74), c,
                       bevel=0.05, seg=3, eltern=kopf))
        t.append(klotz("haar_pony", (0, -kopf_t * 0.80, unten - 0.04),
                       (kopf_b * 1.015, kopf_t * 0.22, 0.10), c,
                       bevel=0.03, seg=3, eltern=kopf))
    return t


# ------------------------------------------------------------------ Figur
ALLE = {}        # Name -> Figur der laufenden Szene, zum Sprechenlassen


class Figur(tuple):
    """Ergebnis von figur(). Laesst sich weiter als (wurzel, kopf, teile)
    auspacken, hat aber zusaetzlich die Gelenke fuer bewegung.py:

    schultern, ellenbogen, hueften   je (links, rechts) aus Bildsicht
    augen, mund                      Plaettchen fuers Blinzeln und Reden
    grund                            Ruhelage, auf die jede Bewegung aufsetzt
    """
    def __new__(cls, wurzel, kopf, teile, **gelenke):
        f = super().__new__(cls, (wurzel, kopf, teile))
        f.wurzel, f.kopf, f.teile = wurzel, kopf, teile
        f.__dict__.update(gelenke)
        f.grundstellung()
        return f

    def grundstellung(self):
        """Die jetzige Haltung als Ruhelage merken."""
        self.grund = {o.name: (o.location.copy(), o.rotation_euler.copy(),
                               o.scale.copy())
                      for o in (self.wurzel, self.kopf, *self.schultern,
                                *self.ellenbogen, *self.hueften,
                                *self.augen, *self.mund, *self.innen)}

    def zuruecksetzen(self):
        for name, (l, r, s) in self.grund.items():
            o = bpy.data.objects[name]
            o.location, o.rotation_euler, o.scale = l, r, s

    def zeigen(self, sichtbar=True):
        for o in self.teile:
            o.hide_render = not sichtbar


def figur(name="figur", pos=(0, 0, 0), drehung=0.0, haut="hell",
          hemd=(0.84, 0.26, 0.24, 1), hose=(0.24, 0.31, 0.55, 1),
          haar_stil="kurz", haar_farbe="braun", ausdruck="neutral",
          blick=(0.0, 0.0), traene=False, gross=1.0, arm_winkel=(0.0, 0.0),
          arm_vor=(0.0, 0.0), schnauzer=None, ellenbogen=(0.0, 0.0)):
    """Baut eine komplette Figur und gibt (wurzel, kopf, teile) zurueck.

    Die Wurzel ist ein leeres Objekt am Boden zwischen den Fuessen. Alles
    haengt daran, also bewegt und dreht man nur die Wurzel. Der Kopf wird
    extra zurueckgegeben, weil Kopfdrehungen die haeufigste Einzelanimation
    sind und das Gesicht daran haengt."""
    global _AN_FIGUR
    _AN_FIGUR = True          # ab hier keine Kulissenfarben
    wurzel = leer(name, pos)
    wurzel.rotation_euler = (0, 0, drehung)
    wurzel.scale = (gross, gross, gross)
    hautf = HAUT[haut]
    teile = []
    # Masse. Gesamthoehe 4.00, davon Kopf 1.30 (32 Prozent). Die erste
    # Fassung gab dem Kopf 44 Prozent, da stand ein Wuerfel auf einem
    # Streichholz. In der Vorlage ist der Kopf breiter als hoch und breiter
    # als der Torso, aber nie hoeher als der Torso.
    BEIN_H, TORSO_H, KOPF_H = 0.65, 0.70, 0.65     # jeweils Halbhoehen
    Z_BEIN  = BEIN_H                                # 0.00 .. 1.30
    Z_TORSO = 2 * BEIN_H + TORSO_H                  # 1.30 .. 2.70
    Z_KOPF  = 2 * BEIN_H + 2 * TORSO_H + KOPF_H     # 2.70 .. 4.00
    TORSO_B = 0.52
    # Beine haengen an Hueftgelenken, damit sie beim Gehen schwingen
    hueften = []
    for sx in (-1, 1):
        huefte = leer("huefte", (sx * 0.26, 0, 2 * BEIN_H), wurzel)
        hueften.append(huefte)
        teile.append(klotz("bein", (0, 0, -BEIN_H), (0.23, 0.26, BEIN_H),
                           hose, eltern=huefte))
        teile.append(klotz("schuh", (0, -0.07, 0.10 - 2 * BEIN_H),
                           (0.25, 0.33, 0.10), (0.18, 0.16, 0.16, 1),
                           bevel=0.03, eltern=huefte))
    # Torso mit Pullover
    teile.append(klotz("torso", (0, 0, Z_TORSO), (TORSO_B, 0.32, TORSO_H), hemd,
                       bevel=0.06, eltern=wurzel))
    # Arme, haengen an den Schultern, Drehpunkt oben
    schultern, ellen = [], []
    for i, sx in enumerate((-1, 1)):
        schulter = leer("schulter", eltern=wurzel)
        schultern.append(schulter)
        # Schulter sitzt am oberen Torsorand, der Arm AUSSEN daneben:
        # Torsohalbbreite plus Armhalbbreite, sonst steckt er im Koerper.
        ARM_B = 0.16
        schulter.location = (sx * (TORSO_B + ARM_B), 0, Z_TORSO + TORSO_H - 0.10)
        # Zwei Achsen: arm_winkel schwenkt seitlich vom Koerper weg (Y),
        # arm_vor schwenkt nach vorn oder hinten (X). Mit nur einer Achse
        # sah jede Geste aus wie ein steifer Gruss.
        schulter.rotation_euler = (arm_vor[i], sx * arm_winkel[i], 0)
        # Arm und Hand haengen UNTER der Schulter, also negative z
        # Oberarm und Unterarm ueberlappen am Ellenbogen um mehr als die
        # Kantenrundung. Bei gestrecktem Arm sieht man deshalb keine Fuge.
        teile.append(klotz("arm", (0, 0, -0.31), (ARM_B, 0.19, 0.31),
                           hemd, bevel=0.05, eltern=schulter))
        ell = leer("ellenbogen", (0, 0, -0.52), schulter,
                   rot=(ellenbogen[i], 0, 0))
        ellen.append(ell)
        teile.append(klotz("unterarm", (0, 0, -0.19), (ARM_B, 0.19, 0.29),
                           hemd, bevel=0.05, eltern=ell))
        teile.append(klotz("hand", (0, 0, -0.64), (ARM_B, 0.19, 0.16),
                           hautf, bevel=0.06, eltern=ell))
    # Hals, nur ein Stummel, sonst wirkt der Kopf aufgesteckt
    teile.append(klotz("hals", (0, 0, Z_TORSO + TORSO_H + 0.06),
                       (0.21, 0.21, 0.10), hautf, bevel=0.03, eltern=wurzel))
    # Kopf: breiter als hoch und breiter als der Torso, das ist die Signatur
    KB, KT = 0.78, 0.68
    kopf = klotz("kopf", (0, 0, Z_KOPF), (KB, KT, KOPF_H), hautf,
                 bevel=0.11, seg=4, eltern=wurzel)
    teile.append(kopf)
    teile += haare(kopf, haar_stil, haar_farbe, KB, KT, KOPF_H)
    ges = gesicht(kopf, ausdruck, blick, traene, KB, KT, KOPF_H, schnauzer)
    teile += ges
    _AN_FIGUR = False
    art = lambda n: [o for o in ges if o.name.split(".")[0] in n]
    ALLE[name] = Figur(wurzel, kopf, teile, schultern=schultern, ellenbogen=ellen,
                 hueften=hueften, augen=art(("auge_w", "pupille")),
                 mund=art(("mund",)), innen=art(("zahn", "zunge")),
                 pupillen=art(("pupille",)))
    return ALLE[name]
