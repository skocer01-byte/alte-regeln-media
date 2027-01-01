"""Folge 8: der Tuervertreter."""
from regie import *
import zimmer, formen, party
from kueche import staub


def _lila(x=0.0):
    """Die neue Tuer aus Folge 7, diesmal mit Angel und Licht dahinter."""
    zimmer._stube()
    F.klotz("tuerrahmen", (x, 8.62, 2.3), (1.30, 0.14, 2.45), (0.20, 0.14, 0.30, 1), bevel=0.05)
    licht = F.klotz("lichtloch", (x, 8.46, 2.2), (1.08, 0.03, 2.2), (1.0, 0.88, 0.42, 1), bevel=0, glut=2.2)
    a = F.leer("tuerangel", (x - 1.05, 8.38, 0))
    F.klotz("tuerblatt", (1.05, 0, 2.2), (1.04, 0.06, 2.16), (0.46, 0.26, 0.66, 1), bevel=0.05, eltern=a)
    for z in (1.15, 3.15):
        F.klotz("tuerfeld", (1.05, -0.08, z), (0.68, 0.03, 0.74), (0.56, 0.34, 0.78, 1), bevel=0.05, eltern=a)
    F.kugel("tuerknauf", (1.82, -0.18, 2.1), 0.12, R.MESSING, 3, a)
    lampe = R.lichtquelle((x, 6.8, 2.6), 0, (1.0, 0.84, 0.45))
    return a, lampe


