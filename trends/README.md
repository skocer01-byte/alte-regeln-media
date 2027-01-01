# Trendsuche

Zeigt vor neuen Skripten, welche Shorts in unserer Ecke auf YouTube gerade viel
gesehen werden. Keine Installation, nur Python 3 und die YouTube Zugaenge des
Posting-Tools. Liest nur, postet und aendert nichts.

    python3 /mnt/project-files/trends/suche.py
    python3 /mnt/project-files/trends/suche.py --idee "goose mayor" --idee "ketchup in this town"

Ohne Angabe: die meistgesehenen Videos zu den Suchen in `suchen.json`, mit
Beschreibung und Top Kommentaren. Mit `--idee`: gibt es das schon? Kurze englische
Stichworte nehmen und zwei Varianten probieren. Findet er nichts, heisst das nur,
dass YouTube zu diesen Worten nichts liefert.

## Ablauf vor einem neuen Skript

1. Liste holen und lesen. Was wiederholt sich bei verschiedenen Kanaelen?
2. Eigene Ideen aufschreiben, nur Bauweise uebernehmen. Keine fremden Figuren,
   Saetze oder Geschichten.
3. Jede Idee mit `--idee` pruefen. Gibt es sie schon oft, anderen Dreh suchen.
4. Ersten Satz mit `pruefen/hooks.py --satz` pruefen.
5. `ideen.md` erneuern, ohne Zahlen von YouTube.

## Was die Liste nicht kann

- Nur YouTube. TikTok und Instagram geben diese Daten fuer so ein Tool nicht her.
- Den gesprochenen ersten Satz liefert YouTube nicht. Titel und Beschreibung sind
  nur ein Ersatz.
- Viele Suchen enthalten "in this town", also fangen auch viele Treffer so an.
  Das beweist nicht, dass der Anfang besser ist als andere.
- Viele Aufrufe heissen nicht, dass das Thema der Grund war.
- Sprache und fremde Figuren werden nur grob erkannt.

## Grenzen von YouTube

- 100 Suchen am Tag fuer das ganze Google Projekt. Ein Lauf braucht 8, jede `--idee`
  eine. Uploads zaehlen extra
  ([Quelle](https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits)).
- Fremde Zahlen duerfen hoechstens 30 Tage gespeichert werden, und eigene Kennzahlen
  daraus sind nicht erlaubt
  ([Quelle](https://developers.google.com/youtube/terms/developer-policies)). Deshalb
  gibt es keine Punktzahl, und jeder Lauf loescht alte Listen in `stand/`. Listen
  nicht ins Repo legen. Laeuft das Tool lange nicht, `stand/` von Hand leeren.

Tests: `python3 trends/test_suche.py`
