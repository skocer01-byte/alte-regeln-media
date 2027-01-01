# Posting-Tool für Rules of Hush

Postet fertige Folgen auf YouTube und Instagram, holt Zahlen und Kommentare und
antwortet. Kostenlos, ohne Buffer und ohne Windsor. TikTok geht nicht über ein
eigenes Tool, siehe unten.

**Dieses Repo ist öffentlich. Zugänge gehören nie hier rein, auch nicht in einen
Chat.** Das Tool liest sie nur aus Umgebungsvariablen.

## Einmal einrichten

### 1. Google (YouTube)

1. Mit dem Google-Konto anmelden, dem der Kanal @rulesofhush gehört. Im Personal
   Mode darf nur das Konto rein, das die App angelegt hat.
2. https://console.cloud.google.com/auth/overview/personal öffnen, **Desktop app**
   wählen, Bedingungen annehmen, Continue, dann **Download JSON**.
3. Im selben Projekt zwei Schnittstellen aktivieren:
   [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com) und
   [YouTube Analytics API](https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com).

Personal Mode heißt: keine Prüfung durch Google, und die Anmeldung läuft nicht
nach 7 Tagen ab. Hochladen darf ein ungeprüftes Projekt seit November 2026 auch
öffentlich ([Quelle](https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits)).

### 2. Meta (Instagram)

Seit Ende Oktober 2026 bietet Meta neuen Apps nur noch **Unified Login** an
([Quelle](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started)).

1. In der Instagram-App @rulesofhush auf Creator oder Business stellen.
2. Auf https://developers.facebook.com/apps eine App mit dem Anwendungsfall
   Instagram anlegen und ein Business-Portfolio verknüpfen.
3. Im [Business-Portfolio](https://business.facebook.com/settings) unter Konten,
   Instagram-Konten, @rulesofhush hinzufügen.
4. In der App: Anwendungsfälle, Anpassen, **API setup with Unified login**. In
   Schritt 1 eine Konfiguration anlegen: Token vom Typ Systemnutzer, Ablauf nie,
   Rechte `instagram_basic`, `instagram_content_publish`,
   `instagram_manage_comments`, `instagram_manage_insights`.
5. In Schritt 2 @rulesofhush als Instagram Tester hinzufügen. Die Einladung auf
   instagram.com annehmen: Einstellungen, Website-Berechtigungen, Apps und
   Websites, Tester-Einladungen. Dann **Generate token** und sofort kopieren, er
   wird nur einmal gezeigt.

Klappt Schritt 5 nicht: im Business-Portfolio unter Nutzer, Systemnutzer einen
anlegen, ihm die App und @rulesofhush zuweisen und dort den Token erzeugen.

Fürs eigene Konto reicht Standard Access, eine App-Prüfung ist nicht nötig
([Quelle](https://developers.facebook.com/documentation/instagram-platform/overview)).
Ältere Apps mit Instagram Login gehen weiterhin, das Tool erkennt den Token selbst.

### 3. Anmelden

`Anmelden.bat` auf dem PC doppelklicken. Am Ende liegen die Zeilen mit den
Zugängen in der Zwischenablage. Sie gehören in die Umgebungsvariablen der Claude
Cloud Umgebung und gelten ab der nächsten neuen Sitzung. Dort muss außerdem der
Host `graph.facebook.com` erlaubt sein, bei alten Instagram-Login-Apps
`graph.instagram.com`. Kommt nur Instagram neu dazu, reicht dort eine Zeile
`IG_TOKEN=...`. `rupload.facebook.com` braucht nur, wer
ohne `--video-url` postet.

## Benutzen

    pip install cryptography        # falls es fehlt
    python3 posten.py konto         # stimmen die Konten?
    python3 posten.py probe --video-url https://...   # Test, nichts wird öffentlich
    python3 posten.py pruefen e01
    python3 posten.py posten e01 --video-url https://raw.githubusercontent.com/...
    python3 posten.py status
    python3 posten.py zahlen
    python3 posten.py kommentare
    python3 posten.py antworten youtube KOMMENTAR_ID "Text"

`probe` lädt auf YouTube ein privates Testbild hoch und löscht es wieder. Auf
Instagram legt es nur einen Entwurf an, der nach 24 Stunden verfällt.

`--video-url` ist die öffentliche Adresse derselben Datei. Instagram holt sich das
Video dort ab, der direkte Upload geht laut Meta nur mit Facebook Login.

Das Ergebnis steht je Plattform im JSON. `gepostet` und `schon gepostet` sind gut,
`fehler` heißt, dass die Folge dort nicht online ist, `unklar` heißt, dass sie es
sein könnte. Der Ausgang ist 0, 1 oder 2 für den schlimmsten Fall davon. Bei
`posten` darfst du denselben Befehl später noch einmal starten: Das Tool merkt
sich jeden Schritt und fragt erst bei der Plattform nach. Steht dort "abgelehnt"
oder "von Hand ansehen", bitte wirklich erst auf den Kanal schauen. Zeigt `status`
bei einer Folge `pruefen`, einmal `posten` wiederholen, dann sieht es noch mal nach.

`antworten` versucht es nach einem unklaren Ausgang absichtlich kein zweites Mal.

Posten soll immer nur eine Aufgabe, nie zwei Sitzungen gleichzeitig.

### Was eine Folge braucht

In `/mnt/project-files/fertig/`: `e01.mp4`, `e01.md` und `e01.post.json`:

    {
     "titel": "Never turn off the lights in this town",
     "beschreibung": "Text für YouTube",
     "instagram_text": "optional, sonst die Beschreibung",
     "tiktok_text": "optional, sonst die Beschreibung",
     "hashtags": ["inthistown", "scarystories"],
     "ki_label": false
    }

Höchstens 5 Hashtags, mehr nimmt Instagram nicht. `ki_label` muss bewusst gesetzt
werden, es gilt für YouTube und Instagram.

### TikTok

TikTok lässt eigene Tools ohne Prüfung nur privat posten und lehnt Tools ab, die
nur das eigene Konto bespielen
([Quelle](https://developers.tiktok.com/doc/content-sharing-guidelines)).
Deshalb läuft TikTok über das kostenlose Buffer. `posten.py tiktok e01` gibt den
Text aus und sagt, ob die Folge schon raus ist. Danach mit
`posten.py merken e01 tiktok LINK` eintragen.

## Wo was liegt

Der Stand liegt in `/mnt/project-files/posten/stand/`. `gepostet.json` ist der
Schutz vor Doppelposts, also nicht löschen. `ig_token.json` enthält den
verlängerten Instagram-Token verschlüsselt und ist ohne die Umgebungsvariable
wertlos. Das betrifft nur alte Instagram-Login-Apps, der Token eines Systemnutzers
läuft nicht ab. Jeder Befehl, der sich bei Instagram anmeldet, verlängert ihn etwa einmal
die Woche. Läuft das Tool 60 Tage gar nicht, brauchst du einen neuen Token.

## Tests

    python3 test_youtube.py; python3 test_instagram.py; python3 test_anmelden.py

Sie laufen gegen einen nachgebauten Server auf dem eigenen Rechner und erreichen
YouTube und Instagram nie.
