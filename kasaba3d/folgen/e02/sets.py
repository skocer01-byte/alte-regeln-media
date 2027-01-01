"""Szenen von Folge 2. Neu ist die Kueche, der Rest sind Varianten der
gemeinsamen Szenen: stadt(tanz=True), stadt(mit_gans=True),
laden(aktion="handschlag"), gusfenster(aktion="aufreissen"),
streit(gegner="gans")."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from kueche import kueche

SETS = dict(szenen.SETS, kueche=kueche)
