"""Letzter Schliff am Licht fuer den Endrender mit EEVEE.

Lampen, Farben und Leuchten setzen die Szenen selbst und duerfen sie auch
bewegen (Licht aus). Deshalb wird hier nichts an ihren Werten gedreht, nur
Belichtung, Fuelllicht und die Zahl der Schatten.
"""
import bpy

SCHATTEN_HOECHSTENS = 14     # darueber laeuft EEVEEs Schattenspeicher voll


def setzen(sc, belichtung=0.0, fuell=1.0, hinter_kamera=None):
    sc.view_settings.exposure = belichtung
    lampen = sorted((o for o in sc.objects if o.type == 'LIGHT'),
                    key=lambda o: -o.data.energy)
    for o in lampen[SCHATTEN_HOECHSTENS:]:
        o.data.use_shadow = False
    # Fuelllicht aus Kamerarichtung, sonst saufen die Gesichter ab. Eine Sonne
    # und keine Flaeche: die waere in Nahaufnahmen viel heller als in Totalen.
    if fuell and hinter_kamera is not None:
        d = bpy.data.lights.new("fuelllicht", 'SUN')
        d.energy, d.color, d.use_shadow = 0.25 * fuell, (1.0, 0.90, 0.80), False
        o = bpy.data.objects.new("fuelllicht", d)
        sc.collection.objects.link(o)
        o.parent = hinter_kamera
        o.rotation_euler = (-0.35, 0.45, 0)
