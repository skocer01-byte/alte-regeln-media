"""Wortzeiten einer fertigen Aufnahme bestimmen, ohne Netz und ohne Kosten.

Der Text ist bekannt, PocketSphinx legt ihn nur noch auf den Ton. Das geht mit
jeder Stimme: ElevenLabs, lokale KI oder selbst eingesprochen.
"""
import re, subprocess

# Nur fuer Woerter, die das Woerterbuch nicht kennt. Grob reicht, die Nachbarn halten sie fest.
LAUTE = {"a": "AE", "b": "B", "c": "K", "d": "D", "e": "EH", "f": "F", "g": "G", "h": "HH", "i": "IH", "j": "JH",
         "k": "K", "l": "L", "m": "M", "n": "N", "o": "OW", "p": "P", "q": "K", "r": "R", "s": "S", "t": "T",
         "u": "AH", "v": "V", "w": "W", "x": "K S", "y": "IY", "z": "Z"}
EIGENE = {"wifi": "W AY F AY", "jaxxton": "JH AE K S T AH N", "sicnorp": "S IH K N AO R P",
         "pord": "P AO R D"}


def marken(pfad, text):
    """[(wort, start, ende)] in Sekunden."""
    from pocketsphinx import Decoder
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", pfad, "-f", "s16le", "-ac", "1", "-ar", "16000", "pipe:1"],
                         stdout=subprocess.PIPE, check=True).stdout
    woerter = [w for w in (re.sub(r"[^a-z']", "", x.lower().replace("\u2019", "'")).strip("'")
                           for x in re.split(r"[\s\-]+", text)) if w]
    d = Decoder(samprate=16000, bestpath=False, beam=1e-80, wbeam=1e-60, pbeam=1e-80, loglevel="FATAL")
    for w in set(woerter):
        if d.lookup_word(w) is None:
            d.add_word(w, EIGENE.get(w) or " ".join(LAUTE[c] for c in w if c in LAUTE), True)
    d.set_align_text(" ".join(woerter))
    d.start_utt()
    d.process_raw(pcm, full_utt=True)
    d.end_utt()
    aus = [(re.sub(r"\(\d+\)$", "", s.word), s.start_frame / 100, (s.end_frame + 1) / 100)
           for s in d.seg() or [] if not re.match(r"[<\[(]", s.word)]
    if [a[0] for a in aus] != woerter:
        raise SystemExit(f"{pfad} passt nicht zum Text. Erkannt wurden {len(aus)} von {len(woerter)} Woertern. "
                         "Wurde etwas anderes gesprochen, als im Skript steht?")
    return aus
