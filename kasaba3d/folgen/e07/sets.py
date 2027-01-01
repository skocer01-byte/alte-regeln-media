"""Szenen von Folge 7: Flur, lebende Moebel, Wiese, Strasse."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen, draussen
from draussen import stadttag
from zimmer import flur, moebel, feld, strasse7


def strasse(aktion="huepft", **kw):
    return strasse7(aktion) if aktion in ("huepft", "schleicht", "gustuer") else draussen.strasse(aktion, **kw)


from gusgegen import gusgegen
from gusstrand import strand

SETS = dict(szenen.SETS, strasse=strasse, stadttag=stadttag, flur=flur, moebel=moebel, feld=feld, gusgegen=gusgegen, strand=strand)
