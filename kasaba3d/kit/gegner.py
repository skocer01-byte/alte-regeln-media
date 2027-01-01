"""Gus' Gegner in der Keilerei ab Folge 8. Gegenstaende bekommen Gesicht,
Arme und Beine (siehe zimmer.moebelfigur)."""
import math
import figur as F, raum as R, leute, bausteine as X, formen
import szenen as S

ROT = (0.88, 0.18, 0.20, 1)


def _vor(k, dy):
    for o in k.children:
        if o.name.split(".")[0] in ("auge_w", "pupille", "braue", "mund"):
            o.location.y += dy


def _tuer(w, k):
    c, h = X.TUERFARBEN[1], (0.36, 0.68, 1.0, 1)
    t = [F.klotz("blatt", (0, 0.30, 2.45), (0.95, 0.10, 1.95), c, bevel=0.04, eltern=w),
         F.klotz("feld", (0, 0.18, 1.55), (0.62, 0.03, 0.55), h, bevel=0.04, eltern=w),
         F.kugel("knauf", (0.74, 0.10, 2.2), 0.11, (0.95, 0.74, 0.22, 1), 3, w)]
    _vor(k, 0.87)
    return t


def _tafel(w, k):
    t = [F.klotz("tafelkasten", (0, 0.20, 0.10), (1.55, 0.16, 0.72), (0.13, 0.17, 0.24, 1), bevel=0.06, eltern=k),
         F.klotz("pfosten", (0, 0.20, 2.0), (0.34, 0.14, 0.75), (0.50, 0.52, 0.58, 1), bevel=0.05, eltern=w)]
    for sx in (-1, 1):
        t.append(formen.text("0", (sx * 1.14, 0.02, 0.05), 0.95, (1.0, 0.72, 0.16, 1), k))
    _vor(k, 0.76)
    return t


def _zelle(w, k):
    t = [F.klotz("zelle", (0, 0.25, 2.20), (0.86, 0.52, 0.95), ROT, bevel=0.06, eltern=w),
         F.klotz("zellenkopf", (0, 0.25, 0.10), (0.90, 0.55, 0.75), ROT, bevel=0.06, eltern=k),
         F.klotz("zellendach", (0, 0.25, 0.95), (0.98, 0.62, 0.14), ROT, bevel=0.06, eltern=k),
         F.klotz("zellenglas", (0, -0.28, 2.15), (0.62, 0.02, 0.70), (0.70, 0.90, 0.98, 1), bevel=0.02, eltern=w),
         F.klotz("apparat", (0, -0.31, 2.20), (0.24, 0.05, 0.34), (0.10, 0.10, 0.14, 1), bevel=0.03, eltern=w)]
    t.append(formen.text("PHONE", (0, -0.39, 0.95), 0.26, (1, 1, 1, 1), k))
    _vor(k, 0.40)
    return t


def _wal(w, k):
    c, hell = (0.20, 0.44, 0.78, 1), (0.84, 0.92, 0.98, 1)
    t = [F.klotz("walkoerper", (0, 0.75, 2.45), (1.25, 1.25, 1.35), c, bevel=0.40, seg=4, eltern=w),
         F.klotz("walbauch", (0, 0.68, 1.55), (1.12, 1.22, 0.52), hell, bevel=0.30, seg=4, eltern=w),
         F.klotz("fluke", (0, 2.2, 3.0), (0.95, 0.35, 0.13), c, bevel=0.08, eltern=w, rot=(0.5, 0, 0))]
    _vor(k, 0.18)
    return t


def _bootkoerper(w, k):
    import internet
    b = internet._boot(w, (0, 0.55, 1.30), 1.25)
    b.rotation_euler.z = math.pi / 2
    _vor(k, 0.15)
    return [o for o in b.children_recursive if o.type == 'MESH'] + [F.klotz("segel", (0, 0.05, 0.05), (0.80, 0.05, 0.66), (1, 1, 1, 1), bevel=0.06, eltern=k)]


