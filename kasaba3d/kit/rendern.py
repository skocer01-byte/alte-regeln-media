"""Zwei Renderprofile: schnelle Vorschau hier, volle Qualitaet bei Selim.

GEMESSEN am Gassen-Set (1197 Objekte, 720x1280, zwei CPU-Kerne, Workbench):

    alles an, AA 16            12.58 s/Bild
    ohne Schatten               4.17 s/Bild
    ohne Cavity                11.44 s/Bild
    ohne Schatten, ohne Cavity  3.18 s/Bild
    alles an, AA 8              6.52 s/Bild
    alles an, AA 5              4.55 s/Bild

Die Zeit steckt fast vollstaendig in Schatten mal Kantenglaettung: AA 16
heisst sechzehn Durchgaenge, und die Schatten werden in jedem neu gerechnet.
Cavity ist fast umsonst.

Daraus folgt NICHT, dass die Sets zu aufwendig sind. Workbench rechnet
Schatten auf der CPU. EEVEE rastert sie auf der Grafikkarte, deshalb laeuft
der Endrender auf Selims Rechner und hier nur die Vorschau.
"""
import bpy, os


def vorschau(sc, x=720, y=1280, schatten=True, aa='8'):
    """Fuer Standbilder und kurze Testclips auf zwei Kernen.

    Fuer ein einzelnes Standbild ist die Zeit egal, da ruhig schatten=True
    und AA 16. Fuer eine Testsequenz schatten=False setzen, das ist der
    groesste Hebel."""
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.view_settings.view_transform = 'Standard'   # AgX macht Workbench flau
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'MATERIAL'   # wie im Endrender, dort zaehlt auch das Material
    sh.show_shadows = schatten
    sh.shadow_intensity = 0.26
    sh.show_cavity = True
    sh.cavity_type = 'BOTH'
    sh.curvature_ridge_factor = 0.5
    sh.curvature_valley_factor = 0.8
    sh.show_specular_highlight = True
    sc.display.render_aa = aa
    sc.render.resolution_x, sc.render.resolution_y = x, y
    return sc


def final(sc, x=1080, y=1920, samples=48):
    """EEVEE, fuer Selims Rechner mit der RX 9070 XT.

    Hier im Arbeitsbereich laeuft das NICHT: ohne Grafikkarte scheitert die
    Vulkan-Initialisierung und EEVEE ist gar nicht waehlbar. Der Aufruf ist
    trotzdem Teil der Pipeline, damit zuhause nichts von Hand eingestellt
    werden muss.

    Erst hier wirken die Lichtquellen, die raum.py mit jeder Lampe setzt.
    In Workbench sind sie wirkungslos, dort leuchtet ein fest eingebautes
    Studiolicht. Deshalb sehen die brennenden Fenster in den Vorschauen
    flach aus und die Decke schwarz."""
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = name
            break
        except TypeError:
            continue
    else:
        raise RuntimeError(
            "EEVEE ist auf diesem Rechner nicht waehlbar, vermutlich keine "
            "Grafikkarte. Fuer eine Vorschau vorschau() nehmen.")
    ee = sc.eevee
    for attr, wert in (("taa_render_samples", samples),
                       ("use_shadows", True),
                       ("use_raytracing", True),
                       ("use_volumetric_lights", False)):
        if hasattr(ee, attr):
            setattr(ee, attr, wert)
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.film_transparent = False
    # Die Namen der Looks wechseln zwischen Blender-Versionen, ein falscher
    # bricht den Render ab. Also der Reihe nach probieren.
    for look in (os.environ.get('LOOK', 'AgX - Medium High Contrast'), 'AgX - Punchy', 'None'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            continue
    return sc


def sequenz(sc, zeichnen, bilder, pfad, fps=30):
    """Eine Szene ueber bilder Frames rendern.

    zeichnen(i, t) wird je Bild aufgerufen, t laeuft 0 bis 1. Dieselbe
    Konvention wie in der 2D-Pipeline, damit beide gleich zu bedienen sind.
    """
    import os
    os.makedirs(pfad, exist_ok=True)
    for i in range(bilder):
        zeichnen(i, i / max(1, bilder - 1))
        sc.render.filepath = os.path.join(pfad, "%04d" % i)
        bpy.ops.render.render(write_still=True)
    return bilder
