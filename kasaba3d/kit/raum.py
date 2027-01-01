"""Raeume, Moebel und Aussenkulissen.

Konvention wie im Figurenbaukasten: Kamera steht bei -Y und schaut nach +Y.
Die Rueckwand liegt also bei +Y, der Betrachter sieht sie frontal. Masse in
denselben Einheiten wie figur.py, eine erwachsene Figur ist 4.0 hoch.

Alles ohne Elter, also in Weltkoordinaten, ausser es steht ausdruecklich
anders dabei.
"""
import bpy, math, random
from figur import klotz, mat, kugel, leer, beweglich
from leben import streu, schief, ziegeldach, schornstein

# ------------------------------------------------------------------ Farben
HOLZ      = (0.52, 0.34, 0.20, 1)
HOLZ_HELL = (0.72, 0.52, 0.32, 1)
PUTZ      = (0.92, 0.80, 0.62, 1)
TAPETE    = (0.62, 0.68, 0.72, 1)
DIELE     = (0.58, 0.40, 0.26, 1)
STEIN     = (0.56, 0.54, 0.52, 1)
DUNKEL    = (0.16, 0.15, 0.16, 1)
GLAS      = (0.72, 0.84, 0.88, 1)
MESSING   = (0.78, 0.62, 0.26, 1)
BIRNE_AN  = (1.00, 0.80, 0.30, 1)   # kraeftig. Workbench hat kein Leuchten,
                                     # die Saettigung muss es allein tragen.
BIRNE_AUS = (0.52, 0.50, 0.48, 1)
GLUT      = 6.0                      # Selbstleuchten brennender Lampen, nur EEVEE
NACHT     = (0.17, 0.16, 0.52, 1)   # sattes Comicblau, nicht schwarz


def mix_hell(c, f=1.22):
    """Hellere Variante einer Wandfarbe, fuer die Decke.

    Die Decke zeigt nach unten. Workbench beleuchtet aus der oberen
    Halbkugel, eine nach unten gerichtete Flaeche bekommt dort gar kein
    Licht und rendert fast schwarz, egal welche Farbe gesetzt ist. Deshalb
    wird sie bewusst hell eingefaerbt, damit sie in der Vorschau als
    Flaeche lesbar bleibt. In EEVEE beleuchten die Deckenlampen sie von
    unten, dort ist der helle Ton ebenfalls richtig."""
    return (min(1.0, c[0] * f), min(1.0, c[1] * f), min(1.0, c[2] * f), 1)


