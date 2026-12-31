import bpy
"""Gus, die wiederkehrende Nebenfigur der englischen Reihe.

Er ist NICHT die Hauptfigur. Er hat in jeder Folge einen eigenen, im
Hintergrund mitlaufenden Strang und geraet am Ende jeder Folge mit irgendwem
aneinander.

DIE EINFLUSSREGEL, und die ist der Grund, warum er die Serie nicht kapert:
Gus wirkt auf die Haupthandlung ausschliesslich ueber einen GEGENSTAND oder
einen MOMENT, nie ueber eine ENTSCHEIDUNG. Erlaubt ist: er laesst etwas
fallen, das die Hauptfigur spaeter aufhebt; er versperrt einen Weg; er
bruellt eine Warnung, die keiner ernst nimmt; sein Krach deckt ein Geraeusch
zu. Nicht erlaubt ist: er rettet jemanden, er erklaert die Regel, er loest
etwas auf, er trifft eine Wahl, von der die Haupthandlung abhaengt.
Faustregel beim Schreiben: Streicht man Gus aus der Folge, muss die
Haupthandlung noch funktionieren, nur eine Kleinigkeit fehlt dann.

Der Name ist bewusst kurz und ohne Sonderzeichen, damit ihn ein
englischsprachiges Publikum in die Kommentare tippen kann.

Sein Aussehen ist festgeschrieben und darf je Folge NICHT variiert werden,
sonst ist er nicht wiedererkennbar. Das ist der ganze Zweck der Figur.
"""
import random, math
import figur as F

AUSSEHEN = dict(
    haut="geroetet",
    hemd=(0.78, 0.36, 0.14, 1),      # rostorange, sticht in jeder Szene heraus
    hose=(0.26, 0.24, 0.22, 1),
    haar_stil="glatze",
    haar_farbe="grau",
    schnauzer=(0.31, 0.25, 0.21, 1), # braunstichig, ein Stueck. Neutralgrau liest sich auf Haut als Metall.
    ausdruck="wut",                  # immer, ausnahmslos
    gross=0.88,                      # einen Kopf kleiner als alle anderen
)

# Haltungen. arm_winkel schwenkt seitlich, arm_vor nach vorn.
TUN = {
    "shaking_fist": dict(arm_winkel=(0.05, 2.45), arm_vor=(0.0, 0.0),   drehung=0.20),
    "pointing":     dict(arm_winkel=(0.05, 0.25), arm_vor=(0.0, -1.45), drehung=-0.30),
    "arms_crossed": dict(arm_winkel=(0.30, 0.30), arm_vor=(-1.25, -1.25), drehung=0.0),
    "stomping":     dict(arm_winkel=(0.12, 0.12), arm_vor=(-0.55, 0.55), drehung=0.9),
    "lurking":      dict(arm_winkel=(0.08, 0.08), arm_vor=(0.0, 0.0),   drehung=1.5),
    "throwing":     dict(arm_winkel=(0.05, 2.0),  arm_vor=(0.0, -0.7),  drehung=-0.6),
}


def bauen(pos=(0, 0, 0), tun="shaking_fist", drehung=None, blick=(0.0, 0.0)):
    t = TUN[tun]
    p = dict(AUSSEHEN)
    p["arm_winkel"] = t["arm_winkel"]
    p["arm_vor"] = t["arm_vor"]
    return F.figur(name="gus", pos=pos,
                   drehung=t["drehung"] if drehung is None else drehung,
                   blick=blick, **p)


def cameo(plaetze, seed):
    """Waehlt Hintergrundplatz und Haltung.

    plaetze ist eine Liste von (x, y, z, drehung) der Stellen, an denen er in
    dieser Szene stehen kann, ohne die Haupthandlung zu verdecken. Die Wahl
    haengt am Startwert der Folge, ist also reproduzierbar: derselbe Seed
    ergibt dieselbe Wahl, auch nach einem Neurender."""
    rnd = random.Random(seed)
    return rnd.choice(list(plaetze)), rnd.choice(list(TUN))


def kugel(name, loc, r, farbe, unterteilung=2):
    """Runder Brocken. Fuer die Staubwolke, Quader lesen sich dort als Kisten."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=unterteilung,
                                          location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (r, r, r)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    bpy.ops.object.shade_smooth()
    o.data.materials.append(F.mat(name, farbe))
    o.color = farbe
    return o


def keilerei(pos=(0, 0, 0), groesse=1.0, seed=0):
    """Die Staubwolke am Ende jeder Folge.

    Comicraufe, keine Gewaltdarstellung: eine wabernde Wolke, aus der Arme
    und Beine herausschauen. Die Brocken sind Kugeln, nicht Quader: als
    Quader sah die Wolke aus wie ein Stapel Kartons.
    Gibt (teile, posieren) zurueck, posieren(t) setzt den Frame fuer t 0..1."""
    rnd = random.Random(900 + seed)
    wolke, glieder = [], []
    for i in range(11):
        a = i / 11.0 * math.tau
        r = groesse * rnd.uniform(0.40, 0.76)
        wolke.append((kugel("staub",
                            (pos[0] + math.cos(a) * r,
                             pos[1] + rnd.uniform(-0.25, 0.25) * groesse,
                             pos[2] + 0.95 * groesse + math.sin(a) * r * 0.70),
                            groesse * rnd.uniform(0.34, 0.52),
                            (0.90, 0.88, 0.84, 1)),
                      a, r, rnd.uniform(1.4, 2.6)))
    for dx, dz, c in ((-1.05, 0.55, F.HAUT["geroetet"]), (1.10, 0.28, F.HAUT["hell"]),
                      (-0.90, -0.48, (0.26, 0.24, 0.22, 1)),
                      (1.00, -0.58, (0.30, 0.35, 0.50, 1))):
        glieder.append((F.klotz("glied",
                                (pos[0] + dx * groesse, pos[1] - 0.15,
                                 pos[2] + (0.95 + dz) * groesse),
                                (groesse * 0.15, groesse * 0.15, groesse * 0.34),
                                c, bevel=0.06, seg=3),
                        dx, dz, rnd.uniform(2.0, 3.4)))

    def posieren(t):
        for o, a, r, v in wolke:
            o.location.x = pos[0] + math.cos(a + t * math.tau * v * 0.35) * r
            o.location.z = (pos[2] + 0.95 * groesse
                            + math.sin(a + t * math.tau * v * 0.35) * r * 0.70)
            s = 1.0 + 0.20 * math.sin(t * math.tau * v)
            o.scale = (s, s, s)
        for o, dx, dz, v in glieder:
            ph = t * math.tau * v
            o.location.x = pos[0] + dx * groesse * (1.0 + 0.18 * math.sin(ph))
            o.location.z = (pos[2] + (0.95 + dz) * groesse
                            + 0.24 * groesse * math.sin(ph * 1.3))
            o.rotation_euler = (0, math.sin(ph) * 1.0, 0)
    return [o for o, *_ in wolke] + [o for o, *_ in glieder], posieren
