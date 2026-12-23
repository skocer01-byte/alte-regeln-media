#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pruefen.py — ein fertiges Short pruefen, bevor es hochgeladen wird.

Die Pruefung laeuft ueber die gerenderte Datei, nicht ueber die Zutaten.
Was hier durchfaellt, faellt sonst erst nach dem Hochladen auf.

Aufruf
------
    python3 pruefen.py --video ../f01/build/folge01.mp4
    python3 pruefen.py --video ../f01/build/folge01.mp4 --szenen ../f01/szenen.json
    python3 pruefen.py --video folge01.mp4 --plattform tiktok

Pruefpunkte
-----------
1. Technik      Aufloesung, Bildrate, Codec, Farbformat, Tonspur, Dauer, Groesse
2. Lautheit     integriert (LUFS) und True Peak (dBTP) ueber ffmpeg ebur128
3. Sichere Zone ragt Untertiteltext unter die Bedienelemente der Plattform
4. Schwarzbild  erstes Bild, letztes Bild, Bilder an den Szenenuebergaengen
5. Standbild    Strecken ohne Bewegung, Hinweis auf einen eingefrorenen Clip
6. Laenge       nur mit --szenen: Videolaenge gegen die Szenendauern
7. Cover        taugt das erste Bild als Vorschaubild

Jeder Punkt meldet eine Zeile mit OK, WARNUNG oder FEHLER. Am Ende steht eine
Zusammenfassung. Der Rueckgabewert ist 1, sobald ein FEHLER dabei ist, sonst 0.
Damit laesst sich die Pruefung vor das Hochladen haengen.

Quellen fuer die sicheren Zonen stehen bei SICHERE_ZONEN weiter unten.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("FEHLER: numpy fehlt. Bitte 'pip install numpy'.")

try:
    from PIL import Image, ImageFilter
except ImportError:
    Image = None
    ImageFilter = None


# ------------------------------------------------------------- Sollwerte

SOLL_BREITE = 1080
SOLL_HOEHE = 1920
SOLL_FPS = 30.0
FPS_TOLERANZ = 0.05
SOLL_CODEC = "h264"
SOLL_PIXFMT = "yuv420p"

MIN_DAUER = 3.0                 # Sekunden
MAX_DAUER = 15 * 60.0
WARN_GROESSE_MB = 200.0

LUFS_MIN = -16.0                # Zielbereich der Reihe
LUFS_MAX = -13.0
TRUE_PEAK_MAX = -1.0            # dBTP

ABTASTUNG_SEKUNDEN = 2.0        # Raster fuer die Untertitelpruefung
TEXT_HELLIGKEIT = 215           # ab hier gilt ein Pixel als Schrift,
TEXT_BUNTHEIT = 34              # wenn er zugleich kaum bunt ist
TEXT_DUNKEL = 70                # Helligkeit der Kontur um die Schrift
TEXT_KONTUR_RADIUS = 3          # in Pixeln des verkleinerten Bildes
TEXT_MIN_PIXEL_ZEILE = 2        # Pixel je Bildzeile, damit sie zaehlt
TEXT_MIN_HOEHE = 8              # Bildzeilen, damit ein Band als Text gilt
TEXT_MIN_STRICHBREITE = 3.0     # mittlere Strichbreite im verkleinerten Bild
TEXT_MIN_PIXEL_BAND = 300       # Schriftpixel, damit ein Band als Text gilt

SCHWARZ_FEHLER = 16.0           # mittlere Helligkeit, darunter ist es schwarz
SCHWARZ_WARNUNG = 28.0
LEER_STREUUNG = 4.0             # Standardabweichung, darunter ist es leer

STANDBILD_FPS = 5.0
STANDBILD_SCHWELLE = 0.35       # mittlere Bilddifferenz je Pixel (0..255)
STANDBILD_SEKUNDEN = 2.0

LAENGE_TOLERANZ = 0.5           # Sekunden, darueber ein FEHLER

COVER_KONTRAST_OK = 35.0        # Standardabweichung der Helligkeit
COVER_KONTRAST_WARN = 22.0
COVER_BELEGUNG_OK = 0.25        # Anteil der Kacheln mit Zeichnung
COVER_BELEGUNG_WARN = 0.12


# ------------------------------------------------------- Sichere Zonen
#
# Zwei Stufen je Plattform, weil die veroeffentlichten Angaben auseinander
# gehen und eine einzige Zahl entweder zu viel oder zu wenig meldet.
#
#   kritisch  Bereich, den praktisch jede Quelle als ueberdeckt angibt.
#             Text darin liegt mit grosser Sicherheit unter einem
#             Bedienelement. Das ist ein FEHLER.
#   sicher    der grosszuegigere Bereich aus den Vorlagen der Plattformen
#             selbst. Text darin kann je nach Geraet und Laenge der Caption
#             verdeckt werden. Das ist eine WARNUNG.
#
# Belegt durch (abgerufen am 23.12.2026):
#
# TikTok kritisch 108/320/60/120 px
#   adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide,
#   Abschnitt "Core TikTok Dimensions"; dieselben Werte bei
#   predis.ai/resources/instagram-reel-safe-zone.
# TikTok sicher 240/660/120/120 px, Symbolspalte 180 px breit und 1080 px
#   hoch ab Unterkante: manypixels.co/blog/social-media-design/tiktok-ad-specs,
#   gemessen an den offiziellen In-Feed-Vorlagen, die TikTok unter
#   ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads zum
#   Herunterladen anbietet. TikTok selbst nennt dort keine Zahlen, nur die
#   Vorlagendateien.
# Instagram kritisch 210/310/60/84 px
#   adaptlypost.com, Abschnitt "Safe Zone for Instagram Reels".
# Instagram sicher 270/672/65/65 px, Aktionsleiste 230 px breit und 770 px
#   hoch ab Unterkante: hopperhq.com/blog/instagram-reel-size und
#   socialync.io/tools/safe-zones/instagram-reels, beide aus den
#   Prozentangaben von Meta gerundet (14 % oben, 35 % unten, 6 % seitlich).
# YouTube Shorts 120/300/60/96 px, mit ausgeklappter Beschreibung unten
#   360 px: adaptlypost.com, Abschnitt "Core YouTube Shorts Dimensions".
#
# Alle Werte beziehen sich auf 1080x1920 und werden auf die tatsaechliche
# Bildgroesse umgerechnet.

