"""Holt den aktuellen Stand von GitHub und rendert fertige Folgen mit EEVEE.

Wird von "Folge rendern.bat" gestartet. Nur Standardbibliothek plus das, was
uv dazuholt (bpy, imageio-ffmpeg). Ohne Angabe werden alle Folgen gerendert,
die Schnitt und Ton haben und noch nicht im Ordner fertig/ liegen.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from urllib.request import Request, urlopen

REPO = "skocer01-byte/alte-regeln-media"
BASIS = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(BASIS, "kasaba3d")


def laden(url):
    for versuch in range(4):
        try:
            with urlopen(Request(url, headers={"User-Agent": "kasaba3d"}), timeout=60) as r:
                return r.read()
        except OSError:
            if versuch == 3:
                raise
            time.sleep(2 ** versuch)


def blob(daten):
    return hashlib.sha1(b"blob %d\0" % len(daten) + daten).hexdigest()


def holen(zweig):
    """Nur kasaba3d/ und nur geaenderte Dateien. Das ganze Repo ist ueber ein
    Gigabyte gross, deshalb kein Zip."""
    kopf = json.loads(laden("https://api.github.com/repos/%s/commits/%s" % (REPO, quote(zweig, safe=""))))
    baum = json.loads(laden("https://api.github.com/repos/%s/git/trees/%s?recursive=1"
                            % (REPO, kopf["sha"])))
    if baum.get("truncated"):
        raise SystemExit("Dateiliste von GitHub ist unvollstaendig")
    dateien = {e["path"]: e["sha"] for e in baum["tree"]
               if e["type"] == "blob" and e["path"].startswith("kasaba3d/")}

    def eine(eintrag):
        pfad, sha = eintrag
        ziel = os.path.join(BASIS, *pfad.split("/"))
        if os.path.exists(ziel):
            with open(ziel, "rb") as f:
                if blob(f.read()) == sha:
                    return 0
        daten = laden("https://raw.githubusercontent.com/%s/%s/%s" % (REPO, kopf["sha"], quote(pfad)))
        if blob(daten) != sha:
            raise SystemExit("Download beschaedigt: " + pfad)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, "wb") as f:
            f.write(daten)
        return 1

    with ThreadPoolExecutor(8) as p:
        neu = sum(p.map(eine, dateien.items()))
    print("Stand von GitHub (%s): %d Dateien, %d neu" % (zweig, len(dateien), neu), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folge", nargs="?")
    p.add_argument("--zweig", default="main")
    p.add_argument("--rest", nargs=argparse.REMAINDER, default=[],
                   help="alles danach geht an folge_bauen.py")
    a = p.parse_args()
    holen(a.zweig)
    fertig = os.path.join(BASIS, "fertig")
    os.makedirs(fertig, exist_ok=True)
    if a.folge:
        folgen = [a.folge]
    else:
        ordner = os.path.join(CODE, "folgen")
        folgen = [f for f in sorted(os.listdir(ordner))
                  if os.path.exists(os.path.join(ordner, f, "schnitt.json"))
                  and os.path.exists(os.path.join(ordner, f, "ton", "zeiten.json"))
                  and not os.path.exists(os.path.join(fertig, f + ".mp4"))]
    if not folgen:
        print("Nichts zu tun, alle Folgen sind fertig.")
    for f in folgen:
        print("\n=== %s ===" % f, flush=True)
        r = subprocess.run([sys.executable, os.path.join(CODE, "folge_bauen.py"), f, "--final"] + a.rest)
        if r.returncode:
            raise SystemExit("%s ist nicht fertig geworden, siehe oben." % f)
        video = os.path.join(CODE, "ausgabe", f + "_final.mp4")
        if not a.rest and os.path.exists(video):
            shutil.copy2(video, os.path.join(fertig, f + ".mp4"))
            print("FERTIG:", os.path.join(fertig, f + ".mp4"))


if __name__ == "__main__":
    main()
