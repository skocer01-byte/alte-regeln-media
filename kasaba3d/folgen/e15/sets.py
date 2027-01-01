"""Szenen von Folge 15: glaub nie dem Internet."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import internet as I, wahl

from gusgegen import gusgegen
from gusnetz import netz15

SETS = dict(szenen.SETS, strasse=I.strasse15, fenster=wahl.strasse9, zimmer=I.zimmer15, kapelle=I.kapelle15, babyzimmer=I.babyzimmer15,
            rathaus=I.rathaus15, gusfenster=I.gusfenster15, teich=I.teich,
            gusgegen=gusgegen, netz15=netz15)
