"""Tonspur einer Folge bauen.

    python3 kasaba3d/ton/vertonen.py e01

Liest folgen/<folge>/script.txt und ton.json, schreibt nach folgen/<folge>/ton/:
mix.mp3, stimme.mp3, musik.mp3, zeiten.json, untertitel.srt.

    --probe <ordner>   Attrappenstimme (espeak-ng, geschaetzte Zeiten), nur um den
                       Ablauf ohne Netz zu testen. Schreibt nie in den Folgenordner.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import stimme as S, musik as M

RATE = S.RATE
ABSTAND = 15.0      # so viele LU liegt die Musik unter der Stimme
ZIEL = -14.0        # Lautheit des fertigen Mixes in LUFS
VORGABE = {"stimme": "en-US-ChristopherNeural", "tempo": "-4%", "tonhoehe": "-2Hz"}


def filtern(x, af):
    k = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", str(k),
                        "-i", "pipe:0", "-af", af, "-ar", str(RATE), "-f", "f32le", "pipe:1"],
                       input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout
    y = np.frombuffer(r, np.float32).astype(np.float64)
    y = y if k == 1 else y.reshape(-1, k)
    return y[:len(x)] if len(y) >= len(x) else np.concatenate([y, np.zeros((len(x) - len(y),) + x.shape[1:])])


def _messen(eingang, daten=None):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *eingang, "-af",
                        "ebur128=peak=true", "-f", "null", "-"], input=daten,
                       stderr=subprocess.PIPE, check=True).stderr.decode("utf8", "replace")
    ende = e[e.rindex("Summary:"):]
    return float(re.search(r"I:\s+(\S+) LUFS", ende)[1]), float(re.search(r"Peak:\s+(\S+) dBFS", ende)[1])


def lautheit(x):
    k = 1 if x.ndim == 1 else x.shape[1]
    return _messen(["-f", "f32le", "-ar", str(RATE), "-ac", str(k), "-i", "pipe:0"],
                   x.astype(np.float32).tobytes())


def db(x):
    return 10 ** (x / 20)


def redemaske(saetze, n):
    m = np.zeros(n, bool)
    for s in saetze:
        m[int(s["start"] * RATE):int(s["ende"] * RATE)] = True
    return m


def ducken(musik, saetze):
    """In Pausen ab 0,6 Sekunden darf die Musik 5 dB hoch, sonst bleibt sie unten."""
    n = len(musik)
    kurve = np.zeros(n)
    grenzen = [(a["ende"], b["start"]) for a, b in zip(saetze, saetze[1:])]
    grenzen.append((saetze[-1]["ende"], n / RATE))
    for a, b in grenzen:
        if b - a >= 0.6:
            kurve[int(a * RATE):int((b - 0.12) * RATE)] = 5.0
    k = int(0.24 * RATE)
    glatt = np.convolve(np.pad(kurve, k // 2, mode="edge"), np.hanning(k) / np.hanning(k).sum(), "same")
    return musik * db(glatt[k // 2:k // 2 + n])[:, None]


def srt(saetze):
    def z(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    return "\n".join(f"{s['nr']}\n{z(s['start'])} --> {z(s['ende'])}\n{s['text']}\n" for s in saetze)


def attrappe(text, cfg):
    wav = subprocess.run(["espeak-ng", "-v", "en-us", "-s", "150", "--stdout", text],
                         stdout=subprocess.PIPE, check=True).stdout
    ton = S.dekodieren(wav)
    w = text.split()
    g = np.cumsum([0] + [len(x) + 1 for x in w]) / sum(len(x) + 1 for x in w) * len(ton) / RATE
    return ton, [(x, g[i], g[i + 1]) for i, x in enumerate(w)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folge")
    ap.add_argument("--probe", metavar="ORDNER")
    arg = ap.parse_args()
    ordner = os.path.join(HIER, "..", "folgen", arg.folge)
    zeilen = [z.strip() for z in open(os.path.join(ordner, "script.txt"), encoding="utf8") if z.strip()]
    cfg = dict(VORGABE)
    if os.path.exists(p := os.path.join(ordner, "ton.json")):
        cfg.update(json.load(open(p, encoding="utf8")))
    starts = cfg.get("beats")
    if not starts or len(starts) != 7 or starts[0] != 1 or starts != sorted(set(starts)) or starts[-1] > len(zeilen):
        sys.exit("ton.json braucht \"beats\": sieben Zeilennummern ab 1, je die erste Zeile eines Beats, "
                 "die siebte ist der Haken.")
    woerter = sum(len(z.split()) for z in zeilen)
    if not 180 <= woerter <= 280:
        sys.exit(f"Skript hat {woerter} Woerter, erlaubt sind 180 bis 280.")
    beat_von = [sum(i + 1 >= s for s in starts) for i in range(len(zeilen))]

    stimme, saetze = S.spur(zeilen, beat_von, cfg, attrappe if arg.probe else S.vorab(zeilen, cfg))
    dauer = len(stimme) / RATE
    # Ein Beat beginnt mit seiner ersten Silbe, der erste bei 0, der letzte endet mit der Spur.
    erste = [next(s["start"] for s in saetze if s["beat"] == b) for b in range(1, 8)]
    erste[0] = 0.0
    beats = [{"beat": i + 1, "start": a, "ende": round(b, 3)}
             for i, (a, b) in enumerate(zip(erste, erste[1:] + [dauer]))]

    stimme = filtern(stimme, "highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
                             "equalizer=f=3200:t=q:w=1:g=1.5")
    with tempfile.TemporaryDirectory() as tmp:
        musik = M.komponieren(beats, dauer, cfg.get("musik", {}), tmp)
    # Platz fuer die Stimme: Bass begrenzen, Sprachbereich leicht ausduennen
    musik = filtern(musik, "highpass=f=60,bass=g=-4:f=150,equalizer=f=2200:t=q:w=0.9:g=-4")
    stereo = np.repeat(stimme[:, None], 2, axis=1)
    stereo *= db(-16 - lautheit(stereo)[0])
    maske = redemaske(saetze, len(stimme))
    musik *= db(-16 - ABSTAND - lautheit(musik[maske])[0])
    musik = ducken(musik, saetze)

    g = db(ZIEL - lautheit(stereo + musik)[0])
    mix = filtern((stereo + musik) * g, "alimiter=limit=0.74:attack=4:release=60:level=false:latency=true")
    stereo, musik = stereo * g, musik * g

    ziel = arg.probe or os.path.join(ordner, "ton")
    os.makedirs(ziel, exist_ok=True)
    for name, x in (("mix", mix), ("stimme", np.clip(stereo, -1, 1)), ("musik", musik)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "pipe:0",
                        "-b:a", "256k", os.path.join(ziel, name + ".mp3")],
                       input=x.astype(np.float32).tobytes(), check=True)
    zeiten = {"folge": arg.folge, "dauer": round(dauer, 3), "stimme": "ATTRAPPE" if arg.probe else cfg["stimme"],
              "beats": beats, "saetze": saetze,
              "woerter": [{**w, "zeile": s["zeile"]} for s in saetze for w in s["woerter"]]}
    json.dump(zeiten, open(os.path.join(ziel, "zeiten.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
    open(os.path.join(ziel, "untertitel.srt"), "w", encoding="utf8").write(srt(saetze))

    # Qualitaetstor, gemessen an der fertigen Datei
    lufs, spitze = _messen(["-i", os.path.join(ziel, "mix.mp3")])
    abstand = lautheit(stereo[maske])[0] - lautheit(musik[maske])[0]
    alle = zeiten["woerter"]
    pruefung = {
        f"Dauer {dauer:.1f} s, ueber 60": dauer > 60,
        f"{len(alle)} Zeitmarken fuer {woerter} Woerter": len(alle) == woerter,
        "Zeitmarken laufen vorwaerts": all(a["start"] <= b["start"] and a["ende"] >= a["start"]
                                           for a, b in zip(alle, alle[1:] + alle[-1:])),
        f"Lautheit {lufs:.1f} LUFS": abs(lufs - ZIEL) < 1,
        f"Spitze {spitze:.1f} dBTP, hoechstens -1": spitze <= -1,
        f"Musik {abstand:.1f} LU unter der Stimme, mindestens 12": abstand >= 12,
    }
    for text, gut in pruefung.items():
        print("ok    " if gut else "FEHLER", text)
    sys.exit(0 if all(pruefung.values()) else 1)


if __name__ == "__main__":
    main()