# ------------------------------------------------------------------ Raum
def lichtquelle(loc, energie, farbe, weich=None):
    d = bpy.data.lights.new("licht", 'POINT')
    d.energy, d.color = energie, farbe
    if weich:
        d.shadow_soft_size = weich
    o = bpy.data.objects.new("licht", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def zimmer(breite=14.0, tiefe=10.0, hoehe=7.0, wand=TAPETE, boden=DIELE,
           sockel=True):
    """Kasten mit Rueckwand und zwei Seitenwaenden. Keine Decke, die wuerde
    das Licht abschneiden und ist im Hochformat ohnehin nie im Bild."""
    t = []
    t.append(klotz("boden", (0, 0, -0.15), (breite, tiefe, 0.15), boden, bevel=0))
    t.append(klotz("rueckwand", (0, tiefe, hoehe * 0.5),
                   (breite, 0.25, hoehe * 0.5), wand, bevel=0))
    for sx in (-1, 1):
        t.append(klotz("seitenwand", (sx * breite, tiefe * 0.4, hoehe * 0.5),
                       (0.25, tiefe * 0.6, hoehe * 0.5), wand, bevel=0))
    # Decke. Ohne sie steht ueber der Wandkante der leere Hintergrund, das
    # las sich als schwarzer Balken quer durchs obere Bilddrittel.
    t.append(klotz("decke", (0, tiefe * 0.4, hoehe + 0.2),
                   (breite, tiefe * 0.7, 0.2), mix_hell(wand), bevel=0))
    if sockel:
        t.append(klotz("sockel", (0, tiefe - 0.22, 0.22),
                       (breite, 0.09, 0.22), HOLZ, bevel=0.03))
    return t


def fenster(x=0.0, y=None, z=3.6, b=1.5, h=1.9, tiefe=10.0, vorhang=None,
            nacht=True):
    """Fenster in der Rueckwand. y wird aus tiefe bestimmt, damit es in der
    Wand sitzt und nicht davor schwebt."""
    y = tiefe - 0.26 if y is None else y
    t = []
    # Scheibe: nachts dunkelblau, sonst hell
    t.append(klotz("scheibe", (x, y + 0.01, z), (b, 0.05, h),
                   NACHT if nacht else (0.78, 0.86, 0.92, 1), bevel=0.02))
    # Rahmen aussen
    for dx, dz, sb, sh in ((0, h + 0.12, b + 0.12, 0.12), (0, -h - 0.12, b + 0.12, 0.12),
                           (b + 0.12, 0, 0.12, h + 0.24), (-b - 0.12, 0, 0.12, h + 0.24)):
        t.append(klotz("rahmen", (x + dx, y, z + dz), (sb, 0.09, sh),
                       HOLZ_HELL, bevel=0.03))
    # Kreuzsprossen
    t.append(klotz("sprosse", (x, y - 0.01, z), (b, 0.07, 0.05), HOLZ_HELL, bevel=0.02))
    t.append(klotz("sprosse", (x, y - 0.01, z), (0.05, 0.07, h), HOLZ_HELL, bevel=0.02))
    if vorhang:
        for sx in (-1, 1):
            t.append(klotz("vorhang", (x + sx * (b + 0.38), y - 0.22, z + 0.15),
                           (0.36, 0.10, h + 0.45), vorhang, bevel=0.06))
    return t


def tuer(x=0.0, y=None, b=1.1, h=2.4, tiefe=10.0, offen=0.0, farbe=HOLZ):
    """Tuer in der Rueckwand. offen 0 ist zu, 1 ist weit auf."""
    y = tiefe - 0.26 if y is None else y
    t = [klotz("tuerrahmen", (x, y, h), (b + 0.14, 0.11, h + 0.12), HOLZ_HELL, bevel=0.03),
         klotz("tuerloch", (x, y + 0.10, h), (b, 0.06, h), DUNKEL, bevel=0)]
    blatt = klotz("tuerblatt", (x - b * 0.9 * offen, y - 0.14, h),
                  (b, 0.07, h), farbe, bevel=0.04,
                  rot=(0, 0, -offen * 1.1))
    t.append(blatt)
    t.append(klotz("klinke", (x + b * 0.7, y - 0.24, h * 0.95),
                   (0.13, 0.05, 0.05), MESSING, bevel=0.02))
    return t


# -------------------------------------------------------------- Beleuchtung
def deckenlampe(x=0.0, y=5.0, z=6.2, an=True, kabel=1.3, schirm=False):
    """Nackte Gluehbirne an einem Kabel. Das Leitmotiv der Reihe."""
    t = [klotz("kabel", (x, y, z + kabel * 0.5), (0.035, 0.035, kabel * 0.5),
               DUNKEL, bevel=0)]
    t.append(klotz("fassung", (x, y, z + 0.16), (0.12, 0.12, 0.14),
                   (0.30, 0.28, 0.26, 1), bevel=0.03))
    birne = klotz("birne", (x, y, z - 0.09), (0.19, 0.19, 0.22),
                  BIRNE_AN if an else BIRNE_AUS, bevel=0.14, seg=4,
                  glut=GLUT if an else 0)
    # Das Licht sitzt IN der Birne. Ohne diese Zeile wirft die Birne in
    # EEVEE Schatten in alle Richtungen und das Zimmer bleibt dunkel.
    birne.visible_shadow = False
    t.append(birne)
    if schirm:
        t.append(klotz("schirm", (x, y, z + 0.30), (0.52, 0.52, 0.22),
                       (0.86, 0.80, 0.62, 1), bevel=0.08))
    if an:
        t.append(lichtquelle((x, y, z - 0.09), 320, (1.0, 0.86, 0.62), 0.5))
    return t


def tischlampe(x, y, z=0.0, an=True):
    t = [klotz("lampenfuss", (x, y, z + 0.10), (0.22, 0.22, 0.10), DUNKEL, bevel=0.04),
         klotz("lampenhals", (x, y, z + 0.42), (0.05, 0.05, 0.32), DUNKEL, bevel=0.02),
         klotz("lampenschirm", (x, y, z + 0.92), (0.40, 0.40, 0.30),
               (0.92, 0.84, 0.60, 1) if an else (0.70, 0.68, 0.64, 1), bevel=0.08,
               glut=2.0 if an else 0)]
    t[-1].visible_shadow = False
    if an:
        t.append(lichtquelle((x, y, z + 0.84), 140, (1.0, 0.84, 0.58), 0.4))
    return t


# ------------------------------------------------------------------ Moebel
def bett(x=0.0, y=7.0, breit=1.5, lang=3.0, decke=(0.42, 0.52, 0.66, 1)):
    t = [klotz("bettgestell", (x, y, 0.42), (breit, lang, 0.42), HOLZ, bevel=0.05),
         klotz("matratze", (x, y, 0.92), (breit - 0.06, lang - 0.06, 0.16),
               (0.88, 0.86, 0.80, 1), bevel=0.07),
         klotz("bettdecke", (x, y - lang * 0.22, 1.08),
               (breit - 0.02, lang * 0.72, 0.12), decke, bevel=0.08),
         klotz("kissen", (x, y + lang * 0.66, 1.14), (breit * 0.62, 0.42, 0.14),
               (0.94, 0.92, 0.88, 1), bevel=0.09),
         klotz("kopfteil", (x, y + lang, 1.25), (breit, 0.12, 1.25), HOLZ, bevel=0.06)]
    return t


def nachttisch(x, y, hoehe=1.05):
    return [klotz("nachttisch", (x, y, hoehe * 0.5), (0.5, 0.45, hoehe * 0.5),
                  HOLZ, bevel=0.05),
            klotz("schublade", (x, y - 0.46, hoehe * 0.62), (0.42, 0.04, 0.16),
                  HOLZ_HELL, bevel=0.03),
            klotz("griff", (x, y - 0.52, hoehe * 0.62), (0.10, 0.04, 0.04),
                  MESSING, bevel=0.02)]


def teppich(x, y, b=2.4, t_=1.8, farbe=(0.62, 0.30, 0.26, 1)):
    return [klotz("teppich", (x, y, 0.02), (b, t_, 0.02), farbe, bevel=0.01),
            klotz("teppichrand", (x, y, 0.015), (b + 0.14, t_ + 0.14, 0.015),
                  (0.80, 0.74, 0.62, 1), bevel=0.01)]


def bild(x, z, y=None, b=0.7, h=0.55, tiefe=10.0, motiv=(0.46, 0.54, 0.50, 1)):
    y = tiefe - 0.26 if y is None else y
    return [klotz("bildrahmen", (x, y - 0.04, z), (b + 0.07, 0.05, h + 0.07),
                  HOLZ, bevel=0.02),
            klotz("bildmotiv", (x, y - 0.09, z), (b, 0.02, h), motiv, bevel=0.01)]


def regal(x, y, b=1.6, h=3.2, boeden=4, farbe=HOLZ):
    """Ladenregal. Die Boeden sind leer, Ware kommt mit kiste() dazu."""
    t = [klotz("regalwand", (x, y + 0.34, h * 0.5), (b, 0.08, h * 0.5), farbe, bevel=0.03)]
    for sx in (-1, 1):
        t.append(klotz("regalseite", (x + sx * b, y, h * 0.5), (0.08, 0.34, h * 0.5),
                       farbe, bevel=0.03))
    for i in range(boeden):
        z = h * (i + 0.5) / boeden
        t.append(klotz("regalboden", (x, y, z), (b, 0.34, 0.06), farbe, bevel=0.02))
    return t


def kiste(x, y, z, s=0.34, farbe=(0.74, 0.58, 0.34, 1)):
    return [klotz("kiste", (x, y, z + s), (s, s * 0.8, s), farbe, bevel=0.03),
            klotz("kistenband", (x, y - s * 0.81, z + s), (s * 0.7, 0.02, s * 0.3),
                  (0.86, 0.80, 0.68, 1), bevel=0.01)]


def theke(x=0.0, y=3.0, b=3.2, h=1.25):
    return [klotz("theke", (x, y, h * 0.5), (b, 0.65, h * 0.5), HOLZ, bevel=0.05),
            klotz("thekenplatte", (x, y, h + 0.06), (b + 0.12, 0.76, 0.07),
                  HOLZ_HELL, bevel=0.03)]


# ------------------------------------------------------------- Aussen
def haus(x, y, b=2.2, h=4.5, tiefe=2.0, wand=PUTZ, dach=(0.44, 0.26, 0.22, 1),
         fenster_an=None, reihen=2, seed=0, kamin=True, streuen=True,
         dunkel=(), glas=(0.09, 0.10, 0.14, 1)):
    """Haus mit Ziegeldach und beleuchteten Fenstern.

    fenster_an ist die Zahl der brennenden Fenster, None heisst alle. In
    dieser Stadt brennt ueberall Licht, das ist die Praemisse der Reihe.

    dunkel sind die Nummern einzelner Fenster, in denen kein Licht brennt,
    gezaehlt von unten links nach oben rechts. Das Fenster selbst wird
    dunkel, es wird kein zweites davorgesetzt.

    streuen gibt Wandfarbe, Dachfarbe und jedem Fenster eine eigene leichte
    Abweichung. Ohne das steht da eine Reihe identischer Kloetze."""
    rnd = random.Random(500 + seed)
    wf = streu(wand, rnd, h=0.03, v=0.10) if streuen else wand
    t = [klotz("hauswand", (x, y, h * 0.5), (b, tiefe, h * 0.5), wf, bevel=0.05)]
    t.append(giebel(x, y, b, h, tiefe, wf))
    t += ziegeldach(x, y, b, h, tiefe, dach, seed=seed)
    if kamin:
        t += schornstein(x + b * rnd.uniform(-0.45, 0.45), y + tiefe * 0.3,
                         h + b * 0.26, rnd, h=rnd.uniform(0.45, 0.78))
    pro_reihe = 2
    n = reihen * pro_reihe
    an = list(range(n)) if fenster_an is None else rnd.sample(range(n), min(fenster_an, n))
    for i in range(n):
        r, c = divmod(i, pro_reihe)
        fx = x + (c - (pro_reihe - 1) / 2) * b * 0.95
        # Oberste Reihe bei 0.78 der Hoehe, sonst ragt sie ins Dach
        fz = h * (0.24 + (0.54 / (reihen - 1) if reihen > 1 else 0.2) * r)
        brennt = i in an and i not in dunkel
        fc = streu(BIRNE_AN, rnd, h=0.05, v=0.12) if brennt else glas
        t.append(klotz("hausfenster", (fx, y - tiefe - 0.03, fz), (0.30, 0.04, 0.38),
                       fc, bevel=0.02, glut=2.5 if brennt else 0))
        t[-1]["fenster"] = i
        t.append(klotz("fensterkreuz", (fx, y - tiefe - 0.07, fz), (0.32, 0.03, 0.035),
                       wf, bevel=0.01))
        if brennt:
            t.append(lichtquelle((fx, y - tiefe - 0.6, fz), 26, (1.0, 0.85, 0.58)))
    return t


def teller(x, y, z, voll=False, eltern=None):
    """Runder Teller, z ist die Tischplatte."""
    t = [kugel("teller", (x, y, z + 0.03), 0.34, (0.96, 0.96, 0.98, 1), 3, eltern),
         kugel("tellerrand", (x, y, z + 0.05), 0.24, (0.62, 0.80, 0.95, 1), 3, eltern)]
    for o in t:
        o.scale.z = 0.12
    if voll:
        for i, (dx, dy) in enumerate(((-0.09, 0), (0.09, 0.04), (0, -0.08))):
            t.append(kugel("essen", (x + dx, y + dy, z + 0.14), 0.10,
                           ((0.86, 0.36, 0.22, 1), (0.42, 0.72, 0.30, 1), (0.96, 0.80, 0.36, 1))[i],
                           2, eltern))
    return t


def schuessel(loc=(0, 0, 0), eltern=None, r=0.30):
    """Muesli. Gibt den Halter zurueck, Drehpunkt ist die Mitte."""
    h = leer("schuessel", loc, eltern)
    s = kugel("schuesselwand", (0, 0, 0), r, (0.95, 0.34, 0.40, 1), 3, h)
    s.scale.z = 0.72
    m = kugel("milch", (0, 0, r * 0.52), r * 0.86, (0.98, 0.97, 0.93, 1), 3, h)
    m.scale.z = 0.35
    for i in range(7):
        a = i * 2.4
        klotz("flocke", (math.cos(a) * r * 0.45 * (i % 3) / 2, math.sin(a) * r * 0.45 * (i % 3) / 2, r * 0.84),
              (0.045, 0.045, 0.03), (0.95, 0.66, 0.22, 1), bevel=0.01, seg=2, eltern=h,
              rot=(0.3 * i, 0.2 * i, a))
    return h


def salzstreuer(loc=(0, 0, 0), s=1.0, eltern=None):
    """Glas mit Metallkappe. Drehpunkt am Boden. Hoehe 0.5 mal s."""
    h = leer("salzstreuer", loc, eltern)
    klotz("salzglas", (0, 0, 0.17 * s), (0.11 * s, 0.11 * s, 0.17 * s), (0.80, 0.92, 0.98, 1),
          bevel=0.03 * s, eltern=h)
    klotz("salz", (0, -0.005 * s, 0.13 * s), (0.107 * s, 0.112 * s, 0.10 * s), (0.99, 0.99, 0.99, 1),
          bevel=0.02 * s, eltern=h)
    klotz("salzkappe", (0, 0, 0.40 * s), (0.12 * s, 0.12 * s, 0.07 * s), (0.62, 0.64, 0.70, 1),
          bevel=0.04 * s, eltern=h)
    # Ein S aus drei Balken waere Schrift. Drei Loecher oben reichen als Zeichen.
    for i in range(3):
        klotz("salzloch", ((i - 1) * 0.05 * s, 0, 0.472 * s), (0.014 * s, 0.014 * s, 0.004 * s),
              (0.1, 0.1, 0.12, 1), bevel=0, eltern=h)
    return h


def lasagne(loc=(0, 0, 0), eltern=None, foto=True, s=1.0):
    """foto=True ist die laminierte: ein Blatt mit Folienrand, auf das ein
    Stueck Lasagne gemalt ist. Von vorn sieht sie fast echt aus, gekippt ist
    sie duenn wie Papier. foto=False ist eine echte."""
    h = leer("lasagne", loc, eltern)
    nudel, sosse, kaese = (0.98, 0.80, 0.42, 1), (0.84, 0.22, 0.12, 1), (1.0, 0.70, 0.16, 1)
    if not foto:
        for i in range(5):
            klotz("lage", (0, 0, (0.03 + i * 0.055) * s), ((0.27 + 0.01 * (i % 2)) * s, 0.20 * s, 0.026 * s),
                  sosse if i % 2 else nudel, bevel=0.01, seg=2, eltern=h)
        klotz("kaese", (0, 0, 0.31 * s), (0.28 * s, 0.21 * s, 0.025 * s), kaese, bevel=0.02, eltern=h)
        return h
    folie = klotz("folie", (0, 0, 0.008), (0.40 * s, 0.32 * s, 0.006), (0.90, 0.96, 1.0, 1), bevel=0, eltern=h)
    folie.data.materials[0] = mat("folie", (0.90, 0.96, 1.0, 1), 0.06)
    klotz("fotopapier", (0, 0, 0.016), (0.35 * s, 0.27 * s, 0.003), (1.0, 0.98, 0.92, 1), bevel=0, eltern=h)
    for i in range(5):
        klotz("foto", (0, (-0.15 + i * 0.06) * s, 0.021), (0.27 * s, 0.030 * s, 0.002),
              sosse if i % 2 else nudel, bevel=0, eltern=h)
    klotz("foto", (0, 0.165 * s, 0.022), (0.28 * s, 0.040 * s, 0.002), kaese, bevel=0, eltern=h)
    # Blitzlicht auf dem Foto, damit klar ist, dass es eins ist
    klotz("fotoglanz", (0.17 * s, 0.05 * s, 0.026), (0.028 * s, 0.20 * s, 0.001), (1, 1, 1, 1), bevel=0,
          eltern=h, rot=(0, 0, -0.5))
    return h


def wand_mit_loechern(breite, hoehe, y, farbe, loecher, dicke=0.25):
    """Rueckwand aus Stuecken. loecher ist eine Liste (x, unten, oben, halbe
    Breite), die Loecher duerfen sich in x nicht ueberlappen."""
    t, x0 = [], -breite

    def stueck(a, b, u, o):
        if b - a > 0.01 and o - u > 0.01:
            t.append(klotz("wand", ((a + b) / 2, y, (u + o) / 2), ((b - a) / 2, dicke, (o - u) / 2),
                           farbe, bevel=0))
    for x, u, o, b in sorted(loecher):
        stueck(x0, x - b, 0, hoehe)
        stueck(x - b, x + b, 0, u)
        stueck(x - b, x + b, o, hoehe)
        x0 = x + b
    stueck(x0, breite, 0, hoehe)
    return t


def giebel(x, y, b, z, tiefe, farbe):
    """Dreieckiger Koerper unter dem Dach. Ohne ihn schaut man zwischen
    Hauswand und Ziegeln durch das Haus hindurch."""
    h = b * 0.40
    v = [(sx * b * 0.92, sy * (tiefe - 0.02), 0) for sy in (-1, 1) for sx in (-1, 1)]
    v += [(0, sy * (tiefe - 0.02), h) for sy in (-1, 1)]
    me = bpy.data.meshes.new("giebel")
    me.from_pydata(v, [], [(0, 1, 4), (3, 2, 5), (0, 4, 5, 2), (1, 3, 5, 4),
                           (0, 2, 3, 1)])
    o = bpy.data.objects.new("giebel", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z)
    me.materials.append(mat("hauswand", farbe))
    o.color = farbe
    return o


def gluehbirne(loc=(0, 0, 0), r=0.17, an=False, eltern=None):
    """Lose Birne in der Hand oder auf dem Boden. Gibt (halter, teile)
    zurueck, bewegt wird nur der Halter. Er sitzt in der Glasmitte."""
    h = leer("birnenhalter", loc, eltern)
    t = [kugel("birnenglas", (0, 0, 0), r, BIRNE_AN if an else (0.96, 0.90, 0.70, 1),
               eltern=h, glut=GLUT if an else 0.25),
         klotz("birnensockel", (0, 0, r * 1.25), (r * 0.48, r * 0.48, r * 0.50),
               (0.62, 0.60, 0.56, 1), bevel=0.02, seg=2, eltern=h)]
    return h, t


def laterne(x, y, h=4.2, an=True):
    t = [klotz("mast", (x, y, h * 0.5), (0.08, 0.08, h * 0.5), DUNKEL, bevel=0.02),
         klotz("laternenkopf", (x, y, h + 0.22), (0.28, 0.28, 0.26),
               BIRNE_AN if an else BIRNE_AUS, bevel=0.06, glut=GLUT if an else 0),
         klotz("laternenhut", (x, y, h + 0.52), (0.36, 0.36, 0.07), DUNKEL, bevel=0.03)]
    t[1].visible_shadow = False
    if an:
        t.append(lichtquelle((x, y, h + 0.18), 220, (1.0, 0.86, 0.60), 0.6))
    return t


def pflaster(breite=30, tiefe=24, farbe=STEIN):
    return [klotz("pflaster", (0, tiefe * 0.3, -0.15), (breite, tiefe, 0.15),
                  farbe, bevel=0)]


def nachthimmel(hoehe=26, farbe=NACHT):
    """Grosse Platte weit hinten. Workbench kennt keinen Welthintergrund mit
    Verlauf, also wird der Himmel als Flaeche gestellt."""
    return [klotz("himmel", (0, 34, hoehe * 0.4), (44, 0.4, hoehe), farbe, bevel=0)]
