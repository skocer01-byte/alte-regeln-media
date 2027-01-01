# Tonspur einer Folge

    python3 kasaba3d/ton/vertonen.py e01

Braucht `edge-tts`, `pocketsphinx`, `mido`, `numpy`, `ffmpeg`, `fluidsynth` und den Soundfont
FluidR3 (`apt-get install -y fluidsynth fluid-soundfont-gm`, sonst
`SOUNDFONT=<pfad>` setzen). edge-tts spricht mit `speech.platform.bing.com`,
der Host muss im Arbeitsbereich freigegeben sein.

## Stimmen
Die Besetzung steht für alle Folgen in `stimmen.json`, dadurch klingt jede
Figur immer gleich. Der Erzähler ist Selims eigene Stimme aus ElevenLabs
(`dienst: aufnahme`), die Figuren sprechen kostenlos über edge-tts.

Erzähler aufnehmen:
1. `vertonen.py e01 --text erzaehler` zeigt genau seinen Text
2. In ElevenLabs mit `eleven_v4` und der `voice_id` aus `stimmen.json` in EINEM
   Stück erzeugen. Der Text mit Regie in eckigen Klammern liegt in
   `folgen/<folge>/aufnahme/regie.txt`. Selim will viel Emotion, ruhig übertrieben,
   also fast jeden Satz anders spielen. Die Wörter selbst bleiben gleich
3. Als `folgen/e01/aufnahme/erzaehler.mp3` speichern

Eine lokale KI oder das Mikrofon gehen genauso, es zählt nur die Datei. Die
Wortzeiten findet `abgleich.py` selbst. Ohne Aufnahme testet `--ersatz` den
Ablauf mit einer kostenlosen Stimme.

## Neue Folge
`folgen/<folge>/script.txt` schreiben, eine Zeile je Satz, ein Sprecher je
Zeile, dazu `ton.json`:

| Feld | Bedeutung |
|---|---|
| `beats` | Pflicht. Sieben Zeilennummern ab 1: erste Zeile jedes Beats, die siebte ist der Haken |
| `sprecher` | `{"12": "kevin"}`, nur Zeilen, die nicht der Erzähler spricht |
| `pausen_nach` | Pause in Sekunden nach einer Zeile, sonst 0,16, bei Beatwechsel 0,35 |
| `musik` | `grundton` (C bis B), `tempo` ab 120, `thema` 0 bis 2 |
| `musik_stopp` | Zeilen, in denen die Musik abreißt, für trockene Pointen |
| `effekte` | Klänge fest im Mix, siehe `effekte.py`. Für die Folgen leer lassen, dort legt sie der Schnitt |

Für jede Folge Grundton und Thema wechseln, dann klingt keine wie die andere.

## Ergebnis in `folgen/<folge>/ton/`
- `mix.mp3`: fertige Tonspur, -14 LUFS
- `stimme.mp3`, `musik.mp3`, `effekte.mp3`: Einzelspuren, gleich lang
- `zeiten.json`: `dauer`, `beats`, `saetze` und die flache Liste `woerter`
  (`text`, `start`, `ende`, `zeile` ab 0, `sprecher`), Sekunden ab Beginn des Mixes
- `untertitel.srt`: Untertitel je Satz

Am Ende misst das Skript die fertige Datei und bricht mit Fehler ab, wenn
Länge, Zeitmarken, Lautheit oder Abstand der Musik nicht stimmen.

## Klänge
`klaenge/` enthält alle Effekte als einzelne WAV, erzeugt mit
`python3 kasaba3d/ton/effekte.py`.

## Erzähler aus der lokalen KI

Eine WAV oder MP3 je Zeile nach `folgen/<folge>/aufnahme/erzaehler_stimme3/`, benannt nach der
Zeilennummer im Skript (`001.wav` ist Zeile 1, Figurenzeilen fehlen einfach). In `ton.json` der Folge
`"erzaehler": "erzaehler_lokal"` eintragen. Ohne diesen Eintrag spricht der Erzähler aus `stimmen.json`.
Mit `--ziel <ordner>` landet das Ergebnis woanders, zum Anhören vor der Freigabe.

Einzelne Zeilen anders klingen lassen: in `ton.json` unter `"filter"` die Zeilennummer und einen
ffmpeg Filter eintragen, zum Beispiel `"20": "lowpass=f=900"` für dumpf.

## Metal, wenn Gus sich fetzt

In `ton.json` unter `"metal"` die Zeilen von und bis eintragen, zum Beispiel `"metal": [[12, 18]]`.
Dort spielt statt der Kapelle ein eigenes Metalstück aus `metal.py`, es setzt hart ein und endet hart.
Tempo bei Bedarf unter `"musik"` mit `"metal_tempo"` (sonst 184). Ein `musik_stopp` direkt danach
macht die nächste Zeile trocken. An Länge und Zeitmarken ändert der Metal nichts.

Soll die Pause nach einer Zeile ganz ohne Ton sein, damit beim Hochladen Musik aus der App dazukommen
kann: `"still_nach": [14]`. Start und Ende der Lücke stehen danach in `zeiten.json` unter `ohne_ton`.
