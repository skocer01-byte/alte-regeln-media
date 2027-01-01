#!/usr/bin/env python3
"""Eigenes Posting-Tool fuer Rules of Hush (YouTube und Instagram).

Befehle:
  konto                      Anmeldung pruefen, postet nichts
  probe                      Testlauf ohne oeffentlichen Post
  pruefen e01                Folge und Texte pruefen, postet nichts
  posten e01                 veroeffentlichen, schon Gepostetes wird uebersprungen
  tiktok e01                 Text fuer TikTok ausgeben (gepostet wird ueber Buffer)
  merken e01 tiktok LINK     von Hand oder ueber Buffer Gepostetes eintragen
  vergessen e01 instagram    unklaren Eintrag loeschen, NUR wenn die Folge sicher nicht online ist
  status                     was ist wo raus
  zahlen                     Aufrufe, Sehdauer usw. je Video
  kommentare                 Kommentare ohne eigene Antwort
  antworten youtube ID TEXT  auf einen Kommentar antworten

Ergebnis ist immer JSON. Ausgang 0: alles gut, 1: Fehler, 2: Ausgang unklar
(dann denselben Befehl spaeter noch einmal starten, er klaert das selbst).

Zugaenge kommen nur aus Umgebungsvariablen, siehe README.md. Nie ins Repo damit.
"""
import argparse, base64, contextlib, hashlib, json, os, re, secrets, subprocess
import sys, tempfile, time
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

FERTIG = os.environ.get("HUSH_FERTIG", "/mnt/project-files/fertig")
STAND = os.environ.get("HUSH_STAND", "/mnt/project-files/posten/stand")
YT = os.environ.get("HUSH_YT_API", "https://www.googleapis.com")
YT_ZAHLEN = os.environ.get("HUSH_YT_ZAHLEN_API", "https://youtubeanalytics.googleapis.com")
YT_LOGIN = os.environ.get("HUSH_YT_LOGIN", "https://oauth2.googleapis.com/token")
IG = os.environ.get("HUSH_IG_API", "https://graph.instagram.com")
FB = os.environ.get("HUSH_FB_API", "https://graph.facebook.com")
IG_VERSION = os.environ.get("HUSH_IG_VERSION", "v26.0")
WARTEN = float(os.environ.get("HUSH_WARTEN", "1"))  # nur Tests stellen das auf 0
PLATTFORMEN = ("youtube", "instagram")
ABSTAND = 10 * 3600  # so lange Pause zwischen zwei Folgen je Kanal, geplant ist 12 und 24 Uhr
UNKLAR_SPERRE = 20 * 3600  # so lange haelt ein unklarer Upload die naechste Folge auf
SPERRE_ALT = 6 * 3600  # laenger dauert kein Lauf, danach ist es ein Absturz
FRISCH = 3600        # so lange gilt ein abgebrochener Upload als unklar


class Fehler(Exception):
    """Sicher nichts gepostet."""


class Unklar(Exception):
    """Kann gepostet sein oder nicht. Nie blind wiederholen."""


class Antwortfehler(Fehler):
    def __init__(self, code, text, kopf):
        self.code, self.kopf = code, kopf
        super().__init__("HTTP %s: %s" % (code, text))


class Netzfehler(Fehler):
    pass


# ---------------------------------------------------------------- Hilfen

GEHEIM = set()


def sauber(text):
    for g in GEHEIM:
        text = text.replace(g, "***")
    return text


def jetzt():
    return int(time.time())


def zeit(sek):
    return datetime.fromtimestamp(sek, timezone.utc).isoformat()


def variable(name):
    wert = os.environ.get(name, "").strip()
    if not wert:
        raise Fehler("Zugang fehlt: Umgebungsvariable %s ist nicht gesetzt" % name)
    if name != "YT_CLIENT_ID":
        GEHEIM.update((wert, quote(wert, safe="")))
    return wert


def anfrage(methode, url, kopf=None, daten=None, timeout=120):
    """Eine Anfrage, ohne Wiederholung. Gibt (code, koerper, kopfzeilen)."""
    try:
        with urlopen(Request(url, data=daten, method=methode, headers=kopf or {}),
                     timeout=timeout) as r:
            return r.status, r.read(), r.headers
    except HTTPError as e:
        try:
            text = e.read().decode("utf-8", "replace")
        except (OSError, HTTPException):
            text = ""
        raise Antwortfehler(e.code, sauber(text)[:600], e.headers) from None
    except (URLError, OSError, HTTPException) as e:
        raise Netzfehler("Verbindung zu %s: %s" % (url.split("?")[0], sauber(str(e)))) from None


def lesen(url, kopf=None):
    """GET mit Wiederholung, Lesen ist immer ungefaehrlich."""
    for versuch in range(4):
        try:
            koerper = anfrage("GET", url, kopf)[1]
            try:
                return json.loads(koerper)
            except ValueError:
                raise Netzfehler("Unlesbare Antwort von " + url.split("?")[0]) from None
        except (Netzfehler, Antwortfehler) as e:
            voruebergehend = isinstance(e, Netzfehler) or e.code in (429, 500, 502, 503, 504)
            if not voruebergehend or versuch == 3:
                raise
            time.sleep(WARTEN * 2 ** versuch)


# ---------------------------------------------------------------- Gedaechtnis

