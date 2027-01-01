# Klotzfiguren-Pipeline

Englischsprachige Kurzvideos im Format "In this town ...", gerendert mit
Blender als Python-Modul. Nachfolger der 2D-Vektorpipeline unter
`sozun-asli/werkzeuge/`, die weiter nutzbar bleibt.

## Für eine neue Sitzung: was zuerst zu tun ist

    pip install --break-system-packages bpy edge-tts mido numpy pocketsphinx
    apt-get install -y fluidsynth fluid-soundfont-gm

`bpy` ist Blender als Python-Modul, hier getestet mit 5.3.1. `edge-tts` ist
die kostenlose Erzählstimme. Danach liegt alles Weitere in diesem Ordner.

Dann in jedem Skript:

    import sys; sys.path.insert(0, "<pfad>/kasaba3d/kit")

## Dateien

| Datei | Inhalt |
|---|---|
| `kit/figur.py` | Figurenbaukasten: Körper, Gesichter, Frisuren, Mimik |
| `kit/gus.py` | Gus, die wiederkehrende Nebenfigur, samt Einflussregel |
| `kit/kevin.py` | Kevin, der Schatten der Schwester, festes Aussehen |
| `kit/bewegung.py` | Bewegung als reine Funktion der Zeit: Gehen, Tanzen, Glotzen, Sprechen, Sitzen |
| `kit/szenen.py` | Gemeinsame Szenen aller Folgen: laden, gasse, schlafzimmer, schatten, stadt, alltag, gusfenster, streit |
| `kit/kueche.py` | Küche mit Esstisch und Haustür, ein Raum mit zwei Kameras |
| `kit/gans.py`, `kit/leute.py` | Die Gans und das feste Aussehen der Familie |
| `kit/raum.py` | Räume, Möbel, Häuser, Laternen, Lampen |
| `kit/leben.py` | Farbstreuung, Schieflagen, gegliederte Böden, Kleinkram |
| `kit/rendern.py` | Zwei Renderprofile, Vorschau und final |
| `kit/kamera.py` | Einstellungsgrößen und Fahrten, in Worten statt Koordinaten |
| `kit/licht.py` | Leuchtende Birnen und Fülllicht für EEVEE |
| `kit/untertitel.py` | Wort-für-Wort-Untertitel, gesprochenes Wort rot |
| `kit/zusammenfassen.py` | Unbewegtes zu einem Netz, macht den Render schnell |
| `folge_bauen.py` | Folge rein, Video raus, samt Qualitätstor |
| `pc/` | Startbefehl für den Endrender auf Selims PC |
| `ton/` | Tonspur: Stimme, eigene Musik, Mischung, Zeitmarken, siehe `ton/README.md` |
| `folgen/STRUKTUR.md` | Der Sechs-Beat-Aufbau einer Folge |
| `folgen/e01/` | Folge 1: Skript, Sets, Gus' Nebenstrang |

## Eine Folge bauen

    apt-get install -y libegl1 libgl1-mesa-dri mesa-vulkan-drivers ffmpeg
    python folge_bauen.py e01 --blatt     ein Bild je Einstellung
    python folge_bauen.py e01             Vorschau, ausgabe/e01_vorschau.mp4
    python folge_bauen.py e01 --final     Endrender mit EEVEE

Eine Folge braucht in `folgen/eNN/` vier Dinge: `sets.py`, `schnitt.json`,
`ton/zeiten.json` und `ton/mix.mp3`. In `schnitt.json` hängt jede Einstellung
an einer Textstelle (`"ab": "She flipped"`), nicht an Sekunden. Eine neue
Stimme verschiebt also alle Schnitte von selbst. Weitere Felder:

- `kamera`: ziel, groesse, winkel, hoehe, fahrt, siehe `kit/kamera.py`
- `optionen`: gehen an die Set-Funktion
- `szene_ab`, `tempo`: ab welcher Szenenzeit und wie schnell sie läuft
- `marke`: `{"name": "schalter", "wort": "flipped"}` legt einen Moment der
  Szene genau auf ein gesprochenes Wort
- `licht`: `{"fuell": 0.5}` überschreibt Werte aus `kit/licht.py`
- `takt`: Sekunden je Bild, die Kamera wechselt dann von selbst (1,3 ist
  Standard, 0 schaltet ab). `kameras` gibt die Bilder stattdessen einzeln vor
- `stoss`: Textstellen, auf denen das Bild heranspringt und wackelt
- `ersatz`: Set, das einspringt, solange das eigentliche noch fehlt

