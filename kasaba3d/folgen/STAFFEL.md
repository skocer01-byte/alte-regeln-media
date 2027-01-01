# Folgen im Überblick

Folge 1 ist seit 1.1.2027 online und bleibt. Folge 2 bis 16 sind danach neu
geschrieben worden, Aufbau siehe STRUKTUR.md. Jede Folge steht für sich, die
Reihenfolge ist frei.

| Folge | Regel | Gegner von Gus | Ergebnis |
|---|---|---|---|
| 2 | rühr den Teller der Gans nicht an | die Gans | verloren, er hängt laminiert am Kühlschrank |
| 3 | sag nie goodbye | Oma, die nicht geht | gewonnen, sie läuft ihm seitdem nach |
| 4 | jede Uhr ist falsch | Monday | gewonnen, er wird selbst ein bisschen Monday |
| 5 | alle heißen Sam | vier Millionen Tassen | gewonnen, nur er heißt jetzt Sam |
| 6 | nimm nie das Letzte | eine drei Meilen lange Warteschlange | verloren, aber Oma ist frei |
| 7 | klopf vor leeren Zimmern | Möbel am Strand in Spanien | gewonnen, er bleibt dort |
| 8 | mach keinem Fremden auf | der Türvertreter | gewonnen, sein Haus hat keine Tür |
| 9 | keiner darf gewinnen | die kleine Bürgermeisterin | verloren, auch gegen die Gans |
| 10 | sing das Geburtstagslied nie zu Ende | eine Torte mit Fäusten | gewonnen, danach ist er sechs |
| 11 | mittwochs ist der Boden Lava | der Fußboden | gewonnen, er muss das T für immer halten |
| 12 | geh nie an deine eigene Nummer | neunzig Gus aus der Zukunft | gewonnen, dann ruft sein altes Ich an |
| 13 | wink nie dem Falschen zurück | eine Wolke und ein Tornado | gewonnen, dann winkt er selbst falsch |
| 14 | sag nie, es könnte schlimmer sein | neun Wale und Linda | gewonnen, dann sagt er selbst den Satz |
| 15 | glaub nichts aus dem Internet | die Gans hinter dem Internet | reingefallen, das Boot ist vier Zentimeter lang |
| 16 | freitags muss jeder Pommes essen | eine Fritteuse auf Hühnerbeinen | gewonnen, er ist jetzt goldbraun |

## Sprecher
Stehen je Folge in `ton.json` unter `sprecher`, Zeilennummern ab 1. Ohne
Eintrag spricht der Erzähler. Eine Zeile hat genau einen Sprecher. Erlaubt sind
nur die Namen aus `ton/stimmen.json`.

| Figur | Art |
|---|---|
| gus | brüllt fast immer, zwei bis vier Zeilen je Folge |
| salesman | Türvertreter, schrill und viel zu fröhlich (Folge 8) |
| mayor | erleichterter Beamter (Folge 9) |
| linda | gelangweilte Bürostimme (Folge 14) |
| goose | vornehm, passiv aggressiv |
| monday | gut gelaunter Büromensch |
| dad | sehr höflich |
| grandma, grandpa, sister, mom, teacher, chair | je eine kurze Zeile |

## Festes Aussehen
| Figur | Aussehen |
|---|---|
| Erzähler | Kind, gross 0.85, grüner Kapuzenpulli, von hinten |
| Schwester | wie in e01/sets.py |
| Mama | Haare lang braun, Hemd weinrot |
| Papa | Haare kurz schwarz, Hemd blaugrau |
| Opa | Haare kurz grau, Hemd braun, kein Schnauzer, der gehört Gus |
| Oma | Haare lang grau, Hemd altrosa |
| Tante | Haare lang rot, Hemd violett |
| Monday | alles beige, Schlüsselband |
| Gans | weiß, kleine rote Krawatte |
| Vertreter | Anzug senfgelb, Hut, Koffer |
| Linda | graue Hochsteckfrisur, Brille, Strickjacke beige |
| Tuesday | wie Monday, alles grau |
| Hund | vier Klötze, braun, schaut immer ernst |

## Was neu gebaut werden muss
Steht je Folge am Ende von `bauen.md`. Gus spielt fast überall in `gusgegen`
(platzt, tauziehen, jagd, riese, reitet, verschluckt, auge, gewinnt, verliert).
`vorstellung` und `helm` kommen in jeder Folge bei Beat 4.
