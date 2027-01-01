"""Kuechenszenen mit Torte: die Party fuers Baby (Folge 5) und Omas
Fehltritt (Folge 6)."""
import math, random
import bpy
import figur as F, raum as R, bewegung as B, gus as G, leute, party, formen
from szenen import Szene
from kueche import raum, tafelrunde, _sitzen, PLATZ, TELLER_Y, OBEN, TISCH

TX_ = 0.25


def _feier(stuecke, baby=True, thron=True):
    raum()
    d = tafelrunde(extra=None)
    if not thron:
        for o in list(bpy.data.objects):
            if o.name.split(".")[0] in ("thronsitz", "thronfuss", "thronlehne", "thronpolster", "krone", "kronenstein"):
                bpy.data.objects.remove(o)
    for o in d["extra"].children_recursive:
        o.hide_render = o.hide_viewport = True
    party.girlande()
    bal = [party.ballon(p, party.BUNT[i]) for i, p in enumerate(((-3.0, 6.4, 5.4), (-2.35, 6.8, 6.0), (3.1, 6.4, 5.6), (2.45, 6.9, 6.1)))]
    for i, n in enumerate(("papa", "schwester", "mom", "erzaehler")):
        party.huetchen(d[n], party.BUNT[i])
    b = None
    if baby:
        b = leute.baby(pos=(TX_, 4.75, 1.5))
        party.huetchen(b, party.BUNT[4])
        b.grundstellung()
    t, st = party.torte((TX_, 2.75, OBEN + 0.02), da=stuecke, s=1.25)
    return d, b, t, st, bal


def _wippen(bal, t):
    for i, h in enumerate(bal):
        h.rotation_euler.y = 0.08 * B.welle(t, 0.4, i)


def _gaeste(d, t, starr=0.0):
    if starr >= 1:
        t = 0.55                       # niemand bewegt sich, niemand blinzelt
    _sitzen(d, t)


def kueche_party(aktion="torte"):
    """Folge 5
    torte      alle feiern, Baby auf dem Thron, volle Torte
    letztes    ein Stueck uebrig, alle erstarrt, nur die Augen wandern zu ihm
               hin. Kamera naeher
    Folge 6
    oma        Party laeuft, Gus nimmt bei "gus" das vorletzte Stueck und geht,
               bei "kommt" tritt Oma an den Tisch
    fragt      Oma nah am Stueck (spricht als grandma), alle schuetteln
               langsam den Kopf
    isst       Oma kaut in Zeitlupe, bei "platzt" platzt ein Ballon
    kaut       wie isst, aber extrem nah, fuer den ersten Satz der Folge
    leer       leerer Teller, sonst nichts"""
    return {"torte": _torte, "letztes": _letztes, "oma": _oma, "fragt": lambda: _omanah("fragt"),
            "isst": lambda: _omanah("isst"), "kaut": lambda: _omanah("kaut"), "leer": _leerteller}[aktion]()


def _torte():
    d, b, to, st, bal = _feier(range(8))

    def posieren(t):
        _wippen(bal, t)
        _gaeste(d, t)
        for i, n in enumerate(("papa", "schwester", "mom", "erzaehler")):
            f = d[n]
            for k in (0, 1):
                B.arm(f, k, (0.7, -0.3, 0.8), (0.2 * B.welle(t, 2, i), -0.1, 1.0), 1.0 if n != "schwester" else 0.0)
            f.wurzel.location.z += 0.12 * abs(B.welle(t, 1.25, i * 0.5)) * (n != "schwester")
        b.zuruecksetzen()
        B.sitzen(b, 0)
        b.wurzel.location.z = 1.25
        B.blinzeln(b, t, 0.3)
    return Szene(*TISCH, posieren, 3.0)