Oben in der Datei stehen `einblendungen` und `klaenge` (Soundeffekte aus
`ton/klaenge/`, auf ein Wort gelegt). Ohne Stimme geht es mit `--schaetzen`.

Abgebrochene Renders laufen beim nächsten Start dort weiter, wo sie waren.
Am Ende prüft das Qualitätstor Länge, Format, Größe, Lautheit und
Schwarzbilder.

Endrender auf dem PC: `pc/Folge rendern.bat` doppelklicken. Das holt den
Stand von GitHub (Zweig main) und legt fertige Videos in `fertig/` ab.

EEVEE läuft mit `mesa-vulkan-drivers` auch hier auf der CPU, rund 10 bis 20
Sekunden für ein kleines Bild. Für Lichtproben reicht das:
`EEVEE=1 SAMPLES=12 python folge_bauen.py e01 --blatt --nur 6,8`

## Die drei Dinge, die beim Bauen schon teuer waren

**Würfelgröße.** `primitive_cube_add(size=2)`, nicht `size=1`. Alle Maße im
Baukasten sind Halbkanten. Mit `size=1` ist jedes Teil halb so groß wie
gedacht und die Figur fällt auseinander.

**Skalierung festrechnen.** `klotz()` rechnet die Skalierung sofort ins Netz
(`transform_apply`). Sonst erbt jedes Kind die Skalierung des Elters, ein
Auge am flacheren Kopf wird in der Tiefe gestaucht, und die Kantenrundung
fällt an ungleich skalierten Quadern ungleich breit aus.

**Kinder bekommen keine Eltern-Inverse.** Dadurch zählt `loc` im
Elternsystem. Nur so lassen sich Gesichtsteile am Kopf in kleinen, lesbaren
Zahlen angeben.

## Rendern: gemessene Zahlen

Gassen-Set, 1197 Objekte, 720x1280, zwei CPU-Kerne, Workbench:

| Einstellung | pro Bild | 105-Sekunden-Folge |
|---|---|---|
| alles an, AA 16 | 12,58 s | 11,0 h |
| ohne Schatten | 4,17 s | 3,7 h |
| AA 8 | 6,52 s | 5,7 h |
| AA 5 | 4,55 s | 4,0 h |
| ohne Schatten und Cavity | 3,18 s | 2,8 h |

Die Zeit steckt in Schatten mal Kantenglättung, nicht in der Objektzahl und
nicht in den Modifikatoren. Das Festrechnen der Kantenrundung brachte
gemessene 0,08 Sekunden, also nichts.

Daraus folgt die Arbeitsteilung: Vorschauen laufen hier mit Workbench,
der Endrender läuft auf Selims Rechner mit EEVEE auf der Radeon RX 9070 XT.

Die Tabelle galt vor `kit/zusammenfassen.py`. Damit braucht dasselbe Bild mit
Schatten nur noch grob eine bis zweieinhalb Sekunden.

## Was Workbench NICHT zeigt

`raum.py` setzt mit jeder Lampe eine echte Lichtquelle. Workbench ignoriert
Szenenlicht vollständig und nutzt ein eingebautes Studiolicht. Deshalb sehen
in den Vorschauen zwei Dinge falsch aus, die in EEVEE stimmen:

- Brennende Fenster sind nur kräftig gelbe Flächen ohne Schein
- Die Zimmerdecke bleibt schwarz, weil sie nach unten zeigt und das
  Studiolicht von oben kommt

## Noch offen


## Szenen und Bewegung

`sets.SETS[name](**optionen)` gibt eine Szene zurück. Vor jedem Bild
`szene.posieren(sekunden)` aufrufen, mehr nicht. `szene.marken` nennt die
Zeitpunkte der Gags. Bewegung ist überall eine reine Funktion der Zeit, es
gibt keine Keyframes, Bilder lassen sich also einzeln und parallel rendern.

Mundbewegung: `szene.sprechzeiten = {"kevin": [(ab, bis), ...]}` in
Szenensekunden, am besten je Wort ein Eintrag. Wer darin steht, bewegt den
Mund nur zu diesen Zeiten.

Was teuer war: Das Licht sitzt IN der Birne. Ohne `visible_shadow = False`
wirft die Birne in EEVEE Schatten in alle Richtungen und das Zimmer bleibt
dunkel. Beim Zusammenfassen dürfen Birnen deshalb nicht mit ins große Netz.

Mit dem Softwaretreiber im Arbeitsbereich stürzt EEVEE ab und zu ohne
erkennbaren Grund ab. Bilder daher einzeln speichern und beim Neustart die
fertigen überspringen.
