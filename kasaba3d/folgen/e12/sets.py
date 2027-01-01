"""Szenen von Folge 12: du rufst dich selbst an."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import anrufe

from gusgegen import gusgegen
from gusanruf import gus12
from ohnegus import ohne_gus

SETS = dict(szenen.SETS, zimmer=anrufe.zimmer12, kueche=ohne_gus(anrufe, anrufe.kueche12), papas=ohne_gus(anrufe, anrufe.papas), strasse=anrufe.strasse12,
            gusgegen=gusgegen, gus12=gus12)