SICHERE_ZONEN = {
    "tiktok": {
        "name": "TikTok",
        "kritisch": {
            "oben": 108, "unten": 320, "links": 60, "rechts": 120,
            "saeulen": [],
        },
        "sicher": {
            "oben": 240, "unten": 660, "links": 120, "rechts": 120,
            "saeulen": [
                {"name": "Symbolspalte rechts", "breite": 180, "hoehe": 1080},
            ],
        },
    },
    "instagram": {
        "name": "Instagram Reels",
        "kritisch": {
            "oben": 210, "unten": 310, "links": 60, "rechts": 84,
            "saeulen": [],
        },
        "sicher": {
            "oben": 270, "unten": 672, "links": 65, "rechts": 65,
            "saeulen": [
                {"name": "Aktionsleiste rechts", "breite": 230, "hoehe": 770},
            ],
        },
    },
    "youtube": {
        "name": "YouTube Shorts",
        "kritisch": {
            "oben": 120, "unten": 300, "links": 60, "rechts": 96,
            "saeulen": [],
        },
        "sicher": {
            "oben": 120, "unten": 360, "links": 60, "rechts": 96,
            "saeulen": [],
        },
    },
}

BEZUG_BREITE = 1080
BEZUG_HOEHE = 1920


# ------------------------------------------------------------- Berichten

OK = "OK"
WARNUNG = "WARNUNG"
FEHLER = "FEHLER"
RANG = {OK: 0, WARNUNG: 1, FEHLER: 2}


class Bericht(object):
    """Sammelt die Zeilen und kennt am Ende den schlimmsten Befund."""

    def __init__(self):
        self.zeilen = []

    def melde(self, stufe, punkt, text):
        self.zeilen.append((stufe, punkt, text))
        print("%-7s %-14s %s" % (stufe, punkt, text))
        sys.stdout.flush()
        return stufe

    def detail(self, text):
        print("        %s" % text)
        sys.stdout.flush()

    def schlimmstes(self):
        if not self.zeilen:
            return OK
        return max((z[0] for z in self.zeilen), key=lambda s: RANG[s])

    def zaehlen(self, stufe):
        return sum(1 for z in self.zeilen if z[0] == stufe)


def schlimmer(a, b):
    return a if RANG[a] >= RANG[b] else b


# ------------------------------------------------------------- ffmpeg

