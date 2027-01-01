#!/usr/bin/env python3
"""Tests fuer den YouTube-Teil von posten.py gegen ein nachgebautes YouTube.

  python3 test_youtube.py

Startet den echten Befehl als eigenen Prozess. Spricht nie mit dem echten YouTube.
"""
import json, os, re, shutil, socket, struct, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HIER = os.path.dirname(os.path.abspath(__file__))
WERKZEUG = os.environ.get("HUSH_TEST_POSTEN", os.path.join(HIER, "posten.py"))
GEHEIMNISSE = ("GEHEIM-client-secret", "GEHEIM-refresh", "GEHEIM-access", "GEHEIM-sitzung")
TITEL = "Rule 1: Never whistle after dark"
BASIS = ORDNER = None


def setUpModule():
    global ORDNER, BASIS
    ORDNER = tempfile.mkdtemp(prefix="hush-test-")
    BASIS = os.path.join(ORDNER, "basis.mp4")
    # Rauschen im Ton macht die Datei gross genug, um mitten im Upload abzubrechen.
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=navy:s=1080x1920:r=2:d=61",
                    "-f", "lavfi", "-i", "anoisesrc=r=48000:d=61", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", BASIS],
                   check=True)


def tearDownModule():
    shutil.rmtree(ORDNER, ignore_errors=True)


class Fake(ThreadingHTTPServer):
    """Haelt den Kanal. Sitzungen verhalten sich wie im Resumable-Protokoll."""
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Anfrage)
        self.basis = "http://127.0.0.1:%d" % self.server_port
        self.handle_name, self.login_code = "@rulesofhush", 200
        self.sitzungen, self.videos, self.geloescht, self.protokoll = {}, {}, [], []
        self.fehler = {}          # "PUT daten" -> Liste von Codes, einer je Anfrage
        self.abbruch_nach = []    # Bytes, nach denen die Leitung reisst, je Daten-PUT
        self.antwort_weg = 0      # so oft geht die Schlussantwort verloren
        self.antwort_muell = 0    # so oft kommt sie unlesbar an
        self.langsam = False      # haengt nach dem ersten Stueck, zum Abschiessen
        self.haengt = threading.Event()
        self.verborgen = False    # Kanal zeigt neue Videos noch nicht
        self.status_neu = {"uploadStatus": "processed"}
        self.sitzung_tot = False
        self.ohne_location = False
        self.halt = None          # Ereignis, auf das der naechste Sitzungsstart wartet
        self.threads, self.antworten, self.neue_antworten = [], {}, []
        self.antwort_code = None
        self.block_groessen = []

    def handle_error(self, *_):
        pass

    def video(self, vid, titel, tags=(), sicht="public", **status):
        self.videos[vid] = {"id": vid, "snippet": {"title": titel, "tags": list(tags)},
                            "status": dict({"uploadStatus": "processed", "privacyStatus": sicht}, **status),
                            "statistics": {"viewCount": "12", "likeCount": "3"}, "bytes": b""}

    def zaehle(self, was):
        return self.protokoll.count(was)