def schreiben(name, daten):
    """Erst daneben schreiben, dann tauschen, damit nie eine halbe Datei liegt."""
    os.makedirs(STAND, exist_ok=True)
    ziel = os.path.join(STAND, name)
    with open(ziel + ".neu", "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(ziel + ".neu", ziel)


def laden(name):
    try:
        with open(os.path.join(STAND, name), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except ValueError:
        raise Fehler("%s ist kaputt. Nichts posten, erst von Hand ansehen." % name)


def eintrag(folge, plattform):
    return laden("gepostet.json").get(folge, {}).get(plattform, {})


def merken(folge, plattform, **neu):
    noch_meine()
    alle = laden("gepostet.json")
    e = alle.setdefault(folge, {}).setdefault(plattform, {})
    e.update(neu)
    for k in [k for k, v in e.items() if v is None]:
        del e[k]
    schreiben("gepostet.json", alle)
    return e


MEINE = secrets.token_hex(16)


def sperre_lesen():
    try:
        with open(os.path.join(STAND, "laeuft.sperre"), encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def noch_meine():
    """Vor jedem Schritt, der etwas veroeffentlicht oder das Gedaechtnis aendert.
    War dieser Lauf stundenlang eingefroren, hat laengst ein anderer uebernommen."""
    if sperre_lesen() != MEINE:
        raise Unklar("Ein anderer Lauf hat uebernommen, dieser hier hoert auf. Status ansehen.")


@contextlib.contextmanager
def sperre():
    """Zwei Laeufe gleichzeitig waeren der sichere Weg zum Doppelpost."""
    os.makedirs(STAND, exist_ok=True)
    pfad = os.path.join(STAND, "laeuft.sperre")
    besetzt = Unklar("Es laeuft schon ein Post, oder einer ist abgestuerzt. Die Sperre loest sich "
                     "nach 6 Stunden von selbst: " + pfad)
    with contextlib.suppress(FileNotFoundError):
        inhalt = sperre_lesen()
        if time.time() - os.path.getmtime(pfad) > SPERRE_ALT:
            weg = pfad + "." + MEINE
            os.rename(pfad, weg)
            with open(weg, encoding="utf-8") as f:
                erwischt = f.read()
            if erwischt != inhalt:  # war schon die frische Sperre eines anderen
                os.rename(weg, pfad)
                raise besetzt
            os.remove(weg)
    try:
        with open(pfad, "x", encoding="utf-8") as f:
            f.write(MEINE)
    except FileExistsError:
        raise besetzt from None
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            if sperre_lesen() == MEINE:
                os.remove(pfad)


# ---------------------------------------------------------------- Folge pruefen

def folge_laden(folge):
    if not re.fullmatch(r"e\d{2,3}", folge):
        raise Fehler("Folge bitte wie e01 angeben, nicht: " + folge)
    video = os.path.join(FERTIG, folge + ".mp4")
    texte = os.path.join(FERTIG, folge + ".post.json")
    for p in (video, os.path.join(FERTIG, folge + ".md"), texte):
        if not os.path.exists(p):
            raise Fehler("Es fehlt " + p)
    try:
        with open(texte, encoding="utf-8") as f:
            t = json.load(f)
    except ValueError as e:
        raise Fehler("%s ist kein gueltiges JSON: %s" % (texte, e))
    return video, t


def tags(t):
    return ["#" + h.lstrip("#") for h in t["hashtags"]]


def text_youtube(t):
    return (t["beschreibung"].strip() + "\n\n" + " ".join(tags(t))).strip()


def text_instagram(t):
    return (t.get("instagram_text", t["beschreibung"]).strip() + "\n\n" + " ".join(tags(t))).strip()


def text_tiktok(t):
    return (t.get("tiktok_text", t["beschreibung"]).strip() + " " + " ".join(tags(t))).strip()


def texte_pruefen(t):
    m = []
    for feld in ("titel", "beschreibung"):
        if not isinstance(t.get(feld), str) or not t[feld].strip():
            m.append("%s fehlt" % feld)
    for feld in ("instagram_text", "tiktok_text"):
        if feld in t and not isinstance(t[feld], str):
            m.append("%s muss Text sein" % feld)
    if not isinstance(t.get("ki_label"), bool):
        m.append("ki_label muss true oder false sein")
    h = t.get("hashtags")
    if not isinstance(h, list) or not all(isinstance(x, str) and re.fullmatch(r"#?\w+", x) for x in h):
        m.append("hashtags muss eine Liste einzelner Woerter sein")
    if m:
        return m
    if len(t["titel"]) > 100:
        m.append("Titel hat %d Zeichen, YouTube erlaubt 100" % len(t["titel"]))
    if re.search("[<>]", t["titel"] + text_youtube(t)):
        m.append("YouTube verbietet < und > in Titel und Beschreibung")
    if len(text_youtube(t).encode()) > 5000:
        m.append("Beschreibung ist fuer YouTube zu lang")
    if len(text_instagram(t)) > 2200 or len(text_tiktok(t)) > 2200:
        m.append("Text ist laenger als 2200 Zeichen")
    if len(re.findall(r"#\w+", text_instagram(t))) > 5:
        m.append("Instagram erlaubt hoechstens 5 Hashtags")
    return m


def video_pruefen(pfad):
    m = []
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", pfad],
                       capture_output=True, text=True)
    if r.returncode:
        return ["Video ist nicht lesbar: " + r.stderr.strip()[:200]]
    d = json.loads(r.stdout)
    bild = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    ton = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    dauer = float(d["format"].get("duration", 0))
    if not bild or (bild["width"], bild["height"]) != (1080, 1920):
        m.append("Bild ist nicht 1080x1920")
    if bild and (bild["codec_name"] not in ("h264", "hevc") or bild.get("pix_fmt") != "yuv420p"):
        m.append("Bild muss h264 oder hevc mit yuv420p sein")
    if not ton or ton["codec_name"] != "aac":
        m.append("AAC-Tonspur fehlt")
    if not 60 < dauer <= 180:
        m.append("Laenge ist %.1f s, erlaubt sind ueber 60 bis 180 s" % dauer)
    if os.path.getsize(pfad) > 95_000_000:
        m.append("Datei ist groesser als 95 MB")
    # Bricht beim ersten kaputten Bild ab, faengt also halb kopierte Dateien.
    r = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", pfad, "-f", "null", "-"],
                       capture_output=True, text=True)
    if r.returncode or r.stderr.strip():
        m.append("Video hat Fehler: " + r.stderr.strip()[:200])
    # Instagram will den Index am Dateianfang.
    with open(pfad, "rb") as f:
        while True:
            k = f.read(8)
            if len(k) < 8:
                m.append("MP4-Index (moov) fehlt")
                break
            n, art = int.from_bytes(k[:4], "big"), k[4:]
            if art == b"moov":
                break
            if art == b"mdat":
                m.append("MP4-Index liegt am Ende, mit ffmpeg -c copy -movflags +faststart neu schreiben")
                break
            kopf = 8
            if n == 1:
                n, kopf = int.from_bytes(f.read(8), "big"), 16
            if n < kopf:
                m.append("MP4-Aufbau ist kaputt")
                break
            f.seek(n - kopf, 1)
    return m


# ---------------------------------------------------------------- YouTube

class YouTube:
    name = "youtube"

    def __init__(self):
        daten = urlencode({"client_id": variable("YT_CLIENT_ID"),
                           "client_secret": variable("YT_CLIENT_SECRET"),
                           "refresh_token": variable("YT_REFRESH_TOKEN"),
                           "grant_type": "refresh_token"}).encode()
        try:
            a = json.loads(anfrage("POST", YT_LOGIN, daten=daten)[1])
        except Antwortfehler as e:
            if e.code not in (400, 401):
                raise Fehler("YouTube-Anmeldung gerade gestoert, spaeter noch einmal (%s)" % e)
            raise Fehler("YouTube-Anmeldung abgelehnt, anmelden.bat noch einmal starten (%s)" % e)
        GEHEIM.add(a["access_token"])
        self.kopf = {"Authorization": "Bearer " + a["access_token"]}
        kanaele = self.get("channels", part="snippet,contentDetails", mine="true").get("items", [])
        soll = (os.environ.get("YT_HANDLE") or "rulesofhush").lower().lstrip("@")
        ist = kanaele[0]["snippet"].get("customUrl", "").lower().lstrip("@") if kanaele else "kein Kanal"
        if ist != soll:
            raise Fehler("Falscher YouTube-Kanal: angemeldet ist @%s, erwartet @%s" % (ist, soll))
        self.id, self.handle = kanaele[0]["id"], ist
        self.uploads = kanaele[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def get(self, was, **p):
        return lesen("%s/youtube/v3/%s?%s" % (YT, was, urlencode(p)), self.kopf)

    def suchen(self, folge, titel):
        """Ist die Folge schon auf dem Kanal? Titel oder eigener Marker reicht."""
        try:
            liste = self.get("playlistItems", part="contentDetails", playlistId=self.uploads, maxResults=50)
        except Antwortfehler as e:
            if e.code == 404:  # Kanal ohne Videos
                return None
            raise
        ids = [i["contentDetails"]["videoId"] for i in liste.get("items", [])]
        if not ids:
            return None
        fremd = andere(folge, self.name)
        for v in self.get("videos", part="snippet", id=",".join(ids)).get("items", []):
            s = v["snippet"]
            if v["id"] in fremd:
                continue
            if s["title"].strip() == titel.strip() or marker(folge) in s.get("tags", []):
                self.fund_zeit = zeitpunkt(s.get("publishedAt"))
                return v["id"]
        return None

    def link(self, vid):
        return "https://www.youtube.com/shorts/" + vid

    def hochladen(self, folge, video, t, sichtbar="public"):
        """Upload mit Sitzungsadresse. Reisst die Leitung, wird bei YouTube
        nachgefragt, wie viel da ist, statt neu hochzuladen."""
        gesamt = os.path.getsize(video)
        inhalt = fingerabdruck(video, t["titel"], text_youtube(t), t["ki_label"])
        e = eintrag(folge, self.name)
        sitzung, veraltet = e.get("sitzung"), False
        if sitzung:
            GEHEIM.add(sitzung.split("upload_id=")[-1].split("&")[0])
            # Seit dem Abbruch geaendert? Dann nur nachsehen, ob die alte Fassung fertig wurde.
            veraltet = e.get("inhalt") != inhalt
            gesamt = e.get("groesse", gesamt)
        else:
            koerper = {"snippet": {"title": t["titel"].strip(), "description": text_youtube(t),
                                   "tags": [marker(folge)] + [h.lstrip("#") for h in t["hashtags"]],
                                   "categoryId": "24", "defaultLanguage": "en",
                                   "defaultAudioLanguage": "en"},
                       "status": {"privacyStatus": sichtbar, "selfDeclaredMadeForKids": False,
                                  "containsSyntheticMedia": t["ki_label"]}}
            _, _, k = anfrage(
                "POST", YT + "/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                dict(self.kopf, **{"Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4",
                                   "X-Upload-Content-Length": str(gesamt)}),
                json.dumps(koerper).encode())
            sitzung = k.get("Location")
            if not sitzung:
                raise Fehler("YouTube hat keine Upload-Adresse geliefert, nichts gepostet")
            GEHEIM.add(sitzung.split("upload_id=")[-1].split("&")[0])
            merken(folge, self.name, status="laeuft", sitzung=sitzung, groesse=gesamt, beginn=jetzt(),
                   inhalt=inhalt)
        letzter = None
        for versuch in range(6):
            try:
                ab = self.fortschritt(sitzung, gesamt)
                if isinstance(ab, dict):
                    if veraltet:
                        self.hinweis = "Achtung, online ist die Fassung vor deiner letzten Aenderung."
                    return ab["id"]
                if ab >= gesamt:
                    raise Netzfehler("alles uebertragen, YouTube bestaetigt noch nicht")
                if veraltet:  # nie fertig geworden, also neu mit der aktuellen Fassung
                    merken(folge, self.name, status="fehler", sitzung=None)
                    return self.hochladen(folge, video, t, sichtbar)
                merken(folge, self.name, beginn=jetzt())  # ab jetzt kann es fertig werden
                noch_meine()
                with open(video, "rb") as f:
                    f.seek(ab)
                    _, antwort, _ = anfrage("PUT", sitzung, dict(self.kopf, **{
                        "Content-Type": "video/mp4", "Content-Length": str(gesamt - ab),
                        "Content-Range": "bytes %d-%d/%d" % (ab, gesamt - 1, gesamt)}), f, 900)
                return json.loads(antwort)["id"]
            except (Netzfehler, ValueError, KeyError) as x:
                letzter = x  # auch eine unlesbare Antwort kann "fertig" geheissen haben
            except Antwortfehler as x:
                letzter = x
                if x.code == 401:  # nur die Anmeldung ist abgelaufen, die Sitzung gilt weiter
                    break
                if x.code not in (308, 429, 500, 502, 503, 504):
                    # Sitzung weg: schon fertig, abgelehnt oder abgelaufen. Der Kanal weiss es.
                    try:
                        vid = self.suchen(folge, t["titel"])
                    except Fehler as y:
                        raise Unklar("Upload-Sitzung ist weg (%s) und der Kanal nicht lesbar (%s). "
                                     "Spaeter noch einmal starten." % (x, y))
                    if vid:
                        return vid
                    if jetzt() - eintrag(folge, self.name)["beginn"] < FRISCH:
                        raise Unklar("Upload-Sitzung ist weg (%s), Video noch nicht zu sehen. "
                                     "In einer Stunde noch einmal starten." % x)
                    merken(folge, self.name, status="fehler", sitzung=None)
                    raise Fehler("Upload-Sitzung abgelaufen (%s), nichts gepostet. "
                                 "Bitte noch einmal starten." % x)
            time.sleep(WARTEN * 2 ** versuch)
        raise Unklar("Upload haengt (%s). Noch einmal starten, er macht dort weiter." % letzter)

    def fortschritt(self, sitzung, gesamt):
        """Startbyte, oder die fertige Video-Ressource."""
        try:
            _, antwort, _ = anfrage("PUT", sitzung, dict(self.kopf, **{
                "Content-Length": "0", "Content-Range": "bytes */%d" % gesamt}), b"")
            return json.loads(antwort)
        except Antwortfehler as e:
            if e.code != 308:
                raise
            bereich = e.kopf.get("Range")
            return int(bereich.rsplit("-", 1)[1]) + 1 if bereich else 0

    def posten(self, folge, video, t):
        vid = self.hochladen(folge, video, t)
        # Ab hier ist es oben, also zuerst merken und dann erst nachsehen.
        merken(folge, self.name, status="gepostet", id=vid, link=self.link(vid),
               zeit=jetzt(), sitzung=None, groesse=None, beginn=None, fehler=None, inhalt=None,
               pruefen="noch nicht bestaetigt")
        return self.nachsehen(folge, vid)

    def nachsehen(self, folge, vid):
        """Hat YouTube das Video angenommen und ist es oeffentlich? Gibt einen Hinweis oder None."""
        for _ in range(10):
            try:
                v = self.get("videos", part="status", id=vid).get("items", [])
            except Fehler:
                break
            s = v[0]["status"] if v else {}
            if s.get("uploadStatus") in ("failed", "rejected", "deleted"):
                grund = s.get("failureReason") or s.get("rejectionReason") or s["uploadStatus"]
                merken(folge, self.name, status="abgelehnt", fehler=grund, pruefen=None)
                raise Fehler("YouTube hat das Video abgelehnt: %s. Kein automatischer neuer Versuch." % grund)
            if s.get("uploadStatus") == "processed":
                if s.get("privacyStatus") != "public":
                    merken(folge, self.name, pruefen="ist " + str(s.get("privacyStatus")))
                    raise Unklar("Video ist oben, aber YouTube zeigt es als %s. Von Hand auf "
                                 "oeffentlich stellen: %s" % (s.get("privacyStatus"), self.link(vid)))
                merken(folge, self.name, pruefen=None)
                return None
            time.sleep(WARTEN * 15)
        return "YouTube verarbeitet das Video noch"

    def probe(self, video):
        """Privat hochladen, nachsehen, wieder loeschen. Nur das eigene Testvideo."""
        t = {"titel": "TEST " + zeit(time.time()), "beschreibung": "Test", "hashtags": [], "ki_label": False}
        alle = laden("gepostet.json")
        alle.pop("probe", None)
        schreiben("gepostet.json", alle)
        vid = self.hochladen("probe", video, t, "private")
        merken("probe", self.name, status="test", id=vid, sitzung=None)
        sicht = "Sichtbarkeit nicht lesbar"
        for _ in range(5):
            try:
                v = self.get("videos", part="status", id=vid).get("items", [])
            except Fehler:
                break
            if v:
                sicht = v[0]["status"]["privacyStatus"]
                break
            time.sleep(WARTEN * 3)
        try:
            anfrage("DELETE", "%s/youtube/v3/videos?id=%s" % (YT, vid), self.kopf)
        except Fehler as e:
            raise Fehler("Testvideo %s (%s) liess sich nicht loeschen, bitte von Hand: %s"
                         % (self.link(vid), sicht, e))
        return "Testvideo privat hochgeladen (%s) und wieder geloescht" % sicht

    def zahlen(self, posts):
        ids = {e["id"]: f for f, e in posts.items()}
        aus, liste = {}, list(ids)
        for i in range(0, len(liste), 50):  # mehr als 50 auf einmal nimmt YouTube nicht
            block = ",".join(liste[i:i + 50])
            for v in self.get("videos", part="statistics,status", id=block).get("items", []):
                s = v["statistics"]
                aus[ids[v["id"]]] = {"aufrufe": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                                     "kommentare": int(s.get("commentCount", 0)),
                                     "sichtbar": v["status"]["privacyStatus"]}
            # Sehdauer hinkt bei YouTube ein bis zwei Tage nach.
            p = urlencode({"ids": "channel==MINE", "startDate": "2026-12-01",
                           "endDate": zeit(time.time())[:10], "dimensions": "video",
                           "metrics": "views,averageViewDuration,averageViewPercentage",
                           "filters": "video==" + block})
            try:
                r = lesen("%s/v2/reports?%s" % (YT_ZAHLEN, p), self.kopf)
                for vid, _, dauer, prozent in r.get("rows", []):
                    if ids.get(vid) in aus:
                        aus[ids[vid]].update(sehdauer_s=dauer, sehdauer_prozent=prozent)
            except Fehler as e:
                aus["hinweis"] = "Sehdauer nicht lesbar: %s" % e
        return aus

    def kommentare(self, posts):
        aus, seite = [], {}
        for _ in range(5):
            r = self.get("commentThreads", part="snippet,replies", allThreadsRelatedToChannelId=self.id,
                         order="time", textFormat="plainText", maxResults=100, **seite)
            for i in r.get("items", []):
                k = i["snippet"]["topLevelComment"]
                antw = i.get("replies", {}).get("comments", [])
                if i["snippet"].get("totalReplyCount", 0) > len(antw):  # YouTube legt hoechstens 5 bei
                    antw = self.antworten_lesen(k["id"])
                autoren = [k] + antw
                if any(a["snippet"].get("authorChannelId", {}).get("value") == self.id for a in autoren):
                    continue
                s = k["snippet"]
                aus.append({"plattform": self.name, "id": k["id"], "video": i["snippet"].get("videoId"),
                            "von": s.get("authorDisplayName"), "zeit": s.get("publishedAt"),
                            "text": s.get("textOriginal") or s.get("textDisplay")})
            if not r.get("nextPageToken"):
                break
            seite = {"pageToken": r["nextPageToken"]}
        return aus

    def antworten_lesen(self, kid):
        aus, seite = [], {}
        while True:
            r = self.get("comments", part="snippet", parentId=kid, maxResults=100, **seite)
            aus += r.get("items", [])
            if not r.get("nextPageToken"):
                return aus
            seite = {"pageToken": r["nextPageToken"]}

    def antworten(self, kid, text):
        _, a, _ = anfrage("POST", YT + "/youtube/v3/comments?part=snippet",
                          dict(self.kopf, **{"Content-Type": "application/json"}),
                          json.dumps({"snippet": {"parentId": kid, "textOriginal": text}}).encode())
        return json.loads(a)["id"]


