"""Folge 3, neue Fassung: Oma geht nicht, Gus legt sich mit ihr an."""
from regie import *
import formen, kueche as KU, gegner, gusgegen as GG


def _nahlicht():
    D.tag(seed=61)
    D.hausreihe(seed=15)


def _haelt():
    """Papa will winken, drei Haende halten ihn fest."""
    KU.raum()
    p = P("papa", -6.2, 4.6, 0, "froh")
    m = P("mom", -4.75, 4.9, -0.7, "schreck")
    s = P("schwester", -7.75, 4.5, 0.8, "schreck")
    o = P("nachbar", -6.9, 6.6, 0.1, "schreck")

    def posieren(t):
        ruhe([p, m, s, o], t)
        z = 0.20 * B.welle(t, 2.4)
        B.arm(p, 1, (0.65, -0.35, 0.45 + z), (0.15, -0.2, 1.0))
        B.reden(p, t, 0.4)
        h = hand(p, 1)
        for f in (m, s, o):
            B.arm_zu(f, 0, h)
            B.arm_zu(f, 1, h)
            B.glotzen(f, 0.5)
            f.wurzel.location.x += 0.05 * B.welle(t, 9, f.wurzel.location.x)
            f.wurzel.location.z += 0.10 * max(0, B.welle(t, 2.4))
    return Szene(*kam(-6.2, -3.4, 3.7, 1.50, 35), posieren, 2.6)


def _omatisch():
    KU.raum()
    d = KU.tafelrunde(extra="echt", erzaehler=False)
    d["erzaehler"] = None
    o = P("oma", KU.PLATZ["thron"], 4.8, 0, "froh")

    def posieren(t):
        KU._sitzen(d, t)
        o.zuruecksetzen()
        B.sitzen(o, 0.86)
        B.leben(o, t, 0.5)
        B.reden(o, t, 0.9)
        B.arm(o, 0, (0.3, -0.7, -0.5), (0.2, -0.7, 0.6 + 0.3 * B.welle(t, 1.5)))
        for n in ("papa", "schwester", "mom"):
            blick(d[n], 0.25, 4.0, 0.7)
        B.kopf_drehen(d["papa"], 0, 0.20 * B.welle(t, 1.6))
    return Szene(*kam(-0.3, -6.9, 4.2, 1.45, 36), posieren, 2.6)


def _tuerbild(aktion):
    angel = KU.raum()
    TX = KU.TX
    o = P("oma", TX + 0.1, 7.0, PI, "froh")
    p = P("papa", -4.7, 5.9, -0.75, "froh")
    b = ka = None
    neun = aktion != "tschuess"
    if neun:
        leute.bart(p, 1.9, (0.13, 0.12, 0.13, 1))
        for x, z, rot in ((-5.75, 4.75, 0.7), (-8.3, 4.7, -0.7), (-8.3, 0.5, 0.8)):
            for i in range(6):
                F.klotz("spinnweb", (x + (0.10 * i) * (1 if rot < 0 else -1), 8.2, z - i * 0.16), (0.50 - i * 0.07, 0.008, 0.014), (1, 1, 1, 1), bevel=0, rot=(0, rot, 0))
    if aktion in ("pizza", "umfallen"):
        b = leute.pizzabote(pos=(-5.95, 7.4, 0), drehung=-0.1, ausdruck="platt")
        leute.bart(b, 0.45, (0.12, 0.10, 0.10, 1))
        ka = F.klotz("pizzakarton", (0, -1.0, 2.05), (0.52, 0.50, 0.07), (0.96, 0.90, 0.78, 1), bevel=0.02, eltern=b.wurzel)
    DOCH, UM = 1.1, 0.5

    def posieren(t):
        angel.rotation_euler.z = -1.95
        ruhe([o, p] + ([b] if b else []), t)
        if aktion == "tschuess":
            w = B.weich(t, DOCH, DOCH + 0.5)
            o.wurzel.rotation_euler.z = PI + (0.75 - PI) * w
            B.glotzen(p, B.weich(t, DOCH + 0.3, DOCH + 0.4))
            B.arm(p, 0, (0.8, -0.3, 0.3), (0.25 + 0.5 * B.welle(t, 2.2), -0.1, 1.0), 1 - B.weich(t, DOCH + 0.5, DOCH + 0.9))
            B.arm(o, 1, (0.35, -0.6, 0.3), (0.0, -0.3, 1.0), w)
            return
        o.wurzel.rotation_euler.z = 0.75
        if aktion == "umfallen":
            for o_ in o.wurzel.children_recursive:
                o_.hide_render = o_.hide_viewport = True
            for i, f in enumerate((p, b)):
                a = min(1.0, max(0.0, (t - UM - 0.2 * i) / 0.45))
                B.umfallen(f, a * a)
                B.glotzen(f, 0.5)
            return
        B.reden(o, t, 1.0)
        B.arm(o, 0, (0.4, -0.7, -0.3), (0.2, -0.6, 0.6 + 0.4 * B.welle(t, 1.5)))
        for q in p.augen:
            q.scale.z *= 0.6
        p.kopf.rotation_euler.x += 0.10 + 0.14 * max(0.0, B.welle(t, 0.8))
        if b:
            for i in (0, 1):
                B.arm(b, i, (0.10, -0.75, -0.65), (-0.05, -1.0, 0.0))
            b.kopf.rotation_euler.x += 0.18 * max(0.0, B.welle(t, 0.9, 1))
    return Szene(*(kam(-5.6, -4.6, 5.0, 1.33, 33) if aktion == "umfallen" else kam(-6.0, -3.6, 3.6, 1.50, 35)), posieren, 2.8, dict(doch=DOCH) if aktion == "tschuess" else dict(um=UM) if aktion == "umfallen" else None)


