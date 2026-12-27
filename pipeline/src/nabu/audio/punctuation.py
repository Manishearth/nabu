"""A full stop for text a voice reads without one (ADR 0063).

Neural voices say a lone word or a fragment more naturally, and pronounce it more reliably, when
it reads as a sentence. A voice with `finalStop` gets text that has no final punctuation (word
cards, mostly) ended with its script's full stop. The stop is part of the clip's synthesis
input: the audio check shows it as what the voice was given.

The stops are Katantra's (packages/katantra/characters/full-stops.json). One is chosen by the
orthography's script subtag (ISO 15924), and by the language where one script has several (Urdu ends
sentences with U+06D4). Scripts that end sentences with no mark (Thai, Lao) get none, and neither
does text ending in a digit: "12." is an ordinal in Uzbek, Turkish and German.

The same marks say where a text's sentences end (`sentences`: a carrier voice's routes, ADR 0065)
and whether text closes as a sentence or is a word card (`closed`, ADR 0094), in any script.
"""

from __future__ import annotations

import json

import regex

from nabu.paths import CHARACTERS

_TABLE = json.loads((CHARACTERS / "full-stops.json").read_text(encoding="utf-8"))
#: The full stop of each script (ISO 15924 subtag); None for one whose sentences end with no mark.
_BY_SCRIPT: dict[str, str | None] = _TABLE["scripts"]
#: Languages whose full stop is not their script's (language subtag → stop).
_BY_LANGUAGE: dict[str, str] = _TABLE["languages"]

#: Text already ended: punctuation, then only spaces or format characters (bidi marks, ZWNJ).
_ENDED = regex.compile(r"\p{P}[\s\p{Cf}]*$")
_TAIL = regex.compile(r"[\s\p{Cf}]*$")
_DIGIT_END = regex.compile(r"\p{Nd}[\s\p{Cf}]*$")
#: Text closed as a sentence is (ADR 0094): by a full stop, a question or exclamation mark, or a
#: closing quote or bracket. Text without it is said as a word card.
_CLOSED = regex.compile(r"[\p{Po}\p{Pe}\p{Pf}][\s\p{Cf}]*$")
#: Where one sentence of a text ends and the next begins: a sentence terminal (Unicode's: . ! ?
#: ؟ ۔ । 。 and the rest) or a script's full stop (the Tibetan shad is not one of Unicode's),
#: then a space.
_STOPS = "".join(sorted({*filter(None, _BY_SCRIPT.values()), *_BY_LANGUAGE.values()}))
_SENTENCE_BREAK = regex.compile(rf"(?<=[\p{{Sentence_Terminal}}{regex.escape(_STOPS)}])\s+")


def closed(text: str) -> bool:
    """Whether `text` ends as a sentence does, with closing punctuation; a word card does not."""
    return _CLOSED.search(text) is not None


def sentences(text: str) -> list[str]:
    """The sentences of `text`, split after each one's closing mark and the space that follows."""
    return [s for s in _SENTENCE_BREAK.split(text.strip()) if s]


def full_stop(tag: str) -> str | None:
    """The full stop for a BCP 47 tag with a script subtag ("yue-Hant-HK" → "。"); None if the
    script has no mark or is not known (the text is then left as it is)."""
    subtags = tag.split("-")
    language = subtags[0].lower()
    script = next((s.title() for s in subtags[1:] if len(s) == 4 and s.isalpha()), None)
    if language in _BY_LANGUAGE:
        return _BY_LANGUAGE[language]
    return None if script is None else _BY_SCRIPT.get(script)


def with_final_stop(text: str, tag: str) -> str:
    """`text` ended with its script's full stop, unless it already ends with punctuation, ends in
    a digit, or its script takes none. Trailing spaces and format characters stay after it."""
    stop = full_stop(tag)
    if stop is None or _ENDED.search(text) or _DIGIT_END.search(text):
        return text
    tail = _TAIL.search(text)
    at = tail.start() if tail is not None else len(text)
    if at == 0:  # nothing but spaces and format characters: nothing to end
        return text
    return text[:at] + stop + text[at:]
