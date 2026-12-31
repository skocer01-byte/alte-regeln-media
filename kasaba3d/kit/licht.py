"""Licht fuer den Endrender mit EEVEE.

raum.py setzt die Lampen, aber in EEVEE reicht das nicht: die Birnen selbst
sind nur gelb gefaerbt und leuchten nicht, und die Lampen sind fuer Raeume
dieser Groesse zu schwach. Hier wird beides angehoben, ohne die Sets zu
aendern. In Workbench hat das alles keine Wirkung.
"""
import bpy

LEUCHTET = {"birne": 14.0, "laternenkopf": 9.0, "hausfenster": 3.2, "lampenschirm": 2.6}


def setzen(sc, lampen=7.0, fuell=1.0, hinter_kamera=None):
    for m in bpy.data.materials:
        stamm = m.name.split(".")[0]
        if stamm not in LEUCHTET or not m.use_nodes:
            continue
        r, g, b, _ = m.diffuse_color
        if not (r > 0.75 and r > b * 1.4):    # ausgeschaltete Birnen bleiben dunkel
            continue
        n = m.node_tree.nodes.get("Principled BSDF")
        if n:
            n.inputs["Emission Color"].default_value = (r, g * 0.92, b * 0.8, 1)
            n.inputs["Emission Strength"].default_value = LEUCHTET[stamm]
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and not o.data.get("angehoben"):
            if o.data.energy < 60:
                # Fensterlampen. In der Stadt sind es ueber hundert, mit
                # Schatten laeuft EEVEEs Schattenspeicher voll.
                o.data.use_shadow = False
            o.data.energy *= lampen * (0.4 if o.data.energy < 60 else 1.0)
            # Kraeftiges Orange gegen blaue Nacht, das macht das Bild bunt
            r, g, b = o.data.color
            o.data.color = (r, g * 0.86, b * 0.66)
            o.data["angehoben"] = True
    # Fuelllicht aus Kamerarichtung, sonst saufen die Gesichter ab. Eine Sonne
    # und keine Flaeche: die waere in Nahaufnahmen viel heller als in Totalen.
    # Brennt in der Szene keine Lampe, wird es schwaches kaltes Mondlicht.
    if fuell and hinter_kamera is not None:
        an = any(o.type == 'LIGHT' and not o.hide_render and o.data.energy > 1
                 for o in bpy.data.objects)
        if not an and sc.world and sc.world.use_nodes:
            sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
        d = bpy.data.lights.new("fuelllicht", 'SUN')
        d.energy = (1.2 if an else 0.55) * fuell
        d.color = (1.0, 0.86, 0.68) if an else (0.45, 0.60, 1.0)
        d["angehoben"] = True
        d.use_shadow = False
        o = bpy.data.objects.new("fuelllicht", d)
        sc.collection.objects.link(o)
        o.parent = hinter_kamera
        o.rotation_euler = (-0.35, 0.45, 0)