def kueche3(aktion="haelt"):
    """haelt     Papa will winken, drei Leute halten seinen Arm fest
    omatisch  Oma redet am Tisch, alle hoeren hoeflich zu (grandma)
    tschuess  Papa winkt (dad), Oma geht, bei "doch" dreht sie sich um
              (grandma)
    neuntage  beide in der Tuer, Papa mit langem Bart, Spinnweben
    pizza     dazu der Pizzabote
    umfallen  Oma ist weg, bei "um" kippen Papa und Pizzabote um"""
    return {"haelt": _haelt, "omatisch": _omatisch}.get(aktion, lambda: _tuerbild(aktion))()


def wange():
    """Nah: Oma taetschelt Gus bei "klaps" die Wange (grandma, gus)."""
    _nahlicht()
    g = G.bauen(pos=(-0.85, 3.2, 0), tun="lurking", drehung=0.25)
    o = P("oma", 1.25, 3.4, -0.75, "froh")
    GG._helm(g)
    KL = 0.5

    def posieren(t):
        g.zuruecksetzen()
        o.zuruecksetzen()
        B.leben(g, t, 0.3)
        B.leben(o, t, 1.2)
        k = max(0.0, B.welle(t, 1.9)) * (t > KL)
        bpy.context.view_layer.update()
        B.arm_zu(o, 0, g.kopf.matrix_world @ B.Vector((0.75 + 0.35 * (1 - k), -0.25, -0.1)))
        g.kopf.rotation_euler.y -= 0.20 * k
        g.kopf.rotation_euler.z -= 0.15 * k
        B.schielen(g, 0.7)
        o.kopf.rotation_euler.y += 0.12 * B.welle(t, 0.9)
    return Szene(*kam(0.2, -4.6, 3.7, 1.51, 36), posieren, 2.4, dict(klaps=KL))


