"""Werkzeuge gegen den Baukasten-Eindruck.

Das Problem der ersten Fassung: jedes Objekt war derselbe Quader mit
derselben Kantenrundung in einer flachen Farbe, perfekt ausgerichtet. So
liest sich eine Szene als Haufen Kloetze und nicht als Ort.

Dagegen hilft viererlei, und zwar in dieser Reihenfolge der Wirkung:
1. Farbstreuung je Objekt, damit eine Wand aus zwanzig Kisten nicht eine
   einzige Flaeche ist
2. leichte Schieflagen und Hoehenunterschiede, nichts steht exakt gerade
3. gegliederte Flaechen statt einer grossen: Dielen, Fliesen, Ziegelreihen
4. Kram, der herumsteht und nichts tut
"""
import bpy, math, random
from figur import klotz


def streu(c, rnd, h=0.035, v=0.085):
    """Farbe leicht streuen. h verschiebt den Farbton ueber die Kanaele,
    v die Helligkeit. Kleine Werte reichen: schon drei Prozent Unterschied
    loesen eine Flaeche optisch in Einzelteile auf."""
    f = 1.0 + rnd.uniform(-v, v)
    return (min(1.0, max(0.0, c[0] * f + rnd.uniform(-h, h))),
            min(1.0, max(0.0, c[1] * f + rnd.uniform(-h, h) * 0.7)),
            min(1.0, max(0.0, c[2] * f + rnd.uniform(-h, h) * 0.5)),
            c[3] if len(c) > 3 else 1.0)


def schief(rnd, max_grad=3.5):
    """Kleine Zufallsdrehung in Radiant. Drei Grad reichen, damit ein Regal
    nicht wie aus dem Katalog aussieht."""
    r = math.radians(max_grad)
    return (rnd.uniform(-r, r) * 0.4, rnd.uniform(-r, r) * 0.4, rnd.uniform(-r, r))


# --------------------------------------------------------- Gegliederte Boeden
def dielenboden(breite, tiefe, farbe, seed=0, brett=0.62):
    """Boden aus einzelnen Brettern mit gestreuter Farbe.

    Eine einzige Bodenplatte ist die groesste zusammenhaengende Flaeche im
    Bild und damit der groesste Einzelgrund fuer den Baukasten-Eindruck."""
    rnd = random.Random(1100 + seed)
    t = []
    n = int(breite * 2 / brett) + 1
    for i in range(n):
        x = -breite + brett * (i + 0.5)
        t.append(klotz("diele", (x, tiefe * 0.35, -0.12),
                       (brett * 0.47, tiefe * 0.9, 0.12),
                       streu(farbe, rnd, h=0.022, v=0.10), bevel=0.02))
    return t


def fliesenboden(breite, tiefe, a=(0.78, 0.74, 0.68, 1), b=(0.42, 0.38, 0.36, 1),
                 seed=0, kachel=1.05, vorn=None):
    """Schachbrett. Gibt jedem Innenraum sofort Tiefe, weil die Fluchtlinien
    sichtbar werden. vorn ist die Vorderkante (y), falls die Kamera sie sieht."""
    rnd = random.Random(1200 + seed)
    t = []
    nx = int(breite * 2 / kachel) + 1
    y0 = -tiefe * 0.25 if vorn is None else vorn
    ny = int((tiefe * 1.65 - y0) / kachel) + 1
    # Dunkler Grund, sonst leuchtet das Umgebungslicht durch die mittlere Fuge
    t.append(klotz("grund", (0, y0 + ny * kachel / 2, -0.30), (breite, ny * kachel / 2, 0.04),
                   tuple(z * 0.45 for z in b[:3]) + (1,), bevel=0))
    for ix in range(nx):
        for iy in range(ny):
            x = -breite + kachel * (ix + 0.5)
            y = y0 + kachel * (iy + 0.5)
            c = a if (ix + iy) % 2 == 0 else b
            t.append(klotz("fliese", (x, y, -0.12),
                           (kachel * 0.48, kachel * 0.48, 0.12),
                           streu(c, rnd, h=0.018, v=0.06), bevel=0.025))
    return t


