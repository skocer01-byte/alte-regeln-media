"""Tonspur einer Folge bauen.

    python3 kasaba3d/ton/vertonen.py e01

Liest folgen/<folge>/script.txt und ton.json, schreibt nach folgen/<folge>/ton/:
mix.mp3, stimme.mp3, musik.mp3, effekte.mp3, zeiten.json, untertitel.srt.

    --text <figur>     Nur den Text zeigen, den diese Figur in der Folge spricht. Daraus
                       entsteht folgen/<folge>/aufnahme/<figur>.mp3, ein Stueck, alle Zeilen.
    --ersatz           Aufnahmen durch die kostenlose Ersatzstimme ersetzen.
    --hoerprobe <datei.mp3>
                       Kurzes Stueck aus ton/hoerprobe/.
    --ziel <ordner>    Ergebnis woanders ablegen, zum Anhoeren vor der Freigabe.
    --probe <ordner>   Attrappenstimme (espeak-ng, geschaetzte Zeiten), nur um den
                       Ablauf ohne Netz zu testen. Schreibt nie in den Folgenordner.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import stimme as S, musik as M, metal as H, effekte as E

RATE = S.RATE
ABSTAND = 15.0      # so viele LU liegt die Musik unter der Stimme
ABSTAND_METAL = 12.5
ZIEL = -14.0        # Lautheit des fertigen Mixes in LUFS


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


def schreiben(pfad, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "pipe:0",
                    "-b:a", "256k", pfad], input=x.astype(np.float32).tobytes(), check=True)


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


def falten(x, kern):
    """Wie np.convolve(..., "same"), nur ueber FFT und damit schnell."""
    n = len(x) + len(kern) - 1
    g = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, g) * np.fft.rfft(kern, g), g)
    a = (len(kern) - 1) // 2
    return y[a:a + len(x)]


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
    glatt = falten(np.pad(kurve, k // 2, mode="edge"), np.hanning(k) / np.hanning(k).sum())
    return musik * db(glatt[k // 2:k // 2 + n])[:, None]


def stoppen(musik, saetze, zeilen):
    """Musik reisst fuer diese Zeilen ab, bis die naechste Zeile beginnt. Fuer trockene Pointen."""
    huelle = np.ones(len(musik))
    for nr in zeilen:
        a = int(saetze[nr - 1]["start"] * RATE)
        b = int(saetze[nr]["start"] * RATE) if nr < len(saetze) else len(musik)
        huelle[a:b] = 0
    k = int(0.03 * RATE)
    return musik * falten(huelle, np.ones(k) / k)[:, None]


def luecken(x, stimme, hub=5.0):
    """Hebt den Metal zwischen den Woertern an, unter den Woertern bleibt er unten."""
    k = int(0.05 * RATE)
    h = np.sqrt(np.maximum(0, falten(stimme ** 2, np.ones(k) / k)))
    laut = np.clip(h / (0.25 * np.percentile(h, 90)), 0, 1)
    k = int(0.09 * RATE)
    return x * db(hub * (1 - falten(laut, np.hanning(k) / np.hanning(k).sum())))[:, None]


def stille(saetze, n, zeilen):
    """Nach diesen Zeilen ist die Pause ganz ohne Ton, zum Beispiel fuer Musik aus der App."""
    huelle, luecken = np.ones(n), []
    k = int(0.01 * RATE)
    for nr in zeilen:
        a, b = int(saetze[nr - 1]["ende"] * RATE), int(saetze[nr]["start"] * RATE)
        huelle[a:b] = 0
        huelle[a - k:a] = np.linspace(1, 0, k)
        huelle[b:b + k] = np.linspace(0, 1, k)
        luecken.append({"nach_zeile": nr, "start": round(a / RATE, 3), "ende": round(b / RATE, 3)})
    return huelle[:, None], luecken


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
    return S.beschneiden(ton, [{"text": x, "start": g[i], "ende": g[i + 1]} for i, x in enumerate(w)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folge", nargs="?")
    ap.add_argument("--hoerprobe", metavar="DATEI")
    ap.add_argument("--text", metavar="FIGUR")
    ap.add_argument("--ersatz", action="store_true")
    ap.add_argument("--probe", metavar="ORDNER")
    ap.add_argument("--ziel", metavar="ORDNER")
    arg = ap.parse_args()
    if bool(arg.folge) == bool(arg.hoerprobe):
        ap.error("entweder eine Folge oder --hoerprobe angeben")
    ordner = os.path.join(HIER, "hoerprobe") if arg.hoerprobe else os.path.join(HIER, "..", "folgen", arg.folge)
    zeilen = [z.strip() for z in open(os.path.join(ordner, "script.txt"), encoding="utf8") if z.strip()]
    cfg = {}
    if os.path.exists(p := os.path.join(ordner, "ton.json")):
        cfg.update(json.load(open(p, encoding="utf8")))
    stimmen = json.load(open(os.path.join(HIER, "stimmen.json"), encoding="utf8"))
    if cfg.get("erzaehler"):        # andere Erzaehlerstimme nur fuer diese Folge, der Name bleibt gleich
        stimmen["erzaehler"] = stimmen[cfg["erzaehler"]]
    sprecher = [cfg.get("sprecher", {}).get(str(i + 1), "erzaehler") for i in range(len(zeilen))]
    if arg.text:
        print("\n".join(z for z, wer in zip(zeilen, sprecher) if wer == arg.text))
        return
    starts = cfg.get("beats")
    woerter = sum(len(z.split()) for z in zeilen)
    if arg.hoerprobe:
        beat_von = cfg["beat_von"]
    else:
        if not starts or len(starts) != 7 or starts[0] != 1 or starts != sorted(set(starts)) or starts[-1] > len(zeilen):
            sys.exit("ton.json braucht \"beats\": sieben Zeilennummern ab 1, je die erste Zeile eines Beats, "
                     "die siebte ist der Haken.")
        if not 180 <= woerter <= 280:
            sys.exit(f"Skript hat {woerter} Woerter, erlaubt sind 180 bis 280.")
        beat_von = [sum(i + 1 >= s for s in starts) for i in range(len(zeilen))]

    gesprochen = ([attrappe(z, cfg) for z in zeilen] if arg.probe else
                  S.vorab(zeilen, beat_von, sprecher, stimmen, ordner, arg.ersatz,
                          [cfg.get("gefuehl", {}).get(str(i + 1)) for i in range(len(zeilen))]))
    for nr, af in cfg.get("filter", {}).items():     # Klang nur fuer diese Zeile, gleiche Lautheit
        ton, w = gesprochen[int(nr) - 1]
        neu = filtern(ton, af)
        gesprochen[int(nr) - 1] = neu * np.sqrt(np.mean(ton ** 2) / np.mean(neu ** 2)), w
    stimme, saetze = S.spur(zeilen, beat_von, sprecher, cfg, gesprochen)
    dauer = len(stimme) / RATE
    # Ein Beat beginnt mit seiner ersten Silbe, der erste bei 0, der letzte endet mit der Spur.
    erste = [next(s["start"] for s in saetze if s["beat"] == b) for b in sorted(set(beat_von))]
    erste[0] = 0.0
    beats = [{"beat": sorted(set(beat_von))[i], "start": a, "ende": round(b, 3)}
             for i, (a, b) in enumerate(zip(erste, erste[1:] + [dauer]))]

    stimme = filtern(stimme, "highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
                             "equalizer=f=3200:t=q:w=1:g=1.5")
    with tempfile.TemporaryDirectory() as tmp:
        musik = M.komponieren(beats, dauer, cfg.get("musik", {}), tmp)
    # Platz fuer die Stimme: Bass begrenzen, Sprachbereich leicht ausduennen
    musik = filtern(musik, "highpass=f=60,equalizer=f=2200:t=q:w=0.9:g=-4")
    stereo = np.repeat(stimme[:, None], 2, axis=1)
    stereo *= db(-16 - lautheit(stereo)[0])
    maske = redemaske(saetze, len(stimme))
    musik *= db(-16 - ABSTAND - lautheit(musik[maske])[0])
    musik = ducken(musik, saetze)
    hart = np.zeros(len(stimme), bool)
    for von, bis in cfg.get("metal", []):       # Zeilen, in denen Gus sich fetzt
        a = int(saetze[von - 1]["start"] * RATE)
        b = int(saetze[bis]["start"] * RATE) if bis < len(saetze) else len(stimme)
        with tempfile.TemporaryDirectory() as tmp:
            x = H.spielen((b - a) / RATE, cfg.get("musik", {}), tmp, filtern)[:b - a]
        # dort, wo Sprache verstanden wird, macht der Metal Platz
        x = luecken(filtern(x, "highpass=f=45,equalizer=f=2000:t=q:w=0.6:g=-7"), stereo[a:b, 0])
        x *= db(-16 - ABSTAND_METAL - lautheit(x[maske[a:b]])[0])
        n = int(0.008 * RATE)
        x[:n] *= np.linspace(0, 1, n)[:, None]
        x[-n:] *= np.linspace(1, 0, n)[:, None]
        musik[a:b] = x
        hart[a:b] = True
    musik = stoppen(musik, saetze, cfg.get("musik_stopp", []))
    effekte, klaenge = E.spur(cfg.get("effekte", []), saetze, len(stimme))
    # Effektspitzen knapp unter den lautesten Stellen der Stimme
    effekte = np.repeat(effekte[:, None], 2, axis=1) * np.percentile(np.abs(stereo[maske]), 99.5) * 0.6

    g = db(ZIEL - lautheit(stereo + musik + effekte)[0])
    mix = filtern((stereo + musik + effekte) * g, "alimiter=limit=0.74:attack=4:release=60:level=false:latency=true")
    huelle, ohne_ton = stille(saetze, len(mix), cfg.get("still_nach", []))
    mix = mix * huelle
    stereo, musik, effekte = stereo * g * huelle, musik * g * huelle, effekte * g * huelle

    if arg.hoerprobe:
        schreiben(arg.hoerprobe, mix)
        print(f"{arg.hoerprobe}: {dauer:.1f} s, "
              f"{woerter / dauer * 60:.0f} Woerter pro Minute, {_messen(['-i', arg.hoerprobe])}")
        return

    ziel = arg.probe or arg.ziel or os.path.join(ordner, "ton")
    os.makedirs(ziel, exist_ok=True)
    for name, x in (("mix", mix), ("stimme", np.clip(stereo, -1, 1)), ("musik", musik),
                    ("effekte", np.clip(effekte, -1, 1))):
        schreiben(os.path.join(ziel, name + ".mp3"), x)
    zeiten = {"folge": arg.folge, "dauer": round(dauer, 3), "stimme": "ATTRAPPE" if arg.probe else "ERSATZ" if arg.ersatz else "echt",
              "beats": beats, "effekte": klaenge, **({"ohne_ton": ohne_ton} if ohne_ton else {}), "saetze": saetze,
              "woerter": [{**w, "zeile": s["zeile"], "sprecher": s["sprecher"]} for s in saetze for w in s["woerter"]]}
    json.dump(zeiten, open(os.path.join(ziel, "zeiten.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
    open(os.path.join(ziel, "untertitel.srt"), "w", encoding="utf8").write(srt(saetze))

    # Qualitaetstor, gemessen an der fertigen Datei
    lufs, spitze = _messen(["-i", os.path.join(ziel, "mix.mp3")])
    abstand = lautheit(stereo[maske])[0] - lautheit(musik[maske])[0]
    metal = lautheit(stereo[maske & hart])[0] - lautheit(musik[maske & hart])[0] if hart.any() else 99
    alle = zeiten["woerter"]
    pruefung = {
        f"Dauer {dauer:.1f} s, erlaubt 60.5 bis 65, Ziel 62 bis 64": 60.5 <= dauer <= 65,
        f"{len(alle)} Zeitmarken fuer {woerter} Woerter": len(alle) == woerter,
        "Zeitmarken laufen vorwaerts": all(a["start"] <= b["start"] and a["ende"] >= a["start"]
                                           for a, b in zip(alle, alle[1:] + alle[-1:])),
        f"Lautheit {lufs:.1f} LUFS": abs(lufs - ZIEL) < 1,
        f"Spitze {spitze:.1f} dBTP, hoechstens -1": spitze <= -1,
        f"Musik {abstand:.1f} LU unter der Stimme, mindestens 12": abstand >= 12,
        f"Metal {metal:.1f} LU unter der Stimme, mindestens 11.5" if hart.any() else "kein Metal": metal >= 11.5,
    }
    for text, gut in pruefung.items():
        print("ok    " if gut else "FEHLER", text)
    sys.exit(0 if all(pruefung.values()) else 1)


if __name__ == "__main__":
    main()
