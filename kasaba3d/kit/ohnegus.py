"""Gus kommt erst nach seiner Vorstellung ins Bild. Aeltere Szenen, in denen er
im Hintergrund steht, laufen davor mit einem Nachbarn an seiner Stelle."""
import functools, types


def ohne_gus(modul, szene, wer="nachbar"):
    @functools.wraps(szene)
    def gebaut(*a, **k):
        from regie import P
        echt = modul.G
        modul.G = types.SimpleNamespace(bauen=lambda pos=(0, 0, 0), tun=None, drehung=0.0, **kw: P(
            wer, pos[0], pos[1], drehung or 0.0, "schreck", z=pos[2]))
        try:
            return szene(*a, **k)
        finally:
            modul.G = echt
    return gebaut
