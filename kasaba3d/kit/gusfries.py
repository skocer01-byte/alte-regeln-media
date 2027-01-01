"""Folge 16: Fries Friday. Gus gegen die Fritteuse auf Huehnerbeinen."""
import random
from regie import *
import formen, party, zimmer, klasse, verkehr, geburtstag as GB, kueche as KU, gusgegen as GG

BLECH = (0.80, 0.85, 0.92, 1)
DUNKEL = (0.30, 0.34, 0.44, 1)
ROT = (0.92, 0.20, 0.20, 1)
OEL = (1.0, 0.70, 0.14, 1)
POMMES = ((1.0, 0.82, 0.30, 1), (0.98, 0.74, 0.20, 1), (1.0, 0.88, 0.42, 1))
KNUSPER = (0.80, 0.38, 0.07, 1)
KRUEMEL = ((0.56, 0.24, 0.04, 1), (0.98, 0.64, 0.20, 1))
KETCHUP = (0.86, 0.09, 0.06, 1)
HUHN = (1.0, 0.68, 0.14, 1)


def _zeigen(o, an):
    """Wie GG._zeigen, blendet aber auch einzelne Teile ohne Kinder aus."""
    GG._zeigen(o, an)
    if o.type != 'EMPTY':
        o.hide_render = o.hide_viewport = not an


# ------------------------------------------------------------ Requisiten
def pommes(s=1.0, n=11, seed=0, eltern=None, loc=(0, 0, 0), tuete=True):
    """Rote Tuete mit Pommes, Mitte ist der Griff."""
    rnd = random.Random(700 + seed)
    h = F.leer("pommestuete", loc, eltern)
    h.scale = (s,) * 3
    if tuete:
        F.klotz("tuete", (0, 0, 0), (0.30, 0.16, 0.28), ROT, bevel=0.03, eltern=h)
        F.klotz("tuetenstreif", (0, -0.165, 0), (0.09, 0.01, 0.27), (1, 1, 1, 1), bevel=0, eltern=h)
    for i in range(n):
        F.klotz("fritte", ((i / (n - 1) - 0.5) * 0.48, rnd.uniform(-0.08, 0.08), 0.34 + rnd.uniform(-0.05, 0.14)), (0.045, 0.045, 0.26),
                POMMES[i % 3], bevel=0.012, eltern=h, rot=(rnd.uniform(-0.15, 0.15), rnd.uniform(-0.25, 0.25), 0))
    return h


def haufen(loc, n=26, r=0.6, hoch=0.55, seed=0, eltern=None):
    rnd = random.Random(740 + seed)
    h = F.leer("pommeshaufen", loc, eltern)
    for i in range(n):
        k = i / n
        a, q = i * 2.4, r * (1 - k) * 0.9
        F.klotz("fritte", (q * math.cos(a), q * math.sin(a), 0.06 + hoch * k), (0.055, 0.055, 0.34), POMMES[i % 3], bevel=0.015, eltern=h,
                rot=(rnd.uniform(0.9, 1.6), 0, rnd.uniform(0, PI)))
    return h


def _huehnerbein(eltern, s=1.0):
    """Ursprung ist die Huefte, Fuss steht bei -1.30."""
    h = F.leer("huehnerbein", (0, 0, 0), eltern)
    h.scale = (s,) * 3
    F.kugel("federkeule", (0, 0, -0.10), 0.34, (1, 0.98, 0.92, 1), 3, h).scale.z = 0.9
    for i in range(5):
        a = i * math.tau / 5
        F.kugel("federkeule", (0.22 * math.cos(a), 0.22 * math.sin(a), -0.30), 0.16, (1, 0.98, 0.92, 1), 2, h)
    F.klotz("lauf", (0, 0, -0.78), (0.085, 0.085, 0.45), HUHN, bevel=0.03, eltern=h)
    for r in (-0.55, 0.0, 0.55):
        F.klotz("zehe", (0.30 * math.sin(r), -0.30 * math.cos(r), -1.24), (0.075, 0.32, 0.06), HUHN, bevel=0.03, eltern=h, rot=(0, 0, r))
        F.klotz("kralle", (0.64 * math.sin(r), -0.64 * math.cos(r), -1.25), (0.045, 0.07, 0.045), (0.36, 0.22, 0.14, 1), bevel=0.015, eltern=h, rot=(0, 0, r))
    F.klotz("zehe", (0, 0.22, -1.24), (0.065, 0.16, 0.055), HUHN, bevel=0.03, eltern=h)
    return h


def _korb(eltern=None, s=1.0, voll=True):
    """Frittierkorb, Stiel oben im Ursprung."""
    h = F.leer("frittierkorb", (0, 0, 0), eltern)
    h.scale = (s,) * 3
    c = (0.62, 0.66, 0.76, 1)
    F.klotz("korbstiel", (0, 0, -0.20), (0.05, 0.05, 0.30), (0.16, 0.16, 0.20, 1), bevel=0.02, eltern=h)
    for z in (-0.52, -0.78, -1.04):
        for sx in (-1, 1):
            F.klotz("korbdraht", (sx * 0.44, 0, z), (0.03, 0.34, 0.03), c, bevel=0.01, eltern=h)
            F.klotz("korbdraht", (0, sx * 0.34, z), (0.46, 0.03, 0.03), c, bevel=0.01, eltern=h)
    for i in range(5):
        for sy in (-1, 1):
            F.klotz("korbdraht", ((i - 2) * 0.21, sy * 0.34, -0.78), (0.022, 0.022, 0.27), c, bevel=0, eltern=h)
    F.klotz("korbboden", (0, 0, -1.06), (0.44, 0.33, 0.03), c, bevel=0.01, eltern=h)
    if voll:
        haufen((0, 0, -1.0), 16, 0.34, 0.62, 3, h)
    return h


def fritteuse(korb=True, **k):
    """Blechkasten voll Oel auf zwei Huehnerbeinen, ein Arm haelt den Korb."""
    def bau(w, kopf):
        t = [F.klotz("frittenkasten", (0, 0.05, 2.62), (1.10, 0.70, 1.28), BLECH, bevel=0.12, seg=4, eltern=w),
             F.klotz("frittenrand", (0, 0.05, 3.92), (1.20, 0.80, 0.11), DUNKEL, bevel=0.05, eltern=w),
             F.klotz("oel", (0, 0.05, 4.01), (1.04, 0.64, 0.04), OEL, bevel=0.02, eltern=w, glut=0.8),
             F.klotz("frittenblende", (0, -0.66, 1.72), (0.98, 0.03, 0.30), ROT, bevel=0.03, eltern=w),
             formen.text("FRIES", (-0.22, -0.71, 1.72), 0.40, (1, 1, 1, 1), w)]
        for sx in (-1, 1):
            t.append(F.klotz("frittengriff", (sx * 1.14, 0.05, 3.3), (0.07, 0.30, 0.07), DUNKEL, bevel=0.03, eltern=w))
        for i, x in enumerate((0.52, 0.80)):
            o = F.kugel("drehknopf", (x, -0.70, 1.72), 0.12, ((1, 1, 1, 1), (1.0, 0.82, 0.22, 1))[i], 3, w)
            o.scale.y = 0.4
            t.append(o)
        rnd = random.Random(12)
        for i in range(12):
            t.append(F.klotz("fritte", (rnd.uniform(-0.85, 0.85), rnd.uniform(-0.35, 0.45), 4.16), (0.06, 0.06, 0.30), POMMES[i % 3], bevel=0.015, eltern=w,
                             rot=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0)))
        for i in range(7):
            t.append(F.kugel("oelblase", (rnd.uniform(-0.85, 0.85), rnd.uniform(-0.45, 0.5), 4.06), rnd.uniform(0.09, 0.17), (1.0, 0.82, 0.30, 1), 2, w, glut=0.9))
        return t
    f = zimmer.moebelfigur("fritteuse", bau, BLECH, beine=False, **{"ausdruck": "wut", **k})
    for h in f.hueften:
        f.teile.extend(_huehnerbein(h, 1.0).children)
    if korb:
        f.korb = _korb(f.ellenbogen[1], 0.95)
        f.korb.location = (0, 0, -0.72)
    return f


def moewe(**k):
    """Freche Moewe mit Zornesbrauen, Fluegel statt Arme."""
    weiss, grau, gelb = (0.98, 0.98, 1.0, 1), (0.56, 0.62, 0.72, 1), (1.0, 0.66, 0.12, 1)

    def bau(w, kopf):
        t = [F.klotz("moewenbauch", (0, 0.10, 1.85), (0.72, 0.66, 0.78), weiss, bevel=0.28, seg=5, eltern=w),
             F.klotz("moewenkopf", (0, 0, 0), (0.70, 0.64, 0.60), weiss, bevel=0.24, seg=5, eltern=kopf),
             F.klotz("moewenschnabel", (0, -0.98, -0.20), (0.17, 0.42, 0.13), gelb, bevel=0.05, eltern=kopf),
             F.klotz("moewenschnabel", (0, -1.36, -0.30), (0.12, 0.10, 0.13), ROT, bevel=0.04, eltern=kopf)]
        for i in range(3):
            t.append(F.klotz("moewenschwanz", ((i - 1) * 0.24, 0.92, 1.55), (0.13, 0.34, 0.05), ((0.16, 0.17, 0.22, 1), weiss)[i % 2], bevel=0.03, eltern=w, rot=(-0.3, 0, (1 - i) * 0.2)))
        return t
    f = zimmer.moebelfigur("moewe", bau, grau, beine=False, **{"ausdruck": "wut", **k})
    for h in f.hueften:
        b = F.leer("moewenbein", (0, 0, 0), h)
        F.klotz("lauf", (0, 0, -0.72), (0.07, 0.07, 0.52), gelb, bevel=0.03, eltern=b)
        F.klotz("schwimmfuss", (0, -0.20, -1.25), (0.25, 0.32, 0.05), gelb, bevel=0.03, eltern=b)
        f.teile.extend(b.children)
    for e in f.ellenbogen:                                  # Federn ueber der Hand
        for i in range(3):
            f.teile.append(F.klotz("schwinge", (0, 0.10 + 0.20 * i, -0.55 - 0.12 * (2 - i)), (0.09, 0.15, 0.48), (grau, grau, (0.16, 0.17, 0.22, 1))[2 - i], bevel=0.05, eltern=e))
    return f


