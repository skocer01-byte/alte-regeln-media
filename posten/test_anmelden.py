"""Tests fuer anmelden.py mit nachgebautem Google, Meta und Browser. Kein echtes Netz."""
import base64, contextlib, hashlib, io, json, os, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import ProxyHandler, build_opener

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import anmelden

ID, GEHEIM = "123-abc.apps.googleusercontent.com", "GOCSPX-geheim_1"
DAUER, ZUGANG, IGTOKEN, CODE = "1//0dauerhaft-x", "ya29.zugang", "IGAAgeheim123", "4/code-xyz"
DIREKT = build_opener(ProxyHandler({}))


def hole(url):
    try:
        with DIREKT.open(url, timeout=10) as r:
            return r.status, r.read().decode()
    except HTTPError as e:
        return e.code, e.read().decode()


class Dienst(BaseHTTPRequestHandler):
    """Google Token, YouTube und Instagram in einem."""

    def log_message(self, *a):
        pass

    def antwort(self, code, daten):
        roh = json.dumps(daten).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(roh)))
        self.end_headers()
        self.wfile.write(roh)

    def do_POST(self):
        s = self.server
        p = {k: v[0] for k, v in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items()}
        s.tausch.append(p)
        a = {"access_token": ZUGANG, "refresh_token": DAUER, "scope": " ".join(anmelden.RECHTE),
             "expires_in": 3599, "token_type": "Bearer"}
        a.update(s.token_antworten.pop(0) if s.token_antworten else {})
        pruef = base64.urlsafe_b64encode(hashlib.sha256(p["code_verifier"].encode()).digest()).rstrip(b"=").decode()
        gut = (pruef == s.anfrage["code_challenge"] and p["redirect_uri"] == s.anfrage["redirect_uri"]
               and p["code"] == CODE and p["client_secret"] == GEHEIM and p["client_id"] == ID
               and p["grant_type"] == "authorization_code")
        if not gut:
            return self.antwort(400, {"error": "invalid_grant"})
        self.antwort(200, {k: v for k, v in a.items() if v is not None})

    def do_GET(self):
        s, u = self.server, urlsplit(self.path)
        p = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/youtube/v3/channels":
            if self.headers["Authorization"] != "Bearer " + ZUGANG or p.get("mine") != "true":
                return self.antwort(401, {})
            if s.yt_fehler:
                return self.antwort(403, {"error": {"code": 403, "errors": [{"reason": s.yt_fehler.pop(0)}]}})
            k = s.kanaele.pop(0) if s.kanaele else "@RulesOfHush"
            return self.antwort(200, {"items": [{"snippet": {"customUrl": k}}] if k else []})
        if u.path == "/me":
            if p.get("access_token") != IGTOKEN:
                return self.antwort(400, {"error": {"message": "schlecht " + p.get("access_token", ""), "code": 190}})
            ich = {"user_id": "1", "username": s.ig_name}
            return self.antwort(200, {"data": [ich]} if s.ig_liste else ich)
        if u.path == "/v26.0/me/assigned_instagram_accounts" and p.get("access_token") == "EAAgeheim456":
            return self.antwort(200, {"data": [{"id": "9", "username": "anderer"}, {"id": "1", "username": s.ig_name}]
                                      if s.ig_name else []})
        self.antwort(404, {})


