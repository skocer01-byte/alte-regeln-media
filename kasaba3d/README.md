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
| `kit/raum.py` | Räume, Möbel, Häuser, Laternen, Lampen |
| `kit/leben.py` | Farbstreuung, Schieflagen, gegliederte Böden, Kleinkram |
| `kit/rendern.py` | Zwei Renderprofile, Vorschau und final |
| `ton/` | Tonspur: Stimme, eigene Musik, Mischung, Zeitmarken, siehe `ton/README.md` |
| `folgen/STRUKTUR.md` | Der Sechs-Beat-Aufbau einer Folge |
| `folgen/e01/` | Folge 1: Skript, Sets, Gus' Nebenstrang |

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
EEVEE ist ohne Grafikkarte nicht einmal wählbar, die Vulkan-Initialisierung
schlägt fehl.

## Was Workbench NICHT zeigt

`raum.py` setzt mit jeder Lampe eine echte Lichtquelle. Workbench ignoriert
Szenenlicht vollständig und nutzt ein eingebautes Studiolicht. Deshalb sehen
in den Vorschauen zwei Dinge falsch aus, die in EEVEE stimmen:

- Brennende Fenster sind nur kräftig gelbe Flächen ohne Schein
- Die Zimmerdecke bleibt schwarz, weil sie nach unten zeigt und das
  Studiolicht von oben kommt

## Noch offen

- Kamerasystem mit Einstellungsgrößen
- Wort-für-Wort-Untertitel mit rot hervorgehobenem Wort
- Zusammenbau und Qualitätstor
- Unterarmgelenk, damit "arms_crossed" wie verschränkte Arme aussieht
