"""Folge 5, neue Fassung: Gus gegen die Riesentasse."""
import random
from regie import *
import formen, gegner, klasse, party, gusgegen as GG

BLAU = (0.40, 0.74, 1.0, 1)
SILBER = (0.80, 0.84, 0.92, 1)


def _stadt(seed=75, y=9.0):
    D.tag(seed=seed)
    D.hausreihe(y=y, seed=seed % 30)


def _traenen(fs, n=6):
    tr = [(f, F.kugel("traene", (0, 0, 0), 0.10, BLAU, 2, f.kopf), (-1, 1)[j % 2], j * 0.31 + i * 0.17) for i, f in enumerate(fs) for j in range(n)]

    def stellen(t, w=1.0):
        for f, o, sx, ph in tr:
            a = (t * 1.3 + ph) % 1
            o.location = (sx * (0.36 + 0.42 * a), -0.76 - 0.15 * a, 0.02 + 0.55 * a - 1.7 * a * a)
            o.scale = (w, w, 1.3 * w)
            o.hide_render = o.hide_viewport = w < 0.05
    return stellen


def _drin(aktion):
    """Die Riesentasse, oben schaut Gus heraus."""
    _stadt(75, 12.0)
    s = 2.3
    weint = aktion == "horcht"
    e = gegner.bauen("tasse", pos=(0, 5.2, -2.25), drehung=0, beine=False, ausdruck="traurig" if weint else "grins")
    e.wurzel.scale = [q * s for q in e.wurzel.scale]
    e.grundstellung()
    tr = _traenen([e], 8)
    KZ = -2.25 + 3.95 * s
    g = G.bauen(pos=(0, 5.5, KZ - 1.45), tun="lurking", drehung=0)
    GG._helm(g)
    lo = F.leer("loeffel")
    F.klotz("loeffelstiel", (0, 0, 1.9), (0.13, 0.07, 2.2), SILBER, bevel=0.04, eltern=lo)
    F.kugel("loeffelknauf", (0, 0, 4.1), 0.24, SILBER, 3, lo)
    ringe = [F.klotz("welle", (0, 5.5, KZ + 0.09), (0.30 + 0.34 * i, 0.03, 0.01), (0.56, 0.36, 0.24, 1), bevel=0) for i in range(4)]
    milch = F.klotz("milch", (0, 0, 0), (0.42, 0.42, 3.5), (1, 1, 1, 1), bevel=0.2, seg=4)
    tuete = F.leer("milchtuete", (1.5, 5.5, KZ + 5.0), rot=(0, -1.9, 0))
    F.klotz("milchtuete", (0, 0, 0), (0.75, 0.75, 1.2), (0.52, 0.78, 1.0, 1), bevel=0.06, eltern=tuete)
    formen.text("MILK", (0, -0.78, 0), 0.60, (1, 1, 1, 1), tuete)
    tropf = [F.kugel("milchtropfen", (0, 0, 0), 0.14, (1, 1, 1, 1), 2) for _ in range(12)]
    an_m = aktion == "milch"
    MI = 0.4

    def posieren(t):
        e.zuruecksetzen()
        B.leben(e, t, 0.5)
        tr(t, 1.0 if weint else 0.0)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        w = t * 5.2 if aktion == "ruehrt" else 0.0
        r = 0.72 if aktion == "ruehrt" else 0.0
        g.wurzel.location.x += r * math.sin(w)
        g.wurzel.location.y += 0.8 * r * math.cos(w) - 0.25
        g.wurzel.location.z += 0.10 * B.welle(t, 1.1)
        GG._zeigen(lo, aktion == "ruehrt")
        lo.location = (1.0 * math.sin(w + 2.2), 5.5 + 0.8 * math.cos(w + 2.2), KZ - 0.2)
        lo.rotation_euler = (0.25 * math.cos(w + 2.2), 0.35 * math.sin(w + 2.2), 0)
        for i, o in enumerate(ringe):
            o.rotation_euler.z = -w - i * 0.8
        for o in [milch] + tropf:
            o.hide_render = o.hide_viewport = not (an_m and t > MI)
        GG._zeigen(tuete, an_m)
        if aktion == "ruehrt":
            g.wurzel.rotation_euler.z += w * 1.0
            g.wurzel.rotation_euler.y += 0.18
            beide(g, (0.9, -0.1, 0.6 + 0.4 * B.welle(t, 3)), (0.3, 0, 1.0))
            B.bruellen(g, t, 1)
            B.glotzen(g, 0.8)
            e.kopf.rotation_euler.z += 0.05 * B.welle(t, 1)
            B.arm(e, 1, (0.55, -0.5, 0.8), (-0.3 + 0.3 * math.sin(w), 0, 1.0))
        elif aktion == "nah":
            beide(g, (0.9, -0.2, 0.1), (0.9, -0.4, 0.55 + 0.1 * B.welle(t, 2)))
            B.bruellen(g, t, 0.7)
            B.kopf_drehen(g, 0.15 * B.welle(t, 1.4))
        elif an_m:
            n = B.weich(t, MI, MI + 0.15)
            milch.location = (0, 5.25, KZ + 5.3)
            milch.scale = (1 + 0.08 * B.welle(t, 6), 1, 1)
            B.arm(e, 1, (0.55, -0.4, 1.0), (0, 0, 1.0))
            tuete.rotation_euler.y = -1.2 - 0.7 * n
            beide(g, (0.9, -0.1, 0.3 + 0.5 * B.welle(t, 4)), (0.5, -0.2, 0.8), n)
            B.bruellen(g, t, n)
            g.wurzel.location.z -= 0.35 * n
            for i, o in enumerate(tropf):
                a = (t * 1.6 + i / 12) % 1
                ph = i * 2.4
                o.location = (math.sin(ph) * (0.6 + 1.6 * a), 5.0 + math.cos(ph) * a, KZ + 1.9 + 1.8 * a - 3.6 * a * a)
        else:
            # Beugt sich ueber den Rand und haelt sich die Hand ans Ohr
            n = B.weich(t, 0.3, 0.6)
            g.wurzel.location.y -= 0.45 * n
            g.wurzel.rotation_euler.x += 0.42 * n
            B.kopf_drehen(g, 0.75 * n, -0.25 * n)
            B.arm(g, 0, (0.55, -0.4, 0.5), (-0.5, -0.1, 0.9), n)
            B.glotzen(g, 0.5 * B.weich(t, 1.2, 1.3))
            e.wurzel.scale.z *= 1 + 0.012 * B.welle(t, 2.6)
    nah = aktion == "nah"
    k = kam(0, 0.2, KZ + 1.7, 1.46, 36) if nah else kam(0, -7.2, 5.4 if weint else 6.9, 1.56 if weint else 1.50, 35)
    return Szene(*k, posieren, 3.0, dict(giesst=MI) if an_m else dict(horcht=0.3) if weint else None)


