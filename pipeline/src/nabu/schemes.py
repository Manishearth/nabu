"""Reading schemes (ADR 0109): how a token's pinned reading is written, such as Jyutping, Pinyin,
Baxter's Middle Chinese, sitelen Lasina, the Tiberian reading or Attic with its vowel lengths.

What a scheme *is* is data, Katantra's: packages/katantra/schemes/<id>.yaml, the same files core
reads (@nabu/schema/schemes): its language, how its readings divide, a typed
syllable's shape, its tones and their pitch. Shared rules are written once, against that data, and
pinned to core's by the conformance vectors (`syllables`, `tone`: conformance/pronounce.json).

How a reading is said, written in Latin letters, spelled or cited, and how one is got from a
written word, is the scheme's too, as rules (`rewrites`), run by core (nabu.rewriting). What the
pipeline does with them is in `plugins`: the signs each kind of voice takes, made from the IPA by
nabu/audio/phonemes.yaml, and the little that is code: which spellings settle a Cantonese reading,
and the readings of written Cantonese.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import cache
from typing import Any

import regex

from nabu import yamlio
from nabu.paths import PHONEMES, SCHEMES
from nabu.rewriting import (
    CITATION,
    IPA,
    LATIN,
    READING,
    SPELLING,
    by_statement,
    rewrite,
    states,
)
from nabu.schema.models import ReadingScheme


@cache
def schemes() -> dict[str, ReadingScheme]:
    """Every reading scheme in packages/katantra/schemes, by id."""
    out: dict[str, ReadingScheme] = {}
    for path in sorted(SCHEMES.glob("*.yaml")):
        data = ReadingScheme.model_validate(yamlio.load(path.read_text(encoding="utf-8")))
        if f"{data.id}.yaml" != path.name:
            raise ValueError(f"packages/katantra/schemes/{path.name}: its id is {data.id}")
        out[data.id] = data
    return out


def scheme(name: str) -> ReadingScheme:
    """A reading scheme by its id; ValueError for one packages/katantra/schemes does not have."""
    found = schemes().get(name)
    if found is None:
        raise ValueError(f"no reading scheme {name!r} in packages/katantra/schemes")
    return found


# ------------------------------------------------------------------------- shared with core


def _lower(text: str, locale: str) -> str:
    """Lowercased in a locale. Python's mapping is Unicode's default, which is every scheme's
    locale's so far; a Turkic or Lithuanian one would need its own (core's caseFold)."""
    if locale.split("-")[0] in ("tr", "az", "lt"):
        raise NotImplementedError(f"lowercasing in {locale}")
    return text.lower()


def syllables(name: str, text: str) -> list[str] | None:
    """A reading as typed, in syllables as the scheme's data shapes them: lowercased, what may
    stand between syllables dropped, syllables end to end; None where it is not syllables. Core's
    readingSyllables (conformance: reading-syllables)."""
    typed = scheme(name).typed
    if typed is None:
        raise ValueError(f"no syllable shape for {name}")
    lowered = _lower(unicodedata.normalize("NFC", text), typed.locale)
    squeezed = regex.sub(typed.between, "", lowered)
    found: list[str] = regex.findall(typed.syllable, squeezed)
    return found if found and "".join(found) == squeezed else None


def find_syllables(name: str, text: str) -> list[str]:
    """Every syllable of the scheme's shape in `text`, whatever stands around them (an analyzer's
    or a recognizer's output: "nei5hou2")."""
    typed = scheme(name).typed
    if typed is None:
        raise ValueError(f"no syllable shape for {name}")
    return regex.findall(typed.syllable, _lower(unicodedata.normalize("NFC", text), typed.locale))


def tone(name: str, syllable: str) -> str | None:
    """A syllable's tone: its tone marks, where they are a tone of the scheme; None otherwise.
    Core's toneOf (conformance: reading-tone)."""
    tones = scheme(name).tones
    if tones is None:
        raise ValueError(f"no tones in {name}")
    marks = "".join(regex.findall(tones.marks, syllable))
    return marks if marks and marks in tones.values else None


def toneless(name: str, syllable: str) -> str:
    """A syllable without its tone marks: what syllables a tone apart share."""
    tones = scheme(name).tones
    return syllable if tones is None else regex.sub(tones.marks, "", syllable)


# ---------------------------------------------------------------------------- plug-ins


