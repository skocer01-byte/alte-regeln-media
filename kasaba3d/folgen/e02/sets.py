"""Szenen von Folge 2. Neu ist die Kueche, der Rest sind Varianten der
gemeinsamen Szenen: stadt(tanz=True), stadt(mit_gans=True),
laden(aktion="handschlag"), gusfenster(aktion="aufreissen"),
streit(gegner="gans")."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from kueche import kueche
from gusgegen import gusgegen
from gansfolge import gansauto, kueche2

SETS = dict(szenen.SETS, kueche=kueche, gusgegen=gusgegen, gansauto=gansauto, kueche2=kueche2)