def _letztes():
    d, b, to, st, bal = _feier((0,))
    to.rotation_euler.z = -math.pi / 8

    def posieren(t):
        _gaeste(d, t, 1)
        b.zuruecksetzen()
        B.sitzen(b, 0)
        b.wurzel.location.z = 1.25
        # Koepfe zum Stueck, sehr langsam
        w = B.weich(t, 0.2, 1.6)
        for n in ("papa", "schwester", "mom"):
            B.kopf_drehen(d[n], (1 if PLATZ[n] < TX_ else -1) * 0.55 * w, -0.16 * w)
            B.glotzen(d[n], 0.6 * w)
        B.kopf_drehen(b, 0, -0.22 * w)
    return Szene((0.0, -4.6, 4.5), 36, (1.38, 0, 0), posieren, 3.5)


def _oma():
    d, _, to, st, bal = _feier((0, 7), baby=False, thron=False)
    gus = G.bauen(pos=(TX_, 4.7, 0), tun="lurking", drehung=0.0)
    o = F.figur(name="oma", pos=(TX_, 4.9, 0), ausdruck="froh", **leute.OMA)
    leute.handtasche(o)
    GUSM, KOMMT = 0.6, 2.0
    ruhe = [(s, s.location.copy()) for s in st]

    def posieren(t):
        _wippen(bal, t)
        _gaeste(d, t)
        for i, n in enumerate(("papa", "mom", "erzaehler")):
            d[n].wurzel.location.z += 0.10 * abs(B.welle(t, 1.25, i)) * (1 - B.weich(t, KOMMT + 0.5, KOMMT + 0.7))
        gus.zuruecksetzen()
        a = t - GUSM
        B.leben(gus, t, 0.2)
        gus.wurzel.location.z += 0.5
        B.arm(gus, 0, (0.0, -1.0, -0.30), w=B.weich(a, -0.4, -0.05) * (1 - B.weich(a, 0.1, 0.3)))
        B.arm(gus, 0, (0.2, -0.7, -0.4), (-0.1, -0.9, 0.5), B.weich(a, 0.1, 0.3))
        if a > 0.4:
            B.weg(gus, (TX_, 4.7), (7.0, 7.4), min(1.0, (a - 0.4) / 1.5))
            gus.wurzel.location.z = 0.0
            B.gehen(gus, t, 2.2, arme=(False, True))
        bpy.context.view_layer.update()
        s, l0 = st[1]if False else ruhe[1]
        if a > 0:
            h = gus.ellenbogen[0].matrix_world @ B.Vector((0, 0, -1.0))
            s.location = to.matrix_world.inverted() @ (h + B.Vector((0, 0, 0.1)))
        else:
            s.location = l0
        o.zuruecksetzen()
        g = min(1.0, max(0.0, (t - KOMMT) / 1.3))
        o.zeigen(t > KOMMT)
        if g < 1:
            B.weg(o, (-6.6, 7.4), (TX_, 5.0), g)
            B.gehen(o, t, 2.2)
        else:
            B.leben(o, t, 0.6)
            B.kopf_drehen(o, 0, -0.2)
        o.wurzel.location.z += 0.35 * B.weich(g, 0.8, 1.0)
        for n in ("papa", "schwester", "mom"):
            r = B.weich(t, KOMMT + 1.2, KOMMT + 1.4)
            B.kopf_drehen(d[n], (1 if PLATZ[n] < TX_ else -1) * 0.7 * r)
            B.glotzen(d[n], 0.8 * r)
    return Szene(*TISCH, posieren, 4.5, dict(gus=GUSM, kommt=KOMMT))


