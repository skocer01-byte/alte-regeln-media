"""Folge 12: du rufst dich selbst an."""
import random
from regie import *
import formen, party, kueche as KU

HAUT = (0.94, 0.80, 0.68, 1)


def _daumen(f, i=1):
    d = F.klotz("daumen", (0, -0.24, -0.66), (0.055, 0.14, 0.06), F.HAUT[WER["papa"]["haut"]], bevel=0.02, eltern=f.ellenbogen[i])
    f.teile.append(d)
    return d


def _handy_in(f, i=1, s=0.55):
    h, setzen = X.handy((0, -0.16, -0.72), f.ellenbogen[i], "ME", s)
    return h, setzen


def _kueche(leute_=True):
    KU.raum()
    if not leute_:
        return {}
    d = KU.tafelrunde(extra=None, erzaehler=False)
    for o in d["extra"].children_recursive:
        o.hide_render = o.hide_viewport = True
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("thronsitz", "thronfuss", "thronlehne", "thronpolster", "krone", "kronenstein"):
            bpy.data.objects.remove(o)
    return d


def _garnele(eltern, loc=(0, 0, 0.1), s=1.0):
    h = F.leer("garnele", loc, eltern)
    h.scale = (s,) * 3
    for i in range(7):
        a = 0.5 + i * 0.52
        r = 0.20
        F.kugel("garnele", (r * math.cos(a), 0, r * math.sin(a) + 0.14), 0.10 - 0.008 * i, ((1.0, 0.56, 0.42, 1), (1.0, 0.72, 0.58, 1))[i % 2], 2, h)
    F.klotz("garnelenschwanz", (-0.19, 0, 0.0), (0.10, 0.05, 0.03), (0.96, 0.40, 0.30, 1), bevel=0.01, eltern=h, rot=(0, 0.6, 0))
    for sx in (-1, 1):
        F.kugel("garnelenauge", (0.24, sx * 0.07 - 0.02, 0.30), 0.035, (0.05, 0.05, 0.07, 1), 1, h)
    return h