S.STREITER["fritteuse"] = dict(wer=fritteuse, farben=(BLECH, HUHN), ding=lambda: pommes(1.9), fetzen=((0.05, 0.05, 0.26), POMMES[0]))
S.STREITER["moewe"] = dict(wer=moewe, farben=((0.98, 0.98, 1.0, 1), (0.56, 0.62, 0.72, 1)), ding=lambda: pommes(1.9), fetzen=((0.07, 0.015, 0.20), (1, 1, 1, 1)))


def _gold(h, kruemel=(), nicht=("auge", "pupille", "autoscheibe", "helm")):
    """Alles, was an h haengt, wird goldbraun frittiert."""
    for o in h.children_recursive:
        if o.type == 'MESH' and not o.name.startswith(nicht):
            dunkel = o.name.startswith(("braue", "schnauz", "mund", "reifen", "schuh"))
            o.data.materials.clear()
            o.data.materials.append(F.mat("knusper", KRUEMEL[0] if dunkel else KNUSPER, 0.85))
    rnd = random.Random(31)
    for eltern, n, (bx, by, bz), m in kruemel:
        for i in range(n):
            s = i % 3
            p = [rnd.uniform(-bx, bx), -by, rnd.uniform(-bz, bz)] if s < 2 else [rnd.choice((-bx, bx)), rnd.uniform(-by, by), rnd.uniform(-bz, bz)]
            F.klotz("kruemel", [p[j] + m[j] for j in range(3)], (0.05 + 0.03 * (i % 2), 0.035, 0.045), KRUEMEL[i % 2], bevel=0.015, eltern=eltern, rot=(0, rnd.uniform(0, 3), 0))


def _goldgus(g):
    _gold(g.wurzel, ((g.wurzel, 16, (0.46, 0.33, 0.55), (0, 0, 2.0)), (g.kopf, 7, (0.74, 0.66, 0.20), (0, 0, -0.42))))


def _gus(x=0.0, y=3.0, d=0.0, z=0.0, helm=True):
    g = G.bauen(pos=(x, y, z), tun="lurking", drehung=d)
    if helm:
        GG._helm(g)
    return g


def _stirnband(g):
    F.klotz("stirnband", (0, 0.02, 0.50), (0.88, 0.88, 0.085), ROT, bevel=0.03, eltern=g.kopf)
    F.klotz("stirnband", (0, 0.02, 0.50), (0.885, 0.885, 0.025), (1, 1, 1, 1), bevel=0.01, eltern=g.kopf)
    for s in (-1, 1):
        F.klotz("bandende", (0.10 * s, 1.0, 0.36), (0.07, 0.05, 0.20), ROT, bevel=0.02, eltern=g.kopf, rot=(-0.4, 0.25 * s, 0))


def _karotte(eltern=None, loc=(0, 0, 0), s=1.0):
    """Spitze zeigt nach -y."""
    h = F.leer("karotte", loc, eltern)
    h.scale = (s,) * 3
    for i in range(6):
        q = 0.24 - 0.034 * i
        F.klotz("karotte", (0, 0.35 - 0.30 * i, 0), (q, 0.17, q), ((1.0, 0.50, 0.10, 1), (0.98, 0.44, 0.06, 1))[i % 2], bevel=0.06, eltern=h)
    for i in range(5):
        F.klotz("karottengruen", (0.10 * (i - 2), 0.78, 0.05 * (i % 2)), (0.05, 0.28, 0.05), (0.30, 0.72, 0.28, 1), bevel=0.02, eltern=h, rot=(0.2 * (i % 2), 0, -0.22 * (i - 2)))
    return h


def _strasse(seed=1, hoch=False, y=11.0):
    D.tag(seed=160 + seed)
    D.hausreihe(y=y, seed=seed)
    if hoch:
        F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), D.HIMMELBLAU, bevel=0, glut=0.30)


def _spritzer(n, farben, r=0.13, glut=0.0):
    """setzen(alter, ort, weit, hoch): Tropfen fliegen einmal hoch und weg."""
    o = [F.kugel("spritzer", (0, 0, 0), r * (0.7 + 0.25 * (i % 4)), farben[i % len(farben)], 2, glut=glut) for i in range(n)]

    def setzen(r_, ort, weit=1.5, hoch=5.0, boden=0.06):
        for i, k in enumerate(o):
            a = i * 2.4
            v = 0.5 + 0.5 * ((i * 7) % n) / n
            z = ort[2] + hoch * v * max(0, r_) - 8 * max(0, r_) ** 2
            _zeigen(k, 0 < r_ and z > boden)
            k.location = (ort[0] + math.cos(a) * weit * v * r_ * 1.6, ort[1] + math.sin(a) * weit * v * r_, z)
    return setzen


def _essen(f, t, tu, i=1, ph=0.0, hz=1.5):
    """Tuete in der einen Hand, die andere stopft."""
    B.arm(f, 1 - i, (0.25, -0.75, -0.45), (-0.25, -0.85, 0.25))
    k = 0.5 + 0.5 * B.welle(t, hz, ph)
    B.arm(f, i, (0.35, -0.75, -0.35 + 0.15 * k), (-0.45, -0.60 + 0.15 * k, 0.15 + 0.75 * k))
    B.reden(f, t + ph, 0.55, 3.2)
    f.kopf.rotation_euler.x += 0.08 * k
    tu.location = hand(f, 1 - i) + B.Vector((0, -0.15, 0.25 * f.wurzel.scale.z))


# ------------------------------------------------------------ Das Problem
def _alle():
    """Alle stopfen Pommes, hinter den Haeusern stampfen Huehnerbeine."""
    _strasse(3, True)
    be = []
    for x in (-3.0, 2.6):
        h = F.leer("riesenbein", (x, 15.5, 0))
        _huehnerbein(h, 9.5)
        be.append((h, x))
    fs = [P("nachbar", -2.35, 4.4, 0.25, "froh"), P("mom", -0.85, 2.9, 0.1, "froh"), P("opa", 0.95, 3.3, -0.1, "froh"), P("nachbarin", 2.4, 4.6, -0.25, "froh"),
          P("nachbar2", 0.1, 6.2, 0, "froh")]
    tu = [pommes(1.15, seed=i) for i in range(5)]

    def posieren(t):
        ruhe(fs, t)
        erd = 0.0
        for i, (h, x) in enumerate(be):
            q = (t * 0.8 + 0.5 * i) % 1
            hub = math.sin(PI * min(1, q / 0.6)) if q < 0.6 else 0
            h.location = (x, 15.5, 12.0 + 5.5 * hub)
            h.rotation_euler.x = -0.15 * hub
            if q >= 0.6:
                erd = max(erd, math.exp(-(q - 0.6) * 14))
        for i, f in enumerate(fs):
            f.wurzel.location.z += 0.22 * erd
            _essen(f, t, tu[i], i % 2, i * 1.3)
            B.glotzen(f, 0.5)
    return Szene(*kam(0, -7.2, 4.4, 1.54, 33), posieren, 2.8)


def _schule():
    """Klassenzimmer: an der Tafel steht FRIES + FRIES = FRIES."""
    GB._zimmer10()
    for i, tx in enumerate(("FRIES", "+ FRIES", "= FRIES")):
        formen.text(tx, (0.95, 8.42, 5.15 - 0.85 * i), 0.78, (1, 1, 1, 1))
    le = P("tante", -2.55, 6.6, 0.35, "froh")
    st = F.klotz("riesenfritte", (0, 0, 0), (0.09, 0.09, 0.85), POMMES[0], bevel=0.03)
    ki, tu = [], []
    for i, x in enumerate((-1.75, 0.0, 1.75)):
        y = 2.9 + 0.5 * (i % 2)
        F.klotz("pultplatte", (x, y, 1.45), (0.75, 0.42, 0.06), R.HOLZ_HELL, bevel=0.03)
        for sx in (-1, 1):
            F.klotz("pultbein", (x + sx * 0.65, y, 0.7), (0.05, 0.05, 0.7), (0.40, 0.44, 0.52, 1), bevel=0.01)
        ki.append(klasse.kind(i + 1, pos=(x, y + 0.85, 0.35), drehung=0))
        haufen((x + 0.35, y, 1.5), 9, 0.25, 0.25, i)
        tu.append(pommes(0.85, 9, i))

    def posieren(t):
        ruhe([le] + ki, t)
        B.arm(le, 1, (0.5, -0.5, 0.5), (0.5, -0.1, 0.9 + 0.3 * B.welle(t, 1.5)))
        st.location = hand(le, 1) + B.Vector((0.30, 0, 0.45))
        st.rotation_euler = (0, 0.55 + 0.15 * B.welle(t, 1.5), 0)
        B.reden(le, t, 1)
        for i, f in enumerate(ki):
            _essen(f, t, tu[i], i % 2, i * 1.7, 1.8)
    return Szene(*kam(0, -4.8, 4.2, 1.49, 35), posieren, 2.2)