def lauf(befehl, binaer=False):
    """Unterprogramm starten und Ausgabe zurueckgeben."""
    e = subprocess.run(befehl, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if binaer:
        return e.returncode, e.stdout, e.stderr.decode("utf-8", "replace")
    return (e.returncode,
            e.stdout.decode("utf-8", "replace"),
            e.stderr.decode("utf-8", "replace"))


def ffprobe_daten(video):
    code, aus, fehler = lauf([
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-print_format", "json", str(video)])
    if code != 0:
        sys.exit("FEHLER: ffprobe kann %s nicht lesen.\n%s" % (video, fehler.strip()))
    try:
        return json.loads(aus)
    except ValueError:
        sys.exit("FEHLER: ffprobe liefert kein lesbares JSON fuer %s" % video)


def bruch(text, standard=0.0):
    try:
        if "/" in text:
            z, n = text.split("/")
            n = float(n)
            return float(z) / n if n else standard
        return float(text)
    except (ValueError, AttributeError):
        return standard


def bilder_stroemen(video, vf, breite, hoehe, kanaele=3, pixfmt="rgb24"):
    """Bilder einzeln aus ffmpeg lesen, ohne das ganze Video im Speicher."""
    befehl = ["ffmpeg", "-v", "error", "-i", str(video),
              "-vf", vf, "-pix_fmt", pixfmt, "-f", "rawvideo", "-"]
    gross = breite * hoehe * kanaele
    p = subprocess.Popen(befehl, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        while True:
            roh = p.stdout.read(gross)
            if len(roh) < gross:
                break
            bild = np.frombuffer(roh, dtype=np.uint8)
            if kanaele == 1:
                yield bild.reshape(hoehe, breite)
            else:
                yield bild.reshape(hoehe, breite, kanaele)
    finally:
        try:
            p.stdout.close()
        except Exception:
            pass
        p.wait()


def einzelbild(video, zeit=None, vom_ende=None, breite=None, hoehe=None):
    """Ein einzelnes Bild als Array holen, wahlweise vom Ende her."""
    befehl = ["ffmpeg", "-v", "error"]
    if vom_ende is not None:
        befehl += ["-sseof", "%.3f" % (-abs(vom_ende))]
    elif zeit:
        befehl += ["-ss", "%.3f" % zeit]
    befehl += ["-i", str(video), "-frames:v", "1"]
    if breite and hoehe:
        befehl += ["-vf", "scale=%d:%d" % (breite, hoehe)]
    befehl += ["-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    code, roh, fehler = lauf(befehl, binaer=True)
    if code != 0 or not roh:
        return None
    if breite and hoehe:
        noetig = breite * hoehe * 3
        if len(roh) < noetig:
            return None
        return np.frombuffer(roh[:noetig], dtype=np.uint8).reshape(hoehe, breite, 3)
    return roh


def helligkeit(bild):
    """Graustufen als float32, aus einem RGB-Array."""
    b = bild.astype(np.float32)
    return 0.299 * b[:, :, 0] + 0.587 * b[:, :, 1] + 0.114 * b[:, :, 2]


# ------------------------------------------------- 1. Technik

def pruefe_technik(bericht, video, daten):
    punkt = "Technik"
    streams = daten.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = daten.get("format", {})

    if v is None:
        bericht.melde(FEHLER, punkt, "keine Videospur in der Datei")
        return FEHLER, None

    maengel = []
    breite = int(v.get("width", 0))
    hoehe = int(v.get("height", 0))
    if (breite, hoehe) != (SOLL_BREITE, SOLL_HOEHE):
        maengel.append("Aufloesung %dx%d statt %dx%d"
                       % (breite, hoehe, SOLL_BREITE, SOLL_HOEHE))

    fps = bruch(v.get("r_frame_rate", "0/0"))
    if abs(fps - SOLL_FPS) > FPS_TOLERANZ:
        maengel.append("Bildrate %.3f statt %.0f" % (fps, SOLL_FPS))

    if v.get("codec_name") != SOLL_CODEC:
        maengel.append("Codec %s statt %s" % (v.get("codec_name"), SOLL_CODEC))

    if v.get("pix_fmt") != SOLL_PIXFMT:
        maengel.append("Farbformat %s statt %s" % (v.get("pix_fmt"), SOLL_PIXFMT))

    if a is None:
        maengel.append("keine Tonspur")

    dauer = float(fmt.get("duration", v.get("duration", 0)) or 0)
    if dauer < MIN_DAUER:
        maengel.append("Dauer %.2f s unter %.0f s" % (dauer, MIN_DAUER))
    elif dauer > MAX_DAUER:
        maengel.append("Dauer %.1f s ueber %.0f min" % (dauer, MAX_DAUER / 60.0))

    groesse_mb = float(fmt.get("size", 0) or 0) / (1024.0 * 1024.0)

    kopf = ("%dx%d, %.0f fps, %s/%s, %s, %.2f s, %.1f MB"
            % (breite, hoehe, fps, v.get("codec_name"), v.get("pix_fmt"),
               "Ton %s" % a.get("codec_name") if a else "ohne Ton",
               dauer, groesse_mb))

    if maengel:
        stufe = bericht.melde(FEHLER, punkt, kopf)
        for m in maengel:
            bericht.detail("- %s" % m)
    else:
        stufe = bericht.melde(OK, punkt, kopf)

    if groesse_mb > WARN_GROESSE_MB:
        stufe = schlimmer(stufe, bericht.melde(
            WARNUNG, "Dateigroesse",
            "%.1f MB, ueber %.0f MB. Vor dem Hochladen neu kodieren."
            % (groesse_mb, WARN_GROESSE_MB)))
    else:
        bericht.melde(OK, "Dateigroesse", "%.1f MB" % groesse_mb)

    return stufe, {"breite": breite, "hoehe": hoehe, "fps": fps, "dauer": dauer}


# ------------------------------------------------- 2. Lautheit

def pruefe_lautheit(bericht, video):
    punkt = "Lautheit"
    code, aus, fehler = lauf([
        "ffmpeg", "-nostats", "-hide_banner", "-i", str(video),
        "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = fehler

    i_wert = None
    tp_wert = None
    lra = None
    # Der Summary-Block steht am Ende. Von hinten lesen, damit keine
    # Zwischenwerte aus dem laufenden Verlauf erwischt werden.
    treffer = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", text, re.M)
    if treffer:
        i_wert = float(treffer[-1])
    treffer = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", text, re.M)
    if treffer:
        tp_wert = float(treffer[-1])
    treffer = re.findall(r"^\s*LRA:\s*(-?\d+(?:\.\d+)?)\s*LU", text, re.M)
    if treffer:
        lra = float(treffer[-1])

    if i_wert is None:
        return bericht.melde(FEHLER, punkt,
                             "ebur128 liefert keine integrierte Lautheit "
                             "(keine Tonspur oder ffmpeg-Fehler)")

    teile = ["integriert %.1f LUFS" % i_wert]
    if tp_wert is not None:
        teile.append("True Peak %.1f dBTP" % tp_wert)
    if lra is not None:
        teile.append("LRA %.1f LU" % lra)
    kopf = ", ".join(teile)

    stufe = OK
    hinweise = []

    if i_wert < LUFS_MIN:
        korrektur = LUFS_MIN - i_wert
        hinweise.append("zu leise, %.1f LUFS liegt %.1f dB unter %.0f LUFS. "
                        "Korrektur: +%.1f dB"
                        % (i_wert, korrektur, LUFS_MIN, korrektur))
        stufe = WARNUNG
    elif i_wert > LUFS_MAX:
        korrektur = i_wert - LUFS_MAX
        hinweise.append("zu laut, %.1f LUFS liegt %.1f dB ueber %.0f LUFS. "
                        "Korrektur: -%.1f dB"
                        % (i_wert, korrektur, LUFS_MAX, korrektur))
        stufe = WARNUNG

    if tp_wert is not None and tp_wert > TRUE_PEAK_MAX:
        korrektur = tp_wert - TRUE_PEAK_MAX
        hinweise.append("True Peak %.1f dBTP ueber %.0f dBTP. Korrektur: -%.1f dB"
                        % (tp_wert, TRUE_PEAK_MAX, korrektur))
        stufe = WARNUNG

    if hinweise:
        bericht.melde(stufe, punkt, "%s, Zielbereich %.0f bis %.0f LUFS"
                      % (kopf, LUFS_MIN, LUFS_MAX))
        for h in hinweise:
            bericht.detail("- %s" % h)
        if i_wert < LUFS_MIN:
            bericht.detail("  ffmpeg -i EIN.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 "
                           "-c:v copy AUS.mp4")
    else:
        bericht.melde(OK, punkt, "%s, im Zielbereich" % kopf)

    return stufe


# ------------------------------------------- 3. Sichere Zone

def zonen_rechtecke(stufe_zonen, breite, hoehe):
    """Die ueberdeckten Rechtecke in Bildkoordinaten, mit Namen."""
    sx = float(breite) / BEZUG_BREITE
    sy = float(hoehe) / BEZUG_HOEHE
    r = []
    oben = int(round(stufe_zonen["oben"] * sy))
    unten = int(round(stufe_zonen["unten"] * sy))
    links = int(round(stufe_zonen["links"] * sx))
    rechts = int(round(stufe_zonen["rechts"] * sx))
    if oben > 0:
        r.append(("oben", 0, 0, breite, oben))
    if unten > 0:
        r.append(("unten", 0, hoehe - unten, breite, hoehe))
    if links > 0:
        r.append(("links", 0, 0, links, hoehe))
    if rechts > 0:
        r.append(("rechts", breite - rechts, 0, breite, hoehe))
    for s in stufe_zonen.get("saeulen", []):
        sb = int(round(s["breite"] * sx))
        sh = int(round(s["hoehe"] * sy))
        r.append((s["name"], breite - sb, hoehe - sh, breite, hoehe))
    return r


def ausweiten(maske, radius):
    """Eine Maske um radius Pixel ausweiten (Maximumfilter)."""
    if Image is not None:
        bild = Image.fromarray((maske.astype(np.uint8)) * 255)
        bild = bild.filter(ImageFilter.MaxFilter(2 * radius + 1))
        return np.asarray(bild) > 0
    # Rueckfall ohne Pillow: in beide Richtungen verschieben und veroderm
    out = maske.copy()
    for d in range(1, radius + 1):
        out[:-d, :] |= maske[d:, :]
        out[d:, :] |= maske[:-d, :]
        out[:, :-d] |= maske[:, d:]
        out[:, d:] |= maske[:, :-d]
    return out


def strichbreite(maske, y0, y1):
    """Mittlere Breite der waagerechten Striche in einem Band.

    Schrift besteht aus vielen kurzen, gleich breiten Strichen. Ein heller
    Fleck in der Zeichnung besteht aus wenigen sehr langen oder aus ein
    Pixel duennen Striche. Das trennt beides sauber.
    """
    laengen = []
    for y in range(y0, y1):
        zeile = maske[y]
        if not zeile.any():
            continue
        kanten = np.where(np.diff(np.concatenate(
            ([0], zeile.astype(np.int8), [0]))) != 0)[0]
        laengen.extend(kanten[1::2] - kanten[0::2])
    if not laengen:
        return 0.0
    return float(np.median(laengen))


def textbaender(bild):
    """Waagerechte Baender mit eingebranntem Untertiteltext finden.

    Drei Merkmale muessen zusammenkommen, sonst meldet die Pruefung bei
    jedem hellen Himmel und jeder hellen Flaeche in der Zeichnung Text:

    1. hell und kaum bunt. Die Schrift ist weiss, also liegen der groesste
       und der kleinste Farbkanal dicht beieinander.
    2. schwarze Kontur daneben. Die Untertitel tragen eine Kontur, also
       liegt neben jedem Schriftpixel ein dunkles Pixel.
    3. gleichmaessige Strichbreite und genug Pixel. Buchstaben bestehen aus
       vielen kurzen Strichen gleicher Breite, ein heller Fleck nicht.
    """
    mx = bild.max(axis=2).astype(np.int16)
    mn = bild.min(axis=2).astype(np.int16)
    hell = (mx >= TEXT_HELLIGKEIT) & ((mx - mn) <= TEXT_BUNTHEIT)
    if not hell.any():
        return []

    grau = helligkeit(bild)
    nahe_kontur = ausweiten(grau <= TEXT_DUNKEL, TEXT_KONTUR_RADIUS)
    maske = hell & nahe_kontur

    zeilen = maske.sum(axis=1)
    treffer = zeilen >= TEXT_MIN_PIXEL_ZEILE

    baender = []
    y = 0
    hoehe = maske.shape[0]
    while y < hoehe:
        if not treffer[y]:
            y += 1
            continue
        y0 = y
        while y < hoehe and treffer[y]:
            y += 1
        y1 = y
        if y1 - y0 < TEXT_MIN_HOEHE:
            continue
        if maske[y0:y1].sum() < TEXT_MIN_PIXEL_BAND:
            continue
        if strichbreite(maske, y0, y1) < TEXT_MIN_STRICHBREITE:
            continue
        spalten = np.where(maske[y0:y1].any(axis=0))[0]
        if not len(spalten):
            continue
        baender.append((y0, y1, int(spalten[0]), int(spalten[-1]) + 1))
    return baender


def ueberlappung(band, rechteck):
    """Ueberlappung eines Textbandes mit einem Rechteck, in Pixeln."""
    y0, y1, x0, x1 = band
    _, rx0, ry0, rx1, ry1 = rechteck
    bx = min(x1, rx1) - max(x0, rx0)
    by = min(y1, ry1) - max(y0, ry0)
    if bx <= 0 or by <= 0:
        return 0, 0
    return bx, by


def pruefe_sichere_zone(bericht, video, info, plattformen):
    punkt = "Sichere Zone"
    breite = info["breite"]
    hoehe = info["hoehe"]
    dauer = info["dauer"]

    # Halbe Kantenlaenge reicht: der Fehler liegt bei zwei Pixeln, die
    # Zonen sind dreistellig. Dafuer ist die Pruefung viermal schneller.
    ab = max(2, breite // 540)
    pb = breite // ab
    ph = hoehe // ab

    befunde = {}        # (plattform, stufe, rand) -> [zeit, ueberstand]
    gesehen = 0
    baender_gesamt = 0
    text_ohne_treffer = []

    vf = "fps=%.6f,scale=%d:%d" % (1.0 / ABTASTUNG_SEKUNDEN, pb, ph)
    for nr, bild in enumerate(bilder_stroemen(video, vf, pb, ph)):
        zeit = nr * ABTASTUNG_SEKUNDEN
        if zeit > dauer + ABTASTUNG_SEKUNDEN:
            break
        gesehen += 1
        baender = textbaender(bild)
        if not baender:
            continue
        baender_gesamt += len(baender)
        # zurueck auf die echte Bildgroesse rechnen
        echt = [(y0 * ab, y1 * ab, x0 * ab, x1 * ab) for (y0, y1, x0, x1) in baender]
        for plattform in plattformen:
            eintrag = SICHERE_ZONEN[plattform]
            for stufe_name in ("kritisch", "sicher"):
                rechtecke = zonen_rechtecke(eintrag[stufe_name], breite, hoehe)
                for band in echt:
                    for rechteck in rechtecke:
                        bx, by = ueberlappung(band, rechteck)
                        if bx <= 0 or by <= 0:
                            continue
                        # Wie weit ragt der Text in die Zone hinein
                        ueberstand = bx if rechteck[0] in ("links", "rechts") else by
                        if rechteck[0] not in ("links", "rechts", "oben", "unten"):
                            ueberstand = min(bx, by)
                        schluessel = (plattform, stufe_name, rechteck[0])
                        alt = befunde.get(schluessel)
                        if alt is None:
                            befunde[schluessel] = [zeit, ueberstand, 1]
                        else:
                            alt[1] = max(alt[1], ueberstand)
                            alt[2] += 1

    if gesehen == 0:
        return bericht.melde(FEHLER, punkt, "keine Bilder aus dem Video gelesen")

    if baender_gesamt == 0:
        return bericht.melde(WARNUNG, punkt,
                             "in %d Stichproben kein heller Text gefunden. "
                             "Sind die Untertitel wirklich eingebrannt?" % gesehen)

    gesamt = OK
    for plattform in plattformen:
        eintrag = SICHERE_ZONEN[plattform]
        krit = [(k, v) for k, v in befunde.items()
                if k[0] == plattform and k[1] == "kritisch"]
        sich = [(k, v) for k, v in befunde.items()
                if k[0] == plattform and k[1] == "sicher"]
        if krit:
            stufe = FEHLER
            text = "%s: Text liegt unter einem Bedienelement" % eintrag["name"]
        elif sich:
            stufe = WARNUNG
            text = "%s: Text im erweiterten Bereich der Plattformvorlage" % eintrag["name"]
        else:
            stufe = OK
            text = "%s: Text haelt alle Raender frei" % eintrag["name"]
        gesamt = schlimmer(gesamt, bericht.melde(stufe, punkt, text))
        for liste, marke in ((krit, "kritisch"), (sich, "sicher")):
            for (_, _, rand), (zeit, ueberstand, anzahl) in sorted(liste):
                bericht.detail("- %s, Rand %s: ab %.1f s, bis %d px hinein, "
                               "%d Stichprobe(n)"
                               % (marke, rand, zeit, ueberstand, anzahl))
    bericht.detail("%d Stichproben im Abstand von %.0f s, %d Textbaender"
                   % (gesehen, ABTASTUNG_SEKUNDEN, baender_gesamt))
    return gesamt


# ------------------------------------------- 4. Schwarze Bilder

def bild_kennwerte(bild):
    g = helligkeit(bild)
    return float(g.mean()), float(g.std())


def pruefe_schwarzbilder(bericht, video, info, uebergaenge, herkunft):
    punkt = "Schwarzbild"
    breite = info["breite"]
    hoehe = info["hoehe"]
    ab = max(2, breite // 360)
    pb, ph = breite // ab, hoehe // ab

    stellen = [("erstes Bild", 0.04, False)]
    for t in uebergaenge:
        if 0.2 < t < info["dauer"] - 0.2:
            stellen.append(("Uebergang %.1f s" % t, t, False))
    stellen.append(("letztes Bild", 0.08, True))

    gesamt = OK
    schlechte = []
    geprueft = 0
    for name, t, vom_ende in stellen:
        if vom_ende:
            bild = einzelbild(video, vom_ende=t, breite=pb, hoehe=ph)
        else:
            bild = einzelbild(video, zeit=t, breite=pb, hoehe=ph)
        if bild is None:
            schlechte.append((name, None, None, "Bild nicht lesbar"))
            gesamt = schlimmer(gesamt, WARNUNG)
            continue
        geprueft += 1
        mittel, streuung = bild_kennwerte(bild)
        if mittel < SCHWARZ_FEHLER:
            schlechte.append((name, mittel, streuung, "fast schwarz"))
            gesamt = schlimmer(gesamt, FEHLER)
        elif mittel < SCHWARZ_WARNUNG:
            schlechte.append((name, mittel, streuung, "sehr dunkel"))
            gesamt = schlimmer(gesamt, WARNUNG)
        elif streuung < LEER_STREUUNG:
            schlechte.append((name, mittel, streuung, "fast leer, kaum Zeichnung"))
            gesamt = schlimmer(gesamt, WARNUNG)

    if gesamt == OK:
        bericht.melde(OK, punkt,
                      "%d Bilder geprueft (Anfang, Ende, %d Zwischenstellen "
                      "aus %s), keines schwarz oder leer"
                      % (geprueft, len(uebergaenge), herkunft))
    else:
        bericht.melde(gesamt, punkt,
                      "%d von %d geprueften Bildern auffaellig"
                      % (len(schlechte), geprueft))
        for name, mittel, streuung, warum in schlechte:
            if mittel is None:
                bericht.detail("- %s: %s" % (name, warum))
            else:
                bericht.detail("- %s: %s, Helligkeit %.1f, Streuung %.1f"
                               % (name, warum, mittel, streuung))
    return gesamt


# ------------------------------------------- 5. Standbilder

def pruefe_standbilder(bericht, video, info):
    punkt = "Standbild"
    breite = info["breite"]
    hoehe = info["hoehe"]
    pb = 160
    ph = int(round(pb * float(hoehe) / breite))
    if ph % 2:
        ph += 1

    vf = "fps=%.4f,scale=%d:%d" % (STANDBILD_FPS, pb, ph)
    # Das untere Viertel bleibt aussen vor: dort laufen die Untertitel und
    # bewegen sich auch dann, wenn der Clip dahinter eingefroren ist.
    bis = int(ph * 0.72)
    folge = []
    for bild in bilder_stroemen(video, vf, pb, ph, kanaele=1, pixfmt="gray"):
        folge.append(bild[:bis].astype(np.int16))

    noetig = int(round(STANDBILD_SEKUNDEN * STANDBILD_FPS))
    if len(folge) < noetig + 2:
        return bericht.melde(WARNUNG, punkt, "zu wenige Bilder fuer die Messung")

    reihe = np.stack(folge)
    del folge

    # Nicht Nachbarbilder vergleichen, sondern Bilder im Abstand des ganzen
    # Fensters. Ein langsamer Schwenk aendert von Bild zu Bild fast nichts,
    # ueber zwei Sekunden aber sehr wohl. Nur ein wirklich eingefrorener
    # Clip bleibt auch ueber das ganze Fenster unveraendert.
    weit = np.abs(reihe[noetig:] - reihe[:-noetig]).mean(axis=(1, 2))

    # Der Vergleich von Anfang und Ende allein reicht nicht: eine Schwingung
    # mit der Periode des Fensters, etwa ein wippendes Pferd, steht nach zwei
    # Sekunden wieder am Ausgangspunkt und gilt sonst faelschlich als
    # eingefroren. Darum zusaetzlich die groesste Abweichung INNERHALB des
    # Fensters messen. Eingefroren ist nur, was in beidem ruhig bleibt.
    innen = np.zeros_like(weit)
    for j in range(1, noetig):
        d = np.abs(reihe[j:j + len(weit)] - reihe[:len(weit)]).mean(axis=(1, 2))
        innen = np.maximum(innen, d)
    ruhig = (weit < STANDBILD_SCHWELLE) & (innen < STANDBILD_SCHWELLE)

    strecken = []
    i = 0
    while i < len(ruhig):
        if not ruhig[i]:
            i += 1
            continue
        start = i
        while i < len(ruhig) and ruhig[i]:
            i += 1
        strecken.append((start / STANDBILD_FPS,
                         (i - 1) / STANDBILD_FPS + STANDBILD_SEKUNDEN,
                         float(weit[start:i].max())))

    if not strecken:
        return bericht.melde(
            OK, punkt,
            "keine Stelle ohne Bewegung ueber %.0f s, geringste Aenderung "
            "%.2f, Schwelle %.2f" % (STANDBILD_SEKUNDEN,
                                     float(weit.min()), STANDBILD_SCHWELLE))

    bericht.melde(WARNUNG, punkt,
                  "%d Stelle(n) ohne erkennbare Bewegung, "
                  "Hinweis auf einen eingefrorenen Clip" % len(strecken))
    for a, b, m in strecken:
        bericht.detail("- %.1f s bis %.1f s (%.1f s), groesste Aenderung "
                       "ueber %.0f s nur %.2f"
                       % (a, b, b - a, STANDBILD_SEKUNDEN, m))
    return WARNUNG


# ------------------------------------------- 6. Laenge gegen szenen.json

def lies_dauern(pfad):
    """Zeilen der Art '<nr> <sekunden>' einlesen."""
    dauern = {}
    try:
        text = Path(pfad).read_text(encoding="utf-8")
    except OSError:
        return dauern
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile or zeile.startswith("#"):
            continue
        teile = zeile.split()
        if len(teile) != 2:
            continue
        try:
            dauern[int(teile[0])] = float(teile[1])
        except ValueError:
            continue
    return dauern


def pruefe_laenge(bericht, info, szenen_pfad):
    punkt = "Laenge"
    try:
        konfig = json.loads(Path(szenen_pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError) as f:
        return bericht.melde(FEHLER, punkt, "szenen.json nicht lesbar: %s" % f), None

    szenen = konfig.get("szenen", [])
    if not szenen:
        return bericht.melde(FEHLER, punkt, "szenen.json enthaelt keine Szenen"), None

    blende = float(konfig.get("blende_sekunden", 0.0))
    ordner = Path(szenen_pfad).resolve().parent

    # Erste Wahl: clip_dauern.txt. Dort stehen die Bruttodauern der Clips,
    # und beim Verketten mit xfade schluckt jede Blende genau einmal T:
    #     gesamt = summe(clips) - (N - 1) * T
    clip_dauern = lies_dauern(ordner / "clip_dauern.txt")
    zeilensumme = sum(float(s.get("dauer", 0.0)) for s in szenen)

    if clip_dauern:
        n = len(clip_dauern)
        erwartet = sum(clip_dauern.values()) - (n - 1) * blende
        herkunft = ("clip_dauern.txt: %.2f s brutto minus %d Blenden a %.2f s"
                    % (sum(clip_dauern.values()), n - 1, blende))
    else:
        # Sonst die Zeilendauern aus szenen.json. Die Zeilen eines Clips
        # fuellen dessen Nettodauer, die Blenden sind darin schon verrechnet.
        erwartet = zeilensumme
        herkunft = ("szenen.json: %d Zeilendauern, Blenden bereits verrechnet"
                    % len(szenen))

    ist = info["dauer"]
    abweichung = ist - erwartet

    text = ("Video %.2f s, erwartet %.2f s, Abweichung %+.2f s" % (ist, erwartet, abweichung))
    if abs(abweichung) > LAENGE_TOLERANZ:
        stufe = bericht.melde(FEHLER, punkt, text)
    else:
        stufe = bericht.melde(OK, punkt, text)
    bericht.detail("- Rechnung aus %s" % herkunft)
    if clip_dauern and abs(zeilensumme - erwartet) > 0.05:
        bericht.detail("- Hinweis: Summe der Zeilendauern %.2f s weicht von der "
                       "Clip-Rechnung ab" % zeilensumme)

    # Uebergangszeitpunkte fuer die Schwarzbildpruefung mitgeben
    uebergaenge = []
    if clip_dauern:
        nummern = list(clip_dauern.keys())
        summe = 0.0
        for i, nr in enumerate(nummern):
            start = summe - i * blende
            if i > 0:
                uebergaenge.append(round(start + blende / 2.0, 3))
            summe += clip_dauern[nr]
    else:
        gesehen = []
        t = 0.0
        for s in szenen:
            vis = s.get("visual", s.get("nr"))
            if vis not in gesehen:
                gesehen.append(vis)
                if t > 0:
                    uebergaenge.append(round(t, 3))
            t += float(s.get("dauer", 0.0))

    return stufe, uebergaenge


def uebergaenge_erkennen(video, dauer):
    """Ohne szenen.json: Szenenwechsel von ffmpeg schaetzen lassen.

    Harte Schnitte findet ffmpeg zuverlaessig. Die Reihe blendet aber weich
    ueber, und eine Blende ueber 0,6 s loest keinen Szenenwechsel aus. Wenn
    nichts gefunden wird, bleibt ein gleichmaessiges Raster, damit die
    Schwarzbildpruefung trotzdem durch das ganze Video sieht.
    """
    code, aus, fehler = lauf([
        "ffmpeg", "-v", "info", "-hide_banner", "-i", str(video),
        "-vf", "select='gt(scene,0.18)',showinfo", "-an",
        "-f", "null", "-"])
    zeiten = []
    for treffer in re.finditer(r"pts_time:(\d+(?:\.\d+)?)", fehler):
        t = float(treffer.group(1))
        if 0.3 < t < dauer - 0.3 and all(abs(t - z) > 0.4 for z in zeiten):
            zeiten.append(round(t, 3))
    if zeiten:
        return zeiten[:40], "Szenenwechsel von ffmpeg"

    anzahl = max(1, min(12, int(dauer // 5)))
    raster = [round(dauer * (i + 1.0) / (anzahl + 1.0), 3) for i in range(anzahl)]
    return raster, "gleichmaessiges Raster, ffmpeg fand keinen harten Schnitt"


# ------------------------------------------- 7. Cover

def pruefe_cover(bericht, video, info):
    punkt = "Cover"
    breite, hoehe = info["breite"], info["hoehe"]
    ab = max(2, breite // 360)
    bild = einzelbild(video, zeit=0.04, breite=breite // ab, hoehe=hoehe // ab)
    if bild is None:
        return bericht.melde(WARNUNG, punkt, "erstes Bild nicht lesbar")

    g = helligkeit(bild)
    kontrast = float(g.std())
    p5, p95 = np.percentile(g, [5, 95])
    spanne = float(p95 - p5)

    # Anteil der Kacheln mit Zeichnung: 16x16 Kacheln, in denen sich die
    # Helligkeit ueberhaupt aendert. Eine leere Flaeche hat dort fast null.
    k = 16
    hh = (g.shape[0] // k) * k
    bb = (g.shape[1] // k) * k
    kacheln = g[:hh, :bb].reshape(hh // k, k, bb // k, k)
    kachel_std = kacheln.std(axis=(1, 3))
    belegung = float((kachel_std > 6.0).mean())

    kopf = ("Kontrast %.1f (Spanne %.0f), Flaeche mit Zeichnung %.0f %%, "
            "mittlere Helligkeit %.0f" % (kontrast, spanne, belegung * 100, g.mean()))

    maengel = []
    if kontrast < COVER_KONTRAST_WARN:
        maengel.append("Kontrast %.1f unter %.0f, das Bild wirkt flach"
                       % (kontrast, COVER_KONTRAST_WARN))
    if belegung < COVER_BELEGUNG_WARN:
        maengel.append("nur %.0f %% der Flaeche tragen Zeichnung"
                       % (belegung * 100))

    if maengel:
        bericht.melde(WARNUNG, punkt, "%s, als Vorschaubild schwach" % kopf)
        for m in maengel:
            bericht.detail("- %s" % m)
        return WARNUNG

    if kontrast >= COVER_KONTRAST_OK and belegung >= COVER_BELEGUNG_OK:
        bericht.melde(OK, punkt, "%s, taugt als Vorschaubild" % kopf)
        return OK

    bericht.melde(OK, punkt, "%s, brauchbar als Vorschaubild" % kopf)
    return OK


# ------------------------------------------------------------- Hauptteil

def main():
    p = argparse.ArgumentParser(
        description="Ein fertiges Short pruefen, bevor es hochgeladen wird.")
    p.add_argument("--video", required=True, help="fertige Datei, z. B. folge01.mp4")
    p.add_argument("--szenen", help="szenen.json der Folge, fuer die Laengenpruefung")
    p.add_argument("--plattform", default="alle",
                   choices=["tiktok", "instagram", "youtube", "alle"],
                   help="fuer welche Plattform die sichere Zone gilt")
    args = p.parse_args()

    video = Path(args.video)
    if not video.is_file():
        sys.exit("FEHLER: %s gibt es nicht." % video)

    if args.plattform == "alle":
        plattformen = ["tiktok", "instagram", "youtube"]
    else:
        plattformen = [args.plattform]

    print("Pruefe %s" % video)
    print("Plattform: %s" % ", ".join(SICHERE_ZONEN[k]["name"] for k in plattformen))
    print("-" * 72)

    bericht = Bericht()
    daten = ffprobe_daten(video)

    stufe, info = pruefe_technik(bericht, video, daten)
    if info is None:
        print("-" * 72)
        print("Abbruch: ohne Videospur ist nichts weiter zu pruefen.")
        return 1

    pruefe_lautheit(bericht, video)

    uebergaenge = []
    herkunft = "szenen.json"
    if args.szenen:
        _, uebergaenge = pruefe_laenge(bericht, info, args.szenen)
        if uebergaenge is None:
            uebergaenge = []
    else:
        bericht.melde(OK, "Laenge", "ohne --szenen nicht geprueft")
        uebergaenge, herkunft = uebergaenge_erkennen(video, info["dauer"])

    pruefe_sichere_zone(bericht, video, info, plattformen)
    pruefe_schwarzbilder(bericht, video, info, uebergaenge, herkunft)
    pruefe_standbilder(bericht, video, info)
    pruefe_cover(bericht, video, info)

    print("-" * 72)
    schlimmstes = bericht.schlimmstes()
    print("Zusammenfassung: %d OK, %d WARNUNG, %d FEHLER"
          % (bericht.zaehlen(OK), bericht.zaehlen(WARNUNG), bericht.zaehlen(FEHLER)))
    if schlimmstes == FEHLER:
        print("Ergebnis: NICHT hochladen, es gibt Fehler.")
        return 1
    if schlimmstes == WARNUNG:
        print("Ergebnis: hochladbar, aber die Warnungen vorher ansehen.")
        return 0
    print("Ergebnis: alles in Ordnung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
