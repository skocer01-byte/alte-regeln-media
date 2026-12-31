"""Oma ist die Letzte: Schlangen, winzige Messer (Folge 6)."""
import math
import bpy
import figur as F, raum as R, leben as L, bewegung as B, leute, kevin as K, gus as G
import szenen as S, formen, party


def schlange(aktion="baeckerei"):
    """baeckerei  vier Leute und Oma ganz hinten, bei "rueckt" ruecken alle auf,
                  und vor Oma draengelt sich noch einer
       bank       dasselbe in der Bank
       allein     nur Oma, hinter ihr niemand, vor ihr das Absperrband
       kevin      bei "hallo" waechst Kevin hinter ihr aus dem Boden und
                  spricht, Oma ist selig"""
    bank = aktion == "bank"
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (0.60, 0.80, 0.68, 1) if bank else (1.0, 0.78, 0.54, 1), seed=20)
    L.fliesenboden(13, 9, a=(0.96, 0.92, 0.82, 1), b=(0.52, 0.60, 0.58, 1) if bank else (0.86, 0.50, 0.40, 1), seed=20, kachel=1.2, vorn=-7.0)
    R.deckenlampe(x=-2.7, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.7, y=4.6, z=6.4, an=True)
    if bank:
        F.kugel("tresor", (0, 8.6, 4.4), 1.25, (0.62, 0.66, 0.72, 1), 3).scale.y = 0.35
        for i in range(3):
            F.klotz("tresorrad", (0, 8.10, 4.4), (0.75, 0.05, 0.06), (0.95, 0.76, 0.26, 1), bevel=0.02, rot=(0, i * math.pi / 3, 0))
    else:
        for z in (3.5, 4.8):
            F.klotz("regalbrett", (0, 8.4, z), (3.6, 0.45, 0.06), R.HOLZ, bevel=0.02)
            for i in range(8):
                F.kugel("brot", (-3.0 + i * 0.86, 8.3, z + 0.25), 0.3, ((0.90, 0.60, 0.28, 1), (0.78, 0.46, 0.20, 1))[i % 2], 3).scale = (0.36, 0.26, 0.22)
    R.theke(x=5.0, y=4.2, b=1.6, h=1.4)
    for i in range(4):
        x = -2.9 + i * 1.9
        F.klotz("kordelpfosten", (x, 2.0, 0.75), (0.06, 0.06, 0.75), R.MESSING, bevel=0.02)
        F.kugel("kordelkopf", (x, 2.0, 1.56), 0.11, R.MESSING)
        if i:
            F.klotz("kordel", (x - 0.95, 2.0, 1.25), (0.92, 0.04, 0.05), (0.82, 0.14, 0.24, 1), bevel=0.02)
    allein = aktion in ("allein", "kevin")
    oma = leute.handtasche(F.figur(name="oma", pos=(-0.3 if allein else -2.45, 2.95, 0), drehung=0.95, ausdruck="traurig" if allein else "neutral", **leute.OMA))
    vor = []
    if not allein:
        for i, (n, kw) in enumerate((("tante", leute.TANTE), ("haendler", leute.HAENDLER), ("papa", leute.PAPA))):
            vor.append(F.figur(name=n, pos=(0.30 + i * 1.6, 3.6, 0), drehung=1.15, ausdruck="platt", **kw))
    drau = F.figur(name="nachbar", pos=(0, 0, 0), ausdruck="froh", haut="mittel", haar_farbe="blond", hemd=(0.44, 0.60, 0.92, 1)) if not allein else None
    kev = K.bauen((-2.15, 3.5, 0), drehung=0.55) if aktion == "kevin" else None
    RUECKT, HALLO = 0.8, 0.9

    def posieren(t):
        oma.zuruecksetzen()
        B.leben(oma, t, 0.4)
        if allein:
            seufz = B.weich(t % 2.4, 0.4, 0.9) * (1 - B.weich(t % 2.4, 1.2, 1.8))
            if aktion == "allein":
                oma.wurzel.scale.z *= 1 - 0.04 * seufz
                # Schaut nach hinten, da ist keiner, schaut wieder nach vorn
                B.kopf_drehen(oma, -1.2 * (B.weich(t, 1.0, 1.4) - B.weich(t, 2.2, 2.6)), -0.12)
            else:
                r = t - HALLO
                auf = B.weich(r, 0, 0.35)
                kev.zuruecksetzen()
                B.leben(kev, t, 0.2)
                kev.wurzel.scale.z *= max(0.02, auf) * (1 + 0.18 * math.exp(-max(0, r - 0.35) * 5) * math.sin(max(0, r - 0.35) * 20))
                kev.wurzel.location.z = 0.02
                B.arm(kev, 1, (0.9, -0.2, 0.3), (0.3 + 0.5 * B.welle(t, 2.2), -0.1, 1.0), B.weich(r, 0.4, 0.6))
                um = B.weich(r, 0.9, 1.15)
                oma.wurzel.rotation_euler.z -= 1.7 * um
                B.glotzen(oma, um * (1 - B.weich(r, 1.6, 1.8)))
                froh = B.weich(r, 1.6, 1.8)
                B.huepfen(oma, t, 2.2, 0.35, froh)
                for i in (0, 1):
                    B.arm(oma, i, (0.6, -0.1, 1.0), w=froh)
                B.bruellen(oma, 0.0, 0.5 * froh)
            return
        n = int(t / 1.5)
        s = n + B.weich(t - n * 1.5, RUECKT, RUECKT + 0.3)
        for i, f in enumerate(vor):
            f.zuruecksetzen()
            B.leben(f, t, i * 0.9)
            f.wurzel.location.x += 0.25 * s
        # Der Draengler kommt von vorn, stellt sich vor Oma, Oma laesst ihn
        a = min(1.0, max(0.0, (t - 0.9) / 1.2))
        drau.zuruecksetzen()
        B.weg(drau, (4.6, 1.6), (-1.05, 3.4), a)
        if a < 1:
            B.gehen(drau, t, 1.8)
        else:
            drau.wurzel.rotation_euler.z = 1.15
            B.leben(drau, t, 0.3)
        B.kopf_drehen(oma, 0.25 * B.welle(t, 0.4), -0.08)

    return S.Szene((-0.6, -6.8, 3.7), 36, (1.49, 0, 0), posieren, 3.5,
                   dict(hallo=HALLO) if aktion == "kevin" else None if allein else dict(rueckt=RUECKT))


