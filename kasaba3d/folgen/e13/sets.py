"""Szenen von Folge 13: nie zurueckwinken."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import winken as W

SETS = dict(szenen.SETS, strasse=W.strasse13, haltestelle=W.haltestelle13, rathaus=W.rathaus13, kueche=W.kueche13, feld=W.feld13, schatten=W.schatten, bett=W.bett)
