"""Festes Aussehen der wiederkehrenden Leute. Nicht je Folge aendern, sonst
erkennt sie keiner wieder. Gus steht in gus.py, Kevin in kevin.py, die Gans
in gans.py. Vorlage: folgen/STAFFEL.md."""
import figur as F

HAENDLER = dict(haut="mittel", hemd=(0.36, 0.44, 0.52, 1),
                hose=(0.28, 0.28, 0.30, 1), haar_stil="kurz", haar_farbe="grau")
SCHWESTER = dict(haut="hell", hemd=(0.84, 0.72, 0.42, 1),
                 hose=(0.40, 0.44, 0.60, 1), haar_stil="lang",
                 haar_farbe="braun", gross=0.82)
# Immer von hinten oder nur die Haende, nie das Gesicht
ERZAEHLER = dict(haut="hell", hemd=(0.30, 0.52, 0.36, 1),
                 hose=(0.30, 0.34, 0.48, 1), haar_farbe="braun", gross=0.85)
MAMA = dict(haut="hell", haar_stil="lang", haar_farbe="braun",
            hemd=(0.56, 0.24, 0.28, 1), hose=(0.30, 0.28, 0.40, 1))
PAPA = dict(haut="hell", haar_farbe="schwarz", hemd=(0.36, 0.44, 0.56, 1),
            hose=(0.34, 0.30, 0.28, 1))
BUERGERMEISTER = dict(haut="mittel", haar_farbe="grau", hemd=(0.20, 0.22, 0.34, 1),
                      hose=(0.20, 0.22, 0.34, 1), gross=1.05)


def buergermeister(**kw):
    """Mit Zylinder und Amtskette."""
    f = F.figur(name="mayor", **{**BUERGERMEISTER, **kw})
    schwarz, gold = (0.07, 0.07, 0.10, 1), (0.95, 0.74, 0.22, 1)
    t = [F.klotz("krempe", (0, 0, 0.90), (1.02, 0.92, 0.05), schwarz, eltern=f.kopf),
         F.klotz("zylinder", (0, 0, 1.32), (0.64, 0.58, 0.42), schwarz, bevel=0.05, eltern=f.kopf),
         F.klotz("hutband", (0, 0, 1.02), (0.66, 0.60, 0.08), (0.80, 0.20, 0.22, 1), eltern=f.kopf)]
    for i in range(7):
        x = (i - 3) / 3
        t.append(F.klotz("amtskette", (x * 0.36, -0.36, 2.24 + 0.34 * x * x), (0.055, 0.04, 0.055),
                         gold, bevel=0.02, eltern=f.wurzel))
    t.append(F.klotz("amtskette", (0, -0.37, 2.08), (0.13, 0.04, 0.13), gold, bevel=0.04, eltern=f.wurzel))
    f.teile.extend(t)
    return f
