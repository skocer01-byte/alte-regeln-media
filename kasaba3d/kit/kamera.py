"""Kamera mit Einstellungsgroessen und Fahrten.

Eine Einstellung wird in schnitt.json in Worten beschrieben, nicht in
Koordinaten:

    {"ziel": "schwester", "groesse": "nah", "fahrt": "rein"}

ziel     Name eines Objekts in der Szene, ein Punkt [x, y, z] oder nichts.
         Ohne Ziel gilt die Kamera, die das Set vorschlaegt.
groesse  Wie viel Hoehe ins Bild passt, siehe GROESSE.
winkel   Grad um das Ziel herum, 0 ist frontal, plus ist von rechts.
hoehe    Grad ueber dem Ziel, minus ist Froschperspektive.
fahrt    Bewegung waehrend der Einstellung, siehe FAHRT.
staerke  Wie weit die Fahrt geht, 1.0 ist normal.
folgen   true laesst die Kamera dem Ziel hinterherschauen.
naeher   Faktor auf die Bildhoehe, 0.7 ist enger. Nutzt der automatische Takt.

Dazu kommen Stoesse: Sekunden, zu denen das Bild schlagartig heranspringt
und kurz wackelt. Sie liegen auf den Pointen.
"""
import bpy, math
from mathutils import Vector

# Sichtbare Hoehe in Einheiten. Eine erwachsene Figur ist 4.0 hoch.
GROESSE = {"totale": 15.0, "halbtotal": 8.5, "halbnah": 5.4, "nah": 4.3, "detail": 1.7}

# (Faktor Abstand Anfang, Ende), (seitlich Anfang, Ende), (hoch Anfang, Ende),
# die letzten beiden als Anteil der Bildhoehe.
FAHRT = {
    "still":  ((1.00, 0.98), (0.0, 0.0),     (0.0, 0.0)),
    "rein":   ((1.08, 0.88), (0.0, 0.0),     (0.0, 0.0)),
    "raus":   ((0.88, 1.10), (0.0, 0.0),     (0.0, 0.0)),
    "links":  ((1.00, 0.97), (0.09, -0.09),  (0.0, 0.0)),
    "rechts": ((1.00, 0.97), (-0.09, 0.09),  (0.0, 0.0)),
    "hoch":   ((1.00, 0.97), (0.0, 0.0),     (-0.10, 0.10)),
    "runter": ((1.00, 0.97), (0.0, 0.0),     (0.10, -0.10)),
}


def _weich(t):
    """Fast gleichmaessig, nur an den Enden sanft. Voll geglaettete Fahrten
    stehen am Schnitt still und machen kurze Einstellungen zaeh."""
    return 0.65 * t + 0.35 * t * t * (3 - 2 * t)


# Hoehe des Blickpunkts ueber der Wurzel. Ohne Eintrag gilt eine Figur.
BLICKHOEHE = {"goose": 2.0, "extrateller": 0.1}


def _punkt(ziel):
    if isinstance(ziel, (list, tuple)):
        return Vector(ziel)
    o = bpy.data.objects.get(ziel)
    if o is None:
        raise KeyError("Kameraziel %r gibt es in dieser Szene nicht" % ziel)
    bpy.context.view_layer.update()
    m = o.matrix_world
    # Figuren haben ihre Wurzel am Boden, geschaut wird aufs Gesicht.
    if o.type == 'EMPTY':
        return m.translation + Vector((0, 0, BLICKHOEHE.get(ziel, 3.15) * m.to_scale().z))
    ecken = [m @ Vector(e) for e in o.bound_box]
    return sum(ecken, Vector()) / 8


