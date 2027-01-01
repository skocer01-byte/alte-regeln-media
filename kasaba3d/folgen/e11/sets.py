"""Szenen von Folge 11: der Boden ist Lava."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import lava

from gusgegen import gusgegen
from guslava import lava11

from ohnegus import ohne_gus

SETS = dict(szenen.SETS, strasse=ohne_gus(lava, lava.strasse11, "nachbarin2"), bus=lava.bus11, laden=lava.laden11, hochzeit=lava.hochzeit, stube=lava.stube11, frueher=lava.frueher,
            gusgegen=gusgegen, lava11=lava11)
