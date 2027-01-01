"""Gus legt sich mit dem Problem der Folge an (Selims Wunsch vom 01.01.2027).

gusgegen(aktion=..., gegner="gans") geht mit jedem Gegner, den auch streit()
kennt: gans, haendler, sessel, dale, monday, postbote, fahrer, tuer, tafel,
chorleiter, buerostuhl, telefonzelle, busfahrer, wal, boot.

platzt      bei "kracht" kommt Gus durch die Wand, bei "zeigt" zeigt er auf
            den Gegner (gus)
tauziehen   beide zerren am Teller, bei "reisst" fliegt Gus samt Teller weg
jagd        bei "hin" jagt Gus den Gegner, bei "her" der Gegner ihn, bei
            "traegt" rennt Gus mit dem Gegner ueber dem Kopf durch (gus)
vorstellung "This is Gus": bei "landet" kracht er vor Comicstrahlen ins Bild,
            bei "name" faellt sein Name herunter, dann schaut er genervt
helm        gleiche Strahlen, er setzt sich langsam den Helm auf, sitzt bei
            "auf", ab "los" stampft er auf die Kamera zu (gus)
riese       ab "waechst" waechst der Gegner neben der Kirche ueber die
            Haeuser hinaus, bei "beugt" beugt er sich zu Gus herunter (gus)
auge        der riesige Kopf kommt von rechts, Gus winzig davor bruellt (gus)
humpelt     Gus kommt zerrupft mit dem Teller zurueck, bei "steht" schaut er
            in die Kamera (gus)
reitet      Gus reitet den bockenden Gegner, bei "wirft" fliegt er ab (gus)
verschluckt bei "packt" stecken nur noch Gus' Beine heraus, bei "schluckt"
            rutscht er runter, bei "spuckt" kommt er in die Kamera geflogen
laminiert   Gus rutscht ins Laminiergeraet, der Gegner steht oben drauf, ab
            "raus" kommt er als flaches Foto wieder heraus (gus)
gewinnt     Gus auf dem Thron, der Gegner auf dem Eimer (gus)
verliert    andersrum
schiebt     Gus drueckt mit aller Kraft, der Gegner bewegt sich nicht
flucht      Gus rennt vor dem Gegner weg, bei "zurueck" andere Richtung (gus)

waffe="laubblaeser" oder "hammer" gilt fuer platzt. Gegner koennen auch
Leute aus regie.WER sein (oma, opa, tante, papa, mom, schwester ...).

helm=True: nach der Vorstellung traegt Gus seinen Helm, ausser bei humpelt,
laminiert und auf dem Thron."""
import random
from regie import *
import gans, formen, kueche as KU

GELB = (0.99, 0.80, 0.42, 1)


class _Gegner:
    """Gans oder Figur mit denselben Griffen."""
    def __init__(self, art, pos, drehung=0.0, s=1.0):
        self.gans = art == "gans"
        if self.gans:
            self.f = gans.Gans(pos, drehung, 1.35 * s)
        else:
            if art in WER:
                self.f = P(art, pos[0], pos[1], drehung, "wut" if art == "haendler" else "froh", pos[2])
            else:
                self.f = S.STREITER[art]["wer"](pos=pos, drehung=drehung)
            self.f.wurzel.scale = [q * s for q in self.f.wurzel.scale]
            self.f.grundstellung()
        self.w = self.f.wurzel

    def null(self, t):
        self.f.zuruecksetzen()
        self.f.leben(t) if self.gans else B.leben(self.f, t, 1.3)

    def laufen(self, t, hz=3.0):
        if self.gans:
            self.f.watscheln(t, hz, 1.4)
            self.f.flattern(t, 0.7, 5)
        else:
            B.gehen(self.f, t, hz, 1.2, 1.0)

    def wild(self, t, w=1.0):
        if self.gans:
            self.f.flattern(t, w, 5)
            self.f.schnabel(0.9 * w)
        else:
            B.bruellen(self.f, t, w)
            beide(self.f, (0.9, -0.2, 0.3 + 0.3 * B.welle(t, 4)), (0.4, -0.3, 1.0), w)

    def beugen(self, w):
        if self.gans:
            self.f.beugen(w)
        else:
            self.w.rotation_euler.x += 0.55 * w

    def maul(self, t, w):
        self.f.schnabel(1.3 * w) if self.gans else B.bruellen(self.f, 0, 1.3 * w)

    def kopfort(self, v=(0, 0, 0)):
        bpy.context.view_layer.update()
        return self.f.kopf.matrix_world @ B.Vector(v)

    def sichtbar(self, an):
        _zeigen(self.w, an)


def _zeigen(o, an):
    for q in o.children_recursive:
        q.hide_render = q.hide_viewport = not an


def _teller(s=1.0):
    h = F.leer("streitteller")
    for o in R.teller(0, 0, 0, eltern=h):
        o.scale = (1.9 * s, 1.9 * s, 0.25)
    R.lasagne((0, 0, 0.10), h, foto=True, s=1.25 * s)
    return h


def _ding(art):
    if art == "gans":
        return _teller()
    return S.birnenkiste((0, 0, 0)) if art == "haendler" else _handtasche() if art in WER else S.STREITER[art]["ding"]()


def _handtasche():
    h = F.leer("handtasche")
    F.klotz("tasche", (0, 0, 0.45), (0.55, 0.22, 0.42), (0.52, 0.24, 0.50, 1), bevel=0.10, eltern=h)
    F.klotz("taschenschloss", (0, -0.24, 0.72), (0.12, 0.03, 0.08), R.MESSING, bevel=0.02, eltern=h)
    for sx in (-1, 1):
        F.klotz("taschenhenkel", (sx * 0.28, 0, 1.05), (0.04, 0.04, 0.24), R.MESSING, bevel=0.01, eltern=h)
    F.klotz("taschenhenkel", (0, 0, 1.28), (0.31, 0.04, 0.04), R.MESSING, bevel=0.01, eltern=h)
    return h


def _blaeser():
    """Laubblaeser, Rohr nach -y, Griff im Ursprung."""
    h = F.leer("laubblaeser")
    F.klotz("blaesermotor", (0, 0.25, -0.05), (0.26, 0.38, 0.28), (0.96, 0.50, 0.12, 1), bevel=0.10, eltern=h)
    F.klotz("blaesergriff", (0, 0.20, 0.34), (0.06, 0.26, 0.05), (0.14, 0.14, 0.18, 1), bevel=0.02, eltern=h)
    for i in range(3):
        F.klotz("blaeserrohr", (0, -0.35 - 0.42 * i, -0.08), (0.11 + 0.03 * i, 0.23, 0.11 + 0.03 * i), (0.14, 0.14, 0.18, 1), bevel=0.05, eltern=h)
    return h