def kueche12(aktion="klingeln"):
    """klingeln  alle Handys klingeln, alle schauen an die Decke, Gus bruellt
              draussen in der Telefonzelle
    bellt     die Schwester bellt ins Telefon, der Hund schaut beleidigt
    kevin     Kevin zuckt bei "zuckt" zusammen und nickt langsam
    finger    Papas Finger zittert ueber dem klingelnden Handy
    anruf     Papa am Telefon (dad)
    garnele   Teller mit Garnele, bei "weg" schiebt Papa ihn weg
    turm      Papa vor einem Turm aus schmutzigen Tellern
    begreift  Papa begreift es ab "begreift", sehr langsam
    tippt     Papa tippt mit einem Finger, bei "senden" fertig
    daumen    Papa, Daumen hoch (dad)
    dunkel    Kueche im Dunkeln, bei "leuchtet" geht das Handy an"""
    flach = (-PI / 2, 0, 0)
    if aktion == "klingeln":
        d = _kueche()
        hs = [X.handy((x, 2.55, KU.OBEN + 0.10), s=0.62) for x in (-1.95, -0.5, 1.1, 2.6)]
        for h, _ in hs:
            h.rotation_euler = flach
        z, ho = X.telefonzelle((0.35, 12.3, 1.9), 0.0, 1.0)
        g = G.bauen(pos=(0.35, 12.2, 2.05), tun="lurking", drehung=0.15)
        R.lichtquelle((0.35, 10.6, 5.5), 90, (1.0, 0.9, 0.7))

        def posieren(t):
            KU._sitzen(d, t)
            for i, n in enumerate(("papa", "schwester", "mom")):
                w = B.weich(t, 0.35 + 0.1 * i, 0.55 + 0.1 * i)
                d[n].kopf.rotation_euler.x -= 0.42 * w
                B.kopf_drehen(d[n], 0.15 * B.welle(t, 0.3, i) * w)
                for o in d[n].augen:
                    o.location.z += 0.04 * w
            for h, s in hs:
                s(t, 1)
            g.zuruecksetzen()
            B.leben(g, t)
            B.bruellen(g, t, 1)
            B.arm(g, 0, (0.5, -0.5, -0.3), (-0.5, -0.3, 1.0))
            B.faust(g, t, 1, 1)
            ho.location = (-0.50, -0.45, 3.0)
        return Szene(*kam(0.1, -4.8, 4.2, 1.44, 35), posieren, 3.0)
    if aktion == "bellt":
        _kueche(False)
        s = P("schwester", 0.9, 4.6, -0.25, "wut")
        F.klotz("hocker", (0.9, 4.75, 0.5), (0.5, 0.45, 0.5), R.HOLZ, bevel=0.05)
        _, kl = _handy_in(s, 0, 0.55)
        h = X.Hund((-1.35, 2.05, KU.OBEN - 0.02 - 1.83), 0.35, 1.2)

        def posieren(t):
            kl(t, 0)
            ruhe([s], t)
            B.sitzen(s, 1.05)
            a = (t % 0.55) / 0.55
            wuff = B.weich(a, 0.0, 0.12) * (1 - B.weich(a, 0.35, 0.6))
            B.arm(s, 0, (0.15, -0.75, 0.1), (0.3, -0.45, 0.8))
            s.kopf.rotation_euler.x += 0.18 - 0.35 * wuff
            s.kopf.location.y -= 0.15 * wuff
            B.bruellen(s, 0, wuff)
            h.leben(t)
            h.kopf.rotation_euler.z = 0.75 * B.weich(t, 0.3, 0.6) - 1.0 * B.weich(t, 1.3, 1.6)
        return Szene(*kam(0, -4.4, 3.7, 1.48, 35), posieren, 2.5)
    if aktion == "kevin":
        _kueche(False)
        k = K.bauen((0.1, 4.8, 0))
        F.klotz("hocker", (0.1, 4.9, 0.45), (0.5, 0.45, 0.45), R.HOLZ, bevel=0.05)
        Z = 0.7

        def posieren(t):
            k.zuruecksetzen()
            B.sitzen(k, 0.95)
            B.leben(k, t, 0.2)
            r = t - Z
            zu = B.weich(r, 0, 0.05) * (1 - B.weich(r, 0.25, 0.4))
            k.wurzel.location.z += 0.30 * zu
            beide(k, (0.5, -0.5, 0.2), (-0.1, -0.5, 1.0), zu)
            B.glotzen(k, 0.45 * zu)
            for i in (0, 1):
                B.arm(k, i, (0.15, -0.65, -0.75), (-0.15, -1.0, 0.05), 1 - zu)
            if r > 0.7:                               # nickt langsam
                k.kopf.rotation_euler.x += 0.16 * (1 - math.cos((r - 0.7) * 4.2))
        return Szene(*kam(0.1, -3.0, 4.0, 1.46, 35), posieren, 3.2, dict(zuckt=Z))
    if aktion == "dunkel":
        _kueche(False)
        w = bpy.context.scene.world.node_tree.nodes["Background"].inputs
        w[0].default_value, w[1].default_value = (0.16, 0.20, 0.46, 1), 0.55
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.data.energy *= 0.02
        for o in bpy.data.objects:
            if o.name.startswith(("birne", "gluehbirne")):
                o.hide_render = o.hide_viewport = True
        h, kl = X.handy((0, 2.75, KU.OBEN + 0.75), s=1.0, anzeige="SUNDAY")
        h.rotation_euler = (-0.22, 0, 0)
        la = R.lichtquelle((0, 1.5, 3.2), 0, (0.5, 0.75, 1.0))
        L_ = 0.7

        def posieren(t):
            an = B.weich(t, L_, L_ + 0.08)
            kl(t, 1.0 if t >= L_ else 0.0)
            la.data.energy = 60 * an
        return Szene(*kam(0, -2.4, 3.6, 1.40, 36), posieren, 2.5, dict(leuchtet=L_))
    _kueche(False)
    p = P("papa", 0.0, 4.75, 0, {"finger": "schreck", "daumen": "froh", "anruf": "froh"}.get(aktion, "neutral"))
    M = {}
    if aktion in ("finger", "tippt"):
        h, kl = X.handy((0.0, 2.75, KU.OBEN + 0.11), s=1.1, anzeige="ME" if aktion == "finger" else "DADS")
        h.rotation_euler = flach
        fi = F.leer("zeigefinger")
        F.klotz("zeigehand", (0, 0.30, 0.42), (0.21, 0.20, 0.15), HAUT, bevel=0.07, eltern=fi, rot=(0.5, 0, 0))
        F.klotz("zeigefinger", (0, 0.05, 0.17), (0.065, 0.065, 0.24), HAUT, bevel=0.03, eltern=fi, rot=(0.35, 0, 0))
        F.klotz("zeigeaermel", (0.05, 0.98, 0.52), (0.19, 0.58, 0.19), leute.PAPA["hemd"], bevel=0.06, eltern=fi, rot=(0.1, 0, 0.06))
        M = dict(senden=1.8) if aktion == "tippt" else {}
    if aktion == "anruf":
        h, kl = _handy_in(p, 0, 0.55)
    if aktion == "daumen":
        _daumen(p)
    if aktion == "garnele":
        te_ = F.leer("teller")
        for o in R.teller(0, 0, 0, eltern=te_):
            o.scale = (1.4, 1.4, 0.14)
        _garnele(te_, (0, 0, 0.12), 1.5)
        M = dict(weg=0.9)
    if aktion == "turm":
        X.tellerturm((-1.15, 2.9, KU.OBEN), 26, 1)
        X.tellerturm((1.35, 3.0, KU.OBEN), 19, 2)
        X.tellerturm((2.35, 2.8, KU.OBEN), 11, 3)
        X.tellerturm((-2.2, 2.9, KU.OBEN), 14, 4)
    if aktion == "begreift":
        M = dict(begreift=0.5)
    F.klotz("hocker", (0, 4.85, 0.42), (0.5, 0.45, 0.42), R.HOLZ, bevel=0.05)

    def posieren(t):
        ruhe([p], t)
        B.sitzen(p, 0.90)
        if aktion == "finger":
            kl(t, 1)
            z = 0.035 * B.welle(t, 11)
            fi.location = (0.18 + z, 2.45, KU.OBEN + 0.42 + 0.10 * B.welle(t, 0.7) + 0.5 * z)
            B.kopf_drehen(p, 0, -0.22)
            B.glotzen(p, 0.7)
            p.kopf.location.x += 0.6 * z
        elif aktion == "tippt":
            kl(t, 1 if t < M["senden"] else 1)
            a = (t * 2.6) % 1
            i = int(t * 2.6)
            druck = B.weich(a, 0.1, 0.3) * (1 - B.weich(a, 0.4, 0.7))
            zx, zy = ((-0.2, 0.1), (0.15, 0.3), (-0.05, -0.1), (0.2, 0.0), (-0.2, 0.35))[i % 5]
            if t > M["senden"] - 0.2:
                zx, zy, druck = 0.2, -0.45, an_aus(t, M["senden"] - 0.1, M["senden"] + 0.1, 0.1)
            fi.location = (zx, 2.65 + zy, KU.OBEN + 0.55 - 0.32 * druck)
            B.kopf_drehen(p, 0, -0.25)
            for g in p.augen:
                g.scale.z *= 0.6
        elif aktion == "anruf":
            kl(t, 0)
            B.arm(p, 0, (0.5, -0.55, -0.2), (0.25, -0.1, 1.0))
            B.arm(p, 1, (0.5, -0.7, -0.5), (0.2 * B.welle(t, 1.3), -0.9, 0.4))
            p.kopf.rotation_euler.y -= 0.10
        elif aktion == "garnele":
            r = t - M["weg"]
            w = B.weich(r, 0.0, 0.5)
            te_.location = (1.5 * w, 2.75, KU.OBEN)
            te_.rotation_euler.z = 1.5 * w
            B.arm(p, 1, (-0.1 + 0.5 * w, -1.0, -0.35), w=B.weich(r, -0.25, -0.05) * (1 - B.weich(r, 0.7, 0.9)))
            B.kopf_drehen(p, 0.5 * w - 0.9 * B.weich(r, 0.6, 0.8), -0.15 * (1 - w))
            B.glotzen(p, 1 - w)
        elif aktion == "turm":
            p.kopf.rotation_euler.x -= 0.25 * B.weich(t, 0.3, 0.9)
            B.kopf_drehen(p, 0.6 * B.welle(t, 0.35))
            beide(p, (0.9, -0.1, -0.6), (0.2, -0.3, -1.0))
            B.glotzen(p, 0.6)
        elif aktion == "begreift":
            a = B.weich(t, M["begreift"], 2.2)
            B.kopf_drehen(p, 0.45 * (1 - a), 0)
            for g in p.augen:
                g.scale.z *= 0.35 + 0.65 * a
            B.glotzen(p, B.weich(t, 1.5, 2.2))
            B.arm(p, 1, (0.3, -0.6, -0.1), (-0.35, -0.55, 0.85), 1 - B.weich(t, 2.1, 2.25))
            B.arm(p, 1, (0.3, -0.5, 0.7), (0.05, -0.2, 1.0), B.weich(t, 2.2, 2.3))
            B.bruellen(p, 0, 0.35 * B.weich(t, 1.4, 2.2))
        elif aktion == "daumen":
            w = B.weich(t, 0.2, 0.35)
            B.arm(p, 1, (0.5, -0.75, -0.25), (0.1, -0.45, 1.0), w)
            p.kopf.rotation_euler.y += 0.08 * w
    k = kam(0, -2.6, 4.1, 1.42, 35)
    if aktion in ("finger", "tippt"):
        k = kam(0, -2.2, 4.5, 1.30, 36)
    return Szene(*k, posieren, 3.0, M or None)


