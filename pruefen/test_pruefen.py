import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooks
import profil

SCHLECHT = [
    "Hey guys, today I want to tell you about a weird little town.",
    "In this video we look at a very strange place.",
    "Have you ever wondered what it is like to live somewhere else?",
    "Stop scrolling, my grandma ate a cake because nobody stopped her!",
    "This is a story about a place where things are a bit different.",
    "It was a beautiful morning and the sun was shining over the houses.",
    "Let me show you something really interesting about my town.",
    "So there is this town, and it is kind of weird, and then one day something happened.",
]
GUT = [  # von Selim abgenommene Anfaenge, Folge 1 bis 7
    "In this town, nobody turns the light off. Ever.",
    "In this town, every family sets one plate too many.",
    "In this town, nobody ever says goodbye.",
    "In this town, every clock is wrong. On purpose.",
    "There are thirty kids in my class, and every single one is called Sam.",
    "My grandma ate the last slice of cake, and it ruined her life.",
    "My bedroom moved to Spain because my grandma didn't knock.",
]


class Hooks(unittest.TestCase):
    def test_schlecht(self):
        for s in SCHLECHT:
            self.assertEqual(hooks.satz_pruefen(s)["urteil"], "schwach", s)

    def test_gut(self):
        for s in GUT:
            self.assertNotEqual(hooks.satz_pruefen(s)["urteil"], "schwach", s)

    def test_folge(self):
        with tempfile.TemporaryDirectory() as d:
            for f, t in (("e01", "In this town, a\nEnd."), ("e02", "In this town, b\nWhy?")):
                os.mkdir(os.path.join(d, f))
                with open(os.path.join(d, f, "script.txt"), "w") as h:
                    h.write(t)
            self.assertEqual(len(hooks.folge_pruefen(d, "e01")["hinweise"]), 2)
            self.assertIn("e01", hooks.folge_pruefen(d, "e02")["hinweise"][-1])


class YT:
    uploads = "U"

    def __init__(self, text, privat=False):
        self.text, self.sicht = text, "private" if privat else "public"

    def get(self, was, **_):
        return {"items": [{
            "channels": {"snippet": {"title": "Rules of Hush", "customUrl": "@rulesofhush", "description": self.text}},
            "playlistItems": {"contentDetails": {"videoId": "x"}},
            "videos": {"snippet": {"publishedAt": "2027-01-01T11:00:00Z"}, "status": {"privacyStatus": self.sicht}},
        }[was]]}


class Profil(unittest.TestCase):
    def test_youtube(self):
        tag = lambda n: datetime.datetime(2027, 1, n, 12, tzinfo=datetime.timezone.utc)
        r = profil.youtube(YT(""), tag(2))
        self.assertEqual((r["text"], r["frisch"], r["bild"]), (False, True, None))
        r = profil.youtube(YT("The rules are dumb."), tag(8))
        self.assertEqual((r["text"], r["frisch"]), (True, False))
        self.assertFalse(profil.youtube(YT("", privat=True), tag(2))["frisch"])

    def test_stand(self):
        jetzt = datetime.datetime(2027, 1, 2, tzinfo=datetime.timezone.utc)
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(profil.frisch_aus_stand(d, "tiktok", jetzt))
            os.mkdir(os.path.join(d, "stand"))
            with open(os.path.join(d, "stand", "gepostet.json"), "w") as h:
                h.write('{"e01": {"tiktok": {"status": "gepostet", "zeit": 1798801837}}}')
            self.assertTrue(profil.frisch_aus_stand(d, "tiktok", jetzt))
            self.assertFalse(profil.frisch_aus_stand(d, "instagram", jetzt))


if __name__ == "__main__":
    unittest.main()
