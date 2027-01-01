"""Szenen von Folge 11: der Boden ist Lava."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import lava

from gusgegen import gusgegen
from guslava import lava11


def _ohne_gus(modul, f, wer):
    """Gus kommt erst nach seiner Vorstellung ins Bild, hier steht jemand anders."""
    import types
    from regie import P

    def szene(*a, **k):
        echt = modul.G
        modul.G = types.SimpleNamespace(bauen=lambda pos=(0, 0, 0), tun=None, drehung=0.0, **kw: P(wer, pos[0], pos[1], drehung or 0.0, "schreck", z=pos[2]))
        try:
            return f(*a, **k)
        finally:
            modul.G = echt
    szene.__doc__ = f.__doc__
    return szene


SETS = dict(szenen.SETS, strasse=_ohne_gus(lava, lava.strasse11, "nachbarin2"), bus=lava.bus11, laden=lava.laden11, hochzeit=lava.hochzeit, stube=lava.stube11, frueher=lava.frueher,
            gusgegen=gusgegen, lava11=lava11)
