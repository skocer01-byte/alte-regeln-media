"""Erzaehlstimme ueber edge-tts, Zeile fuer Zeile, mit Zeitmarke je Wort.

Jede Zeile wird einzeln gesprochen. Nur so lassen sich die Pausen zwischen
den Saetzen und Beats selbst bestimmen. Die Wortzeiten kommen direkt von
edge-tts (WordBoundary) und werden auf die Woerter im Skript umgelegt, damit
die Untertitel die Satzzeichen behalten.
"""
import asyncio, difflib, os, re, subprocess
import numpy as np

RATE = 48000


def dekodieren(daten):
    roh = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1",
         "-ar", str(RATE), "pipe:1"], input=daten, stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(roh, dtype=np.float32).astype(np.float64)


async def _sprechen(text, cfg):
    import edge_tts
    from edge_tts import communicate
    # Hinter einem Proxy mit eigenem Zertifikat: das Zertifikat dazuladen,
    # die Pruefung bleibt an.
    ca = os.environ.get("SSL_CERT_FILE")
    if ca and hasattr(communicate, "_SSL_CTX"):
        communicate._SSL_CTX.load_verify_locations(ca)
    c = edge_tts.Communicate(text, cfg["stimme"], rate=cfg["tempo"], pitch=cfg["tonhoehe"],
                             boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
    audio, marken = b"", []
    async for teil in c.stream():
        if teil["type"] == "audio":
            audio += teil["data"]
        elif teil["type"] == "WordBoundary":
            start = teil["offset"] / 1e7
            marken.append((teil["text"], start, start + teil["duration"] / 1e7))
    if not marken:
        raise RuntimeError("edge-tts hat keine Wortzeiten geliefert: " + text)
    return dekodieren(audio), marken


def vorab(zeilen, cfg):
    """Alle Zeilen holen, vier zugleich. Gibt einen Sprecher fuer spur() zurueck."""
    async def alle():
        tor = asyncio.Semaphore(4)

        async def eine(z):
            async with tor:
                return await _sprechen(z, cfg)
        return await asyncio.gather(*(eine(z) for z in zeilen))
    fertig = dict(zip(zeilen, asyncio.run(alle())))
    return lambda text, _cfg: fertig[text]


def _glatt(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def zuordnen(text, marken):
    """Marken von edge-tts auf die Woerter im Skript legen, Zeichen fuer Zeichen."""
    zeit = []
    for wort, a, b in marken:
        g = _glatt(wort)
        for i in range(len(g)):
            zeit.append((g[i], a + (b - a) * i / len(g), a + (b - a) * (i + 1) / len(g)))
    zeichen, besitzer, woerter = "", [], text.split()
    for n, w in enumerate(woerter):
        g = _glatt(w)
        zeichen += g
        besitzer += [n] * len(g)
    treffer = {}
    sm = difflib.SequenceMatcher(None, zeichen, "".join(z[0] for z in zeit), autojunk=False)
    for a, b, laenge in sm.get_matching_blocks():
        for k in range(laenge):
            treffer.setdefault(besitzer[a + k], []).append(zeit[b + k])
    fehlt = [w for n, w in enumerate(woerter) if n not in treffer and _glatt(w)]
    if fehlt:
        raise RuntimeError(f"Keine Zeitmarke fuer {fehlt} in: {text}")
    return [{"text": w, "start": treffer[n][0][1], "ende": treffer[n][-1][2]}
            for n, w in enumerate(woerter) if n in treffer]


def beschneiden(ton, woerter):
    """Stille am Rand weg, Wortzeiten mitziehen."""
    laut = np.flatnonzero(np.abs(ton) > 0.004)
    a = max(0, laut[0] - int(0.03 * RATE))
    b = min(len(ton), laut[-1] + int(0.08 * RATE))
    ton = ton[a:b].copy()
    n = min(len(ton) // 2, int(0.01 * RATE))
    ton[:n] *= np.linspace(0, 1, n)
    ton[-n:] *= np.linspace(1, 0, n)
    # Die Marken von edge-tts liegen rund 0,1 s vor dem hoerbaren Ton. Darum wird
    # das erste Wort auf den gemessenen Einsatz gelegt, der Rest zieht mit.
    v, ende = woerter[0]["start"] - (laut[0] - a) / RATE, len(ton) / RATE
    for w in woerter:
        w["start"] = min(max(0.0, w["start"] - v), ende)
        w["ende"] = min(max(0.0, w["ende"] - v), ende)
    return ton, woerter


def spur(zeilen, beat_von, cfg, sprecher):
    """Alle Zeilen sprechen und mit Pausen aneinanderlegen."""
    teile = [np.zeros(int(0.15 * RATE))]
    t, saetze = len(teile[0]), []
    extra = {int(k): v for k, v in cfg.get("pausen_nach", {}).items()}
    for i, text in enumerate(zeilen):
        ton, marken = sprecher(text, cfg)
        ton, woerter = beschneiden(ton, zuordnen(text, marken))
        s = t / RATE
        for w in woerter:
            w["start"], w["ende"] = round(w["start"] + s, 3), round(w["ende"] + s, 3)
        saetze.append({"nr": i + 1, "zeile": i, "beat": beat_von[i], "text": text,
                       "start": round(s, 3), "ende": round(s + len(ton) / RATE, 3),
                       "woerter": woerter})
        letzte = i == len(zeilen) - 1
        wechsel = not letzte and beat_von[i + 1] != beat_von[i]
        pause = cfg.get("ausklang", 1.8) if letzte else extra.get(
            i + 1, cfg.get("pause_beat", 0.7) if wechsel else cfg.get("pause_zeile", 0.32))
        stille = np.zeros(int(pause * RATE))
        teile += [ton, stille]
        t += len(ton) + len(stille)
    return np.concatenate(teile), saetze