def _zahnarzt():
    """Der Zahnarzt steckt dem Patienten eine Fritte nach der anderen rein."""
    wohnzimmer(False, False, farbe=(0.62, 0.88, 0.94, 1))
    F.klotz("zahnplakat", (-0.2, 8.5, 5.2), (1.0, 0.04, 1.05), (1, 1, 1, 1), bevel=0.04)
    F.klotz("zahn", (-0.2, 8.42, 5.45), (0.50, 0.04, 0.42), (0.90, 0.94, 1.0, 1), bevel=0.15)
    for sx in (-1, 1):
        F.klotz("zahn", (-0.2 + sx * 0.28, 8.42, 4.95), (0.17, 0.04, 0.30), (0.90, 0.94, 1.0, 1), bevel=0.08)
    c = (0.30, 0.66, 0.72, 1)
    F.klotz("zahnstuhl", (-0.85, 3.5, 0.75), (0.85, 0.85, 0.20), c, bevel=0.12)
    F.klotz("zahnstuhl", (-0.85, 4.25, 1.85), (0.80, 0.18, 1.15), c, bevel=0.12, rot=(0.15, 0, 0))
    F.klotz("zahnstuhlfuss", (-0.85, 3.6, 0.28), (0.3, 0.3, 0.3), BLECH, bevel=0.05)
    p = P("nachbar2", -0.85, 3.7, 0.15, "schreck")
    z = P("nachbarin2", 1.15, 3.5, -0.85, "froh", hemd=(1, 1, 1, 1), hose=(1, 1, 1, 1))
    F.klotz("mundschutz", (0, -0.72, -0.34), (0.42, 0.05, 0.22), (0.50, 0.82, 0.90, 1), bevel=0.05, eltern=z.kopf)
    li = F.leer("zahnlampe", (-0.2, 3.0, 6.0))
    F.klotz("zahnlampe", (0, 0, 0), (0.55, 0.45, 0.14), (1, 1, 1, 1), bevel=0.08, eltern=li)
    F.klotz("zahnlicht", (0, -0.02, -0.15), (0.42, 0.34, 0.03), (1, 0.97, 0.80, 1), bevel=0.03, eltern=li, glut=2)
    F.klotz("lampenarm", (0, 0, 1.0), (0.05, 0.05, 0.9), BLECH, bevel=0.02, eltern=li)
    fr = [F.klotz("riesenfritte", (0, 0, 0), (0.085, 0.50, 0.085), POMMES[i % 3], bevel=0.03) for i in range(5)]
    tu = pommes(1.15, 11, 5)

    def posieren(t):
        ruhe([p, z], t)
        B.sitzen(p, 1.0)
        B.bruellen(p, 0, 1.0)
        B.glotzen(p, 1)
        beide(p, (0.35, -0.6, -0.4), (0.1, -1.0, 0.1))
        bpy.context.view_layer.update()
        m = p.kopf.matrix_world @ B.Vector((0, -0.72, -0.36))
        n = int(t / 0.45)
        k = (t / 0.45) % 1
        rein = B.weich(k, 0.0, 0.55)
        B.arm(z, 0, (0.15, -0.9, 0.15), (0.0, -1.0, 0.25 + 0.15 * (1 - rein)))
        B.arm(z, 1, (0.45, -0.5, -0.8), (0.1, -0.9, -0.15))
        tu.location = hand(z, 1) + B.Vector((0, -0.1, 0.25))
        for i, o in enumerate(fr):                          # stecken faecherfoermig im Mund
            _zeigen(o, i <= n)
            q = rein if i == n else 1.0
            w = (i - 2) * 0.32
            o.location = (m + B.Vector((0.16 * (i - 2), -0.40, 0.08 * (i % 2)))).lerp(hand(z, 0) + B.Vector((-0.1, -0.3, 0.2)), 1 - q)
            o.rotation_euler = (0.1 * B.welle(t, 5, i), 0, w)
        B.kopf_drehen(z, 0.15 * B.welle(t, 1.5))
    return Szene(*kam(0, -4.4, 3.7, 1.51, 35), posieren, 2.2)


def _beilage():
    """Teller Pommes, daneben kleiner Teller Pommes mit Schild SIDE."""
    wohnzimmer(True, False, farbe=(0.99, 0.80, 0.42, 1))
    F.klotz("tischplatte", (0, 3.0, 1.60), (3.2, 1.5, 0.08), R.HOLZ_HELL, bevel=0.04)
    F.klotz("tischtuch", (0, 1.49, 1.25), (3.2, 0.02, 0.4), (0.94, 0.36, 0.38, 1), bevel=0)
    for o in R.teller(-0.55, 3.1, 1.70):
        o.scale = (1.15, 1.15, 0.16)
    gr = haufen((-0.55, 3.1, 1.80), 42, 0.85, 1.35, 8)
    for o in R.teller(1.12, 2.4, 1.70):
        o.scale = (0.62, 0.62, 0.12)
    kl = haufen((1.12, 2.4, 1.78), 18, 0.38, 0.45, 9)
    for h, tx, x, y in ((1.25, "FRIES", -0.55, 1.95), (1.0, "SIDE", 1.12, 1.72)):
        F.klotz("kaertchen", (x, y, 1.88), (0.44 * h, 0.03, 0.20), (1, 1, 1, 1), bevel=0.02)
        formen.text(tx, (x, y - 0.05, 1.88), 0.28 * h, ROT)

    def posieren(t):
        for i, h in enumerate((gr, kl)):
            s = 1 + 0.06 * abs(B.welle(t, 1.6, i))
            h.scale = (2 - s, 2 - s, s)
    return Szene(*kam(0.25, -3.6, 4.0, 1.40, 35), posieren, 2.0)


def _hochzeit():
    """Der Onkel heiratet eine Kartoffel, alle heulen."""
    GB._kapelle()
    p = F.figur(name="pfarrer", pos=(0.0, 5.3, 0), ausdruck="platt", **leute.PRIESTER)
    F.klotz("kragen", (0, -0.33, 2.62), (0.16, 0.03, 0.07), (1, 1, 1, 1), bevel=0.01, eltern=p.wurzel)
    o = P("nachbar3", 1.25, 3.3, -0.6, "froh", hemd=(0.12, 0.12, 0.16, 1), hose=(0.12, 0.12, 0.16, 1))
    F.klotz("fliege", (0, -0.36, 2.60), (0.20, 0.04, 0.08), ROT, bevel=0.03, eltern=o.wurzel)
    F.klotz("hocker", (-1.25, 3.2, 0.75), (0.62, 0.55, 0.75), (1, 0.98, 0.94, 1), bevel=0.05)
    ka = F.leer("kartoffel", (-1.25, 3.2, 1.50))
    c = (0.80, 0.58, 0.32, 1)
    q = F.kugel("kartoffel", (0, 0, 0.78), 0.62, c, 4, ka)
    q.scale = (0.62, 0.55, 0.80)
    F.kugel("kartoffel", (0.16, 0.0, 1.15), 0.44, c, 4, ka)
    for x, z in ((-0.30, 0.95), (0.12, 0.55), (0.34, 1.10), (-0.10, 1.35), (-0.25, 0.45)):
        F.kugel("kartoffelauge", (x, -0.50 + 0.25 * abs(x), z), 0.055, (0.52, 0.34, 0.18, 1), 2, ka)
    w = (1, 1, 1, 1)
    F.klotz("schleier", (0.05, 0.42, 0.90), (0.66, 0.05, 0.85), w, bevel=0.04, eltern=ka)
    for sx in (-1, 1):
        F.klotz("schleier", (0.05 + sx * 0.66, 0.15, 0.85), (0.05, 0.32, 0.80), w, bevel=0.04, eltern=ka)
    F.klotz("schleier", (0.08, 0.10, 1.66), (0.62, 0.36, 0.06), w, bevel=0.04, eltern=ka)
    for i in range(6):
        F.kugel("bluete", (-0.42 + 0.20 * i, -0.28, 1.68 + 0.05 * (i % 2)), 0.14, party.BUNT[i % len(party.BUNT)], 2, ka)
    gs = [P("oma", -2.85, 5.1, 0.5, "traurig"), P("mom", 2.95, 5.1, -0.5, "traurig")]
    alle = [p, o] + gs
    tr = [(F.kugel("traene", (0, 0, 0), 0.10, (0.40, 0.74, 1.0, 1), 2, f.kopf), sx, ph / 3) for f in alle for sx in (-1, 1) for ph in range(3)]
    tu = [F.klotz("taschentuch", (0, -0.05, -0.90), (0.22, 0.06, 0.20), w, bevel=0.03, eltern=f.ellenbogen[0]) for f in gs]

    def posieren(t):
        ruhe(alle, t)
        blick(o, -1.25, 3.2, 0.8)
        beide(o, (0.15, -0.85, -0.3), (-0.5, -0.5, 0.7))           # Haende am Herz
        o.wurzel.rotation_euler.y += 0.06 * B.welle(t, 0.8)
        for f in alle:
            B.bruellen(f, t, 0.45 + 0.25 * B.welle(t, 1.3))
            f.wurzel.location.z += 0.05 * abs(B.welle(t, 2.6))
        for f in gs:
            B.arm(f, 0, (0.3, -0.7, 0.1), (-0.35, -0.35 - 0.1 * B.welle(t, 2), 0.9))
        beide(p, (0.35, -0.6, -0.2), (0.3, -0.5, 0.8))
        for k, sx, ph in tr:
            a = (t * 1.1 + ph) % 1
            k.location = (sx * (0.36 + 0.38 * a), -0.74 - 0.3 * a, 0.25 + 0.3 * a - 1.9 * a * a)
        ka.rotation_euler.y = 0.05 * B.welle(t, 0.8)
    return Szene(*kam(0, -4.6, 3.8, 1.49, 35), posieren, 2.6)


def _salat():
    """Die Schwester beisst bei "biss" in ein Salatblatt, alle erstarren."""
    GG._ohne_tisch()
    F.klotz("esstisch", (0, 3.0, 1.55), (3.1, 0.85, 0.08), R.HOLZ_HELL, bevel=0.04)
    for sx in (-1, 1):
        F.klotz("esstischbein", (sx * 2.7, 3.0, 0.75), (0.1, 0.1, 0.75), R.HOLZ, bevel=0.02)
    s = P("schwester", 0, 4.1, 0, "froh", z=0.80)
    an = [P("papa", -2.05, 4.6, 0.35, "schreck"), P("mom", 2.05, 4.6, -0.35, "schreck"), P("oma", -2.9, 5.9, 0.4, "schreck"), P("opa", 2.9, 5.9, -0.4, "schreck")]
    for i, x in enumerate((-1.75, 1.75)):
        haufen((x, 3.0, 1.64), 18, 0.42, 0.55, i)
    hal = [F.klotz("riesenfritte", (0, 0, 0), (0.05, 0.05, 0.30), POMMES[i % 3], bevel=0.015) for i in range(4)]
    bl = F.leer("salatblatt")
    gr = ((0.44, 0.82, 0.30, 1), (0.32, 0.70, 0.24, 1))
    F.klotz("salatrippe", (0, -0.02, 0), (0.05, 0.03, 0.42), (0.86, 0.96, 0.72, 1), bevel=0.02, eltern=bl)
    for i in range(7):
        z = -0.30 + 0.12 * i
        b = 0.20 + 0.22 * math.sin(PI * (i + 1) / 8)
        F.klotz("salat", (0, 0.03 * (i % 2), z), (b, 0.03, 0.09), gr[i % 2], bevel=0.03, eltern=bl, rot=(0.25 * (-1) ** i, 0, 0))
    BI = 0.9

    def posieren(t):
        w = B.weich(t, BI, BI + 0.08)
        u = min(t, BI)                                  # danach atmet keiner mehr
        ruhe([s], t)
        ruhe(an, u)
        h = B.weich(t, BI - 0.4, BI)
        B.arm(s, 1, (0.35, -0.75, -0.25), (-0.40, -0.65, 0.35 + 0.50 * h))
        B.arm(s, 0, (0.3, -0.7, -0.5), (-0.2, -0.9, 0.0))
        B.bruellen(s, 0, 0.7 * an_aus(t, BI - 0.25, BI, 0.08))
        if t > BI + 0.15:
            s.kopf.rotation_euler.y += 0.05 * B.welle(t, 2.2)
            B.reden(s, t, 0.5, 2.2)
        bl.location = hand(s, 1) + B.Vector((0.06, -0.12, 0.28))
        bl.rotation_euler = (0, -0.25, 0)
        for i, f in enumerate(an):
            B.arm(f, 1, (0.35, -0.75, -0.25), (-0.35, -0.60, 0.55 + 0.3 * B.welle(u, 1.5, i)))
            blick(f, 0, 4.3, w)
            B.glotzen(f, w)
            r = max(0.0, t - BI - 0.15 - 0.08 * i)
            p = hand(f, 1) + B.Vector((0, -0.15, 0.25))
            p.z = max(1.68 if i < 2 else 0.05, p.z - 9 * r * r)
            hal[i].location = p
            hal[i].rotation_euler = (min(1.5, 6 * r), 0, 0)
    return Szene(*kam(0, -4.3, 4.2, 1.46, 35), posieren, 2.4, dict(biss=BI))


