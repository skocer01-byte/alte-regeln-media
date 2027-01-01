"""Alle Stimmen einer Folge, mit Zeitmarke je Wort.

Wer wie klingt, steht fuer alle Folgen in stimmen.json. Zwei Wege:
"dienst": "aufnahme" nimmt eine fertige Datei aus dem Ordner aufnahme/ der
Folge (ElevenLabs, lokale KI, Mikrofon), alles andere spricht edge-tts.


Ein Beat wird am Stueck gesprochen, damit die Satzmelodie stimmt, und danach
in seine Zeilen zerlegt. So bleiben die Pausen dazwischen selbst bestimmbar. Die Wortzeiten kommen direkt von
edge-tts (WordBoundary) und werden auf die Woerter im Skript umgelegt, damit
die Untertitel die Satzzeichen behalten.
"""
import asyncio, difflib, hashlib, json, os, re, subprocess, tempfile
import numpy as np

RATE = 48000


def dekodieren(daten):
    roh = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1",
         "-ar", str(RATE), "pipe:1"], input=daten, stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(roh, dtype=np.float32).astype(np.float64)


SPEICHER = os.path.join(tempfile.gettempdir(), "kasaba3d_stimmen")


async def _sprechen(text, cfg):
    """Wie _holen, aber schon Gesprochenes kommt von der Platte. Der Dienst
    bremst bei vielen Anfragen, so faengt ein neuer Versuch nicht von vorn an."""
    kennung = json.dumps([text, cfg["stimme"], cfg["tempo"], cfg["tonhoehe"]])
    pfad = os.path.join(SPEICHER, hashlib.sha256(kennung.encode()).hexdigest()[:24])
    if not os.path.exists(pfad + ".json"):
        audio, marken = await _holen(text, cfg)
        os.makedirs(SPEICHER, exist_ok=True)
        with open(pfad + ".mp3", "wb") as f:
            f.write(audio)
        with open(pfad + ".neu", "w") as f:
            json.dump(marken, f)
        os.replace(pfad + ".neu", pfad + ".json")
    with open(pfad + ".mp3", "rb") as a, open(pfad + ".json") as m:
        return dekodieren(a.read()), [tuple(x) for x in json.load(m)]


async def _holen(text, cfg):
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
    return audio, marken


def _gruppen(zeilen, beat_von, sprecher, gefuehl):
    """Aufeinanderfolgende Zeilen eines Beats und einer Figur gehoeren in einen
    Atemzug, dann stimmt die Satzmelodie."""
    gruppen = []
    for i in range(len(zeilen)):
        if gruppen and i and sprecher[i] == sprecher[i - 1] and beat_von[i] == beat_von[i - 1] \
                and gefuehl[i] == gefuehl[i - 1]:
            gruppen[-1].append(i)
        else:
            gruppen.append([i])
    return gruppen


def _leiseste(ton, a, b):
    """Leiseste Stelle zwischen a und b Sekunden, dort wird geschnitten."""
    n = int(.02 * RATE)
    x = ton[max(0, int(a * RATE)):int(b * RATE)]
    if len(x) < 2 * n:
        return (a + b) / 2
    laut = np.add.reduceat(x ** 2, np.arange(0, len(x) - n, n))
    return max(0, a) + (int(laut.argmin()) + .5) * n / RATE


def _teilen(ton, marken, texte):
    """Gesprochene Gruppe in ihre Zeilen zerlegen: [(ton, woerter)]."""
    woerter = zuordnen(" ".join(texte), marken)
    # erst am hoerbaren Einsatz eichen, dann mitten in der Satzpause schneiden
    schub = _hoerbar(ton)[0] / RATE - woerter[0]["start"]
    for w in woerter:
        w["start"], w["ende"] = w["start"] + schub, w["ende"] + schub
    aus, k, von = [], 0, 0.0
    for n, text in enumerate(texte):
        teil = woerter[k:k + len(text.split())]
        k += len(teil)
        bis = _leiseste(ton, teil[-1]["ende"] - .08, woerter[k]["start"] + .06) if n + 1 < len(texte) else len(ton) / RATE
        for w in teil:
            w["start"], w["ende"] = w["start"] - von, w["ende"] - von
        aus.append(beschneiden(ton[int(von * RATE):int(bis * RATE)], teil))
        von = bis
    return aus


def _klang(ton, figur):
    """Filter der Figur, danach alle Figuren gleich laut."""
    if figur.get("filter"):
        roh = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0",
                              "-af", figur["filter"], "-f", "f32le", "-ar", str(RATE), "-ac", "1", "pipe:1"],
                             input=ton.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout
        y = np.frombuffer(roh, np.float32).astype(np.float64)[:len(ton)]
        ton = np.pad(y, (0, len(ton) - len(y)))
    laut = np.abs(ton) > 0.05 * np.abs(ton).max()
    return ton * 10 ** ((-20 + figur.get("laut", 0)) / 20) / np.sqrt(np.mean(ton[laut] ** 2))


