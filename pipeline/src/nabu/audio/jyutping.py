"""What Cantonese characters say, for its voices and its round trip: whether a spelling settles its
reading (the character table, Unihan's), and the readings of a transcript (PyCantonese). How
Jyutping itself is said is its scheme's (packages/katantra/schemes/jyutping.yaml, `rewrites.ipa`).
"""

from __future__ import annotations

import json
import unicodedata
from functools import cache

import regex

from nabu.paths import CHARACTERS
from nabu.schemes import find_syllables

SCHEME = "jyutping"


@cache
def _table() -> dict[str, frozenset[str]]:
    data = json.loads((CHARACTERS / "jyutping-ime.json").read_text(encoding="utf-8"))
    readings: dict[str, list[str]] = data["readings"]
    return {
        char: frozenset(r for entry in entries for r in entry.split(","))
        for char, entries in readings.items()
    }


def settled(surface: str, reading: str) -> bool:
    """Whether the spelling alone says the pinned reading: every character has exactly one
    reading in the character table (Unihan kCantonese), and it is the pinned one. Polyphones
    (行 hang4/hong4), colloquial readings (生 saang1) and particle tones (呀 aa3) are not."""
    chars: list[str] = regex.findall(r"\X", surface)
    syllables = reading.split()
    if len(chars) != len(syllables):
        return False
    table = _table()
    return all(table.get(c) == frozenset([s]) for c, s in zip(chars, syllables, strict=True))


def of_characters(chars: list[str]) -> list[str | None]:
    """A Jyutping syllable for each grapheme (PyCantonese, words read in context), or None where
    it has none (Latin, digits, a word it does not know): the round trip's reading of a
    transcript (nabu.schemes, `read`)."""
    import pycantonese  # pyright: ignore[reportMissingTypeStubs]

    out: list[str | None] = []
    pairs = pycantonese.characters_to_jyutping("".join(chars))  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    for word, reading in pairs:  # pyright: ignore[reportUnknownVariableType]
        clusters: list[str] = regex.findall(r"\X", unicodedata.normalize("NFC", str(word)))  # pyright: ignore[reportUnknownArgumentType]
        n = sum(1 for g in clusters if regex.match(r"[\p{L}\p{M}\p{N}]", g))
        syllables = find_syllables(SCHEME, str(reading)) if reading else []  # pyright: ignore[reportUnknownArgumentType]
        out += syllables if len(syllables) == n else [None] * n
    return out if len(out) == len(chars) else [None] * len(chars)