def _kommt():
    """Die Fritteuse huepft ueber die Daecher, bei "landet" steht sie drauf."""
    _strasse(16, True, 13.0)
    GG._kirche(-3.9, 17.5)
    e = fritteuse(pos=(1.2, 17.0, 0), drehung=-0.05)
    e.wurzel.scale = [q * 2.7 for q in e.wurzel.scale]
    e.grundstellung()
    zu = [P(n, 0, y, 0, "schreck") for n, y in (("nachbar", 4.4), ("nachbarin", 5.6), ("papa", 3.3), ("mom", 6.6))]
    st = KU.staub((1.0, 11.0, 6.0), n=12, seed=9)
    zi = [F.klotz("ziegel", (0, 0, 0), (0.24, 0.16, 0.06), (0.80, 0.34, 0.28, 1), bevel=0.02) for _ in range(16)]
    LA = 1.35

    def posieren(t):
        ruhe([e] + zu, t)
        r = t - LA
        # zwei kurze Huepfer dahinter, dann aufs Dach
        q = t / 0.45
        hub = 2.2 * abs(math.sin(PI * q)) * (q < 2)
        k = B.weich(t, 0.9, LA)
        n = math.exp(-max(0, r) * 6) * (r > 0)
        e.wurzel.location = (1.2 - 0.3 * k, 17.0 - 4.4 * k, 6.3 * k + hub + 4.5 * math.sin(PI * k))
        e.wurzel.scale.z *= 1 - 0.18 * n
        for i in (0, 1):
            e.hueften[i].rotation_euler.x += (-1, 1)[i] * 0.5 * B.welle(t, 1.1) * (1 - k) - 0.7 * math.sin(PI * k)
        if r > 0.35:                                      # stampft auf dem Dach
            e.hueften[0].rotation_euler.x -= 0.7 * max(0, B.welle(t, 1.5))
            e.hueften[1].rotation_euler.x -= 0.7 * max(0, -B.welle(t, 1.5))
            e.wurzel.rotation_euler.y += 0.05 * B.welle(t, 1.5)
        B.bruellen(e, t, B.weich(r, 0.1, 0.2))
        B.arm(e, 1, (0.85, -0.3, 0.3 + 0.3 * B.welle(t, 1.5)), (0.5, -0.3, 0.5))
        B.arm(e, 0, (0.9, -0.3, 0.5), (0.3, -0.3, 1.0))
        st(r)
        for i, o in enumerate(zi):
            a = i * 2.4
            s_ = max(0.0, r)
            z = 6.3 + (1 + i % 4) * 2 * s_ - 10 * s_ * s_
            _zeigen(o, r > 0 and z > 0.1)
            o.location = (0.9 + math.cos(a) * (1.5 + 2 * s_), 10.5 - 3 * s_, z)
            o.rotation_euler = (8 * s_, 5 * s_ + i, 0)
        for i, f in enumerate(zu):
            s_ = (1, -1)[i % 2]
            f.wurzel.location.x = s_ * (-4.6 + 3.1 * t) + 0.5 * i
            f.wurzel.rotation_euler.z = s_ * PI / 2
            B.gehen(f, t + 0.1 * i, 3.0, 1.1, 1.0, arme=(False, False))
            beide(f, (0.6, 0.0, 1.0), (0.3 * B.welle(t, 5, i), 0, 1.0))
            B.bruellen(f, t, 0.8)
    return Szene(*kam(0.1, -7.6, 2.3, 1.76, 27), posieren, 3.0, dict(landet=LA))


def _frittiert():
    """Sofa rein, goldbraun raus ("sofa"), dann das Auto ("auto")."""
    _strasse(5, True)
    e = fritteuse(korb=False, pos=(0, 6.0, 0), drehung=0, ausdruck="froh")
    e.wurzel.scale = [q * 1.5 for q in e.wurzel.scale]
    e.grundstellung()
    so = X.sofa((0, 0, 0)), X.sofa((0, 0, 0))
    au = verkehr.auto(), verkehr.auto()
    _gold(so[1], ((so[1], 14, (1.6, 0.76, 0.3), (0, 0, 0.45)),))
    _gold(au[1], ((au[1], 14, (1.2, 2.78, 0.3), (0, 0, 1.0)),))
    sp = _spritzer(18, (OEL, POMMES[0]), 0.15, 0.7), _spritzer(18, (OEL, POMMES[0]), 0.15, 0.7)
    da = [F.kugel("dampf", (0, 0, 0), 0.20, (1, 1, 1, 1), 2) for _ in range(10)]
    O_ = B.Vector((0, 6.05, 6.1))
    TS, TA = 0.3, 1.4                                      # Eintauchen
    RA = 0.35                                              # so lange im Oel

    def eins(t, paar, t0, von, nach, dreh, s):
        r, a = t - t0, t - t0 - RA
        vorher = r < 0
        k = max(0.0, 1 + r / 0.3)
        _zeigen(paar[0], vorher and k > 0)
        _zeigen(paar[1], a > 0)
        paar[0].location = B.Vector(von).lerp(O_, k * k)
        paar[0].scale = (s * (1 - 0.35 * k),) * 3
        paar[0].rotation_euler = (0.6 * k, 0.5 * k, dreh)
        q = max(0.0, min(1.0, a / 0.40))
        n = math.exp(-max(0, a - 0.4) * 7) * (a > 0.4)
        paar[1].location = O_.lerp(B.Vector(nach), q) + B.Vector((0, 0, 2.6 * math.sin(PI * q)))
        paar[1].scale = (s * (0.65 + 0.35 * q) * (1 + 0.12 * n), s * (0.65 + 0.35 * q), s * (0.65 + 0.35 * q) * (1 - 0.2 * n))
        paar[1].rotation_euler = (math.tau * (q - 1), 0, dreh)

    def posieren(t):
        ruhe([e], t)
        eins(t, so, TS, (-4, 5, 11), (-1.55, 2.4, 0), 0.25, 0.62)
        eins(t, au, TA, (4, 5, 11), (1.65, 2.3, 0), -0.55, 0.52)
        sp[0](t - TS if t < TS + RA else t - TS - RA, O_, 1.6, 6.5, 0.1)
        sp[1](t - TA if t < TA + RA else t - TA - RA, O_, 1.6, 6.5, 0.1)
        sch = an_aus(t, TS, TS + RA, 0.05) + an_aus(t, TA, TA + RA, 0.05)
        e.wurzel.scale.x *= 1 + 0.06 * B.welle(t, 7) * sch
        e.wurzel.scale.z *= 1 - 0.05 * sch
        beide(e, (0.9, -0.2, 0.5 * B.welle(t, 1.8)), (0.4, -0.2, 1.0))
        B.bruellen(e, t, 0.5 + 0.5 * sch)
        for i, o in enumerate(da):
            q = (t * 0.8 + i / 10) % 1
            o.location = (1.2 * math.sin(i * 2.4), 6.0, 6.3 + 2.2 * q)
            o.scale = (0.5 + 1.2 * q - 1.6 * q ** 4,) * 3
    return Szene(*kam(0, -7.6, 4.4, 1.51, 34), posieren, 2.8, dict(sofa=TS + RA, auto=TA + RA))


def _kotfluegel():
    """Papa beisst bei "biss" in den Kotfluegel und nickt."""
    _strasse(5)
    au = verkehr.auto(loc=(1.5, 5.6, 0), drehung=-0.75)
    _gold(au, ((au, 22, (1.3, 2.8, 0.35), (0, 0, 1.0)),))
    p = P("papa", -0.75, 2.6, 0.15, "froh")
    fl = F.leer("kotfluegel")
    for i in range(7):
        a = PI * (i + 0.5) / 7
        F.klotz("blechbogen", (0.62 * math.cos(a), 0, 0.62 * math.sin(a) - 0.30), (0.15, 0.24, 0.10), KNUSPER, bevel=0.03, eltern=fl, rot=(0, PI / 2 - a, 0))
        F.klotz("kruemel", (0.66 * math.cos(a), -0.25, 0.66 * math.sin(a) - 0.30), (0.05, 0.03, 0.04), KRUEMEL[i % 2], bevel=0.01, eltern=fl)
    weg = [o for o in fl.children if o.name.startswith(("blechbogen", "kruemel"))][6:8]
    kr = _spritzer(12, KRUEMEL, 0.06)
    BI = 0.6

    def posieren(t):
        ruhe([p], t)
        h = B.weich(t, 0.15, BI)
        ab = B.weich(t, BI + 0.15, BI + 0.35)
        beide(p, (0.35, -0.75, -0.3 + 0.15 * h), (-0.25, -0.75, 0.15 + 0.60 * h - 0.35 * ab))
        m = (hand(p, 0) + hand(p, 1)) / 2
        fl.location = m + B.Vector((0, -0.10, -0.28))
        fl.scale = (0.92,) * 3
        B.bruellen(p, 0, 0.9 * an_aus(t, 0.25, BI, 0.08))
        for o in weg:
            _zeigen(o, t < BI)
        kr(t - BI, tuple(m + B.Vector((0, -0.2, 0.3))), 1.0, 2.5)
        if t > BI + 0.1:
            p.kopf.rotation_euler.y += 0.05 * B.welle(t, 2.4)
            B.reden(p, t, 0.6, 2.4)
            n = B.weich(t, BI + 0.5, BI + 0.65)
            p.kopf.rotation_euler.x += 0.16 * B.welle(t, 1.5) * n
            for a in p.augen:
                a.scale.z *= 1 - 0.35 * n
    return Szene(*kam(0.1, -3.9, 3.5, 1.52, 35), posieren, 2.5, dict(biss=BI))


