"""ADR 0172 §4 (issue #600): the words a build card asks, which the course never writes. Checked
on the two courses that ask them, from the bundle alone, so that nothing here repeats how they are
found."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, cast

import pytest

from nabu.compiler.build import Compiled
from nabu.compiler.release import release
from nabu.schema.models import BundleUnit

from .conftest import CoreCli
from .test_courses import build

COURSES = ("chg", "uz")
RULES = ("allomorph", "rule", "affix")


def _tracks(compiled: Compiled) -> dict[str, list[BundleUnit]]:
    out: dict[str, list[BundleUnit]] = defaultdict(list)
    for u in compiled.units:
        out[str(u.track or "main")].append(u)
    return out


def _writes(token: Any) -> tuple[str | None, frozenset[str]]:
    """A bundle token's base word, and every lexeme it writes."""
    parts = cast(list[Any], token.lexemes or [])
    base = next((p for p in parts if p.base), parts[0] if len(parts) == 1 else None)
    every = {str(x) for p in parts for x in [p.lexeme, *cast(list[Any], p.merged or [])]}
    return (None if base is None else str(base.lexeme)), frozenset(every)


@pytest.mark.parametrize("course", COURSES)
def test_a_word_to_build_is_one_the_track_never_writes(core_cli: CoreCli, course: str) -> None:
    """No lesson, story or gate sentence of its track writes its lexemes in one word, and no gate
    asks one of its atoms on it: the card shows its answer, which would spend the gate."""
    _, compiled = build(core_cli, course)
    for track, units in _tracks(compiled).items():
        builds = [b for u in units for b in u.builds or []]
        assert len(builds) > 50, track
        assert len({b.id for b in builds}) == len(builds)
        gates = [s for u in units for s in u.gates or []]
        texts = [
            (orth, f.text)
            for s in [*(s for u in units for s in u.sentences), *gates]
            for orth, f in s.forms.items()
        ] + [
            (orth, text)
            for u in units
            for story in u.stories or []
            for step in story.steps
            if step.line is not None
            for orth, text in step.line.forms.items()
        ]
        written = {(orth, _writes(t)) for orth, text in texts for t in text.tokens if t.lexemes}
        spent = {(t.target, str(t.host)) for s in gates for t in s.tests or [] if t.host}
        for b in builds:
            for orth, f in b.forms.items():
                (token,) = f.text.tokens
                host, _ = _writes(token)
                assert host == str(b.host), b.id
                assert (orth, _writes(token)) not in written, b.id
                assert not {(a, str(b.host)) for a in f.atoms} & spent, b.id


@pytest.mark.parametrize("course", COURSES)
def test_a_word_to_build_is_taught_by_its_node(core_cli: CoreCli, course: str) -> None:
    """Its parts are introduced by then, its atoms are what its track's gates test, and its accept
    set takes it."""
    _, compiled = build(core_cli, course)
    asks: list[dict[str, Any]] = []
    for units in _tracks(compiled).values():
        targets = {
            t.target for u in units for s in u.gates or [] for t in s.tests or [] if t.kind in RULES
        }
        taught: set[str] = set()
        by_node: dict[str, set[str]] = {}
        for n in (n for u in units for n in u.nodes):
            taught |= {str(x) for x in n.introduces}
            by_node[str(n.id)] = set(taught)
        for u in units:
            for b in u.builds or []:
                assert str(b.node) in {str(n.id) for n in u.nodes}
                assert {str(p) for p in b.parts} <= by_node[str(b.node)], b.id
                for orth, f in b.forms.items():
                    assert f.atoms and set(f.atoms) <= targets, b.id
                    asks.append(
                        {
                            "op": "grade",
                            "profile": orth,
                            "accept": f.accept,
                            "answer": f.text.tokens[0].surface,
                        }
                    )
    assert {a["verdict"] for a in core_cli.batch(asks)} <= {"CORRECT", "CORRECT_ALT"}


def test_an_orthography_is_asked_only_what_it_shows(core_cli: CoreCli) -> None:
    """Chaghatay's plural after a person is -lar on some words and -lär on others, one spelling in
    Arabic letters: never asked there. Its possessive -i beside -si is written, and asked."""
    _, compiled = build(core_cli, "chg")
    atoms = {
        a for u in compiled.units for b in u.builds or [] for f in b.forms.values() for a in f.atoms
    }
    assert not any(a.startswith("lexeme:p3pl|") for a in atoms), sorted(atoms)
    assert {"lexeme:poss3|else", "lexeme:poss3|after.endsIn={V}*"} <= atoms


def test_a_word_goes_only_with_endings_met_on_its_kind(core_cli: CoreCli) -> None:
    """Uzbek -roq (more) goes on any adjective by the rules, but the lessons write it on no
    ordinal: birinchiroq, "more first", is never asked."""
    _, compiled = build(core_cli, "uz")
    more = {str(b.host) for u in compiled.units for b in u.builds or [] if "lexeme:comp" in b.parts}
    assert more
    assert not more & {"lexeme:birinchi", "lexeme:beshinchi"}


def test_only_a_course_that_asks_them_ships_them(core_cli: CoreCli) -> None:
    _, compiled = build(core_cli, "tok")
    assert not compiled.course.builds
    assert all(u.builds is None for u in compiled.units)


def test_a_release_ships_none(core_cli: CoreCli) -> None:
    """No one has read them, and no reviewed sentence writes them."""
    _, compiled = build(core_cli, "uz")
    kept, _ = release(compiled)
    assert all(not u.builds for u in kept.units)