def _hammer():
    h = F.leer("hammer")
    F.klotz("hammerstiel", (0, 0, 0.55), (0.07, 0.07, 0.85), R.HOLZ_HELL, bevel=0.02, eltern=h)
    F.klotz("hammerkopf", (0, 0, 1.45), (0.62, 0.30, 0.30), (0.42, 0.46, 0.56, 1), bevel=0.07, eltern=h)
    return h


def _wut(g, t, w=1.0):
    B.bruellen(g, t, w)
    B.faust(g, t, 0, w)


def _trudeln(f, w):
    """Ueberschlag um den Bauch statt um die Fuesse."""
    m = B.Vector((0, 0, 2.3 * f.wurzel.scale.z))
    f.wurzel.rotation_euler.y += w
    f.wurzel.location += m - f.wurzel.rotation_euler.to_matrix() @ m


def _platzt(art, waffe=None):
    GELB = (0.84, 0.76, 0.62, 1) if art == "monday" else globals()["GELB"]
    S._leer(S.RAUMLICHT)
    LX, H = -0.55, 4.3
    R.wand_mit_loechern(9, 7.4, 7.0, GELB, [(LX, 0, H, 1.5)])
    for sx in (-1, 1):
        F.klotz("wand", (sx * 9, 2.6, 3.7), (0.25, 4.6, 3.7), GELB, bevel=0)
    F.klotz("decke", (0, 2.6, 7.6), (9, 5.0, 0.2), R.mix_hell(GELB), bevel=0)
    L.fliesenboden(9, 8, a=(0.96, 0.92, 0.82, 1), b=(0.36, 0.72, 0.66, 1), seed=12, kachel=1.2, vorn=-5.5)
    F.klotz("himmel", (0, 24, 8), (30, 0.2, 14), D.HIMMELBLAU, bevel=0, glut=0.4)
    F.klotz("gehweg", (0, 14, -0.12), (20, 6.5, 0.1), (0.50, 0.76, 0.40, 1), bevel=0)
    for x in (-5.4, -3.6):
        R.bild(x=x, z=5.0, tiefe=7.0, b=0.5, h=0.6, motiv=(0.30, 0.62, 0.80, 1))
    R.deckenlampe(x=-2.6, y=3.6, z=6.4, an=True)
    R.deckenlampe(x=2.6, y=3.6, z=6.4, an=True)
    rnd = random.Random(7)
    st = []
    for i in range(5):
        for j in range(7):
            o = F.klotz("brocken", (0, 0, 0), (0.30, 0.25, H / 14), GELB, bevel=0)
            st.append((o, LX - 1.2 + i * 0.6, (j + 0.5) * H / 7, rnd.uniform(-3.5, 3.5) + (i - 2) * 1.3, rnd.uniform(3, 10), rnd.uniform(0, 7), rnd.uniform(-7, 7)))
    # Zackiger Rand
    for i in range(14):
        z = (i % 5 + 0.5) * 0.85
        p = (LX + (-1.55 if i < 5 else 1.55), 6.9, z) if i < 10 else (LX - 1.2 + (i - 10) * 0.8, 6.9, H + 0.02)
        st_ = F.klotz("rand", p, (0.20, 0.26, 0.20), (0.80, 0.42, 0.34, 1), bevel=0.02, rot=(0, rnd.uniform(0, 1.5), 0))
        st.append((st_, None, 0, 0, 0, 0, 0))
    g = G.bauen(pos=(LX, 12, 0), tun="lurking", drehung=0.0)
    e = _Gegner(art, (1.75, 3.6, 0), -0.95, 1.05 if art == "gans" else 0.9)
    m = P("mom", -2.75, 5.5, 0.9, "schreck")
    staub = KU.staub((LX, 6.4, 1.2), n=12, seed=5)
    w_ = _blaeser() if waffe == "laubblaeser" else _hammer() if waffe == "hammer" else None
    wind = [(F.klotz("wind", (0, 0, 0), (0.02, 0.35, 0.02), (1, 1, 1, 1), bevel=0) if i % 3 else
             F.klotz("blatt", (0, 0, 0), (0.12, 0.09, 0.015), ((0.90, 0.46, 0.14, 1), (0.52, 0.72, 0.22, 1))[i % 2], bevel=0.01), rnd.random(), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.7, 0.7)) for i in range(26 if waffe == "laubblaeser" else 0)]
    KR, ZE = 0.5, 1.25

    def posieren(t):
        r = t - KR
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        a = B.weich(t, KR - 0.25, KR + 0.25)
        g.wurzel.location.y = B.misch(12, 5.2, a)
        g.wurzel.location.z += 0.5 * math.sin(PI * a)
        _zeigen(g.wurzel, r > -0.04)
        z = B.weich(t, ZE, ZE + 0.12)
        beide(g, (0.9, -0.3, 0.6), (0.3, -0.3, 1.0), a * (1 - z))
        g.wurzel.rotation_euler.z += 0.85 * z
        B.arm(g, 1, (0.0, -1.0, 0.05 + 0.15 * B.welle(t, 2.6)), w=z)
        B.faust(g, t, 0, z)
        B.bruellen(g, t, 0.9 * B.weich(r, 0, 0.1))
        B.huepfen(g, t, 2.3, 0.25, z)
        for o, x, zz, vx, vy, vz, dr in st:
            if x is None:
                o.hide_render = o.hide_viewport = r <= 0
                continue
            s = max(0.0, r)
            o.location = (x + vx * s, 7.0 - vy * s, max(0.25, zz + vz * s - 11 * s * s))
            k = min(s, 1.2)
            o.rotation_euler = (dr * k, 0.6 * dr * k, 0)
        staub(r)
        e.null(t)
        if waffe == "laubblaeser":
            beide(g, (-0.05, -0.85, -0.45), (-0.10, -1.0, 0.15), 1)
            p = (hand(g, 0) + hand(g, 1)) / 2
            ziel = e.kopfort((0, -0.3, 0))
            ri = (ziel - p).normalized()
            w_.location = p
            w_.rotation_euler = B.Vector((0, -1, 0)).rotation_difference(ri).to_euler()
            _zeigen(w_, r > -0.04)
            for o, ph, a_, b_ in wind:
                k = (t * 2.2 + ph) % 1
                o.hide_render = o.hide_viewport = t < ZE
                o.location = p + ri * (1.4 + 3.6 * k) + B.Vector((0.3 * a_ * k, a_ * k, b_ * k * 1.3))
                o.rotation_euler = w_.rotation_euler if o.name.startswith("wind") else (9 * k + ph, 7 * k, 0)
        elif waffe == "hammer":
            schw = 0.5 + 0.5 * B.welle(t, 1.3)
            beide(g, (0.15, -0.5 - 0.4 * schw, 1.0 - 0.7 * schw), (-0.15, -0.2 - 0.8 * schw, 1.0 - 0.5 * schw), 1)
            w_.location = (hand(g, 0) + hand(g, 1)) / 2
            w_.rotation_euler = (1.5 * schw - 0.2, 0, g.wurzel.rotation_euler.z)
            _zeigen(w_, r > -0.04)
        if e.gans:
            e.f.schauen(-0.95 * an_aus(t, ZE + 0.5, ZE + 1.4))
        elif art in WER:                       # bleibt ganz gemuetlich stehen
            b_ = B.weich(t, ZE, ZE + 0.2)
            e.w.rotation_euler.x -= 0.16 * b_
            e.w.location.x += 0.02 * B.welle(t, 11) * b_
            beide(e.f, (0.1, -0.7, -0.6), (-0.6, -0.9, 0.2))
            e.f.kopf.rotation_euler.y += 0.12 * B.welle(t, 0.8)
        else:
            e.wild(t, B.weich(t, ZE + 0.4, ZE + 0.5))
        ruhe([m], t, 2)
        h = B.weich(r, 0, 0.1)
        beide(m, (0.6, -0.5, 0.5), (-0.5, -0.1, 1.0), h)
        B.glotzen(m, h)
        m.wurzel.location.z += 0.6 * math.sin(PI * B.weich(r, 0, 0.35))
    return Szene(*kam(0, -6.4, 3.9, 1.49, 35), posieren, 3.0, dict(kracht=KR, zeigt=ZE))


