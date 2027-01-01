"""Szenen von Folge 16: Fries Friday."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from szenen import *          # noqa: F401,F403
import szenen
from gusgegen import gusgegen
from gusfries import fries16

SETS = dict(szenen.SETS, gusgegen=gusgegen, fries16=fries16)
