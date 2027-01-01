"""Szenen von Folge 14: es koennte schlimmer sein."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
import schlimmer as SL

from gusgegen import gusgegen
from guslinda import linda14
from ohnegus import ohne_gus

SETS = dict(szenen.SETS, schule=ohne_gus(SL, SL.schule), strasse=ohne_gus(SL, SL.strasse14), wetter=SL.wetter, badewanne=SL.badewanne, kueche=SL.kueche14, montag=SL.montag,
            kevin=SL.kevin14, buero=SL.buero, formular=SL.formular,
            gusgegen=gusgegen, linda14=linda14)
