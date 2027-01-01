#!/usr/bin/env python3
"""Hook Check fuer Rules of Hush: sortiert schwache Anfaenge aus.

  python3 pruefen/hooks.py e05 e06 --folgen kasaba3d/folgen
  python3 pruefen/hooks.py --satz "My grandma ate the last slice of cake."

Er findet Anlauf, leere und zu langsame Anfaenge. Er sagt NICHT voraus, welcher
von zwei ordentlichen Anfaengen besser laeuft, und er erkennt keinen Witz.
Idee der lokalen Textpruefung: github.com/Jakeschincariol/instagram-agent-skill
(MIT). Regeln, Grenzen und Code hier sind eigene, passend fuer absurde Shorts.
Rueckgabe: 0 in Ordnung, 1 mindestens ein schwacher Anfang, 2 Aufruf falsch.
"""
import argparse
import json
import os
import re
import sys

# Gemessen: Erzaehler Folge 1 bis 4 19,9 Zeichen je Sekunde, Stimme 3 (Folge 5) 18,4.
# Der langsamere Wert gilt, damit der Check eher streng ist.
TEMPO = 18.4
# Im Schnitt waren die TikTok Zuschauer am 30.12.2026 nach 3,2 s weg (tagebuch.md).
FENSTER = 3.2

KO = [
    (r"^\s*(hey|hi|hello|yo|welcome|what'?s up|guys)\b", "Begruessung"),
    (r"\b(in (this|today'?s) (video|episode|short|reel)|i'?m going to (tell|show)|"
     r"let me (tell|show)|today (i|we)|have you ever (wondered|thought))\b", "Vorrede statt Regel"),
    (r"\b(stop scrolling|don'?t scroll|wait for it|watch (till|until) the end|"
     r"(like|follow|subscribe) (and|for|to))\b", "bettelt um Aufmerksamkeit"),
    (r"[#\U0001F300-\U0001FAFF\u2600-\u27BF]", "Hashtag oder Emoji im gesprochenen Satz"),
]
FAMILIE = ("mom|dad|mother|father|grandma|grandpa|sister|brother|aunt|uncle|cousin|neighbor|"
           "teacher|mayor|boss|baby|family|kids|goose|dog|kevin|gus|linda|monday")
ZAHL = ("two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
        "sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|"
        "ninety|hundred|thousand|million|half|" r"\d[\d,.]*")
WER = re.compile(r"\b(%s)s?\b" % FAMILIE, re.I)
WIEVIEL = re.compile(r"\b(%s)\b" % ZAHL, re.I)
# Regel, Verstoss oder Folge: irgendetwas stimmt hier nicht.
SCHIEF = re.compile(
    r"\b(nobody|never|not|no|every|everybody|always|only|illegal|allowed|banned|forbidden|wrong|"
    r"because|fault|ruined|broke|lost|ate|stole|exploded|escaped|moved|mailed|married|sold|"
    r"won|too many|lava|\w+n't)\b", re.I)


def sekunden(text):
    return len(text) / TEMPO


def anfang(text, s=FENSTER):
    """Die Woerter, die nach s Sekunden fertig gesprochen sind."""
    aus = ""
    for w in text.split():
        neu = (aus + " " + w).strip()
        if sekunden(neu) > s:
            break
        aus = neu
    return aus


def satz_pruefen(text):
    text = " ".join(text.replace("\u2019", "'").split())
    gehoert, maengel = anfang(text), []
    ko = [name for muster, name in KO if re.search(muster, text, re.I)]
    if not SCHIEF.search(gehoert):
        maengel.append("in %.1f s ist noch nichts schief (keine Regel, kein Verstoss, keine Folge)" % FENSTER)
    if not (WER.search(gehoert) or WIEVIEL.search(gehoert)
            or re.search(r"\b(nobody|every|everybody)\s+\w+", gehoert, re.I)):
        maengel.append("keine Person und keine Zahl in den ersten %.1f s" % FENSTER)
    erster = re.split(r"(?<=[.!?])\s", text)[0]
    if sekunden(erster) > 5:
        maengel.append("erster Satz dauert etwa %.1f s, teilen" % sekunden(erster))
    urteil = "schwach" if ko or len(maengel) > 1 else "geht" if maengel else "gut"
    return {"satz": text, "gehoert": gehoert, "urteil": urteil, "maengel": ko + maengel}


def zeilen(ordner, folge):
    with open(os.path.join(ordner, folge, "script.txt"), encoding="utf-8") as f:
        return [z.strip() for z in f if z.strip()]


def folge_pruefen(ordner, folge):
    z = zeilen(ordner, folge)
    if not z:
        raise ValueError("%s: script.txt ist leer" % folge)
    r = dict(satz_pruefen(z[0]), folge=folge, hinweise=[])
    woerter = sum(len(x.split()) for x in z)
    if not 180 <= woerter <= 280:
        r["hinweise"].append("%d Woerter statt 180 bis 280" % woerter)
    if not z[-1].endswith("?"):
        r["hinweise"].append("letzte Zeile ist keine Frage an die Zuschauer")
    vorher = "e%02d" % (int(folge[1:]) - 1)
    if os.path.exists(os.path.join(ordner, vorher, "script.txt")):
        if zeilen(ordner, vorher)[0].lower().split()[:3] == z[0].lower().split()[:3]:
            r["hinweise"].append("faengt mit denselben drei Woertern an wie %s" % vorher)
    return r


def main():
    p = argparse.ArgumentParser(description="Hook Check fuer Rules of Hush")
    p.add_argument("folge", nargs="*", help="e05 e06 ...")
    p.add_argument("--satz", action="append", default=[], help="Entwurf pruefen, mehrfach moeglich")
    hier = os.path.dirname(os.path.abspath(__file__))
    p.add_argument("--folgen", default=os.path.join(hier, "..", "kasaba3d", "folgen"))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    falsch = [f for f in a.folge if not re.fullmatch(r"e\d\d", f)]
    if falsch or not (a.folge or a.satz):
        p.error("Folge als e05 angeben oder --satz nutzen")
    try:
        r = [folge_pruefen(a.folgen, f) for f in a.folge] + [satz_pruefen(s) for s in a.satz]
    except (OSError, ValueError) as e:
        p.error(str(e))
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        for x in r:
            print("%-8s%s %s" % (x["urteil"].upper(), x.get("folge", "Entwurf"), x["satz"]))
            print("        bis %.1f s: %s" % (FENSTER, x["gehoert"]))
            for m in x["maengel"] + x.get("hinweise", []):
                print("        - " + m)
    return 1 if any(x["urteil"] == "schwach" for x in r) else 0


if __name__ == "__main__":
    sys.exit(main())