def fingerabdruck(video, *rest):
    with open(video, "rb") as f:
        return hashlib.sha256(f.read() + json.dumps(rest).encode()).hexdigest()


def andere(folge, plattform):
    """IDs, die schon zu anderen Folgen gehoeren, falls zwei denselben Text haben."""
    return {e[plattform].get("id") for f, e in laden("gepostet.json").items() if f != folge and plattform in e}


def zeitpunkt(text):
    try:
        return int(datetime.fromisoformat(text).timestamp())
    except (TypeError, ValueError):
        return jetzt()


def marker(folge):
    return "rulesofhush-" + folge


# ---------------------------------------------------------------- Instagram

class Instagram:
    name = "instagram"
    video_url = None  # aus --video-url, ersetzt den direkten Upload

    def __init__(self):
        soll = (os.environ.get("IG_NAME") or "rulesofhush").lower().lstrip("@")
        if variable("IG_TOKEN").startswith("IG"):
            self.basis = IG
            self.token, self.hinweis = ig_token()
            ich = self.get("me", fields="user_id,username")
            if "data" in ich:  # so zeigt es die Doku, in der Praxis kommt es auch ohne Liste
                ich = ich["data"][0]
        else:
            self.basis = FB
            self.token, self.hinweis = variable("IG_TOKEN"), None
            ich = self.unified_konto(soll)
        if ich["username"].lower() != soll:
            raise Fehler("Falsches Instagram-Konto: angemeldet ist @%s, erwartet @%s" % (ich["username"], soll))
        self.id, self.handle = str(ich["user_id"]), ich["username"].lower()

    def unified_konto(self, soll):
        """Neue Meta-Apps kennen nur noch Unified Login. Der Token gehoert dort einem
        Systemnutzer, /me ist also nicht das Instagram-Konto."""
        konten = self.get("me/assigned_instagram_accounts", fields="id,username", limit=100).get("data", [])
        if not konten:
            raise Fehler("Der Instagram-Token gilt, aber ihm ist kein Konto zugewiesen. Im Meta Business-"
                         "Portfolio @%s dem Systemnutzer zuweisen und einen neuen Token erzeugen" % soll)
        ich = next((k for k in konten if k.get("username", "").lower() == soll), konten[0])
        return {"user_id": ich["id"], "username": ich.get("username", "unbekannt")}

    def get(self, was, **p):
        return lesen("%s/%s/%s?%s" % (self.basis, IG_VERSION, was, urlencode(dict(p, access_token=self.token))))

    def post(self, was, **p):
        """Jede Antwort muss eine id haben. Ohne ist offen, ob es geklappt hat."""
        antwort = anfrage("POST", "%s/%s/%s" % (self.basis, IG_VERSION, was),
                          daten=urlencode(dict(p, access_token=self.token)).encode())[1]
        try:
            a = json.loads(antwort)
            a["id"]
            return a
        except (ValueError, KeyError, TypeError):
            raise Netzfehler("Antwort von Instagram ohne id") from None

    def suchen(self, folge, text):
        fremd = andere(folge, self.name)
        for m in self.get(self.id + "/media", fields="id,caption,permalink,timestamp", limit=50).get("data", []):
            if m["id"] not in fremd and " ".join((m.get("caption") or "").split()) == " ".join(text.split()):
                self.fund_zeit = zeitpunkt(m.get("timestamp"))
                return m
        return None

    def container(self, video, text, ki):
        """Legt einen Entwurf an und laedt das Video dorthin. Noch nicht sichtbar,
        verfaellt nach 24 Stunden von selbst."""
        p = {"media_type": "REELS", "caption": text, "share_to_feed": "true"}
        if ki:
            p["is_ai_generated"] = "true"
        if self.video_url:
            return self.post(self.id + "/media", video_url=self.video_url, **p)["id"]
        try:
            return self.direkt_hochladen(video, p)
        except Antwortfehler as e:
            # Laut Meta-Doku gibt es den direkten Upload nur mit Facebook-Login.
            raise Fehler("Direkter Upload abgelehnt, nichts gepostet. Mit --video-url und einer "
                         "oeffentlichen Adresse des Videos noch einmal starten (%s)" % e) from None

    def direkt_hochladen(self, video, p):
        c = self.post(self.id + "/media", upload_type="resumable", **p)
        if not c.get("uri", "").startswith(os.environ.get("HUSH_IG_UPLOAD", "https://rupload.facebook.com/")):
            raise Fehler("Instagram hat keine Upload-Adresse geliefert: %s" % sauber(json.dumps(c)))
        groesse = os.path.getsize(video)
        with open(video, "rb") as f:
            anfrage("POST", c["uri"], {"Authorization": "OAuth " + self.token, "offset": "0",
                                       "file_size": str(groesse), "Content-Length": str(groesse),
                                       "Content-Type": "application/octet-stream"}, f, 900)
        return c["id"]

    def url_pruefen(self, video=None):
        """Instagram holt das Video selbst ab, es muss also offen und das richtige sein."""
        if not self.video_url:
            return
        if not self.video_url.startswith(os.environ.get("HUSH_IG_VIDEO", "https://")):
            raise Fehler("--video-url muss mit https:// anfangen")
        n = anfrage("HEAD", self.video_url)[2].get("Content-Length")
        if not n or (video and int(n) != os.path.getsize(video)):
            raise Fehler("Unter --video-url liegen %s Bytes, das ist nicht dieselbe Datei" % n)

    def zustand(self, cid):
        a = self.get(cid, fields="status_code,status")
        return a["status_code"], a.get("status", "")

    def fertig_warten(self, cid):
        for _ in range(30):
            code, text = self.zustand(cid)
            if code != "IN_PROGRESS":
                return code, text
            time.sleep(WARTEN * 20)
        return "IN_PROGRESS", ""

    def posten(self, folge, video, t):
        text = text_instagram(t)
        inhalt = fingerabdruck(video, text, t["ki_label"])
        e = eintrag(folge, self.name)
        cid, versucht = e.get("container"), e.get("versucht")
        if cid:
            # Rest von einem abgebrochenen Lauf. Nur EXPIRED und ERROR heissen
            # sicher: nie veroeffentlicht.
            try:
                code, grund = self.fertig_warten(cid)
            except Antwortfehler as x:
                # Alte Entwuerfe loescht Instagram irgendwann ganz.
                if x.code not in (400, 404) or jetzt() - e.get("beginn", 0) < 86400:
                    raise
                code, grund = "EXPIRED", ""
            if code == "ERROR" and versucht and jetzt() - versucht < FRISCH:
                raise Unklar("Veroeffentlichen brach gerade erst ab. In einer Stunde noch einmal starten.")
            geaendert = e.get("inhalt") != inhalt
            if geaendert and versucht and code != "PUBLISHED":
                # Mit neuem Text faende die Suche ein doch veroeffentlichtes Reel nicht.
                raise Unklar("Text oder Video wurde nach einem unklaren Versuch geaendert. Kanal von Hand "
                             "ansehen. Ist die Folge online: merken %s instagram LINK. Ist sie es sicher "
                             "nicht: vergessen %s instagram" % (folge, folge))
            if code in ("EXPIRED", "ERROR"):
                cid = None
            elif code != "PUBLISHED" and geaendert:
                cid = None  # nie veroeffentlicht und veraltet
        if not cid:
            self.url_pruefen(video)
            cid = self.container(video, text, t["ki_label"])
            merken(folge, self.name, status="laeuft", container=cid, beginn=jetzt(), inhalt=inhalt,
                   versucht=None)
            code, grund = self.fertig_warten(cid)
        mid = None
        if code == "FINISHED":
            merken(folge, self.name, versucht=jetzt())
            try:
                mid = self.post(self.id + "/media_publish", creation_id=cid)["id"]
            except (Netzfehler, Antwortfehler) as e:
                # Kann trotz Fehlermeldung raus sein (auch bei 403), also nachfragen.
                time.sleep(WARTEN * 60)
                try:
                    code, _ = self.zustand(cid)
                    da = self.suchen(folge, text)
                except (Fehler, KeyError, ValueError):
                    code, da = "unbekannt", None
                if da:
                    mid = da["id"]
                elif code != "PUBLISHED":
                    raise Unklar("Veroeffentlichen nicht bestaetigt (%s, Stand %s). Noch einmal starten, "
                                 "derselbe Entwurf kann nur einmal raus." % (e, code))
        elif code != "PUBLISHED":
            if code == "IN_PROGRESS":
                raise Unklar("Instagram verarbeitet noch. Spaeter noch einmal starten.")
            merken(folge, self.name, status="fehler", container=None, inhalt=None, beginn=None)
            raise Fehler("Instagram hat das Video nicht angenommen: %s %s" % (code, grund))
        merken(folge, self.name, status="gepostet", id=mid, zeit=jetzt(), container=None,
               beginn=None, fehler=None, inhalt=None, versucht=None)
        try:
            m = self.get(mid, fields="permalink") if mid else self.suchen(folge, text)
            if m:
                merken(folge, self.name, id=mid or m["id"], link=m["permalink"])
                return None
        except (Fehler, KeyError, ValueError):
            pass
        return "Gepostet, aber der Link war noch nicht abrufbar"

    def probe(self, video):
        self.url_pruefen()  # hier darf es irgendein Video sein
        cid = self.container(video, "Test", True)
        code, text = self.fertig_warten(cid)
        if code != "FINISHED":
            raise Fehler("Testentwurf wurde nicht fertig: %s %s" % (code, text))
        return "Entwurf angelegt und angenommen, nicht veroeffentlicht, verfaellt in 24 Stunden"

    def zahlen(self, posts):
        aus = {}
        for folge, e in posts.items():
            try:
                r = self.get(e["id"] + "/insights",
                             metric="views,reach,likes,comments,saved,shares,ig_reels_avg_watch_time")
                w = {d["name"]: d["values"][0]["value"] for d in r["data"] if d.get("values")}
                aus[folge] = {"aufrufe": w.get("views"), "erreicht": w.get("reach"), "likes": w.get("likes"),
                              "kommentare": w.get("comments"), "gespeichert": w.get("saved"),
                              "geteilt": w.get("shares")}
                if "ig_reels_avg_watch_time" in w:
                    aus[folge]["sehdauer_s"] = round(w["ig_reels_avg_watch_time"] / 1000, 1)
            except Fehler as x:
                # Ohne instagram_manage_insights gibt es wenigstens Likes und Kommentare.
                try:
                    m = self.get(e["id"], fields="like_count,comments_count")
                    aus[folge] = {"likes": m.get("like_count"), "kommentare": m.get("comments_count"),
                                  "hinweis": "Aufrufe und Sehdauer nicht lesbar: %s" % x}
                except Fehler:
                    aus[folge] = {"fehler": str(x)}
        return aus

    def kommentare(self, posts):
        aus = []
        for e in posts.values():
            liste, seite = [], {}
            try:
                for _ in range(5):
                    r = self.get(e["id"] + "/comments", limit=50, **dict(seite, fields=(
                        "id,text,username,user,timestamp,replies.limit(50){username,user}")))
                    liste += r.get("data", [])
                    if not r.get("paging", {}).get("next"):
                        break
                    seite = {"after": r["paging"]["cursors"]["after"]}
            except Fehler as x:  # z. B. ein geloeschtes Video, die anderen gehen weiter
                aus.append({"plattform": self.name, "id": "", "video": e.get("link"), "fehler": str(x)})
            for k in liste:
                # "user" liefert Instagram nur bei eigenen Kommentaren, statt "username".
                if any("user" in a or (a.get("username") or "").lower() == self.handle
                       for a in [k] + k.get("replies", {}).get("data", [])):
                    continue
                aus.append({"plattform": self.name, "id": k["id"], "video": e.get("link"),
                            "von": k.get("username"), "text": k.get("text"), "zeit": k.get("timestamp")})
        return aus

    def antworten(self, kid, text):
        return self.post(kid + "/replies", message=text)["id"]


