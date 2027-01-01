"""Folge rein, Video raus.

    python folge_bauen.py e01            Vorschau mit Workbench
    python folge_bauen.py e01 --final    Endrender mit EEVEE, 1080x1920
    python folge_bauen.py e01 --blatt    ein Bild je Einstellung, zum Pruefen

Gelesen wird folgen/<folge>/: schnitt.json, sets.py, ton/zeiten.json und
ton/mix.mp3. Das Video landet in ausgabe/. Abbrechen ist erlaubt, beim
naechsten Start geht es beim letzten fertigen Bild weiter.
"""
import argparse, ast, glob, hashlib, json, os, re, subprocess, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HIER, "kit")
sys.path.insert(0, KIT)

PROFILE = {
    #            breite, hoehe, bilder/s, crf
    "vorschau": (540, 960, 15, 21),
    "blatt":    (360, 640, 30, 21),
    "final":    (1080, 1920, 30, 17),
}


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"


# ------------------------------------------------------------------- Plan
def _norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def suche(woerter, text, ab=0):
    """Index des ersten Worts der Textstelle. Der Schnitt haengt am Text und
    nicht an Sekunden, damit eine neue Stimme nichts kaputt macht."""
    ziel = [_norm(w) for w in text.split()]
    alle = [_norm(w["text"]) for w in woerter]
    for i in range(ab, len(alle) - len(ziel) + 1):
        if alle[i:i + len(ziel)] == ziel:
            return i
    raise SystemExit("schnitt.json: Textstelle %r steht nicht (oder nicht in dieser "
                     "Reihenfolge) im Ton" % text)


def schaetzen(ordner):
    """Zeitmarken aus der Silbenzahl, solange es noch keine Stimme gibt."""
    woerter, t = [], 0.1
    with open(os.path.join(ordner, "script.txt"), encoding="utf-8") as f:
        zeilen = [z for z in f.read().splitlines() if z.strip()]
    for n, z in enumerate(zeilen):
        for w in z.split():
            d = 0.10 + 0.17 * max(1, len(re.findall(r"[aeiouy]+", w.lower())))
            woerter.append(dict(text=w, start=round(t, 3), ende=round(t + d, 3), zeile=n))
            t += d + (0.28 if w[-1] in ".!?" else 0.12 if w[-1] == "," else 0.0)
    return dict(woerter=woerter, dauer=round(t + 0.6, 3))


def plan(folge):
    ordner = os.path.join(HIER, "folgen", folge)
    with open(os.path.join(ordner, "schnitt.json"), encoding="utf-8") as f:
        schnitt = json.load(f)
    if os.environ.get("SCHAETZEN"):
        ton = schaetzen(ordner)
    else:
        with open(os.path.join(ordner, "ton", "zeiten.json"), encoding="utf-8") as f:
            ton = json.load(f)
    woerter, dauer = ton["woerter"], ton["dauer"]
    schnitt["ersatzstimme"] = ton.get("stimme") == "ERSATZ"
    p = os.path.join(ordner, "ton.json")
    sprecher = {}
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            sprecher = json.load(f).get("sprecher", {})     # Zeilen ab 1
    for w in woerter:
        wer = w.get("sprecher") or sprecher.get(str(w["zeile"] + 1), "")
        w["wer"] = "" if wer == "erzaehler" else wer
    liste, i = [], 0
    for n, e in enumerate(schnitt["einstellungen"]):
        i = suche(woerter, e["ab"], i)
        # Bild kommt einen Hauch vor dem Wort, das liest sich als gleichzeitig
        start = 0.0 if n == 0 else max(0.0, woerter[i]["start"] - 0.07)
        if e.get("nach"):                        # erst nach dem Wort, fuer Stellen ohne Stimme
            start = woerter[i]["ende"] + 0.08
        liste.append(dict(e, nr=n + 1, start=start, wort=i))
    for n, e in enumerate(liste):
        e["ende"] = liste[n + 1]["start"] if n + 1 < len(liste) else dauer
        if e.get("marke"):
            e["marke_bei"] = woerter[suche(woerter, e["marke"]["wort"], e["wort"])]["start"] + e["marke"].get("versatz", 0)
        e["takt"] = takt(e, woerter, schnitt.get("takt", 1.3))
        e["stoss_bei"] = [woerter[suche(woerter, t, e["wort"])]["start"]
                          for t in e.get("stoss", [])]
    klaenge = [dict(k, bei=woerter[suche(woerter, k["wort"])]["start"] + k.get("versatz", 0))
               for k in schnitt.get("klaenge", [])]
    schnitt["klaenge"] = klaenge
    if schnitt.get("schild"):
        schnitt["schild"]["bei"] = woerter[suche(woerter, schnitt["schild"]["ab"])]["start"] + 0.1
        klaenge.append(dict(klang="boing", bei=schnitt["schild"]["bei"]))
    einbl = []
    for b in schnitt.get("einblendungen", []):
        k = suche(woerter, b["ab"])
        ab = 0.0 if b.get("sofort") else woerter[k]["start"]
        bis = dauer if b.get("bis") == "ende" else (
            woerter[suche(woerter, b["bis"], k)]["start"] - 0.05 if "bis" in b
            else ab + b.get("dauer", 3))
        einbl.append(dict({k_: v for k_, v in b.items() if k_ in ("farben", "schritt", "hoehe", "groesse")}, text=b["text"], stil=b.get("stil", "regel"), ab=ab, bis=bis))
    return ordner, schnitt, liste, woerter, dauer, einbl