def _omanah(aktion):
    nah, aktion = aktion == "kaut", "isst" if aktion == "kaut" else aktion
    d, _, to, st, bal = _feier((0,), baby=False, thron=False)
    to.rotation_euler.z = -math.pi / 8
    o = F.figur(name="oma", pos=(TX_, 4.75, 0.35), ausdruck="froh", **leute.OMA)
    PLATZT = 1.6
    rnd = random.Random(3)
    fetzen = [(F.klotz("fetzen", (0, 0, 0), (0.09, 0.01, 0.07), party.BUNT[2], bevel=0), rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))
              for _ in range(12)]
    s = st[0]
    l0 = s.location.copy()
    kopf0 = (3.1, 6.4, 5.6)
    if aktion == "isst":                      # der Ballon haengt gut sichtbar im Bild
        bal[2].location = (1.75, 6.0, 5.35)
        kopf0 = tuple(bal[2].location)

    def posieren(t):
        _wippen(bal, t)
        _gaeste(d, t, 1)
        o.zuruecksetzen()
        B.leben(o, t, 0.4)
        if aktion == "fragt":
            for n in ("papa", "schwester", "mom"):
                B.kopf_drehen(d[n], 0.45 * B.welle(t, 0.45))         # nein. langsam. alle.
                B.glotzen(d[n], 0.7)
            B.arm(o, 1, (0.1, -0.8, -0.5), (-0.2, -0.95, -0.15))
            B.kopf_drehen(o, 0.25 * B.welle(t, 0.3), -0.05)
        else:
            nimmt = B.weich(t, 0.0, 0.35)
            for i in (0, 1):
                B.arm(o, i, (0.2, -0.75, -0.3), (-0.55, -0.6, 0.45), nimmt)
            bpy.context.view_layer.update()
            maul = o.kopf.matrix_world @ B.Vector((0, -0.95, -0.55))
            s.location = l0.lerp(to.matrix_world.inverted() @ maul, nimmt)
            rest = 1 - 0.45 * B.weich(t, 0.7, 0.75) - 0.55 * B.weich(t, 2.3, 2.35)
            s.scale = [max(0.001, rest)] * 3
            B.reden(o, t, 0.9 * B.weich(t, 0.6, 0.7), hz=1.1)          # Zeitlupe
            for g in o.augen:
                g.scale.z *= 1 - 0.75 * nimmt                          # Genuss
            for n in ("papa", "schwester", "mom"):
                B.kopf_drehen(d[n], (1 if PLATZ[n] < TX_ else -1) * 0.75)
                B.glotzen(d[n], 1.0)
                B.bruellen(d[n], 0.0, 0.6 * B.weich(t, 0.6, 0.7))
            for h in bal[2].children_recursive:
                h.hide_render = h.hide_viewport = t >= PLATZT
        r = t - PLATZT
        for f, a, b, c in fetzen:
            f.hide_render = f.hide_viewport = aktion != "isst" or not 0 <= r < 1.6
            r_ = max(0, r)
            f.location = (kopf0[0] + a * min(1.2, r_ * 6), kopf0[1] - 0.5 + b * 0.4, kopf0[2] + c * min(1.0, r_ * 5) - 2.6 * r_ * r_)
            f.rotation_euler = (a * 9 * r_, b * 9 * r_, c * 5)
    if nah:                                    # faengt schon mit vollem Mund an
        return Szene((0.25, -0.35, 4.0), 36, (1.52, 0, 0), lambda t: posieren(t + 0.75), 3.0)
    return Szene((0.25, -4.0, 4.3), 36, (1.42, 0, 0), posieren, 3.5, dict(platzt=PLATZT) if aktion == "isst" else None)


def _leerteller():
    _, _, to, st, _ = _feier((), baby=False, thron=False)
    kr = [F.kugel("kruemel", (TX_ + 0.35 * math.cos(i * 2.4), 2.75 + 0.3 * math.sin(i * 2.4) * (0.4 + 0.1 * i), OBEN + 0.08), 0.035, party.TEIG) for i in range(6)]
    for o in list(bpy.data.objects):
        w = o
        while w.parent:
            w = w.parent
        if w.name.split(".")[0] in ("papa", "schwester", "mom", "erzaehler") and o.type == 'MESH':
            o.hide_render = o.hide_viewport = True
    o = F.klotz("fliege", (0, 0, 0), (0.04, 0.05, 0.03), (0.08, 0.08, 0.1, 1), bevel=0.01)

    def posieren(t):
        o.location = (TX_ + 0.5 * B.welle(t, 0.5), 2.7 + 0.3 * B.welle(t, 0.8), OBEN + 0.5 + 0.2 * B.welle(t, 1.3))
    return Szene((0.25, -1.0, 4.4), 38, (1.05, 0, 0), posieren, 2.5)
