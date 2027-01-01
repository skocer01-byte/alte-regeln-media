# Hook Check und Profilcheck

Zwei kleine Pruefungen fuer Rules of Hush. Keine Installation, nur Python 3.
Es wird nichts gepostet, kommentiert oder am Konto geaendert.

## Hooks, bevor eine Folge vertont wird

    python3 pruefen/hooks.py e08 e09 --folgen kasaba3d/folgen
    python3 pruefen/hooks.py --satz "Entwurf eins" --satz "Entwurf zwei"

Zeigt, was man in den ersten 3,2 Sekunden hoert, und sortiert Begruessungen,
Vorreden, Betteln und leere Anfaenge aus. Dazu Hinweise zu Wortzahl, Frage am
Schluss und gleichem Einstieg wie in der Folge davor.

Bei SCHWACH: selbst lesen, dann drei neue Anfaenge schreiben und mit `--satz`
pruefen, oder begruendet so lassen. **Der Check versteht keinen Witz.** "My phone
rang, and it was me!" (Folge 12) meldet er als schwach, der Satz bleibt trotzdem.
GUT heisst nur, dass kein bekannter Fehler drin ist, nicht dass es laeuft.

Bauplaene, die zu unserem Ton passen:

| Bauplan | Beispiel |
|---|---|
| Kleiner Fehler, riesige Folge | My grandma ate the last slice of cake, and it ruined her life. |
| Folge zuerst, Grund danach | My bedroom moved to Spain because my grandma didn't knock. |
| Unmoegliche Tatsache, trocken | My grandpa is six years old now. |
| Regel, die keiner braucht | In this town, every clock is wrong. On purpose. |
| Zahl, die nicht stimmen kann | Thirty kids in my class, and every single one is called Sam. |

## Profil, einmal die Woche

    python3 pruefen/profil.py --posten /mnt/project-files/posten

YouTube wird live gelesen. Was keine Schnittstelle liefert, traegt man nach dem
Ansehen in `profil.json` ein. `?` heisst ungeprueft und zaehlt nie als bestanden.

## Tests und Herkunft

    python3 pruefen/test_pruefen.py

Die Idee, Anfaenge lokal am Text zu pruefen, stammt aus
github.com/Jakeschincariol/instagram-agent-skill (MIT). Code und Regeln sind eigene.