def ig_token():
    """Instagram-Tokens leben 60 Tage und lassen sich verlaengern. Der verlaengerte
    liegt verschluesselt im Stand-Ordner, der Schluessel entsteht aus dem Token in
    der Umgebungsvariable. Ohne den ist die Datei wertlos, und ein neu
    eingetragener Token macht die alte Datei von selbst ungueltig."""
    from cryptography.fernet import Fernet, InvalidToken
    start = variable("IG_TOKEN")
    kasten = Fernet(base64.urlsafe_b64encode(hashlib.sha256(b"hush" + start.encode()).digest()))
    token, stand = start, {}
    alt = laden("ig_token.json").get("inhalt")
    if alt:
        try:
            stand = json.loads(kasten.decrypt(alt.encode()))
            token = stand["token"]
        except InvalidToken:
            stand = {}
    GEHEIM.add(token)
    hinweis = None
    if jetzt() - stand.get("zeit", 0) > 7 * 86400:
        try:
            a = json.loads(anfrage("GET", "%s/refresh_access_token?%s" % (IG, urlencode(
                {"grant_type": "ig_refresh_token", "access_token": token})))[1])
            token = a["access_token"]
            GEHEIM.add(token)
            stand = {"token": token, "zeit": jetzt(), "ende": jetzt() + int(a["expires_in"])}
            schreiben("ig_token.json", {"inhalt": kasten.encrypt(json.dumps(stand).encode()).decode()})
        except (Fehler, ValueError, KeyError) as e:
            # Am ersten Tag normal, verlaengern geht erst nach 24 Stunden.
            hinweis = "Instagram-Token nicht verlaengert (am ersten Tag normal): %s" % e
    if stand.get("ende") and stand["ende"] - jetzt() < 14 * 86400:
        hinweis = "Instagram-Token laeuft am %s ab, Verlaengern klappt nicht. %s" % (
            zeit(stand["ende"])[:10], hinweis or "")
    return token, hinweis


