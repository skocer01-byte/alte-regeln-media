# Folge 1 bis 7: der rote Faden

Die Stadt heißt Hush, der Kanal Rules of Hush. Ton: lustig, absurd, brainrot.
Der Erzähler erzählt völligen Unsinn todernst, das ist der Witz. Kein Grusel.

Folge 1 bis 4 beginnen mit "In this town", ab Folge 5 zieht jeweils der
absurdeste Satz, die Regel folgt direkt danach.

Jede Folge steht für sich. Der Haken ist immer die Regel der nächsten Folge.

| Folge | Regel | Wer bricht sie | Was dahintersteckt | Schlupfloch |
|---|---|---|---|---|
| 1 | nobody turns the light off | Schwester | Schatten sind arbeitslos und ziehen ein | zwei Birnen, die Schatten streiten |
| 2 | one plate too many | Mama | die Stadt gehört einer Gans, Essen ist Miete | laminierte Lasagne |
| 3 | nobody says goodbye | Papa | ein Abschied fängt das Gespräch erst an | mitten im Satz gehen |
| 4 | every clock is wrong | Opa | alle verstecken sich vor Monday | Mittagspause, daher die Sandwiches |
| 5 | every child is called Sam | Tante | vier Millionen Tassen, keine Rückgabe | zweite Vornamen |
| 6 | nobody takes the last one | Oma | wer das Letzte isst, ist das Letzte | halbieren, und Kevin stellt sich hinten an |
| 7 | knock before an empty room | Oma | Zimmer sind Angestellte in der Pause | Trinkgeld |

Folge 7 endet mit "Should I open it?". Folge 8 kann nehmen, was die
Kommentare sagen.

## Baumuster, bitte beibehalten
- Im Alltag (Beat 2) steht ein Detail, das erst das Schlupfloch erklärt: die
  zweite Birne, das flache Essen, die Sandwiches, die kleinen Messer.
- "Here is what nobody tells you until you are old enough." leitet das
  Geheimnis ein. Immer gleich.
- Die Schlussfrage kann jeder in wenigen Wörtern beantworten.
- Wiederkehrend: Kevin, die Gans, Lasagne, der Bürgermeister, der alles
  verbockt.

## Sprecher
Stehen je Folge in `ton.json` unter `sprecher`, Zeilennummern ab 1. Ohne
Eintrag spricht der Erzähler. Eine Zeile hat genau einen Sprecher. Erlaubt sind
nur die Namen aus `ton/stimmen.json`.

| Figur | Art |
|---|---|
| kevin | tiefenentspannt, halb verschlafen |
| gus | brüllt immer, höchstens eine Zeile je Folge |
| goose | vornehm, passiv aggressiv |
| monday | gut gelaunter Büromensch |
| dad | sehr höflich |
| grandma, grandpa, sister, mom, teacher, chair | je eine kurze Zeile. In Folge 5 spricht mom die Tante und chair das Baby (tiefe Butlerstimme, das ist der Witz) |

## Festes Aussehen
| Figur | Aussehen |
|---|---|
| Erzähler | Kind, gross 0.85, grüner Kapuzenpulli, von hinten |
| Schwester | wie in e01/sets.py |
| Kevin | Schatten der Schwester aus Folge 1, breites Grinsen |
| Mama | Haare lang braun, Hemd weinrot |
| Papa | Haare kurz schwarz, Hemd blaugrau |
| Opa | Haare kurz grau, Hemd braun, kein Schnauzer, der gehört Gus |
| Oma | Haare lang grau, Hemd altrosa |
| Tante | Haare lang rot, Hemd violett |
| Monday | alles beige, Schlüsselband |
| Gans | weiß, kleine rote Krawatte |

## Was neu gebaut werden muss, nach Nutzen sortiert
| Neu | Folgen |
|---|---|
| `kueche` mit Tisch, Stühlen, Tür | 2, 3, 5, 6, 7 |
| Tageslicht für `gasse` | 3, 4, 5, 6, 7 |
| Figur Gans | 2, 3 |
| Sitzhaltung | 2, 3, 4, 5 |
| Haltestelle | 3, 6 |
| Uhren und `uhrenladen` | 3, 4 |
| Stuhlkreis `besprechung` | 4 |
| `klassenzimmer` | 5 |
| Tasse, Auto, `feld`, lebende Möbel | je eine Folge |
