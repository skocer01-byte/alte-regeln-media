"""Komische Soundeffekte, alle hier errechnet, keine fremden Aufnahmen.

In ton.json:
    "effekte": [{"zeile": 9, "klang": "boom"},                  nach der Zeile
                {"zeile": 4, "wort": "bulb", "klang": "pop"}]  auf dem Wort
Dazu freiwillig "versatz" in Sekunden und "laut" in dB.
"""
import numpy as np

RATE = 48000


def _t(d):
    return np.arange(int(d * RATE)) / RATE


def _ton(f):
    return 2 * np.pi * np.cumsum(f) / RATE


def _rausch(n, von, bis, saat=1):
    r = np.fft.rfft(np.random.default_rng(saat).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    r[(f < von) | (f > bis)] = 0
    x = np.fft.irfft(r, n)
    return x / np.abs(x).max()


def boing():
    t = _t(.75)
    p = _ton(190 + 110 * t + 130 * np.exp(-4 * t) * np.sin(2 * np.pi * 15 * t))
    return (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p)) * np.exp(-4.5 * t)


def pop():
    t = _t(.13)
    return np.sin(_ton(380 + 1500 * (t / .13) ** 2)) * np.exp(-14 * t)


def pfiff_hoch():
    t = _t(.6)
    return np.sin(_ton(500 + 1500 * (t / .6) ** 1.4 + 22 * np.sin(2 * np.pi * 9 * t))) * np.minimum(1, (.6 - t) * 18)


def pfiff_runter():
    t = _t(.85)
    return np.sin(_ton(1900 - 1500 * (t / .85) ** .8 + 25 * np.sin(2 * np.pi * 8 * t))) * np.minimum(1, (.85 - t) * 12)


def boom():
    t = _t(1.5)
    x = np.tanh(3.2 * np.sin(_ton(52 + 95 * np.exp(-16 * t))) * np.exp(-2.6 * t))
    x[:len(k := _rausch(int(.03 * RATE), 200, 5000))] += .5 * k * np.linspace(1, 0, len(k))
    for v, g in ((.09, .35), (.19, .2)):
        n = int(v * RATE)
        x[n:] += g * x[:-n]
    return x


def kratzer():
    t = _t(.5)
    hub = np.abs(np.sin(2 * np.pi * 4 * t ** .8))
    x = _rausch(len(t), 700, 6000) * hub + .5 * np.sin(_ton(300 + 1700 * hub)) * hub
    return x * np.minimum(1, (.5 - t) * 20)


def airhorn():
    t = _t(.42)
    x = sum(np.sin(k * _ton(np.full(len(t), f))) / k for f in (311, 392) for k in (1, 3, 5, 7))
    return x * np.minimum(1, t * 90) * np.minimum(1, (.42 - t) * 40)


def trauer():
    """Posaune, die sich viermal schaemt."""
    teile = []
    for i, f in enumerate((233.1, 220.0, 207.7, 196.0)):
        d = .3 if i < 3 else 1.0
        t = _t(d)
        p = _ton(f * (1 - .02 * t / d) + (7 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0))
        auf = .5 + .5 * np.sin(np.pi * np.minimum(1, t / d))
        teile.append(sum(np.sin(k * p) * auf ** k / k ** .8 for k in range(1, 9))
                     * np.minimum(1, t * 40) * np.minimum(1, (d - t) * 14))
    return np.concatenate(teile)


def tusch():
    """Ba dum tss."""
    x = np.zeros(int(1.4 * RATE))
    for a, f in ((0, 190), (.15, 130)):
        t = _t(.25)
        s = int(a * RATE)
        x[s:s + len(t)] += np.sin(_ton(f * (1 + .5 * np.exp(-30 * t)))) * np.exp(-14 * t)
    t = _t(.95)
    s = int(.42 * RATE)
    x[s:s + len(t)] += .8 * _rausch(len(t), 4500, 14000) * np.exp(-5 * t)
    return x


