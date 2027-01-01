"""Szenen von Folge 5: Klassenzimmer, Babyzimmer, Rathaus, Tassen, Party."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from draussen import strasse, stadttag
from klasse import klassenzimmer, babyzimmer, rathaus
from feier import kueche_party

from gusgegen import gusgegen
from gustasse import tasse5

SETS = dict(szenen.SETS, strasse=strasse, stadttag=stadttag, klassenzimmer=klassenzimmer, babyzimmer=babyzimmer,
            rathaus=rathaus, kueche=kueche_party, gusgegen=gusgegen, tasse5=tasse5)