def _tauziehen(art):
    D.tag(seed=50)
    D.hausreihe(seed=12)
    g = G.bauen(pos=(-2.05, 3.0, 0), tun="lurking", drehung=PI / 2)
    e = _Gegner(art, (2.5 if art == "gans" else 1.95, 3.0, 0), -PI / 2, 1.35 if art == "gans" else 0.95)
    d = _ding(art)
    d0 = d.scale.copy()
    zu = [P("nachbar", -2.3, 6.8, 0.2, "schreck"), P("nachbarin", 0.0, 7.2, 0, "schreck"), P("nachbar2", 2.3, 6.8, -0.2, "schreck")]
    RE = 1.9

    def posieren(t):
        r = t - RE
        zug = 0.45 * B.welle(t, 1.1) * (r < 0)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        fl = max(0.0, r)
        g.wurzel.location.x += zug
        g.wurzel.rotation_euler.x -= 0.28 + 0.10 * B.welle(t, 1.1, 1.5)
        for i in (0, 1):
            g.hueften[i].rotation_euler.x += (-0.75, 0.15)[i]
        beide(g, (-0.05, -1.0, 0.28), w=1)
        g.wurzel.location.z += 0.05 * abs(B.welle(t, 5))
        B.bruellen(g, t, 0.9)
        if r > 0:
            g.wurzel.location.x += 0.9 * fl
            g.wurzel.location.y -= 5.5 * fl
            g.wurzel.location.z += 7.5 * fl - 2.5 * fl * fl
            _trudeln(g, 7.5 * fl)
            beide(g, (1.0, -0.2, 0.6), w=1)
        e.null(t)
        e.w.location.x += zug + 0.25 * B.weich(r, 0, 0.15)
        if e.gans:
            e.f.hals.rotation_euler.x += 0.42 + 0.10 * B.welle(t, 1.1)
            e.f.kopf.rotation_euler.x -= 0.36
            e.f.schauen(0.0 if r < 0.4 else 0.95 * B.weich(r, 0.4, 0.6))
            e.f.flattern(t, 0.5 * (r < 0), 5)
            e.f.schnabel(0.5 * (r < 0))
            p = e.kopfort((0, -0.95, 0.0))
        else:
            beide(e.f, (-0.05, -1.0, 0.20), w=1 - B.weich(r, 0.1, 0.3))
            e.w.rotation_euler.x -= 0.22 * (r < 0)
            B.bruellen(e.f, t + 0.3, 0.8)
            q = (hand(e.f, 0) + hand(e.f, 1)) / 2
            p = q + B.Vector((-0.55, 0, 0))
        q = (hand(g, 0) + hand(g, 1)) / 2
        if r <= 0:
            d.location = (p + q) / 2 + B.Vector((0, 0, 0 if art == "gans" else -0.5))
            d.rotation_euler = (0.5 + 0.12 * B.welle(t, 7), (0.10 * B.welle(t, 6)), 0)
        else:
            d.location = B.Vector((-0.3, 2.6, 2.6)) + B.Vector((1.0 * fl, -4.0 * fl, 8.0 * fl - 3 * fl * fl))
            d.rotation_euler = (0.5 + 9 * fl, 4 * fl, 0)
        d.scale = d0
        ruhe(zu, t)
        for i, f in enumerate(zu):
            blick(f, zug * 6, 3.0)
            B.glotzen(f, 0.5 + 0.5 * (r > 0))
            f.wurzel.location.z += 0.2 * abs(B.welle(t, 1.8, i))
    return Szene(*kam(0, -9.4, 4.2, 1.48, 35), posieren, 2.8, dict(reisst=RE))


def _jagd(art):
    D.tag(seed=51)
    D.hausreihe(seed=14)
    g = G.bauen(pos=(0, 3.4, 0), tun="lurking", drehung=0.95)
    e = _Gegner(art, (0, 3.4, 0), 1.15, 1.1)
    salz = R.salzstreuer(s=3.4) if art == "gans" else _ding(art)
    M = dict(hin=0.0, her=1.15, traegt=2.3)

    def posieren(t):
        g.zuruecksetzen()
        e.null(t)
        B.leben(g, t, 0.3)
        B.bruellen(g, t, 0.9)
        phase = 0 if t < 1.15 else 1 if t < 2.3 else 2
        r = t - 1.15 * phase
        a = -5.0 + 8.7 * r
        B.gehen(g, t, 3.6, 1.2, 1.0, arme=(False, False))
        huepf = 0.25 * abs(B.welle(t, 3.6))
        g.wurzel.location.z += huepf
        beide(g, (0.45, 0.35, 1.0), (-0.30, 0.05, 1.0))
        salz.location = (0, 0, -20)
        if phase == 0:
            e.w.location.x = a + 1.75
            g.wurzel.location.x = a - 1.65
            e.laufen(t)
            q = (hand(g, 0) + hand(g, 1)) / 2
            salz.location = q + B.Vector((0.1, 0, 0.1))
            salz.rotation_euler = (0, 0.5 + 0.4 * B.welle(t, 3.6), 0)
        elif phase == 1:
            e.w.location.x = -a + 2.0
            g.wurzel.location.x = -a - 1.6
            e.w.rotation_euler.z, g.wurzel.rotation_euler.z = -1.15, -0.95
            beide(g, (0.9, 0.2, 0.9 + 0.3 * B.welle(t, 5)), (0.3, 0, 1.0))
            B.glotzen(g, 1.0)
            e.laufen(t)
            e.wild(t, 0.9)
            if not e.gans:
                beide(e.f, (-0.1, -1.0, 0.3 + 0.2 * B.welle(t, 4)))
        else:
            b = -5.6 + 6.6 * r
            g.wurzel.location.x = b
            # Gegner liegt quer ueber dem Kopf und zappelt
            hoch = g.wurzel.scale.z * 4.15 + huepf
            e.w.rotation_euler = (PI / 2, 0, PI / 2)
            e.w.location = (b - (1.6 if e.gans else 2.2), 3.4, hoch + (1.5 if e.gans else 0.45))
            if e.gans:
                e.w.rotation_euler = (0.25 * B.welle(t, 3.6), 0, 0.15)
                e.w.location = (b, 3.4, hoch - 0.55)
                e.f.flattern(t, 0.9, 6)
                e.f.schauen(0.0)
                for i, q in enumerate(e.f.beine):
                    q.rotation_euler.x += 1.1 + 0.5 * B.welle(t, 4, i * PI)
            else:
                e.w.location.x = b - 2.0
                e.wild(t)
                B.zappeln(e.f, t)
    return Szene(*kam(0, -8.0, 4.0, 1.49, 35), posieren, 4.0, M)


