# Folge 1 bis 7: der rote Faden

Die Stadt heißt Hush, der Kanal Rules of Hush. Der erste Satz bleibt immer
"In this town ...", der Name fällt höchstens einmal, meist im Geheimnis.

Jede Folge steht für sich, aber zusammen verliert der Erzähler nacheinander
seine Leute. Der Haken einer Folge ist immer die Regel der nächsten.

| Folge | Regel (erster Satz) | Wer bricht sie | Ausgang | Haken |
|---|---|---|---|---|
| 1 | nobody turns the light off | Schwester | weg, ihr Schatten steht im Zimmer | Mama deckt weiter für sie |
| 2 | every family sets one plate too many | Mama | weg | das Wort "goodbye" |
| 3 | nobody ever says goodbye | bester Freund | vergessen, will aber seine Taschenlampe zurück | Treffen um drei, alle Uhren falsch |
| 4 | every clock is wrong | Opa | zweimal am Tag eine Minute da | er sagt den echten Namen |
| 5 | every child is called Sam | Tante | Sam kommt zurück, vermutlich | der letzte Laib Brot |
| 6 | nobody takes the last one | Oma | gerettet | Anklopfen am leeren Zimmer |
| 7 | you knock before you enter an empty room | Papa | offen | Hand am Schalter, die Kommentare raten |

Folge 7 dreht Folge 1 um: Das Licht hält nicht nur die Schatten flach,
sondern auch die Schwester. Folge 8 kann aufgreifen, was die Kommentare sagen.

Wiederkehrender Satz vor dem Geheimnis, bitte nicht ändern:
"Here is what nobody tells you until you are old enough." Nur Folge 7 bricht
ihn absichtlich: "no matter how old you get".

## Feste Figuren
Werte für `F.figur`. Nicht je Folge ändern.

| Figur | Aussehen |
|---|---|
| Erzähler | Kind, gross 0.85, grüner Kapuzenpulli (0.30, 0.52, 0.36), Haare kurz braun. Immer von hinten oder nur Hände, nie das Gesicht |
| Schwester | wie in e01/sets.py, gelber Pulli, lange braune Haare, gross 0.82 |
| Mama | Haare lang braun, Hemd weinrot (0.56, 0.24, 0.28) |
| Papa | Haare kurz schwarz, Hemd blaugrau (0.36, 0.44, 0.56) |
| Freund | gross 0.85, Haare stacheln blond, Hemd hellblau (0.46, 0.68, 0.82) |
| Opa | Haare kurz grau, Hemd braun (0.48, 0.36, 0.26), Schnauzer NEIN, der gehört Gus |
| Tante | Haare lang rot, Hemd violett (0.48, 0.36, 0.58) |
| Kleiner Sam | gross 0.60, Haare kurz rot, Hemd weiß |
| Oma | Haare lang grau, Hemd altrosa (0.74, 0.50, 0.52) |

## Was neu gebaut werden muss, nach Nutzen sortiert

| Neu | Gebraucht in | Aufwand |
|---|---|---|
| Set `kueche`: Esstisch, vier Stühle, Spüle, Teller | 2, 6 | mittel |
| Set `strasse_tag`: `gasse` mit hellem Himmel, Haustüren, optional Schnee und Lücken | 3, 5, 6 | klein |
| Teil `teller`, `salzstreuer` | 2 | klein |
| Teil `lastwagen` | 3, 5 | mittel |
| Teil `uhr` mit einstellbaren Zeigern | 4 | klein |
| Set `uhrenladen`: `laden` mit Uhren statt Kisten, Werkbank | 4 | klein |
| Set `klassenzimmer`: Pulte, Tafel | 5 | mittel |
| Teil `brunnen` mit Seil | 5 | klein |
| Teil `brotlaib`, ganz und halb | 5, 6 | klein |
| Teil `leiter` | 3 | klein |
| `schatten(figur)`: flache dunkle Silhouette an der Wand | 7, in 1 auch brauchbar | klein |
| Lichtschalter und Hand in Nahaufnahme | 7 | klein |
| Sitzhaltung für Figuren (Beine nach vorn) | 2, 4, 7 | mittel |

Reihenfolge zum Bauen: Sitzhaltung und Küche zuerst, weil Folge 2
als Nächstes dran ist.
