"""python3 trends/test_suche.py, ohne Netz."""
import datetime
import os
import tempfile
import unittest

import suche


class Weg(Exception):
    code = 403


class Kanal:
    id = "ich"

    def __init__(self, videos, kommentar_fehler=None):
        self.videos, self.fehler, self.rufe = videos, kommentar_fehler, []

    def get(self, was, **p):
        self.rufe.append((was, p))
        if was == "search":
            return {"items": [{"id": {"videoId": v["id"]}} for v in self.videos]}
        if was == "videos":
            return {"items": [v for v in self.videos if v["id"] in p["id"].split(",")]}
        if was == "channels":
            return {"items": [{"id": "k", "statistics": {"subscriberCount": "12"}}]}
        if self.fehler:
            raise self.fehler
        return {"items": []}


def video(vid, titel="In this town, soup is illegal", aufrufe=5, kanal="k", d="PT50S", ton="en"):
    return {"id": vid, "snippet": {"title": titel, "description": "", "channelId": kanal, "channelTitle": "K",
                                   "publishedAt": "2026-12-20T00:00:00Z", "defaultAudioLanguage": ton},
            "statistics": {"viewCount": str(aufrufe)}, "contentDetails": {"duration": d}}


JETZT = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)
A = [{"q": "x", "tage": 30}]


class Tests(unittest.TestCase):
    def test_dauer(self):
        self.assertEqual([suche.dauer(x) for x in ("PT1M5S", "PT59S", "PT1H", "P0D", None)], [65, 59, 3600, 0, 0])

    def test_filter_und_reihenfolge(self):
        y = Kanal([video("klein"), video("gross", aufrufe=9), video("eigen", kanal="ich"), video("lang", d="PT4M"),
                   video("tamil", ton="ta"), video("tr", titel="Bu kasabada her iyilik", ton=None)])
        self.assertEqual([v["id"] for v in suche.sammeln(y, A * 2, JETZT)], ["gross", "klein"])

    def test_zeitraum(self):
        y = Kanal([])
        suche.sammeln(y, A, JETZT)
        self.assertEqual(y.rufe[0][1]["publishedAfter"], "2026-12-02T00:00:00Z")

    def test_fremde_figur(self):
        v = suche.sammeln(Kanal([video("a", "In this town, Patrick rules"), video("b")]), A, JETZT)
        self.assertEqual({x["id"]: x["fremd"] for x in v}, {"a": True, "b": False})

    def test_hoechstens_drei_je_kanal(self):
        v = suche.sammeln(Kanal([video(str(i)) for i in range(6)]), A, JETZT)
        self.assertEqual(len(suche.je_kanal(v, 40)), 3)

    def test_kommentare_aus_ist_kein_fehler(self):
        y = Kanal([video("a")], Weg())
        v = suche.sammeln(y, A, JETZT)
        suche.ergaenzen(y, v, 5, Weg)
        self.assertEqual((v[0]["abos"], v[0]["top_kommentare"]), ("12", []))
        self.assertIn("12 Abos", suche.als_text(v, "x"))

    def test_aufraeumen_nur_alte_eigene(self):
        with tempfile.TemporaryDirectory() as o:
            for n in ("liste_2026-11-01.md", "liste_2026-12-31.md", "ideen.md"):
                open(os.path.join(o, n), "w").close()
            suche.aufraeumen(o, JETZT.timestamp())
            self.assertEqual(sorted(os.listdir(o)), ["ideen.md", "liste_2026-12-31.md"])


if __name__ == "__main__":
    unittest.main()