def _kirche(x, y):
    w = (0.97, 0.94, 0.88, 1)
    F.klotz("kirchturm", (x, y, 4.6), (1.25, 1.25, 4.6), w, bevel=0.05)
    for i in range(6):
        F.klotz("kirchdach", (x, y, 9.4 + i * 0.5), (1.4 - 0.24 * i, 1.4 - 0.24 * i, 0.27), (0.86, 0.34, 0.30, 1), bevel=0.03)
    F.klotz("kirchuhr", (x, y - 1.28, 7.6), (0.62, 0.04, 0.62), (1, 1, 1, 1), bevel=0.05)
    for rot, l in ((0.0, 0.42), (1.9, 0.30)):
        F.klotz("zeiger", (x + 0.5 * l * math.sin(rot), y - 1.34, 7.6 + 0.5 * l * math.cos(rot)), (0.05, 0.02, l / 1.7), (0.1, 0.1, 0.12, 1), bevel=0, rot=(0, rot, 0))


def _auge(art):
    """Der riesige Kopf kommt von rechts ins Bild, Gus winzig davor."""
    D.tag(seed=55)
    D.hausreihe(seed=16)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    if art == "gans":
        e = _Gegner(art, (4.9, 6.4, -5.3), -0.85, 4.3)
        X.zylinder(e.f.kopf, (0, 0.02, 0.24), 0.36)
    else:
        e = _Gegner(art, (2.3, 7.5, -4.3), -0.45, 2.6)
    g = G.bauen(pos=(-1.25, 2.6, 0), tun="lurking", drehung=0.95)

    def posieren(t):
        e.null(t)
        w = B.weich(t, 0.1, 0.5)
        e.w.location.x += 5 * (1 - w)
        if e.gans:
            e.f.beugen(0.30)
            e.f.schnabel(0.25 * an_aus(t, 1.3, 1.8))
        e.f.kopf.rotation_euler.z += 0.10 * B.welle(t, 0.4)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        g.kopf.rotation_euler.x -= 0.22
        B.faust(g, t, 0, 1)
        B.arm(g, 1, (0.0, -1.0, 0.45 + 0.2 * B.welle(t, 2.6)))
        B.bruellen(g, t, 0.9)
        B.huepfen(g, t, 2.3, 0.35)
    return Szene(*kam(0, -7.2, 3.9, 1.50, 34), posieren, 2.6)


def _riese(art):
    D.tag(seed=52)
    D.hausreihe(y=13.0, seed=16)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)
    _kirche(-3.3, 16.5)
    s = 4.6 if art == "gans" else 3.0
    e = _Gegner(art, (0.9, 17.0, 0), -0.12, s)
    if e.gans:
        X.zylinder(e.f.kopf, (0, 0.02, 0.24), 0.36)
    g = G.bauen(pos=(-0.9, 3.2, 0), tun="lurking", drehung=PI - 1.25)
    zu = [P("nachbar", 0, 6.5, 0, "schreck"), P("nachbarin", 0, 7.6, 0, "schreck")]
    BE = 2.0

    def posieren(t):
        e.null(t)
        # Waechst in drei Rucken hinter den Haeusern hoch
        ruck = sum(B.weich(t, a, a + 0.13) for a in (0.25, 0.65, 1.05)) / 3
        e.w.scale = [q * (0.30 + 0.70 * ruck) for q in e.w.scale]
        w = B.weich(t, BE, BE + 0.35)
        stampf = math.exp(-((t * 1.1) % 1) * 7)
        e.w.location.z += 1.1 * abs(math.sin(PI * t * 1.1)) * (1 - w) * (t > 1.2)
        e.beugen((0.75 if e.gans else 1.0) * w)
        if e.gans:
            e.f.schauen(-0.3 * w, 0.30 * w)
            e.f.flattern(t, 0.35 * (1 - w), 2)
        else:
            e.wild(t, 1 - w)
            B.glotzen(e.f, w)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        g.kopf.rotation_euler.x -= 0.38
        B.arm(g, 0, (0.25, -0.9, 0.9), (0.1, -0.5, 1.0))
        B.faust(g, t, 1, 1.0)
        B.bruellen(g, t, 1.0)
        B.huepfen(g, t, 2.4, 0.35)
        g.wurzel.location.z += 0.12 * stampf
        ruhe(zu, t)
        for i, f in enumerate(zu):
            f.wurzel.rotation_euler.z = (PI / 2, -PI / 2)[i]
            f.wurzel.location.x = (-5.0 + 3.4 * t, 5.5 - 3.6 * t)[i]
            B.gehen(f, t, 3.0, 1.1, 1.0, arme=(False, False))
            beide(f, (0.6, 0.0, 1.0), (0.3 * B.welle(t, 5, i), 0, 1.0))
            B.bruellen(f, t, 0.8)
    return Szene(*kam(0.1, -7.6, 2.3, 1.76, 27), posieren, 3.6, dict(waechst=0.25, beugt=BE))


