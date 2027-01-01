"""Die Gans. Ihr gehoert die Stadt.

Festgeschrieben wie Gus und Kevin: weiss, kleine rote Krawatte, orange
Schnabel und Fuesse, halb geschlossene Lider. Sie regt sich nie auf. Der
Witz ist, dass sie voellig still in die Kamera schaut, also Bewegung sparsam
einsetzen: ein Kopfdrehen wirkt mehr als Fluegelschlagen.

Schaut wie die Figuren nach -Y, die Wurzel sitzt am Boden. Hoehe etwa 2.6.
"""
import math
import figur as F, bewegung as B

WEISS = (0.97, 0.97, 0.95, 1)
ORANGE = (0.98, 0.55, 0.12, 1)
ROT = (0.86, 0.13, 0.16, 1)


class Gans:
    def __init__(self, pos=(0, 0, 0), drehung=0.0, gross=1.0, name="goose"):
        F._AN_FIGUR = True
        K, L = F.klotz, F.leer
        w = self.wurzel = L(name, pos, rot=(0, 0, drehung))
        w.scale = (gross,) * 3
        t = self.teile = []
        t.append(K("gansleib", (0, 0.10, 0.98), (0.44, 0.66, 0.40), WEISS, bevel=0.16, seg=4, eltern=w))
        t.append(K("gansschwanz", (0, 0.78, 1.24), (0.22, 0.22, 0.10), WEISS, bevel=0.06,
                   eltern=w, rot=(0.6, 0, 0)))
        self.hals = L("ganshals", (0, -0.38, 1.18), w)
        t.append(K("gansnacken", (0, 0, 0.42), (0.145, 0.145, 0.55), WEISS, bevel=0.06, eltern=self.hals))
        self.kopf = L("ganskopf", (0, 0, 0.98), self.hals)
        t.append(K("gansschaedel", (0, -0.05, 0.08), (0.27, 0.32, 0.24), WEISS, bevel=0.09, seg=4,
                   eltern=self.kopf))
        t.append(K("schnabel", (0, -0.52, 0.055), (0.13, 0.20, 0.05), ORANGE, bevel=0.03, eltern=self.kopf))
        self.kiefer = L("ganskiefer", (0, -0.34, -0.005), self.kopf)
        t.append(K("schnabelunten", (0, -0.16, -0.035), (0.115, 0.17, 0.035), (0.90, 0.44, 0.08, 1),
                   bevel=0.02, eltern=self.kiefer))
        self.lider = []
        for sx in (-1, 1):
            t.append(K("gansauge", (sx * 0.165, -0.375, 0.155), (0.062, 0.02, 0.075), (0.03, 0.03, 0.04, 1),
                       bevel=0.02, eltern=self.kopf))
            lid = K("ganslid", (sx * 0.165, -0.39, 0.225), (0.085, 0.022, 0.032), (0.80, 0.80, 0.80, 1),
                    bevel=0.01, eltern=self.kopf)
            self.lider.append(lid)
            t.append(lid)
        # Krawatte
        t.append(K("knoten", (0, -0.17, 0.10), (0.075, 0.045, 0.060), ROT, bevel=0.02, eltern=self.hals))
        self.krawatte = L("krawatte", (0, -0.20, 0.06), self.hals)
        t.append(K("schlips", (0, -0.03, -0.20), (0.085, 0.022, 0.20), ROT, bevel=0.02, eltern=self.krawatte))
        t.append(K("kragen", (0, 0, 0.13), (0.165, 0.165, 0.035), (0.80, 0.86, 1.0, 1), bevel=0.015,
                   eltern=self.hals))
        self.fluegel, self.beine = [], []
        for sx in (-1, 1):
            fl = L("gansfluegel", (sx * 0.45, -0.18, 1.22), w)
            t.append(K("schwinge", (sx * 0.05, 0.36, -0.20), (0.055, 0.50, 0.24), (0.90, 0.91, 0.93, 1),
                       bevel=0.05, eltern=fl))
            self.fluegel.append(fl)
            b = L("gansbein", (sx * 0.20, 0.05, 0.62), w)
            t.append(K("gansstelze", (0, 0, -0.30), (0.055, 0.055, 0.30), ORANGE, bevel=0.02, eltern=b))
            t.append(K("gansfuss", (0, -0.12, -0.585), (0.17, 0.23, 0.035), ORANGE, bevel=0.02, eltern=b))
            self.beine.append(b)
        F._AN_FIGUR = False
        self.grundstellung()
        F.ALLE[name] = self

    def _gelenke(self):
        return (self.wurzel, self.hals, self.kopf, self.kiefer, self.krawatte,
                *self.lider, *self.fluegel, *self.beine)

    def grundstellung(self):
        self.grund = [(o, o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
                      for o in self._gelenke()]

    def zuruecksetzen(self):
        for o, l, r, s in self.grund:
            o.location, o.rotation_euler, o.scale = l, r, s

    def zeigen(self, sichtbar=True):
        for o in self.teile:
            o.hide_render = not sichtbar

    # ------------------------------------------------------------ Bewegung
    def leben(self, t):
        """Fast nichts. Alle vier Sekunden ein einziges, sehr langsames Lid."""
        self.hals.location.z += 0.008 * B.welle(t, 0.25)
        x = t % 4.1
        zu = B.weich(x, 3.2, 3.45) - B.weich(x, 3.6, 3.85)
        for o in self.lider:
            o.scale.z *= 1 + 2.4 * zu
            o.location.z -= 0.065 * zu

    def schnabel(self, offen):
        """0 zu, 1 weit auf. bewegung.sprechen() ruft das beim Reden auf."""
        self.kiefer.rotation_euler.x = 0.62 * offen

    def schauen(self, seite=0.0, neigen=0.0):
        self.kopf.rotation_euler.z += seite
        self.kopf.rotation_euler.x += neigen

    def beugen(self, w):
        """Hals nach vorn unten, der Kopf bleibt waagerecht."""
        self.hals.rotation_euler.x += 1.05 * w
        self.kopf.rotation_euler.x -= 0.75 * w

    def watscheln(self, t, hz=2.0, w=1.0):
        s = math.sin(t * hz * math.tau)
        self.wurzel.rotation_euler.y += 0.15 * s * w
        self.wurzel.location.z += 0.06 * abs(s) * w
        self.kopf.rotation_euler.y -= 0.15 * s * w
        for i, b in enumerate(self.beine):
            b.rotation_euler.x += (-1, 1)[i] * 0.60 * s * w
        self.hals.rotation_euler.x += 0.10 * abs(s) * w
        self.krawatte.rotation_euler.y += 0.35 * s * w

    def flattern(self, t, w=1.0, hz=4.0):
        for i, fl in enumerate(self.fluegel):
            sx = (-1, 1)[i]
            fl.rotation_euler.y += -sx * w * (0.9 + 0.55 * B.welle(t, hz))
