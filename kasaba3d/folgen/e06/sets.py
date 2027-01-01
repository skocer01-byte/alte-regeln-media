"""Szenen von Folge 6: letzter Keks, Parkplatz, Rathaus, Oma, Kevin."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from draussen import strasse, stadttag, haltestelle
from klasse import rathaus
from feier import kueche_party
from verkehr import parkplatz, bus
from omi import schlange, messer
from zimmer import flur

from gusgegen import gusgegen
from gusschlange import schlange6

SETS = dict(szenen.SETS, strasse=strasse, stadttag=stadttag, haltestelle=haltestelle, rathaus=rathaus, kueche=kueche_party,
            parkplatz=parkplatz, bus=bus, schlange=schlange, messer=messer, flur=flur, gusgegen=gusgegen, schlange6=schlange6)