def busbank():
    """Der Bus steht, Oma sitzt auf der Bank und redet, bei "setzt" laesst sich
    der Busfahrer neben ihr nieder, Gus tobt (gus)."""
    D.tag(seed=62)
    D.hausreihe(14.0, seed=5)
    gelb, glas = (0.98, 0.74, 0.16, 1), (0.66, 0.88, 0.98, 1)
    F.klotz("bus", (0.6, 8.0, 2.9), (5.2, 1.5, 2.2), gelb, bevel=0.22)
    F.klotz("busstreifen", (0.6, 6.48, 1.5), (5.21, 0.03, 0.14), (0.9, 0.28, 0.28, 1), bevel=0)
    for i in range(5):
        F.klotz("busfenster", (-3.4 + i * 1.55, 6.48, 3.7), (0.62, 0.04, 0.66), glas, bevel=0.03)
    for x in (-3.0, 3.0):
        F.kugel("rad", (x, 6.6, 0.6), 0.6, (0.14, 0.14, 0.16, 1), 3).scale.y = 0.35
    F.klotz("bank", (0.5, 4.3, 0.95), (1.9, 0.45, 0.08), R.HOLZ_HELL, bevel=0.03)
    F.klotz("banklehne", (0.5, 4.75, 1.9), (1.9, 0.07, 0.40), R.HOLZ_HELL, bevel=0.03)
    for x in (-1.1, 2.1):
        F.klotz("bankbein", (x, 4.3, 0.45), (0.08, 0.38, 0.45), (0.3, 0.32, 0.38, 1), bevel=0.02)
    o = P("oma", -0.35, 4.3, 0.35, "froh")
    b = gegner.busfahrer(pos=(1.35, 4.3, 0), drehung=-0.35, ausdruck="froh")
    g = G.bauen(pos=(-2.1, 2.9, 0), tun="lurking", drehung=0.95)
    GG._helm(g)
    SE = 0.9

    def posieren(t):
        ruhe([o, b, g], t)
        B.sitzen(o, 1.02)
        B.reden(o, t, 0.9)
        B.arm(o, 1, (0.4, -0.7, -0.3), (0.2, -0.6, 0.6 + 0.4 * B.welle(t, 1.5)))
        w = B.weich(t, SE - 0.15, SE + 0.1)
        B.sitzen(b, 1.02, w)
        b.wurzel.location.x += 1.2 * (1 - B.weich(t, 0.0, SE - 0.2))
        B.gehen(b, t, 2.0, 1 - B.weich(t, SE - 0.35, SE - 0.2))
        b.wurzel.location.y -= 0.9 * (1 - w)
        blick(b, -0.4, 4.0, w)
        b.kopf.rotation_euler.x += 0.14 * max(0, B.welle(t, 1.0)) * w
        beide(b, (0.1, -0.6, -0.8), (-0.5, -0.9, 0.2), w)
        x = B.weich(t, SE, SE + 0.15)
        beide(g, (0.6, -0.5, 0.6), (-0.3, -0.1, 1.0), x)
        B.bruellen(g, t, x)
        B.huepfen(g, t, 2.3, 0.3, x)
    return Szene(*kam(0, -6.4, 4.0, 1.48, 35), posieren, 2.8, dict(setzt=SE))