def messer(aktion="teilen"):
    """stuhl   der letzte freie Stuhl, fuenf Leute stehen lieber
       keks    ein einziger Keks auf dem Teller, sechs Leute schauen weg
       klein   alle halten ein winziges Messer hoch, bei "hoch"
       teilen  das Messer halbiert das Stueck, bei "eins", "zwei", "drei",
               "vier", die Haelften werden absurd klein"""
    if aktion == "stuhl":
        return _stuhl()
    from kueche import raum, tafelrunde, _sitzen, OBEN, PLATZ, TISCH
    raum()
    d = tafelrunde(extra=None, erzaehler=False)
    x0 = 0.25
    oma = F.figur(name="oma", pos=(x0, 4.8, 0), **leute.OMA)
    leutchen = [d["papa"], d["schwester"], oma, d["mom"]]
    mes = [party.messerchen((0, -0.05, -0.85), f.ellenbogen[1], s=2.0) for f in leutchen] if aktion == "klein" else []
    for m in mes:
        m.rotation_euler = (math.pi, 0, 0)
    keks = None
    if aktion == "keks":
        keks = formen.prisma("keks", formen.scheibe(0.30), 0, 0.07, (0.84, 0.58, 0.30, 1), bevel=0.025)
        keks.location = (x0, 2.75, OBEN + 0.09)
        for i in range(6):
            F.klotz("schoko", (0.17 * math.cos(i * 2.4) * (0.4 + 0.12 * i), 0.17 * math.sin(i * 2.4) * (0.4 + 0.12 * i), 0.08), (0.035, 0.035, 0.02), (0.30, 0.16, 0.10, 1), bevel=0.01, eltern=keks)
    HOCH, SCHNITT = 0.7, 0.55
    stufen, klinge = [], None
    if aktion == "teilen":
        # Stufe n: das Stueck ist 0.5 hoch n breit, die andere Haelfte liegt links daneben
        for n in range(5):
            h = party.tortenstueck((x0 + 0.30, 2.95, OBEN + 0.08), s=1.3, breite=0.80 * 0.5 ** n)
            stufen.append(h)
        rest = [party.tortenstueck((x0 - 0.30 - 0.23 * n, 2.95, OBEN + 0.08), s=1.3, breite=0.80 * 0.5 ** (n + 1)) for n in range(4)]
        klinge = party.messerchen((0, 0, 0), s=2.0)
        klinge.rotation_euler = (math.pi, 0, math.pi / 2)
        for h in d["extra"].children_recursive:
            h.scale.x *= 1.7
            h.scale.y *= 1.3

    def posieren(t):
        _sitzen(d, t)
        oma.zuruecksetzen()
        B.sitzen(oma, 0.9)
        B.leben(oma, t, 1.1)
        if aktion == "keks":
            for i, f in enumerate(leutchen):
                # Alle schauen woanders hin und pfeifen
                s = (-1, 1, -1, 1)[i]
                B.kopf_drehen(f, s * 0.75, 0.22)
                schiel = B.weich((t + i * 0.55) % 2.2, 0.9, 1.0) - B.weich((t + i * 0.55) % 2.2, 1.3, 1.4)
                B.kopf_drehen(f, -s * 0.55 * schiel, -0.30 * schiel)
        elif aktion == "klein":
            w = B.weich(t, HOCH, HOCH + 0.15)
            for i, f in enumerate(leutchen):
                B.arm(f, 1, (0.10, -1.0, 0.0), (0.05, -0.30, 1.0), w)
                B.glotzen(f, 0.35 * w)
        else:
            n = min(4, max(0, int((t - SCHNITT) / 0.75) + 1 if t >= SCHNITT else 0))
            for i, h in enumerate(stufen):
                for o in h.children_recursive:
                    o.hide_render = o.hide_viewport = i != n
            for i, h in enumerate(rest):
                for o in h.children_recursive:
                    o.hide_render = o.hide_viewport = i >= n
            k = (t - SCHNITT) % 0.75 if n < 4 or t < SCHNITT + 3.0 else 0.4
            ab = B.weich(k, 0.50, 0.75) if k > 0.4 else 1 - B.weich(k, 0.0, 0.25)
            klinge.location = (x0 + 0.30, 2.35, OBEN + 0.95 + 0.55 * (1 - ab))
            for f in leutchen:
                B.kopf_drehen(f, 0, -0.25)
                B.glotzen(f, 0.5)

    if aktion == "teilen":
        return S.Szene((0.2, -1.9, 4.3), 38, (1.24, 0, 0), posieren, 4.0, dict(eins=SCHNITT, zwei=SCHNITT + 0.75, drei=SCHNITT + 1.5, vier=SCHNITT + 2.25))
    if aktion == "klein":
        return S.Szene((-0.2, -4.6, 4.2), 36, (1.44, 0, 0), posieren, 3.0, dict(hoch=HOCH))
    return S.Szene((0.0, -5.6, 4.4), 36, (1.42, 0, 0), posieren, 3.0)