@dataclass(frozen=True)
class Plugins:
    """What the pipeline does with a scheme's readings, where it can (each optional)."""

    #: A word's reading as eSpeak NG phoneme input ([[...]]): a voice says it, never as text.
    espeak: Callable[[str], str] | None = None
    #: A word's reading as IPA a Piper voice takes ([[...]], its symbol table).
    piper: Callable[[str], str] | None = None
    #: A reading as IPA, for a voice that takes inline IPA (`pronounce`).
    ipa: Callable[[str], str] | None = None
    #: Whether a word's spelling alone says its reading (no IPA needed for it).
    settled: Callable[[str, str], bool] | None = None
    #: A reading's phones, as the aligner and the phone scorer know them.
    phones: Callable[[str], list[str]] | None = None
    #: A word's reading as a word card cites the word (Attic: the acute a sentence's grave is).
    cite: Callable[[str], str] | None = None
    #: Readings of written characters, one per grapheme (None where it has none): the round trip
    #: compares a transcript by reading where the language has a scheme that reads it.
    read: Callable[[list[str]], list[str | None]] | None = None
    #: A reading, or a letter, in the scheme's `latin` orthography, where the scheme's own text is
    #: not Latin (Attic: χώρᾱ → chōrā): what an alphabet track asks (ADR 0133). None: a reading is
    #: its own Latin (Schluessel).
    latin: Callable[[str], str] | None = None
    #: A reading's spelling, where the scheme's readings spell their words (Attic: the reading
    #: without its vowel lengths): the compiler checks each token's against it (ADR 0135).
    spelling: Callable[[str], str] | None = None
    #: A written word's reading with its stress where the rules put it: the word as the text
    #: writes it, its stress in syllables from the end (core-cli `stress-from-end` on the form the
    #: rules give it), and whether it is bound to the next word (the scheme's `bound`). What
    #: `nabu readings --fill` pins for a token with no reading yet (Tiberian: #341).
    stressed: Callable[[str, int, bool], str] | None = None
    #: A word's reading drafted from its spelling (Tiberian: the pointed word, `bound` to the next
    #: by the scheme's binding mark), where the scheme's readings are not
    #: spelled from the form: what the gate builder pins on a word it writes (a draft, REVIEW).
    drafted: Callable[[str, bool], str] | None = None


@cache
def _phonemes() -> dict[str, dict[str, dict[str, Any]]]:
    """nabu/audio/phonemes.yaml: by scheme, the signs each kind of voice takes."""
    data: dict[str, dict[str, dict[str, Any]]] = yamlio.load(PHONEMES.read_text(encoding="utf-8"))
    return data


def _signs(name: str, kind: str) -> Callable[[str], str] | None:
    """A reading as a kind of voice takes it: its IPA, then the signs of phonemes.yaml."""
    found = _phonemes().get(name, {}).get(kind)
    if found is None:
        return None
    statement = {k: v for k, v in found.items() if k != "take"}
    take = tuple(str(x) for x in found.get("take", []))
    return lambda reading: by_statement(statement, rewrite(name, IPA, reading, take))


def _between(convert: Callable[[str], str] | None) -> Callable[[str], str] | None:
    """In the brackets eSpeak NG and Piper read phonemes in."""
    return None if convert is None else lambda reading: f"[[{convert(reading)}]]"


@cache
def plugins(name: str) -> Plugins:
    """What can be done with the scheme's readings; ValueError for a scheme with no data."""
    data = scheme(name)

    def to(what: str) -> Callable[[str], str] | None:
        return (lambda text: rewrite(name, what, text)) if states(data, what) else None

    phones = _signs(name, "phones")
    read = to(READING)
    # A written word bound to the next, as its reading's rules take it: what binds it, after it.
    mark = "" if data.bound is None else data.bound.before

    def drafted(word: str, bound: bool) -> str:
        assert read is not None
        return read(word + (mark if bound else ""))

    found = Plugins(
        espeak=_between(_signs(name, "espeak")),
        piper=_between(_signs(name, "piper")),
        ipa=to(IPA),
        phones=None if phones is None else lambda reading: phones(reading).split(),
        cite=to(CITATION),
        latin=to(LATIN),
        spelling=to(SPELLING),
        drafted=None if read is None else drafted,
        # The syllable of the stress goes after the word (the scheme's `reading`).
        stressed=None
        if read is None
        else lambda word, stress, bound: drafted(f"{word}{stress}", bound),
    )
    if name == "jyutping":
        from nabu.audio import jyutping

        return replace(found, settled=jyutping.settled, read=jyutping.of_characters)
    return found


def reader(language: str) -> str | None:
    """The scheme that reads a language's written characters (Jyutping for Cantonese), if any."""
    return next(
        (s.id for s in schemes().values() if s.language == language and plugins(s.id).read),
        None,
    )