def neuetuer(aktion="fliegt"):
    """Die lila Tuer im Zimmer.
    fliegt     bei "auf" knallt sie auf, Licht, der Erzaehler (von hinten)
               wirft die Arme hoch
    papa       Papa haelt sie auf und strahlt (spricht als dad)
    vertreter  der Vertreter im Rahmen, hebt den Hut (salesman)
    koffer     bei "klappt" geht der Koffer auf, eine ganze Tuer kommt heraus
    springt    erster Satz: bei "auf" fliegt die Tuer auf, der Vertreter
               springt heraus und zeigt ab "zeigt" auf sie (salesman), der
               Erzaehler steht von hinten davor"""
    a, lampe = _lila(0.0 if aktion in ("fliegt", "springt") else -0.6)
    AUF, KLAPPT = 0.6, 0.6
    if aktion == "springt":
        AUF, ZEIGT = 0.25, 1.35
        e = P("erzaehler", 1.45, 2.6, PI + 0.25)
        v = X.vertreter(pos=(0.0, 9.6, 0))

        def posieren(t):
            r = t - AUF
            auf = B.weich(r, 0, 0.10)
            a.rotation_euler.z = -2.0 * auf + (0.3 * math.exp(-r * 4) * math.sin(r * 24) if r > 0 else 0)
            lampe.data.energy = 520 * auf
            ruhe([e, v], t)
            for o in v.wurzel.children_recursive:
                o.hide_render = o.hide_viewport = r <= 0
            w = max(0.0, min(1.0, (r - 0.05) / 0.45))
            v.wurzel.location.x = 0.15 * w
            v.wurzel.location.y = B.misch(9.6, 5.2, w)
            v.wurzel.location.z += 0.9 * math.sin(PI * w)
            beide(v, (0.9, -0.2, 0.7), (0.3, -0.2, 1.0), an_aus(r, 0.05, 0.75, 0.15))
            z = B.weich(t, ZEIGT, ZEIGT + 0.12)
            B.arm(v, 0, (1.0, -0.15, 0.10 + 0.10 * B.welle(t, 2.4)), w=z)
            B.arm(v, 1, (0.5, -0.6, -0.5), (0.2, -0.8, 0.5), z)
            v.wurzel.rotation_euler.y -= 0.10 * z
            B.huepfen(v, t, 2.4, 0.12, z)
            beide(e, (0.9, -0.3, 0.4), (0.3, -0.3, 1.0), an_aus(r, 0, 0.9, 0.12))
            e.wurzel.location.y -= 0.5 * B.weich(r, 0.0, 0.25)
        return Szene(*kam(0, -3.4, 3.5, 1.50, 35), posieren, 3.0, dict(auf=AUF, zeigt=ZEIGT))
    if aktion == "fliegt":
        e = P("erzaehler", 0.2, 3.4, PI)

        def posieren(t):
            r = t - AUF
            auf = B.weich(r, 0, 0.10)
            a.rotation_euler.z = -2.2 * auf + (0.3 * math.exp(-r * 4) * math.sin(r * 24) if r > 0 else 0)
            lampe.data.energy = 620 * auf
            ruhe([e], t)
            beide(e, (0.9, -0.3, 0.5), (0.3, -0.3, 1.0), auf * (1 - B.weich(r, 1.0, 1.2)))
            e.wurzel.location.y -= 0.7 * B.weich(r, 0.0, 0.25)
            # Zeigt ueber die Schulter auf uns: das ist deine Schuld
            B.arm(e, 1, (0.55, 0.95, 0.15), w=B.weich(r, 1.3, 1.5))
            B.kopf_drehen(e, 0.55 * B.weich(r, 1.3, 1.5))
        return Szene(*kam(0, -3.8, 3.3, 1.51, 36), posieren, 3.5, dict(auf=AUF))
    v = X.vertreter(pos=(-0.6, 7.6, 0)) if aktion != "papa" else None
    p = P("papa", 1.5, 6.4, -0.55, "froh")
    if aktion == "koffer":
        v.wurzel.location = (-0.7, 5.4, 0)
        v.grundstellung()
        for o in v.teile:
            if o.name.split(".")[0] in ("koffer", "koffergriff"):
                o.hide_render = o.hide_viewport = True
        F.klotz("kofferunten", (-2.1, 3.9, 0.25), (0.75, 0.42, 0.22), (0.60, 0.34, 0.20, 1), bevel=0.05)
        F.klotz("kofferinnen", (-2.1, 3.9, 0.475), (0.66, 0.34, 0.01), (0.30, 0.16, 0.10, 1), bevel=0)
        deckel = F.leer("kofferdeckel", (-2.1, 4.32, 0.47))
        F.klotz("kofferdeckel", (0, -0.42, 0.08), (0.75, 0.42, 0.08), (0.66, 0.38, 0.23, 1), bevel=0.05, eltern=deckel)
        tuer, _ = X.freie_tuer((-2.1, 3.9, 0.45), farbe=X.TUERFARBEN[1])
        p.wurzel.location = (1.6, 5.0, 0)
        p.grundstellung()

    def posieren(t):
        a.rotation_euler.z = -2.0
        lampe.data.energy = 420
        ruhe([p], t, 0.6)
        if aktion == "papa":
            B.arm(p, 0, (0.9, -0.2, 0.2), (0.25 + 0.5 * B.welle(t, 2.0), -0.1, 1.0))
            p.wurzel.location.z += 0.08 * abs(B.welle(t, 1.4))
        if v:
            ruhe([v], t, 0.2)
            if aktion == "vertreter":
                B.arm(v, 1, (0.9, -0.3, 0.6), (-0.2, -0.2, 1.0), an_aus(t, 0.3, 1.1))
                v.wurzel.rotation_euler.x += 0.25 * an_aus(t, 0.5, 1.0)
                B.arm(v, 1, (0.5, -0.7, -0.2), (0.3, -0.9, 0.3), B.weich(t, 1.3, 1.5))
                blick(p, -0.6, 7.6)
            else:
                beide(v, (0.8, -0.5, 0.2), (0.5, -0.5, 0.8), B.weich(t, KLAPPT, KLAPPT + 0.2))
                k = B.weich(t, KLAPPT, KLAPPT + 0.15)
                deckel.rotation_euler.x = -1.9 * k
                w = B.weich(t, KLAPPT + 0.15, KLAPPT + 0.55)
                feder = 1 + 0.16 * math.exp(-max(0, t - KLAPPT - 0.55) * 5) * math.sin(max(0, t - KLAPPT - 0.55) * 24)
                tuer.scale = (max(0.01, 0.88 * w ** 0.5), max(0.01, w), max(0.01, 0.95 * w * feder))
                B.glotzen(p, k)
                blick(p, -2.1, 3.9)
    if aktion == "koffer":
        return Szene(*kam(-0.3, -5.8, 3.6, 1.48, 35), posieren, 3.0, dict(klappt=KLAPPT))
    return Szene(*kam(0.1, -2.4, 3.3, 1.51, 36), posieren, 3.0)


