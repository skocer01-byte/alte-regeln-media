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
    gruppe = [o for o in netze if o in ruhig and not o.hide_render
              and not o.data.shape_keys
              and o.visible_shadow        # Birnen: das Licht sitzt darin, siehe raum.py
              and all(m.type in {'BEVEL', 'SOLIDIFY', 'MIRROR', 'SUBSURF'} for m in o.modifiers)]
    if len(gruppe) < 2:
        return len(netze)
    # Ein einziges Netz mit vielen Materialien. Die Farbe steckt im Material,
    # deshalb muss die Vorschau color_type MATERIAL benutzen.
    bm, plaetze = bmesh.new(), {}
    for o in gruppe:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(o.matrix_world)
        von = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        slots = [plaetze.setdefault(m, len(plaetze)) for m in o.data.materials] or [0]
        for i in range(von, len(bm.faces)):
            f = bm.faces[i]
            f.material_index = slots[min(f.material_index, len(slots) - 1)]
        ev.to_mesh_clear()
    netz = bpy.data.meshes.new("ruhig")
    bm.to_mesh(netz)
    bm.free()
    for m in plaetze:
        netz.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("ruhig", netz))
    for o in gruppe:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    return len([o for o in sc.objects if o.type == 'MESH'])