def _reitet(art):
    D.tag(seed=53)
    D.hausreihe(seed=18)
    s = 1.75 if art == "gans" else 1.0
    e = _Gegner(art, (-0.4, 4.4, 0), 1.42, s)
    g = G.bauen(pos=(0, 0, 0), tun="lurking", drehung=0)
    f0 = e.w.scale.x
    g.wurzel.parent = e.w
    g.wurzel.location = (0, 0.28, 1.36 - 0.62) if e.gans else (0, 0.0, 4.15 - 1.3)
    g.wurzel.scale = [q / f0 * (1.0 if e.gans else 0.9) for q in g.wurzel.scale]
    g.grundstellung()
    zs = g.wurzel.scale.z
    g.wurzel.location.z = (1.38 if e.gans else 4.2) - 1.30 * zs
    if e.gans:
        g.wurzel.location.y = 0.50
    g.wurzel.rotation_euler.z = -0.75            # Gesicht zur Kamera
    g.grundstellung()
    WI = 2.3

    def posieren(t):
        r = t - WI
        e.null(t)
        an = 1 - B.weich(r, 0.1, 0.4)
        ph = t * 1.7 * math.tau
        e.w.location.z += 0.9 * max(0, math.sin(ph)) * an
        e.w.rotation_euler.x += 0.26 * math.cos(ph) * an
        e.w.rotation_euler.z += 0.35 * B.welle(t, 0.8) * an
        e.w.rotation_euler.y += 0.10 * B.welle(t, 0.85) * an
        if e.gans:
            e.f.flattern(t, 0.9 * an, 5)
            e.f.schnabel(0.7 * an)
            e.f.schauen(-0.5 * B.weich(r, 0.5, 0.7))
        else:
            e.wild(t, an)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        for i in (0, 1):
            g.hueften[i].rotation_euler.x += -0.9 if g.hueften[i].rotation_euler.x <= 0 else 0.9
            g.hueften[i].rotation_euler.y += (1, -1)[i] * 0.75
        g.wurzel.rotation_euler.x -= 0.25 * math.cos(ph - 0.6) * an
        B.arm(g, 0, (0.2, -0.9, -0.25))
        B.arm(g, 1, (0.5, 0.1, 1.0), (0.35 * B.welle(t, 3.4), 0, 1.0))
        B.bruellen(g, t, 1.0)
        B.glotzen(g, 0.5)
        if r > 0:
            g.wurzel.location.z += (6.5 * r) / f0
            g.wurzel.location.y -= 2.0 * r / f0
            _trudeln(g, 7 * r)
            beide(g, (1, 0, 0.5))
    return Szene(*kam(0, -7.6, 4.3, 1.50, 34), posieren, 3.2, dict(wirft=WI))


def _verschluckt(art):
    D.tag(seed=54)
    D.hausreihe(seed=20)
    s = 2.0 if art == "gans" else 1.25
    e = _Gegner(art, (0.9, 4.6, 0), -0.85, s)
    g = G.bauen(pos=(-1.55, 3.0, 0), tun="lurking", drehung=0.9)
    # Nur Beine, die aus dem Schnabel ragen
    b = F.leer("gusbeine")
    je = []
    for sx in (-1, 1):
        h = F.leer("gusbein", (sx * 0.27, 0, 0), b)
        F.klotz("gushose", (0, 0, 0.60), (0.22, 0.24, 0.62), G.AUSSEHEN["hose"], bevel=0.05, eltern=h)
        F.klotz("gusschuh", (0, -0.10, 1.32), (0.24, 0.36, 0.12), (0.16, 0.13, 0.12, 1), bevel=0.04, eltern=h)
        je.append(h)
    F.klotz("gusbauch", (0, 0, -0.10), (0.52, 0.34, 0.22), G.AUSSEHEN["hemd"], bevel=0.06, eltern=b)
    c = gans.WEISS if e.gans else S.STREITER[art]["farben"][0] if art in S.STREITER else F.HAUT["hell"]
    beule = F.kugel("beule", (0, 0, 0), 0.25, c, 3, e.f.hals if e.gans else e.w)
    boxen = [F.kugel("boxer", ((0.42, (-0.25, 0.15, 0.45)[i], (1.05, 0.80, 1.15)[i]) if e.gans else (0.55, 0, 1.6 + 0.4 * i)), 0.20, c, 3, e.w) for i in range(3)]
    PA, SL, SP = 0.5, 1.6, 2.7

    def posieren(t):
        e.null(t)
        pa, sl, r = B.weich(t, PA - 0.2, PA), t - SL, t - SP
        e.beugen(0.85 * pa * (1 - B.weich(t, PA + 0.15, PA + 0.4)))
        steckt = t >= PA and sl < 0.15
        e.maul(t, an_aus(t, PA - 0.35, SL, 0.1) + B.weich(r, -0.1, 0) * (1 - B.weich(r, 0.5, 0.7)))
        if e.gans:
            hoch = an_aus(t, PA + 0.15, SL + 0.3, 0.25)
            e.f.kopf.rotation_euler.x -= 0.85 * hoch
            e.f.flattern(t, 0.5 * steckt + 0.8 * (-0.2 < r < 0.5), 5)
            e.f.schauen(0.85 * an_aus(t, SL + 0.35, SP - 0.25), 0)
        else:
            e.f.kopf.rotation_euler.x -= 0.5 * an_aus(t, PA + 0.15, SL + 0.3, 0.25)
        # Beule rutscht, dann boxt der Bauch von innen
        k = B.weich(sl, 0.1, 0.6)
        an = 0.1 < sl and r < 0
        beule.hide_render = beule.hide_viewport = not an
        beule.location = (0, -0.05, 0.85 - 0.95 * k) if e.gans else (0, -0.35, 3.0 - 1.2 * k)
        beule.scale = [1.0 + 0.12 * B.welle(t, 6)] * 3
        # Im Bauch: Gus boxt von innen gegen die Wand
        for i, q in enumerate(boxen):
            p_ = max(0.0, B.welle(t, 2.6, i * 2.1)) * (an and sl > 0.6)
            q.hide_render = q.hide_viewport = p_ < 0.1
            q.scale = (0.4 + 0.9 * p_, 1, 1)
        if an and sl > 0.6:
            e.w.scale.x *= 1 + 0.10 * B.welle(t, 5)
            e.w.scale.z *= 1 - 0.05 * B.welle(t, 5)
            e.w.location.x += 0.08 * B.welle(t, 7)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        _zeigen(g.wurzel, t < PA or r > 0)
        if t < PA:
            B.arm(g, 1, (0.0, -1.0, 0.1 + 0.2 * B.welle(t, 3)))
            B.bruellen(g, t, 1)
            B.huepfen(g, t, 2.4, 0.3)
        elif r > 0:
            p = e.kopfort((0, -0.6, 0))
            a = min(1.3, r / 0.55)
            g.wurzel.rotation_euler = (0.25, 2.2 * math.tau * r * (r < 0.9) , 0)
            mitte = p.lerp(B.Vector((-0.5, -2.6, 3.6)), a) + B.Vector((0, 0, 1.4 * math.sin(PI * min(1, a))))
            g.wurzel.location = mitte - g.wurzel.rotation_euler.to_matrix() @ B.Vector((0, 0, 2.3))
            beide(g, (0.9, -0.3, 0.6))
            B.bruellen(g, t, 1)
            B.glotzen(g, 1)
        _zeigen(b, steckt)
        if steckt:
            bpy.context.view_layer.update()
            m = e.f.kopf.matrix_world
            b.location = m @ B.Vector((0, -0.55 if e.gans else -0.75, 0.02 if e.gans else -0.15))
            ri = (m.to_3x3() @ B.Vector((0, -1, 0.35))).normalized()
            b.rotation_euler = B.Vector((0, 0, 1)).rotation_difference(ri).to_euler()
            s_ = 1.25 * (1 - 0.9 * B.weich(sl, 0, 0.15))
            b.scale = (s_,) * 3
            for i, h in enumerate(je):
                h.rotation_euler.x = 0.55 * B.welle(t, 3.5, i * PI)
                h.rotation_euler.y = (-1, 1)[i] * 0.18
    return Szene(*kam(-0.1, -7.2, 4.2, 1.50, 35), posieren, 3.6, dict(packt=PA, schluckt=SL, spuckt=SP))


