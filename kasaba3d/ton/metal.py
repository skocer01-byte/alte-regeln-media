"""Metal fuer die Stellen, an denen Gus sich fetzt.

Riffs und Schlagzeug entstehen hier im Code. Die Gitarren und der Bass sind
berechnete Saiten (Karplus und Strong) durch einen nachgebauten Verstaerker,
das Schlagzeug spielt FluidSynth mit demselben Soundfont wie die Kapelle.
Keine fremde Aufnahme, kein fremdes Riff, siehe LIZENZ.md.
"""
import os, subprocess
import mido
import numpy as np
from musik import RATE, TON, soundfont

KICK, SNARE, HAT, TOM1, TOM2, BECKEN, CHINA, RIDE = 36, 40, 42, 47, 43, 49, 52, 53

# Ein Takt hat 16 Schritte. (Schritt, Laenge, Halbton ueber dem Grundton, abgedaempft)
GALOPP = [(0, 2, 0, 1), (2, 1, 0, 1), (3, 1, 0, 1), (4, 2, 0, 1), (6, 1, 0, 1), (7, 1, 0, 1),
          (8, 2, 0, 1), (10, 1, 0, 1), (11, 1, 0, 1), (12, 2, 3, 0), (14, 2, 1, 0)]
GALOPP2 = GALOPP[:9] + [(12, 2, 6, 0), (14, 2, 5, 0)]
SAEGE = [(0, 1, 0, 1), (1, 1, 0, 1), (2, 2, 1, 0), (4, 1, 0, 1), (5, 1, 0, 1), (6, 2, 3, 0),
         (8, 1, 0, 1), (9, 1, 0, 1), (10, 2, 6, 0), (12, 2, 5, 0), (14, 2, 1, 0)]
STAMPF = [(0, 3, 0, 0), (3, 1, 0, 1), (4, 1, 0, 1), (6, 2, 0, 1), (8, 3, 1, 0), (11, 1, 0, 1), (12, 1, 0, 1), (14, 2, 0, 1)]
FOLGE = [(GALOPP, "treiben"), (GALOPP2, "treiben"), (SAEGE, "rasen"), (SAEGE, "rasen"),
         (STAMPF, "stampfen"), (STAMPF, "stampfen")]


def saite(note, dauer, daempf, zufall):
    """Gezupfte Saite. Abgedaempft verliert sie in jeder Schwingung viel mehr."""
    N = max(2, round(RATE / (440 * 2 ** ((note - 69) / 12)) - .5))
    runden = int(dauer * RATE) // N + 2
    y = np.zeros((runden + 1) * N + 1)
    anschlag = zufall.uniform(-1, 1, N)
    y[1:N + 1] = anschlag - np.roll(anschlag, N // 7)        # Plektrum nah am Steg
    halt = np.exp(-N / RATE / (.07 if daempf else 1.6))
    for k in range(1, runden + 1):
        a = k * N + 1
        y[a:a + N] = halt * .5 * (y[a - N:a] + y[a - N - 1:a - 1])
    y = y[1:int(dauer * RATE) + 1]
    n = min(len(y) // 2, int(.004 * RATE))
    y[-n:] *= np.linspace(1, 0, n)
    return y


def _trommeln(schlaege, dauer, arbeit):
    m = mido.MidiFile(ticks_per_beat=960)
    spur = mido.MidiTrack()
    m.tracks.append(spur)
    spur += [mido.MetaMessage("set_tempo", tempo=1000000), mido.Message("program_change", channel=9, program=16)]
    ev = sorted([(t, 1, n, v) for t, n, v in schlaege] + [(t + .04, 0, n, 0) for t, n, v in schlaege])
    jetzt = 0
    for t, an, note, v in ev:
        spur.append(mido.Message("note_on" if an else "note_off", channel=9, note=note, velocity=v,
                                 time=round(t * 960) - jetzt))
        jetzt = round(t * 960)
    mid, wav = os.path.join(arbeit, "metal.mid"), os.path.join(arbeit, "metal.wav")
    m.save(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-R", "0", "-r", str(RATE), "-O", "float", "-T", "wav",
                    "-F", wav, soundfont(), mid], check=True, stdout=subprocess.DEVNULL)
    roh = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "2", "-ar", str(RATE), "pipe:1"],
                         stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(roh, np.float32).reshape(-1, 2).astype(np.float64)
    n = round(dauer * RATE)
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


