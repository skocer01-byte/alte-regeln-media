"""Szenen von Folge 10: das Geburtstagslied."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import geburtstag as GB

from gusgegen import gusgegen
from gustorte import torte10

from ohnegus import ohne_gus

SETS = dict(szenen.SETS, kueche=ohne_gus(GB, GB.kueche10, "nachbar"), kapelle=GB.kapelle10, klasse=GB.klasse10, uhrmann=GB.uhrmann, flur=GB.flur10,
            gusgegen=gusgegen, torte10=torte10)