def _drehen():
    _stadt(76)
    fs = []
    for r in range(4):
        for c in range(4 + r % 2):
            fs.append(gegner.bauen("tasse", pos=((c - 1.5 - 0.5 * (r % 2)) * 1.55, 1.8 + r * 1.9, 0), drehung=0, gross=0.55, ausdruck="wut"))
    DR = 0.7

    def posieren(t):
        ruhe(fs, t)
        w = B.weich(t, DR, DR + 0.14)
        for f in fs:
            f.wurzel.rotation_euler.z = PI * (1 - w) + 0.12 * math.exp(-max(0, t - DR - 0.14) * 9) * math.sin(max(0, t - DR - 0.14) * 26) * w
            f.kopf.rotation_euler.x += 0.10 * w
    return Szene(*kam(0, -5.6, 4.5, 1.38, 35), posieren, 2.6, dict(dreht=DR))


def _feld():
    """Traurige Tassen bis zum Horizont."""
    D.tag(seed=77)
    rnd = random.Random(5)
    n = formen.netz(gegner_halter())
    for r in range(34):
        for c in range(17):
            formen.kopie(n, ((c - 8 + 0.5 * (r % 2)) * 1.45, 7.0 + r * 1.3, 0), (0, 0, rnd.uniform(-0.25, 0.25)), 0.62)
    fs = [gegner.bauen("tasse", pos=((i - 1) * 1.9 if i < 3 else (i - 3.5) * 2.1, 2.9 if i < 3 else 5.2, 0), drehung=(1 - i) * 0.15 if i < 3 else 0, gross=0.62, ausdruck="traurig") for i in range(5)]
    tr = _traenen(fs, 5)

    def posieren(t):
        ruhe(fs, t)
        tr(t)
        for i, f in enumerate(fs):
            f.kopf.rotation_euler.y += 0.07 * B.welle(t, 0.6, i)
            f.wurzel.scale.z *= 1 + 0.02 * B.welle(t, 2.4, i)
            beide(f, (0.35, -0.6, -0.8), (-0.3, -0.5, -0.5))
    return Szene(*kam(0, -5.0, 5.4, 1.36, 34), posieren, 3.0)


