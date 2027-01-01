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
| 8 | never open the door to a stranger | Papa | der Türvertreter verkauft nichts, er hat sich 1981 verlaufen | ihm die eigene Tür verkaufen, daher die Schilder |
| 9 | nobody is allowed to win | Schwester | wer gewinnt, ist Bürgermeister | best of three, und die Gans spielt immer Papier |
| 10 | never finish the birthday song | Opa | man altert vom Lied, nicht von der Zeit | rückwärts singen, Opa wird dabei sechs |
| 11 | on Wednesdays the floor is lava | Mama | ein Kind hat nie Stopp gesagt, es war Opa | Auszeit mit dem T |
| 12 | never answer your own number | Papa | dein Ich von morgen will nur nicht abspülen | "I will do it tomorrow" |
| 13 | never wave back too early | Tante | Peinlichkeit ist hier Wetter | das Winken zur Frisur machen |
| 14 | never say it could be worse | Mama | Linda im Keller hält es für eine Bestellung | Suppe bestellen |
| 15 | never believe what you see online | Oma, und Gus fällt rein | das ganze Internet ist die Gans | "Source?" fragen |

Folge 8 öffnet die Tür aus Folge 7. Ab Folge 8 bleibt Opa sechs Jahre alt,
sobald Folge 10 gelaufen ist, und die Gans ist ab Folge 9 im Amt. Folge 14
endet mit einer Mappe auf Lindas Tisch, auf der "tomorrow" steht, in Folge 15
bekommt Oma am nächsten Tag WLAN. Folge 15 ist Selims Idee, nur hier steht Gus im
Mittelpunkt. Sie endet mit der Regel für Folge 16: keine schlechte Bewertung.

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
| salesman | Türvertreter, schrill und viel zu fröhlich (Folge 8) |
| mayor | erleichterter Beamter (Folge 9) |
| linda | gelangweilte Bürostimme (Folge 14) |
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
| Gans | weiß, kleine rote Krawatte, ab Folge 9 dazu ein Zylinder |
| Opa ab Folge 10 | gleicher Kopf und gleiches Hemd, gross 0.7, Schulranzen |
| Tante ab Folge 13 | dazu ein kleiner schwarzer Schnauzer |
| Vertreter | Anzug senfgelb, Hut, Koffer |
| Linda | graue Hochsteckfrisur, Brille, Strickjacke beige |
| Tuesday | wie Monday, alles grau |
| Hund | vier Klötze, braun, schaut immer ernst |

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

Für Folge 8 bis 14 geht fast alles mit den vorhandenen Kulissen. Wirklich neu:

| Neu | Folgen |
|---|---|
| Glühender Boden | 10, 11, 14 |
| Regen aus Stäben, weiß oder rot | 13, 14 |
| Türen zum Kopieren, Vertreter, Hund | 8 |
| Zylinder, Anzeigetafel, Brokkoli mit Koffer | 9 |
| Kleiner Opa, Torte mit Kerzen | 10, 11 |
| Handy | 11, 12 |
| Große Frisuren | 13 |
| Wal, Lindas Büro, Linda | 14 |
| Holzfass, Briefkasten, Spielzeugboot, Bildschirmwand | 15 |