def rakete(aktion="steht"):
    """steht  Oma ist auf die Rakete gebunden und redet (grandma), Gus drueckt
           bei "drueckt" auf den Zuender, es kommt nur ein Woelkchen (gus)
    neigt  bei "neigt" neigt sich die Rakete zu Oma und hoert ihr zu
    oma    Oma nah auf der Rakete (grandma)
    trick  Gus nah, bei "schmal" kneift er die Augen zu, bei "vor" beugt er
           sich verschwoererisch zu Oma (gus)"""
    D.tag(boden=False, seed=63)
    F.klotz("wiese", (0, 14, -0.1), (40, 30, 0.1), (0.46, 0.76, 0.34, 1), bevel=0)
    for i in range(9):
        F.kugel("busch", (-9 + i * 2.3, 15, 0.5), 1.2, (0.30, 0.62, 0.30, 1), 3)
    rk = F.leer("rakete", (0.75, 5.6, 0))
    w, rot = (0.96, 0.96, 0.98, 1), (0.92, 0.22, 0.24, 1)
    sch = formen.scheibe
    formen.prisma("raketenfuss", sch(0.95, 20), 0.55, 0.95, (0.42, 0.44, 0.52, 1), rk, 0.04)
    formen.prisma("raketenleib", sch(1.15, 20), 0.95, 5.6, w, rk, 0.06)
    formen.prisma("raketenband", sch(1.18, 20), 2.05, 2.35, rot, rk, 0.02)
    ko = F.leer("raketenkopf", (0, 0, 5.6), rk)
    for i in range(6):
        formen.prisma("raketenspitze", sch(1.15 * (1 - (i / 6.3) ** 1.6), 20), i * 0.36, (i + 1) * 0.36 + 0.02, rot, ko, 0.03)
    for sx in (-1, 1):
        F.klotz("flosse", (sx * 1.35, 0, 1.1), (0.45, 0.07, 0.75), rot, bevel=0.06, eltern=rk, rot=(0, -sx * 0.3, 0))
    au = []
    for sx in (-1, 1):
        au.append(F.klotz("raketenauge", (sx * 0.42, -1.12, 4.95), (0.27, 0.06, 0.30), (1, 1, 1, 1), bevel=0.05, eltern=rk))
        au.append(F.klotz("raketenpupille", (sx * 0.42, -1.19, 4.95), (0.12, 0.03, 0.14), (0.05, 0.05, 0.07, 1), bevel=0.03, eltern=rk))
    o = P("oma", 0, 0, 0, "froh")
    o.wurzel.parent = rk
    o.wurzel.location, o.wurzel.scale = (0, -1.55, 0.95), [0.80 * q for q in o.wurzel.scale]
    o.grundstellung()
    for z in (1.9, 2.5):
        F.klotz("seil", (0, -1.28, z), (0.80, 0.62, 0.07), (0.82, 0.62, 0.34, 1), bevel=0.03, eltern=rk)
    g = G.bauen(pos=(-1.75, 3.1, 0), tun="lurking", drehung=0.75)
    GG._helm(g)
    F.klotz("zuender", (-1.0, 2.0, 0.45), (0.42, 0.34, 0.45), rot, bevel=0.06)
    st = F.klotz("zuenderstange", (-1.0, 2.0, 1.25), (0.05, 0.05, 0.40), (0.2, 0.2, 0.24, 1), bevel=0.01)
    gr = F.klotz("zuendergriff", (-1.0, 2.0, 1.65), (0.36, 0.07, 0.07), (0.2, 0.2, 0.24, 1), bevel=0.02)
    puff = KU.staub((0.75, 4.9, 0.3), n=9, seed=3)
    DR, NE, SM, VO = 0.9, 0.5, 0.5, 1.2
    M = dict(steht=dict(drueckt=DR), neigt=dict(neigt=NE), trick=dict(schmal=SM, vor=VO)).get(aktion)

    def posieren(t):
        ruhe([o, g], t)
        B.reden(o, t, 0.9)
        beide(o, (0.15, -0.3, -1.0), (-0.1, -0.7, -0.6))
        o.kopf.rotation_euler.y += 0.10 * B.welle(t, 0.9)
        d = 0.0
        if aktion == "steht":
            d = B.weich(t, DR - 0.1, DR)
            beide(g, (0.0, -0.9, -0.25 - 0.3 * d), (-0.2, -1.0, 0.1 - 0.5 * d))
            puff((t - DR) * 1.0)
            rk.location.z = 0.10 * abs(B.welle(t, 9)) * an_aus(t, DR, DR + 0.5)
            B.glotzen(g, 0.6 * B.weich(t, DR + 0.7, DR + 0.8))
            B.bruellen(g, t, 0.8 * B.weich(t, DR + 0.9, DR + 1.0))
        else:
            puff(-1)
        st.location.z, gr.location.z = 1.25 - 0.45 * d, 1.65 - 0.45 * d
        n = B.weich(t, NE, NE + 0.5) if aktion == "neigt" else 1.0 if aktion in ("oma", "trick") else 0.0
        ko.rotation_euler.x = 0.65 * n
        ko.location.y = -0.30 * n
        for i, q in enumerate(au):
            q.location.z = 4.95 - 0.10 * n - (0.10 * n if i % 2 else 0)
            q.scale.z = 1 - 0.25 * n if i % 2 == 0 else 1
        rk.rotation_euler.x = 0.04 * n + 0.05 * n * max(0, B.welle(t, 0.9))
        if aktion == "neigt":
            zucken(g, B.weich(t, NE + 0.5, NE + 0.7))
            blick(g, 0.7, 4, 0.5)
        if aktion == "trick":
            s = B.weich(t, SM, SM + 0.2)
            for q in g.augen:
                q.scale.z *= 1 - 0.55 * s * (1 - B.weich(t, VO, VO + 0.1))
            v = B.weich(t, VO, VO + 0.25)
            g.wurzel.location.x += 0.75 * v
            g.wurzel.rotation_euler.z -= 0.15 * v
            g.wurzel.rotation_euler.y += 0.20 * v
            B.arm(g, 1, (0.9, -0.2, 0.3), (-0.1, -0.1, 1.0), v)
            B.arm(g, 0, (0.3, -0.6, -0.7), (-0.5, -0.4, 1.0), s * (1 - v))
            blick(o, -1.2, 3.0, 0.8 * v, 0.1)
    k = dict(oma=kam(0.75, -1.2, 3.5, 1.53, 36), trick=kam(-0.5, -3.9, 3.5, 1.52, 35)).get(aktion, kam(0, -7.4, 4.3, 1.50, 35))
    return Szene(*k, posieren, 2.8, M)