def gegner_halter():
    """Nur der Koerper der Tassenfigur, leicht genug fuer Hunderte."""
    f = gegner.bauen("tasse", gross=0.62, ausdruck="traurig", beine=False)
    f.kopf.data.materials.append(f.teile[-1].data.materials[0])
    return f.wurzel


def _trinkt():
    """Gus trinkt, die leeren Tassen stapeln sich, die Augen werden riesig."""
    _stadt(78)
    g = G.bauen(pos=(0, 3.0, 0), tun="lurking", drehung=0)
    GG._helm(g)
    n = klasse.tassennetz()
    rnd = random.Random(9)
    st = []
    for i in range(110):
        sx = (-1, 1)[i % 2]
        la = i // 10
        st.append((formen.kopie(n, (sx * rnd.uniform(1.3, 3.0), rnd.uniform(3.3, 5.0), 0.05 + la * 0.42), (0, 0, rnd.uniform(-3, 3)), 1.35), 0.15 + i * 0.022))
    tas = [S.tasse(s=1.9) for _ in range(2)]
    WA = 1.7

    def posieren(t):
        ruhe([g], t)
        for o, t0 in st:
            r = t - t0
            o.hide_render = o.hide_viewport = r < 0
            o.scale = (1.35 * (1 + 0.4 * math.exp(-max(0, r) * 12)),) * 3
        wach = B.weich(t, WA, WA + 0.15)
        hz = 3.0
        for i in (0, 1):
            k = max(0.0, B.welle(t, hz / 2, i * PI)) * (1 - wach)
            B.arm(g, i, (0.50, -0.75, 0.05 + 0.35 * k), (-0.55 * k + 0.1, -0.75 + 0.35 * k, 0.9), 1)
        bpy.context.view_layer.update()
        for i in (0, 1):
            k = max(0.0, B.welle(t, hz / 2, i * PI)) * (1 - wach)
            tas[i].location = hand(g, i) + B.Vector((0, -0.25, -0.25))
            tas[i].rotation_euler = (1.1 * k, 0, (-1, 1)[i] * -0.2)
        g.kopf.rotation_euler.x -= 0.22 * abs(B.welle(t, hz / 2)) * (1 - wach)
        B.glotzen(g, 0.3 + 0.9 * wach)
        g.wurzel.location.x += 0.05 * B.welle(t, 13) * wach
        g.wurzel.location.z += 0.04 * B.welle(t, 11, 1) * wach
        B.bruellen(g, t * 2, wach)
    return Szene(*kam(0, -4.6, 3.9, 1.51, 35), posieren, 3.0, dict(wach=WA))


