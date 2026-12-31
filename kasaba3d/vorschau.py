"""Vorschau der Szenen einer Folge mit Workbench. Ohne --folge ist es e01.

    python vorschau.py                       alle Szenen, je ein Bogen
    python vorschau.py schatten streit       nur diese
    python vorschau.py schatten --zeiten 0 2 4.5
    python vorschau.py streit --clip         kurzer Testclip als mp4
    python vorschau.py schatten --licht      Lichtprobe mit EEVEE
    python vorschau.py alltag --mit aktion=trick

--licht rendert im Endlook mit den echten Lampen, Workbench ignoriert sie.
Ohne Grafikkarte braucht EEVEE den Softwaretreiber, dann ist es langsam:
apt-get install mesa-vulkan-drivers. Fehlt auch der, springt Cycles ein, das
ist nicht pixelgleich, zeigt aber, ob ein Bild zu dunkel ist.

Ergebnis liegt in kasaba3d/proben, --aus aendert das.
"""
import argparse, os, sys, subprocess, shutil, tempfile
HIER = os.path.dirname(os.path.abspath(__file__))
FOLGE = sys.argv[sys.argv.index("--folge") + 1] if "--folge" in sys.argv else "e01"
sys.path.insert(0, os.path.join(HIER, "folgen", FOLGE))
import bpy, sets                                      # sets setzt den kit-Pfad
import rendern
from zusammenfassen import zusammenfassen


def kamera(sc, szene):
    d = bpy.data.cameras.new("kamera")
    o = bpy.data.objects.new("kamera", d)
    sc.collection.objects.link(o)
    o.location, o.rotation_euler, d.lens = szene.kam, szene.rot, szene.lens
    sc.camera = o


def lichtprobe(sc, x, y, samples=24):
    sc.render.engine = "CYCLES"
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = x, y


def bild(sc, szene, t, pfad):
    szene.posieren(t)
    sc.render.filepath = pfad
    bpy.ops.render.render(write_still=True)


def wert(s):
    for f in (int, float):
        try:
            return f(s)
        except ValueError:
            pass
    return {"True": True, "False": False}.get(s, s)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("szenen", nargs="*", default=[])
    p.add_argument("--folge", default="e01")
    p.add_argument("--zeiten", nargs="+", type=float)
    p.add_argument("--anzahl", type=int, default=5)
    p.add_argument("--clip", action="store_true")
    p.add_argument("--licht", action="store_true")
    p.add_argument("--fps", type=int, default=15)
    p.add_argument("--breite", type=int, default=360)
    p.add_argument("--aus", default=os.path.join(HIER, "proben", FOLGE))
    p.add_argument("--mit", nargs="*", default=[], help="name=wert fuer die Szene")
    a = p.parse_args()
    aus = os.path.abspath(a.aus)
    os.makedirs(aus, exist_ok=True)
    mit = {k: wert(v) for k, v in (m.split("=", 1) for m in a.mit)}
    ffmpeg = shutil.which("ffmpeg")
    for name in a.szenen or list(sets.SETS):
        szene = sets.SETS[name](**mit)
        sc = bpy.context.scene
        kamera(sc, szene)
        x, y = a.breite, a.breite * 16 // 9
        if a.licht:
            try:
                rendern.final(sc, x, y, samples=16)
            except RuntimeError:
                lichtprobe(sc, x, y)
        else:
            rendern.vorschau(sc, x, y, schatten=not a.clip, aa='5' if a.clip else '8')
        zusatz = "".join("_" + str(v) for v in mit.values()) + ("_licht" if a.licht else "")
        with tempfile.TemporaryDirectory() as tmp:
            if a.clip:
                zeiten = [i / a.fps for i in range(int(szene.dauer * a.fps))]
            else:
                zeiten = a.zeiten or [szene.dauer * i / max(1, a.anzahl - 1)
                                      for i in range(a.anzahl)]
            if a.licht or a.clip:
                zusammenfassen(sc, zeiten, szene.posieren)
            for i, t in enumerate(zeiten):
                bild(sc, szene, t, os.path.join(tmp, "%04d.png" % i))
            muster = os.path.join(tmp, "%04d.png")
            if not ffmpeg:
                ziel = os.path.join(aus, name + zusatz)
                shutil.copytree(tmp, ziel, dirs_exist_ok=True)
            elif a.clip:
                ziel = os.path.join(aus, name + zusatz + ".mp4")
                subprocess.run([ffmpeg, "-y", "-v", "error", "-framerate", str(a.fps),
                                "-i", muster, "-pix_fmt", "yuv420p", ziel], check=True)
            else:
                ziel = os.path.join(aus, name + zusatz + ".png")
                subprocess.run([ffmpeg, "-y", "-v", "error", "-i", muster, "-frames:v", "1",
                                "-vf", "tile=%dx1" % len(zeiten), ziel], check=True)
        print("fertig:", ziel, "Zeiten", [round(t, 2) for t in zeiten][:12], flush=True)


if __name__ == "__main__":
    main()