# Bildwechsel innerhalb einer Einstellung, wenn nichts angegeben ist: Faktor
# auf die Bildhoehe, Grad um das Ziel herum, Fahrt.
WECHSEL = ((1.0, 0, None), (0.66, 16, "rein"), (0.86, -18, "rechts"), (0.56, 0, "raus"))


def takt(e, woerter, ziel):
    """Zerlegt eine Einstellung in Schnitte von rund ziel Sekunden, immer auf
    einem Wortanfang. Die Vorlage schneidet im Schnitt alle 1,2 Sekunden.

    "kameras": [...] gibt die Bilder selbst vor, sonst entstehen sie aus
    "kamera" durch WECHSEL. "takt": 0 in der Einstellung schaltet das ab."""
    kameras = e.get("kameras")
    laenge = e["ende"] - e["start"]
    ziel = e.get("takt", ziel)
    n = len(kameras) if kameras else (max(1, round(laenge / ziel)) if ziel else 1)
    anfaenge = [w["start"] - 0.07 for w in woerter
                if e["start"] + 0.5 < w["start"] < e["ende"] - 0.6]
    grenzen = [e["start"]]
    for i in range(1, n):
        soll = e["start"] + laenge * i / n
        frei = [a for a in anfaenge if a > grenzen[-1] + 0.5]
        if frei:
            grenzen.append(min(frei, key=lambda a: abs(a - soll)))
        elif e.get("nach"):                      # Stelle ohne Stimme, freier Schnitt
            grenzen.append(soll)
    grund = e.get("kamera", {})
    teile = []
    for i, g in enumerate(grenzen):
        if kameras:
            k = kameras[i]
        else:
            f, w, fahrt = WECHSEL[i % len(WECHSEL)]
            k = dict(grund, naeher=grund.get("naeher", 1.0) * f)
            if grund.get("ziel") is not None:
                k["winkel"] = grund.get("winkel", 0) + w
            if fahrt:
                k["fahrt"] = fahrt
        teile.append(dict(start=g, kamera=k))
    for i, t in enumerate(teile):
        t["ende"] = teile[i + 1]["start"] if i + 1 < len(teile) else e["ende"]
    return teile


def bildnummern(e, fps):
    return round(e["start"] * fps), round(e["ende"] * fps)


def benutzt(ordner):
    """Dateien, die diese Folge wirklich laedt. Neue Szenen fuer andere Folgen
    im kit sollen hier nichts neu rendern."""
    offen = glob.glob(os.path.join(ordner, "*.py"))
    offen += [os.path.join(KIT, n + ".py") for n in ("rendern", "kamera", "licht", "zusammenfassen")]
    fertig = set()
    while offen:
        p = offen.pop()
        if p in fertig or not os.path.exists(p):
            continue
        fertig.add(p)
        with open(p, encoding="utf-8") as f:
            baum = ast.parse(f.read())
        for k in ast.walk(baum):
            namen = [a.name for a in k.names] if isinstance(k, ast.Import) else \
                [k.module or ""] if isinstance(k, ast.ImportFrom) else \
                [k.args[0].value] if (isinstance(k, ast.Call) and getattr(k.func, "id", "") == "__import__"
                                      and k.args and isinstance(k.args[0], ast.Constant)) else []
            offen += [os.path.join(KIT, n.split(".")[0] + ".py") for n in namen]
    return sorted(fertig, key=os.path.basename)


