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


OPA = dict(haut="hell", haar_farbe="grau", hemd=(0.48, 0.34, 0.22, 1), hose=(0.34, 0.32, 0.30, 1), gross=0.94)
OMA = dict(haut="hell", haar_stil="lang", haar_farbe="grau", hemd=(0.86, 0.52, 0.56, 1),
           hose=(0.52, 0.38, 0.52, 1), gross=0.90)
TANTE = dict(haut="hell", haar_stil="lang", haar_farbe="rot", hemd=(0.52, 0.34, 0.66, 1),
             hose=(0.30, 0.28, 0.36, 1))
BEIGE = (0.80, 0.70, 0.54, 1)
MONDAY = dict(haut="hell", haar_farbe="blond", hemd=BEIGE, hose=(0.70, 0.60, 0.46, 1), gross=1.02)
DALE = dict(haut="mittel", haar_farbe="grau", hemd=(0.34, 0.46, 0.34, 1), hose=(0.36, 0.30, 0.24, 1))
PIZZABOTE = dict(haut="warm", haar_farbe="schwarz", hemd=(0.86, 0.20, 0.18, 1), hose=(0.22, 0.22, 0.26, 1), gross=0.95)
PRIESTER = dict(haut="mittel", haar_farbe="grau", hemd=(0.10, 0.10, 0.13, 1), hose=(0.10, 0.10, 0.13, 1))
POSTBOTE = dict(haut="dunkel", haar_farbe="schwarz", hemd=(0.24, 0.42, 0.78, 1), hose=(0.20, 0.26, 0.42, 1))
FAHRER = dict(haut="hell", haar_stil="stacheln", haar_farbe="blond", hemd=(0.30, 0.62, 0.42, 1), hose=(0.26, 0.28, 0.40, 1))


def bart(f, laenge=2.5, farbe=(0.74, 0.72, 0.68, 1)):
    """Vollbart ab dem Kinn. 2.5 reicht bis zum Boden, 0.9 sind neun Tage in
    dieser Stadt. Haengt am Kopf. Gibt die Teile zurueck."""
    n = max(2, round(laenge / 0.45))
    t = [F.klotz("bart", (sx * 0.62, -0.62, -0.42), (0.14, 0.12, 0.22), farbe, bevel=0.05, eltern=f.kopf) for sx in (-1, 1)]
    for i in range(n):
        b = 0.60 * (1 - 0.62 * i / n)
        t.append(F.klotz("bart", (0.03 * (-1) ** i, -0.76 - 0.02 * (i % 2), -0.70 - (i + 0.35) * laenge / n),
                         (b, 0.11, laenge / n * 0.56), farbe, bevel=0.05, eltern=f.kopf))
    f.teile.extend(t)
    return t


def kappe(f, farbe):
    t = [F.klotz("kappe", (0, 0.02, 0.80), (0.83, 0.74, 0.17), farbe, bevel=0.09, eltern=f.kopf),
         F.klotz("schirm", (0, -0.92, 0.68), (0.62, 0.30, 0.04), farbe, bevel=0.03, eltern=f.kopf)]
    f.teile.extend(t)
    return t


def dale(**kw):
    f = F.figur(name="dale", **{**DALE, "ausdruck": "platt", **kw})
    bart(f, 2.45)
    return f


def pizzabote(**kw):
    f = F.figur(name="pizzabote", **{**PIZZABOTE, **kw})
    kappe(f, (0.90, 0.22, 0.18, 1))
    return f


def monday(**kw):
    """Der Montag. Schluesselband, alles beige, unertraeglich gut gelaunt."""
    f = F.figur(name="monday", **{**MONDAY, "ausdruck": "grins", **kw})
    band = (0.24, 0.48, 0.86, 1)
    t = [F.klotz("schluesselband", (sx * 0.17, -0.34, 2.30), (0.035, 0.02, 0.38), band, bevel=0.01,
                 eltern=f.wurzel, rot=(0, sx * 0.42, 0)) for sx in (-1, 1)]
    t.append(F.klotz("ausweis", (0, -0.36, 1.84), (0.17, 0.02, 0.13), (0.98, 0.98, 0.98, 1), bevel=0.02, eltern=f.wurzel))
    t.append(F.klotz("ausweisbild", (-0.07, -0.385, 1.85), (0.055, 0.01, 0.07), (0.92, 0.66, 0.48, 1), bevel=0, eltern=f.wurzel))
    f.teile.extend(t)
    return f


def postbote(**kw):
    f = F.figur(name="postbote", **{**POSTBOTE, **kw})
    kappe(f, (0.24, 0.42, 0.78, 1))
    return f


def handtasche(f):
    c = (0.62, 0.22, 0.34, 1)
    t = [F.klotz("tasche", (0, -0.05, -1.08), (0.10, 0.30, 0.21), c, bevel=0.06, eltern=f.ellenbogen[0])]
    t.append(F.klotz("schnalle", (-0.11, -0.05, -1.02), (0.02, 0.07, 0.05), (0.95, 0.76, 0.26, 1), bevel=0.01, eltern=f.ellenbogen[0]))
    f.teile.extend(t)
    return f


def baby(pos=(0, 0, 0), name="chair", **kw):
    """Das Baby aus Folge 5, spricht mit der Stimme "chair". Riesenkopf, eine
    Locke, Schnuller gibt es keinen, es hat etwas zu sagen."""
    f = F.figur(name=name, pos=pos, **{**dict(haut="hell", haar_stil="glatze", hemd=(0.62, 0.86, 0.98, 1),
                                              hose=(0.98, 0.98, 0.96, 1), gross=0.46, ausdruck="platt"), **kw})
    t = [F.klotz("locke", (0.05 + 0.05 * i, -0.1, 0.70 + i * 0.13), (0.07, 0.07, 0.09), (0.50, 0.30, 0.16, 1), bevel=0.03,
                 eltern=f.kopf, rot=(0, 0.3 * i, 0)) for i in range(3)]
    t.append(F.klotz("laetzchen", (0, -0.35, 2.35), (0.34, 0.03, 0.26), (1, 1, 1, 1), bevel=0.08, eltern=f.wurzel))
    f.teile.extend(t)
    f.kopf.scale = (1.32, 1.32, 1.32)
    f.kopf.location.z += 0.20
    f.grundstellung()
    return f