class Anfrage(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def antwort(self, code, daten=None, **kopf):
        b = daten if isinstance(daten, bytes) else json.dumps(daten).encode() if daten is not None else b""
        self.send_response(code)
        for k, v in kopf.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def weg(self):
        """Leitung hart kappen (RST), wie bei einem Netzausfall."""
        self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        self.close_connection = True
        self.connection.close()

    def stoerung(self, was):
        self.server.protokoll.append(was)
        codes = self.server.fehler.get(was)
        if codes:
            # Google schreibt so etwas nie, aber der Test soll merken, wenn es durchkaeme.
            self.antwort(codes.pop(0), {"error": {"message": "Echo %s %s" % (
                self.headers.get("Authorization"), self.path)}})
            return True
        return False

    def koerper(self):
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def angemeldet(self):
        if self.headers.get("Authorization") == "Bearer GEHEIM-access":
            return True
        self.antwort(401, {"error": {"message": "nicht angemeldet"}})
        return False

    def do_POST(self):
        s, u = self.server, urlparse(self.path)
        q, daten = parse_qs(u.query), self.koerper()
        if u.path == "/token":
            if self.stoerung("login"):
                return
            f = {k: v[0] for k, v in parse_qs(daten.decode()).items()}
            if s.login_code != 200:
                return self.antwort(s.login_code, {"error": "invalid_grant", "error_description":
                                                   "Token has been expired or revoked. " + f["refresh_token"]})
            assert f == {"client_id": "dummy-id", "client_secret": "GEHEIM-client-secret",
                         "refresh_token": "GEHEIM-refresh", "grant_type": "refresh_token"}, f
            return self.antwort(200, {"access_token": "GEHEIM-access", "expires_in": 3599})
        if not self.angemeldet():
            return
        if u.path == "/upload/youtube/v3/videos":
            if self.stoerung("sitzung"):
                return
            assert q == {"uploadType": ["resumable"], "part": ["snippet,status"]}, q
            assert self.headers["X-Upload-Content-Type"] == "video/mp4"
            if s.ohne_location:
                return self.antwort(200, b"")
            if s.halt:
                halt, s.halt = s.halt, None
                s.haengt.set()
                halt.wait(60)
            sid = "GEHEIM-sitzung-%d" % (len(s.sitzungen) + 1)
            s.sitzungen[sid] = {"meta": json.loads(daten), "bytes": bytearray(), "id": None,
                                "gesamt": int(self.headers["X-Upload-Content-Length"])}
            return self.antwort(200, b"", Location="%s/upload/youtube/v3/videos?uploadType=resumable&upload_id=%s"
                                % (s.basis, sid))
        if u.path == "/youtube/v3/comments":
            assert q == {"part": ["snippet"]}, q
            s.protokoll.append("antworten")
            if s.antwort_code == "weg":
                s.neue_antworten.append(json.loads(daten)["snippet"])
                return self.weg()
            if s.antwort_code:
                return self.antwort(s.antwort_code, {"error": {"message": "nein"}})
            s.neue_antworten.append(json.loads(daten)["snippet"])
            return self.antwort(200, {"id": "antwort1"})
        self.antwort(404, {"error": {"message": "unbekannt"}})

    def do_PUT(self):
        s, u = self.server, urlparse(self.path)
        if not self.angemeldet():
            return
        sid = parse_qs(u.query)["upload_id"][0]
        x = s.sitzungen.get(sid)
        n, bereich = int(self.headers["Content-Length"]), self.headers["Content-Range"]
        art = "PUT frage" if n == 0 else "PUT daten"
        if s.fehler.get(art) or s.sitzung_tot or not x:
            self.rfile.read(n)
            if self.stoerung(art):
                return
            return self.antwort(404, {"error": {"message": "Sitzung unbekannt " + sid}})
        s.protokoll.append(art)
        if n == 0:
            assert bereich == "bytes */%d" % x["gesamt"], bereich
            return self.stand(x)
        ab, bis, ges = map(int, re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", bereich).groups())
        assert (ab, bis, ges, n) == (len(x["bytes"]), x["gesamt"] - 1, x["gesamt"], bis - ab + 1), bereich
        grenze = s.abbruch_nach.pop(0) if s.abbruch_nach else None
        while n:
            stueck = self.rfile.read(min(n, 65536, grenze if grenze is not None else n))
            if not stueck:
                return
            x["bytes"] += stueck
            n -= len(stueck)
            if s.langsam:
                s.haengt.set()
                time.sleep(30)
                return
            if grenze is not None:
                grenze -= len(stueck)
                if grenze <= 0:
                    return self.weg()
        self.stand(x)

    def stand(self, x):
        s = self.server
        if len(x["bytes"]) < x["gesamt"]:
            kopf = {"Range": "bytes=0-%d" % (len(x["bytes"]) - 1)} if x["bytes"] else {}
            return self.antwort(308, b"", **kopf)
        if not x["id"]:
            x["id"] = "vid%d" % (len(s.videos) + 1)
            m = x["meta"]
            s.videos[x["id"]] = {"id": x["id"], "snippet": m["snippet"], "bytes": bytes(x["bytes"]),
                                 "status": dict(m["status"], **s.status_neu), "statistics": {}}
        if s.antwort_weg:
            s.antwort_weg -= 1
            return self.weg()
        if s.antwort_muell:
            s.antwort_muell -= 1
            return self.antwort(200, b"<html>")
        self.antwort(200, {"id": x["id"], "kind": "youtube#video"})

    def do_DELETE(self):
        s, u = self.server, urlparse(self.path)
        if self.angemeldet() and not self.stoerung("loeschen"):
            vid = parse_qs(u.query)["id"][0]
            s.geloescht.append(vid)
            code = 204 if s.videos.pop(vid, None) else 404
            self.antwort(code)

    def do_GET(self):
        s, u = self.server, urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        was = u.path.rsplit("/", 1)[1]
        if not self.angemeldet() or self.stoerung(was):
            return
        if was == "channels":
            return self.antwort(200, {"items": [{"id": "UChush", "snippet": {"customUrl": s.handle_name},
                                "contentDetails": {"relatedPlaylists": {"uploads": "UUhush"}}}]})
        if was == "playlistItems":
            assert q["playlistId"] == "UUhush" and int(q["maxResults"]) <= 50
            if not s.videos:
                return self.antwort(404, {"error": {"message": "playlistNotFound"}})
            return self.antwort(200, {"items": [] if s.verborgen else [
                {"contentDetails": {"videoId": v}} for v in list(s.videos)[::-1][:50]]})
        if was == "videos":
            ids = q["id"].split(",")
            s.block_groessen.append(len(ids))
            if len(ids) > 50:
                return self.antwort(400, {"error": {"message": "zu viele ids"}})
            teile = q["part"].split(",") + ["id"]
            return self.antwort(200, {"items": [{k: s.videos[i][k] for k in teile}
                                                for i in ids if i in s.videos]})
        if was == "reports":
            assert q["ids"] == "channel==MINE" and q["dimensions"] == "video", q
            ids = q["filters"].split("==")[1].split(",")
            return self.antwort(200, {"rows": [[i, 10, 42, 70.5] for i in ids]})
        if was == "commentThreads":
            assert q["allThreadsRelatedToChannelId"] == "UChush" and int(q["maxResults"]) <= 100
            return self.antwort(200, {"items": s.threads})
        if was == "comments":
            return self.antwort(200, {"items": s.antworten.get(q["parentId"], [])})
        self.antwort(404, {"error": {"message": "unbekannt"}})


def kommentar(kid, autor, text, roh=True):
    s = {"authorDisplayName": autor, "authorChannelId": {"value": autor}, "textDisplay": text,
         "publishedAt": "2026-12-30T10:00:00Z"}
    if roh:
        s["textOriginal"] = text
    return {"id": kid, "snippet": s}


def thread(oben, antworten=(), anzahl=None):
    t = {"id": oben["id"], "snippet": {"topLevelComment": oben, "videoId": "vid1",
                                       "totalReplyCount": len(antworten) if anzahl is None else anzahl}}
    if antworten:
        t["replies"] = {"comments": list(antworten)}
    return t


class YouTubeTest(unittest.TestCase):
    def setUp(self):
        self.ordner = tempfile.mkdtemp(dir=ORDNER)
        self.fertig, self.stand = os.path.join(self.ordner, "fertig"), os.path.join(self.ordner, "stand")
        os.mkdir(self.fertig)
        for f in ("e01", "e02"):
            self.folge(f, TITEL if f == "e01" else "Rule 2: Close the curtains")
        self.fake = Fake()
        threading.Thread(target=self.fake.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.addCleanup(self.fake.server_close)
        self.addCleanup(self.fake.shutdown)
        self.ausgaben = ""

    def folge(self, name, titel):
        pfad = os.path.join(self.fertig, name)
        os.link(BASIS, pfad + ".mp4")
        with open(pfad + ".md", "w") as f:
            f.write("fertig")
        with open(pfad + ".post.json", "w") as f:
            json.dump({"titel": titel, "beschreibung": "Gus läuft heim.", "ki_label": True,
                       "hashtags": ["#shorts", "rules"]}, f)

    def starten(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("HUSH_", "YT_", "IG_"))}
        b = self.fake.basis
        env.update(HUSH_YT_API=b, HUSH_YT_LOGIN=b + "/token", HUSH_YT_ZAHLEN_API=b, HUSH_FERTIG=self.fertig,
                   HUSH_STAND=self.stand, HUSH_WARTEN="0", YT_CLIENT_ID="dummy-id",
                   YT_CLIENT_SECRET="GEHEIM-client-secret", YT_REFRESH_TOKEN="GEHEIM-refresh",
                   no_proxy="127.0.0.1,localhost", NO_PROXY="127.0.0.1,localhost",
                   PYTHONDONTWRITEBYTECODE="1")
        return subprocess.Popen([sys.executable, WERKZEUG] + list(args), env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def lauf(self, *args, code=0):
        """Startet den Befehl, prueft Ausgang, sauberes JSON und dass nichts Geheimes drinsteht."""
        p = self.starten(*args)
        aus, err = p.communicate(timeout=120)
        for g in GEHEIMNISSE:
            self.assertNotIn(g, aus + err)
        self.assertEqual(err, "")
        self.assertEqual(p.returncode, code, aus)
        return json.loads(aus)

    def posten(self, folge="e01", code=0, *mehr):
        return self.lauf("posten", folge, "--nur", "youtube", *mehr, code=code)["youtube"]

    def gemerkt(self, folge="e01"):
        with open(os.path.join(self.stand, "gepostet.json")) as f:
            return json.load(f)[folge]["youtube"]

    def setzen(self, folge, **neu):
        os.makedirs(self.stand, exist_ok=True)
        pfad = os.path.join(self.stand, "gepostet.json")
        alle = {}
        if os.path.exists(pfad):
            with open(pfad) as f:
                alle = json.load(f)
        alle.setdefault(folge, {}).setdefault("youtube", {}).update(neu)
        with open(pfad, "w") as f:
            json.dump(alle, f)

    def genau_eins(self):
        """Ein Video auf dem Kanal, Byte fuer Byte die Datei, und so gemerkt."""
        self.assertEqual(len(self.fake.videos), 1)
        v = next(iter(self.fake.videos.values()))
        with open(BASIS, "rb") as f:
            self.assertTrue(v["bytes"] == f.read(), "Bytes weichen ab")
        e = self.gemerkt()
        self.assertEqual((e["status"], e["id"]), ("gepostet", v["id"]))
        self.assertNotIn("sitzung", e)
        self.assertFalse(os.path.exists(os.path.join(self.stand, "laeuft.sperre")))
        return v

    # ---- Posten

    def test_normal_und_zweiter_lauf(self):
        r = self.posten()
        self.assertEqual(r, {"status": "gepostet", "link": "https://www.youtube.com/shorts/vid1"})
        v = self.genau_eins()
        meta = self.fake.sitzungen["GEHEIM-sitzung-1"]["meta"]
        self.assertEqual(meta["snippet"], {
            "title": TITEL, "description": "Gus läuft heim.\n\n#shorts #rules",
            "tags": ["rulesofhush-e01", "shorts", "rules"], "categoryId": "24",
            "defaultLanguage": "en", "defaultAudioLanguage": "en"})
        self.assertEqual(meta["status"], {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                                          "containsSyntheticMedia": True})
        self.assertEqual(v["status"]["privacyStatus"], "public")
        self.assertEqual(self.posten()["status"], "schon gepostet")
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    def test_leitung_reisst_und_macht_weiter(self):
        self.fake.abbruch_nach = [300_000, 200_000]
        self.assertEqual(self.posten()["status"], "gepostet")
        self.genau_eins()
        self.assertEqual((self.fake.zaehle("sitzung"), self.fake.zaehle("PUT daten")), (1, 3))

    def test_schlussantwort_verloren(self):
        self.fake.antwort_weg = 1
        self.assertEqual(self.posten()["status"], "gepostet")
        self.genau_eins()
        self.assertEqual(self.fake.zaehle("PUT daten"), 1)

    def test_schlussantwort_unlesbar(self):
        self.fake.antwort_muell = 1
        self.assertEqual(self.posten()["status"], "gepostet")
        self.genau_eins()

    def test_schlussantwort_bleibt_weg_dann_neuer_lauf(self):
        self.fake.antwort_weg, self.fake.verborgen = 99, True
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.fake.antwort_weg = 0
        self.assertEqual(self.posten()["status"], "gepostet")
        self.genau_eins()

    def test_503(self):
        self.fake.fehler = {"PUT daten": [503, 500], "PUT frage": [503], "channels": [503], "videos": [503]}
        self.assertEqual(self.posten()["status"], "gepostet")
        self.genau_eins()

    def test_503_dauerhaft_dann_neuer_lauf(self):
        self.fake.fehler = {"PUT daten": [503] * 6}
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.posten()
        self.genau_eins()
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    def test_503_beim_anlegen(self):
        self.fake.fehler = {"sitzung": [503]}
        self.assertEqual(self.posten(code=1)["status"], "fehler")
        self.posten()
        self.genau_eins()

    def test_keine_upload_adresse(self):
        self.fake.ohne_location = True
        self.assertIn("nichts gepostet", self.posten(code=1)["fehler"])

    def test_abgeschossen_dann_neuer_lauf(self):
        self.fake.langsam = True
        p = self.starten("posten", "e01", "--nur", "youtube")
        self.assertTrue(self.fake.haengt.wait(60))
        p.kill()
        p.communicate()
        self.fake.langsam = False
        # Die Sperre bleibt liegen und haelt den naechsten Lauf auf, bis sie jemand loescht.
        r = self.lauf("posten", "e01", "--nur", "youtube", code=2)
        self.assertIn("laeuft.sperre", r["fehler"])
        os.remove(os.path.join(self.stand, "laeuft.sperre"))
        self.posten()
        self.genau_eins()
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    def test_anmeldung_laeuft_mitten_im_upload_ab(self):
        """Video ist oben, die Bestaetigung ging verloren, dann 401: nie neu hochladen."""
        self.fake.antwort_weg, self.fake.verborgen = 1, True
        self.fake.fehler = {}
        alt = self.fake.fehler
        # Erste Frage normal, zweite (nach verlorener Antwort) bekommt 401.
        original = Anfrage.stand

        def stand(h, x):
            original(h, x)
            if x["id"] and not alt.get("fertig"):
                alt["fertig"] = True
                alt["PUT frage"] = [401]
        Anfrage.stand = stand
        self.addCleanup(setattr, Anfrage, "stand", original)
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.posten()
        self.genau_eins()
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    # ---- Sitzung weg

    def sitzung_weg(self, alter):
        self.setzen("e01", status="laeuft", groesse=os.path.getsize(BASIS), beginn=int(time.time()) - alter,
                    sitzung=self.fake.basis + "/upload/youtube/v3/videos?upload_id=GEHEIM-sitzung-weg")

    def test_404_video_auf_dem_kanal(self):
        # Erst nach dem ersten Blick auf den Kanal sichtbar, damit wirklich der 404-Weg laeuft.
        self.sitzung_weg(60)
        self.fake.video("fremd", "Etwas anderes")
        original = Anfrage.do_PUT

        def do_PUT(h):
            h.server.video("vidneu", "anderer Titel", ["rulesofhush-e01"])
            original(h)
        Anfrage.do_PUT = do_PUT
        self.addCleanup(setattr, Anfrage, "do_PUT", original)
        self.assertEqual(self.posten()["link"], "https://www.youtube.com/shorts/vidneu")
        self.assertEqual((self.fake.zaehle("sitzung"), self.fake.zaehle("PUT frage")), (0, 1))

    def test_404_frisch(self):
        self.sitzung_weg(60)
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertIn("sitzung", self.gemerkt())
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    def test_404_alt(self):
        self.sitzung_weg(7200)
        self.assertEqual(self.posten(code=1)["status"], "fehler")
        self.assertEqual(self.fake.zaehle("sitzung"), 0)
        self.posten()
        self.genau_eins()

    def test_404_und_kanal_nicht_lesbar(self):
        self.sitzung_weg(7200)
        # Erster Blick (vor dem Upload) klappt, der zweite nicht.
        original = Anfrage.do_PUT

        def do_PUT(h):
            h.server.fehler["playlistItems"] = [503] * 4
            original(h)
        Anfrage.do_PUT = do_PUT
        self.addCleanup(setattr, Anfrage, "do_PUT", original)
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertIn("sitzung", self.gemerkt())

    def test_alte_sitzung_nach_neuem_versuch_gilt_als_frisch(self):
        """Sitzung ist Stunden alt, aber gerade erst flossen Daten: nicht als abgelaufen werten."""
        self.fake.fehler = {"PUT daten": [503] * 6}
        self.posten(code=2)
        self.setzen("e01", beginn=int(time.time()) - 7200)
        self.fake.antwort_weg, self.fake.verborgen = 1, True
        original = Anfrage.weg

        def weg(h):
            h.server.sitzung_tot = True
            original(h)
        Anfrage.weg = weg
        self.addCleanup(setattr, Anfrage, "weg", original)
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual(len(self.fake.videos), 1)
        self.fake.verborgen = False
        self.posten()
        self.genau_eins()

    def test_video_ausgetauscht(self):
        self.sitzung_weg(60)
        self.setzen("e01", groesse=1)
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    # ---- Riegel davor

    def test_falscher_kanal(self):
        self.fake.handle_name = "@jemandanders"
        for befehl in (["posten", "e01"], ["probe"], ["konto"]):
            r = self.lauf(*befehl, "--nur", "youtube", code=1)["youtube"]
            self.assertIn("Falscher YouTube-Kanal", r["fehler"])
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    def test_anmeldung(self):
        self.assertEqual(self.lauf("konto", "--nur", "youtube")["youtube"],
                         {"status": "ok", "konto": "@rulesofhush"})
        self.fake.login_code = 400
        self.assertIn("anmelden.bat", self.posten(code=1)["fehler"])
        self.fake.login_code = 503
        self.assertNotIn("anmelden.bat", self.posten(code=1)["fehler"])
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    def test_schon_auf_dem_kanal(self):
        self.fake.video("alt1", TITEL)
        r = self.posten()
        self.assertEqual(r, {"status": "war schon auf dem Kanal", "link": "https://www.youtube.com/shorts/alt1"})
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    def test_schon_auf_dem_kanal_aber_privat_oder_abgelehnt(self):
        self.fake.video("alt1", TITEL, sicht="private")
        self.assertIn("private", self.posten(code=2)["fehler"])
        self.assertIn("private", self.posten(code=2)["fehler"])  # bleibt kein stiller Erfolg
        self.fake.videos["alt1"]["status"]["privacyStatus"] = "public"
        self.assertEqual(self.posten()["status"], "schon gepostet")
        self.assertNotIn("pruefen", self.gemerkt())
        self.fake.videos.clear()
        self.fake.video("alt2", "Rule 2: Close the curtains", uploadStatus="rejected", rejectionReason="duplicate")
        self.assertIn("duplicate", self.posten("e02", 1, "--trotzdem")["fehler"])
        self.assertEqual(self.gemerkt("e02")["status"], "abgelehnt")
        self.assertEqual(self.fake.zaehle("sitzung"), 0)

    def test_mindestabstand(self):
        self.posten()
        self.assertIn("Mindestens 10 Stunden", self.posten("e02", 1)["fehler"])
        self.setzen("e01", zeit=int(time.time()) - 9 * 3600)
        self.assertIn("Mindestens 10 Stunden", self.posten("e02", 1)["fehler"])
        self.assertEqual(self.fake.zaehle("sitzung"), 1)
        self.setzen("e01", zeit=int(time.time()) - 11 * 3600)
        self.assertEqual(self.posten("e02")["status"], "gepostet")
        self.assertEqual(len(self.fake.videos), 2)

    def test_unklarer_upload_haelt_laenger_auf(self):
        self.posten()
        self.setzen("e01", status="unklar", versucht=int(time.time()) - 12 * 3600)
        self.assertIn("noch unklar", self.posten("e02", 1)["fehler"])
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    def test_abgelehnt(self):
        self.fake.status_neu = {"uploadStatus": "rejected", "rejectionReason": "duplicate"}
        self.assertIn("duplicate", self.posten(code=1)["fehler"])
        self.assertIn("duplicate", self.posten(code=1)["fehler"])
        self.assertEqual(self.fake.zaehle("sitzung"), 1)

    def test_verarbeitung_dauert(self):
        self.fake.status_neu = {"uploadStatus": "uploaded"}
        self.assertIn("verarbeitet", self.posten()["hinweis"])

    def test_sperre(self):
        os.makedirs(self.stand)
        pfad = os.path.join(self.stand, "laeuft.sperre")
        open(pfad, "w").close()
        for befehl in (["posten", "e01", "--nur", "youtube"], ["probe", "--nur", "youtube"],
                       ["antworten", "youtube", "k1", "Hi"]):
            self.assertEqual(self.lauf(*befehl, code=2)["status"], "unklar")
        self.assertTrue(os.path.exists(pfad))
        self.assertEqual(self.fake.protokoll, [])

    def test_eingefrorener_lauf_postet_nicht_doppelt(self):
        weiter = self.fake.halt = threading.Event()
        a = self.starten("posten", "e01", "--nur", "youtube")
        self.assertTrue(self.fake.haengt.wait(60))
        pfad = os.path.join(self.stand, "laeuft.sperre")
        os.utime(pfad, (1, 1))
        self.assertEqual(self.posten()["status"], "gepostet")
        weiter.set()
        aus, _ = a.communicate(timeout=60)
        self.assertEqual((a.returncode, json.loads(aus)["youtube"]["status"]), (2, "unklar"))
        self.genau_eins()

    def test_alte_sperre_nur_einer_uebernimmt(self):
        for _ in range(3):
            shutil.rmtree(self.stand, ignore_errors=True)
            os.makedirs(self.stand)
            self.fake.videos.clear()
            pfad = os.path.join(self.stand, "laeuft.sperre")
            open(pfad, "w").close()
            os.utime(pfad, (1, 1))
            laeufe = [self.starten("posten", "e01", "--nur", "youtube") for _ in range(3)]
            for p in laeufe:
                p.communicate(timeout=60)
            self.assertIn(0, [p.returncode for p in laeufe])
            self.genau_eins()

    def test_spaeter_abgelehnt(self):
        self.fake.status_neu = {"uploadStatus": "uploaded"}
        self.posten()
        self.fake.videos["vid1"]["status"].update(uploadStatus="rejected", rejectionReason="duplicate")
        self.assertIn("duplicate", self.posten(code=1)["fehler"])
        self.assertEqual(self.gemerkt()["status"], "abgelehnt")

    def abgebrochen(self):
        self.fake.langsam = True
        p = self.starten("posten", "e01", "--nur", "youtube")
        self.assertTrue(self.fake.haengt.wait(60))
        p.kill()
        p.communicate()
        self.fake.langsam = False
        os.remove(os.path.join(self.stand, "laeuft.sperre"))

    def test_text_oder_video_nach_abbruch_geaendert(self):
        self.abgebrochen()
        pfad = os.path.join(self.fertig, "e01.mp4")
        with open(pfad, "rb") as f:
            neu = f.read() + b"\0\0\0\x08free"
        os.remove(pfad)
        with open(pfad, "wb") as f:
            f.write(neu)
        texte = os.path.join(self.fertig, "e01.post.json")
        with open(texte) as f:
            t = json.load(f)
        with open(texte, "w") as f:
            json.dump(dict(t, titel="Neu", ki_label=False), f)
        self.assertEqual(self.posten()["status"], "gepostet")
        v, = self.fake.videos.values()
        self.assertEqual((v["snippet"]["title"], v["status"]["containsSyntheticMedia"]), ("Neu", False))
        self.assertTrue(v["bytes"] == neu)

    def test_offene_folge_haelt_die_naechste_auf(self):
        self.abgebrochen()
        self.assertIn("e01 ist noch unklar", self.posten("e02", 1)["fehler"])

    def test_statusabfrage_unlesbar_ist_kein_fehler(self):
        self.setzen("e01", status="laeuft", sitzung=self.fake.basis + "/x?upload_id=weg", beginn=int(time.time()))
        self.fake.login_code = 400
        self.assertEqual(self.posten(code=2)["status"], "unklar")

    def test_kanal_ohne_namen(self):
        self.fake.handle_name = ""
        self.assertIn("Falscher", self.posten(code=1)["fehler"])

    def test_vergessen(self):
        self.setzen("e01", status="abgelehnt", fehler="x")
        self.lauf("vergessen", "e01", "youtube")
        self.assertEqual(self.posten()["status"], "gepostet")
        self.lauf("vergessen", "e02", "youtube", code=1)

    def test_gedaechtnis_kaputt(self):
        os.makedirs(self.stand)
        with open(os.path.join(self.stand, "gepostet.json"), "w") as f:
            f.write("{halb")
        self.assertIn("kaputt", self.posten(code=1)["fehler"])
        self.assertEqual(self.fake.protokoll, [])

    # ---- Probe

    def test_probe(self):
        self.fake.video("alt1", TITEL)
        r = self.lauf("probe", "--nur", "youtube")["youtube"]
        self.assertIn("(private)", r["ergebnis"])
        self.assertEqual(self.fake.sitzungen["GEHEIM-sitzung-1"]["meta"]["status"]["privacyStatus"], "private")
        self.assertEqual(self.fake.geloescht, ["vid2"])
        self.assertEqual(list(self.fake.videos), ["alt1"])
        # Die Probe zaehlt nicht als Folge des Tages.
        self.assertEqual(self.posten("e02")["status"], "gepostet")

    def test_probe_loeschen_klappt_nicht(self):
        self.fake.fehler = {"loeschen": [403]}
        r = self.lauf("probe", "--nur", "youtube", code=1)["youtube"]
        self.assertIn("shorts/vid1", r["fehler"])

    # ---- Zahlen und Kommentare

    def test_zahlen(self):
        for i in range(1, 61):
            self.setzen("e%02d" % i, status="gepostet", id="v%d" % i)
            self.fake.video("v%d" % i, "x")
        r = self.lauf("zahlen", "--nur", "youtube")["youtube"]
        self.assertEqual(len(r), 60)
        self.assertEqual(r["e60"], {"aufrufe": 12, "likes": 3, "kommentare": 0, "sichtbar": "public",
                                    "sehdauer_s": 42, "sehdauer_prozent": 70.5})
        self.assertEqual(self.fake.block_groessen, [50, 10])

    def test_zahlen_ohne_sehdauer(self):
        self.setzen("e01", status="gepostet", id="v1")
        self.fake.video("v1", "x")
        self.fake.fehler = {"reports": [403]}
        r = self.lauf("zahlen", "--nur", "youtube")["youtube"]
        self.assertEqual(r["e01"]["aufrufe"], 12)
        self.assertIn("Sehdauer nicht lesbar", r["hinweis"])

    def test_kommentare(self):
        ich = "UChush"
        fuenf = [kommentar("k4.%d" % i, "fan%d" % i, "ja") for i in range(5)]
        self.fake.antworten = {"k4": fuenf + [kommentar("k4.9", ich, "Danke")]}
        self.fake.threads = [
            thread(kommentar("k1", "fan", "Was ist hinter der Tuer?", roh=False)),
            thread(kommentar("k2", "fan", "Cool"), [kommentar("k2.1", ich, "Danke")]),
            thread(kommentar("k3", ich, "Welche Regel fehlt?")),
            thread(kommentar("k4", "fan", "Lang"), fuenf, anzahl=6)]
        r = self.lauf("kommentare", "--nur", "youtube")["youtube"]
        self.assertEqual([(k["id"], k["text"], k["von"]) for k in r],
                         [("k1", "Was ist hinter der Tuer?", "fan")])

    def test_antworten_nur_einmal(self):
        self.fake.threads = [thread(kommentar("k1", "fan", "Hi"))]
        self.assertEqual(self.lauf("antworten", "youtube", "k1", "Pssst")["status"], "beantwortet")
        self.assertIn("schon geantwortet", self.lauf("antworten", "youtube", "k1", "Pssst", code=1)["fehler"])
        self.assertEqual(self.fake.neue_antworten, [{"parentId": "k1", "textOriginal": "Pssst"}])
        self.assertEqual(self.lauf("kommentare", "--nur", "youtube")["youtube"], [])

    def test_antworten_unklar(self):
        self.fake.antwort_code = "weg"
        self.assertEqual(self.lauf("antworten", "youtube", "k1", "Pssst", code=2)["status"], "unklar")
        self.fake.antwort_code = None
        self.assertIn("nie bestaetigt", self.lauf("antworten", "youtube", "k1", "Pssst", code=1)["fehler"])
        self.assertEqual(len(self.fake.neue_antworten), 1)

    def test_antworten_abgelehnt_darf_nochmal(self):
        self.fake.antwort_code = 403
        self.lauf("antworten", "youtube", "k1", "Pssst", code=1)
        self.fake.antwort_code = None
        self.lauf("antworten", "youtube", "k1", "Pssst")
        self.assertEqual(len(self.fake.neue_antworten), 1)


if __name__ == "__main__":
    unittest.main()
