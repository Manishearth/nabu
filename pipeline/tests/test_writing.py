"""`nabu.writing`: a sentence's words written as their orthography's `writing` says (#226, #338), as
core-cli runs it over core's spellings of lexical forms. The rules themselves are tested by
Katantra's vectors (packages/katantra/vectors/write.json)."""

from __future__ import annotations

from typing import Any

from nabu import writing, yamlio

from .conftest import ROOT, CoreCli

GRC = "grc-Grek/polytonic"


def written(cli: CoreCli, words: list[tuple[str, bool]]) -> list[writing.Written | None]:
    """Each (lexical form, enclitic) written beside the others in one clause."""
    notation = yamlio.load(
        (ROOT / "packages/katantra/languages/grc/language.yaml").read_text(encoding="utf-8")
    )["notation"]
    spellings: list[dict[str, Any] | None] = [
        cli.result("spell", notation=notation, form=form, profile=GRC) for form, _ in words
    ]
    joined = [True] * (len(words) - 1) + [False]
    return writing.beside(
        cli, GRC, None, spellings, [e for _, e in words], [[] for _ in words], joined
    )


def surfaces(ws: list[writing.Written | None]) -> list[str]:
    return [w.surface if w else "" for w in ws]


def test_a_two_syllable_enclitic_takes_its_accent_after_a_paroxytone(core_cli: CoreCli) -> None:
    """CGCG 24.38: λόγου τινός (τις's oblique forms carry the notation's grave, #339), but ἄλλος
    τις: a one-syllable enclitic takes none."""
    assert surfaces(written(core_cli, [("λόγ+ου", False), ("τῐν+ὸς", True)])) == [
        "λόγου",
        "τινός",
    ]
    assert surfaces(written(core_cli, [("ἄλλ+ος", False), ("τῐ̀ς", True)])) == ["ἄλλος", "τις"]


def test_elision_is_optional(core_cli: CoreCli) -> None:
    """#339: δέ elides before a smooth breathing, and the full form is right too (`plain`)."""
    ws = written(core_cli, [("νῠ́ξ", False), ("δέ", False), ("ἐγώ", False)])
    assert surfaces(ws) == ["νὺξ", "δ’", "ἐγώ"]
    assert ws[1] is not None and ws[1].plain == "δὲ"


def test_a_reading_takes_the_variations_its_word_took(core_cli: CoreCli) -> None:
    spelled = {
        "spelling": "de",
        "alternatives": [
            {"spelling": "d’", "by": ["elision"]},
            {"spelling": "dé", "by": ["accented"]},
        ],
    }
    assert writing.choose(core_cli, GRC, None, spelled, []) == "de"
    assert writing.choose(core_cli, GRC, None, spelled, ["elision"]) == "d’"


def test_an_enclitic_is_written_from_the_form_stored_enclitic(core_cli: CoreCli) -> None:
    lexemes = [{"lexeme": "lexeme:ego", "base": True}]
    source = {"lang": "grc"}
    assert writing.enclitic(core_cli, source, lexemes, {"form": "μοι"}) == (True, "μοι")
    assert writing.enclitic(core_cli, source, lexemes, {"form": "ἐγώ"}) == (False, "ἐγώ")


def test_two_words_never_written_side_by_side(core_cli: CoreCli) -> None:
    assert writing.never(core_cli, "es-Latn/standard", "de", "el")
    assert not writing.never(core_cli, "es-Latn/standard", "de", "él")
