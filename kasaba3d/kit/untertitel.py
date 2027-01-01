"""Wort-fuer-Wort-Untertitel als ASS-Datei.

Hoechstens zwei Woerter je Karte, riesig, das gesprochene ist rot und springt
beim Einsatz hoch. Eine Karte endet am Satzzeichen und nie mitten ueber zwei
Skriptzeilen.
"""

KOPF = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: wort,Montserrat Black,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,90,90,0,1
Style: regel,Montserrat Black,70,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,8,3,8,110,110,250,1
Style: frage,Montserrat Black,88,&H0030D8FF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,9,3,8,100,100,300,1
Style: klein,Montserrat Black,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,2,8,100,100,560,1
Style: name,Montserrat Black,330,&H002A8CFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,18,8,5,40,40,0,1
Style: blitz,Montserrat Black,40,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ROT = "&H3030FF&"       # ASS zaehlt Blau, Gruen, Rot
# Wer spricht, hat seine Farbe. Der Erzaehler ist weiss mit rotem Wort.
SPRECHER = {"kevin": "&HFF7AC8&", "sister": "&H32DCFF&", "gus": "&H2A8CFF&", "mom": "&H9CFF7A&",
            "dad": "&HFFC850&", "goose": "&HF0F0A0&"}
WEISS = "&HFFFFFF&"
HOEHE = 1270            # Mitte der Karte. Darunter liegt die Bedienleiste der Apps.


def _zeit(s):
    cs = max(0, int(round(s * 100)))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def karten(woerter, je=2, zeichen=11):
    """zeichen begrenzt die Karte auf eine Breite, die ohne Umbruch passt."""
    karte = []
    for i, w in enumerate(woerter):
        if karte and (len(karte) >= je or karte[-1]["zeile"] != w["zeile"]
                      or karte[-1]["text"][-1] in ".,!?"
                      or sum(len(k["text"]) + 1 for k in karte) + len(w["text"]) > zeichen):
            yield karte
            karte = []
        karte.append(w)
    if karte:
        yield karte


def namenskarte(e):
    """Standbild mit Name: weisser Blitz, Farbband, der Name knallt schraeg
    hinein. Zweite Zeile im Text ist der kleine Zusatz darunter."""
    ab, bis = _zeit(e["ab"]), _zeit(e["bis"])
    name, _, zusatz = e["text"].partition("\n")
    flaeche = "{\\p1}m 0 0 l 1080 0 1080 1920 0 1920{\\p0}"
    band = "{\\p1}m -60 0 l 1140 -90 1140 300 -60 390{\\p0}"
    z = ["Dialogue: 2,%s,%s,blitz,,0,0,0,,{\\pos(0,0)\\fad(0,200)}%s\n" % (ab, _zeit(e["ab"] + 0.24), flaeche),
         "Dialogue: 0,%s,%s,blitz,,0,0,0,,{\\move(-1200,215,0,215,0,110)\\c&H30D8FF&\\bord10\\3c&H101010&}%s\n" % (ab, bis, band),
         "Dialogue: 0,%s,%s,name,,0,0,0,,{\\pos(540,%d)\\frz4\\fscx260\\fscy260\\t(60,170,\\fscx92\\fscy92)\\t(170,250,\\fscx100\\fscy100)}%s\n"
         % (ab, bis, 345 if zusatz else 365, name)]
    if zusatz:
        z.append("Dialogue: 0,%s,%s,klein,,0,0,0,,{\\an5\\pos(540,520)\\frz4\\fs62\\bord8\\fad(120,0)}%s\n"
                 % (_zeit(e["ab"] + 0.3), bis, zusatz))
    return z


def meme(e):
    """Knallige Einblendung fuer einen Meme-Moment. farben: eine je Zeile."""
    z, n = [], e["text"].split("\n")
    farben = e.get("farben", ["&H30D8FF&"])
    for i, t in enumerate(n):
        ab = e["ab"] + i * e.get("schritt", 0.0)
        z.append("Dialogue: 2,%s,%s,wort,,0,0,0,,{\\pos(540,%d)\\fs%d\\bord12\\frz%d\\c%s\\fscx250\\fscy250\\t(0,120,\\fscx90\\fscy90)\\t(120,190,\\fscx100\\fscy100)\\fad(0,120)}%s\n"
                 % (_zeit(ab), _zeit(e["bis"]), e.get("hoehe", 430) + i * 170, e.get("groesse", 150), (-4, 3, -3)[i % 3],
                    farben[i % len(farben)], t))
    return z