def _wald(n=40, mitte_frei=True):
    """Tueren ueberall im Wohnzimmer. Gibt die Tueren zurueck."""
    pl = [(-5.0 + (i % 5) * 2.45, 8.2 - 0.25 * (i % 2), 0.05 * (-1) ** i) for i in range(5)]
    pl += [(-4.3, 6.6, 0.5), (4.4, 6.4, -0.5), (-3.9, 4.6, 0.75), (4.0, 4.4, -0.75), (-3.2, 2.2, 0.9), (3.3, 2.0, -0.9)]
    return X.tuerwald(pl, 0.86)


def stubentuer(aktion="starr"):
    """Wohnzimmer.
    starr      es klopft bei "klopft", alle erstarren mit grossen Augen
    hechten    bei "los" hechtet die ganze Familie hinter das Sofa
    hund       der Hund drueckt bei "klick" auf die Fernbedienung
    zweite     die gekaufte Tuer geht bei "auf" auf, derselbe Mann (salesman)
    tueren     ueberall Tueren, der Hund traegt eine, Gus laeuft draussen bei
               "rums" gegen eine
    kevin      Kevin lehnt an sechs Tueren
    karte      der Vertreter mit der Landkarte falsch herum
    haende     Schere, Stein, Papier: drei Haende nah, bei "zeigt"
    gewinnt    die Schwester jubelt ab "jubel", alle anderen erstarren
    reihe      eine Reihe Tueren, jede wackelt"""
    if aktion in ("starr", "hechten"):
        so, sch = wohnzimmer()
        fs = [P("papa", -1.7, 4.9, 0.1, z=0), P("mom", 1.4, 4.9, -0.1), P("schwester", -0.2, 4.9, 0), P("oma", 2.7, 4.0, -0.3)]
        KLOPFT, LOS = 1.0, 0.5

        def posieren(t):
            ruhe(fs, t if aktion == "hechten" else min(t, KLOPFT))
            for i, f in enumerate(fs):
                if aktion == "starr":
                    if i < 3:
                        B.sitzen(f, 0.97)
                    w = B.weich(t, KLOPFT, KLOPFT + 0.08)
                    B.glotzen(f, w)
                    B.kopf_drehen(f, (0.5 * math.sin(i * 2.0)) * (1 - w))
                    f.wurzel.location.z += 0.18 * math.sin(PI * B.weich(t, KLOPFT, KLOPFT + 0.25))
                else:
                    a = (t - LOS - 0.05 * i) / 0.55
                    if a <= 0:
                        if i < 3:
                            B.sitzen(f, 0.97)
                        B.glotzen(f, 1)
                    else:
                        k = min(1.0, a)
                        f.wurzel.location.y += 2.0 * k + (0.8 if i == 3 else 0) * k
                        f.wurzel.location.x += (-1.6 * k if i == 3 else 0)
                        f.wurzel.location.z += 2.6 * math.sin(PI * k) - 2.6 * max(0, k - 0.5) * 2 * (k > 0.5)
                        f.wurzel.rotation_euler.x -= 2.4 * k
                        beide(f, (0.3, -0.3, 1.0))
                        # Danach schauen nur noch Augen ueber die Lehne
                        if a > 2.0:
                            hoch = B.weich(a, 2.0, 2.5)
                            f.wurzel.rotation_euler.x = 0
                            f.wurzel.location = (f.wurzel.location.x, 6.9, -2.9 + 1.15 * hoch + 0.35 * (i == 2))
                            beide(f, (0.2, -0.2, -1))
                            B.glotzen(f, 1)
        return Szene(*kam(0.3, -7.4, 3.7, 1.49, 35), posieren, 3.0, dict(klopft=KLOPFT) if aktion == "starr" else dict(los=LOS))
    if aktion == "hund":
        so, sch = wohnzimmer()
        h = X.Hund((0.2, 3.1, 0.0), -0.5, 1.35)
        F.klotz("hocker", (-0.7, 2.2, 0.35), (0.55, 0.42, 0.35), R.HOLZ_HELL, bevel=0.06)
        fb = F.klotz("fernbedienung", (-0.7, 2.15, 0.76), (0.16, 0.30, 0.05), (0.12, 0.12, 0.15, 1), bevel=0.03)
        F.klotz("knopf", (0, -0.16, 0.06), (0.05, 0.05, 0.02), (0.92, 0.18, 0.18, 1), bevel=0.01, eltern=fb)
        KLICK = 0.9
        k = sch.data.materials[0].node_tree.nodes["Principled BSDF"].inputs
        hell = tuple(k["Base Color"].default_value)

        def posieren(t):
            h.leben(t)
            h.wurzel.rotation_euler.z = -0.5
            w = an_aus(t, KLICK - 0.35, KLICK + 0.4)
            b = h.beine[0]
            b.rotation_euler.x = -1.25 * w + 0.30 * an_aus(t, KLICK - 0.05, KLICK + 0.05, 0.05)
            aus = t >= KLICK
            k["Base Color"].default_value = (0.04, 0.04, 0.06, 1) if aus else hell
            k["Emission Strength"].default_value = 0.0 if aus else 1.0 + 0.3 * B.welle(t, 5)
            h.kopf.rotation_euler.z = -0.5 * (1 - B.weich(t, KLICK + 0.5, KLICK + 0.8)) + 0.45 * B.weich(t, KLICK + 0.5, KLICK + 0.8)
        return Szene(*kam(-0.9, -4.0, 2.9, 1.47, 36), posieren, 2.5, dict(klick=KLICK))
    if aktion == "zweite":
        wohnzimmer(sofa=False, fernseher=False)
        _, a = X.freie_tuer((-0.4, 5.6, 0), farbe=X.TUERFARBEN[1])
        F.klotz("licht", (-0.4, 5.9, 2.25), (0.93, 0.02, 2.2), (1.0, 0.88, 0.42, 1), bevel=0, glut=1.6)
        v, p = X.vertreter(pos=(-0.4, 5.45, 0)), P("papa", 1.7, 4.0, -0.9, "froh")
        AUF = 0.6

        def posieren(t):
            w = B.weich(t, AUF, AUF + 0.12)
            a.rotation_euler.z = -1.9 * w
            ruhe([v, p], t)
            v.zeigen(t > AUF - 0.05)
            v.wurzel.location.y -= 0.5 * B.weich(t, AUF + 0.1, AUF + 0.35)
            B.arm(v, 1, (0.9, -0.3, 0.6), (0.1 + 0.3 * B.welle(t, 2.4), -0.2, 1.0), B.weich(t, AUF + 0.3, AUF + 0.5))
            B.arm(p, 0, (0.2, -1.0, -0.2), w=1 - B.weich(t, AUF + 0.1, AUF + 0.4))
            B.glotzen(p, B.weich(t, AUF + 0.15, AUF + 0.3))
        return Szene(*kam(0.3, -4.6, 3.5, 1.49, 36), posieren, 2.5, dict(auf=AUF))
    if aktion == "haende":
        wohnzimmer(fernseher=False)
        # Schere, Stein, Papier: drei Faeuste von den Raendern
        arme = []
        for i, (x, y, c, dreh) in enumerate(((-1.15, 1.2, leute.SCHWESTER["hemd"], 1.25), (1.15, 1.2, leute.ERZAEHLER["hemd"], -1.25), (0.0, 2.7, leute.PAPA["hemd"], 0.0))):
            h = F.leer("spielarm", (x, y, 2.9), rot=(0, 0, dreh))
            haut = (0.94, 0.78, 0.64, 1)
            F.klotz("spielaermel", (0, 0.9, 0), (0.24, 0.9, 0.24), c, bevel=0.07, eltern=h)
            faust = F.klotz("faust", (0, -0.22, 0), (0.27, 0.27, 0.25), haut, bevel=0.08, eltern=h)
            finger = []
            n = (0, 2, 5)[i]
            for k in range(n):
                finger.append(F.klotz("finger", ((k - (n - 1) / 2) * (0.24 if n == 2 else 0.115), -0.62, 0.0), (0.06 if n == 2 else 0.05, 0.26, 0.06), haut, bevel=0.03, eltern=h,
                                      rot=(0, 0, (k - 0.5) * 0.5 if n == 2 else 0)))
            arme.append((h, finger))
        ZEIGT = 1.35

        def posieren(t):
            schlag = abs(B.welle(t, 0.5 / 0.45)) if t < ZEIGT else 0
            for i, (h, fi) in enumerate(arme):
                h.location.z = 2.75 + 0.55 * schlag
                h.rotation_euler.x = 0.0
                for o in fi:
                    o.hide_render = o.hide_viewport = t < ZEIGT
                    o.scale.y = max(0.05, B.weich(t, ZEIGT, ZEIGT + 0.08))
        return Szene(*kam(0, -2.6, 4.6, 1.22, 38), posieren, 2.5, dict(zeigt=ZEIGT))
    # alles mit Tuerwald
    wohnzimmer(sofa=aktion in ("gewinnt",), fernseher=False)
    JUBEL, RUMS = 0.5, 1.5
    if aktion == "reihe":
        ts = X.tuerwald([((i % 9 - 4) * 1.75, 2.8 + (i // 9) * 1.9) for i in range(27)], 0.72)

        def posieren(t):
            for i, o in enumerate(ts):
                o.rotation_euler.y = 0.05 * B.welle(t, 2.6, i * 1.9) * (B.welle(t, 0.35, i * 2.3) > 0)
                o.rotation_euler.z = 0.03 * B.welle(t, 3.1, i)
        return Szene(*kam(0, -4.6, 3.4, 1.50, 34), posieren, 3.0)
    ts = _wald()
    extra = None
    fs, h, v, k, g = [], None, None, None, None
    if aktion == "tueren":
        fs = [P("papa", -1.3, 5.2, 0.2, "froh"), P("mom", 1.2, 5.4, -0.2, "platt")]
        h = X.Hund((0.0, 2.4, 0), 0.9, 1.2)
        mini, _ = X.freie_tuer((0, 0.30, 1.22), farbe=X.TUERFARBEN[2], eltern=h.wurzel, s=0.42, drehung=PI / 2)
        g = G.bauen(pos=(6, 10.4, 0.9), tun="lurking", drehung=-1.2)
        extra, _ = X.freie_tuer((2.1, 10.6, 0.8), farbe=X.TUERFARBEN[0], drehung=-1.2, s=0.95)
    elif aktion == "kevin":
        k = K.bauen((0.95, 3.0, 0))
        for i in range(6):
            o = X.freie_tuer((-0.75 - 0.42 * i, 3.1 + 0.34 * i, 0), farbe=X.TUERFARBEN[i % 5], s=0.9, drehung=0.12)[0]
            o.rotation_euler.y = -0.07
    elif aktion == "karte":
        v = X.vertreter(pos=(0, 3.4, 0), ausdruck="traurig")
        for o in v.teile:
            if o.name.split(".")[0] in ("koffer", "koffergriff"):
                o.hide_render = o.hide_viewport = True
        F.klotz("koffer", (1.3, 3.1, 0.34), (0.50, 0.13, 0.34), (0.60, 0.34, 0.20, 1), bevel=0.05)
        karte = F.leer("karte", (0, -1.05, 1.72), v.wurzel)
        F.klotz("karte", (0, 0, 0), (0.85, 0.015, 0.50), (0.98, 0.94, 0.78, 1), bevel=0, eltern=karte)
        for i in range(5):
            F.klotz("strasse", (-0.6 + i * 0.3, -0.02, 0.1 * (-1) ** i), (0.17, 0.006, 0.025), (0.88, 0.40, 0.30, 1), bevel=0, eltern=karte, rot=(0, 0.7 * (-1) ** i, 0))
        formen.text("HOME", (0.45, -0.03, -0.28), 0.22, (0.16, 0.34, 0.70, 1), karte, rot=(PI / 2, PI, 0))
    elif aktion == "gewinnt":
        fs = [P("schwester", 0.0, 3.0, 0, "froh"), P("papa", -1.9, 4.0, 0.5, "schreck"), P("mom", 1.9, 4.0, -0.5, "schreck"), P("erzaehler", 1.6, 1.3, PI + 0.5)]

    def posieren(t):
        for i, o in enumerate(ts):
            o.rotation_euler.y = 0.02 * B.welle(t, 3.0, i * 2.1) * (B.welle(t, 0.3, i * 1.7) > 0.4)
        ruhe(fs, t)
        if aktion == "tueren":
            h.leben(t, 1.0)
            h.wurzel.location.x = -1.2 + 0.9 * t
            h.wurzel.location.z = 0.05 * abs(B.welle(t, 2.0))
            B.kopf_drehen(fs[0], 0.5 * B.welle(t, 0.4))
            g.zuruecksetzen()
            a = min(1.0, t / RUMS)
            r = t - RUMS
            g.wurzel.location.x = B.misch(4.6, 2.75, a) + (0.5 * B.weich(r, 0, 0.1) if r > 0 else 0)
            if r < 0:
                B.gehen(g, t, 2.2)
            else:
                g.wurzel.rotation_euler.y += 0.5 * B.weich(r, 0, 0.15)
                B.glotzen(g, 1)
            extra.rotation_euler.y = 0.10 * math.exp(-max(0, r) * 5) * math.sin(max(0, r) * 30)
        if k:
            k.zuruecksetzen()
            B.leben(k, t, 0.2)
            k.wurzel.rotation_euler.y -= 0.17
            B.arm(k, 0, (1.0, 0.1, 0.25), (0.6, 0.0, 0.9))
            B.arm(k, 1, (0.6, -0.4, -0.6), (0.4 * B.welle(t, 0.7), -0.8, 0.5))
        if v:
            ruhe([v], t)
            beide(v, (0.25, -0.75, -0.55), (0.15, -1.0, 0.05))
            karte.rotation_euler.y = 0.10 * B.welle(t, 0.7)
            B.kopf_drehen(v, 0.55 * B.welle(t, 0.5), 0.05)
        if aktion == "gewinnt":
            jubeln(fs[0], t, B.weich(t, JUBEL, JUBEL + 0.12))
            for f in fs[1:]:
                w = B.weich(t, JUBEL + 0.5, JUBEL + 0.6)
                f.zuruecksetzen()
                B.leben(f, t, 0.3, 1 - w)
                B.glotzen(f, w)
                blick(f, 0, 3.0)
    marken = dict(tueren=dict(rums=RUMS), gewinnt=dict(jubel=JUBEL)).get(aktion)
    return Szene(*kam(0.0, -6.8 if k else -5.2, 3.7, 1.48, 35), posieren, 3.0, marken)


def strasse8(aktion="schilder"):
    """schilder  alle Haustueren mit FOR SALE, Gus malt NOT auf seines
    handel    Papa und der Vertreter Nase an Nase, Papa haelt ihm eine Tuer
              hin (dad, salesman), bei "sold" schuetteln sie sich die Hand
    durch     bei "geht" geht er durch die Tuer, gelbes Licht, bei "zu" zu"""
    D.tag(seed=18)
    if aktion == "schilder":
        D.hausreihe(8.4, seed=2)
        for i in range(6):
            x = (i - 2.5) * 4.3
            X.zuverkaufen((x, 6.35, 1.85), s=1.55, rot=(0, 0.07 * (-1) ** i, 0))
        gus = G.bauen(pos=(2.15 + 1.15, 5.0, 0), tun="lurking", drehung=PI - 0.45)
        X.zuverkaufen((2.15, 6.26, 2.62), "NOT", s=1.2, rot=(0, -0.12, 0))
        F.klotz("pinselstiel", (0, 0, -0.95), (0.035, 0.035, 0.22), R.HOLZ, bevel=0.01, eltern=gus.ellenbogen[0])
        F.klotz("pinsel", (0, 0, -1.22), (0.06, 0.04, 0.08), (0.88, 0.16, 0.18, 1), bevel=0.02, eltern=gus.ellenbogen[0])
        n = [P("nachbarin", -1.0, 3.6, 0.2, "froh")]

        def posieren(t):
            ruhe([gus] + n, t)
            B.arm(gus, 0, (0.1, -0.9, 0.15 + 0.2 * B.welle(t, 2.2)), (0.1 * B.welle(t, 2.2), -1.0, 0.3))
            B.arm(n[0], 0, (0.8, -0.2, 0.3), (0.3 + 0.4 * B.welle(t, 1.8), -0.1, 1.0))
        return Szene(*kam(1.0, -7.4, 3.5, 1.51, 34), posieren, 3.0)
    D.hausreihe(seed=3)
    h, a = X.freie_tuer((0.0 if aktion == "durch" else -1.9, 5.2 if aktion == "durch" else 3.9, 0), farbe=X.TUERFARBEN[0], drehung=0 if aktion == "durch" else 0.15, s=0.95)
    if aktion == "handel":
        X.zuverkaufen((0, -0.24, 2.3), "$3", h, s=0.8)
        p, v = P("papa", -1.15, 2.7, 1.45, "froh"), X.vertreter(pos=(1.25, 2.7, 0), drehung=-1.45)
        SOLD = 1.4

        def posieren(t):
            ruhe([p, v], t)
            w = B.weich(t, SOLD, SOLD + 0.1)
            for f, s in ((p, 1), (v, -1)):
                f.wurzel.rotation_euler.x += 0.10 * (1 - w)
                B.glotzen(f, 0.6 * (1 - w))
                f.wurzel.location.x += s * (0.10 * (1 - w) - 0.25 * w)
                B.arm(f, 1 if s > 0 else 0, (0.0, -1.0, -0.35 + 0.15 * B.welle(t, 3.0) * w), w=w)
            B.arm(p, 0, (0.9, 0.3, 0.1), w=1 - w)
            B.huepfen(v, t, 2.2, 0.2, B.weich(t, SOLD + 0.3, SOLD + 0.4))
        return Szene(*kam(0, -5.0, 3.5, 1.50, 36), posieren, 3.0, dict(sold=SOLD))
    F.klotz("licht", (0, 5.35, 2.15), (0.88, 0.02, 2.1), (1.0, 0.86, 0.36, 1), bevel=0, glut=2.0)
    v, p = X.vertreter(pos=(1.3, 2.2, 0), drehung=PI), P("papa", -2.1, 3.4, 0.9, "froh")
    lampe = R.lichtquelle((0, 3.9, 2.6), 0, (1.0, 0.84, 0.4))
    GEHT, ZU = 0.3, 1.7

    def posieren(t):
        ruhe([v, p], t)
        auf = B.weich(t, 0.0, 0.2) * (1 - B.weich(t, ZU - 0.1, ZU))
        a.rotation_euler.z = -1.9 * auf
        lampe.data.energy = 260 * auf
        g = max(0.0, min(1.0, (t - GEHT) / 1.1))
        B.weg(v, (1.3, 2.2), (0.0, 5.0), g)
        v.wurzel.scale *= 1 - 0.10 * g
        if g < 1:
            B.gehen(v, t, 1.9)
        v.zeigen(g < 1)
        B.arm(p, 1, (0.8, -0.2, 0.3), (0.3 + 0.4 * B.welle(t, 2.0), -0.1, 1.0))
        r = t - ZU
        h.rotation_euler.y = 0.06 * math.exp(-max(0, r) * 5) * math.sin(max(0, r) * 30)
    return Szene(*kam(-0.2, -6.0, 3.6, 1.49, 35), posieren, 3.0, dict(geht=GEHT, zu=ZU))
