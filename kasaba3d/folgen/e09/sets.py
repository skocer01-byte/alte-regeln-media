"""Szenen von Folge 9: niemand darf gewinnen, die Gans regiert."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from draussen import stadttag
from tueren import stubentuer
import wahl

from gusgegen import gusgegen
from klasse import klassenzimmer
from gusschwester import schwester9

SETS = dict(szenen.SETS, stadttag=stadttag, stubentuer=stubentuer, sieg=wahl.sieg, feld=wahl.wiese, klub=wahl.klub,
            strasse=wahl.strasse9, rathaus=wahl.amt, haltestelle=wahl.haltestelle9, kueche=wahl.kueche9,
            gusgegen=gusgegen, klassenzimmer=klassenzimmer, schwester9=schwester9)
