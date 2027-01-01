"""Gus haengt kopfueber von oben ins Bild und haelt ein Schild zum Folgen und Liken.

python schild.py e05 [e06 ...]   rendert folgen/eNN/schild.png (EEVEE, durchsichtig)

Die Zeilen stehen in schnitt.json unter "schild": {"ab", "dauer", "text"}.
folge_bauen.py legt das Bild beim Zusammenbauen ueber das Video."""
import json, math, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "kit"))


def rendern(folge, samples=32):
    import bpy
    from regie import F, B, S, D, G, kam, beide
    import rendern as RE, gusgegen as GG
    from formen import text
    with open(os.path.join(HIER, "folgen", folge, "schnitt.json"), encoding="utf-8") as f:
        zeilen = json.load(f)["schild"]["text"].split("\n")
    S._leer(D.TAGLICHT)
    D.sonne()
    H = 7.6
    g = G.bauen(pos=(0, 3.0, 0), tun="lurking", drehung=0)
    GG._helm(g)
    g.zuruecksetzen()
    beide(g, (0.95, -0.45, 0.75), (0.1, -0.35, 1.0))
    B.glotzen(g, 0.5)
    B.bruellen(g, 0.1, 1)
    g.wurzel.location.z = H
    g.wurzel.rotation_euler = (0, math.pi, 0)
    s = F.leer("schild", (0, 1.75, H - 4.10), None, rot=(0, 0.045, 0))
    F.klotz("schildrand", (0, 0.03, 0), (1.78, 0.05, 0.86), (0.10, 0.10, 0.12, 1), bevel=0.06, eltern=s)
    F.klotz("schildbrett", (0, -0.03, 0), (1.70, 0.05, 0.78), (1.0, 0.84, 0.16, 1), bevel=0.05, eltern=s)
    for i, t in enumerate(zeilen):
        text(t, (0, -0.10, 0.45 - 0.45 * i), 0.42 if i else 0.50, (0.72, 0.02, 0.04, 1) if i == 0 else (0.01, 0.01, 0.02, 1), s, breit=3.1)
    sc = bpy.context.scene
    ort, lens, neig = kam(0, -6.2, H - 3.16, math.pi / 2, 70)
    k = bpy.data.objects.new("kam", bpy.data.cameras.new("kam"))
    sc.collection.objects.link(k)
    k.location, k.rotation_euler, k.data.lens = ort, neig, lens
    k.data.sensor_fit = 'HORIZONTAL'
    sc.camera = k
    RE.final(sc, 900, 1030, samples)      # die obersten 200 Punkte sind Reserve zum Wippen
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = os.path.join(HIER, "folgen", folge, "schild.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        rendern(f)
