"""Alles, was sich in einer Einstellung nicht bewegt, zu wenigen Netzen
zusammenfassen. Jedes Objekt kostet pro Bild einen festen Betrag, deshalb
macht das den Render um ein Vielfaches schneller.

Anders als leben.verfestigen() muss man nicht wissen, was sich bewegt: die
Einstellung wird einmal trocken durchgespielt und verglichen. Die Originale
werden nur aus der Szene ausgehaengt, nicht geloescht, damit posieren()
weiter auf sie zugreifen darf.
"""
import bpy, bmesh


def _stand(o):
    return (tuple(round(v, 5) for z in o.matrix_world for v in z),
            o.hide_render, tuple(round(v, 4) for v in o.color),
            tuple(o.dimensions) if o.modifiers else None,
            o.data.shape_keys is not None)


def zusammenfassen(sc, zeiten, posieren=None):
    netze = [o for o in sc.objects if o.type == 'MESH']
    ruhig = set(netze)
    if posieren:
        erste = None
        for t in zeiten:
            posieren(t)
            bpy.context.view_layer.update()
            neu = {o: _stand(o) for o in ruhig}
            if erste is None:
                erste = neu
            else:
                ruhig = {o for o in ruhig if neu[o] == erste[o]}
    else:
        bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    gruppen = {}
    for o in netze:
        if o not in ruhig or o.hide_render or o.data.shape_keys:
            continue
        if any(m.type not in {'BEVEL', 'SOLIDIFY', 'MIRROR', 'SUBSURF'} for m in o.modifiers):
            continue
        key = (tuple(round(v, 4) for v in o.color), tuple(m.name if m else "" for m in o.data.materials))
        gruppen.setdefault(key, []).append(o)
    for (farbe, _), gruppe in gruppen.items():
        if len(gruppe) < 2:
            continue
        bm = bmesh.new()
        for o in gruppe:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.transform(o.matrix_world)
            bm.from_mesh(me)
            ev.to_mesh_clear()
        netz = bpy.data.meshes.new("ruhig")
        bm.to_mesh(netz)
        bm.free()
        for m in gruppe[0].data.materials:
            netz.materials.append(m)
        n = bpy.data.objects.new("ruhig", netz)
        n.color = farbe
        sc.collection.objects.link(n)
        for o in gruppe:
            # Kinder behalten ihren Elter auch, wenn er ausgehaengt ist
            for c in list(o.users_collection):
                c.objects.unlink(o)
    return len([o for o in sc.objects if o.type == 'MESH'])
