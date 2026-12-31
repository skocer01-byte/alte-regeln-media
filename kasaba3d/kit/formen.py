"""Formen, die kein Quader sind, und viele Kopien desselben Gegenstands."""
import math
import bpy, bmesh
import figur as F


def prisma(name, punkte, z0, z1, farbe, eltern=None, bevel=0.02, glut=0.0):
    """Senkrechtes Prisma ueber den (x, y) Punkten, gegen den Uhrzeigersinn."""
    farbe, n = F.bunt(farbe), len(punkte)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z0) for x, y in punkte] + [(x, y, z1) for x, y in punkte], [],
                   [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
                   + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("kante", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    me.materials.append(F.mat(name, farbe, glut=glut))
    o.color, o.parent = farbe, eltern
    return o


def scheibe(r, n=20):
    return [(r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)) for i in range(n)]


def keil(r, breite):
    """Tortenstueck, Spitze im Ursprung, zeigt nach -y."""
    k = [(0, 0)]
    for i in range(6):
        a = -math.pi / 2 - breite / 2 + breite * i / 5
        k.append((r * math.cos(a), r * math.sin(a)))
    return k


def netz(halter):
    """Alles unter halter zu einem einzigen Netz, Ursprung ist der Halter. Der
    Halter und seine Teile verschwinden. Mit kopie() beliebig oft aufstellen."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv, bm, plaetze = halter.matrix_world.inverted(), bmesh.new(), {}
    teile = [o for o in halter.children_recursive if o.type == 'MESH']
    for o in teile:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(inv @ o.matrix_world)
        von = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        platz = plaetze.setdefault(o.data.materials[0], len(plaetze))
        for i in range(von, len(bm.faces)):
            bm.faces[i].material_index = platz
        ev.to_mesh_clear()
    me = bpy.data.meshes.new(halter.name)
    bm.to_mesh(me)
    bm.free()
    for m in plaetze:
        me.materials.append(m)
    for o in halter.children_recursive + [halter]:
        bpy.data.objects.remove(o)
    return me


def kopie(me, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, eltern=None, name="kopie"):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale, o.parent = loc, rot, (s, s, s), eltern
    return o


def text(inhalt, loc, groesse, farbe, eltern=None, rot=(math.pi / 2, 0, 0), breit=None):
    """Schrift in der Szene, nur wo sie zum Bild gehoert (Tafel, Zettel).
    breit begrenzt die Breite, der Text wird dann kleiner."""
    import os
    k = bpy.data.curves.new("text", 'FONT')
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schriften", "Montserrat-Black.ttf")
    k.font = next((f for f in bpy.data.fonts if f.filepath == pfad), None) or bpy.data.fonts.load(pfad)
    k.body, k.size, k.align_x, k.align_y = inhalt, groesse, 'CENTER', 'CENTER'
    k.extrude = 0.004
    k.materials.append(F.mat("schrift", farbe))
    o = bpy.data.objects.new("text", k)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, eltern
    if breit:
        bpy.context.view_layer.update()
        if o.dimensions.x > breit:
            k.size *= breit / o.dimensions.x
    return o