# ------------------------------------------------------------ Gus
def _platzt():
    sz = GG.gusgegen("platzt", "fritteuse")
    g = F.ALLE["gus"]
    _stirnband(g)
    k = _karotte(g.ellenbogen[0], (0, 0, -1.25), 1.15)
    k.rotation_euler = (PI / 2, 0, 0)                     # verlaengert den Arm wie ein Schwert
    return sz


def _joggt():
    """Gus joggt mit Stirnband und Karotte auf die Kamera zu."""
    _strasse(7)
    g = _gus(0, 7.5, 0)
    _stirnband(g)
    ka = _karotte(g.ellenbogen[1], (0, -0.1, -0.80), 1.1)
    ka.rotation_euler = (-0.9, 0, 0)
    sc = [F.kugel("schweiss", (0, 0, 0), 0.07, (0.40, 0.74, 1.0, 1), 2, g.kopf) for _ in range(6)]
    pu = [F.kugel("schnaufer", (0, 0, 0), 0.16, (1, 1, 1, 1), 2) for _ in range(8)]
    zu = [P("nachbar", -2.5, 6.8, 0.5, "schreck"), P("tante", 2.5, 6.8, -0.5, "schreck")]
    HZ = 1.55

    def posieren(t):
        ruhe([g] + zu, t)
        g.wurzel.location.y = 7.0 - 1.9 * t
        ph = t * HZ * math.tau
        for i in (0, 1):
            s = math.sin(ph + i * PI)
            g.hueften[i].rotation_euler.x += -1.15 * max(0, s) + 0.45 * max(0, -s)
            B.arm(g, i, (0.35, 0.55 * s, -0.8), (-0.15, -0.9, 0.45 - 0.35 * s))
        g.wurzel.location.z += 0.32 * abs(math.cos(ph))
        g.wurzel.rotation_euler.y += 0.07 * math.sin(ph)
        g.kopf.rotation_euler.y -= 0.09 * math.sin(ph)
        g.wurzel.rotation_euler.x += 0.08
        st = (t * HZ * 2) % 1
        B.bruellen(g, 0, 0.9 * (st < 0.5))                # huss, huss, huss
        for i, o in enumerate(sc):
            a = (t * 1.6 + i / 6) % 1
            o.location = ((-1, 1)[i % 2] * (0.8 + 0.5 * a), -0.3, 0.3 + 0.5 * a - a * a)
        bpy.context.view_layer.update()
        m = g.kopf.matrix_world @ B.Vector((0, -1.0, -0.4))
        for i, o in enumerate(pu):
            _zeigen(o, st < 0.75)
            o.location = m + B.Vector((0.35 * math.sin(i * 2.4) * (0.3 + st), -0.3 - 0.8 * st, 0.2 * math.cos(i * 2.4) + 0.3 * st))
            o.scale = (0.3 + 0.9 * st - 0.9 * st ** 3,) * 3
        for f in zu:
            blick(f, 0, g.wurzel.location.y, 0.9)
            B.glotzen(f, 1)
    return Szene(*kam(0, -5.2, 3.5, 1.52, 35), posieren, 2.2)


def _diaet():
    """I am on a diet! Gus nah, die Karotte in der Faust."""
    wohnzimmer(False, False, farbe=GG.GELB)
    g = _gus(-0.1, 3.0, 0.1)
    _stirnband(g)
    ka = _karotte(None, (0, 0, 0), 1.0)

    def posieren(t):
        ruhe([g], t)
        B.arm(g, 1, (0.85, -0.45, 0.10), (0.05, -0.25, 1.0))
        B.faust(g, t, 0, 1)
        B.bruellen(g, t, 1)
        g.wurzel.rotation_euler.x += 0.08 + 0.05 * B.welle(t, 5)
        ka.location = hand(g, 1) + B.Vector((0.0, -0.1, 0.35))
        ka.rotation_euler = (-PI / 2 - 0.1, 0.20 * B.welle(t, 3.2), 0)
    return Szene(*kam(0, -2.4, 3.4, 1.53, 35), posieren, 2.0)


def _wanne():
    h = F.leer("wanne")
    w = (0.97, 0.98, 1.0, 1)
    for sx in (-1, 1):
        F.klotz("wannenwand", (sx * 1.05, 0, 0.65), (0.12, 0.62, 0.42), w, bevel=0.08, eltern=h)
        F.klotz("wannenwand", (0, sx * 0.56, 0.65), (1.12, 0.10, 0.42), w, bevel=0.08, eltern=h)
        for sy in (-1, 1):
            F.klotz("wannenfuss", (sx * 0.8, sy * 0.4, 0.12), (0.10, 0.10, 0.13), R.MESSING, bevel=0.04, eltern=h)
    F.klotz("wannenboden", (0, 0, 0.35), (1.05, 0.56, 0.10), w, bevel=0.05, eltern=h)
    F.klotz("wannenhahn", (1.05, 0, 1.25), (0.06, 0.06, 0.25), R.MESSING, bevel=0.02, eltern=h)
    F.klotz("wannenhahn", (0.90, 0, 1.46), (0.18, 0.06, 0.06), R.MESSING, bevel=0.02, eltern=h)
    return h


def _schuh():
    h = F.leer("wurfschuh")
    c = (0.26, 0.50, 0.92, 1)
    F.klotz("wurfsohle", (0, 0, 0.07), (0.27, 0.56, 0.07), (1, 1, 1, 1), bevel=0.04, eltern=h)
    F.klotz("wurfschuh", (0, -0.16, 0.24), (0.25, 0.38, 0.14), c, bevel=0.10, eltern=h)
    F.klotz("wurfschuh", (0, 0.28, 0.42), (0.25, 0.25, 0.32), c, bevel=0.08, eltern=h)
    for i in range(3):
        F.klotz("senkel", (0, -0.02 - 0.14 * i, 0.42 - 0.02 * i), (0.20, 0.03, 0.03), (1, 1, 1, 1), bevel=0.01, eltern=h)
    return h


def _wurf(was):
    """Gus wirft etwas ins Oel, es kommt knusprig zurueck. Brokkoli prallt
    ihm an den Helm, Schuh und Wanne landen vor ihm."""
    _strasse(9)
    g = _gus(-1.75, 3.6, 1.0)
    e = fritteuse(pos=(1.75, 4.4, 0), drehung=-0.75, ausdruck="froh")
    brok = was == "brokkoli"
    plan = [(lambda: X.brokkoli(s=0.70), 0.35, None, 0.0)] if brok else [(_schuh, 0.25, (-0.55, 1.5, 0), 0.5), (_wanne, 1.25, (0.55, 2.2, 0), 0.25)]
    OELORT = B.Vector((1.75, 4.45, 4.15))
    FL, IM, RU = 0.28, 0.18, 0.34                          # Flug, im Oel, zurueck
    dinge = []
    for bau, t0, ziel, dr in plan:
        a, b = bau(), bau()
        _gold(b, ((b, 8, (0.3, 0.32, 0.3), (0, 0, 0.8)),) if brok else ((b, 10, (0.9, 0.67, 0.3), (0, 0, 0.65)),) if bau is _wanne else ())
        dinge.append((a, b, t0, ziel, dr, _spritzer(12, (OEL, POMMES[0]), 0.11, 0.7), _spritzer(12, (OEL, POMMES[0]), 0.11, 0.7)))
    marken = {}
    for n, d in zip(("brokkoli",) if brok else ("schuh", "wanne"), dinge):
        marken[n], marken[n + "_knusprig"], marken[n + "_trifft"] = d[2], d[2] + FL + IM, d[2] + FL + IM + RU

    def posieren(t):
        ruhe([g, e], t)
        B.bruellen(g, t, 0.9)
        beide(e, (0.85, -0.3, 0.3 * B.welle(t, 1.4)), (0.4, -0.3, 0.9))
        for a, b, t0, ziel, dr, s1, s2 in dinge:
            gross = ziel is not None and dr < 0.4                 # die Wanne braucht beide Haende
            r, z = t - t0, t - t0 - FL - IM
            hol = an_aus(t, t0 - 0.30, t0 - 0.02, 0.06)
            wirf = an_aus(t, t0 - 0.02, t0 + 0.25, 0.06)
            for i in (0, 1) if gross else (1,):
                B.arm(g, i, (0.35, 0.15, 1.0), (0.0, 0.1, 1.0), hol)
                B.arm(g, i, (0.1, -1.0, 0.25), w=wirf)
            g.wurzel.rotation_euler.x += -0.15 * hol + 0.25 * wirf
            p = (hand(g, 0) + hand(g, 1)) / 2 + B.Vector((0, 0, 0.1)) if gross else hand(g, 1)
            k = max(0.0, min(1.0, r / FL))
            _zeigen(a, t0 - 0.32 < t < t0 + FL)
            a.location = p.lerp(OELORT, k) + B.Vector((0, 0, 1.0 * math.sin(PI * k) - (0.35 if brok else 0)))
            a.rotation_euler = (0, 7 * k, dr)
            q = max(0.0, min(1.0, z / RU))
            _zeigen(b, z > 0)
            nach = B.Vector(ziel) if ziel else g.wurzel.location + B.Vector((0.75, -0.55, 3.05))
            b.location = OELORT.lerp(nach, q) + B.Vector((0, 0, 1.1 * math.sin(PI * q)))
            b.rotation_euler = (0, -math.tau * (1 - q), dr)
            n = max(0.0, z - RU)
            if ziel:
                b.location.z += 0.35 * abs(math.sin(n * 13)) * math.exp(-5 * n)
            elif n > 0:                                            # prallt vom Helm ab
                w = math.exp(-4 * n)
                g.kopf.rotation_euler.y -= 0.45 * w * math.cos(20 * n)
                g.wurzel.rotation_euler.x -= 0.20 * w
                B.glotzen(g, 1)
                f = min(n, 0.75)
                b.location = nach + B.Vector((1.4 * f, -1.0 * f, 2.6 * f - 7.0 * f * f))
                b.location.z = max(0.0, b.location.z)
                b.rotation_euler = (0, (7 * n if b.location.z > 0 else 7 * 0.75) * 0.6, 0)
                if b.location.z <= 0.0:
                    b.rotation_euler, b.location.z = (0, 1.5, 0), 0.3
            s1(r - FL, OELORT, 1.2, 5.0)
            s2(z, OELORT, 1.2, 5.0)
            sch = an_aus(t, t0 + FL, t0 + FL + IM, 0.05)
            e.wurzel.scale.z *= 1 - 0.08 * sch
            e.wurzel.scale.x *= 1 + 0.08 * sch
            B.bruellen(e, 0, 0.8 * sch)
    return Szene(*kam(0, -6.0, 4.0, 1.50, 34), posieren, 2.1 if brok else 2.8, marken)


