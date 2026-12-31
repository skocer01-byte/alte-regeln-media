"""Ersetzt figur.klotz durch eine Fassung ohne bpy.ops.

Jeder Operator laesst Blender die ganze Szene neu auswerten, der Bau wird
also mit jedem Objekt langsamer: die Gasse brauchte so ueber drei Minuten.
Ueber die Daten-API entsteht dasselbe Objekt in Bruchteilen davon.
"""
import bpy, sys

_ECKEN = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
_SEITEN = [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)]


def einschalten():
    import figur
    if hasattr(figur, "_ECKEN"):
        return          # figur.klotz baut inzwischen selbst ohne bpy.ops
    alt = figur.klotz

    def klotz(name, loc, scale, farbe, bevel=0.035, seg=3, eltern=None, rot=None):
        netz = bpy.data.meshes.new(name)
        netz.from_pydata([(x * scale[0], y * scale[1], z * scale[2]) for x, y, z in _ECKEN],
                         [], _SEITEN)
        o = bpy.data.objects.new(name, netz)
        bpy.context.collection.objects.link(o)
        o.location = loc
        if rot:
            o.rotation_euler = rot
        if bevel:
            b = o.modifiers.new("kante", "BEVEL")
            b.width, b.segments, b.limit_method = bevel, seg, 'ANGLE'
        netz.materials.append(figur.mat(name, farbe))
        o.color = farbe
        if eltern:
            o.parent = eltern
        return o

    for m in list(sys.modules.values()):
        if getattr(m, "klotz", None) is alt:
            m.klotz = klotz
