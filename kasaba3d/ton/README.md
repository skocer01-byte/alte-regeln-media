# Tonspur einer Folge

    python3 kasaba3d/ton/vertonen.py e01

Braucht `edge-tts`, `mido`, `numpy`, `ffmpeg`, `fluidsynth` und den Soundfont
FluidR3 (`apt-get install -y fluidsynth fluid-soundfont-gm`, sonst
`SOUNDFONT=<pfad>` setzen). edge-tts spricht mit `speech.platform.bing.com`,
der Host muss im Arbeitsbereich freigegeben sein.

## Neue Folge
`folgen/<folge>/script.txt` schreiben, eine Zeile je Satz, dazu `ton.json`:

| Feld | Bedeutung |
|---|---|
| `beats` | Pflicht. Sieben Zeilennummern ab 1: erste Zeile jedes Beats, die siebte ist der Haken |
| `pausen_nach` | Pause in Sekunden nach einer Zeile, sonst 0,32, bei Beatwechsel 0,7 |
| `stimme`, `tempo`, `tonhoehe` | edge-tts, ohne Angabe Christopher, -4%, -2Hz |
| `musik` | `grundton` (C bis B), `tempo` in Vierteln pro Minute, `thema` 0 bis 2 |

Für jede Folge Grundton und Thema wechseln, dann klingt keine wie die andere.

## Ergebnis in `folgen/<folge>/ton/`
- `mix.mp3`: fertige Tonspur, -14 LUFS
- `stimme.mp3`, `musik.mp3`: Einzelspuren, gleich lang
- `zeiten.json`: `dauer`, `beats`, `saetze` und die flache Liste `woerter`
  (`text`, `start`, `ende`, `zeile` ab 0), Sekunden ab Beginn des Mixes
- `untertitel.srt`: Untertitel je Satz

Am Ende misst das Skript die fertige Datei und bricht mit Fehler ab, wenn
Länge, Zeitmarken, Lautheit oder Abstand der Musik nicht stimmen.
`--probe <ordner>` testet den Ablauf ohne Netz mit einer Attrappenstimme.