def fingerabdruck(e, profil, ordner):
    # Ohne Nummer: wer vorn etwas einfuegt, soll hinten nichts neu rendern
    e = {k: v for k, v in e.items() if k not in ("nr", "wort", "bilder", "versuch", "ersatz")}
    h = hashlib.sha1(json.dumps([e, profil, PROFILE[profil]], sort_keys=True).encode())
    for p in benutzt(ordner):
        if os.path.basename(p) != "untertitel.py":
            with open(p, "rb") as f:
                h.update(f.read().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


# ----------------------------------------------------- Eine Einstellung rendern
def rendern(folge, nr, profil, ziel, proben):
    """Laeuft in einem eigenen Prozess, Blender haelt nur eine Szene."""
    ordner, schnitt, liste, woerter, *_ = plan(folge)
    e = liste[nr - 1]
    sys.path.insert(0, ordner)
    import bpy, sets, rendern as R, kamera, licht
    from zusammenfassen import zusammenfassen
    t0 = time.time()
    name, opt = e["set"], e.get("optionen", {})
    try:
        s = sets.SETS[name](**opt)
    except (KeyError, TypeError) as f:      # Szene oder Variante gibt es noch nicht
        if "ersatz" not in e:
            raise
        print("ERSATZGRUND", repr(f))
        name, opt = e["ersatz"]["set"], e["ersatz"].get("optionen", {})
        e = dict(e, kamera=e["ersatz"].get("kamera", {}))
        e.pop("marke", None)
        e.pop("kameras", None)
        e["takt"] = schnitt.get("takt", 1.3)
        e["takt"] = takt(e, woerter, e["takt"])
        print("ERSATZ", nr, e["set"], "->", name, flush=True)
        s = sets.SETS[name](**opt)
    kam, lens, rot = s
    posieren = getattr(s, "posieren", None)
    marken = getattr(s, "marken", {}) or {}
    sc = bpy.context.scene
    b, h, fps, _ = PROFILE[profil]
    a, z = bildnummern(e, fps)
    tempo, versatz = e.get("tempo", 1.0), e.get("szene_ab", 0.0)
    if e.get("marke"):          # Moment in der Szene genau auf ein Wort legen
        m = e["marke"]
        if m["name"] not in marken:
            raise SystemExit("Set %r hat keine Marke %r, nur %s" % (name, m["name"], list(marken)))
        versatz = marken[m["name"]] - (e["marke_bei"] - e["start"]) * tempo

    def szenenzeit(i):
        return max(0.0, versatz + (i / fps - e["start"]) * tempo)

    # Mundbewegung: jedes gesprochene Wort in Szenensekunden
    sprechzeiten = {}
    for w in woerter:
        if w["wer"] and e["start"] - 0.1 <= w["start"] < e["ende"]:
            sprechzeiten.setdefault(w["wer"], []).append(
                tuple(max(0.0, versatz + (x - e["start"]) * tempo) for x in (w["start"], w["ende"])))
    s.sprechzeiten = sprechzeiten
    bilder = list(range(a, z))
    if posieren:
        posieren(szenenzeit(a))
    kameras = [kamera.Kamera(sc, (kam, lens, rot), t["kamera"],
                             [x for x in e["stoss_bei"] if t["start"] - 0.1 <= x < t["ende"]])
               for t in e["takt"]]
    if profil == "final" or e.get("_eevee") or os.environ.get("EEVEE"):
        R.final(sc, b, h, samples=int(os.environ.get("SAMPLES", schnitt.get("samples", 32))))
        licht.setzen(sc, hinter_kamera=kameras[0].o, **dict(schnitt.get("licht", {}), **e.get("licht", {})))
    else:
        R.vorschau(sc, b, h, schatten=profil == "blatt", aa='5')
    if proben:
        bilder = [a + int((z - a) * p) for p in proben]
    n = zusammenfassen(sc, [szenenzeit(i) for i in bilder], posieren)
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 95
    sc.render.use_file_extension = False
    print("BAU %d %s %.1fs, %d Netze" % (nr, name, time.time() - t0, n), flush=True)
    t0, neu = time.time(), 0
    for i in bilder:
        pfad = os.path.join(ziel, "%05d.jpg" % i)
        if os.path.exists(pfad):
            continue
        if posieren:
            posieren(szenenzeit(i))
        sek = i / fps
        nr_t = max(0, sum(sek >= t["start"] - 0.5 / fps for t in e["takt"]) - 1)
        t, k = e["takt"][nr_t], kameras[nr_t]
        k.aktivieren()
        k.stellen((sek - t["start"]) / max(0.1, t["ende"] - t["start"]), sek)
        sc.render.filepath = pfad + ".neu"
        bpy.ops.render.render(write_still=True)
        os.replace(pfad + ".neu", pfad)      # halbe Bilder gibt es so nie
        neu += 1
    if neu:
        print("BILDER %d %d %.2f" % (nr, neu, (time.time() - t0) / neu), flush=True)


# -------------------------------------------------------------------- Ablauf
def einstellungen_rendern(folge, profil, liste, ordner, basis, prozesse, proben):
    """Mehrere Prozesse nebeneinander, Fehler landen im Protokoll."""
    offen, laufend, fehler = [], [], []
    for e in liste:
        d = os.path.join(basis, fingerabdruck(e, profil, ordner))
        os.makedirs(d, exist_ok=True)
        e["bilder"] = d
        a, z = bildnummern(e, PROFILE[profil][2])
        soll = len(proben) if proben else z - a
        if len(glob.glob(os.path.join(d, "*.jpg"))) < soll:
            offen.append(e)
    t0, gesamt = time.time(), len(offen)
    while offen or laufend:
        while offen and len(laufend) < prozesse:
            e = offen.pop(0)
            log = open(os.path.join(e["bilder"], "log.txt"), "w", encoding="utf-8")
            p = subprocess.Popen(
                [sys.executable, os.path.abspath(__file__), folge, "--profil", profil,
                 "--einzeln", str(e["nr"]), "--ziel", e["bilder"],
                 "--proben", ",".join(map(str, proben or []))],
                stdout=log, stderr=subprocess.STDOUT)
            laufend.append((p, e, log))
        time.sleep(0.3)
        for l in list(laufend):
            p, e, log = l
            if p.poll() is None:
                continue
            laufend.remove(l)
            log.close()
            with open(log.name, encoding="utf-8", errors="replace") as f:
                text = f.read()
            for zeile in text.splitlines():
                if zeile.startswith(("BAU", "BILDER", "ERSATZ", "ZIEL")):
                    print("  " + zeile, flush=True)
            if p.returncode and e.get("versuch", 0) < 2 and "Traceback" not in text \
                    and "BAU" in text:
                # Blender selbst abgestuerzt. Fertige Bilder bleiben, also weiter.
                e["versuch"] = e.get("versuch", 0) + 1
                print("  Absturz in %d, neuer Versuch" % e["nr"], flush=True)
                offen.insert(0, e)
                continue
            if p.returncode:
                fehler.append(e["nr"])
                print("FEHLER in Einstellung %d:\n%s" % (e["nr"], text[-1500:]))
            print("[%d/%d] %d s" % (gesamt - len(offen) - len(laufend), gesamt,
                                    time.time() - t0), flush=True)
    if fehler:
        raise SystemExit("Abbruch, fehlerhafte Einstellungen: %s" % fehler)


def klangspur(ordner, basis, schnitt, dauer):
    """Mischt Soundeffekte auf den fertigen Ton. Gesucht werden sie im
    Ordner der Folge und in ton/klaenge/. Ohne Effekte bleibt der Ton gleich."""
    if os.environ.get("SCHAETZEN"):
        still = os.path.join(basis, "stille.wav")
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "%.3f" % dauer, still], check=True)
        return still
    ton = glob.glob(os.path.join(ordner, "ton", "mix.*"))[0]
    ein, filt, namen = ["-i", ton], [], ["[0:a]"]
    for k in schnitt["klaenge"]:
        pfade = [p for d in (os.path.join(ordner, "ton", "klaenge"), os.path.join(HIER, "ton", "klaenge"))
                 for p in glob.glob(os.path.join(d, k["klang"] + ".*")) if p.endswith((".mp3", ".wav", ".ogg"))]
        if not pfade:
            print("Klang fehlt noch, uebersprungen:", k["klang"])
            continue
        n = len(namen)
        ein += ["-i", pfade[0]]
        filt.append("[%d:a]aresample=48000,volume=%sdB,adelay=%d:all=1[k%d]"
                    % (n, k.get("db", -4), max(0, round(k["bei"] * 1000)), n))
        namen.append("[k%d]" % n)
    if len(namen) == 1:
        return ton
    aus = os.path.join(basis, "ton.wav")
    filt.append("%samix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.89:level=0[a]"
                % ("".join(namen), len(namen)))
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error"] + ein
                   + ["-filter_complex", ";".join(filt), "-map", "[a]", "-t", "%.3f" % dauer,
                      "-ar", "48000", aus], check=True)
    return aus


