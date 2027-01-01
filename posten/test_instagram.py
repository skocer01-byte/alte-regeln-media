#!/usr/bin/env python3
"""Tests fuer den Instagram-Teil von posten.py: python3 test_instagram.py

Startet ein nachgebautes Instagram auf 127.0.0.1 und ruft das echte Programm auf.
Kein Kontakt nach draussen, es wird nie etwas gepostet.
"""
import json, os, shutil, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

HIER = os.path.dirname(os.path.abspath(__file__))
TOKEN, NEU, TOKEN2 = "IGstartTOKEN111", "IGverlaengertTOKEN222", "IGandererTOKEN333"
UNIFIED = "EAAunifiedTOKEN444"
TEXTE = {"titel": "Rule 1", "beschreibung": "Never whistle at night. Größe & 100% + ☾",
         "hashtags": ["folklore", "#rules"], "ki_label": True}
CAPTION = TEXTE["beschreibung"] + "\n\n#folklore #rules"


class Fake:
    """Zustand des nachgebauten Instagram."""

    def __init__(self):
        self.anfragen = []        # (methode, pfad, parameter)
        self.container = {}       # id -> dict(status, p, daten)
        self.medien = {}          # id -> caption
        self.konto = "rulesofhush"
        self.zugewiesen = None    # Konten beim Unified Login, None: nur self.konto
        self.ohne_insights = False
        self.verlaengern = True
        self.publish = "ok"       # ok, verloren, abgelehnt, 403_aber_raus, kaputt
        self.upload = 200
        self.nach_upload = "FINISHED"
        self.status_kaputt = False   # Status nach dem Veroeffentlichen nicht lesbar
        self.status_haengt = threading.Event()
        self.me_liste = False
        self.video = b""
        self.kommentare = {}
        self.antworten = []
        self.antwort_modus = "ok"

    def zahl(self, ende):
        return sum(1 for m, p, _ in self.anfragen if m == "POST" and p.endswith(ende))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def raus(self, code, d, laenge=None):
        b = d if isinstance(d, bytes) else json.dumps(d).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(b) if laenge is None else laenge))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(b)

    def fehler(self, code, tok, text="kaputt"):
        # Echte Fehlertexte koennen den Token enthalten.
        self.raus(code, {"error": {"message": "%s, token %s" % (text, tok), "code": 100}})

    def do_HEAD(self):
        self.raus(200, self.server.f.video)

    def do_GET(self):
        f, u = self.server.f, urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        tok = q.get("access_token", "")
        f.anfragen.append(("GET", u.path, q))
        if u.path == "/refresh_access_token":
            if q.get("grant_type") != "ig_refresh_token" or not f.verlaengern:
                return self.fehler(400, tok, "zu jung")
            return self.raus(200, {"access_token": NEU, "token_type": "bearer", "expires_in": 5183944})
        teile = u.path.strip("/").split("/")[1:]  # ohne Version
        if tok not in (TOKEN, NEU, TOKEN2, UNIFIED):
            return self.fehler(401, tok)
        if teile == ["me", "assigned_instagram_accounts"] and tok == UNIFIED:
            namen = [f.konto] if f.zugewiesen is None else f.zugewiesen
            return self.raus(200, {"data": [{"id": "777" if n == f.konto else "9", "username": n} for n in namen]})
        if teile == ["me"]:
            ich = {"user_id": "777", "username": f.konto}
            return self.raus(200, {"data": [ich]} if f.me_liste else ich)
        if teile == ["777", "media"]:
            return self.raus(200, {"data": [{"id": i, "caption": c, "permalink": "https://ig/" + i}
                                            for i, c in f.medien.items()]})
        if teile[0] in f.container:
            if f.status_haengt.is_set():
                time.sleep(30)
                return  # das Programm wurde inzwischen abgeschossen
            c = f.container[teile[0]]
            if f.status_kaputt and f.zahl("/media_publish") or c["status"] == "WEG":
                return self.fehler(400, tok, "gibt es nicht")
            return self.raus(200, {"id": teile[0], "status_code": c["status"], "status": "Stand"})
        if teile[0] in f.medien and len(teile) == 1:
            return self.raus(200, {"id": teile[0], "permalink": "https://ig/" + teile[0],
                                   "like_count": 4, "comments_count": 2})
        if teile[0] in f.medien and teile[1] == "insights":
            if f.ohne_insights:
                return self.fehler(400, tok, "(#10) Application does not have permission")
            werte = {"views": 1000, "reach": 800, "likes": 7, "ig_reels_avg_watch_time": 31250}
            return self.raus(200, {"data": [{"name": n, "period": "lifetime", "values": [{"value": w}]}
                                            for n, w in werte.items()]})
        if teile[0] in f.medien and teile[1] == "comments":
            alle = f.kommentare.get(teile[0], [])
            ab = int(q.get("after", 0))
            r = {"data": alle[ab:ab + 2]}
            if ab + 2 < len(alle):
                r["paging"] = {"cursors": {"after": str(ab + 2)}, "next": "https://x/?access_token=" + tok}
            return self.raus(200, r)
        self.fehler(404, tok, "unbekannt")

    def do_POST(self):
        f, u = self.server.f, urlsplit(self.path)
        roh = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if u.path.startswith("/rupload/"):
            f.anfragen.append(("POST", u.path, {k.lower(): v for k, v in self.headers.items()}))
            tok = self.headers["Authorization"].split()[-1]
            if f.upload != 200:
                return self.fehler(f.upload, tok, "unauthorized user request")
            c = f.container[u.path.split("/")[-1]]
            c["daten"], c["status"] = roh, f.nach_upload
            return self.raus(200, {"success": True})
        p = {k: v[0] for k, v in parse_qs(roh.decode()).items()}
        tok = p.pop("access_token", "")
        f.anfragen.append(("POST", u.path, p))
        if tok not in (TOKEN, NEU, TOKEN2, UNIFIED):
            return self.fehler(401, tok)
        teile = u.path.strip("/").split("/")[1:]
        if teile == ["777", "media"]:
            cid = "c%d" % (len(f.container) + 1)
            f.container[cid] = {"status": "IN_PROGRESS", "p": p}
            if "video_url" in p:
                f.container[cid]["status"] = f.nach_upload
                return self.raus(200, {"id": cid})
            return self.raus(200, {"id": cid, "uri": self.server.basis + "/rupload/v26.0/" + cid})
        if teile == ["777", "media_publish"]:
            c = f.container[p["creation_id"]]
            if f.publish == "abgelehnt" or c["status"] != "FINISHED":
                return self.fehler(500, tok)
            mid = "m%d" % (len(f.medien) + 1)
            f.medien[mid] = c["p"]["caption"]
            if f.publish == "403_aber_raus":  # Status bleibt dabei auf FINISHED
                return self.fehler(403, tok)
            c["status"] = "PUBLISHED"
            if f.publish == "verloren":
                return self.raus(200, b"", 50)  # Leitung reisst mitten in der Antwort
            if f.publish == "kaputt":
                return self.raus(200, b"<html>")
            return self.raus(200, {"id": mid})
        if teile[1:] == ["replies"]:
            f.antworten.append((teile[0], p["message"]))
            if f.antwort_modus != "ok":
                return self.fehler(int(f.antwort_modus), tok)
            return self.raus(200, {"id": "a1"})
        self.fehler(404, tok, "unbekannt")


class InstagramTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wurzel = tempfile.mkdtemp()
        cls.clip = os.path.join(cls.wurzel, "clip.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1080x1920:r=1:d=61",
                        "-f", "lavfi", "-i", "sine=r=48000:d=61", "-c:v", "libx264", "-preset", "ultrafast",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "32k", "-movflags", "+faststart",
                        cls.clip], check=True)
        with open(cls.clip, "rb") as f:
            cls.bytes = f.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.wurzel)

    def setUp(self):
        self.f = Fake()
        self.f.video = self.bytes
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.server.block_on_close = False
        self.server.f = self.f
        self.server.basis = "http://127.0.0.1:%d" % self.server.server_port
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.ordner = tempfile.mkdtemp(dir=self.wurzel)
        self.fertig, self.stand = os.path.join(self.ordner, "fertig"), os.path.join(self.ordner, "stand")
        os.makedirs(self.fertig)
        os.link(self.clip, os.path.join(self.fertig, "e01.mp4"))
        open(os.path.join(self.fertig, "e01.md"), "w").close()
        self.texte(TEXTE)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("HUSH_", "IG_", "YT_")) and k.lower() != "http_proxy"}
        self.env.update(HUSH_IG_API=self.server.basis, HUSH_IG_UPLOAD=self.server.basis + "/rupload/",
                        HUSH_FB_API=self.server.basis, HUSH_IG_VIDEO=self.server.basis, HUSH_YT_API="http://127.0.0.1:9",
                        HUSH_YT_LOGIN="http://127.0.0.1:9", HUSH_FERTIG=self.fertig,
                        HUSH_STAND=self.stand, HUSH_WARTEN="0", IG_TOKEN=TOKEN,
                        PYTHONDONTWRITEBYTECODE="1", no_proxy="127.0.0.1,localhost",
                        NO_PROXY="127.0.0.1,localhost")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    # ---- Hilfen

    def texte(self, t):
        with open(os.path.join(self.fertig, "e01.post.json"), "w", encoding="utf-8") as f:
            json.dump(t, f)

    def lauf(self, *args, code=0):
        r = subprocess.run([sys.executable, os.path.join(HIER, "posten.py"), *args],
                           env=self.env, capture_output=True, text=True, timeout=120)
        for t in (TOKEN, NEU, TOKEN2, UNIFIED):
            self.assertNotIn(t, r.stdout + r.stderr)
        self.assertEqual(r.stderr, "")
        self.assertEqual(r.returncode, code, r.stdout)
        return json.loads(r.stdout)

    def posten(self, *mehr, code=0):
        return self.lauf("posten", "e01", "--nur", "instagram", *mehr, code=code)["instagram"]

    def eintrag(self):
        with open(os.path.join(self.stand, "gepostet.json"), encoding="utf-8") as f:
            return json.load(f)["e01"]["instagram"]

    def setze(self, **e):
        os.makedirs(self.stand, exist_ok=True)
        with open(os.path.join(self.stand, "gepostet.json"), "w", encoding="utf-8") as f:
            json.dump({"e01": {"instagram": e}}, f)

    def haengender_rest(self):
        """Veroeffentlichen scheitert, der Entwurf bleibt FINISHED liegen."""
        self.f.publish = "abgelehnt"
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.f.publish = "ok"
        self.assertEqual(self.eintrag()["container"], "c1")
        self.assertEqual(self.f.medien, {})

    # ---- Posten

    def test_alles_gut_und_zweiter_lauf(self):
        r = self.posten()
        self.assertEqual((r["status"], r["link"]), ("gepostet", "https://ig/m1"))
        c = self.f.container["c1"]
        self.assertEqual(c["daten"], self.bytes)
        self.assertEqual(c["p"], {"media_type": "REELS", "upload_type": "resumable", "caption": CAPTION,
                                  "share_to_feed": "true", "is_ai_generated": "true"})
        kopf = next(q for m, p, q in self.f.anfragen if p.startswith("/rupload/"))
        self.assertEqual((kopf["offset"], kopf["file_size"]), ("0", str(len(self.bytes))))
        self.assertEqual(set(self.eintrag()), {"status", "id", "link", "zeit"})
        vorher = len(self.f.anfragen)
        self.assertEqual(self.posten()["status"], "schon gepostet")
        self.assertEqual(len(self.f.anfragen), vorher)

    def test_ohne_ki_label_und_konto_als_liste(self):
        self.f.me_liste = True
        self.texte(dict(TEXTE, ki_label=False))
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertNotIn("is_ai_generated", self.f.container["c1"]["p"])

    def test_antwort_verloren_aber_raus(self):
        for modus in ("verloren", "kaputt", "403_aber_raus"):
            with self.subTest(modus):
                self.f.__init__()
                shutil.rmtree(self.stand, ignore_errors=True)
                self.f.publish = modus
                r = self.posten()
                self.assertEqual((r["status"], r["link"]), ("gepostet", "https://ig/m1"))
                self.assertEqual(self.posten()["status"], "schon gepostet")
                self.assertEqual(self.f.zahl("/media_publish"), 1)

    def test_antwort_verloren_und_status_nicht_lesbar(self):
        self.f.publish, self.f.status_kaputt = "verloren", True
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual(self.posten()["status"], "war schon auf dem Kanal")
        self.assertEqual(len(self.f.medien), 1)

    def test_veroeffentlichen_scheitert_dann_derselbe_entwurf(self):
        self.haengender_rest()
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (1, 1))

    def test_rest_schon_veroeffentlicht(self):
        self.haengender_rest()
        self.f.container["c1"]["status"] = "PUBLISHED"
        r = self.posten()  # Kanal zeigt es noch nicht
        self.assertEqual(r["status"], "gepostet")
        self.assertIn("Link", r["hinweis"])
        self.assertEqual((self.f.zahl("/media_publish"), len(self.f.container)), (1, 1))

    def test_rest_abgelaufen(self):
        self.haengender_rest()
        self.f.container["c1"]["status"] = "EXPIRED"
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (2, 1))

    def test_rest_fehler(self):
        self.haengender_rest()
        self.f.container["c1"]["status"] = "ERROR"
        self.assertEqual(self.posten(code=2)["status"], "unklar")  # Versuch ist zu frisch
        self.assertEqual(len(self.f.container), 1)
        self.setze(**dict(self.eintrag(), versucht=int(time.time()) - 4000))
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (2, 1))

    def test_rest_in_arbeit(self):
        self.f.nach_upload = "IN_PROGRESS"
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual((len(self.f.container), self.f.zahl("/media_publish")), (1, 0))
        self.f.container["c1"]["status"] = "FINISHED"
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (1, 1))

    def test_rest_bei_instagram_geloescht(self):
        self.haengender_rest()
        self.f.container["c1"]["status"] = "WEG"
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual(len(self.f.container), 1)
        alt = int(time.time()) - 90000
        self.setze(**dict(self.eintrag(), beginn=alt, versucht=alt))
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (2, 1))

    def test_text_nach_abbruch_geaendert(self):
        self.f.nach_upload = "IN_PROGRESS"
        self.posten(code=2)
        self.f.container["c1"]["status"] = self.f.nach_upload = "FINISHED"
        self.texte(dict(TEXTE, beschreibung="Korrigiert"))
        self.posten()
        self.assertEqual(list(self.f.medien.values()), ["Korrigiert\n\n#folklore #rules"])

    def test_text_nach_unklarem_versuch_geaendert(self):
        self.haengender_rest()
        self.texte(dict(TEXTE, beschreibung="Korrigiert"))
        self.assertEqual(self.posten(code=2)["status"], "unklar")
        self.assertEqual((len(self.f.container), self.f.medien), (1, {}))

    def test_text_geaendert_und_entwurf_abgelaufen(self):
        """Das Reel ging trotz 403 raus, der Kanal zeigt es unter dem alten Text."""
        self.haengender_rest()
        self.f.medien["m1"] = CAPTION
        self.texte(dict(TEXTE, beschreibung="Korrigiert"))
        for zustand in ("EXPIRED", "ERROR"):
            self.f.container["c1"]["status"] = zustand
            self.setze(**dict(self.eintrag(), versucht=int(time.time()) - 4000))
            self.assertIn("merken e01 instagram", self.posten(code=2)["fehler"])
        self.assertEqual((len(self.f.container), len(self.f.medien)), (1, 1))
        self.lauf("merken", "e01", "instagram", "https://ig/m1")
        self.assertEqual(self.posten()["status"], "schon gepostet")

    def test_gleicher_text_wie_andere_folge(self):
        self.f.medien["alt"] = CAPTION
        os.makedirs(self.stand)
        with open(os.path.join(self.stand, "gepostet.json"), "w") as f:
            json.dump({"e09": {"instagram": {"status": "gepostet", "id": "alt", "zeit": 1}}}, f)
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual(len(self.f.medien), 2)

    def test_upload_scheitert(self):
        self.f.upload = 400
        r = self.posten(code=1)
        self.assertIn("--video-url", r["fehler"])
        self.assertEqual(self.f.zahl("/media_publish"), 0)
        self.f.upload = 200
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual(len(self.f.medien), 1)

    def test_video_nicht_angenommen(self):
        self.f.nach_upload = "ERROR"
        self.assertEqual(self.posten(code=1)["status"], "fehler")
        self.assertEqual(self.f.zahl("/media_publish"), 0)
        self.assertNotIn("container", self.eintrag())

    def test_absturz_nach_entwurf(self):
        self.f.status_haengt.set()
        p = subprocess.Popen([sys.executable, os.path.join(HIER, "posten.py"), "posten", "e01",
                              "--nur", "instagram"], env=self.env, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        for _ in range(600):
            if any(m == "GET" and w.endswith("/c1") for m, w, _ in self.f.anfragen):
                break
            time.sleep(0.05)
        p.kill()
        p.wait()
        self.f.status_haengt.clear()
        self.assertEqual(self.eintrag()["container"], "c1")
        sperre = os.path.join(self.stand, "laeuft.sperre")
        if os.path.exists(sperre):
            os.remove(sperre)  # so sagt es die Fehlermeldung
        self.assertEqual(self.posten()["status"], "gepostet")
        self.assertEqual((len(self.f.container), len(self.f.medien)), (1, 1))

    def test_schon_auf_dem_kanal(self):
        self.f.medien["m9"] = CAPTION.replace("\n\n", " \n")
        r = self.posten()
        self.assertEqual((r["status"], r["link"]), ("war schon auf dem Kanal", "https://ig/m9"))
        self.assertEqual(self.f.container, {})

    def test_falsches_konto(self):
        self.f.konto = "jemand_anders"
        self.assertIn("jemand_anders", self.posten(code=1)["fehler"])
        self.assertFalse([1 for m, _, _ in self.f.anfragen if m == "POST"])

    def test_zu_viele_hashtags(self):
        self.texte(dict(TEXTE, hashtags=list("abcdef")))
        self.assertIn("5 Hashtags", self.lauf("posten", "e01", "--nur", "instagram", code=1)["fehler"])
        self.assertEqual(self.f.anfragen, [])

    def test_video_url(self):
        url = self.server.basis + "/e01.mp4"
        self.f.upload = 400  # der direkte Weg ist gesperrt
        self.assertEqual(self.posten("--video-url", url)["status"], "gepostet")
        p = self.f.container["c1"]["p"]
        self.assertEqual(p["video_url"], url)
        self.assertNotIn("upload_type", p)

    def test_video_url_falsch(self):
        self.f.video = b"andere Datei"
        self.assertIn("nicht dieselbe", self.posten("--video-url", self.server.basis + "/x", code=1)["fehler"])
        self.assertIn("https", self.posten("--video-url", "http://127.0.0.2/x", code=1)["fehler"])
        self.assertEqual(self.f.container, {})

    def test_probe(self):
        self.assertEqual(self.lauf("probe", "--nur", "instagram")["instagram"]["status"], "ok")
        r = self.lauf("probe", "--nur", "instagram", "--video-url", self.server.basis + "/e01.mp4")
        self.assertEqual(r["instagram"]["status"], "ok")
        self.assertEqual(len(self.f.container), 2)
        self.assertEqual(self.f.zahl("/media_publish"), 0)
        self.f.nach_upload = "ERROR"
        self.lauf("probe", "--nur", "instagram", code=1)

    # ---- Token

    def konto(self):
        return self.lauf("konto", "--nur", "instagram")["instagram"]

    def test_token_verlaengern(self):
        self.assertNotIn("hinweis", self.konto())
        with open(os.path.join(self.stand, "ig_token.json")) as f:
            datei = f.read()
        self.assertNotIn(TOKEN, datei)
        self.assertNotIn(NEU, datei)
        self.f.anfragen.clear()
        self.konto()
        self.assertEqual([q["access_token"] for _, _, q in self.f.anfragen], [NEU])
        # Neuer Token von Hand: die alte Datei gilt nicht mehr.
        self.env["IG_TOKEN"] = TOKEN2
        self.f.anfragen.clear()
        self.konto()
        self.assertEqual(self.f.anfragen[0][1:], ("/refresh_access_token",
                         {"grant_type": "ig_refresh_token", "access_token": TOKEN2}))

    def test_token_erster_tag(self):
        self.f.verlaengern = False
        r = self.konto()
        self.assertEqual(r["status"], "ok")
        self.assertIn("am ersten Tag normal", r["hinweis"])
        self.assertEqual(self.f.anfragen[-1][2]["access_token"], TOKEN)
        r = self.posten()
        self.assertEqual(r["status"], "gepostet")
        self.assertIn("Token", r["hinweis"])

    def test_unified_login(self):
        self.env["IG_TOKEN"] = UNIFIED
        self.f.zugewiesen = ["ein_anderes", "rulesofhush"]
        self.assertEqual(self.konto(), {"status": "ok", "konto": "@rulesofhush"})
        r = self.posten("--video-url", self.server.basis + "/e01.mp4")
        self.assertEqual((r["status"], r["link"]), ("gepostet", "https://ig/m1"))
        self.assertFalse([p for _, p, _ in self.f.anfragen if "refresh" in p or p.endswith("/me")])

    def test_unified_login_falsches_oder_kein_konto(self):
        self.env["IG_TOKEN"] = UNIFIED
        for konten, text in (([], "kein Konto zugewiesen"), (["ein_anderes"], "ein_anderes")):
            self.f.zugewiesen = konten
            self.assertIn(text, self.posten(code=1)["fehler"])
        self.assertFalse([1 for m, _, _ in self.f.anfragen if m == "POST"])

    def test_token_fehlt(self):
        del self.env["IG_TOKEN"]
        r = self.lauf("konto", "--nur", "instagram", code=1)["instagram"]
        self.assertIn("IG_TOKEN", r["fehler"])

    # ---- Zahlen, Kommentare

    def test_zahlen(self):
        self.posten()
        r = self.lauf("zahlen", "--nur", "instagram")["instagram"]["e01"]
        self.assertEqual((r["aufrufe"], r["erreicht"], r["likes"], r["sehdauer_s"]), (1000, 800, 7, 31.2))
        self.assertIsNone(r["geteilt"])
        self.f.ohne_insights = True
        r = self.lauf("zahlen", "--nur", "instagram")["instagram"]["e01"]
        self.assertEqual((r["likes"], r["kommentare"]), (4, 2))
        self.assertIn("nicht lesbar", r["hinweis"])

    def test_kommentare_und_antworten(self):
        self.posten()
        self.f.kommentare["m1"] = [
            {"id": "k1", "username": "fan", "text": "wow", "timestamp": "t"},
            {"id": "k2", "username": "RulesOfHush", "text": "eigener"},
            {"id": "k3", "username": "fan2", "text": "x", "replies": {"data": [{"username": "rulesofhush"}]}},
            {"id": "k4", "username": "fan3", "text": "x", "replies": {"data": [{"user": {"id": "1"}}]}},
            {"id": "k5", "username": "fan4", "text": "Seite 3", "replies": {"data": [{"username": "fan"}]}}]

        def offen():
            return [k["id"] for k in self.lauf("kommentare", "--nur", "instagram")["instagram"]]
        self.assertEqual(offen(), ["k1", "k5"])
        self.assertEqual(self.lauf("antworten", "instagram", "k1", "Danke & bis bald")["status"], "beantwortet")
        self.lauf("antworten", "instagram", "k1", "Danke", code=1)
        self.assertEqual(self.f.antworten, [("k1", "Danke & bis bald")])
        self.assertEqual(offen(), ["k5"])
        # Unklarer Ausgang: nie ein zweites Mal.
        self.f.antwort_modus = "500"
        self.lauf("antworten", "instagram", "k5", "Hallo", code=2)
        self.lauf("antworten", "instagram", "k5", "Hallo", code=1)
        self.assertEqual(len(self.f.antworten), 2)

    def test_geloeschtes_video_haelt_kommentare_nicht_auf(self):
        self.setze(status="gepostet", id="weg", link="https://ig/weg", zeit=1)
        r = self.lauf("kommentare", "--nur", "instagram")["instagram"]
        self.assertIn("404", r[0]["fehler"])


if __name__ == "__main__":
    unittest.main()