def _namen():
    """Drei Kinder halten ihre neuen Namen hoch."""
    _stadt(79)
    namen = ("PICKLE", "TURBO", "GERALD 2")
    fs, sch = [], []
    for i in range(3):
        f = klasse.kind((1, 4, 6)[i], pos=((i - 1) * 1.75, 3.0 + 0.5 * (i != 1), 0), drehung=(1 - i) * 0.12, ausdruck="froh")
        h = F.leer("namensschild", (0, -0.95, 1.95), f.wurzel)
        F.klotz("namensschild", (0, 0, 0), (1.02, 0.04, 0.40), (1, 1, 1, 1), bevel=0.04, eltern=h)
        F.klotz("namensstreifen", (0, -0.03, 0.29), (1.02, 0.03, 0.12), party.BUNT[i], bevel=0.02, eltern=h)
        formen.text(namen[i], (0, -0.06, -0.10), 0.50, (0.12, 0.12, 0.20, 1), h, breit=1.8)
        fs.append(f)
        sch.append(h)
    ts = [gegner.bauen("tasse", pos=(x, 6.6, 0), gross=0.8, ausdruck="froh") for x in (-1.5, 1.5)]

    def posieren(t):
        ruhe(fs + ts, t)
        for i, (f, h) in enumerate(zip(fs, sch)):
            w = B.weich(t, 0.2 + 0.25 * i, 0.35 + 0.25 * i)
            B.huepfen(f, t + 0.2 * i, 1.8, 0.35, w)
            beide(f, (0.45, -0.75, -0.25), (0.05, -0.9, 0.35))
            h.scale = (max(0.01, w * (1 + 0.3 * math.exp(-max(0, t - 0.35 - 0.25 * i) * 9))),) * 3
            B.bruellen(f, 0, 0.5 * w)
        for i, f in enumerate(ts):
            jubeln(f, t + 0.3 * i, 1.0, 1.7)
    return Szene(*kam(0, -6.4, 3.9, 1.49, 35), posieren, 3.0)


def ausweis(s=1.0, eltern=None, loc=(0, 0, 0)):
    """Ausweis mit Foto von Gus. 3.2 mal 2.0."""
    h = F.leer("ausweis", loc, eltern)
    F.klotz("karte", (0, 0, 0), (1.6, 0.03, 1.0), (0.82, 0.93, 1.0, 1), bevel=0.05, eltern=h)
    F.klotz("kartenstreifen", (0, -0.03, 0.76), (1.56, 0.02, 0.20), (0.24, 0.46, 0.90, 1), bevel=0.01, eltern=h)
    formen.text("TOWN OF HUSH", (0, -0.07, 0.76), 0.26, (1, 1, 1, 1), h)
    F.klotz("fotogrund", (-0.90, -0.04, -0.14), (0.54, 0.02, 0.64), (0.99, 0.80, 0.42, 1), bevel=0.01, eltern=h)
    f = G.bauen(pos=(0, 0, 0), tun="lurking", drehung=0)
    F.ALLE.pop("gus", None)
    ohne_beine([f])
    f.wurzel.parent = h
    f.wurzel.location = (-0.90, -0.08, -1.45)
    f.wurzel.scale = [q * 0.44 for q in f.wurzel.scale]
    f.wurzel.scale.y *= 0.06
    f.grundstellung()
    # Unterhalb des Fotos ist nichts mehr zu sehen
    F.klotz("fotounten", (-0.90, -0.13, -0.86), (0.56, 0.02, 0.13), (0.82, 0.93, 1.0, 1), bevel=0, eltern=h)
    formen.text("NAME", (0.55, -0.07, 0.34), 0.20, (0.40, 0.48, 0.60, 1), h)
    formen.text("SAM", (0.55, -0.07, -0.10), 0.72, (0.86, 0.16, 0.18, 1), h)
    h.scale = (s, s, s)
    return h