# ------------------------------------------------------------ Geteiltes Bild
ZF = ((0.99, 0.80, 0.42, 1), (0.56, 0.80, 0.60, 1), (0.62, 0.80, 0.98, 1), (0.98, 0.66, 0.62, 1), (0.80, 0.68, 0.96, 1), (0.50, 0.82, 0.80, 1))


def _zelle(x, z, hw, hh, farbe, text=None):
    F.klotz("zelle", (x * 1.13, 5.6, 4 + (z - 4) * 1.13), (hw * 1.13, 0.05, hh * 1.13), farbe, bevel=0)
    for dx, dz, sb, sh in ((0, hh, hw, 0.05), (0, -hh, hw, 0.05), (hw, 0, 0.05, hh), (-hw, 0, 0.05, hh)):
        F.klotz("zellenrand", (x + dx, 4.15, z + dz), (sb + 0.05, 0.05, sh), (1, 1, 1, 1), bevel=0)
    if text:
        b = 0.10 * len(text) * hw ** 0.5 + 0.12
        F.klotz("namensschild", (x, 4.0, z - hh + 0.22 * hh ** 0.5 + 0.06), (min(b, hw * 0.9), 0.02, 0.17 * hh ** 0.5), (0.12, 0.14, 0.20, 1), bevel=0.04)
        formen.text(text, (x, 3.95, z - hh + 0.22 * hh ** 0.5 + 0.06), 0.24 * hh ** 0.5, (1, 1, 1, 1))


