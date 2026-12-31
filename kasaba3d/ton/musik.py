"""Hintergrundmusik, fuer jede Folge neu komponiert.

Die Noten entstehen hier im Code, gespielt werden sie von FluidSynth mit dem
Soundfont FluidR3 (MIT-Lizenz). Es steckt keine fremde Aufnahme und keine
fremde Melodie drin, siehe LIZENZ.md.

Die Musik folgt den sechs Beats. Jeder Abschnitt fuellt genau die Zeit seines
Beats, das Tempo wird dafuer leicht gedehnt. So faellt jeder Wechsel in der
Musik auf den Wechsel in der Erzaehlung.
"""
import os, subprocess
import mido
import numpy as np

RATE = 48000
TON = {n: i for i, n in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"])}
MOLL = [0, 2, 3, 5, 7, 8, 10]
KANAELE = {"spieluhr": (0, 10), "streicher": (1, 48), "chor": (2, 52), "bass": (3, 43),
           "zupf": (4, 45), "klavier": (5, 0), "pauke": (6, 47), "glocke": (7, 14),
           "zittern": (8, 44), "flaeche": (10, 89)}

# Acht Takte im Dreiviertel, (Stufe, Laenge in Vierteln). Akkorde als Stufe.
THEMEN = [
    ([0, 5, 3, 4, 0, 5, 4, 0],
     [[(4, 1), (2, 1), (0, 1)], [(5, 2), (4, 1)], [(3, 1), (5, 1), (7, 1)], [(6, 2), (4, 1)],
      [(7, 1), (4, 1), (2, 1)], [(5, 1), (4, 1), (2, 1)], [(1, 2), (-1, 1)], [(0, 3)]]),
    ([0, 3, 0, 4, 5, 3, 4, 0],
     [[(0, 1), (2, 1), (4, 1)], [(5, 1.5), (4, .5), (3, 1)], [(4, 2), (2, 1)], [(1, 2), (-1, 1)],
      [(0, 1), (2, 1), (5, 1)], [(7, 2), (5, 1)], [(6, 1), (4, 1), (1, 1)], [(0, 3)]]),
    ([0, 6, 5, 4, 0, 6, 4, 0],
     [[(7, 2), (4, 1)], [(6, 2), (3, 1)], [(5, 1), (4, 1), (2, 1)], [(4, 3)],
      [(7, 1), (8, 1), (9, 1)], [(8, 2), (6, 1)], [(4, 1), (6, 1), (8, 1)], [(7, 3)]]),
]


class Noten:
    def __init__(self, grund):
        self.grund, self.ev = grund, []

    def stufe(self, s, okt, dur=False):
        """Tonleiterstufe als MIDI-Nummer. dur hebt die siebte Stufe an (Dominante)."""
        o, r = divmod(int(s), 7)
        return 12 * (okt + 1 + o) + self.grund + MOLL[r] + (1 if dur and r == 6 else 0)

    def spiel(self, wer, note, t, d, v):
        k = KANAELE[wer][0]
        self.ev.append((max(0, t), d, k, note, int(v)))

    def akkord(self, wer, s, okt, t, d, v):
        for i in (0, 2, 4):
            self.spiel(wer, self.stufe(s + i, okt, s == 4), t, d, v)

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
        for k, prog in KANAELE.values():
            spur.append(mido.Message("program_change", channel=k, program=prog))
            spur.append(mido.Message("control_change", channel=k, control=91, value=85))
        for (k, _), pan in zip(KANAELE.values(), (74, 54, 64, 64, 44, 58, 64, 84, 50, 64)):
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
    q = T / 3

    def melo(wer, okt, i, t, v):
        x = t
        for s, d in melodie[i % 8]:
            n.spiel(wer, n.stufe(s, okt, akkorde[i % 8] == 4), x, d * q * 1.4, v)
            x += d * q

    for i in range(zahl):
        t, s = a + i * T, akkorde[i % 8]
        tief = s - 7 if s > 3 else s
        if beat == 1:                     # Regel: nackte Spieluhr ueber einem Orgelpunkt
            melo("spieluhr", 5, i, t, 78)
            if i == 0:
                n.spiel("flaeche", n.stufe(0, 2), a, b - a, 62)
                n.spiel("bass", n.stufe(0, 2), a, b - a, 48)
        elif beat == 2:                   # Alltag: ein schiefer kleiner Walzer
            melo("spieluhr", 5, i, t, 72)
            n.spiel("zupf", n.stufe(tief, 2), t, q, 74)
            n.akkord("zupf", s, 3, t + q, q * .8, 46)
            n.akkord("zupf", s, 3, t + 2 * q, q * .8, 42)
            n.akkord("flaeche", tief, 3, t, T, 38)
        elif beat == 3:                   # jemand bricht sie: Melodie duennt aus, Streicher ziehen an
            if i % 2 == 0:
                melo("spieluhr", 5, i, t, 64)
            v = 44 + 34 * i / max(1, zahl - 1)
            n.akkord("zittern", tief, 3, t, T, v)
            n.spiel("bass", n.stufe(0, 2), t, T, v)
        elif beat == 4:                   # der Preis: Schlag, dann fast nichts, nur Puls
            if i == 0:
                n.spiel("pauke", n.stufe(0, 2), a, 2.5, 112)
                for x in (0, 7, 6):
                    n.spiel("klavier", n.stufe(x, 1), a, 5, 96)
                n.spiel("bass", n.stufe(0, 1), a, min(4, b - a), 58)
                n.spiel("zittern", n.stufe(4, 4), a, b - a, 40)
                n.spiel("zittern", n.stufe(5, 4), a + (b - a) / 2, (b - a) / 2, 42)
            n.spiel("pauke", n.stufe(0, 2), t + (T * .5 if i == 0 else 0), .4, 58)
            n.spiel("pauke", n.stufe(0, 2), t + (T * .5 if i == 0 else 0) + .28, .4, 42)
        elif beat == 5:                   # Geheimnis: Chor und tiefes Klavier
            n.akkord("chor", tief, 3, t, T * 1.05, 62)
            n.akkord("streicher", tief, 3, t, T * 1.05, 46)
            n.spiel("klavier", n.stufe(tief, 2), t, T, 66)
            n.spiel("klavier", n.stufe(melodie[i % 8][0][0], 4), t + 2 * q, T, 50)
        elif beat == 6:                   # Schlupfloch: das Thema kommt zurueck, waermer
            melo("spieluhr", 5, i, t, 70)
            n.akkord("streicher", tief, 3, t, T * 1.05, 56)
            n.spiel("bass", n.stufe(tief, 2), t, T, 54)
            if i >= zahl // 2:
                n.akkord("chor", tief, 3, t, T * 1.05, 44)
        else:                             # Haken: Anfang des Themas, endet offen auf der Dominante
            if i < zahl - 1:
                melo("spieluhr", 5, i, t, 70)
                n.spiel("bass", n.stufe(0, 2), t, T, 50)
            else:
                n.akkord("streicher", 4 - 7, 3, t, T, 52)
                n.spiel("spieluhr", n.stufe(6, 5, True), t, T, 70)
                n.spiel("glocke", n.stufe(4, 3), t, T, 54)


def _anschwellen(musik, ziel, laenge=1.8):
    """Rauschen, das in den Schlag bei Beat 4 hineinzieht und dort abreisst."""
    n = min(int(laenge * RATE), int(ziel * RATE))
    if n < RATE // 4:
        return
    f = np.fft.rfftfreq(n, 1 / RATE)
    for k in range(2):
        r = np.random.default_rng(7 + k).standard_normal(n)
        r = np.fft.irfft(np.fft.rfft(r) * np.exp(-((f - 500) / 420) ** 2), n)
        r *= np.linspace(0, 1, n) ** 3 / np.abs(r).max()
        e = int(ziel * RATE)
        musik[e - n:e, k] += r * np.abs(musik).max() * 0.35


def soundfont():
    for p in (os.environ.get("SOUNDFONT"), "/usr/share/sounds/sf2/FluidR3_GM.sf2"):
        if p and os.path.exists(p):
            return p
    raise SystemExit("FluidR3_GM.sf2 fehlt. apt install fluid-soundfont-gm, oder SOUNDFONT=<pfad> setzen.")


def komponieren(beats, dauer, cfg, arbeit):
    """beats: [{'beat', 'start', 'ende'}]. Gibt Stereo-Array der Laenge dauer zurueck."""
    n = Noten(TON[cfg.get("grundton", "D")])
    takt = 3 * 60 / cfg.get("tempo", 96)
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
    laenge = int(dauer * RATE)
    m = np.pad(m, ((0, max(0, laenge - len(m))), (0, 0)))[:laenge].copy()
    for b in beats:
        if b["beat"] == 4:
            _anschwellen(m, b["start"])
    aus = int(1.2 * RATE)
    m[-aus:] *= np.linspace(1, 0, aus)[:, None] ** 1.5
    return m
