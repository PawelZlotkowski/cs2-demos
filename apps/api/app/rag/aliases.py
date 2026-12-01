"""Polish and slang query words -> English search terms for the knowledge cards.

Keys are lower case without Polish diacritics (see ``fold``). A key of four or more letters
also matches longer words (``flesz`` matches ``flesza``, ``fleszem``), so Polish endings need no
list of their own; shorter keys match only the whole word. A value with a space is searched as a
phrase. Expanded terms are added to the query, never replace it. Glossary: research notes,
general_knowledge_and_questions.md section 8; forms marked unsourced there still need a
native player's check.
"""

from __future__ import annotations

_FOLD = str.maketrans("ąćęłńóśźż", "acelnoszz")


def fold(text: str) -> str:
    """Lower case without Polish diacritics, as the FTS tokenizer sees words."""
    return text.lower().translate(_FOLD)


ALIASES: dict[str, tuple[str, ...]] = {
    # Coaching verbs: CT
    "bronic": ("hold", "defend"),
    "broni": ("hold", "defend"),
    "obron": ("hold", "defend"),
    "trzym": ("hold",),
    "kotwic": ("anchor",),
    "odbic": ("retake",),
    "odbij": ("retake",),
    "rotac": ("rotate", "rotation"),
    "rotow": ("rotate", "rotation"),
    "rotka": ("rotate", "rotation"),
    "rotat": ("rotate", "rotation"),
    "stakow": ("stack",),
    "krzyzow": ("crossfire",),
    "ustawien": ("setup", "position"),
    "pozycj": ("position",),
    "wczesn": ("early",),
    "agresj": ("aggression", "aggressive"),
    "agresyw": ("aggression", "aggressive"),
    # Coaching verbs: T
    "wejsc": ("entry", "execute"),
    "wejdz": ("entry", "execute"),
    "wchodz": ("entry", "execute"),
    "wbic": ("entry", "execute"),
    "wbij": ("entry", "execute"),
    "otwieraj": ("entry", "opening"),
    "atak": ("attack", "execute"),
    "egzekuc": ("execute",),
    "zajac": ("take",),
    "zajec": ("take",),
    "przejec": ("take", "control"),
    "kontrol": ("control",),
    "podloz": ("plant",),
    "plant": ("plant",),
    "postplant": ("post plant", "plant"),
    "rushow": ("rush",),
    "lurkow": ("lurk",),
    "kleszcz": ("split",),
    "fejk": ("fake",),
    # Utility
    "flesz": ("flash",),
    "flash": ("flash",),
    "oslepi": ("flash",),
    "molo": ("molotov",),
    "molotow": ("molotov",),
    "molly": ("molotov",),
    "zapalaj": ("molotov",),
    "smok": ("smoke",),
    "dym": ("smoke",),
    "dymek": ("smoke",),
    "dymn": ("smoke",),
    "zadymi": ("smoke",),
    "granat": ("grenade", "utility"),
    "nejd": ("grenade",),
    "nade": ("grenade", "utility"),
    "rzuc": ("throw", "utility"),
    # Dying (ginę, giniemy, zginąłem, umieram)
    "gine": ("die", "death"),
    "gini": ("die", "death"),
    "zgin": ("die", "death"),
    "umier": ("die", "death"),
    "wbic": ("entry", "execute"),
    "wbij": ("entry", "execute"),
    "utili": ("utility",),
    # Economy and rounds
    "eko": ("eco", "save"),
    "ekonom": ("economy",),
    "pistoletow": ("pistol", "pistol round"),
    "pistolowk": ("pistol", "pistol round"),
    "pistolet": ("pistol",),
    "sejw": ("save",),
    "oszczedz": ("save",),
    "fors": ("force",),
    "forsik": ("force",),
    # Fights and roles
    "trejd": ("trade",),
    "wymian": ("trade",),
    "klacz": ("clutch",),
    "clutch": ("clutch",),
    "wychyl": ("peek",),
    "pik": ("peek",),
    "peek": ("peek",),
    "celownik": ("crosshair",),
    "serii": ("spray",),
    "kuca": ("crouch",),
    "ruchu": ("moving", "movement"),
    "awka": ("awp",),
    "snajper": ("awp", "awper"),
    "wspier": ("support",),
    "wsparc": ("support",),
    "anchor": ("anchor",),
    "entry": ("entry",),
    "retake": ("retake",),
    "rozbroj": ("defuse",),
    "paka": ("bomb",),
    "bomba": ("bomb",),
    "bomby": ("bomb",),
    "respie": ("spawn",),
    "respy": ("spawn",),
    "respa": ("spawn",),
    # Sites and callouts (Ancient, Anubis)
    "bs": ("site",),
    "bombsajt": ("site",),
    "bombsite": ("site",),
    "sajt": ("site",),
    "midzie": ("mid",),
    "midem": ("mid",),
    "midu": ("mid",),
    "longa": ("long",),
    "longu": ("long",),
    "konektor": ("connector",),
    "laczni": ("connector",),
    "jaskini": ("cave",),
    "swiatyni": ("temple",),
    "wody": ("water",),
    "woda": ("water",),
    "wodzie": ("water",),
    "ruiny": ("ruins",),
    "ruinach": ("ruins",),
    "paczek": ("donut",),
    "paczka": ("donut",),
    "rampa": ("ramp",),
    "rampie": ("ramp",),
    "tunel": ("tunnel",),
    "lokiec": ("elbow",),
    "lokci": ("elbow",),
    "kanal": ("canal",),
    "mostek": ("bridge",),
    "mostku": ("bridge",),
}


def expand(words: list[str]) -> list[str]:
    """English terms for folded query words: whole-word keys, or prefix keys of four letters or more."""
    out: list[str] = []
    for word in words:
        for key, terms in ALIASES.items():
            if word == key or (len(key) >= 4 and word.startswith(key)):
                out += [t for t in terms if t not in out]
    return out