class Test(unittest.TestCase):
    def setUp(self):
        self.dienst = ThreadingHTTPServer(("127.0.0.1", 0), Dienst)
        d = self.dienst
        d.tausch, d.token_antworten, d.kanaele, d.yt_fehler = [], [], [], []
        d.ig_name, d.ig_liste, d.anfrage = "rulesofhush", True, None
        threading.Thread(target=d.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.addCleanup(d.server_close)
        self.addCleanup(d.shutdown)
        basis = "http://127.0.0.1:%d" % d.server_port

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.heim = Path(tmp.name)
        (self.heim / "Downloads").mkdir()
        self.datei = self.schluessel("client_secret_1.json", "installed")
        self.browser_plan, self.seiten, self.links, self.kopien = [], [], [], []
        self.clip_ok = True
        self.fragen = []
        for ziel, wert in (("YT", basis), ("YT_LOGIN", basis + "/token"), ("IG", basis), ("WARTEN", 8.0)):
            self.ersetze(anmelden, ziel, wert)
        self.ersetze(anmelden, "__file__", str(self.heim / "anmelden.py"))
        self.ersetze(anmelden.Path, "home", lambda: self.heim)
        self.ersetze(anmelden.webbrowser, "open", self.browser)
        self.ersetze(anmelden, "kopieren", self.kopie)
        umgebung = mock.patch.dict(os.environ, {"no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"})
        umgebung.start()
        self.addCleanup(umgebung.stop)

    def ersetze(self, wo, name, wert):
        m = mock.patch.object(wo, name, wert)
        m.start()
        self.addCleanup(m.stop)

    def schluessel(self, name, art, **mehr):
        p = self.heim / "Downloads" / name
        p.write_text(json.dumps({art: dict({"client_id": ID, "client_secret": GEHEIM}, **mehr)}))
        return p

    def kopie(self, text):
        self.kopien.append(text)
        return self.clip_ok

    def browser(self, url):
        """Tut, was Google und der Mensch taeten. Ohne Plan: alles erlaubt."""
        self.links.append(url)
        p = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
        self.dienst.anfrage = p
        plan = self.browser_plan.pop(0) if self.browser_plan else [{"code": CODE, "state": p["state"]}]

        def klicken():
            for schritt in plan:
                if isinstance(schritt, str):
                    ziel = p["redirect_uri"] + schritt
                else:
                    werte = {k: p["state"] if v == "STATE" else v for k, v in schritt.items()}
                    ziel = p["redirect_uri"] + "/?" + urlencode(werte)
                self.seiten.append(hole(ziel))
        t = threading.Thread(target=klicken, daemon=True)
        t.start()
        self.addCleanup(t.join, 10)
        return True

    def lauf(self, eingaben=(), tokens=("",)):
        eingaben, tokens = list(eingaben), list(tokens)

        def eingabe(frage=""):
            self.fragen.append(frage)
            print(frage)
            return eingaben.pop(0) if eingaben else ""
        aus = io.StringIO()
        with mock.patch("builtins.input", eingabe), \
                mock.patch.object(anmelden.getpass, "getpass", lambda f="": tokens.pop(0)), \
                contextlib.redirect_stdout(aus), contextlib.redirect_stderr(aus):
            code = anmelden.main()
        self.assertEqual((eingaben, tokens), ([], []), "nicht alle Eingaben gebraucht\n" + aus.getvalue())
        return code, aus.getvalue()

    def geheimnisfrei(self, text):
        for g in (GEHEIM, DAUER, ZUGANG, IGTOKEN, CODE):
            self.assertNotIn(g, text)

    def test_erfolg_komplett(self):
        vorher = sorted(self.heim.rglob("*"))
        schreibend = []
        echt = io.open

        def wache(datei, modus="r", *a, **k):
            if set(modus) & set("wax+"):
                schreibend.append(datei)
            return echt(datei, modus, *a, **k)
        with mock.patch("builtins.open", wache), mock.patch("io.open", wache):
            code, aus = self.lauf(tokens=[" %s\n" % IGTOKEN])
        self.assertEqual(code, 0, aus)
        self.assertEqual(self.kopien, ["YT_CLIENT_ID=%s\r\nYT_CLIENT_SECRET=%s\r\nYT_REFRESH_TOKEN=%s\r\n"
                                       "IG_TOKEN=%s\r\n" % (ID, GEHEIM, DAUER, IGTOKEN), ""])
        self.geheimnisfrei(aus)
        self.assertEqual(schreibend, [])
        self.assertEqual(sorted(self.heim.rglob("*")), vorher)
        p = self.dienst.anfrage
        self.assertEqual(set(p["scope"].split()), set(anmelden.RECHTE))
        self.assertEqual((p["access_type"], p["prompt"], p["code_challenge_method"], p["response_type"]),
                         ("offline", "consent select_account", "S256", "code"))
        self.assertRegex(p["redirect_uri"], r"^http://127\.0\.0\.1:\d+$")
        self.assertIn(self.links[0], aus)
        self.assertNotIn(self.dienst.tausch[0]["code_verifier"], aus)

    def test_streuanfragen_und_falscher_state(self):
        self.browser_plan = [["/favicon.ico", "/", "/?code=x", {"code": "boese", "state": "falsch"},
                              {"error": "access_denied", "state": "falsch"}, {"code": CODE, "state": "STATE"}]]
        code, aus = self.lauf()
        self.assertEqual(code, 0, aus)
        self.assertEqual([s[0] for s in self.seiten], [404, 404, 400, 400, 400, 200])
        self.assertEqual([t["code"] for t in self.dienst.tausch], [CODE])

    def test_nur_falscher_state_laeuft_ab(self):
        self.browser_plan = [[{"code": "boese", "state": "falsch"}]]
        with mock.patch.object(anmelden, "WARTEN", 1.0):
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(anmelden.Fehler) as f:
                anmelden.google_anmeldung(ID, GEHEIM)
        self.assertIn("keine Antwort", str(f.exception))
        self.assertEqual(self.dienst.tausch, [])

    def test_leere_verbindung_blockiert_nicht(self):
        import socket
        offen = []
        echt = self.browser

        def mit_vorrat(url):
            port = urlsplit(parse_qs(urlsplit(url).query)["redirect_uri"][0]).port
            offen.append(socket.create_connection(("127.0.0.1", port)))
            time.sleep(0.1)
            return echt(url)
        start = time.monotonic()
        with mock.patch.object(anmelden.webbrowser, "open", mit_vorrat):
            code, aus = self.lauf()
        offen[0].close()
        self.assertEqual(code, 0, aus)
        self.assertLess(time.monotonic() - start, 5)

    def test_abgelehnt_dann_neu(self):
        self.browser_plan = [[{"error": "access_denied", "state": "STATE"}], [{"error": "access_denied"}]]
        code, aus = self.lauf(["", "", ""])
        self.assertEqual(code, 0, aus)
        self.assertEqual(aus.count("Zugriff abgelehnt"), 2)
        self.assertEqual(len(self.dienst.tausch), 1)

    def test_kein_refresh_token(self):
        self.dienst.token_antworten = [{"refresh_token": None}]
        code, aus = self.lauf(["", ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("keinen dauerhaften Zugang", aus)
        self.assertEqual(len(self.links), 2)
        self.geheimnisfrei(aus)

    def test_teilrechte(self):
        alle = list(anmelden.RECHTE)
        self.dienst.token_antworten = [{"scope": " ".join(alle[:2])}]
        code, aus = self.lauf(["", ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("Es fehlen noch Rechte: Statistiken ansehen.", aus)
        self.assertEqual(len(self.links), 2)

    def test_falscher_kanal_dann_richtig(self):
        self.dienst.kanaele = ["@privat", None, "@rulesofhush"]
        code, aus = self.lauf(["", "", ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("falsche Kanal: @privat", aus)
        self.assertIn("gehört kein YouTube Kanal", aus)
        self.assertEqual(len(self.kopien), 2)
        states = [parse_qs(urlsplit(u).query)["state"][0] for u in self.links]
        self.assertEqual(len(set(states)), 3)

    def test_api_nicht_aktiviert(self):
        self.dienst.yt_fehler = ["accessNotConfigured"]
        code, aus = self.lauf(["", ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("noch nicht aktiviert", aus)

    def test_instagram_uebersprungen(self):
        code, aus = self.lauf()
        self.assertEqual(code, 0, aus)
        self.assertNotIn("IG_TOKEN", self.kopien[0])
        self.assertIn("übersprungen", aus)

    def test_instagram_fehlversuche(self):
        self.dienst.ig_liste = False
        code, aus = self.lauf(tokens=["\x16", "IGfalschertoken", IGTOKEN])
        self.assertEqual(code, 0, aus)
        self.assertIn("rechte Maustaste", aus)
        self.assertIn("Code 400, 190", aus)
        self.assertNotIn("IGfalschertoken", aus)
        self.assertIn("IG_TOKEN=" + IGTOKEN, self.kopien[0])

    def test_instagram_unified_login(self):
        with mock.patch.object(anmelden, "FB", "http://127.0.0.1:%d" % self.dienst.server_port):
            code, aus = self.lauf(tokens=["EAAgeheim456"])
            self.assertEqual(code, 0, aus)
            self.assertIn("IG_TOKEN=EAAgeheim456", self.kopien[0])
            self.assertNotIn("EAAgeheim456", aus)
            self.dienst.ig_name = ""
            code, aus = self.lauf(tokens=["EAAgeheim456", ""])
            self.assertIn("kein Instagram Konto zugewiesen", aus)

    def test_instagram_falsches_konto(self):
        self.dienst.ig_name = "anderer"
        code, aus = self.lauf(tokens=[IGTOKEN, ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("falschen Konto: @anderer", aus)
        self.assertNotIn("IG_TOKEN", self.kopien[0])
        self.geheimnisfrei(aus)

    def test_zwischenablage_kaputt(self):
        self.clip_ok = False
        code, aus = self.lauf(["", "nein"])
        self.assertEqual(code, 1)
        self.assertEqual(len(self.kopien), 2)
        self.geheimnisfrei(aus)
        code, aus = self.lauf(["ja", ""])
        self.assertEqual(code, 0)
        self.assertIn("YT_REFRESH_TOKEN=" + DAUER, aus)

    def test_datei_neueste_und_falscher_typ(self):
        web = self.schluessel("client_secret_2.json", "web")
        os.utime(self.datei, (1, 1))
        os.utime(web, (2, 2))
        code, aus = self.lauf(['"%s"' % self.datei, ""])
        self.assertEqual(code, 0, aus)
        self.assertIn("Webanwendung", aus)

    def test_datei_fehlt_oder_kaputt(self):
        self.datei.unlink()
        ohne = self.schluessel("x.json", "installed", client_secret="")
        kaputt = self.heim / "kaputt.json"
        kaputt.write_text("[")
        gut = self.schluessel("mein schluessel.json", "installed")
        code, aus = self.lauf([str(ohne), str(kaputt), "'%s'" % gut, ""])
        self.assertEqual(code, 0, aus)
        for t in ("Ich finde keine Datei", "fehlt der geheime", "nicht lesen"):
            self.assertIn(t, aus)

    def test_abbruch_und_unerwartetes(self):
        for fehler, text in ((KeyboardInterrupt, "Abgebrochen"), (RuntimeError(GEHEIM), "RuntimeError")):
            with mock.patch.object(anmelden, "youtube", side_effect=fehler):
                code, aus = self.lauf(tokens=[])
            self.assertEqual(code, 1)
            self.assertIn(text, aus)
            self.geheimnisfrei(aus)


class Clip(unittest.TestCase):
    TEXT = "A=%s\r\nB=2\r\n" % GEHEIM

    def pruefe(self, *ergebnisse, text=TEXT):
        with mock.patch.object(anmelden.subprocess, "run", side_effect=ergebnisse) as run:
            gut = anmelden.kopieren(text)
        for ruf in run.call_args_list:
            self.assertNotIn(GEHEIM, " ".join(ruf.args[0]))
        return gut, run

    def test_kopieren(self):
        ok = lambda aus=b"", code=0: subprocess.CompletedProcess([], code, aus)
        gut, run = self.pruefe(ok(), ok(self.TEXT.encode() + b"\r\n"))
        self.assertTrue(gut)
        self.assertEqual(run.call_args_list[0].kwargs["input"], self.TEXT.encode("ascii"))
        self.assertTrue(run.call_args_list[0].args[0][0].endswith("clip.exe"))
        self.assertFalse(self.pruefe(ok(), ok(b"anderes"))[0])
        self.assertTrue(self.pruefe(ok(), ok(code=1))[0])
        self.assertTrue(self.pruefe(ok(), FileNotFoundError())[0])
        self.assertFalse(self.pruefe(ok(code=1))[0])
        self.assertFalse(self.pruefe(FileNotFoundError())[0])
        self.assertTrue(self.pruefe(ok(), text="")[0])


class Bat(unittest.TestCase):
    def test_form(self):
        roh = (Path(__file__).resolve().parent / "Anmelden.bat").read_bytes()
        roh.decode("ascii")
        self.assertEqual(roh.count(b"\n"), roh.count(b"\r\n"))
        for t in (b"PYTHONUTF8=1", b"pause", b"--no-project --python 3.13 python anmelden.py"):
            self.assertIn(t, roh)


if __name__ == "__main__":
    unittest.main()
