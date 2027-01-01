"""Szenen von Folge 4: Uhrenladen, Besprechung, Strasse und Stadt bei Tag."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from draussen import strasse, stadttag
from uhren import uhrenladen
from besprechung import besprechung

from gusgegen import gusgegen
from gusmonday import strasse4, monday4

SETS = dict(szenen.SETS, strasse=strasse, stadttag=stadttag, uhrenladen=uhrenladen, besprechung=besprechung,
            gusgegen=gusgegen, strasse4=strasse4, monday4=monday4)