def _papa(name, x, z, hw, hh, **kw):
    s = min(2 * hh * 0.80 / 2.8, 2 * hw / 2.5)
    f = F.figur(name=name, **{**leute.PAPA, "ausdruck": "froh", **kw})
    f.wurzel.location = (x * 1.077, 5.0, 4 + (z - hh - 4) * 1.077 - 1.25 * s)
    f.wurzel.scale = (s, s * 0.7, s)
    f.grundstellung()
    ohne_beine([f])
    return f


def _schal(f):
    c = (0.90, 0.22, 0.26, 1)
    f.teile.extend([F.klotz("schal", (0, 0, 2.66), (0.56, 0.46, 0.15), c, bevel=0.07, eltern=f.wurzel),
                    F.klotz("schalende", (0.22, -0.42, 2.25), (0.13, 0.05, 0.38), c, bevel=0.03, eltern=f.wurzel),
                    F.klotz("muetze", (0, 0, 0.78), (0.84, 0.74, 0.20), c, bevel=0.10, eltern=f.kopf),
                    F.kugel("bommel", (0, 0, 1.12), 0.22, (1, 1, 1, 1), 2, f.kopf)])


def papas(aktion="zwei"):
    """Geteiltes Bild. Der untere ist immer der von morgen.
    zwei    zwei Papas strahlen sich an, unten spricht (dad)
    vier    vier Papas mit Wochentagen, alle reden
    neun    neun Papas, einer mit Winterschal (MARCH)
    raster  28 Felder, ab "daumen" alle Daumen hoch, in einem Gus, ab "gus"
            schauen alle zu ihm
    sofa    oben Papa mit Tellern, unten liegt der von morgen auf dem Sofa
    springt bei "springt" huepft der Tellerturm von oben nach unten"""
    S._leer(S.RAUMLICHT)
    D.sonne(1.4)
    F.klotz("hinten", (0, 6.2, 4), (9, 0.1, 9), (0.12, 0.14, 0.20, 1), bevel=0)
    KAM = ((0, -6.95, 4.0), 36, (PI / 2, 0, 0))
    HW, HH = 3.15, 5.65
    if aktion in ("sofa", "springt"):
        T = 0.9
        for i, (z, tx) in enumerate(((4 + HH / 2, "TODAY"), (4 - HH / 2, "TOMORROW"))):
            _zelle(0, z, HW, HH / 2 - 0.02, ZF[i * 2], tx)
        o = _papa("papa", -1.0, 4 + HH / 2, HW, HH / 2, ausdruck="platt")
        so = X.sofa((0.2, 5.35, 4 - HH + 0.75), farbe=(0.92, 0.50, 0.42, 1))
        so.scale = (1.0, 0.45, 1.0)
        u = F.figur(name="papa2", **{**leute.PAPA, "ausdruck": "froh"})
        u.wurzel.rotation_euler = (0, -1.35, 0)
        u.wurzel.location = (2.45, 4.75, 4 - HH + 2.10)
        u.wurzel.scale = (0.95, 0.5, 0.95)
        u.grundstellung()
        ob = X.tellerturm((0, 0, 0), 20, 5)
        tu = F.leer("turm")
        for q in ob:
            q.parent = tu
        F.beweglich([tu])

        def posieren(t):
            r = t - T if aktion == "springt" else -1
            ruhe([o, u], t)
            a = max(0.0, min(1.0, r / 0.45))
            oben, unten = B.Vector((1.35, 4.7, 4.55)), B.Vector((-1.9, 4.5, 4 - HH + 0.85))
            tu.location = oben.lerp(unten, a) + B.Vector((0, 0, 0.7 * math.sin(PI * a) + (0.05 * abs(B.welle(t, 3)) if a == 0 and aktion == "springt" else 0)))
            e = max(0.0, r - 0.45)
            tu.rotation_euler.y = 0.5 * math.sin(PI * a) + 0.10 * math.exp(-e * 4) * math.sin(e * 22)
            tu.scale = (0.95, 0.6, 0.95)
            # unten: Arme hinter dem Kopf, Fuss wippt
            beide(u, (0.6, 0.0, 1.0), (-0.7, 0.3, 0.5), 1 - B.weich(r, 0.35, 0.5))
            u.hueften[1].rotation_euler.y = 0.18 * B.welle(t, 1.2)
            for g in u.augen:
                g.scale.z *= 0.35 + 0.65 * B.weich(r, 0.3, 0.4)
            B.glotzen(u, B.weich(r, 0.3, 0.45))
            if aktion == "springt":
                jubeln(o, t, B.weich(r, 0.4, 0.55) * 0.9)
            else:
                blick(o, 2.0, 4.0, 0.8)
                beide(o, (0.9, -0.1, -0.4), (0.3, -0.4, -0.8))
        return Szene(*KAM, posieren, 2.5, dict(springt=T) if aktion == "springt" else None)
    sp, ze, namen = dict(zwei=(1, 2, ("ME", "ALSO ME")), vier=(2, 2, ("TODAY", "THURSDAY", "FRIDAY", "ME?")),
                         neun=(3, 3, ("TODAY", "THU", "FRI", "SAT", "SUN", "MARCH", "MON", "TUE", "WHO?")), raster=(4, 7, None))[aktion]
    hw, hh = HW / sp, HH / ze
    fs, gus, DAU, GUS = [], None, 0.5, 1.5
    rnd = random.Random(12)
    for i in range(sp * ze):
        x, z = -HW + hw * (2 * (i % sp) + 1), 4 + HH - hh * (2 * (i // sp) + 1)
        _zelle(x, z, hw - 0.01, hh - 0.01, ZF[(i * 5 + i // sp) % 6], namen[i] if namen else None)
        if aktion == "raster" and i == 14:
            gus = G.bauen(tun="lurking")
            s = min(2 * hh * 0.80 / 2.8, 2 * hw / 2.5)
            gus.wurzel.location, gus.wurzel.scale = (x * 1.077, 5.0, 4 + (z - hh - 4) * 1.077 - 1.25 * s), (s, s * 0.7, s)
            gus.wurzel.rotation_euler = (0, 0, 0)
            gus.grundstellung()
            ohne_beine([gus])
            continue
        # in "zwei" spricht der untere, deshalb heisst er papa
        nm = "papa" if (i == 1 if aktion == "zwei" else i == 0) else "papa_%d" % i
        f = _papa(nm, x, z, hw, hh)
        if aktion == "raster":
            _daumen(f)
        if aktion == "neun" and i == 5:
            _schal(f)
        fs.append((f, x, z, rnd.random() * 6))
    gz = (-HW + hw * 5, 4 + HH - hh * 7)

    def posieren(t):
        for i, (f, x, z, ph) in enumerate(fs):
            f.zuruecksetzen()
            B.leben(f, t, ph)
            s = f.wurzel.scale.x
            if aktion == "zwei":
                B.kopf_drehen(f, 0, (-0.16, 0.16)[i])
                B.arm(f, 0, (0.9, -0.3, 0.3), (0.2 + 0.3 * B.welle(t, 1.8, i), -0.3, 1.0), B.weich(t, 0.4, 0.6))
            elif aktion in ("vier", "neun"):
                if i != 0:
                    B.reden(f, t + ph, 0.9)
                    B.arm(f, i % 2, (0.5, -0.6, -0.1 + 0.3 * B.welle(t, 1.1, ph)), (0.1, -0.5, 1.0))
                B.kopf_drehen(f, 0.35 * B.welle(t, 0.45, ph))
                B.glotzen(f, 1.0 if i == 0 else 0)
            else:
                w = B.weich(t, DAU + 0.02 * i, DAU + 0.1 + 0.02 * i)
                B.arm(f, 1, (0.45, -0.75, -0.25), (0.0, -0.45, 1.0), w)
                g = B.weich(t, GUS, GUS + 0.15)
                dx, dz = gz[0] - x, gz[1] - z
                n = max(0.5, math.hypot(dx, dz))
                B.kopf_drehen(f, 0.9 * dx / n * g, 0.35 * dz / n * g)
                f.kopf.rotation_euler.y += 0.06 * B.welle(t, 1.0, ph)
        if gus:
            gus.zuruecksetzen()
            B.leben(gus, t)
            B.bruellen(gus, t, 0.5 + 0.5 * B.welle(t, 1.4))
            B.faust(gus, t, 1, 1)
    return Szene(*KAM, posieren, 3.0, dict(daumen=DAU, gus=GUS) if aktion == "raster" else None)


# ------------------------------------------------------------ Zimmer, Gasse
def zimmer12(aktion="riesig"):
    """riesig  Handy riesig, Anzeige ME, der Erzaehler davor von hinten bruellt
    hand    eine Hand will hin, bei "zuckt" zuckt sie zurueck
    kamera  das Handy klingelt direkt in die Kamera, es kommt naeher"""
    wohnzimmer(sofa=aktion != "riesig", fernseher=False)
    Z = 1.0
    if aktion == "riesig":
        F.klotz("nachttisch", (0.75, 4.6, 0.55), (1.3, 0.7, 0.55), R.HOLZ_HELL, bevel=0.05)
        h, kl = X.handy((0.75, 4.6, 3.05), s=2.2)
        e = P("erzaehler", -1.25, 2.0, PI - 0.15, gross=0.85)

        def posieren(t):
            kl(t, 1)
            ruhe([e], t)
            beide(e, (0.8, -0.1, 0.8), (-0.1, 0, 1.0))
            e.wurzel.rotation_euler.y += 0.05 * B.welle(t, 9)
            e.wurzel.location.z += 0.06 * abs(B.welle(t, 5))
        return Szene(*kam(0, -4.4, 3.5, 1.51, 35), posieren, 2.5)
    if aktion == "hand":
        F.klotz("couchtisch", (0, 2.6, 0.9), (2.2, 1.0, 0.08), R.HOLZ_HELL, bevel=0.04)
        h, kl = X.handy((0.25, 2.6, 1.10), s=1.15)
        h.rotation_euler = (-PI / 2, 0, 0.12)
        a = F.leer("greifarm")
        F.klotz("greifhand", (0, 0, 0), (0.32, 0.24, 0.14), HAUT, bevel=0.07, eltern=a)
        for i in range(4):
            F.klotz("finger", (0.45, -0.17 + i * 0.115, 0), (0.20, 0.048, 0.055), HAUT, bevel=0.02, eltern=a)
        F.klotz("greifaermel", (-1.25, 0, 0.05), (1.0, 0.22, 0.20), leute.ERZAEHLER["hemd"], bevel=0.06, eltern=a)

        def posieren(t):
            kl(t, 1)
            r = t - Z
            hin = B.weich(t, 0.1, Z)
            weg = B.weich(r, 0, 0.10)
            a.location = (-1.6 + 1.05 * hin - 2.1 * weg, 2.5, 1.75 - 0.25 * hin + 0.7 * weg)
            a.rotation_euler = (0, 0.12 * hin - 0.6 * weg, 0.03 * B.welle(t, 10) * hin)
        return Szene(*kam(0, -2.2, 4.4, 1.13, 36), posieren, 2.2, dict(zuckt=Z))
    h, kl = X.handy((0, 3.0, 3.4), s=1.7)

    def posieren(t):
        kl(t, 1)
        h.location = (0, 3.0 - 2.4 * B.weich(t, 0.3, 2.3), 3.4 + 0.05 * B.welle(t, 0.7))
    return Szene(*kam(0, -4.4, 3.4, PI / 2, 36), posieren, 2.5)


def strasse12(aktion="abwinken"):
    """abwinken  alle winken gleichzeitig ab: mach ich morgen
    tante     die Tante winkt froehlich, ab "friert" steht alles still"""
    D.tag(seed=26 if aktion == "abwinken" else 27)
    D.hausreihe(seed=4)
    if aktion == "tante":
        f = P("tante", 0, 2.4, 0, "froh")
        FR = 1.3

        def posieren(t):
            t = min(t, FR)
            ruhe([f], t)
            B.arm(f, 1, (0.7, -0.15, 0.8), (0.45 * B.welle(t, 2.0), -0.1, 1.0))
            B.huepfen(f, t, 1.8, 0.20)
            B.bruellen(f, 0, 0.35)
        return Szene(*kam(0, -4.2, 3.6, 1.50, 35), posieren, 2.5, dict(friert=FR))
    fs = [P("nachbar", -1.7, 2.6, 0.2, "platt"), P("nachbarin", 0.0, 2.2, 0, "platt"), P("nachbar2", 1.7, 2.6, -0.2, "platt"),
          P("haendler", -0.9, 4.6, 0.1, "platt"), P("oma", 1.0, 4.6, -0.1, "platt"), P("nachbarin2", 2.7, 5.2, -0.3, "platt"), P("nachbar3", -2.7, 5.2, 0.3, "platt")]

    def posieren(t):
        ruhe(fs, t)
        for i, f in enumerate(fs):
            w = B.weich(t, 0.3, 0.45)
            s = 0.5 + 0.5 * B.welle(t, 1.5)
            B.arm(f, i % 2, (0.35, -0.75, -0.1), (0.1, -0.9 + 0.5 * s, 0.15 + 0.85 * s), w)
            B.reden(f, t, 0.9 * w, 3.0)
            f.kopf.rotation_euler.y += 0.10 * w
            for g in f.augen:
                g.scale.z *= 1 - 0.3 * w
    return Szene(*kam(0, -5.4, 3.9, 1.47, 35), posieren, 2.5)