def _stuhl():
    from besprechung import stuhl
    S._leer(S.RAUMLICHT)
    S._waende(13, 9, 7.2, (0.74, 0.70, 0.94, 1), seed=21)
    L.fliesenboden(13, 9, a=(0.96, 0.92, 0.82, 1), b=(0.62, 0.56, 0.80, 1), seed=21, kachel=1.2, vorn=-7.0)
    R.deckenlampe(x=-2.7, y=4.6, z=6.4, an=True)
    R.deckenlampe(x=2.7, y=4.6, z=6.4, an=True)
    stuhl(0, 3.0, 0.15, farbe=(0.98, 0.72, 0.22, 1), hoehe=1.1)
    fs = [F.figur(name=n, pos=(x, y, 0), drehung=-0.12 * x, ausdruck="platt", **kw) for n, x, y, kw in
          (("papa", -2.3, 3.6, leute.PAPA), ("mom", 2.3, 3.6, leute.MAMA), ("tante", -1.1, 5.6, leute.TANTE), ("haendler", 1.1, 5.6, leute.HAENDLER))]

    def posieren(t):
        for i, f in enumerate(fs):
            f.zuruecksetzen()
            B.leben(f, t, i * 1.1)
            # Beine tun weh, aber niemand setzt sich
            f.wurzel.rotation_euler.y += 0.05 * B.welle(t, 1.6, i)
            s = 1 if f.wurzel.location.x < 0 else -1
            schiel = B.weich((t + i * 0.5) % 2.0, 0.6, 0.7) - B.weich((t + i * 0.5) % 2.0, 1.1, 1.2)
            B.kopf_drehen(f, s * (-0.7 + 1.2 * schiel), 0.15 - 0.4 * schiel)
    return S.Szene((0.0, -6.2, 3.7), 36, (1.48, 0, 0), posieren, 3.0)
