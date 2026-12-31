"""Kevin, der Schatten der Schwester. Ab Folge 1 arbeitsloser Mitbewohner.

Er kommt in weiteren Folgen wieder. Sein Aussehen ist deshalb festgeschrieben
wie das von Gus: Umriss der Schwester, etwas groesser als sie, tiefes
Violett, runde weisse Glotzaugen, viel zu breites Zahnpastagrinsen. Er ist
freundlich, ausgeschlafen und merkt nicht, dass er stoert.
"""
import figur as F

TINTE = (0.085, 0.035, 0.20, 1)
AUSSEHEN = dict(haar_stil="lang", haar_farbe="braun", ausdruck="irre", gross=1.0)


def bauen(pos=(0, 0, 0), drehung=0.0, name="kevin"):
    return eintinten(F.figur(name=name, pos=pos, drehung=drehung, **AUSSEHEN), TINTE)


def eintinten(f, farbe, brauen=False):
    """Macht aus einer Figur einen Schatten. Augen, Pupillen und Zaehne
    bleiben. f.gesicht sind die Teile, die man ein- und ausblenden kann,
    f.stoff ist das Material des Koerpers."""
    f.stoff = F.mat("schatten", farbe, 0.8).copy()
    f.gesicht = []
    for o in f.teile:
        if o.type != 'MESH':
            continue
        art = o.name.split(".")[0]
        if art == "braue" and not brauen:
            o.hide_render = True
            o["aus"] = True
        elif art in ("auge_w", "pupille", "mund", "zahn", "zunge", "braue"):
            f.gesicht.append(o)
            if art in ("auge_w", "zahn", "braue"):
                o.data.materials[0] = F.mat("schattenauge", (1, 1, 1, 1), glut=0.9)
        else:
            o.data.materials[0] = f.stoff
            o.color = farbe
    return f


def farbe(f, c):
    f.stoff.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = c
    f.stoff.diffuse_color = c


def gesicht_auf(f, w):
    """0 ist kein Gesicht, 1 ist offen, dazwischen klappt es auf."""
    for o in f.gesicht:
        o.hide_render = w <= 0.01
        o.scale.z *= max(0.02, w)