def _schuessel(x, y, r=1.35, h=1.25):
    """Riesige Schuessel Ketchup. Gibt die Hoehe des Spiegels."""
    k = F.leer("ketchupschuessel", (x, y, 0))
    formen.prisma("schuessel", formen.scheibe(r, 32), 0.0, h, (0.98, 0.98, 1.0, 1), k, 0.06)
    formen.prisma("ketchup", formen.scheibe(r - 0.13, 32), h - 0.05, h + 0.03, KETCHUP, k, 0.0)
    formen.text("KETCHUP", (0, -r - 0.02, h * 0.5), 0.46, KETCHUP, k)
    return h


def _ketchup():
    """Die Fritteuse tunkt Gus kopfueber, bei "tunkt" und "nochmal"."""
    _strasse(11, True)
    _schuessel(-0.65, 2.9)
    e = fritteuse(korb=False, pos=(1.75, 5.1, 0), drehung=-0.45, ausdruck="froh")
    e.wurzel.scale = [q * 1.75 for q in e.wurzel.scale]
    e.grundstellung()
    g = _gus(-0.65, 2.9)
    rot = F.klotz("ketchupgesicht", (0, 0, 0.12), (0.80, 0.695, 0.54), KETCHUP, bevel=0.06, eltern=g.kopf)
    hk = F.klotz("ketchuphelm", (0, 0.02, 0.66), (0.86, 0.86, 0.34), KETCHUP, bevel=0.24, seg=4, eltern=g.kopf)
    sp = [_spritzer(16, (KETCHUP, (0.96, 0.16, 0.10, 1)), 0.13) for _ in range(2)]
    tr = [F.kugel("ketchuptropfen", (0, 0, 0), 0.09, KETCHUP, 2) for _ in range(6)]
    T1, T2 = 0.55, 1.45

    def posieren(t):
        ruhe([g, e], t)
        unten = max(an_aus(t, T1 - 0.15, T1 + 0.30, 0.15), an_aus(t, T2 - 0.15, T2 + 0.30, 0.15))
        fuss = B.Vector((-0.65, 2.9, 6.25 - 2.05 * unten))
        s = 0.30 * B.welle(t, 1.6) * (1 - unten)
        g.wurzel.rotation_euler = (0, PI + 0.35 * s, 0)
        g.wurzel.location = fuss
        beide(g, (0.9, -0.2, 0.5 + 0.4 * B.welle(t, 4.5)), (0.5, -0.3, 0.9))
        for i in (0, 1):
            g.hueften[i].rotation_euler.x += 0.25 * B.welle(t, 4, i * PI)
        B.bruellen(g, t, 1)
        B.glotzen(g, 1)
        for o in (rot, hk):
            _zeigen(o, t > T1)
        B.arm_zu(e, 0, fuss + B.Vector((0.15, 0.35, -0.2)))
        B.arm(e, 1, (0.9, -0.2, 0.2), (0.3, -0.3, 1.0))
        e.wurzel.rotation_euler.x += 0.12 * unten
        B.bruellen(e, 0, 0.5)
        sp[0](t - T1, (-0.65, 2.9, 1.3), 1.7, 5.5)
        sp[1](t - T2, (-0.65, 2.9, 1.3), 1.7, 5.5)
        for i, o in enumerate(tr):
            a = (t * 1.5 + i / 6) % 1
            _zeigen(o, t > T1 + 0.45 and unten < 0.1)
            o.location = (-0.65 + 0.6 * math.sin(i * 2.4), 2.5, 2.4 - 1.1 * a * a)
    return Szene(*kam(0, -7.4, 4.3, 1.51, 34), posieren, 2.6, dict(tunkt=T1, nochmal=T2))


def _snack():
    """I am not a snack! Nur sein Gesicht schaut aus dem Ketchup."""
    _strasse(11)
    h = _schuessel(0, 3.2, 1.9, 1.7)
    g = _gus(0, 3.2)
    bpy.context.view_layer.update()
    hoch = h + 0.62 - g.kopf.matrix_world.translation.z
    F.klotz("ketchupkleks", (-0.30, 0.0, 0.98), (0.48, 0.62, 0.12), KETCHUP, bevel=0.12, seg=4, eltern=g.kopf)
    for x, l in ((-0.55, 0.22), (-0.25, 0.34), (0.05, 0.16)):
        F.klotz("ketchuplauf", (x, -0.80, 0.95 - l), (0.08, 0.06, l), KETCHUP, bevel=0.035, eltern=g.kopf)
    bl = [F.kugel("ketchupblase", (0, 0, 0), 0.13, (0.94, 0.14, 0.09, 1), 2) for _ in range(7)]
    wi = [F.klotz("riesenfritte", (x, 3.0 + y, h + 0.35), (0.11, 0.11, 0.85), POMMES[i % 3], bevel=0.03, rot=(0.2, r, 0)) for i, (x, y, r) in enumerate(((-1.45, 0.3, -0.35), (1.40, 0.2, 0.35), (1.15, 0.7, 0.15)))]

    def posieren(t):
        ruhe([g], t)
        g.wurzel.location.z = hoch + 0.07 * abs(B.welle(t, 2.3))
        beide(g, (0.15, 0, -1.0))
        B.bruellen(g, t, 1)
        g.kopf.rotation_euler.y += 0.07 * B.welle(t, 3.2)
        B.kopf_drehen(g, 0.15 * B.welle(t, 0.8))
        for i, o in enumerate(bl):
            a = (t * 1.0 + i / 7) % 1
            w = i * 2.4
            o.location = (1.35 * math.cos(w), 3.2 - 0.9 * abs(math.sin(w)) - 0.3, h + 0.02)
            o.scale = (1.3 * a if a < 0.85 else 0.01,) * 3
    return Szene(*kam(0, -2.6, 4.1, 1.43, 35), posieren, 2.0)


def _springt():
    """Gus springt ins Oel ("platsch") und boxt von innen Beulen ("boxt")."""
    _strasse(13, True)
    e = fritteuse(korb=False, pos=(0.25, 5.0, 0), drehung=-0.1)
    e.wurzel.scale = [q * 1.35 for q in e.wurzel.scale]
    e.grundstellung()
    g = _gus(-2.0, 3.4, 0.9)
    s_ = 1.35
    platz = [((-0.55, -0.66, 2.35), 1), ((0.60, -0.66, 2.75), 1), ((1.10, 0.0, 2.3), 0), ((-1.10, 0.0, 2.9), 0), ((0.05, -0.66, 2.10), 1), ((1.10, 0.0, 3.2), 0)]
    be = [F.klotz("beule", p, (0.34, 0.34, 0.34), (0.88, 0.92, 0.98, 1), bevel=0.14, seg=4, eltern=e.wurzel) for p, _ in platz]
    sp = _spritzer(26, (OEL, POMMES[0]), 0.16, 0.7)
    sa = _spritzer(14, (OEL, POMMES[0]), 0.13, 0.7)
    st = [F.klotz("schlagstern", (0, 0, 0), (0.17, 0.01, 0.04), (1.0, 0.88, 0.24, 1), bevel=0, glut=1.0) for _ in range(8)]
    SP, PL, BO = 0.35, 0.85, 1.25
    DT = 0.22
    topf = B.Vector((0.25, 5.05, 4.0 * s_))

    def posieren(t):
        ruhe([g, e], t)
        k = B.weich(t, SP, PL) if t < PL else 1.0
        k = max(0.0, min(1.0, (t - SP) / (PL - SP)))
        _zeigen(g.wurzel, t < PL)
        if k > 0:
            g.wurzel.location = B.Vector((-2.0, 3.4, 0)).lerp(topf + B.Vector((0, 0, -0.5)), k) + B.Vector((0, 0, 2.7 * math.sin(PI * k)))
            GG._trudeln(g, math.tau * k)
            beide(g, (0.5, -0.3, 1.0))
        else:
            g.wurzel.scale.z *= 1 - 0.18 * B.weich(t, 0.1, 0.3)
            B.faust(g, t, 0, 1)
            B.faust(g, t, 1, 1)
        B.bruellen(g, t, 1)
        sp(t - PL, topf, 2.2, 8.0, 0.1)
        sa((t - BO) % 0.66 if t > BO else -1, topf, 1.2, 5.0, 0.1)
        r = t - BO
        ruck, seite = 0.0, 0
        for i, o in enumerate(be):
            a = (r - DT * i) % (DT * len(be)) if r > DT * i else 9
            w = max(0.0, 1 - a / 0.20)
            _zeigen(o, w > 0.05)
            p, vorn = platz[i]
            o.scale = (1, 0.25 + 0.75 * w, 1) if vorn else (0.25 + 0.75 * w, 1, 1)
            if w > ruck:
                ruck, seite = w, i
        e.wurzel.rotation_euler.y += 0.10 * ruck * (-1) ** seite
        e.wurzel.location.z += 0.25 * ruck
        e.wurzel.scale.x *= 1 + 0.07 * ruck
        an = B.weich(t, PL, PL + 0.1)
        B.glotzen(e, an)
        B.bruellen(e, t, an)
        beide(e, (0.95, -0.2, 0.3 + 0.4 * B.welle(t, 3.3)), (0.4, -0.3, 1.0))
        p, _ = platz[seite]
        bpy.context.view_layer.update()
        m = e.wurzel.matrix_world @ B.Vector((p[0] * 1.25, p[1] - 0.55, p[2]))
        for i, o in enumerate(st):
            _zeigen(o, ruck > 0.15)
            a = i * math.tau / 8
            q = 0.5 + 0.7 * (1 - ruck)
            o.location = m + B.Vector((math.cos(a) * q, -0.2, math.sin(a) * q))
            o.rotation_euler = (0, -a, 0)
    return Szene(*kam(0, -7.2, 4.3, 1.52, 34), posieren, 2.9, dict(springt=SP, platsch=PL, boxt=BO))


