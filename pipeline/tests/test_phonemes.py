"""Readings as each kind of voice takes them: a scheme's IPA (Katantra's `rewrites`, pinned by its
vectors/rewrite.json) in the voice's own signs (nabu/audio/phonemes.yaml)."""

from __future__ import annotations

import unicodedata

import pytest

from nabu.audio.course import phoneme_scheme
from nabu.audio.course import said as said_by
from nabu.paths import PHONEMES
from nabu.rewriting import IPA, LATIN, RewriteError, rewrite
from nabu.schemes import plugins, scheme
from nabu.yamlio import load


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def said(name: str, kind: str, reading: str) -> str:
    convert = getattr(plugins(name), kind)
    assert convert is not None
    return convert(reading)


@pytest.mark.parametrize(
    ("reading", "phonemes"),
    [
        # The Arabic-bent reading of the Piper voice (ADR 0089): Khan's vowels and stress (shewa
        # [a], a long vowel in a closed syllable without its echo), the stress mark before the
        # vowel as in the voice's training transcripts, resh an alveolar [r].
        ("bərēʾšîṯ", "[[bareːʃˈiːθ]]"),
        ("hāʾā́reṣ", "[[hɔːʔˈɔːrɛs̪]]"),
        # Vav is [w] (ḇ stays [v]); a doubled yod is [jj]; a doubled letter is written twice.
        ("wayyṓʾmer", "[[wajjˈoːmɛr]]"),
        ("ûḇên", "[[wuvˈeːn]]"),
        ("haššāmáyim", "[[haʃʃɔːmˈaːjim]]"),
        # ṭ and ṣ are the Arabic emphatics t̪ s̪ and colour the vowel after them ("."); qof is [q].
        ("ṭôḇ", "[[t̪ˈo.ːv]]"),
        ("yiṣḥāq", "[[jis̪ħˈɔːq]]"),
        ("qôl", "[[qˈoːl]]"),
        # All six spirants, ḡ as ghayn; stops unaspirated.
        ("ḡam", "[[ɣˈaːm]]"),
        ("ḥoḵmâ", "[[ħɔχmˈɔː]]"),
        ("mittáḥaṯ", "[[mittˈaːħaθ]]"),
        ("ʾăḏōnāy", "[[ʔaðoːnˈɔːj]]"),
        # A furtive pataḥ keeps its glide.
        ("rûaḥ", "[[rˈuːwaħ]]"),
    ],
)
def test_piper_phonemes_are_arabic_bent(reading: str, phonemes: str) -> None:
    assert said("tiberian", "piper", reading) == phonemes


def test_piper_phonemes_split_for_the_aligner() -> None:
    """Forced alignment (nabu audio align) reads a Piper word's IPA itself, not through eSpeak."""
    from nabu.audio.course import ipa_phones

    assert ipa_phones(said("tiberian", "piper", "haššāmáyim")) == [
        "h",
        "a",
        "ʃ",
        "ɔː",
        "m",
        "aː",
        "j",
        "i",
        "m",
    ]
    assert ipa_phones(said("tiberian", "piper", "ṭôḇ")) == ["t̪", "o.ː", "v"]


@pytest.mark.parametrize(
    ("reading", "phonemes"),
    [
        # The first acute or circumflex is the stress, before its vowel; length and aspiration are
        # signs of their own.
        ("φῐ́λος", "[[pʰˈilos]]"),
        ("χώρᾱ", "[[kʰˈɔːraː]]"),
        ("αὐτός", "[[autˈos]]"),
        ("τῷ", "[[tˈɔːi]]"),
        ("υἱός", "[[hyjˈos]]"),
        # A grave, and an enclitic's second acute, are a secondary stress.
        ("τὸν", "[[tˌon]]"),
        ("ᾰ̓́νθρωπός", "[[ˈantʰrɔːpˌos]]"),
        # An elided word keeps its consonants; γ is the letter g.
        ("ᾰ̓λλ’", "[[all]]"),
        ("δ\u2019", "[[d]]"),
        ("γῆ", "[[gˈɛː]]"),
    ],
)
def test_attic_for_piper(reading: str, phonemes: str) -> None:
    assert said("attic", "piper", nfc(reading)) == phonemes


@pytest.mark.parametrize(
    ("word", "phonemes"),
    [
        ("toki", "[[t'oki]]"),
        ("akesi", "[['akesi]]"),
        ("linja", "[[l'inja]]"),
        ("n", "[['n]]"),
        ("Sonja", "[[s'onja]]"),
    ],
)
def test_toki_pona_for_espeak(word: str, phonemes: str) -> None:
    assert said("lasina", "espeak", word) == phonemes


@pytest.mark.parametrize(
    ("reading", "phones"),
    [
        ("ngan4 hong4", "ŋ ɐ n h ɔː ŋ"),
        ("haang4 lou6", "h aː ŋ l o u"),
        ("m4 goi1", "m k ɔː i"),
        ("ng5", "ŋ"),
        ("gwong2 zau1", "k w ɔː ŋ ts ɐ u"),
        ("kwaa1 caa4", "kh w aː tsh aː"),
        ("baat3 sap6", "p aː t s ɐ p"),
    ],
)
def test_jyutping_for_the_aligner(reading: str, phones: str) -> None:
    convert = plugins("jyutping").phones
    assert convert is not None and convert(reading) == phones.split()


@pytest.mark.parametrize(
    ("name", "reading"),
    [
        ("tiberian", "chalom"),  # c: not a letter of the scheme (ḵ)
        ("attic", "χωρα"),  # an α whose length is unmarked
        ("attic", "δ"),
        ("lasina", "toky"),
        ("lasina", ""),
        ("jyutping", "hong"),  # no tone
    ],
)
def test_what_a_scheme_does_not_take_is_refused(name: str, reading: str) -> None:
    with pytest.raises(RewriteError):
        rewrite(name, IPA, reading)


def test_a_scheme_s_other_texts() -> None:
    """The plug-ins ask for what the scheme states: Latin letters, the spelling, the citation form,
    a pointed word's reading, bound or with its stress given."""
    attic, tiberian = plugins("attic"), plugins("tiberian")
    assert attic.latin is not None and attic.latin(nfc("χώρᾱ")) == "chōrā"
    assert attic.spelling is not None and attic.spelling(nfc("θᾰ́λᾰττᾰ")) == nfc("θάλαττα")
    assert attic.cite is not None and attic.cite(nfc("καὶ")) == nfc("καί")
    assert tiberian.drafted is not None and tiberian.stressed is not None
    assert tiberian.drafted("כָּל", True) == "kol-"
    assert tiberian.stressed("שָׁמַיִם", 1, False) == nfc("šāmáyim")
    assert plugins("tiberian").latin is None
    with pytest.raises(RewriteError):
        rewrite("tiberian", LATIN, "kol-")


def test_a_reading_said_as_phonemes_is_never_read_as_text() -> None:
    for name in load(PHONEMES.read_text(encoding="utf-8")):
        scheme(name)
    assert phoneme_scheme("tiberian") and phoneme_scheme("attic") and phoneme_scheme("lasina")
    assert not phoneme_scheme("jyutping") and not phoneme_scheme("pinyin")
    assert said_by("ngo5", "jyutping") == "ngo5"
    with pytest.raises(ValueError, match="no espeak-ng phonemes"):
        said_by("kol-", "tiberian", "espeak-ng")
