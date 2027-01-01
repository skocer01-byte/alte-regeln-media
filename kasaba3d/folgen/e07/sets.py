"""Szenen von Folge 7: Flur, lebende Moebel, Wiese, Strasse."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen, draussen
from draussen import stadttag
from zimmer import flur, moebel, feld, strasse7


def _haut_ab(aktion):
    """haut_ab  das Zimmer rennt mit Koffer auf uns zu, es will nach Spanien
       staunt   es tippelt vorbei, die Nachbarn glotzen"""
    from regie import P, ruhe, beide, blick, F, B, S
    import draussen as D, zimmer as Z
    D.tag(seed=17)
    D.hausreihe(seed=6)
    renn = aktion == "haut_ab"
    z = Z.Wanderzimmer((0, 5.2, 0), drehung=0.25 if renn else 0.5)
    ko = F.leer("reisekoffer")
    F.klotz("reisekoffer", (0, 0, 0), (0.62, 0.22, 0.42), (0.92, 0.30, 0.34, 1), bevel=0.08, eltern=ko)
    F.klotz("reisegriff", (0, 0, 0.50), (0.20, 0.06, 0.07), (1.0, 0.80, 0.24, 1), bevel=0.03, eltern=ko)
    for sx in (-1, 1):
        F.klotz("reisegurt", (sx * 0.32, 0, 0), (0.06, 0.24, 0.44), (1.0, 0.80, 0.24, 1), bevel=0.03, eltern=ko)
    zu = [] if renn else [P("nachbarin2", 2.5, 8.8, 0.3, "schreck"), P("nachbar", -2.4, 8.8, 0.1, "schreck")]

    def posieren(t):
        if renn:
            x, y, takt = -1.5 + 0.8 * t, 6.0 - 2.4 * t, 2.2
        else:
            x, y, takt = -3.0 + 1.5 * t, 4.0, 1.4
        z.wurzel.location.x, z.wurzel.location.y = x, y
        z.gehen(t, takt, 1.0, schleichen=0.0 if renn else 1.0)
        for o in z.pup:
            o.location.x = (0.52 if o is z.pup[1] else -0.52) + 0.13 * B.welle(t, 0.7)
        z.mund.scale = (0.9, 1, 1.4 + 0.6 * abs(B.welle(t, 2)))
        ko.location = (x + (2.1 if renn else 1.9), y - 1.9, 0.75 + 0.35 * abs(B.welle(t, takt)))
        ko.rotation_euler = (0, 0.35 * B.welle(t, takt), 0.2)
        ruhe(zu, t)
        for f in zu:
            blick(f, x, y, 0.9)
            B.glotzen(f, 1)
            beide(f, (0.45, -0.6, 0.2), (-0.5, -0.3, 0.8))
    return S.Szene((0.0, -8.4, 3.9), 34, (1.490, 0, 0), posieren, 4.5)


def strasse(aktion="huepft", **kw):
    if aktion in ("haut_ab", "staunt"):
        return _haut_ab(aktion)
    return strasse7(aktion) if aktion in ("huepft", "schleicht", "gustuer") else draussen.strasse(aktion, **kw)


from gusgegen import gusgegen
from gusstrand import strand

SETS = dict(szenen.SETS, strasse=strasse, stadttag=stadttag, flur=flur, moebel=moebel, feld=feld, gusgegen=gusgegen, strand=strand)