def ding():
    t = _t(1.1)
    return sum(g * np.sin(2 * np.pi * 1318 * k * t) * np.exp(-d * t)
               for k, g, d in ((1, 1, 4), (2.76, .5, 7), (5.4, .25, 12)))


def quietsch():
    t = _t(.2)
    p = _ton(850 + 750 * np.sin(np.pi * t / .2))
    return (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p)) * np.sin(np.pi * t / .2) ** .5


def whoosh():
    t = _t(.45)
    return _rausch(len(t), 500, 7000) * np.sin(np.pi * t / .45) ** 3


def klick():
    x = np.zeros(int(.09 * RATE))
    for a, g in ((0, 1), (.045, .6)):
        k = _rausch(int(.012 * RATE), 1500, 9000, 3) * np.linspace(1, 0, int(.012 * RATE)) ** 2
        s = int(a * RATE)
        x[s:s + len(k)] += g * k
    return x


def bonk():
    t = _t(.35)
    return (np.sin(_ton(420 + 260 * np.exp(-60 * t))) + .6 * np.sin(2 * np.pi * 1130 * t) * np.exp(-25 * t)) * np.exp(-13 * t)


def grille():
    """Peinliche Stille."""
    t = _t(1.6)
    zirp = (np.sin(2 * np.pi * 14 * t) > 0) * ((t % .55) < .3)
    zirp = np.convolve(zirp, np.ones(200) / 200, "same")
    return np.sin(2 * np.pi * 4300 * t) * zirp


KLAENGE = {f.__name__: f for f in (boing, pop, pfiff_hoch, pfiff_runter, boom, kratzer, airhorn,
                                   trauer, tusch, ding, quietsch, whoosh,
                                   klick, bonk, grille)}


def spur(liste, saetze, n):
    """Alle Effekte auf einer Monospur, jeder mit Spitze 1. Gibt auch die Zeitmarken zurueck."""
    x, marken = np.zeros(n), []
    for e in liste:
        satz = saetze[e["zeile"] - 1]
        if "wort" in e:
            nackt = [w["text"].strip(".,!?;:\"'").lower() for w in satz["woerter"]]
            if e["wort"].lower() not in nackt:
                raise SystemExit(f"Effekt: \"{e['wort']}\" steht nicht in Zeile {e['zeile']}: {satz['text']}")
            start = satz["woerter"][nackt.index(e["wort"].lower())]["start"]
        else:
            start = satz["ende"] + .03
        if e["klang"] not in KLAENGE:
            raise SystemExit(f"Effekt \"{e['klang']}\" gibt es nicht. Vorhanden: {', '.join(KLAENGE)}")
        start = max(0, start + e.get("versatz", 0))
        k = KLAENGE[e["klang"]]()
        k = k / np.abs(k).max() * 10 ** (e.get("laut", 0) / 20)
        a = int(start * RATE)
        k = k[:max(0, n - a)]
        x[a:a + len(k)] += k
        marken.append({"klang": e["klang"], "zeile": e["zeile"] - 1, "start": round(start, 3)})
    return x, marken


if __name__ == "__main__":
    # Alle Klaenge als einzelne Dateien: python3 kasaba3d/ton/effekte.py
    import os, subprocess
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "klaenge")
    os.makedirs(ziel, exist_ok=True)
    for name, f in KLAENGE.items():
        x = f()
        laut = np.abs(x) > .1 * np.abs(x).max()
        x = x / np.sqrt(np.mean(x[laut] ** 2)) * .16        # aehnlich laut
        x *= min(1, .84 / np.abs(x).max())                  # Spitze hoechstens -1,5 dB
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0",
                        "-c:a", "pcm_s16le", os.path.join(ziel, name + ".wav")],
                       input=x.astype(np.float32).tobytes(), check=True)
        print(name, f"{len(x) / RATE:.2f} s")