# ---------------------------------------------------------------- Befehle

DIENSTE = {"youtube": YouTube, "instagram": Instagram}


def je_plattform(nur, tun):
    """Jede Plattform fuer sich, ein Fehler haelt die andere nicht auf."""
    aus, code = {}, 0
    for p in nur:
        try:
            aus[p] = tun(p)
        except Unklar as e:
            aus[p], code = {"status": "unklar", "fehler": sauber(str(e))}, 2
        except Exception as e:
            text = str(e) if isinstance(e, Fehler) else "%s: %s" % (type(e).__name__, e)
            aus[p], code = {"status": "fehler", "fehler": sauber(text)}, code or 1
    return aus, code


def gepostete(plattform):
    return {f: e[plattform] for f, e in laden("gepostet.json").items()
            if e.get(plattform, {}).get("status") == "gepostet" and e[plattform].get("id")}


def b_konto(a):
    def tun(p):
        d = DIENSTE[p]()
        r = {"status": "ok", "konto": "@" + d.handle}
        if getattr(d, "hinweis", None):
            r["hinweis"] = d.hinweis
        return r
    return je_plattform(a.nur, tun)


def b_probe(a):
    with sperre(), tempfile.TemporaryDirectory() as ordner:
        pfad = os.path.join(ordner, "probe.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1080x1920:r=30:d=5",
                        "-f", "lavfi", "-i", "sine=r=48000:d=5", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-movflags", "+faststart", pfad], check=True)

        def tun(p):
            d = DIENSTE[p]()
            d.video_url = a.video_url
            return {"status": "ok", "ergebnis": d.probe(pfad)}
        return je_plattform(a.nur, tun)


def maengel(folge):
    video, t = folge_laden(folge)
    return video, t, texte_pruefen(t) + video_pruefen(video)


def b_pruefen(a):
    _, _, m = maengel(a.folge)
    return {"folge": a.folge, "bereit": not m, "maengel": m}, 1 if m else 0


def b_posten(a):
    video, t, m = maengel(a.folge)
    if m:
        raise Fehler("Nicht gepostet: " + "; ".join(m))

    def tun(p):
        e = eintrag(a.folge, p)
        if e.get("status") == "gepostet":
            r = {"status": "schon gepostet", "link": e.get("link")}
            if e.get("pruefen"):
                hinweis = DIENSTE[p]().nachsehen(a.folge, e["id"])
                if hinweis:
                    r["hinweis"] = hinweis
            return r
        if e.get("status") == "abgelehnt":
            raise Fehler("Wurde von der Plattform abgelehnt (%s), bitte von Hand ansehen" % e.get("fehler"))
        for f, x in ((f, x[p]) for f, x in laden("gepostet.json").items() if p in x and f != "probe"):
            if x.get("status") == "gepostet" and jetzt() - x.get("zeit", 0) < ABSTAND and not a.trotzdem:
                raise Fehler("%s ging erst um %s raus. Mindestens %d Stunden Abstand." % (f, zeit(x["zeit"]), ABSTAND // 3600))
            offen = max(x.get("versucht", 0), x.get("beginn", 0) if x.get("sitzung") else 0)
            if f != a.folge and jetzt() - offen < UNKLAR_SPERRE and not a.trotzdem:
                raise Fehler("%s ist noch unklar, erst dafuer noch einmal posten starten." % f)
        d = DIENSTE[p]()
        d.video_url = a.video_url
        if p == "youtube":
            vid = d.suchen(a.folge, t["titel"])
            da = vid and {"id": vid, "permalink": d.link(vid)}
        else:
            da = d.suchen(a.folge, text_instagram(t))
        if da:
            merken(a.folge, p, status="gepostet", id=da["id"], link=da["permalink"], zeit=d.fund_zeit,
                   sitzung=None, container=None, groesse=None, beginn=None, inhalt=None, versucht=None,
                   fehler=None, pruefen="noch nicht bestaetigt" if p == "youtube" else None)
            r = {"status": "war schon auf dem Kanal", "link": da["permalink"]}
            hinweis = d.nachsehen(a.folge, vid) if p == "youtube" else None
            if hinweis:
                r["hinweis"] = hinweis
            return r
        hinweis = d.posten(a.folge, video, t)
        r = {"status": "gepostet", "link": eintrag(a.folge, p).get("link")}
        for h in (hinweis, getattr(d, "hinweis", None)):
            if h:
                r["hinweis"] = (r.get("hinweis", "") + " " + h).strip()
        return r

    def sicher(p):
        """"fehler" heisst: diese Folge ist sicher nicht online. Sonst "unklar"."""
        try:
            return tun(p)
        except Unklar:
            raise
        except Exception as x:
            e = eintrag(a.folge, p)
            if not isinstance(x, Fehler) or e.get("status") == "gepostet" or e.get("sitzung") or e.get("versucht"):
                raise Unklar("%s: %s" % (type(x).__name__, x)) from None
            raise

    with sperre():
        return je_plattform(a.nur, sicher)


def b_tiktok(a):
    _, t, m = maengel(a.folge)
    if m:
        raise Fehler("; ".join(m))
    e = eintrag(a.folge, "tiktok")
    if e.get("status") == "gepostet":
        return {"status": "schon gepostet", "link": e.get("link")}, 0
    return {"status": "offen", "text": text_tiktok(t), "ki_label": t["ki_label"],
            "danach": "posten.py merken %s tiktok LINK" % a.folge}, 0


def b_merken(a):
    if not re.fullmatch(r"e\d{2,3}", a.folge) or not a.link.startswith("https://"):
        raise Fehler("So geht es: merken e01 tiktok https://...")
    with sperre():
        # Ohne id, die Zahlen kommen dann von dort, wo gepostet wurde.
        return merken(a.folge, a.plattform, status="gepostet", link=a.link, zeit=jetzt(), fehler=None,
                      pruefen=None, sitzung=None, container=None, versucht=None, beginn=None,
                      groesse=None, inhalt=None), 0


def b_vergessen(a):
    with sperre():
        noch_meine()
        alle = laden("gepostet.json")
        alt = alle.get(a.folge, {}).pop(a.plattform, None)
        if not alt:
            raise Fehler("Dazu ist nichts eingetragen")
        schreiben("gepostet.json", alle)
        return {"status": "vergessen", "war": {k: alt[k] for k in ("status", "link") if k in alt}}, 0


def b_status(a):
    aus = {}
    for f, e in sorted(laden("gepostet.json").items()):
        if f != "probe":
            aus[f] = {p: {k: v for k, v in x.items() if k in ("status", "link", "fehler", "pruefen")}
                      for p, x in e.items()}
    fertig = sorted(n[:-3] for n in os.listdir(FERTIG) if re.fullmatch(r"e\d+\.md", n))
    offen = {p: [f for f in fertig if aus.get(f, {}).get(p, {}).get("status") != "gepostet"]
             for p in PLATTFORMEN + ("tiktok",)}
    return {"folgen": aus, "noch_offen": offen}, 0


def b_zahlen(a):
    def tun(p):
        posts = gepostete(p)
        return DIENSTE[p]().zahlen(posts) if posts else {}
    return je_plattform(a.nur, tun)


def b_kommentare(a):
    schon = laden("antworten.json")

    def tun(p):
        return [k for k in DIENSTE[p]().kommentare(gepostete(p)) if p + ":" + k["id"] not in schon]
    return je_plattform(a.nur, tun)


def b_antworten(a):
    schluessel = a.plattform + ":" + a.id
    if not a.text.strip():
        raise Fehler("Leere Antwort")
    with sperre():
        schon = laden("antworten.json")
        if schluessel in schon and not schon[schluessel].get("id"):
            raise Fehler("Eine Antwort ging vielleicht schon raus, wurde aber nie bestaetigt. "
                         "Bitte beim Kommentar nachsehen, von hier kommt keine zweite.")
        if schluessel in schon:
            raise Fehler("Darauf wurde schon geantwortet: " + schon[schluessel]["text"])
        d = DIENSTE[a.plattform]()
        # Vorher eintragen: im Zweifel lieber keine als zwei Antworten.
        schon[schluessel] = {"text": a.text, "zeit": jetzt(), "id": None}
        schreiben("antworten.json", schon)
        try:
            schon[schluessel]["id"] = d.antworten(a.id, a.text)
        except Antwortfehler as e:
            # Instagram meldet 403 manchmal, obwohl es geklappt hat.
            if 400 <= e.code < 500 and not (a.plattform == "instagram" and e.code == 403):
                del schon[schluessel]
                schreiben("antworten.json", schon)
                raise
            raise Unklar("Antwort nicht bestaetigt: %s" % e)
        except (Netzfehler, ValueError, KeyError) as e:
            raise Unklar("Antwort nicht bestaetigt: %s" % e)
        schreiben("antworten.json", schon)
        return {"status": "beantwortet", "id": schon[schluessel]["id"]}, 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    u = p.add_subparsers(dest="befehl", required=True)
    for name in ("konto", "probe", "pruefen", "posten", "tiktok", "status", "zahlen", "kommentare"):
        s = u.add_parser(name)
        if name in ("pruefen", "posten", "tiktok"):
            s.add_argument("folge")
        if name in ("konto", "probe", "posten", "zahlen", "kommentare"):
            s.add_argument("--nur", nargs="+", choices=PLATTFORMEN, default=PLATTFORMEN)
        if name in ("probe", "posten"):
            s.add_argument("--video-url", help="Instagram holt das Video von dieser oeffentlichen Adresse")
        if name == "posten":
            s.add_argument("--trotzdem", action="store_true", help="Mindestabstand und Sperre fuer unklare Uploads uebergehen")
    s = u.add_parser("merken")
    s.add_argument("folge")
    s.add_argument("plattform", choices=PLATTFORMEN + ("tiktok",))
    s.add_argument("link")
    s = u.add_parser("vergessen")
    s.add_argument("folge")
    s.add_argument("plattform", choices=PLATTFORMEN + ("tiktok",))
    s = u.add_parser("antworten")
    s.add_argument("plattform", choices=PLATTFORMEN)
    s.add_argument("id")
    s.add_argument("text")
    a = p.parse_args()
    try:
        aus, code = globals()["b_" + a.befehl](a)
    except Unklar as e:
        aus, code = {"status": "unklar", "fehler": sauber(str(e))}, 2
    except Fehler as e:
        aus, code = {"status": "fehler", "fehler": sauber(str(e))}, 1
    except Exception as e:  # auch ein Programmfehler soll als JSON ankommen
        aus, code = {"status": "fehler", "fehler": sauber("%s: %s" % (type(e).__name__, e))}, 1
    print(json.dumps(aus, ensure_ascii=False, indent=1))
    sys.exit(code)


if __name__ == "__main__":
    main()