def _ohne_tisch():
    KU.raum()
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("tisch", "tischbein", "laeufer"):
            bpy.data.objects.remove(o)


def foto():
    """Gus als laminiertes Foto: (Halter, Figur). Hoehe 3.9, Boden bei 0."""
    pl = F.leer("foto")
    flach = G.bauen(pos=(0, 0, 0), tun="lurking", drehung=0)
    flach.wurzel.parent = pl
    flach.wurzel.scale.y *= 0.05
    flach.grundstellung()
    F.klotz("folie", (0, 0.12, 1.90), (1.18, 0.02, 1.98), (0.78, 0.92, 1.0, 1), bevel=0.04, eltern=pl)
    F.klotz("papier", (0, 0.09, 1.90), (1.04, 0.02, 1.84), (0.99, 0.90, 0.60, 1), bevel=0, eltern=pl)
    return pl, flach


def _laminiert(art):
    _ohne_tisch()
    blau, hell = (0.22, 0.46, 0.86, 1), (0.84, 0.88, 0.95, 1)
    F.klotz("geraet", (0, 4.6, 2.3), (1.15, 1.25, 2.3), hell, bevel=0.14)
    F.klotz("geraetband", (0, 3.32, 3.75), (1.0, 0.04, 0.34), blau, bevel=0.04)
    formen.text("LAMINATOR", (0, 3.26, 3.75), 0.34, (1, 1, 1, 1))
    for i, c in enumerate(((0.92, 0.20, 0.24, 1), (0.98, 0.78, 0.20, 1), (0.28, 0.78, 0.40, 1))):
        F.kugel("geraetknopf", (-0.5 + 0.5 * i, 3.34, 3.05), 0.15, c, 3).scale.y = 0.5
    for sx in (-1, 1):
        F.klotz("schlitz", (sx * 1.14, 4.6, 2.0), (0.04, 0.9, 1.9), (0.10, 0.11, 0.15, 1), bevel=0.02)
    for sx in (-1, 1):
        F.klotz("rollband", (sx * 3.0, 4.6, 0.12), (1.85, 0.9, 0.12), (0.24, 0.26, 0.32, 1), bevel=0.04)
    e = _Gegner(art, (0, 4.5, 4.6), 0, 0.72 if art == "gans" else 0.50)
    g = G.bauen(pos=(-3.4, 4.6, 0.24), tun="lurking", drehung=0.25)
    pl, flach = foto()
    RA = 1.5
    dampf = KU.staub((1.3, 4.6, 4.2), n=5, seed=9)

    def posieren(t):
        r = t - RA
        arbeit = an_aus(t, 0.75, RA + 0.6, 0.1)
        e.null(t)
        e.w.location.z += 0.10 * abs(B.welle(t, 7)) * arbeit
        if e.gans:
            e.f.schauen(-0.8 * (1 - B.weich(t, 0.8, 1.1)) + 0.8 * B.weich(r, 0.3, 0.6))
            e.f.flattern(t, 0.4 * arbeit, 6)
        else:
            e.wild(t, arbeit)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        a = t / 0.95
        g.wurzel.location.x = B.misch(-3.0, 0.0, min(1, a))
        g.wurzel.location.y = 5.0
        B.bruellen(g, t, 1)
        beide(g, (0.8, -0.4, 0.5 + 0.4 * B.welle(t, 4)), (0.3, -0.3, 1))
        B.glotzen(g, 0.7)
        g.wurzel.rotation_euler.z += 0.15 * B.welle(t, 5)
        _zeigen(g.wurzel, a < 1)
        flach.zuruecksetzen()
        _zeigen(pl, r > 0)
        w = B.weich(r, 0.0, 0.55)
        vor = B.weich(r, 0.65, 0.95)
        pl.location = (B.misch(0.0, 2.35, w) - 2.0 * vor, 4.6 - 2.9 * vor, 0.3 + 0.15 * abs(B.welle(t, 3)) * vor)
        pl.rotation_euler = (0.06 * B.welle(t, 1.2) * vor, 0.12 * B.welle(t, 1.6) * vor, 0.30 * B.welle(t, 0.9) * vor)
        B.bruellen(flach, t, 1)
        B.arm(flach, 1, (0.75, 0, 0.35), (0.25 * B.welle(t, 3), 0, 1.0))
        B.arm(flach, 0, (0.75, 0, -0.6), (-0.6, 0, -0.5))
        dampf(r)
    return Szene(*kam(0, -6.6, 4.2, 1.49, 35), posieren, 3.6, dict(raus=RA))


