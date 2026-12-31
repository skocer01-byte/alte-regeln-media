"""Hintergrundmusik, fuer jede Folge neu komponiert: schnell und albern.

Die Noten entstehen hier im Code, gespielt werden sie von FluidSynth mit dem
Soundfont FluidR3 (MIT-Lizenz). Es steckt keine fremde Aufnahme und keine
fremde Melodie drin, siehe LIZENZ.md.

Jeder Abschnitt fuellt genau die Zeit seines Beats, das Tempo wird dafuer
leicht gedehnt. So faellt jeder Wechsel der Musik auf den Wechsel im Text.
"""
import os, subprocess
import mido
import numpy as np

RATE = 48000
TON = {n: i for i, n in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"])}
DUR = [0, 2, 4, 5, 7, 9, 11]
# Kanal, Instrument, Platz im Stereobild
KANAELE = {"tuba": (0, 58, 60), "zupf": (1, 45, 44), "xylo": (2, 13, 84), "fagott": (3, 70, 52),
           "klari": (4, 71, 78), "blech": (5, 61, 64), "schlag": (9, 0, 64), "stoss": (6, 55, 64)}
KICK, SNARE, HAT, BLOCK, KLATSCH, TOM, BECKEN, RATSCHE = 36, 38, 42, 76, 39, 45, 49, 58

# Vier Takte im Viervierteltakt: Akkordstufen und Melodie (Stufe oder None, Viertel)
THEMEN = [
    ([0, 3, 4, 0],
     [[(4, .5), (4, .5), (5, .5), (4, .5), (2, 1), (0, 1)], [(3, .5), (5, .5), (7, 1), (5, .5), (None, .5), (5, 1)],
      [(4, .5), (6, .5), (8, .5), (6, .5), (4, 1), (1, 1)], [(2, .5), (4, .5), (7, 1), (None, 1), (7, 1)]]),
    ([0, 5, 1, 4],
     [[(0, .5), (None, .5), (2, .5), (4, .5), (7, .5), (4, .5), (2, 1)], [(5, .5), (None, .5), (7, .5), (9, .5), (7, 1), (5, 1)],
      [(8, .5), (7, .5), (5, .5), (3, .5), (1, 1), (3, 1)], [(4, .5), (4, .5), (None, .5), (4, .5), (6, 1), (8, 1)]]),
    ([0, 0, 3, 4],
     [[(7, .5), (6, .5), (7, .5), (4, .5), (None, 1), (4, 1)], [(7, .5), (6, .5), (7, .5), (9, .5), (None, 1), (7, 1)],
      [(5, .5), (3, .5), (5, .5), (7, .5), (10, 1), (7, 1)], [(8, .5), (6, .5), (4, .5), (1, .5), (4, 1), (None, 1)]]),
]


class Noten:
    def __init__(self, grund):
        self.grund, self.ev = grund, []

    def stufe(self, s, okt):
        o, r = divmod(int(s), 7)
        return 12 * (okt + 1 + o) + self.grund + DUR[r]

    def spiel(self, wer, note, t, d, v):
        self.ev.append((max(0, t), d, KANAELE[wer][0], note, int(v)))

    def _meldungen(self):
        """Noten als MIDI-Meldungen. Klingt derselbe Ton noch, wenn er neu
        angeschlagen wird, endet der alte vorher. Sonst schaltet sein
        verspaetetes note_off den neuen Ton stumm."""
        je_ton = {}
        for t, d, k, note, v in sorted(self.ev):
            je_ton.setdefault((k, note), []).append([t, t + d, v])
        for (k, note), liste in je_ton.items():
            for i, (a, b, v) in enumerate(liste):
                if i + 1 < len(liste):
                    b = min(b, liste[i + 1][0] - 0.005)
                if b > a:
                    yield a, 1, mido.Message("note_on", channel=k, note=note, velocity=v)
                    yield b, 0, mido.Message("note_off", channel=k, note=note)

    def schreiben(self, pfad):
        m = mido.MidiFile(ticks_per_beat=960)
        spur = mido.MidiTrack()
        m.tracks.append(spur)
        spur.append(mido.MetaMessage("set_tempo", tempo=1000000))   # 1 Viertel = 1 Sekunde
        for k, prog, pan in KANAELE.values():
            spur.append(mido.Message("program_change", channel=k, program=prog))
            spur.append(mido.Message("control_change", channel=k, control=91, value=30))
            spur.append(mido.Message("control_change", channel=k, control=10, value=pan))
        jetzt = 0
        for t, _, msg in sorted(self._meldungen(), key=lambda e: (e[0], e[1])):
            tick = round(t * 960)
            spur.append(msg.copy(time=tick - jetzt))
            jetzt = tick
        m.save(pfad)


def _abschnitt(n, beat, a, b, takt, thema):
    akkorde, melodie = thema
    zahl = max(1, round((b - a) / takt))
    T = (b - a) / zahl
    q = T / 4

    def melo(wer, okt, i, t, v):
        x = t
        for s, d in melodie[i % 4]:
            if s is not None:
                n.spiel(wer, n.stufe(s, okt), x, d * q * .75, v)
            x += d * q

    def humpta(s, t, v=88, trommel=True):
        for k, x in enumerate((0, 4 - 7, 0, 4 - 7)):          # Grundton, Quinte darunter
            if k % 2 == 0:
                n.spiel("tuba", n.stufe(s + (x if k else 0), 2), t + k * q, q * .55, v)
            else:
                for i in (0, 2, 4):
                    n.spiel("zupf", n.stufe(s + i, 4), t + k * q, q * .4, v - 14)
        n.spiel("tuba", n.stufe(s - 3, 2), t + 2 * q, q * .55, v - 6)
        if trommel:
            for k in range(4):
                n.spiel("schlag", KICK if k % 2 == 0 else SNARE, t + k * q, .1, v - (4 if k % 2 == 0 else 18))
                n.spiel("schlag", HAT, t + (k + .5) * q, .1, v - 30)

    for i in range(zahl):
        t, s, letzter = a + i * T, akkorde[i % 4], i == zahl - 1
        if beat == 1:                     # Regel: sofort volle Kapelle
            humpta(s, t)
            melo("xylo", 5, i, t, 92)
        elif beat == 2:                   # Alltag: das Fagott watschelt durch die Stadt
            humpta(s, t, 82)
            melo("fagott", 3, i, t, 84)
            if i % 2:
                n.spiel("schlag", BLOCK, t + 3 * q, .1, 90)
                n.spiel("schlag", BLOCK, t + 3.5 * q, .1, 76)
        elif beat == 3:                   # einer bricht sie: Klarinette, zum Schluss Trommelwirbel
            humpta(s, t, 84, trommel=not letzter)
            melo("klari", 5, i, t, 78)
            if letzter:
                for k in range(16):
                    n.spiel("schlag", SNARE, t + k * q / 4, .05, 46 + 4 * k)
        elif beat == 4:                   # der Preis: uebertriebenes Drama, dann Zehenspitzen
            if i == 0:
                for k, (x, tiefe) in enumerate(((0, 0), (1.0, -1), (2.0, -4))):
                    for halb in (0, 3, 6):
                        n.spiel("blech", n.stufe(0, 3) + tiefe + halb, t + x * q, q * (.6 if k < 2 else 1.8), 104)
                    n.spiel("tuba", n.stufe(0, 2) + tiefe, t + x * q, q * (.6 if k < 2 else 1.8), 108)
                n.spiel("schlag", BECKEN, t + 2 * q, 1.5, 96)
            else:
                for k, halb in enumerate((0, 1, 0, -1, 0, 3, 2, 1)):
                    n.spiel("zupf", n.stufe(0, 3) + halb, t + k * q / 2, q * .3, 88)
                n.spiel("schlag", BLOCK, t + 2 * q, .1, 78)
        elif beat == 5:                   # Geheimnis: Schleichmusik wie ein sehr schlechter Spion
            for k, halb in enumerate((0, None, 3, 5, None, 6, 5, 3)):
                if halb is not None:
                    n.spiel("tuba" if i % 2 else "fagott", n.stufe(0, 2) + halb, t + k * q / 2, q * .35, 90)
            for k in (1, 3):
                n.spiel("zupf", n.stufe(0, 4) + 3, t + k * q, q * .3, 74)
                n.spiel("zupf", n.stufe(0, 4) + 6, t + k * q, q * .3, 74)
                n.spiel("schlag", KLATSCH, t + k * q, .1, 62)
            if i % 4 == 3:
                n.spiel("schlag", RATSCHE, t + 3 * q, .8, 70)
        elif beat == 6:                   # Schlupfloch: alle zusammen, Blech ruft dazwischen
            humpta(s, t, 90)
            melo("xylo", 5, i, t, 90)
            melo("klari", 5, i, t, 66)
            for halb in (0, 2, 4):
                n.spiel("blech", n.stufe(s + halb, 4), t + 3.5 * q, q * .3, 78)
        else:                             # Haken: Kapelle, dann ein trockener Schlusspunkt
            if not letzter:
                humpta(s, t, 86)
                melo("xylo", 5, i, t, 88)
            else:
                for x, st in ((0, 4), (.5, 4), (1, 0)):
                    for halb in (0, 2, 4):
                        n.spiel("blech", n.stufe(st + halb, 3), t + x * q, q * .35, 100)
                    n.spiel("tuba", n.stufe(st, 2), t + x * q, q * .35, 104)
                n.spiel("schlag", BECKEN, t + q, .8, 84)


def soundfont():
    for p in (os.environ.get("SOUNDFONT"), "/usr/share/sounds/sf2/FluidR3_GM.sf2"):
        if p and os.path.exists(p):
            return p
    raise SystemExit("FluidR3_GM.sf2 fehlt. apt install fluid-soundfont-gm, oder SOUNDFONT=<pfad> setzen.")


def komponieren(beats, dauer, cfg, arbeit):
    """beats: [{'beat', 'start', 'ende'}]. Gibt Stereo-Array der Laenge dauer zurueck."""
    n = Noten(TON[cfg.get("grundton", "C")])
    takt = 4 * 60 / max(120, cfg.get("tempo", 144))     # unter 120 ist es nicht mehr albern
    thema = THEMEN[cfg.get("thema", 0) % len(THEMEN)]
    for b in beats:
        _abschnitt(n, b["beat"], b["start"], b["ende"], takt, thema)
    mid, wav = os.path.join(arbeit, "musik.mid"), os.path.join(arbeit, "musik_roh.wav")
    n.schreiben(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(RATE), "-O", "float",
                    "-T", "wav", "-F", wav, soundfont(), mid], check=True, stdout=subprocess.DEVNULL)
    roh = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "2",
                          "-ar", str(RATE), "pipe:1"], stdout=subprocess.PIPE, check=True).stdout
    m = np.frombuffer(roh, np.float32).reshape(-1, 2).astype(np.float64)
    laenge = round(dauer * RATE)
    m = np.pad(m, ((0, max(0, laenge - len(m))), (0, 0)))[:laenge].copy()
    aus = int(0.3 * RATE)
    m[-aus:] *= np.linspace(1, 0, aus)[:, None]
    return m