def vorab(zeilen, beat_von, sprecher, stimmen, ordner, ersatz=False, gefuehl=None):
    """Alles sprechen lassen. Eine Liste (ton, woerter) je Zeile."""
    fertig = [None] * len(zeilen)
    offen = []
    # Gefuehl je Zeile: eine Stufe aus stimmen.json, ohne Angabe "normal"
    gefuehl = gefuehl or [None] * len(zeilen)
    art = []
    for i, name in enumerate(sprecher):
        stufen = stimmen.get(name, {}).get("gefuehl", {})
        if gefuehl[i] and gefuehl[i] not in stufen:
            raise SystemExit(f"Zeile {i + 1}: {name} kennt das Gefuehl \"{gefuehl[i]}\" nicht.")
        art.append(stufen.get(gefuehl[i] or "normal", {}))
    fremd = sorted(set(sprecher) - set(stimmen))
    if fremd:
        raise SystemExit(f"Keine Stimme fuer {', '.join(fremd)}, bitte in ton/stimmen.json eintragen.")
    for name in sorted(set(sprecher)):
        if stimmen[name].get("dienst") != "aufnahme" or ersatz:
            continue
        import abgleich
        nummern = [i for i, s in enumerate(sprecher) if s == name]
        einzeln = os.path.join(ordner, "aufnahme", stimmen[name].get("datei", name))
        if os.path.isdir(einzeln):          # je Zeile eine Datei, 001 ist die erste Zeile im Skript
            for i in nummern:
                treffer = [p for e in ("wav", "mp3") if os.path.exists(p := os.path.join(einzeln, f"{i + 1:03}.{e}"))]
                if not treffer:
                    raise SystemExit(f"In {einzeln} fehlt die Aufnahme fuer Zeile {i + 1}: {zeilen[i]}")
                roh = dekodieren(open(treffer[0], "rb").read())
                fertig[i] = _teilen(roh, abgleich.marken(treffer[0], zeilen[i]), [zeilen[i]])[0]
            continue
        texte = [zeilen[i] for i in nummern]
        pfad = os.path.join(ordner, "aufnahme", stimmen[name].get("datei", name) + ".mp3")
        if not os.path.exists(pfad):
            raise SystemExit(f"Es fehlt {pfad}. Text dafuer: vertonen.py <folge> --text {name}. "
                             "Zum Testen geht --ersatz.")
        roh = dekodieren(open(pfad, "rb").read())
        for i, t in zip(nummern, _teilen(roh, abgleich.marken(pfad, " ".join(texte)), texte)):
            fertig[i] = t
    for g in _gruppen(zeilen, beat_von, sprecher, art):
        if fertig[g[0]] is None:
            offen.append(g)

    async def alle():
        tor = asyncio.Semaphore(2)

        async def eine(g):
            figur = {**stimmen[sprecher[g[0]]], **art[g[0]]}
            text = " ".join(zeilen[i] for i in g)
            if figur.get("ruf"):              # Ausrufe klingen lebhafter, die Woerter bleiben gleich
                text = re.sub(r"(?<!\.)\.(?=\s|$)", "!", text)
            async with tor:
                for versuch in range(8):        # der Dienst legt gelegentlich einfach auf
                    try:
                        return await asyncio.wait_for(_sprechen(
                            text,
                            {"tempo": "+0%", "tonhoehe": "+0Hz", **figur.get("ersatz", figur)}), 12)
                    except Exception:
                        if versuch == 7:
                            raise
                        await asyncio.sleep(3)
        return await asyncio.gather(*(eine(g) for g in offen))
    for g, (ton, marken) in zip(offen, asyncio.run(alle())):
        for i, t in zip(g, _teilen(ton, marken, [zeilen[i] for i in g])):
            fertig[i] = t
    return [(_klang(ton, {**stimmen[s], **a}), w) for (ton, w), s, a in zip(fertig, sprecher, art)]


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


def _hoerbar(ton):
    return np.flatnonzero(np.abs(ton) > max(0.004, 0.012 * np.abs(ton).max()))


def beschneiden(ton, woerter):
    """Stille am Rand weg, Wortzeiten mitziehen."""
    laut = _hoerbar(ton)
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


def spur(zeilen, beat_von, sprecher, cfg, gesprochen):
    """Alle Zeilen mit Pausen aneinanderlegen."""
    teile = [np.zeros(int(0.15 * RATE))]
    t, saetze = len(teile[0]), []
    extra = {int(k): v for k, v in cfg.get("pausen_nach", {}).items()}
    for i, text in enumerate(zeilen):
        ton, woerter = gesprochen[i]
        s = t / RATE
        for w in woerter:
            w["start"], w["ende"] = round(w["start"] + s, 3), round(w["ende"] + s, 3)
        saetze.append({"nr": i + 1, "zeile": i, "beat": beat_von[i], "sprecher": sprecher[i], "text": text,
                       "start": round(s, 3), "ende": round(s + len(ton) / RATE, 3),
                       "woerter": woerter})
        letzte = i == len(zeilen) - 1
        wechsel = not letzte and beat_von[i + 1] != beat_von[i]
        pause = cfg.get("ausklang", 1.8) if letzte else extra.get(
            i + 1, cfg.get("pause_beat", 0.35) if wechsel else cfg.get("pause_zeile", 0.16))
        stille = np.zeros(int(pause * RATE))
        teile += [ton, stille]
        t += len(ton) + len(stille)
    return np.concatenate(teile), saetze
