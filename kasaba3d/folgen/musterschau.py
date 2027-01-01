"""Alle Bausteine aus kit/bausteine.py zum Anschauen, keine echte Folge."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
import szenen as S, draussen as D, bausteine as X, leute, party, zimmer, bewegung as B, figur as F


def schau(was="figuren"):
    fs, setz = [], []
    if was in ("lava", "lavastrasse"):
        if was == "lava":
            zimmer._stube()
        else:
            D.tag(); D.hausreihe()
        setz.append(X.gluehboden(hinten=8.6))
        X.sofa((-1.3, 4.6, 0)); X.buerostuhl((1.7, 3.4, 0)); X.hausschuh((0.4, 2.0, 0.05))
        f = F.figur(name="mom", pos=(-1.3, 4.5, 0.95), ausdruck="schreck", **leute.MAMA); o = X.opa_klein(pos=(1.7, 3.4, 1.15)); fs = [f, o]
    else:
        D.tag(); D.hausreihe()
    if was == "figuren":
        fs = [X.vertreter(pos=(-2.1, 3.6, 0)), X.linda(pos=(0, 3.6, 0)), X.tuesday(pos=(2.1, 3.6, 0)), X.opa_klein(pos=(-1.1, 1.4, 0)),
              X.schnauzer(F.figur(name="tante", pos=(1.1, 1.4, 0), **leute.TANTE))]
    if was == "haare":
        for i, (x, c) in enumerate(((-2.0, (0.9, 0.5, 0.2, 1)), (0, (0.3, 0.2, 0.14, 1)), (2.0, (0.95, 0.8, 0.4, 1)))):
            f = F.figur(name="f%d" % i, pos=(x, 3.0, 0), **(leute.PAPA, leute.TANTE, leute.MAMA)[i]); X.frisur(f, c, i); fs.append(f)
        X.foehn(fs[2].ellenbogen[1])
    if was == "tiere":
        h = X.Hund((-1.7, 2.2, 0), 0.5); X.gans_im_amt((0.2, 3.0, 0), 0.3); X.brokkoli((1.9, 2.6, 0), s=1.2); setz.append(lambda t: h.leben(t, 1))
        X.zuverkaufen((-1.7, 9.0, 2.6), s=1.4); X.maishalm((2.9, 4, 0)); X.maishalm((-3.0, 4, 0))
    if was == "tueren":
        ts = X.tuerwald([((i % 7 - 3) * 2.5, 4 + (i // 7) * 2.2) for i in range(28)], 0.9); setz.append(lambda t: [setattr(o.rotation_euler, "y", 0.03 * B.welle(t, 3, i)) for i, o in enumerate(ts)])
        _, a = X.freie_tuer((0, 1.6, 0)); setz.append(lambda t: setattr(a.rotation_euler, "z", -1.5))
    if was == "regen":
        r, s = X.regen((-1.6, 3.2)); r2, s2 = X.regen((1.6, 3.2), farbe=(0.90, 0.20, 0.12, 1), seed=2); setz += [s, s2]
        fs = [X.schnauzer(F.figur(name="tante", pos=(-1.6, 3.2, 0), ausdruck="platt", **leute.TANTE)), F.figur(name="oma", pos=(1.6, 3.2, 0), **leute.OMA)]
    if was == "wal":
        w = X.Wal((0, 5.0, 0), -0.5); setz += [w.leben, w.spritzen]
    if was == "tafel":
        X.anzeigetafel((1.1, 4.4, 0), s=0.8); X.telefonzelle((-2.1, 1.6, 0), 0.3, 0.7)
    if was == "kleinkram":
        F.klotz("tisch", (0, 2.5, 0.7), (3, 1, 0.7), (0.8, 0.6, 0.4, 1))
        t, _ = party.torte((-1.6, 2.3, 1.42), s=1.2); setz.append(X.kerzen(t)); _, s = X.handy((0, 2.2, 2.3)); setz.append(s); X.tellerturm((1.6, 2.4, 1.42))

    def posieren(t):
        for i, f in enumerate(fs):
            f.zuruecksetzen(); B.leben(f, t, i)
        for s in setz:
            s(t)
    return S.Szene(*D.KAMERA, posieren)


SETS = {"schau": schau}