# ------------------------------------------------------------ Die Disco
FARBEN = ((1.0, 0.30, 0.55, 1), (0.30, 0.72, 1.0, 1), (1.0, 0.82, 0.24, 1), (0.48, 0.92, 0.46, 1), (0.72, 0.42, 1.0, 1))


def _disco():
    """Strasse bei Discolicht. setzen(t) laesst Platten, Kugel und Lampen im
    Takt wechseln."""
    D.tag(himmel=(0.22, 0.14, 0.44, 1), licht=((0.52, 0.40, 0.86, 1), 0.40), wolken=False, seed=170)
    D.hausreihe(seed=17)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.data.energy *= 0.35
    saetze = []
    for s in range(3):
        h = F.leer("tanzboden")
        for i in range(7):
            for j in range(7):
                F.klotz("tanzplatte", ((i - 3) * 1.25, 1.0 + j * 1.25, 0.04), (0.60, 0.60, 0.05), FARBEN[(i * 2 + j * 3 + s * (1 + (i + j) % 2)) % 5], bevel=0.02, eltern=h, glut=0.35)
        saetze.append(h)
    ku = F.leer("discokugel", (0, 5.2, 7.9))
    F.kugel("discokugel", (0, 0, 0), 0.80, (0.84, 0.88, 1.0, 1), 3, ku, glut=0.15)
    for i in range(46):
        z = 1 - 2 * (i + 0.5) / 46
        r, a = math.sqrt(1 - z * z), i * 2.39996
        n = B.Vector((r * math.cos(a), r * math.sin(a), z))
        o = F.klotz("spiegel", n * 0.80, (0.10, 0.10, 0.02), ((1, 1, 1, 1), FARBEN[i % 5])[i % 2], bevel=0, eltern=ku, glut=1.2)
        o.rotation_euler = B.Vector((0, 0, 1)).rotation_difference(n).to_euler()
    F.klotz("kugelseil", (0, 5.2, 11.5), (0.03, 0.03, 3.0), (0.8, 0.8, 0.9, 1), bevel=0)
    for i, x in enumerate((-4.2, 0.0, 4.2)):
        R.lichtquelle((x, 0.5, 6.5), 420, ((1.0, 0.45, 0.70), (1.0, 0.95, 0.85), (0.45, 0.70, 1.0))[i], 1.0)

    def setzen(t, hz=1.9):
        n = int(max(0, t) * hz) % 3
        for i, h in enumerate(saetze):
            _zeigen(h, i == n)
        ku.rotation_euler.z = 1.4 * t
    return setzen


def _bein():
    """Ganz nah: ein Huehnerbein wippt im Takt."""
    li = _disco()
    e = fritteuse(korb=False, pos=(0, 4.2, 0), drehung=0.25)
    e.wurzel.scale = [q * 1.5 for q in e.wurzel.scale]
    e.grundstellung()

    def posieren(t):
        li(t)
        ruhe([e], t)
        k = abs(B.welle(t, 0.95))
        b = e.hueften[1]
        b.rotation_euler.x -= 0.32 * k                         # Fussspitze hoch
        b.location.z += 0.02 * k
        e.hueften[1].rotation_euler.y += 0.08 * B.welle(t, 0.95)
        e.wurzel.rotation_euler.y += 0.03 * B.welle(t, 0.95)
    return Szene(*kam(0.1, -1.0, 1.5, 1.52, 35), posieren, 2.0)


def _tanzen():
    """Erst nur die Fritteuse, ab "alle" tanzen alle. Gus schaut oben raus."""
    li = _disco()
    e = fritteuse(korb=False, pos=(0, 5.0, 0), drehung=0, ausdruck="froh")
    e.wurzel.scale = [q * 1.25 for q in e.wurzel.scale]
    e.grundstellung()
    g = _gus(0, 0, 0)
    ohne_beine([g])
    for o in list(g.wurzel.children_recursive):
        if o.name.startswith("torso"):
            o.hide_render = o.hide_viewport = True
    fs = [P("papa", -1.85, 3.6, 0, "froh"), P("schwester", 1.85, 3.5, 0, "froh"), P("oma", -3.1, 5.4, 0, "froh"), P("opa", 3.1, 5.4, 0, "froh"), P("mom", -0.55, 7.6, 0, "froh")]
    AL = 1.0

    def posieren(t):
        li(t)
        ruhe([e, g] + fs, t)
        B.tanzen(e, t, 1.9, 1)
        B.bruellen(e, 0, 0.4)
        bpy.context.view_layer.update()
        p = e.wurzel.matrix_world @ B.Vector((0, 0.05, 4.0))
        g.wurzel.rotation_euler = e.wurzel.rotation_euler
        g.wurzel.location = p + B.Vector((0, 0, -2.25 + 0.10 * abs(B.welle(t, 0.95))))
        beide(g, (0.4, 0.1, -1.0))
        B.glotzen(g, 1)
        B.kopf_drehen(g, 0.6 * B.welle(t, 0.95))
        w = B.weich(t, AL, AL + 0.1)
        for i, f in enumerate(fs):
            B.glotzen(f, 1 - w)
            blick(f, 0, 5.0, 0.8 * (1 - w))
            B.tanzen(f, t + 0.263 * 2 * (i % 2), 1.9, w)
            B.bruellen(f, 0, 0.5 * w)
    return Szene(*kam(0, -7.6, 4.5, 1.51, 34), posieren, 3.4, dict(alle=AL))


def _korbszene():
    """Schuechtern haelt sie Gus den Korb hin, scharrt mit dem Fuss."""
    li = _disco()
    e = fritteuse(korb=False, pos=(1.35, 3.8, 0), drehung=-0.80, ausdruck="froh")
    g = _gus(-1.55, 3.2, 1.05)
    ko = _korb(None, 0.95)
    hz = F.leer("herz", (0, 0, 0))
    for sx in (-1, 1):
        F.klotz("herz", (sx * 0.11, 0, 0.02), (0.11, 0.05, 0.20), (1.0, 0.30, 0.50, 1), bevel=0.05, eltern=hz, rot=(0, sx * 0.75, 0), glut=0.5)
    for sx in (-1, 1):
        F.klotz("baeckchen", (sx * 0.62, -0.70, -0.22), (0.14, 0.02, 0.08), (1.0, 0.52, 0.60, 1), bevel=0.02, eltern=e.kopf)
    HI = 0.5

    def posieren(t):
        li(t, 1.0)
        ruhe([e, g], t)
        w = B.weich(t, HI, HI + 0.3)
        beide(e, (0.1, -0.45 - 0.5 * w, -0.75 + 0.7 * w), (-0.30, -0.95, 0.05))
        p = (hand(e, 0) + hand(e, 1)) / 2
        ko.location = p + B.Vector((-0.15, -0.1, 0.35))
        ko.rotation_euler = (0, 0, -0.8)
        hz.location = p + B.Vector((-0.55, -0.6, 1.75 + 0.12 * B.welle(t, 1.0)))
        hz.scale = (max(0.01, w) * 1.3,) * 3
        e.wurzel.rotation_euler.y += 0.05 * B.welle(t, 0.7)
        for a in e.augen:
            a.scale.z *= 0.8 + 0.2 * (B.welle(t, 1.1) > -0.5)
        # Zehenspitze malt Kreise
        e.hueften[1].rotation_euler.x += 0.35 + 0.15 * B.welle(t, 1.0)
        e.hueften[1].rotation_euler.y += 0.20 * math.cos(t * math.tau)
        B.glotzen(g, B.weich(t, HI, HI + 0.15))
        blick(g, 1.2, 3.5, 0.3)
        B.arm(g, 0, (0.3, -0.5, -0.5), (-0.4, -0.7, 0.7))
    return Szene(*kam(0, -5.0, 3.9, 1.48, 35), posieren, 2.6, dict(hin=HI))


def _paartanz():
    """Gus und die Fritteuse tanzen, der Ketchup spritzt (gus)."""
    li = _disco()
    g = _gus(-1.25, 3.0, 0.15)
    e = fritteuse(korb=False, pos=(1.35, 3.9, 0), drehung=-0.15, ausdruck="froh")
    for i in range(9):
        a = i * 2.4
        formen.prisma("ketchuppfuetze", [(x * 1.25 + 0.5 * math.cos(a) * (i / 4), y + 2.9 + 0.3 * math.sin(a) * (i / 4)) for x, y in formen.scheibe(0.45 + 0.08 * (i % 3), 18)], 0.09, 0.105 + 0.001 * i, KETCHUP, None, 0.0)
    F.klotz("ketchupkleks", (0.25, 0.0, 0.98), (0.48, 0.62, 0.12), KETCHUP, bevel=0.12, seg=4, eltern=g.kopf)
    sp = [_spritzer(12, (KETCHUP, (0.96, 0.16, 0.10, 1)), 0.11) for _ in range(2)]

    def posieren(t):
        li(t)
        ruhe([g, e], t)
        # Zwei Takte Seitschritt, dann eine Drehung
        ph = (t * 0.95) % 2
        dr = math.tau * B.weich(ph, 1.25, 1.85)
        for f, s in ((g, 1), (e, -1)):
            B.tanzen(f, t, 1.9, 1)
            f.wurzel.rotation_euler.z += s * dr
            B.bruellen(f, 0, 0.55)
            B.huepfen(f, t, 1.9, 0.25)
        for a in g.augen:
            a.scale.z *= 0.45
        for i, s in enumerate(sp):
            s((t * 0.95 + 0.5 * i) % 1 * 0.8, (-1.2, 2.8, 0.15), 1.5, 4.5, 0.1)
    return Szene(*kam(0, -5.6, 3.9, 1.50, 34), posieren, 3.0)


