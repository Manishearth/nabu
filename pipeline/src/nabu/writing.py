"""A sentence written from its words, as its orthography's `writing` says (#226, #338): which of a
word's spellings it takes beside its neighbours (grc's grave, an enclitic's accent, ἔστι, οὐκ/οὐχ,
ἐξ, elision, the movable ν; sk's v/vo), and its marks, spaces, joins and capitals. The gate builder
(`nabu gates build`) and the composer (`nabu compose`, the compiler's composed sentences) both write
with it. The rules are Katantra's (its spec/rules.md, "A sentence written"), run by its engine
through core-cli's `write-*` and `enclitic`, never here."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, cast

from nabu.corecli import CoreCli


@dataclass(frozen=True)
class Varies:
    """The ids of the spelling alternatives a sentence chooses (`beside`: grc's grave before
    another word; hbo's spirant after a vowel), and whether the orthography's `writing.beside` says
    of every one where it stands (grc, sk); where it does not (hbo's spirant depends on accents its
    text does not write, #436), the course's own lines still say."""

    ids: frozenset[str] = frozenset()
    settled: bool = False


@dataclass(frozen=True)
class Written:
    """A word as its neighbours call for: core's spelling with the variations `by`, and, where
    some of them are `optional` (grc's elision, the movable ν), the spelling without those
    (`plain`; None where it is the same), which an accept set takes too."""

    surface: str
    by: list[str]
    plain: str | None = None


def varies(cli: CoreCli, orth: str, layer: str | None = None) -> Varies:
    """What `orth` varies beside its neighbours, in its own spelling and, where the words are
    spelled in it, its `layer`'s (a vocalization whose marks the course writes)."""
    got = cli.result("write-varies", profile=orth, layer=layer)
    return Varies(frozenset(got["ids"]), bool(got["settled"]))


def beside(
    cli: CoreCli,
    orth: str,
    layer: str | None,
    spellings: Sequence[Mapping[str, Any] | None],
    enclitics: Sequence[bool],
    contexts: Sequence[Sequence[str]],
    joined: Sequence[bool],
) -> list[Written | None]:
    """Each word of a sentence as its neighbours call for (None where it has no spelling). A word is
    core's `spell` of it, whether it is `enclitic`, its `context` values (grc's existential), and
    whether the next word follows it with nothing between but space."""
    words = [
        {"spelled": s, "enclitic": e, "contexts": list(c), "joined": j}
        for s, e, c, j in zip(spellings, enclitics, contexts, joined, strict=True)
    ]
    got = cli.result("write-beside", profile=orth, layer=layer, words=words)
    return [
        None if w is None else Written(str(w["spelling"]), list(w["by"]), w.get("plain"))
        for w in cast(list[dict[str, Any] | None], got)
    ]


def choose(
    cli: CoreCli, orth: str, layer: str | None, spelled: Mapping[str, Any], takes: Sequence[str]
) -> str:
    """Of a word's spellings, the one with the variations its text took (`takes`), and no other: its
    reading in a scheme that spells, beside the word as `beside` wrote it."""
    if not takes:
        return str(spelled["spelling"])
    got = cli.result("write-choose", profile=orth, layer=layer, spelled=spelled, takes=list(takes))
    return str(got["spelling"])


def enclitic(
    cli: CoreCli,
    source: Mapping[str, Any],
    lexemes: Sequence[Mapping[str, Any]],
    realisation: Mapping[str, Any],
) -> tuple[bool, str]:
    """Whether the word is enclitic, and the form it is written from: of a form and its free
    variants, the one stored enclitic (grc's ἐστί(ν), cited, beside ἐστι(ν)). `source`: the language
    as core-cli takes it."""
    got = cli.result(
        "enclitic",
        **source,
        lexemes=list(lexemes),
        form=str(realisation["form"]),
        free=[str(x) for x in cast(list[Any], realisation.get("free") or [])],
    )
    return bool(got["enclitic"]), str(got["form"])


def never(cli: CoreCli, orth: str, word: str, following: str) -> bool:
    """Whether the orthography never writes the two words side by side (es de el)."""
    return bool(cli.result("write-never", profile=orth, word=word, next=following))
