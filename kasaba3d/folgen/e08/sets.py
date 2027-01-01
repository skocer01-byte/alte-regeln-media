"""Szenen von Folge 8: der Tuervertreter und vierzig Tueren."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen, zimmer
from draussen import stadttag
from tueren import neuetuer, stubentuer, strasse8

from zimmer import flur
from gusgegen import gusgegen
from gansfolge import kueche2
from gustuer import tuer8
from ohnegus import ohne_gus
import tueren

SETS = dict(szenen.SETS, stadttag=stadttag, moebel=zimmer.moebel, neuetuer=neuetuer, stubentuer=ohne_gus(tueren, stubentuer), strasse=strasse8,
            flur=flur, gusgegen=gusgegen, kueche2=kueche2, tuer8=tuer8)