def _eins(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)


def spielen(dauer, cfg, arbeit, filtern):
    """Ein Metalstueck, das genau dauer Sekunden fuellt und auf einem Schlag endet."""
    takt = 4 * 60 / cfg.get("metal_tempo", 184)
    zahl = max(1, round(dauer / takt))
    s = dauer / zahl / 16
    grund = 35 + (TON[cfg.get("grundton", "C")] - 11) % 12       # H1 bis B2, tief gestimmt
    n = round(dauer * RATE)
    spuren = np.zeros((3, n))                                    # links, rechts, Bass
    zufall = [np.random.default_rng(k) for k in (1, 2, 3)]       # zwei Gitarren, nie ganz gleich
    schlaege = []

    def rein(k, y, t):
        a = int(t * RATE)
        y = y[:max(0, n - a)]
        spuren[k, a:a + len(y)] += y

    for i in range(zahl):
        riff, art = FOLGE[i % len(FOLGE)]
        t = i * 16 * s
        for p, l, halb, d in riff:
            for k in (0, 1):
                for ton, v in ((0, 1), (7, .8), (12, .5)):
                    wann = t + p * s + zufall[k].uniform(0, .006)
                    rein(k, v * (.8 if d else 1) * saite(grund + halb + ton, l * s * (.8 if d else .97), d, zufall[k]), wann)
            rein(2, saite(grund + halb - 12, l * s * .9, 0, zufall[2]), t + p * s)
        if i % 2 == 0:
            schlaege.append((t, BECKEN, 118))
        for p in range(16):
            x = t + p * s
            if art == "treiben":
                if p % 4 != 1:
                    schlaege.append((x, KICK, 118 if p % 4 == 0 else 104))
                if p in (4, 12):
                    schlaege.append((x, SNARE, 124))
                if p % 2 == 0:
                    schlaege.append((x, HAT, 84))
            elif art == "rasen":                                 # durchgehende Doppelbass
                schlaege.append((x, KICK, 112))
                if p % 4 == 2:
                    schlaege.append((x, SNARE, 120))
                if p % 4 == 0:
                    schlaege.append((x, RIDE, 84))
            else:                                                # halbes Tempo, Platz fuer den Kopf
                if p in [r[0] for r in riff]:
                    schlaege.append((x, KICK, 124))
                if p == 8:
                    schlaege.append((x, SNARE, 127))
                if p % 4 == 0:
                    schlaege.append((x, CHINA, 88))
        if i % 4 == 3 or i == zahl - 1:                          # Lauf ueber die Toms
            for p, trommel in zip(range(12, 16), (SNARE, TOM1, TOM1, TOM2)):
                schlaege.append((t + p * s, trommel, 120))

    amp = ("highpass=f=95,equalizer=f=800:t=q:w=0.7:g=6,volume=26dB,asoftclip=type=tanh:oversample=4,"
           "highpass=f=75,equalizer=f=130:t=q:w=1:g=4,equalizer=f=450:t=q:w=1:g=-4,"
           "lowpass=f=5200:p=2,lowpass=f=7000:p=2")
    spuren[:2] /= np.abs(spuren[:2]).max() + 1e-9
    g = np.stack([_eins(filtern(spuren[k], amp)) for k in (0, 1)], 1)
    g = g @ np.array([[.92, .08], [.08, .92]])
    bass = _eins(filtern(spuren[2] / (np.abs(spuren[2]).max() + 1e-9),
                         "lowpass=f=900,volume=12dB,asoftclip=type=tanh:oversample=4,lowpass=f=1200"))
    # Schlagzeug vorn, sonst klingt es nach Brei
    tr = filtern(_trommeln(schlaege, dauer, arbeit),
                 "equalizer=f=65:t=q:w=1.2:g=5,equalizer=f=400:t=q:w=1:g=-5,acompressor=threshold=-24dB:ratio=4:attack=12:release=90")
    return filtern(.5 * g + .3 * bass[:, None] + .95 * _eins(tr), "volume=-8dB,asoftclip=type=tanh:oversample=4")