def aufraeumen(basis, liste):
    """Bilder alter Fassungen loeschen, eine Folge sind mehrere Gigabyte."""
    gueltig = {e["bilder"] for e in liste}
    for d in glob.glob(os.path.join(basis, "*", "")):
        d = d.rstrip("/\\")
        if d not in gueltig:
            for p in glob.glob(os.path.join(d, "*")):
                os.remove(p)
            os.rmdir(d)


def zusammenbauen(folge, profil, liste, ordner, basis, woerter, dauer, einbl, schnitt):
    import untertitel
    b, h, fps, crf = PROFILE[profil]
    untertitel.schreiben(os.path.join(basis, "text.ass"), woerter, dauer, einbl)
    aus = os.path.join(HIER, "ausgabe")
    os.makedirs(aus, exist_ok=True)
    video = os.path.join(aus, "%s_%s.mp4" % (folge, profil))
    # Relative Pfade im Filter, ein Laufwerksbuchstabe mit Doppelpunkt
    # wuerde den Filter unter Windows zerlegen.
    schrift = os.path.relpath(os.path.join(KIT, "schriften"), basis).replace("\\", "/")
    bild, lage = [], "[a]"
    if schnitt.get("schild"):
        # Gus faellt von oben ins Bild, wippt nach und wird wieder hochgezogen
        ab, bis = schnitt["schild"]["bei"], schnitt["schild"]["bei"] + schnitt["schild"].get("dauer", 2.4)
        t = "(t-%.3f)" % ab
        y = ("if(lt(t,%.3f),-830*exp(-7*%s)*cos(11*%s),-830*pow((t-%.3f)/0.22,2))" % (bis - 0.22, t, t, bis - 0.22))
        bild = ["-loop", "1", "-framerate", "30", "-i", os.path.abspath(os.path.join(ordner, "schild.png"))]
        lage = ("[2:v]format=rgba[s];[a][s]overlay=x=(W-w)/2:y='%s-200':enable='between(t,%.3f,%.3f)':shortest=1:format=auto,format=yuv420p," % (y, ab, bis))
    p = subprocess.Popen(
        [ffmpeg(), "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
         "-framerate", str(fps), "-i", "-",
         "-i", klangspur(ordner, basis, schnitt, dauer)] + bild + [
         "-filter_complex", "[0:v]scale=1080:1920:flags=lanczos:in_range=pc:out_range=tv,format=yuv420p,fps=30[a];"
                + lage + "ass=text.ass:fontsdir=" + schrift + "[v]",
         "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
         "-crf", str(crf), "-maxrate", "7500k", "-bufsize", "15000k",
         "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-t", "%.3f" % dauer, "-movflags", "+faststart", video],
        stdin=subprocess.PIPE, cwd=basis)
    for e in liste:
        a, z = bildnummern(e, fps)
        for i in range(a, z):
            with open(os.path.join(e["bilder"], "%05d.jpg" % i), "rb") as f:
                p.stdin.write(f.read())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg ist gescheitert")
    return video