BAU = dict(boot=(_bootkoerper, (0.90, 0.24, 0.22, 1)), tuer=(_tuer, X.TUERFARBEN[1]), tafel=(_tafel, (0.50, 0.52, 0.58, 1)), telefonzelle=(_zelle, ROT), wal=(_wal, (0.20, 0.44, 0.78, 1)))
BUSFAHRER = dict(haut="dunkel", haar_farbe="schwarz", hemd=(0.30, 0.44, 0.74, 1), hose=(0.20, 0.24, 0.36, 1))
CHORLEITER = dict(haut="warm", haar_stil="stacheln", haar_farbe="grau", hemd=(0.10, 0.10, 0.14, 1), hose=(0.10, 0.10, 0.14, 1))


def busfahrer(**k):
    f = F.figur(name="busfahrer", **{**BUSFAHRER, **k})
    leute.kappe(f, (0.16, 0.22, 0.40, 1))
    return f


def chorleiter(**k):
    f = F.figur(name="chorleiter", **{**CHORLEITER, **k})
    f.teile.extend([F.klotz("hemdbrust", (0, -0.325, 2.35), (0.17, 0.02, 0.32), (1, 1, 1, 1), bevel=0.01, eltern=f.wurzel),
                    F.klotz("fliege", (0, -0.36, 2.60), (0.15, 0.03, 0.07), ROT, bevel=0.02, eltern=f.wurzel),
                    F.klotz("taktstock", (0, -0.30, -0.95), (0.015, 0.42, 0.015), (1, 1, 1, 1), bevel=0, eltern=f.ellenbogen[1])])
    return f


def bauen(art, **k):
    import zimmer
    k = {"ausdruck": "wut", **k}
    if art == "boot":                       # winzig, gewinnt trotzdem
        k["gross"] = 0.52
    if art in BAU:
        return zimmer.moebelfigur(art, BAU[art][0], BAU[art][1], **k)
    if art == "chorleiter":
        return chorleiter(**k)
    if art == "busfahrer":
        return busfahrer(**k)
    return F.figur(name="haendler", **{**leute.HAENDLER, **k})


def ding(art):
    """Worum es geht, steht zwischen den beiden."""
    if art == "tuer":
        h = F.leer("schildhalter")
        F.klotz("schildpfahl", (0, 0.05, 0.6), (0.05, 0.04, 0.6), R.HOLZ, bevel=0.01, eltern=h)
        X.zuverkaufen((0, 0, 1.1), eltern=h)
        return h
    if art == "boot":
        h = F.leer("sterneschild")
        F.klotz("pfahl", (0, 0.05, 0.6), (0.05, 0.04, 0.6), R.HOLZ, bevel=0.01, eltern=h)
        F.klotz("brett", (0, 0, 1.35), (0.72, 0.05, 0.30), (1, 1, 1, 1), bevel=0.03, eltern=h)
        formen.text("1 STAR", (0, -0.07, 1.35), 0.32, (0.96, 0.62, 0.10, 1), h)
        return h
    if art == "buerostuhl":
        return X.buerostuhl()
    if art == "tafel":
        h = F.leer("ball")
        F.kugel("ball", (0, 0, 0.42), 0.42, (1, 1, 1, 1), 2, h)
        for i in range(5):
            F.kugel("ballfleck", (0.38 * math.cos(i * 1.257), -0.20, 0.42 + 0.36 * math.sin(i * 1.257)), 0.11, (0.08, 0.08, 0.1, 1), 1, h)
        return h
    if art == "chorleiter":
        h = F.leer("notenstaender")
        F.klotz("staender", (0, 0, 0.7), (0.04, 0.04, 0.7), (0.3, 0.3, 0.36, 1), bevel=0.01, eltern=h)
        F.klotz("noten", (0, -0.05, 1.55), (0.42, 0.03, 0.30), (0.98, 0.98, 0.96, 1), bevel=0.01, eltern=h, rot=(-0.3, 0, 0))
        return h
    if art == "telefonzelle":
        return X.handy((0, 0, 0.95), s=1.1)[0]
    if art == "busfahrer":
        return S._schild((0.98, 0.76, 0.16, 1), S._buszeichen)
    h = F.leer("schirm")
    F.klotz("schirmstock", (0, 0, 0.75), (0.035, 0.035, 0.75), R.HOLZ, bevel=0.01, eltern=h)
    for i in range(3):
        F.klotz("schirm", (0, 0, 1.45 + i * 0.13), (0.72 - 0.22 * i, 0.72 - 0.22 * i, 0.07), (0.96, 0.42, 0.52, 1), bevel=0.04, eltern=h)
    return h

