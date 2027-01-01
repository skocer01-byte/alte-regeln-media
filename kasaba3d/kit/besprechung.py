"""Mondays Besprechung: die ganze Strasse im Stuhlkreis, alles beige."""
import math
import figur as F, raum as R, leben as L, bewegung as B, gus as G, leute
import szenen as S


def stuhl(x, y, drehung=0.0, farbe=(0.62, 0.64, 0.70, 1), hoehe=0.9):
    """Klappstuhl, Sitzflaeche in hoehe, schaut nach -y."""
    h = F.leer("klappstuhl", (x, y, 0), rot=(0, 0, drehung))
    F.klotz("sitz", (0, 0, hoehe - 0.05), (0.46, 0.42, 0.05), farbe, bevel=0.03, eltern=h)
    F.klotz("lehne", (0, 0.42, hoehe + 0.75), (0.46, 0.05, 0.42), farbe, bevel=0.04, eltern=h)
    for sx in (-1, 1):
        F.klotz("holm", (sx * 0.42, 0.42, hoehe * 0.5 + 0.35), (0.04, 0.04, hoehe * 0.5 + 0.35), (0.36, 0.36, 0.42, 1), bevel=0.01, eltern=h)
        F.klotz("stuhlbein", (sx * 0.42, -0.36, hoehe * 0.5), (0.04, 0.04, hoehe * 0.5), (0.36, 0.36, 0.42, 1), bevel=0.01, eltern=h)
    return h


KINDER = (dict(haut="mittel", haar_stil="stacheln", haar_farbe="schwarz", hemd=(0.96, 0.76, 0.24, 1)),
          dict(haut="hell", haar_stil="lang", haar_farbe="rot", hemd=(0.36, 0.72, 0.52, 1)),
          dict(haut="dunkel", haar_farbe="schwarz", hemd=(0.94, 0.42, 0.40, 1)),
          dict(haut="warm", haar_stil="lang", haar_farbe="blond", hemd=(0.44, 0.60, 0.92, 1)),
          dict(haut="hell", haar_stil="stacheln", haar_farbe="blond", hemd=(0.72, 0.48, 0.86, 1)),
          dict(haut="warm", haar_farbe="schwarz", hemd=(0.98, 0.58, 0.30, 1)))


def kind(i, **kw):
    return F.figur(name="kind%d" % i, **{**dict(hose=(0.30, 0.34, 0.50, 1), gross=0.72), **KINDER[i % 6], **kw})


def _raum():
    S._leer(S.RAUMLICHT)
    F.KULISSE.update(satt=0.9, hell=1.0)
    S._waende(13, 9, 7.0, (0.84, 0.76, 0.62, 1), seed=12)
    L.fliesenboden(13, 9, a=(0.80, 0.72, 0.58, 1), b=(0.70, 0.62, 0.48, 1), seed=12, kachel=1.3, vorn=-7.0)
    # Flipchart mit einer Kurve, die nichts bedeutet
    F.klotz("flipchart", (-2.6, 8.2, 4.7), (1.15, 0.06, 1.35), (0.99, 0.99, 0.97, 1), bevel=0.03)
    for sx in (-1, 1):
        F.klotz("staender", (-2.6 + sx * 0.9, 8.3, 2.0), (0.05, 0.05, 2.0), (0.4, 0.4, 0.46, 1), bevel=0.01, rot=(0, sx * 0.08, 0))
    for i, z in enumerate((2.5, 3.0, 2.7, 3.6, 3.2, 4.1)):
        F.klotz("balken", (-3.4 + i * 0.32, 8.12, (2.25 + z) / 2 + 1.4), (0.11, 0.01, (z - 2.25) / 2), (0.30, 0.52, 0.86, 1), bevel=0)
    F.klotz("poster", (2.7, 8.68, 5.0), (1.0, 0.04, 0.8), (0.50, 0.70, 0.86, 1), bevel=0.02)
    F.klotz("berg", (2.7, 8.60, 4.75), (0.42, 0.02, 0.42), (0.98, 0.98, 1, 1), bevel=0, rot=(0, 0.785, 0))
    R.deckenlampe(x=-2.6, y=4.6, z=6.2, an=True)
    R.deckenlampe(x=2.6, y=4.6, z=6.2, an=True)


