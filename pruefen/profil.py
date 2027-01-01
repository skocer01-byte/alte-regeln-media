#!/usr/bin/env python3
"""Profilcheck fuer @rulesofhush. Liest nur, aendert nichts am Konto.

  python3 pruefen/profil.py [--posten /mnt/project-files/posten] [--json]

YouTube kommt live ueber die Zugaenge des Posting-Tools. Instagram und TikTok
stehen von Hand in profil.json (null heisst: hat noch niemand angesehen), das
Datum des letzten Posts kommt aus dem Stand des Posting-Tools.
Ungeprueftes zaehlt nie als bestanden. Rueckgabe: 0 ok, 1 offene Punkte, 2 Fehler.
"""
import argparse
import datetime
import json
import os
import re
import sys

NAME = "Rules of Hush"
HANDLE = "rulesofhush"
PUNKTE = {
    "name": "Name ist %s" % NAME,
    "handle": "Handle ist @%s" % HANDLE,
    "text": "Profiltext ist da und nennt die Regeln",
    "bild": "Profilbild ist Gus",
    "frisch": "letzter Post hoechstens 3 Tage alt",
    "fixiert": "eine starke Folge ist oben angeheftet",
}


def text_ok(t):
    return bool(re.search(r"\brules?\b", t or "", re.I))


def youtube(y, jetzt):
    k = y.get("channels", part="snippet", mine="true")["items"][0]["snippet"]
    r = {"name": k["title"] == NAME, "handle": k.get("customUrl", "").lstrip("@").lower() == HANDLE,
         "text": text_ok(k.get("description")),
         "bild": None,      # Bild ansehen kann das Skript nicht
         "fixiert": None}   # liefert die Schnittstelle nicht
    ids = [i["contentDetails"]["videoId"] for i in y.get(
        "playlistItems", part="contentDetails", playlistId=y.uploads, maxResults=10).get("items", [])]
    videos = y.get("videos", part="snippet,status", id=",".join(ids)).get("items", []) if ids else []
    zeiten = [datetime.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
              for v in videos if v["status"]["privacyStatus"] == "public"]
    r["frisch"] = bool(zeiten) and (jetzt - max(zeiten)).days < 3
    return r


def frisch_aus_stand(ordner, plattform, jetzt):
    """Letzter Post laut Posting-Tool, fuer Instagram und TikTok."""
    try:
        with open(os.path.join(ordner, "stand", "gepostet.json"), encoding="utf-8") as f:
            stand = json.load(f)
    except FileNotFoundError:
        return None
    zeiten = [e[plattform]["zeit"] for e in stand.values()
              if e.get(plattform, {}).get("status") == "gepostet" and e[plattform].get("zeit")]
    return bool(zeiten) and jetzt.timestamp() - max(zeiten) < 3 * 86400


def main():
    p = argparse.ArgumentParser(description="Profilcheck fuer @rulesofhush")
    hier = os.path.dirname(os.path.abspath(__file__))
    p.add_argument("--posten", default=os.path.join(hier, "..", "posten"))
    p.add_argument("--hand", default=os.path.join(hier, "profil.json"))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    with open(a.hand, encoding="utf-8") as f:
        hand = json.load(f)
    code, aus = 0, {n: dict(dict.fromkeys(PUNKTE), **hand.get(n, {}))
                    for n in ("youtube", "instagram", "tiktok")}
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    for n in ("instagram", "tiktok"):
        aus[n]["frisch"] = frisch_aus_stand(a.posten, n, jetzt)
    try:
        sys.path.insert(0, a.posten)
        import posten
        live = youtube(posten.YouTube(), jetzt)
        aus["youtube"].update({k: v for k, v in live.items() if v is not None})
    except Exception as e:  # Hand-Eintraege trotzdem zeigen
        text = "%s: %s" % (type(e).__name__, e)
        if "posten" in sys.modules:
            text = sys.modules["posten"].sauber(text)
        print("YouTube nicht lesbar: " + text, file=sys.stderr)
        code = 2
    if a.json:
        print(json.dumps(aus, indent=1))
    else:
        for n, r in aus.items():
            print("%s: %d ok, %d offen, %d ungeprueft" % (
                n, *(sum(r[k] is w for k in PUNKTE) for w in (True, False, None))))
            for k, was in PUNKTE.items():
                print("  %-7s %s" % ({True: "ok", False: "OFFEN", None: "?"}[r[k]], was))
    return code or int(any(r[k] is False for r in aus.values() for k in PUNKTE))


if __name__ == "__main__":
    sys.exit(main())