def pruefen(video, dauer, woerter):
    """Qualitaetstor. Gibt eine Liste von Maengeln zurueck."""
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", video, "-vf",
                        "blackdetect=d=0.4:pix_th=0.04", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace").stderr
    maengel = []
    std, mi, sek = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    ist = int(std) * 3600 + int(mi) * 60 + float(sek)
    if ist <= 60.5:
        maengel.append("nur %.1f s lang, TikTok verlangt ueber 60" % ist)
    if ist > 65.0:
        maengel.append("%.1f s lang, Selim will hoechstens 65" % ist)
    if abs(ist - dauer) > 0.2:
        maengel.append("Laenge %.1f s passt nicht zum Ton (%.1f s)" % (ist, dauer))
    if "1080x1920" not in r:
        maengel.append("nicht 1080x1920")
    mb = os.path.getsize(video) / 1e6
    if mb > 95:
        maengel.append("%.0f MB, erlaubt sind 95" % mb)
    laut = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    if not -17 <= laut <= -11:
        maengel.append("Lautheit %.1f LUFS, Ziel ist um -14" % laut)
    for s in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r):
        maengel.append("schwarzes Bild von %s bis %s s" % s)
    if woerter[0]["start"] > 0.6:
        maengel.append("erstes Wort erst nach %.1f s" % woerter[0]["start"])
    print("Geprueft: %.1f s, %.1f MB, %.1f LUFS" % (ist, mb, laut))
    return maengel