def besprechung(aktion="kreis"):
    """kreis   Monday redet im Stehen, alle sitzen im Halbkreis und leiden
       opa     Opa nah, leerer Blick, Spinnweben, bei "blinzelt" ein Lid
       wurf    der Erzaehler (von hinten) wirft bei "wurf" ein Sandwich, Opa
               faengt es bei "fang" mit den Zaehnen und springt auf
       gus     Gus mit leerer Hand, bruellt
       zu      Monday klappt bei "zu" den Laptop zu
       kinder  sechs Kinder, bei "hand" heben alle gleichzeitig die Hand"""
    _raum()
    if aktion == "kinder":
        fs = []
        for i in range(6):
            x, y = (i % 3 - 1) * 1.75, (5.9, 3.9)[i // 3]
            hh = 1.55 if i < 3 else 0.7
            stuhl(x, y, hoehe=hh)
            fs.append((kind(i, pos=(x, y, 0), ausdruck="platt"), hh))
        HAND = 0.8

        def posieren(t):
            w = B.weich(t, HAND, HAND + 0.13)
            for i, (f, hh) in enumerate(fs):
                f.zuruecksetzen()
                B.sitzen(f, hh)
                B.blinzeln(f, t, 0.0, 2.3)
                B.arm(f, 1, (0.75, -0.25, 0.75), (-0.05, -0.15, 1.0), w=w)
                f.schultern[1].scale = (1, 1, 1 + 0.75 * w)      # Kinderarme sind sonst kuerzer als der Kopf
                B.bruellen(f, 0.0, 0.45 * w)
        return S.Szene((0, -5.4, 3.6), 36, (1.475, 0, 0), posieren, 3.0, dict(hand=HAND))

    halb = [("papa", leute.PAPA), ("haendler", leute.HAENDLER), ("opa", leute.OPA), ("mom", leute.MAMA), ("tante", leute.TANTE)]
    fs = {}
    for i, (n, kw) in enumerate(halb):
        a = (i - 2) * 0.52
        x, y = 4.4 * math.sin(a), 3.0 + 4.4 * math.cos(a)
        fs[n] = F.figur(name=n, pos=(x, y, 0), drehung=-a * 0.8, ausdruck="platt", **kw)
        stuhl(x, y, -a * 0.8)
    opa = fs["opa"]
    netz = []
    for sx in (-1, 1):
        for k in range(4):
            netz.append(F.klotz("spinnweb", (sx * (0.98 - k * 0.11), -0.5, 0.05 - k * 0.20), (0.34 - k * 0.03, 0.008, 0.018), (0.46, 0.46, 0.52, 1),
                                bevel=0, eltern=opa.kopf, rot=(0, sx * 0.85, 0)))
    m = lap = deckel = None
    if aktion in ("kreis", "zu"):
        m = leute.monday(pos=(-0.2, 3.0, 0) if aktion == "zu" else (-1.55, 2.9, 0), drehung=0.0 if aktion == "zu" else 0.45)
        lap, deckel = S.laptop((0, -1.18, 2.02), m.wurzel, 0.85, offen=1.9)
        lap.rotation_euler.z = math.pi
    gus = G.bauen(pos=(1.75, 3.2, 0) if aktion != "gus" else (0, 3.2, 0), tun="lurking",
                  drehung=-0.3 if aktion != "wurf" else -0.55) if aktion in ("gus", "wurf") else None
    e = sw = None
    if aktion == "wurf":
        e = F.figur(name="erzaehler", pos=(-1.45, 1.5, 0), drehung=math.pi - 0.25, **leute.ERZAEHLER)
        sw = S.sandwich((0, 0, 0), s=1.5)
    WURF, FANG, ZU, BLINZELT = 0.5, 2.0, 1.2, 1.6

    def posieren(t):
        import bpy
        for i, (n, f) in enumerate(fs.items()):
            f.zuruecksetzen()
            B.sitzen(f, 0.9)
            if n != "opa":
                B.leben(f, t, i * 1.1)
                # Einer nach dem anderen nickt weg und schreckt hoch
                k = (t * 0.45 + i * 0.27) % 1
                f.kopf.rotation_euler.x += 0.5 * (B.weich(k, 0.1, 0.8) - B.weich(k, 0.82, 0.88))
        if aktion == "opa":
            d = B.weich(t, BLINZELT, BLINZELT + 0.35) - B.weich(t, BLINZELT + 0.5, BLINZELT + 0.9)
            opa.augen[0].scale.z *= 1 - 0.9 * d
            opa.pupillen[0].scale.z *= 1 - 0.9 * d
        if m:
            m.zuruecksetzen()
            B.leben(m, t, 0.5)
            for i in (0, 1):
                B.arm(m, i, (0.35, -0.45, -0.85), (-0.05, -1.0, 0.05))
            if aktion == "zu":
                z = B.weich(t, ZU, ZU + 0.12)
                deckel.rotation_euler.x = -1.9 * (1 - z)
                B.kopf_drehen(m, 0, -0.16 * (1 - B.weich(t, ZU + 0.3, ZU + 0.6)))
            else:
                B.arm(m, 1, (0.9, -0.5, 0.1), (0.5 + 0.4 * B.welle(t, 1.3), -0.7, 0.6))
                B.kopf_drehen(m, -0.30 + 0.35 * B.welle(t, 0.4))
        if gus:
            gus.zuruecksetzen()
            B.leben(gus, t, 0.3)
            if aktion == "gus":
                # Schaut auf die leere Hand, dann bruellt er
                r = B.weich(t, 0.5, 0.65)
                B.arm(gus, 1, (0.35, -0.7, -0.35), (-0.1, -0.8, 0.45))
                B.kopf_drehen(gus, -0.25 * (1 - r), -0.25 * (1 - r))
                B.bruellen(gus, t, r)
                B.huepfen(gus, t, 2.2, 0.3, r)
                B.faust(gus, t, 0, r)
            else:
                import draussen
                draussen.halten(gus, 1)
                B.kopf_drehen(gus, 0.6 * B.weich(t, WURF, WURF + 0.4))
                B.glotzen(gus, B.weich(t, WURF + 0.1, WURF + 0.25))
        if e:
            e.zuruecksetzen()
            B.leben(e, t, 0.2)
            aus = B.weich(t, 0.1, WURF - 0.12)
            los = B.weich(t, WURF - 0.1, WURF + 0.03)
            B.arm(e, 0, (0.5, 0.5, 0.8), w=aus * (1 - los))
            B.arm(e, 0, (0.1, -0.9, 0.5), w=los * (1 - B.weich(t, WURF + 0.5, WURF + 0.9)))
            bpy.context.view_layer.update()
            hand = e.ellenbogen[0].matrix_world @ B.Vector((0, 0, -1.1))
            a = max(0.0, min(1.0, (t - WURF) / (FANG - WURF)))
            auf = B.weich(t, FANG + 0.3, FANG + 0.5)
            opa.wurzel.location.z += 0.36 * auf
            for i in (0, 1):
                opa.hueften[i].rotation_euler.x *= 1 - auf
                opa.hueften[i].rotation_euler.z *= 1 - auf
                B.arm(opa, i, (0.7, -0.1, 1.0), w=auf)
            if auf > 0:
                B.huepfen(opa, t, 2.0, 0.4, auf)
                opa.wurzel.location.y -= 0.9 * auf
            B.bruellen(opa, 0.0, B.weich(a, 0.75, 0.9) * (1 - 0.7 * B.weich(t, FANG, FANG + 0.05)))
            B.glotzen(opa, B.weich(a, 0.5, 0.6) * (1 - auf))
            bpy.context.view_layer.update()
            maul = opa.kopf.matrix_world @ B.Vector((0, -1.02, -0.42))
            start = B.Vector((-1.1, 2.0, 4.0))
            p = hand if t < WURF else start.lerp(maul, a) + B.Vector((0, 0, 4 * 0.9 * a * (1 - a)))
            sw.location = p
            sw.rotation_euler = (0, 0, 0) if t < WURF else (a * math.tau * 1.0, 0, a * 2.0 * (1 - B.weich(a, 0.8, 1.0)))
            for o in netz:
                o.hide_render = o.hide_viewport = auf > 0.3

    if aktion == "opa":
        return S.Szene((0, 0.2, 3.2), 42, (1.52, 0, 0), posieren, 4.0, dict(blinzelt=BLINZELT))
    if aktion == "gus":
        return S.Szene((0, -5.4, 3.5), 36, (1.50, 0, 0), posieren, 3.0)
    if aktion == "zu":
        return S.Szene((0, -5.0, 3.6), 36, (1.485, 0, 0), posieren, 3.0, dict(zu=ZU))
    return S.Szene((0, -7.8, 4.2), 35, (1.45, 0, 0), posieren, 4.0,
                   dict(wurf=WURF, fang=FANG) if e else None)