class Kamera:
    def __init__(self, sc, vorschlag, angaben, stoesse=()):
        self.a = angaben or {}
        self.stoesse = stoesse
        kam, lens, rot = vorschlag
        daten = bpy.data.cameras.new("kamera")
        self.o = bpy.data.objects.new("kamera", daten)
        sc.collection.objects.link(self.o)
        sc.camera = self.o
        daten.lens = self.a.get("brennweite", lens)
        daten.clip_end = 300
        self.fahrt = FAHRT[self.a.get("fahrt", "rein")]
        self.staerke = self.a.get("staerke", 1.0)
        # Im Hochformat gilt der Sensor (36 mm) fuer die Bildhoehe.
        self.tan = 18.0 / daten.lens
        self.ziel = None
        z = self.a.get("ziel")
        if isinstance(z, str) and z not in bpy.data.objects:
            print("ZIEL FEHLT %s, nehme die Kamera der Szene" % z, flush=True)
            self.a = {k: v for k, v in self.a.items() if k not in ("ziel", "folgen")}
        if self.a.get("ziel") is not None:
            self.hoehe = GROESSE[self.a.get("groesse", "halbnah")]
            w, h = math.radians(self.a.get("winkel", 0)), math.radians(self.a.get("hoehe", 3))
            self.richtung = Vector((math.sin(w) * math.cos(h), -math.cos(w) * math.cos(h),
                                    math.sin(h)))
            self.ziel = _punkt(self.a["ziel"])
        else:
            from mathutils import Euler
            blick = Euler(rot).to_matrix() @ Vector((0, 0, -1))
            weit = 11.0
            # Etwas enger als der Vorschlag, sonst schaut man beim Zurueckfahren
            # ueber die Vorderkante des Bodens ins Leere.
            self.hoehe = 2 * weit * self.tan * self.a.get("weite", 0.84)
            self.richtung = -blick
            self.ziel = Vector(kam) + blick * weit

    def aktivieren(self):
        bpy.context.scene.camera = self.o

    def _stoss(self, sek):
        """(Zoomfaktor, Wackeln) zur Zeit sek. Springt in 2 Bildern heran,
        federt leicht zurueck und bleibt dann bis zum Schnitt naeher dran."""
        zoom, wackeln = 1.0, 0.0
        for s in self.stoesse:
            d = sek - s
            if d < 0:
                continue
            zoom *= 1.0 - 0.24 * min(1.0, d / 0.07) * (1.0 - 0.25 * min(1.0, d / 0.35))
            wackeln = max(wackeln, math.exp(-d * 7.0))
        return zoom, wackeln

    def stellen(self, t, sek=0.0):
        t = _weich(min(1.0, max(0.0, t)))
        def lauf(p, s=self.staerke):
            mitte = (p[0] + p[1]) / 2
            return mitte + (p[0] + (p[1] - p[0]) * t - mitte) * s
        d, seite, hoch = self.fahrt
        if self.a.get("folgen"):
            self.ziel = _punkt(self.a["ziel"])
        zoom, wackeln = self._stoss(sek)
        zoom *= self.a.get("naeher", 1.0)
        # Nie enger als ein Gesicht, sonst fuellt eine Wange das ganze Bild
        hoehe = max(self.hoehe * zoom, min(self.hoehe, 3.4))
        dreh = (-self.richtung).to_track_quat('-Z', 'Y')
        rechts, oben = dreh @ Vector((1, 0, 0)), dreh @ Vector((0, 1, 0))
        abstand = hoehe / 2 / self.tan * lauf(d)
        # Mit Ziel sitzt das Gesicht etwas ueber der Mitte, darunter ist Platz
        # fuer die Untertitel.
        tief = self.a.get("tief", 0.10 if self.a.get("ziel") is not None else 0.0)
        mitte = (self.ziel + rechts * (lauf(seite) + self.a.get("seite", 0)
                                         + 0.022 * wackeln * math.sin(sek * 71)) * hoehe
                 + oben * (lauf(hoch) - tief + 0.022 * wackeln * math.cos(sek * 57)) * hoehe)
        self.o.location = mitte + self.richtung * abstand
        self.o.rotation_mode = 'QUATERNION'
        self.o.rotation_quaternion = dreh
