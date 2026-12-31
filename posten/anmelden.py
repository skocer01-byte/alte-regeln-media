"""Einmalige Anmeldung fuer YouTube und Instagram, laeuft auf dem Windows PC.

Doppelklick auf Anmelden.bat. Am Ende liegen die Zugangsdaten als Zeilen
NAME=wert in der Zwischenablage, fuer das Feld Umgebungsvariablen der Claude
Cloud Umgebung. Nichts davon wird gespeichert oder angezeigt.
Nur Standardbibliothek.
"""
import base64, getpass, hashlib, hmac, html, json, os, re, secrets, socketserver
import ssl, subprocess, sys, threading, time, webbrowser
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

# Gleiche Namen wie in posten.py, damit Tests beide umleiten koennen.
YT = os.environ.get("HUSH_YT_API", "https://www.googleapis.com")
YT_AUTH = os.environ.get("HUSH_YT_AUTH", "https://accounts.google.com/o/oauth2/v2/auth")
YT_LOGIN = os.environ.get("HUSH_YT_LOGIN", "https://oauth2.googleapis.com/token")
IG = os.environ.get("HUSH_IG_API", "https://graph.instagram.com")
FB = os.environ.get("HUSH_FB_API", "https://graph.facebook.com")
YT_HANDLE = os.environ.get("YT_HANDLE", "rulesofhush").lower().lstrip("@")
IG_NAME = os.environ.get("IG_NAME", "rulesofhush").lower().lstrip("@")
WARTEN = float(os.environ.get("HUSH_LOGIN_WARTEN", "600"))  # Sekunden fuer den Browser

RECHTE = {
    "https://www.googleapis.com/auth/youtube.force-ssl": "YouTube verwalten und Kommentare",
    "https://www.googleapis.com/auth/youtube.upload": "Videos hochladen",
    "https://www.googleapis.com/auth/yt-analytics.readonly": "Statistiken ansehen",
}


class Fehler(Exception):
    """Verstaendlicher Text fuer den Nutzer, nie mit Zugangsdaten darin."""


class Abgelehnt(Exception):
    """HTTP Fehler einer Schnittstelle. grund ist ein kurzes Kennwort."""

    def __init__(self, code, grund):
        self.code, self.grund = code, grund
        super().__init__("Code %s%s" % (code, ", " + grund if grund else ""))


def sag(text=""):
    print(text, flush=True)


# ---------------------------------------------------------------- Netz

def grund_aus(koerper):
    """Nur kurze Kennwoerter uebernehmen, nie den ganzen Antworttext."""
    try:
        e = json.loads(koerper).get("error")
        if isinstance(e, dict):
            e = (e.get("errors") or [{}])[0].get("reason") or e.get("code")
    except (ValueError, AttributeError, IndexError, TypeError):
        return ""
    e = str(e or "")
    return e if re.fullmatch(r"[A-Za-z0-9_]{1,40}", e) else ""


def abfrage(url, daten=None, kopf=None):
    dienst = urlsplit(url).hostname
    try:
        with urlopen(Request(url, data=daten, headers=kopf or {}), timeout=60) as r:
            a = json.loads(r.read())
    except HTTPError as e:
        try:
            koerper = e.read()
        except (OSError, HTTPException):
            koerper = b""
        raise Abgelehnt(e.code, grund_aus(koerper)) from None
    except (OSError, HTTPException) as e:
        ursache = e.reason if isinstance(e, URLError) else e
        if isinstance(ursache, ssl.SSLError):
            raise Fehler("Die sichere Verbindung zu %s klappt nicht. Stimmen Datum und Uhrzeit am PC? "
                         "Auch ein Virenscanner kann stören." % dienst) from None
        raise Fehler("Keine Verbindung zu %s. Bitte prüfe das Internet." % dienst) from None
    except ValueError:
        a = None
    if not isinstance(a, dict):
        raise Fehler("Von %s kam eine unverständliche Antwort." % dienst)
    return a


# ---------------------------------------------------------------- Schluesseldatei

def download_ordner():
    """Downloads kann verschoben sein, der echte Ort steht in der Registry."""
    ordner = [Path.home() / "Downloads"]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows"
                            r"\CurrentVersion\Explorer\User Shell Folders") as k:
            wert = winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0]
        ordner.insert(0, Path(os.path.expandvars(wert)))
    except (ImportError, OSError):
        pass
    return ordner