def blatt(liste, basis, folge, je=1):
    aus = os.path.join(HIER, "ausgabe")
    os.makedirs(aus, exist_ok=True)
    pfade = [p for e in liste for p in sorted(glob.glob(os.path.join(e["bilder"], "*.jpg")))]
    ziel = os.path.join(aus, folge + "_blatt.jpg")
    spalten = 8 if je == 1 else je * 2
    p = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
                          "-i", "-", "-vf", "scale=240:-1,tile=%dx%d:padding=6" % (
                              spalten, -(-len(pfade) // spalten)), "-frames:v", "1", ziel],
                         stdin=subprocess.PIPE)
    for q in pfade:
        with open(q, "rb") as f:
            p.stdin.write(f.read())
    p.stdin.close()
    p.wait()
    return ziel


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folge")
    p.add_argument("--final", action="store_true")
    p.add_argument("--blatt", action="store_true")
    p.add_argument("--nur", help="Nummern, z.B. 3,7")
    p.add_argument("--prozesse", type=int, default=3)   # auf der RX 9070 XT gemessen: 1,6-mal so schnell wie einer
    p.add_argument("--schaetzen", action="store_true",
                   help="ohne Ton arbeiten, Zeiten aus script.txt schaetzen")
    p.add_argument("--profil", choices=PROFILE)
    p.add_argument("--einzeln", type=int)
    p.add_argument("--ziel")
    p.add_argument("--proben", default="")
    a = p.parse_args()
    profil = a.profil or ("final" if a.final else "blatt" if a.blatt else "vorschau")
    proben = [float(x) for x in a.proben.split(",") if x]
    if a.schaetzen:
        os.environ["SCHAETZEN"] = "1"
        if profil == "final":
            raise SystemExit("Der Endrender braucht den echten Ton")
    if a.einzeln:
        return rendern(a.folge, a.einzeln, profil, a.ziel, proben)
    if profil == "blatt":
        proben = proben or [0.5]
    ordner, schnitt, liste, woerter, dauer, einbl = plan(a.folge)
    if profil == "final" and schnitt["ersatzstimme"] and not a.nur:
        raise SystemExit("In ton/ liegt noch die Ersatzstimme, kein Endrender")
    basis = os.path.join(HIER, "arbeit", a.folge, profil + ("_eevee" if os.environ.get("EEVEE") else ""))
    os.makedirs(basis, exist_ok=True)
    wahl = liste
    if a.nur:
        wahl = [e for e in liste if str(e["nr"]) in a.nur.split(",")]
    t0 = time.time()
    einstellungen_rendern(a.folge, profil, wahl, ordner, basis, a.prozesse, proben)
    if profil == "blatt":
        print("Uebersicht:", blatt(wahl, basis, a.folge, len(proben)))
        return
    if a.nur:
        print("Nur Teile gerendert, kein Zusammenbau.")
        return
    video = zusammenbauen(a.folge, profil, liste, ordner, basis, woerter, dauer, einbl, schnitt)
    aufraeumen(basis, liste)
    maengel = pruefen(video, dauer, woerter)
    print("Dauer insgesamt: %.1f Minuten" % ((time.time() - t0) / 60))
    print("Video:", video)
    if maengel:
        raise SystemExit("MAENGEL:\n  " + "\n  ".join(maengel))


if __name__ == "__main__":
    main()