def _thron(art, sieger):
    _ohne_tisch()
    gold, samt = (0.98, 0.76, 0.22, 1), (0.82, 0.12, 0.22, 1)
    x = -1.15
    F.klotz("thronsitz", (x, 5.0, 0.98), (0.85, 0.62, 0.14), samt, bevel=0.07)
    F.klotz("thronfuss", (x, 5.0, 0.44), (0.90, 0.66, 0.42), gold, bevel=0.05)
    F.klotz("thronlehne", (x, 5.75, 2.9), (0.95, 0.10, 2.1), gold, bevel=0.06)
    F.klotz("thronpolster", (x, 5.63, 2.9), (0.76, 0.06, 1.85), samt, bevel=0.06)
    for i in range(3):
        F.klotz("krone", (x + (i - 1) * 0.66, 5.75, 5.2 + (0.2 if i == 1 else 0)), (0.18, 0.10, 0.30), gold, bevel=0.05)
    F.klotz("eimer", (1.65, 4.6, 0.36), (0.45, 0.45, 0.36), (0.42, 0.62, 0.86, 1), bevel=0.10)
    oben, unten = (x, 4.75), (1.65, 4.45)
    gw = sieger == "gus"
    go, eo = (oben, unten) if gw else (unten, oben)
    g = G.bauen(pos=(*go, 0), tun="lurking", drehung=0.10 if gw else -0.35)
    sitz = 1.12 if gw else 0.72
    esitz = 0.72 if gw else 1.12
    e = _Gegner(art, (*eo, esitz - (0.35 if gw else 0.0) if art == "gans" else 0), -0.35 if gw else 0.10, 0.8 if art != "gans" else 0.95)
    te_ = _teller(0.75)
    te_.location = (-1.0, 3.0, 1.5)
    F.klotz("tischchen", (-1.0, 3.0, 0.72), (0.75, 0.5, 0.72), R.HOLZ_HELL, bevel=0.06)

    def posieren(t):
        g.zuruecksetzen()
        B.sitzen(g, sitz)
        B.leben(g, t, 0.3)
        e.null(t)
        if not e.gans:
            B.sitzen(e.f, esitz)
        if gw:
            B.verschraenken(g, 1 - an_aus(t, 1.0, 2.2))
            B.arm(g, 1, (0.0, -1.0, 0.1 + 0.2 * B.welle(t, 2.6)), w=an_aus(t, 1.0, 2.2))
            B.bruellen(g, t, 0.9 * an_aus(t, 0.9, 2.3))
            g.wurzel.location.z += 0.12 * abs(B.welle(t, 2.2)) * an_aus(t, 1.0, 2.2)
            if e.gans:
                e.f.schauen(0.35 * B.weich(t, 1.6, 2.0))
            else:
                e.f.kopf.rotation_euler.x += 0.25
        else:
            beide(g, (0.3, -0.6, -0.7), (-0.5, -0.5, 0.6))
            blick(g, -1.1, 4.7, 0.9 * B.weich(t, 0.5, 0.7))
            B.bruellen(g, t, 0.8 * B.weich(t, 0.7, 0.9))
            if e.gans:
                e.f.beugen(0.35 * an_aus(t, 1.3, 2.0))
    return Szene(*kam(0.2, -6.0, 4.0, 1.49, 35), posieren, 3.0)


def _strahlen():
    """Comicstrahlen hinter Gus, drehen sich. Gibt den Halter zurueck."""
    S._leer(D.TAGLICHT)
    D.sonne()
    F.klotz("strahlenwand", (0, 12.3, 4), (16, 0.1, 16), (1.0, 0.80, 0.16, 1), bevel=0, glut=0.35)
    h = F.leer("strahlen", (0, 12.0, 3.6))
    for i in range(12):
        a = i * math.tau / 12
        v = [(0, 0), (16 * math.cos(a), 16 * math.sin(a)), (16 * math.cos(a + 0.26), 16 * math.sin(a + 0.26))]
        o = formen.prisma("strahl", v, 0, 0.05, (0.98, 0.42, 0.14, 1), h, 0)
        o.rotation_euler.x = PI / 2
    F.klotz("podest", (0, 4, -0.15), (30, 9, 0.15), (0.90, 0.34, 0.20, 1), bevel=0)
    return h


def _vorstellung(helm=False):
    h = _strahlen()
    g = G.bauen(pos=(0, 3.4, 0), tun="lurking", drehung=0)
    if not helm:
        gn = F.leer("name", (0, 4.9, 6.1))
        formen.text("GUS", (0, 0, 0), 2.0, (1, 1, 1, 1), gn)
        formen.text("GUS", (0.10, 0.12, -0.10), 2.0, (0.16, 0.10, 0.20, 1), gn)
    staub = KU.staub((0, 3.2, 0.2), n=8, seed=4)
    he = _helm(g)
    LA = 0.3

    def posieren(t):
        h.rotation_euler.y = 0.22 * t
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        if helm:
            w = B.weich(t, 0.3, 1.5)
            he.location.z = 0.34 + 1.35 * (1 - w)
            he.rotation_euler.y = 0.10 * B.welle(t, 1) * (1 - w)
            an = 1 - B.weich(t, 1.6, 1.8)
            beide(g, (0.62, -0.20, 1.0), (-0.25, -0.05, 1.0), an)
            # Ab "los" stampft er los, wird immer groesser
            z = max(0.0, t - 1.9)
            B.gehen(g, t, 2.4, min(1, z * 4), 1.0)
            g.wurzel.location.y -= 3.2 * z
            B.bruellen(g, t, min(1, z * 3))
            staub(-1)
            return
        r = t - LA
        g.wurzel.location.z += 9.0 * (1 - min(1, t / LA)) ** 1
        d = math.exp(-max(0, r) * 9) * (r > 0)
        g.wurzel.scale.z *= 1 - 0.35 * d
        g.wurzel.scale.x *= 1 + 0.25 * d
        staub(r)
        B.verschraenken(g, B.weich(r, 0.15, 0.3))
        g.wurzel.rotation_euler.z += 0.0
        # Fuss tippt genervt
        g.hueften[1].rotation_euler.x += 0.14 * abs(B.welle(t, 1.6)) * (r > 0.4)
        k = B.weich(r, 0.15, 0.30)
        gn.location.z = 6.1 + 6 * (1 - k)
        gn.scale = [1 + 0.25 * math.exp(-max(0, r - 0.30) * 10) * (r > 0.30)] * 3
        gn.rotation_euler.y = 0.05 * math.exp(-max(0, r - 0.3) * 4) * math.sin(r * 30)
    if helm:
        return Szene(*kam(0, -4.0, 3.8, 1.55, 36), posieren, 3.0, dict(auf=1.5, los=1.9))
    for o in he.children_recursive:
        o.hide_render = o.hide_viewport = True
    return Szene(*kam(0, -5.0, 3.1, 1.66, 34), posieren, 3.0, dict(landet=LA, name=LA + 0.3))


def _helm(g):
    c = (0.20, 0.50, 0.92, 1)
    h = F.leer("helm", (0, 0, 0.34), g.kopf)
    h.scale = (1.12, 1.12, 1.25)
    t = [F.klotz("helmschale", (0, 0.02, 0.20), (0.74, 0.74, 0.30), c, bevel=0.22, seg=4, eltern=h),
         F.klotz("helmrand", (0, -0.06, -0.04), (0.82, 0.84, 0.05), c, bevel=0.03, eltern=h),
         F.klotz("helmstreif", (0, 0.02, 0.24), (0.13, 0.76, 0.29), (1, 1, 1, 1), bevel=0.05, eltern=h)]
    return h