def pegel(e):
    """Anzeige, die in den roten Bereich schlaegt: Balken mit Titel darueber."""
    ab, bis, x, y, b, h = _zeit(e["ab"]), _zeit(e["bis"]), 140, 420, 800, 110
    kasten = "{\\p1}m 0 0 l %d 0 %d %d 0 %d{\\p0}"
    z = ["Dialogue: 2,%s,%s,wort,,0,0,0,,{\\an5\\pos(540,%d)\\fs130\\bord12\\c&H3030FF&\\fscx200\\fscy200\\t(0,140,\\fscx100\\fscy100)}%s\n" % (ab, bis, y - 90, e["text"]),
         "Dialogue: 0,%s,%s,blitz,,0,0,0,,{\\pos(%d,%d)\\c&H202020&\\bord14\\3c&H101010&}%s\n" % (ab, bis, x, y, kasten % (b, b, h, h))]
    for i, c in enumerate(("&H50C840&", "&H30D8FF&", "&H2A8CFF&", "&H3030FF&")):
        z.append("Dialogue: 1,%s,%s,blitz,,0,0,0,,{\\pos(%d,%d)\\c%s\\fscx0\\t(0,110,\\fscx100)}%s\n"
                 % (_zeit(e["ab"] + 0.15 + 0.13 * i), bis, x + b * i // 4, y, c, kasten % (b // 4, b // 4, h, h)))
    # Der letzte Balken blinkt, das ist zu viel Cortisol
    for k in range(1, 20):
        t = e["ab"] + 0.7 + 0.16 * k
        if t + 0.08 > e["bis"]:
            break
        z.append("Dialogue: 2,%s,%s,blitz,,0,0,0,,{\\pos(%d,%d)}%s\n" % (_zeit(t), _zeit(t + 0.08), x + 3 * b // 4, y, kasten % (b // 4, b // 4, h, h)))
    return z


def schreiben(pfad, woerter, dauer, einblendungen=()):
    z = [KOPF]
    alle = list(karten(woerter))
    for n, karte in enumerate(alle):
        # Kurze Pausen ueberbruecken, sonst flackert der Text zwischen Karten.
        naechste = alle[n + 1][0]["start"] if n + 1 < len(alle) else dauer
        schluss = naechste if naechste - karte[-1]["ende"] < 0.45 else karte[-1]["ende"] + 0.25
        for i, w in enumerate(karte):
            ab = w["start"]
            bis = karte[i + 1]["start"] if i + 1 < len(karte) else schluss
            if bis <= ab:
                continue
            wer = w.get("wer")
            farbe = SPRECHER.get(wer, SPRECHER["sister"])
            grund = farbe if wer else WEISS
            laenge = sum(len(k["text"]) + 0.4 for k in karte)
            gr = int(min(148, 900 / (laenge * 0.80)))      # lange Woerter kleiner
            teile = []
            for j, k in enumerate(karte):
                t = k["text"].upper()
                # Das aktuelle Wort schnellt hoch und federt zurueck
                sprung = ("{\\c%s\\fscx70\\fscy70\\t(0,70,\\fscx118\\fscy118)"
                          "\\t(70,150,\\fscx100\\fscy100)}" % (farbe if wer else ROT))
                teile.append(sprung + t + "{\\c" + grund + "\\fscx100\\fscy100}" if j == i else t)
            schief = (-2.5, 2, -1.5, 3)[n % 4]
            z.append("Dialogue: 1,%s,%s,wort,,0,0,0,,{\\pos(540,%d)\\fs%d\\frz%s\\c%s}%s\n"
                     % (_zeit(ab), _zeit(bis), HOEHE, gr, schief, grund, " ".join(teile)))
    for e in einblendungen:
        if e.get("stil") == "name":
            z += namenskarte(e)
            continue
        if e.get("stil") in ("meme", "pegel"):
            z += (meme if e["stil"] == "meme" else pegel)(e)
            continue
        z.append("Dialogue: 0,%s,%s,%s,,0,0,0,,{\\fad(%d,150)}%s\n"
                 % (_zeit(e["ab"]), _zeit(e["bis"]), e.get("stil", "regel"),
                    0 if e["ab"] < 0.2 else 150, e["text"].replace("\n", "\\N")))
    with open(pfad, "w", encoding="utf-8") as f:
        f.writelines(z)