def _stempel():
    import kueche as KU
    KU.raum()
    a = ausweis(1.0)
    a.location, a.rotation_euler = (0, 1.5, 2.55), (0, 0, 0)
    R.lichtquelle((0, -2.5, 4.4), 160, (1, 0.97, 0.92))
    st = F.leer("stempel")
    F.klotz("stempelfuss", (0, 0, 0.15), (0.75, 0.5, 0.15), (0.20, 0.22, 0.30, 1), bevel=0.04, eltern=st)
    F.klotz("stempelgriff", (0, 0, 0.80), (0.16, 0.16, 0.55), R.HOLZ, bevel=0.06, eltern=st)
    F.kugel("stempelknauf", (0, 0, 1.45), 0.30, R.HOLZ, 3, st)
    ab = formen.text("APPROVED", (0.52, 1.36, 2.02), 0.40, (0.90, 0.12, 0.16, 1), rot=(PI / 2, -0.22, 0))
    ST = 0.7

    def posieren(t):
        w = B.weich(t, ST - 0.12, ST)
        weg = B.weich(t, ST + 0.15, ST + 0.45)
        st.location = B.Vector((1.6, -1.2, 5.0)).lerp(B.Vector((0.52, 1.25, 2.0)), w).lerp(B.Vector((2.8, -1.6, 5.4)), weg)
        st.rotation_euler = (PI / 2, -0.22, 0)
        ab.hide_render = ab.hide_viewport = t < ST
        r = max(0.0, t - ST)
        a.location.z = 2.55 - 0.12 * math.exp(-r * 9) * math.cos(r * 30) * (t > ST)
    return Szene(*kam(0, -4.6, 2.9, 1.52, 35), posieren, 2.4, dict(stempelt=ST))


def _wer():
    _stadt(80)
    g = G.bauen(pos=(0, 3.0, 0), tun="lurking", drehung=0)
    GG._helm(g)
    a = ausweis(0.62)
    SCH = 0.8

    def posieren(t):
        ruhe([g], t)
        w = B.weich(t, SCH, SCH + 0.12)
        beide(g, (0.40, -0.85, 0.05 - 0.35 * w), (-0.05, -0.8, 0.6))
        a.location = (0, 1.25, 1.75 + 0.35 * (1 - w))
        a.rotation_euler = (-0.15, 0.05 * B.welle(t, 7) * w, 0)
        g.kopf.rotation_euler.x += 0.30 * (1 - w)
        B.bruellen(g, t, w)
        B.glotzen(g, 0.9 * w)
        g.wurzel.location.x += 0.04 * B.welle(t, 11) * w
    return Szene(*kam(0, -3.8, 3.6, 1.50, 36), posieren, 2.6, dict(schreit=SCH))


def tasse5(aktion="ruehrt"):
    """drehen   zwanzig Tassen von hinten, bei "dreht" schauen alle her
    ruehrt   Gus kreist in der Riesentasse, der Loeffel ruehrt (gus)
    nah      Gus nah im Kaffee (gus)
    milch    bei "giesst" kommt Milch von oben (gus)
    horcht   die Riesentasse weint, Gus lauscht ueber den Rand, "horcht" (gus)
    traurig  weinende Tassen bis zum Horizont
    trinkt   Gus trinkt, leere Tassen stapeln sich, bei "wach" platzen ihm
             fast die Augen (gus)
    namen    drei Kinder halten verrueckte Namen hoch, Tassen jubeln
    stempel  Ausweis mit Foto von Gus, bei "stempelt" knallt der Stempel
    wer      Gus nah mit seinem Ausweis, bruellt ab "schreit" (gus)"""
    if aktion in ("ruehrt", "nah", "milch", "horcht"):
        return _drin(aktion)
    return dict(drehen=_drehen, traurig=_feld, trinkt=_trinkt, namen=_namen, stempel=_stempel, wer=_wer)[aktion]()