def ziegeldach(x, y, b, z, tiefe, farbe, seed=0, reihen=5):
    """Dach aus einzelnen Ziegelreihen statt einer glatten Platte."""
    rnd = random.Random(1300 + seed)
    t = []
    for sx in (-1, 1):
        for i in range(reihen):
            f = i / float(reihen)
            t.append(klotz("ziegel",
                           (x + sx * b * (0.12 + 0.76 * f),
                            y, z + b * 0.42 * (1.0 - f) + 0.02),
                           (b * 0.42 / reihen * 1.3, tiefe + 0.16, 0.055),
                           streu(farbe, rnd, h=0.03, v=0.11), bevel=0.02,
                           rot=(0, sx * 0.62, 0)))
    return t


# ----------------------------------------------------------------- Kleinkram
def stuhl(x, y, rnd=None, farbe=(0.52, 0.34, 0.20, 1), hoehe=1.5):
    rnd = rnd or random.Random(0)
    dreh = rnd.uniform(-0.9, 0.9)
    t = [klotz("sitz", (x, y, hoehe * 0.58), (0.38, 0.36, 0.07),
               streu(farbe, rnd), bevel=0.03, rot=(0, 0, dreh)),
         klotz("lehne", (x - math.sin(dreh) * 0.34, y + math.cos(dreh) * 0.34,
                         hoehe * 0.92), (0.36, 0.06, 0.36),
               streu(farbe, rnd), bevel=0.03, rot=(0, 0, dreh))]
    for dx, dy in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
        ca, sa = math.cos(dreh), math.sin(dreh)
        t.append(klotz("stuhlbein", (x + dx * ca - dy * sa, y + dx * sa + dy * ca,
                                     hoehe * 0.29),
                       (0.05, 0.05, hoehe * 0.29), streu(farbe, rnd), bevel=0.015))
    return t


def eimer(x, y, rnd=None, farbe=(0.44, 0.48, 0.52, 1), s=0.32):
    rnd = rnd or random.Random(0)
    return [klotz("eimer", (x, y, s * 0.9), (s, s, s * 0.9),
                  streu(farbe, rnd), bevel=0.09, seg=3, rot=schief(rnd, 5)),
            klotz("henkel", (x, y, s * 1.95), (s * 0.95, 0.035, 0.035),
                  (0.30, 0.30, 0.32, 1), bevel=0.015)]


def flasche(x, y, z=0.0, rnd=None, farbe=(0.32, 0.46, 0.30, 1), h=0.42):
    rnd = rnd or random.Random(0)
    return [klotz("flasche", (x, y, z + h * 0.6), (0.085, 0.085, h * 0.6),
                  streu(farbe, rnd), bevel=0.05, seg=3),
            klotz("hals", (x, y, z + h * 1.45), (0.04, 0.04, h * 0.3),
                  streu(farbe, rnd), bevel=0.03, seg=2)]


def besen(x, y, rnd=None, h=2.2, dreh=0.22):
    rnd = rnd or random.Random(0)
    return [klotz("stiel", (x, y, h * 0.5), (0.045, 0.045, h * 0.5),
                  (0.62, 0.46, 0.28, 1), bevel=0.02, rot=(dreh, 0, 0.3)),
            klotz("borsten", (x - math.sin(0.3) * h * dreh,
                              y + h * dreh * 0.9, 0.18),
                  (0.30, 0.10, 0.18), (0.48, 0.38, 0.22, 1), bevel=0.04)]


def schild(x, y, z, text_farbe=(0.86, 0.80, 0.62, 1), b=1.3, h=0.42,
           rahmen=(0.34, 0.26, 0.20, 1), rnd=None):
    rnd = rnd or random.Random(0)
    # Beide Teile gleich verdreht, sonst sticht der Rahmen durch die Flaeche
    dreh = (0, rnd.uniform(-0.02, 0.02), 0)
    return [klotz("schildrahmen", (x, y, z), (b + 0.07, 0.07, h + 0.07),
                  rahmen, bevel=0.03, rot=dreh),
            klotz("schildflaeche", (x, y - 0.06, z), (b, 0.03, h),
                  text_farbe, bevel=0.02, rot=dreh)]