def _humpelt(art):
    """Zerrupft: Pflaster, Federn, Teller unter dem Arm."""
    D.tag(seed=56)
    D.hausreihe(seed=12)
    g = G.bauen(pos=(0, 3.0, 0), tun="lurking", drehung=0.75)
    pf = (0.98, 0.84, 0.66, 1)
    for d in (0.7, -0.7):
        F.klotz("pflaster", (0.30, -0.63, 0.40), (0.20, 0.02, 0.06), pf, bevel=0.01, eltern=g.kopf, rot=(0, d, 0))
    for i in range(5):
        F.klotz("feder", ((-0.5, 0.45, 0.1, -0.2, 0.55)[i], -0.1, 0.66 + 0.05 * (i % 2)), (0.05, 0.015, 0.20), (1, 1, 1, 1), bevel=0.01, eltern=g.kopf, rot=(0, (-0.6, 0.5, 0.1, -0.2, 0.9)[i], 0))
    te_ = _teller(0.75)
    te_.parent = g.ellenbogen[1]
    te_.location, te_.rotation_euler = (0.0, -0.30, -0.80), (-1.45, 0, 0)

    def posieren(t):
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        a = B.weich(t, 0.0, 1.7)
        g.wurzel.location.x = -3.6 + 3.5 * min(1, t / 1.7)
        ph = (t * 1.5) % 1
        geht = 1 - B.weich(t, 1.6, 1.8)
        B.gehen(g, t, 1.5, 0.7 * geht, 0, arme=(False, False))
        g.wurzel.rotation_euler.y += 0.20 * (1 if ph < 0.5 else -0.2) * geht
        g.wurzel.rotation_euler.z -= 0.75 * B.weich(t, 1.7, 1.9)
        B.arm(g, 1, (0.30, -0.6, -0.75), (-0.10, -1.0, 0.10))
        B.arm(g, 0, (0.45, -0.1, -1), (-0.3, -0.5, -0.2), geht)
        B.glotzen(g, 0.35 * B.weich(t, 1.9, 2.0))
    return Szene(*kam(0, -5.2, 3.8, 1.49, 35), posieren, 2.8, dict(steht=1.8))


def _schiebt(art):
    """Gus drueckt mit aller Kraft, die Fuesse rutschen, der Gegner steht wie
    ein Haus und erzaehlt."""
    D.tag(seed=58)
    D.hausreihe(seed=15)
    e = _Gegner(art, (1.15, 3.2, 0), -0.45, 1.0)
    g = G.bauen(pos=(-1.15, 3.2, 0), tun="lurking", drehung=1.25)
    spur = [F.klotz("rutschspur", (-1.9 + 0.12 * i, 3.2 + (-1) ** i * 0.25, 0.02), (0.30, 0.05, 0.01), (0.35, 0.30, 0.28, 1), bevel=0) for i in range(6)]

    def posieren(t):
        e.null(t)
        if not e.gans:
            B.reden(e.f, t, 0.8)
            B.arm(e.f, 1, (0.4, -0.6, -0.5), (0.2, -0.7, 0.5 + 0.3 * B.welle(t, 1.4)))
            e.f.kopf.rotation_euler.x += 0.06 * B.welle(t, 0.9)
        g.zuruecksetzen()
        B.leben(g, t, 0.3)
        g.wurzel.location.x += -0.35 + 0.05 * B.welle(t, 6)
        g.wurzel.rotation_euler.x += 0.62
        B.gehen(g, t, 3.4, 0.9, 1.0, arme=(False, False))
        g.wurzel.location.z += 0.05
        beide(g, (-0.05, -1.0, 0.75 + 0.1 * B.welle(t, 6)))
        g.kopf.rotation_euler.x -= 0.45
        B.bruellen(g, t, 0.85)
        B.glotzen(g, 0.4)
    return Szene(*kam(0, -5.8, 3.7, 1.49, 35), posieren, 2.6)


def _flucht(art):
    """Gus rennt, der Gegner immer direkt dahinter. Bei "zurueck" kommen beide
    von rechts wieder."""
    D.tag(seed=59)
    D.hausreihe(seed=17)
    g = G.bauen(pos=(0, 3.4, 0), tun="lurking", drehung=0.95)
    e = _Gegner(art, (0, 3.5, 0), 1.0, 1.0)
    Z = 1.7

    def posieren(t):
        g.zuruecksetzen()
        e.null(t)
        ri = 1 if t < Z else -1
        r = t if t < Z else t - Z
        a = (-4.0 + 5.2 * r) * ri
        g.wurzel.location.x = a + 1.15 * ri
        e.w.location.x = a - 1.15 * ri
        for w in (g.wurzel, e.w):
            w.rotation_euler.z *= ri
        B.gehen(g, t, 3.8, 1.25, 1.0, arme=(False, False))
        g.wurzel.location.z += 0.25 * abs(B.welle(t, 3.8))
        g.wurzel.rotation_euler.x += 0.18
        beide(g, (0.7, 0.3, 0.9 + 0.3 * B.welle(t, 5)), (0.3, 0, 1.0))
        B.bruellen(g, t, 0.9)
        B.glotzen(g, 0.8)
        e.laufen(t, 4.2)
        if not e.gans:
            e.w.location.z += 0.18 * abs(B.welle(t, 4.2))
            e.w.rotation_euler.x += 0.14
            B.arm(e.f, 1, (0.1, -0.9, 0.1), (-0.05, -1.0, 0.35 + 0.15 * B.welle(t, 2)))
            B.reden(e.f, t, 0.9)
    return Szene(*kam(0, -7.0, 3.8, 1.49, 35), posieren, 3.4, dict(zurueck=Z))


MIT_HELM = ("platzt", "schiebt", "flucht", "tauziehen", "jagd", "riese", "auge", "reitet", "verschluckt")


def gusgegen(aktion="platzt", gegner="gans", helm=True, waffe=None):
    if aktion in ("gewinnt", "verliert"):
        return _thron(gegner, "gus" if aktion == "gewinnt" else "gegner")
    sz = dict(platzt=lambda a: _platzt(a, waffe), schiebt=_schiebt, flucht=_flucht, tauziehen=_tauziehen, jagd=_jagd, riese=_riese, reitet=_reitet, verschluckt=_verschluckt,
              laminiert=_laminiert, auge=_auge, humpelt=_humpelt, vorstellung=lambda a: _vorstellung(),
              helm=lambda a: _vorstellung(True))[aktion](gegner)
    if helm and aktion in MIT_HELM:
        _helm(F.ALLE["gus"])
    return sz


gusgegen.__doc__ = __doc__
