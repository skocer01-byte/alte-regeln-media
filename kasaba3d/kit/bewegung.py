"""Einfache Bewegung fuer die Klotzfiguren.

Alles hier ist eine reine Funktion der Zeit in Sekunden. Es gibt keine
Keyframes und keinen Zustand, der von Bild zu Bild mitlaeuft. Deshalb darf
man jedes Bild einzeln, in jeder Reihenfolge und auf mehreren Rechnern
gleichzeitig rendern.

Aufbau je Bild:

    f.zuruecksetzen()             # Ruhelage
    leben(f, t, phase)            # Atmen, Blinzeln, kleines Schwanken
    reden(f, t) / gehen(...)      # was die Figur gerade tut

Die Funktionen addieren auf die Ruhelage, sie lassen sich also stapeln.
Seite 0 ist die linke, Seite 1 die rechte Schulter aus Bildsicht.
"""
import math
from mathutils import Euler, Vector, Matrix

UNTEN = Vector((0, 0, -1))


def weich(t, a, b):
    """0 vor a, 1 nach b, dazwischen weich."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def misch(a, b, w):
    return a + (b - a) * w


def welle(t, hz, phase=0.0):
    return math.sin(t * hz * math.tau + phase)


# ------------------------------------------------------------ Dauerbewegung
def leben(f, t, phase=0.0, staerke=1.0):
    """Atmen, Schwanken, Blinzeln. Gehoert auf JEDE Figur im Bild, sonst
    liest sie sich als Pappaufsteller."""
    s = staerke
    f.kopf.location.z += 0.022 * s * welle(t, 0.32, phase)
    f.kopf.rotation_euler.y += 0.020 * s * welle(t, 0.19, phase * 1.7)
    f.kopf.rotation_euler.z += 0.060 * s * welle(t, 0.13, phase * 2.3)
    f.wurzel.rotation_euler.y += 0.008 * s * welle(t, 0.16, phase)
    for i, sch in enumerate(f.schultern):
        sch.rotation_euler.x += 0.030 * s * welle(t, 0.32, phase + 0.6 + i)
    blinzeln(f, t, phase)


def blinzeln(f, t, phase=0.0, abstand=2.9):
    """Zwei Zehntelsekunden Lid zu, alle knapp drei Sekunden."""
    x = (t + phase * 1.37) % abstand
    if x < 0.18:
        zu = max(0.07, abs(x - 0.09) / 0.09)
        for o in f.augen:
            o.scale.z *= zu


def reden(f, t, laut=1.0, hz=3.1):
    """Mund klappt auf und zu, der Kopf nickt mit. laut 0 ist still."""
    if laut <= 0:
        return
    auf = abs(welle(t, hz * 0.5)) * (0.55 + 0.45 * abs(welle(t, 0.7, 1.1)))
    for o in f.mund:
        o.scale.z *= 1.0 + 4.0 * laut * auf
    f.kopf.rotation_euler.x += 0.07 * laut * welle(t, hz * 0.5, 0.4)


def sprechen(f, t, zeiten):
    """Mund nach echten Sprechzeiten, zeiten ist eine Liste (ab, bis) in
    Szenensekunden, am besten ein Eintrag je Wort. Ausserhalb ist der Mund
    zu, egal was die Szene vorher mit ihm gemacht hat."""
    offen = 0.0
    for ab, bis in zeiten:
        if ab - 0.04 <= t <= bis + 0.05:
            # Ein Wort ist mindestens einmal auf und zu, lange Woerter oefter
            n = max(1, round((bis - ab) / 0.17))
            x = min(1.0, max(0.0, (t - ab) / max(0.05, bis - ab)))
            offen = 0.25 + 0.75 * abs(math.sin(x * n * math.pi))
            break
    if hasattr(f, "schnabel"):
        return f.schnabel(offen)
    for o in f.mund:
        halb = max(v.co.z for v in o.data.vertices)
        _, _, ruhe = f.grund[o.name]
        # Kleine Muender gehen weit auf, das Grinsen klappt nur etwas nach
        o.scale.z = ruhe.z * misch(1.0, max(1.35, 0.15 / halb), offen)
        o.scale.x = ruhe.x * misch(1.0, 0.85, offen)
    f.kopf.rotation_euler.x += 0.06 * offen
    f.kopf.location.z += 0.03 * offen


def kopf_drehen(f, seite=0.0, neigen=0.0):
    """seite in Radiant um die Hochachse, neigen positiv heisst nach oben."""
    f.kopf.rotation_euler.z += seite
    f.kopf.rotation_euler.x -= neigen


# ------------------------------------------------------------------- Arme
def arm(f, i, oben, unten=None, w=1.0):
    """Arm nach Richtung stellen statt nach Winkeln.

    oben ist die Richtung des Oberarms, unten die des Unterarms, beide im
    System der Figur: -y ist vorn, z ist oben, x ist aussen (fuer beide
    Seiten gleich, wird gespiegelt). w blendet von der jetzigen Haltung."""
    sx = (-1, 1)[i]
    o = Vector((oben[0] * sx, oben[1], oben[2])).normalized()
    u = o if unten is None else Vector((unten[0] * sx, unten[1], unten[2])).normalized()
    q1 = UNTEN.rotation_difference(o)
    q2 = UNTEN.rotation_difference(q1.inverted() @ u)
    for g, q in ((f.schultern[i], q1), (f.ellenbogen[i], q2)):
        alt = g.rotation_euler.to_quaternion()
        g.rotation_euler = alt.slerp(q, w).to_euler("XYZ")


def arm_zu(f, i, punkt, w=1.0):
    """Gestreckter Arm zeigt auf einen Punkt in Weltkoordinaten."""
    wz = f.wurzel
    m = Matrix.LocRotScale(wz.location, wz.rotation_euler, wz.scale)
    d = m.inverted() @ Vector(punkt) - f.schultern[i].location
    d.x *= (-1, 1)[i]
    arm(f, i, d, w=w)


def verschraenken(f, w=1.0):
    """Verschraenkte Arme. Die Unterarme liegen uebereinander vor der Brust,
    der eine etwas hoeher und weiter vorn, sonst stecken sie ineinander."""
    arm(f, 0, (0.10, -0.80, -0.78), (-1.0, -0.10, 0.10), w)
    arm(f, 1, (0.10, -1.00, -0.42), (-1.0, -0.16, -0.10), w)


def faust(f, t, i=1, w=1.0, hz=2.6):
    """Geballte Faust neben dem Kopf schuetteln."""
    s = 0.30 * welle(t, hz)
    arm(f, i, (0.95, -0.35, 0.15), (0.25 + s, -0.30 + 0.5 * s, 1.0), w)


# ------------------------------------------------------------------ Laufen
def gehen(f, t, hz=1.5, w=1.0, stampfen=0.0, arme=(True, True)):
    """Beine und Arme schwingen gegenlaeufig, der Koerper wippt.

    Bewegt die Figur NICHT von der Stelle, das macht weg(). stampfen hebt
    die Knie hoeher und laesst den Koerper haerter aufkommen."""
    ph = t * hz * math.tau
    aus = (0.48 + 0.22 * stampfen) * w
    f.hueften[0].rotation_euler.x += aus * math.sin(ph)
    f.hueften[1].rotation_euler.x -= aus * math.sin(ph)
    # Bei gespreizten Beinen sinkt die Huefte, sonst schweben die Fuesse
    f.wurzel.location.z -= 1.30 * f.wurzel.scale.z * (1 - math.cos(aus * math.sin(ph)))
    f.wurzel.rotation_euler.y += (0.025 + 0.05 * stampfen) * w * math.cos(ph)
    for i, an in enumerate(arme):
        if an:
            f.schultern[i].rotation_euler.x += (-1, 1)[i] * aus * 0.8 * math.sin(ph)
            f.ellenbogen[i].rotation_euler.x -= 0.35 * w


def weg(f, von, nach, a):
    """Stellt die Figur auf die Strecke von..nach und dreht sie in
    Laufrichtung. a laeuft 0 bis 1."""
    f.wurzel.location.x = misch(von[0], nach[0], a)
    f.wurzel.location.y = misch(von[1], nach[1], a)
    f.wurzel.rotation_euler.z = math.atan2(nach[0] - von[0], -(nach[1] - von[1]))


# ------------------------------------------------------------- Uebertrieben
def glotzen(f, w=1.0, raus=0.16):
    """Augen springen aus dem Kopf, Pupillen werden winzig."""
    for o in f.augen:
        klein = o in f.pupillen
        k = misch(1.0, 0.55 if klein else 1.38, w)
        o.scale.x *= k
        o.scale.z *= k
        o.scale.y *= misch(1.0, 1.0 + raus * 50, w)
        o.location.y -= raus * w * (2.05 if klein else 1.0)


def schielen(f, w=1.0):
    """Beide Pupillen zur Nase."""
    for o in f.pupillen:
        o.location.x -= math.copysign(0.07 * w, o.location.x)


def bruellen(f, t, w=1.0):
    """Mund riesig, Kopf zittert. Geht mit jeder Mundform."""
    z = 1.0 + 0.18 * welle(t, 9.0)
    for o in f.mund:
        halb = max(v.co.z for v in o.data.vertices)
        # Fester Zielwert, nicht malnehmen: reden() hat vielleicht schon gestreckt
        o.scale.z = misch(o.scale.z, 0.13 / halb * z, w)
        o.scale.x *= misch(1.0, 1.35, w)
    f.kopf.rotation_euler.y += 0.05 * w * welle(t, 8.3)
    f.kopf.location.z += 0.03 * w * welle(t, 11.0)


def huepfen(f, t, hz=1.6, hoch=0.6, w=1.0):
    """Huepfen mit Stauchen und Strecken wie im Comic."""
    a = (t * hz) % 1.0
    luft = 4 * a * (1 - a)
    f.wurzel.location.z += hoch * luft * w
    s = 1.0 + w * (0.14 * luft - 0.16 * max(0.0, 1 - 7 * min(a, 1 - a)))
    f.wurzel.scale.z *= s
    f.wurzel.scale.x *= 1 / math.sqrt(s)
    f.wurzel.scale.y *= 1 / math.sqrt(s)


def zappeln(f, t, w=1.0, hz=3.2):
    """Panik: Arme hoch und wedeln, Beine strampeln."""
    for i in (0, 1):
        s = welle(t, hz, i * 1.9)
        arm(f, i, (0.75, -0.1, 0.55 + 0.45 * s), (0.35 - 0.55 * s, -0.2, 1.0), w)
        f.hueften[i].rotation_euler.x += (-1, 1)[i] * 0.55 * w * welle(t, hz)
    f.wurzel.rotation_euler.y += 0.07 * w * welle(t, hz * 0.5)


def tanzen(f, t, hz=1.9, w=1.0):
    """Alberner Tanz im Takt. hz sind Schlaege je Sekunde, 1.9 passt auf
    114 bpm. Eigene Schrittfolge, kein Emote aus einem Spiel."""
    ph = t * hz
    seite = math.sin(ph * math.pi)
    f.wurzel.rotation_euler.y += 0.16 * seite * w
    f.wurzel.location.x += 0.16 * seite * w
    f.wurzel.location.z += 0.16 * abs(math.cos(ph * math.pi)) * w
    f.kopf.rotation_euler.y -= 0.34 * seite * w
    f.kopf.location.x += 0.10 * seite * w
    oben = seite > 0
    k = abs(seite) ** 0.5
    for i in (0, 1):
        hoch = k if (i == 1) == oben else -k
        arm(f, i, (0.8, -0.25, 0.75 * hoch), (0.45, -0.45, 0.9 * hoch), w)
        f.hueften[i].rotation_euler.y += -0.22 * seite * w
        f.hueften[i].rotation_euler.x -= 0.5 * max(0.0, hoch) * w


def strecken(f, a):
    """Ausgiebig recken, a laeuft 0 bis 1. Arme hoch, lang machen, dann den
    Ruecken nach beiden Seiten knacken lassen, bei 0.55 und bei 0.75."""
    w = weich(a, 0.0, 0.18) * (1 - weich(a, 0.86, 1.0))
    for i in (0, 1):
        arm(f, i, (0.30, -0.05, 1.0), (-0.15, 0.0, 1.0), w)
    f.wurzel.scale.z *= 1 + 0.14 * weich(a, 0.1, 0.35) * w
    knack = weich(a, 0.50, 0.55) - 2 * weich(a, 0.70, 0.75) + weich(a, 0.88, 0.98)
    f.wurzel.rotation_euler.y += 0.30 * knack
    f.kopf.rotation_euler.y += 0.35 * knack


def hand_auf(f, t, w=1.0, i=1):
    """Hand aufhalten und ungeduldig wippen."""
    arm(f, i, (0.35, -0.8, -0.45), (0.25, -1.0, 0.10 + 0.10 * welle(t, 1.7)), w)


def umfallen(f, a, hinten=True):
    """Steif wie ein Brett umkippen, a laeuft 0 bis 1, mit Nachfedern."""
    if a < 0.7:
        w = (a / 0.7) ** 2.4
    else:
        w = 1.0 - 0.09 * abs(math.sin((a - 0.7) / 0.3 * math.tau)) * (1 - a) / 0.3
    f.wurzel.rotation_euler.x += (-1.0 if hinten else 1.0) * w * math.pi / 2
    f.wurzel.location.z += 0.42 * f.wurzel.scale.z * w


def sitzen(f, hoehe=0.90, w=1.0):
    """Hinsetzen auf eine Sitzflaeche in hoehe. Die Beine zeigen steif nach
    vorn, wie bei einer Spielfigur. Zuerst aufrufen, Arme und Kopf danach."""
    s = f.wurzel.scale.z
    f.wurzel.location.z += w * (hoehe + 0.24 * s - 1.30 * s)
    for i in (0, 1):
        f.hueften[i].rotation_euler.x += -1.5 * w
        f.hueften[i].rotation_euler.z += (-1, 1)[i] * 0.10 * w


# ------------------------------------------------------------- Gegenstaende
def fallen(t, von, boden, g=22.0, sprung=0.35):
    """Hoehe eines fallenden Gegenstands mit Huepfern. Gibt (z, gelandet)
    zurueck, gelandet ist die Zeit des ersten Aufpralls.

    g liegt ueber der echten Erdbeschleunigung: eine Einheit sind 25 cm,
    echte 39 Einheiten je Quadratsekunde sind im Video zu schnell zum
    Mitlesen, 22 wirkt richtig."""
    h = von - boden
    t1 = math.sqrt(2 * h / g)
    if t <= 0:
        return von, t1
    if t < t1:
        return von - 0.5 * g * t * t, t1
    v, r = g * t1 * sprung, t - t1
    for _ in range(4):
        d = 2 * v / g
        if r < d:
            return boden + v * r - 0.5 * g * r * r, t1
        r -= d
        v *= sprung
    return boden, t1