def neueste_datei():
    treffer = {}
    for o in [Path(__file__).resolve().parent] + download_ordner():
        try:
            for p in o.glob("client_secret*.json"):
                if p.is_file():
                    treffer[p] = p.stat().st_mtime
        except OSError:
            continue
    return max(treffer, key=treffer.get) if treffer else None


def brauchbar(wert):
    """Passt der Wert ohne Anfuehrungszeichen in eine Zeile NAME=wert?"""
    return isinstance(wert, str) and re.fullmatch(r"[A-Za-z0-9._~+/=|:-]+", wert) is not None


def datei_lesen(pfad):
    try:
        d = json.loads(Path(pfad).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        raise Fehler("Die Datei lässt sich nicht lesen: %s" % pfad) from None
    if not isinstance(d, dict) or not isinstance(d.get("installed"), dict):
        if isinstance(d, dict) and "web" in d:
            raise Fehler("Diese Datei gehört zu einer Webanwendung, wir brauchen aber eine Desktop App.\n"
                         "Lege in der Google Cloud Console unter Clients einen neuen Client an,\n"
                         "wähle als Anwendungstyp Desktop App und lade die JSON Datei herunter.")
        raise Fehler("Das ist keine Schlüsseldatei einer Desktop App: %s" % pfad)
    c = d["installed"]
    if not brauchbar(c.get("client_id")) or not brauchbar(c.get("client_secret")):
        raise Fehler("In der Datei fehlt der geheime Schlüssel.\n"
                     "Lege in der Google Cloud Console unter Clients einen neuen Client an,\n"
                     "Typ Desktop App, und lade die JSON Datei gleich beim Anlegen herunter.")
    return c["client_id"], c["client_secret"]


def schluessel_holen():
    pfad = neueste_datei()
    while True:
        if pfad:
            sag("Ich nehme die Schlüsseldatei %s" % pfad)
            try:
                return datei_lesen(pfad)
            except Fehler as e:
                sag("\n%s\n" % e)
        else:
            sag("Ich finde keine Datei, deren Name mit client_secret beginnt.")
        sag("Ziehe die richtige Datei in dieses Fenster und drücke Enter.")
        sag("Oder lege sie in den Ordner Downloads und drücke nur Enter.")
        text = input("Datei: ").strip().removeprefix("& ").strip().strip("\"'").strip()
        pfad = Path(text) if text else neueste_datei()


# ---------------------------------------------------------------- Google Anmeldung

SEITE = """<!doctype html><html lang="de"><meta charset="utf-8"><title>Anmeldung</title>
<body style="font:20px sans-serif;max-width:32em;margin:4em auto;padding:0 1em"><p>%s</p></body></html>"""


class Empfaenger(ThreadingHTTPServer):
    """Lauscht nur auf diesem PC. Ein Thread je Verbindung, weil Browser gern
    leere Verbindungen auf Vorrat oeffnen."""
    daemon_threads = True
    allow_reuse_address = False  # unter Windows koennte sonst ein anderer mithoeren

    def __init__(self, state):
        self.state, self.ergebnis = state, None
        self.fertig, self.schloss = threading.Event(), threading.Lock()
        super().__init__(("127.0.0.1", 0), Antwort)

    def server_bind(self):  # ohne die manchmal sehr langsame Namenssuche
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    def handle_error(self, request, client_address):
        pass  # abgebrochene Verbindungen sind normal

    def melden(self, **ergebnis):
        with self.schloss:
            if self.ergebnis is None:
                self.ergebnis = ergebnis
                self.fertig.set()


class Antwort(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *a):
        pass  # im Protokoll staende sonst der Code

    def do_GET(self):
        teile = urlsplit(self.path)
        p = {k: v[0] for k, v in parse_qs(teile.query).items()}
        if teile.path not in ("", "/") or not ("code" in p or "error" in p):
            return self.seite(404, "Hier gibt es nichts zu sehen.")
        stimmt = hmac.compare_digest(p.get("state", "").encode(), self.server.state.encode())
        # Eine Absage ohne state schadet nicht, ein Code ohne state wird nie angenommen.
        if not stimmt and ("code" in p or "state" in p):
            return self.seite(400, "Diese Antwort gehört nicht zur laufenden Anmeldung. "
                                   "Bitte nimm den neuesten Link aus dem schwarzen Fenster.")
        if "error" in p:
            self.seite(200, "Die Anmeldung wurde nicht erlaubt. Schau bitte ins schwarze Fenster.")
            return self.server.melden(fehler=p["error"])
        self.seite(200, "Danke, Google hat geantwortet. Du kannst diesen Tab schließen "
                        "und ins schwarze Fenster schauen.")
        self.server.melden(code=p["code"])

    def seite(self, code, text):
        daten = (SEITE % html.escape(text)).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(daten)
        except OSError:
            pass


def browser_oeffnen(url):
    try:
        return webbrowser.open(url)
    except Exception:
        return False


def google_anmeldung(client_id, client_secret):
    """Ein Versuch. Gibt (access_token, refresh_token)."""
    pruefer = secrets.token_urlsafe(64)
    state = secrets.token_urlsafe(32)
    aufgabe = base64.urlsafe_b64encode(hashlib.sha256(pruefer.encode()).digest()).rstrip(b"=").decode()
    with Empfaenger(state) as server:
        ziel = "http://127.0.0.1:%d" % server.server_port
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
        url = YT_AUTH + "?" + urlencode({
            "client_id": client_id, "redirect_uri": ziel, "response_type": "code",
            "scope": " ".join(RECHTE), "code_challenge": aufgabe, "code_challenge_method": "S256",
            "state": state, "access_type": "offline", "prompt": "consent select_account"})
        sag("\nJetzt öffnet sich der Browser. Falls nicht, kopiere diesen Link dorthin:\n\n%s\n" % url)
        browser_oeffnen(url)
        sag("Ich warte auf deine Anmeldung ...")
        try:
            ende = time.monotonic() + WARTEN
            # Kurze Schritte, sonst reagiert Windows nicht auf Strg und C.
            while not server.fertig.wait(0.2) and time.monotonic() < ende:
                pass
        finally:
            server.shutdown()
        ergebnis = server.ergebnis
    if ergebnis is None:
        raise Fehler("Es kam keine Antwort aus dem Browser.\n"
                     "Zeigt Google einen Fehler wie client_user_mismatch? Dann melde dich mit genau\n"
                     "dem Google Konto an, mit dem du das Google Projekt angelegt hast.")
    if "fehler" in ergebnis:
        if ergebnis["fehler"] == "access_denied":
            raise Fehler("Du hast den Zugriff abgelehnt oder abgebrochen.\n"
                         "Bitte melde dich noch einmal an und klicke am Ende auf Weiter oder Zulassen.")
        kurz = ergebnis["fehler"] if re.fullmatch(r"[a-z_]{1,40}", ergebnis["fehler"]) else "unbekannt"
        raise Fehler("Google meldet einen Fehler: %s" % kurz)

    try:
        a = abfrage(YT_LOGIN, daten=urlencode({
            "client_id": client_id, "client_secret": client_secret, "code": ergebnis["code"],
            "code_verifier": pruefer, "grant_type": "authorization_code", "redirect_uri": ziel}).encode())
    except Abgelehnt as e:
        if e.grund in ("invalid_client", "deleted_client", "unauthorized_client"):
            raise Fehler("Google kennt diesen Schlüssel nicht mehr (%s).\n"
                         "Lege einen neuen Client vom Typ Desktop App an, lade die JSON Datei herunter\n"
                         "und starte dieses Programm neu." % e) from None
        raise Fehler("Google hat die Anmeldung nicht angenommen (%s)." % e) from None
    # Fehlt scope in der Antwort, wurde laut OAuth genau das Verlangte erlaubt.
    fehlend = set(RECHTE) - set(a["scope"].split()) if isinstance(a.get("scope"), str) else set()
    if fehlend:
        raise Fehler("Es fehlen noch Rechte: %s.\n"
                     "Bitte setze bei Google alle Häkchen, bevor du auf Weiter klickst."
                     % ", ".join(RECHTE[r] for r in RECHTE if r in fehlend))
    if not brauchbar(a.get("refresh_token")) or not brauchbar(a.get("access_token")):
        raise Fehler("Google hat keinen dauerhaften Zugang geschickt.\n"
                     "Öffne https://myaccount.google.com/connections, entferne dort deine App\n"
                     "und melde dich dann noch einmal an.")
    return a["access_token"], a["refresh_token"]


def kanal_pruefen(zugang):
    try:
        a = abfrage(YT + "/youtube/v3/channels?" + urlencode({"part": "snippet", "mine": "true"}),
                    kopf={"Authorization": "Bearer " + zugang})
    except Abgelehnt as e:
        if e.grund in ("accessNotConfigured", "SERVICE_DISABLED"):
            raise Fehler("Die YouTube Data API v3 ist in deinem Google Projekt noch nicht aktiviert.\n"
                         "Aktiviere sie in der Google Cloud Console unter APIs und Dienste,\n"
                         "warte ein paar Minuten und versuche es noch einmal.") from None
        raise Fehler("YouTube hat die Prüfung des Kanals abgelehnt (%s)." % e) from None
    kanaele = [k.get("snippet", {}).get("customUrl", "").lower().lstrip("@") for k in a.get("items") or []]
    if YT_HANDLE in kanaele:
        return
    if not kanaele:
        raise Fehler("Zu dieser Auswahl gehört kein YouTube Kanal.\n"
                     "Wähle bei der Anmeldung bitte den Kanal @%s." % YT_HANDLE)
    raise Fehler("Das war der falsche Kanal: %s.\n"
                 "Wähle bei der Anmeldung bitte den Kanal @%s. Google fragt nach dem Konto\n"
                 "manchmal noch nach dem Kanal, dort kommt es auf die richtige Auswahl an."
                 % ("@" + kanaele[0] if kanaele[0] else "ein Kanal ohne Handle", YT_HANDLE))


def youtube():
    sag("Schritt 1 von 3: YouTube\n")
    client_id, client_secret = schluessel_holen()
    sag("\nMelde dich gleich im Browser an und wähle den Kanal @%s." % YT_HANDLE)
    sag("Wichtig: Setze alle Häkchen, wenn Google nach Rechten fragt.")
    sag("Google warnt vielleicht, dass die App nicht überprüft ist. Steht dort der Name deiner")
    sag("eigenen App, klicke auf Erweitert oder Weiter und fahre fort.")
    while True:
        try:
            zugang, dauerhaft = google_anmeldung(client_id, client_secret)
            kanal_pruefen(zugang)
            sag("\nYouTube ist verbunden: @%s" % YT_HANDLE)
            return {"YT_CLIENT_ID": client_id, "YT_CLIENT_SECRET": client_secret,
                    "YT_REFRESH_TOKEN": dauerhaft}
        except Fehler as e:
            sag("\n%s\n" % e)
        input("Drücke Enter für einen neuen Versuch, oder schließe das Fenster zum Abbrechen. ")


# ---------------------------------------------------------------- Instagram

def instagram_pruefen(token):
    try:
        if token.startswith("IG"):
            a = abfrage(IG + "/me?" + urlencode({"fields": "user_id,username", "access_token": token}))
        else:  # neue Meta Apps mit Unified Login
            a = abfrage(FB + "/v26.0/me/assigned_instagram_accounts?" + urlencode(
                {"fields": "id,username", "limit": 100, "access_token": token}))
            konten = a.get("data") or []
            if not konten:
                raise Fehler("Diesem Token ist kein Instagram Konto zugewiesen.\n"
                             "Weise @%s im Business Portfolio zu und erzeuge einen neuen Token." % IG_NAME)
            a = next((k for k in konten if str(k.get("username")).lower() == IG_NAME), konten[0])
    except Abgelehnt as e:
        if e.code >= 500 or e.code == 429:
            raise Fehler("Instagram ist gerade gestört (%s). Versuche es gleich noch einmal." % e) from None
        raise Fehler("Instagram nimmt diesen Token nicht an (%s).\n"
                     "Bitte erzeuge einen neuen und kopiere ihn vollständig." % e) from None
    # Die Meta Doku zeigt die Antwort in einer Liste "data", moeglich ist auch direkt.
    if isinstance(a.get("data"), list) and a["data"] and isinstance(a["data"][0], dict):
        a = a["data"][0]
    name = str(a.get("username") or "").lower()
    if name != IG_NAME:
        ist = "@" + name if re.fullmatch(r"[a-z0-9._]{1,40}", name) else "unbekannt"
        raise Fehler("Der Token gehört zum falschen Konto: %s. Wir brauchen @%s." % (ist, IG_NAME))


def instagram():
    sag("\nSchritt 2 von 3: Instagram\n")
    sag("Öffne im Meta App Dashboard deine App und dort Instagram, dann")
    sag("API setup with Unified login. Klicke neben @%s auf Token generieren" % IG_NAME)
    sag("und kopiere den Token.")
    sag("\nFüge ihn hier mit einem Rechtsklick ein und drücke Enter. Zur Sicherheit bleibt")
    sag("die Eingabe unsichtbar. Nur Enter überspringt Instagram.")
    while True:
        roh = getpass.getpass("Token (unsichtbar): ")
        token = "".join(roh.split()).strip("\"'")
        if not roh.strip():
            sag("Instagram wird übersprungen. Du kannst das Programm später noch einmal starten.")
            return {}
        try:
            if not re.fullmatch(r"[A-Za-z0-9_|.-]+", token):
                raise Fehler("Das Einfügen hat nicht geklappt. Nimm bitte die rechte Maustaste statt Strg und V.")
            sag("%d Zeichen erhalten, ich prüfe ..." % len(token))
            instagram_pruefen(token)
            sag("Instagram ist verbunden: @%s" % IG_NAME)
            return {"IG_TOKEN": token}
        except Fehler as e:
            sag("\n%s\nVersuche es noch einmal, oder drücke nur Enter zum Überspringen.\n" % e)


# ---------------------------------------------------------------- Zwischenablage

def system32(*teile):
    return os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", *teile)


def kopieren(text):
    """Der Inhalt geht nur ueber stdin an clip.exe, nie in die Befehlszeile. Alle
    Werte sind reines ASCII, das ist in jeder Windows Codepage gleich. Ein BOM
    koennte dagegen am ersten Namen kleben bleiben."""
    still = {"stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL, "timeout": 30,
             "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
    try:
        if subprocess.run([system32("clip.exe")], input=text.encode("ascii"), **still).returncode:
            return False
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    if not text:
        return True
    try:  # Gegenprobe, soweit PowerShell erlaubt ist
        r = subprocess.run([system32("WindowsPowerShell", "v1.0", "powershell.exe"), "-NoProfile",
                            "-NonInteractive", "-Command", "Get-Clipboard -Raw"],
                           stdin=subprocess.DEVNULL, **still)
    except (OSError, subprocess.SubprocessError):
        return True
    return r.returncode != 0 or r.stdout.split() == text.encode("ascii").split()


def uebergeben(werte):
    sag("\nSchritt 3 von 3: Zugangsdaten eintragen\n")
    text = "".join("%s=%s\r\n" % (n, w) for n, w in werte.items())
    kopiert = kopieren(text)
    while not kopiert:
        sag("Das Kopieren in die Zwischenablage hat nicht geklappt.")
        sag("Ich kann die Zugangsdaten hier anzeigen. Dann darf niemand sonst auf den Bildschirm schauen.")
        wahl = input("Tippe ja zum Anzeigen, nein zum Beenden, oder nur Enter für einen neuen Versuch: ")
        wahl = wahl.strip().lower()
        if wahl == "ja":
            sag("\n" + text.replace("\r\n", "\n"))
            break
        if wahl == "nein":
            sag("Beendet. Es wurde nichts gespeichert.")
            return False
        kopiert = kopieren(text)
    if kopiert:
        sag("Fertig kopiert: %s" % ", ".join(werte))
    sag("\nSo geht es weiter:")
    sag("1. Öffne bei Claude die Einstellungen deiner Cloud Umgebung.")
    sag("2. Füge alles in das Feld Umgebungsvariablen ein%s und speichere."
        % (" (Strg und V)" if kopiert else ""))
    sag("   Alte Zeilen mit denselben Namen ersetzt du, alle anderen lässt du stehen.")
    sag("3. Neue Werte gelten erst in einer neuen Sitzung.")
    sag("\nFüge die Zeilen niemals in einen Chat ein und lege sie nie in eine Datei im Repo.")
    sag("\nHast du das Google Projekt wie in der Anleitung im Personal Mode angelegt, hält der")
    sag("Zugang dauerhaft. Bei einem normalen Projekt im Status Test läuft er nach 7 Tagen ab.")
    if kopiert:
        input("\nDrücke Enter, wenn du alles eingefügt hast. Dann leere ich die Zwischenablage. ")
        if kopieren(""):
            sag("Die Zwischenablage ist leer.")
        else:
            sag("Das Leeren hat nicht geklappt. Kopiere bitte einfach irgendein anderes Wort.")
        sag("Falls du den Verlauf der Zwischenablage nutzt (Windows Taste und V), lösche ihn dort auch.")
    else:
        input("\nDrücke Enter, wenn du alles eingetragen hast. Schließe danach dieses Fenster. ")
    sag("Die Datei client_secret bewahre sicher auf oder lösche sie. Sie gehört nicht ins Repo.")
    return True


def main():
    sag("Anmeldung für @%s\n" % YT_HANDLE)
    try:
        werte = youtube()
        werte.update(instagram())
        return 0 if uebergeben(werte) else 1
    except (KeyboardInterrupt, EOFError):
        sag("\nAbgebrochen. Es wurde nichts gespeichert.")
    except Exception as e:  # nur die Art, der Text koennte Zugangsdaten enthalten
        sag("\nUnerwarteter Fehler: %s" % type(e).__name__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
