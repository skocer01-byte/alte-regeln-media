"""Szenen von Folge 13: nie zurueckwinken."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import winken as W

from gusgegen import gusgegen
from gusregen import regen13
from ohnegus import ohne_gus

SETS = dict(szenen.SETS, strasse=ohne_gus(W, W.strasse13), haltestelle=ohne_gus(W, W.haltestelle13), rathaus=W.rathaus13, kueche=W.kueche13, feld=W.feld13, schatten=W.schatten, bett=W.bett,
            gusgegen=gusgegen, regen13=regen13)