def waescheleine(x0, x1, y, z, rnd=None, stuecke=5):
    """Waesche quer ueber die Gasse. Bringt Hoehe und Unordnung ins Bild."""
    rnd = rnd or random.Random(0)
    t = [klotz("leine", ((x0 + x1) * 0.5, y, z), ((x1 - x0) * 0.5, 0.02, 0.02),
               (0.24, 0.22, 0.20, 1), bevel=0)]
    farben = ((0.78, 0.74, 0.68, 1), (0.52, 0.60, 0.70, 1), (0.74, 0.56, 0.44, 1),
              (0.60, 0.68, 0.56, 1))
    for i in range(stuecke):
        f = (i + 0.5) / stuecke
        x = x0 + (x1 - x0) * f
        hh = rnd.uniform(0.34, 0.62)
        t.append(klotz("waesche", (x, y, z - hh - 0.02),
                       (rnd.uniform(0.17, 0.27), 0.025, hh),
                       streu(rnd.choice(farben), rnd), bevel=0.04,
                       rot=(0, rnd.uniform(-0.12, 0.12), 0)))
    return t


def schornstein(x, y, z, rnd=None, h=0.6, farbe=(0.46, 0.34, 0.30, 1)):
    rnd = rnd or random.Random(0)
    return [klotz("schornstein", (x, y, z + h * 0.5), (0.17, 0.17, h * 0.5),
                  streu(farbe, rnd), bevel=0.03),
            klotz("kamindeckel", (x, y, z + h + 0.05), (0.22, 0.22, 0.05),
                  (0.30, 0.28, 0.28, 1), bevel=0.02)]


def markise(x, y, z, b=1.6, farbe=(0.68, 0.30, 0.26, 1), streifen=(0.86, 0.82, 0.74, 1)):
    """Gestreifte Ladenmarkise. Ein einzelnes gestreiftes Element bricht eine
    ganze Hausfront auf."""
    t = []
    n = 6
    for i in range(n):
        x0 = x - b + (2 * b) * (i + 0.5) / n
        t.append(klotz("markise", (x0, y, z), (b / n * 0.98, 0.52, 0.07),
                       farbe if i % 2 == 0 else streifen, bevel=0.02,
                       rot=(0.34, 0, 0)))
    return t


def blumenkasten(x, y, z, rnd=None, b=0.38):
    rnd = rnd or random.Random(0)
    t = [klotz("kasten", (x, y, z), (b, 0.13, 0.11), (0.48, 0.34, 0.24, 1),
               bevel=0.03)]
    for i in range(3):
        t.append(klotz("blume", (x + (i - 1) * b * 0.6, y - 0.02, z + 0.16),
                       (0.09, 0.09, 0.09),
                       streu((0.72, 0.30, 0.32, 1), rnd, h=0.14, v=0.16),
                       bevel=0.04, seg=3))
    return t


# ------------------------------------------------------- Vor dem Rendern
def verfestigen(verbinden=True):
    """Kantenrundung fest ins Netz rechnen und statische Teile verbinden.

    Der Bevel ist ein Modifikator. Blender wertet ihn bei JEDEM Bild neu aus,
    bei tausend Objekten kostet das ein Vielfaches der eigentlichen
    Rasterung. Einmal angewandt ist es gewoehnliche Geometrie und das Bild
    kostet nur noch, was es rastert.

    verbinden fasst zusaetzlich alles zusammen, was sich nicht bewegt. Jedes
    Objekt kostet Blender pro Bild einen festen Betrag, unabhaengig von
    seiner Groesse, deshalb ist ein Boden aus achthundert Fliesen teurer als
    ein Netz mit achthundert Flaechen.

    NACH dem Verbinden lassen sich die Einzelteile nicht mehr bewegen. Also
    erst alles setzen, was sich im Clip nicht aendert, dann verfestigen,
    dann die beweglichen Teile bauen.
    """
    import bpy
    fest = [o for o in bpy.data.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in fest:
        if not o.modifiers:
            continue
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except RuntimeError:
                o.modifiers.remove(m)
    if not verbinden or len(fest) < 2:
        return len(fest)
    # Objektfarbe geht beim Verbinden verloren, sie haengt am Objekt und
    # nicht am Netz. Also vorher nach Farbe gruppieren und je Farbe ein
    # Netz bilden, dann stimmt die Workbench-Einfaerbung weiter.
    gruppen = {}
    for o in fest:
        # Figuren und alles Bewegliche in Ruhe lassen
        if o.parent is not None or o.get("beweglich"):
            continue
        gruppen.setdefault(tuple(round(v, 4) for v in o.color), []).append(o)
    uebrig = 0
    for farbe, gruppe in gruppen.items():
        if len(gruppe) < 2:
            uebrig += 1
            continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in gruppe:
            o.select_set(True)
        bpy.context.view_layer.objects.active = gruppe[0]
        bpy.ops.object.join()
        uebrig += 1
    return uebrig