# ------------------------------------------------------------ Das Ende
def _sonne():
    """Die Fritteuse huepft in den Sonnenuntergang."""
    D.tag(himmel=(1.0, 0.58, 0.36, 1), licht=((1.0, 0.72, 0.58, 1), 0.50), wolken=False, seed=172)
    F.klotz("hochhimmel", (0, 39, 40), (70, 0.3, 50), (1.0, 0.58, 0.36, 1), bevel=0, glut=0.30)
    for i, (z, c) in enumerate(((1.5, (1.0, 0.80, 0.42, 1)), (6.5, (1.0, 0.68, 0.38, 1)))):
        F.klotz("abendstreif", (0, 38.5 - 0.1 * i, z), (60, 0.1, 2.5), c, bevel=0, glut=0.35)
    so = F.kugel("abendsonne", (0, 37, 7.0), 5.6, (1.0, 0.90, 0.42, 1), 4, glut=1.3)
    so.scale.y = 0.6
    F.klotz("weg", (0, 20, 0.0), (1.9, 17, 0.06), (0.97, 0.80, 0.60, 1), bevel=0)
    for i in range(4):
        for sx in (-1, 1):
            R.haus(sx * (4.6 + 0.3 * i), 8.5 + 6.0 * i, b=1.9, h=5.0 + (i * 7 % 3), tiefe=1.6, reihen=2, seed=i * 2 + (sx > 0), wand=D.HAUSFARBEN[(i * 2 + (sx > 0)) % 6], fenster_an=0, glas=(1.0, 0.84, 0.56, 1))
    e = fritteuse(pos=(0, 6, 0), drehung=PI, ausdruck="froh")
    fs = [P("papa", -1.75, 1.6, PI - 0.25, "froh"), P("schwester", 1.75, 1.6, PI + 0.25, "froh")]
    hz = []
    for i in range(4):
        h = F.leer("herz")
        for sx in (-1, 1):
            F.klotz("herz", (sx * 0.16, 0, 0), (0.15, 0.05, 0.28), (1.0, 0.26, 0.46, 1), bevel=0.07, eltern=h, rot=(0, sx * 0.75, 0), glut=0.5)
        hz.append(h)

    def posieren(t):
        ruhe([e] + fs, t)
        y = 6.5 + 4.6 * t
        q = (t * 1.5) % 1
        e.wurzel.location = (0.5 * B.welle(t, 0.75), y, 1.5 * math.sin(PI * q))
        e.wurzel.scale.z *= 1 - 0.12 * math.exp(-q * 10)
        for i in (0, 1):
            e.hueften[i].rotation_euler.x += (-1, 1)[i] * 0.6 * math.sin(PI * q) * (-1) ** int(t * 1.5)
        B.arm(e, 0, (0.7, 0, 0.8), (0.4 * B.welle(t, 2.2), 0, 1.0))
        B.arm(e, 1, (0.9, 0, -0.1), (0.5, 0, -0.5))
        for i, f in enumerate(fs):
            B.arm(f, i, (0.6, -0.1, 0.9), (0.5 * B.welle(t, 1.9, i), 0, 1.0))
        for i, h in enumerate(hz):
            a = (t * 0.6 + i / 4) % 1
            h.location = (e.wurzel.location.x + 0.9 * math.sin(i * 2.4 + 2 * a), y - 0.5, 4.4 + 2.8 * a)
            h.scale = (math.sin(PI * a) * 1.2 + 0.01,) * 3
    return Szene(*kam(0, -5.4, 3.5, 1.55, 35), posieren, 2.8)


def _vogelschatten():
    h = F.leer("moewenschatten")
    c = (0.16, 0.13, 0.16, 1)
    formen.prisma("schatten", [(x * 0.35, y * 0.95) for x, y in formen.scheibe(1, 20)], 0, 0.01, c, h, 0.0)
    for s in (-1, 1):
        formen.prisma("schatten", [(0, 0.35), (s * 1.2, 0.62), (s * 2.2, 0.10), (s * 1.2, 0.10), (0, -0.35)][::s], 0.002, 0.012, c, h, 0.0)
    formen.prisma("schatten", [(-0.14, -0.85), (0.14, -0.85), (0, -1.35)][::-1], 0, 0.01, c, h, 0.0)
    return h


def _goldbraun():
    """Gus ist knusprig, ab "schatten" kreist ein Moewenschatten um ihn."""
    _strasse(19)
    g = _gus(0, 3.4)
    _goldgus(g)
    sch = _vogelschatten()
    kr = [F.klotz("kruemel", (0, 0, 0), (0.05, 0.04, 0.04), KRUEMEL[i % 2], bevel=0.01) for i in range(9)]
    da = [F.kugel("dampf", (0, 0, 0), 0.16, (1, 1, 1, 1), 2) for _ in range(7)]
    SC = 1.0

    def posieren(t):
        ruhe([g], t)
        # betrachtet seine Arme, es knirscht
        k = 1 - B.weich(t, SC + 0.2, SC + 0.35)
        ruck = round(2.0 * B.welle(t, 0.9)) / 2.0
        beide(g, (0.6, -0.6, -0.15), (0.05, -0.9, 0.35 + 0.15 * ruck))
        g.kopf.rotation_euler.x += 0.22 * k
        B.kopf_drehen(g, 0.45 * ruck * k)
        B.glotzen(g, 1)
        g.kopf.rotation_euler.x -= 0.30 * (1 - k)
        a = 1.2 + 2.6 * (t - SC)
        w = B.weich(t, SC - 0.3, SC)
        sch.location = (1.5 * math.cos(a), 1.7 + 0.9 * math.sin(a), 0.03)
        sch.rotation_euler.z = a + PI
        sch.scale = (0.75 + 0.15 * B.welle(t, 1.5), 0.75, 1)
        _zeigen(sch, w > 0.05)
        for i, o in enumerate(kr):
            q = (t * 0.9 + i / 9) % 1
            o.location = (0.9 * math.sin(i * 2.4), 2.9, max(0.05, 2.3 - 5 * q * q))
            o.rotation_euler = (4 * q, 3 * q, 0)
        for i, o in enumerate(da):
            q = (t * 0.7 + i / 7) % 1
            o.location = (0.9 * math.sin(i * 2.4), 3.7, 3.4 + 1.9 * q)
            o.scale = (0.4 + 1.0 * q - 1.3 * q ** 4,) * 3
    return Szene(*kam(0, -4.8, 3.7, 1.46, 35), posieren, 2.6, dict(schatten=SC))


def _wehe():
    """Don't you dare! Gus nah, schaut hoch, die Moewe schiebt sich von oben
    ins Bild."""
    _strasse(19)
    g = _gus(-0.25, 3.0, 0.1)
    _goldgus(g)
    m = moewe(pos=(1.0, 3.6, 4.6), drehung=-0.45)
    m.wurzel.scale = [q * 0.72 for q in m.wurzel.scale]
    m.grundstellung()

    def posieren(t):
        ruhe([g, m], t)
        B.bruellen(g, t, 1)
        g.kopf.rotation_euler.x -= 0.22
        blick(g, 1.2, 1.5, 0.35)
        for a in g.augen:                                     # Blick nach oben
            for o in a.children:
                o.location.z = o.location.z
        B.arm(g, 1, (0.3, -0.8, 0.55), (0.15, -0.5, 1.0))
        B.faust(g, t, 0, 1)
        w = B.weich(t, 0.25, 0.7)
        m.wurzel.location = (1.25, 3.3, 6.6 - 2.1 * w + 0.15 * B.welle(t, 1.6))
        m.wurzel.rotation_euler.x += 0.25
        fl = B.welle(t, 3.2)
        beide(m, (1.0, 0.1, 0.25 + 0.6 * fl), (1.0, 0.1, 0.1 + 0.9 * fl))
        for h in m.hueften:
            h.rotation_euler.x += 0.9
        m.kopf.rotation_euler.x += 0.25
        blick(m, -0.25, 1.5, 0.5)
    return Szene(*kam(0.1, -3.4, 4.0, 1.60, 35), posieren, 2.0)


def _streit():
    """Schluss: der goldbraune Gus gegen die Moewe."""
    sz = S.streit("moewe")
    g = F.ALLE["gus"]
    GG._helm(g)
    _goldgus(g)
    return sz


def fries16(aktion="alle"):
    """alle        alle stopfen Pommes, hinten stampfen riesige Huehnerbeine
    schule      FRIES + FRIES = FRIES an der Tafel
    zahnarzt    er steckt dem Patienten eine Fritte nach der anderen rein
    beilage     Teller Pommes, kleiner Teller Pommes als SIDE
    hochzeit    der Onkel heiratet die Kartoffel, alle heulen
    salat       bei "biss" isst sie Salat, alle erstarren, Fritten fallen
    kommt       die Fritteuse huepft heran, bei "landet" steht sie auf den
                Daechern
    frittiert   bei "sofa" und "auto" fliegen sie goldbraun heraus
    kotfluegel  Papa, "biss", dann nickt er
    platzt      die Wand, Karotte als Schwert, Stirnband, Marken wie gusgegen (gus)
    joggt       Gus joggt auf die Kamera zu, schnauft im Takt (gus)
    diaet       nah, Karotte in der Faust (gus)
    brokkoli    Marken brokkoli, brokkoli_knusprig, brokkoli_trifft (Helm)
    wuerfe      schuh, wanne, jeweils auch _knusprig und _trifft
    ketchup     kopfueber getunkt bei "tunkt" und "nochmal" (gus)
    snack       nur das Gesicht schaut aus dem Ketchup (gus)
    springt     "springt", "platsch" ins Oel, ab "boxt" Beulen von innen
    bein        Disco, nah: ein Huehnerbein wippt
    tanzen      Disco: erst die Fritteuse, Gus schaut oben raus, ab "alle" alle
    korb        bei "hin" haelt sie ihm schuechtern den Korb hin
    paartanz    Gus und sie tanzen im Ketchup (gus)
    sonne       sie huepft in den Sonnenuntergang
    goldbraun   ab "schatten" kreist der Moewenschatten
    wehe        nah, die Moewe kommt von oben (gus)
    streit      Keilerei mit der Moewe, Marken wie streit (gus)"""
    return dict(alle=_alle, schule=_schule, zahnarzt=_zahnarzt, beilage=_beilage, hochzeit=_hochzeit, salat=_salat, kommt=_kommt, frittiert=_frittiert,
                kotfluegel=_kotfluegel, platzt=_platzt, joggt=_joggt, diaet=_diaet, brokkoli=lambda: _wurf("brokkoli"), wuerfe=lambda: _wurf("wuerfe"),
                ketchup=_ketchup, snack=_snack, springt=_springt, bein=_bein, tanzen=_tanzen, korb=_korbszene, paartanz=_paartanz, sonne=_sonne,
                goldbraun=_goldbraun, wehe=_wehe, streit=_streit)[aktion]()
