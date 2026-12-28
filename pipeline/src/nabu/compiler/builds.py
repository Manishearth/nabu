"""Words a build card asks (ADR 0172 §4, 3; issue #600): a word the learner knows with endings the
course never writes on it, typed from its parts. What one shows is that a rule was carried to a new
word, so for each of a track's rules (an ending as it sounds, a rule's branch, an ending of one
form: what its gates test) the compiler ships a few such words, where the course switches it on
(`builds`).

A word is offered only where

- rules alone give its form (never a pinned or listed one: that is a word to remember), and it is
  one word (never one of a phrase's: qïl- of ʿazm qïl-, with its noun unsaid);
- no lesson, story or gate sentence of the track writes that form of it, and none of the pairs a
  gate asks (an atom on a word) is among its own: a card shows its answer, and would spend the gate;
- the track's lessons write the same endings, by then, on another word of its kind (its part of
  speech, its own feature values, and a semantic class in common where it has any). The rules alone
  would put any ending on any word of a part of speech: uz *birinchiroq*, "more first";
- an orthography shows the rule: another ending or no change in its place would be written
  otherwise (§4, "A rule is asked only where an orthography … shows it"). A form lists only the
  atoms its orthography shows, and there is none in an orthography that shows none.
"""

from __future__ import annotations

import copy
import dataclasses
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, cast

from nabu.atoms import Cell, Hosts, Report, base_of
from nabu.compiler import tokens as tk
from nabu.compiler.composed import _accept, _wrote  # pyright: ignore[reportPrivateUsage]
from nabu.compiler.diagnostics import Diagnostics
from nabu.compose import lexeme_key, plain_line
from nabu.gate_builder import Course, Token, Word, Words
from nabu.lexicon import LEXEME, Language
from nabu.paradigms import is_zero
from nabu.schema.models import BundleBuild, BundleUnit, SentenceForm, SourceToken

if TYPE_CHECKING:
    from nabu.compiler.build import Compiled, Ctx, Taught, Unit

#: Who made it: the generator and its version (Provenance's `generated:` kind).
AUTHOR = "generated:build@1"
#: Words shipped for one atom on one track: two establish it (ADR 0172, ruling 3), and a word whose
#: answer was shown is new no more, so as many again. REVIEW.
WORDS = 4

#: The endings a word writes: those before it, those after.
Endings = tuple[tuple[str, ...], tuple[str, ...]]


@dataclass
class _Build:
    host: str
    cell: Cell
    endings: Endings
    #: Its place on the path: the first by which all of it is taught and its endings were met.
    at: int
    #: The atoms it is new for, of those its track's gates test.
    atoms: list[str] = field(default_factory=lambda: [])


def _kind(lang: Language, lexeme: str) -> tuple[Any, ...]:
    """What a word is besides itself: its part of speech and the values it has of its own."""
    e = lang.get(lexeme)
    if e is None:
        return (lexeme,)
    feats = {str(k): str(v) for k, v in (e.feats or {}).items()}
    return (str(e.pos), tuple(sorted(feats.items())))


def _semantic(lang: Language, lexeme: str) -> frozenset[str]:
    e = lang.get(lexeme)
    return frozenset(str(c) for c in (e.semantic or [])) if e is not None else frozenset()


def _alike(a: frozenset[str], b: frozenset[str]) -> bool:
    return bool(a & b) if a else not b


def _met(ctx: Ctx, compiled: Compiled, taught: Taught, zero: set[str]) -> dict[Any, dict[str, int]]:
    """(track, endings, kind) → each word the track's lessons write with those endings, with the
    first place that does."""
    places = {
        str(s.id): taught.node_pos[str(s.node)]
        for u in compiled.units
        for s in u.sentences
        if str(s.node) in taught.node_pos
    }
    out: dict[Any, dict[str, int]] = defaultdict(dict)
    assert compiled.tokens is not None
    for check in compiled.tokens.checks:
        at = places.get(check.site.item.split("#", 1)[0])
        written = check.site.merged or check.site.written
        base = base_of(written)
        if at is None or base is None:
            continue
        host = str(base["lexeme"])
        k = written.index(base)
        endings = tuple(
            tuple(x for w in side if (x := str(w["lexeme"])) not in zero)
            for side in (written[:k], written[k + 1 :])
        )
        words = out[(taught.track_of[at], endings, _kind(ctx.lang, host))]
        words[host] = min(at, words.get(host, at))
    return out


def candidates(ctx: Ctx, compiled: Compiled, taught: Taught) -> dict[str, list[_Build]]:
    """Each track's words to build, in the order the path can ask them: for each atom, up to
    `WORDS` words, those of the fewest endings first and then the earliest."""
    r, needs, found = compiled.atoms, compiled.gate_needs, compiled.gate_analysis
    if r is None or needs is None or found is None or compiled.tokens is None:
        return {}
    lang = ctx.lang
    zero = {str(e.id) for e in lang.lexicon.lexemes if is_zero(e)}
    met = _met(ctx, compiled, taught, zero)
    gate_forms = _gate_forms(compiled)
    out: dict[str, list[_Build]] = {}
    for t in needs.tracks:
        asked = {x.atom for x in t.rules}
        spent = {(f.target, f.host) for g in found.gates if g.track == t.track for f in g.tests}
        on = taught.on.get(t.track, {})
        chosen: dict[tuple[str, str], _Build] = {}
        for rule in t.rules:
            best: dict[str, _Build] = {}
            for host in rule.new:
                for cell in r.paradigm.get(host, []):
                    made = _build(lang, r, t.track, host, cell, zero, on, met)
                    if made is None or rule.atom not in {*cell.atoms, *cell.before, *cell.after}:
                        continue
                    pairs = {(a, host) for a in {*cell.atoms, *cell.before, *cell.after}}
                    if pairs & spent or cell.form in gate_forms.get((t.track, host), ()):
                        continue
                    made.atoms = [a for a in _new_atoms(r, t.track, host, cell) if a in asked]
                    if rule.atom not in made.atoms:
                        continue
                    if host not in best or _rank(made) < _rank(best[host]):
                        best[host] = made
            for made in sorted(best.values(), key=lambda b: (*_rank(b), b.host))[:WORDS]:
                chosen.setdefault((made.host, made.cell.form), made)
        out[t.track] = sorted(chosen.values(), key=lambda b: (b.at, b.host, b.endings))
    return out


def _rank(b: _Build) -> tuple[int, int]:
    return (len(b.endings[0]) + len(b.endings[1]), b.at)


def _new_atoms(r: Report, track: str, host: str, cell: Cell) -> list[str]:
    """The atoms of a form that no lesson or story of the track writes on its word."""

    kinds: list[dict[str, dict[str, Hosts]]] = [r.affixes, *r.atoms.values()]

    def seen(atom: str) -> bool:
        h = next((k[atom].get(track) for k in kinds if atom in k), None)
        return h is not None and (host in h.written or host in h.stories)

    every = dict.fromkeys([*cell.atoms, *cell.before, *cell.after])
    return [a for a in every if not seen(a)]


def _build(
    lang: Language,
    r: Report,
    track: str,
    host: str,
    cell: Cell,
    zero: set[str],
    on: Mapping[str, int],
    met: Mapping[Any, Mapping[str, int]],
) -> _Build | None:
    """A form of a word as one to build on a track, or None where it may not be asked there."""
    if not cell.given or " " in cell.form or cell.form in r.seen_forms.get((track, host), ()):
        return None
    endings = (
        tuple(m for m in cell.before if m not in zero),
        tuple(m for m in cell.after if m not in zero),
    )
    needed = [host, *endings[0], *endings[1]]
    if len(needed) == 1 or any(m not in on for m in needed):
        return None
    mine = _semantic(lang, host)
    shown = [
        at
        for other, at in met.get((track, endings, _kind(lang, host)), {}).items()
        if other != host and _alike(mine, _semantic(lang, other))
    ]
    if not shown:
        return None
    return _Build(host, cell, endings, max(min(shown), *(on[m] for m in needed)))


def _gate_forms(compiled: Compiled) -> dict[tuple[str, str], set[str]]:
    """(track, word) → the forms the track's gate sentences write of it."""
    tracks = {str(s.id): str(u.track or "main") for u in compiled.units for s in u.gates or []}
    out: dict[tuple[str, str], set[str]] = defaultdict(set)
    assert compiled.tokens is not None
    for check in compiled.tokens.checks:
        track = tracks.get(check.site.item.split("#", 1)[0])
        base = base_of(check.site.written)
        if track is not None and base is not None and check.form is not None:
            out[(track, str(base["lexeme"]))].add(check.form)
    return out


def _known(
    ctx: Ctx, units: Sequence[Unit], orthographies: Sequence[str]
) -> dict[tuple[str, tuple[str, ...]], list[dict[str, Any]]]:
    """The course's own tokens by their lexemes, as the gate builder reads them off its files."""
    known: dict[tuple[str, tuple[str, ...]], list[dict[str, Any]]] = {}
    for unit in units:
        for s in unit.source.sentences:
            for orth in orthographies:
                form = s.forms.get(orth)
                for t in (form.tokens or []) if form is not None else []:
                    if tk.written(t):
                        known.setdefault((orth, lexeme_key(_wrote(ctx, t))), []).append(
                            t.model_dump(mode="json", by_alias=True, exclude_none=True)
                        )
    return known


def _pieces(token: Mapping[str, Any]) -> dict[str, str]:
    """What each lexeme of a source token writes of it, where the token says."""
    return {
        LEXEME + str(x["lexeme"]).removeprefix(LEXEME): str(x["surface"])
        for x in cast(list[dict[str, Any]], token.get("lexemes") or [])
        if x.get("surface")
    }


def _without(ctx: Ctx, atom: str) -> dict[str, Any] | None:
    """The language without one branch of a rule (`rule:…|branch`), as core-cli takes it: what a
    learner who does not know the branch says. None where no rule states it so."""
    rule, _, branch = atom.partition("|")
    declared = ctx.lang.declared.model_dump(mode="json", by_alias=True, exclude_none=True)

    def names(p: Mapping[str, Any]) -> bool:
        body = cast(dict[str, Any], p.get("rewrite") or p.get("accent") or p)
        return str(body.get("id")) == rule and str(body.get("branch") or "") == branch

    phonology = cast(list[dict[str, Any]], declared.get("phonology") or [])
    kept = [p for p in phonology if not names(p)]
    if len(kept) == len(phonology):
        return None
    declared["phonology"] = kept
    lexicon = ctx.lang.lexicon.model_dump(mode="json", by_alias=True, exclude_none=True)
    return {"language": declared, "lexicon": lexicon}


def _shown(
    ctx: Ctx, words: Words, built: Sequence[tuple[_Build, Token]], orthographies: Sequence[str]
) -> dict[tuple[int, str], list[str]]:
    """(build, orthography) → its atoms that orthography shows. An ending of one form: where it
    writes letters. One ending among several by its sound: where another of them is written
    otherwise. A rule's branch: where the word without it would be."""
    pieces: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for b, token in built:
        for orth in orthographies:
            said = _pieces(token.by_orth[orth])
            for atom in b.cell.atoms:
                lexeme = atom.split("|", 1)[0]
                if lexeme in said:
                    pieces[(orth, lexeme)][atom].add(said[lexeme])
    out: dict[tuple[int, str], list[str]] = defaultdict(list)
    changed: dict[str, dict[int, str | None]] = {}
    for atom in sorted({a for b, _ in built for a in b.atoms if a.startswith("rule:")}):
        without = _without(ctx, atom)
        of = [i for i, (b, _) in enumerate(built) if atom in b.atoms]
        if without is None:
            continue
        got = ctx.cli.batch(
            [
                {
                    "op": "realise-token",
                    **without,
                    "lexemes": cast(Any, built[i][1].made)[0],
                    "spellings": False,
                }
                for i in of
            ]
        )
        changed[atom] = {
            i: str(cast(dict[str, Any], g["value"])["form"]) if g and g.get("ok") else None
            for i, g in zip(of, cast(list[dict[str, Any]], got), strict=True)
        }
    for i, (b, token) in enumerate(built):
        for orth in orthographies:
            said = _pieces(token.by_orth[orth])
            layer = words.marks_written(orth)
            for atom in b.atoms:
                lexeme = atom.split("|", 1)[0]
                if atom.startswith("rule:"):
                    other = changed.get(atom, {}).get(i)
                    if other is None or orth not in token.spelled:
                        continue
                    if words.spell(orth, other, layer) != token.spelled[orth]:
                        out[(i, orth)].append(atom)
                elif "|" not in atom:
                    if said.get(lexeme):
                        out[(i, orth)].append(atom)
                elif lexeme in said and any(
                    said[lexeme] not in theirs
                    for a, theirs in pieces[(orth, lexeme)].items()
                    if a != atom
                ):
                    out[(i, orth)].append(atom)
    return out


def build_into(ctx: Ctx, units: list[Unit], compiled: Compiled, taught: Taught) -> list[BundleUnit]:
    """The bundle's units, each with the words its nodes let a card ask to be built."""
    from nabu.compiler.build import compile_form, parts_of

    course = compiled.course
    if not course.builds:
        return compiled.units
    orthographies = list(compiled.orthographies)
    known = _known(ctx, units, orthographies)
    source = Course(
        ctx.lang.folder,  # Its files are not read here: only `known` is.
        {},
        {},
        orthographies,
        compiled.support[0] if compiled.support else "en",
        known,
        vocalized=bool(course.vocalization),
    )
    words = Words(ctx.cli, ctx.lang, ctx.profiles, source)
    unit_of = {str(n.id): i for i, u in enumerate(compiled.units) for n in u.nodes}
    node_at = {at: node for node, at in taught.node_pos.items()}
    doc_of = {str(u.source.id): u for u in units}
    out: dict[int, list[BundleBuild]] = defaultdict(list)
    scratch = dataclasses.replace(
        ctx, diags=Diagnostics(), observed=copy.deepcopy(ctx.observed), merged=dict(ctx.merged)
    )
    kept: list[SourceToken] = []  # Folded tokens are known by id(): none may be freed meanwhile.
    for builds in candidates(ctx, compiled, taught).values():
        built: list[tuple[_Build, Token]] = []
        for b in builds:
            lexemes: list[dict[str, Any]] = [
                *({"lexeme": m} for m in b.cell.before),
                {"lexeme": b.host, "base": True},
                *({"lexeme": m} for m in b.cell.after),
            ]
            token, problems = words.word(Word(lexemes))
            if token is not None and not problems:
                built.append((b, token))
        shown = _shown(ctx, words, built, orthographies)
        for i, (b, token) in enumerate(built):
            node = node_at[b.at]
            ui = unit_of[node]
            unit = doc_of[str(compiled.units[ui].id)]
            parts: list[str] = []
            forms: dict[str, dict[str, Any]] = {}
            for orth in orthographies:
                if not shown.get((i, orth)):
                    continue
                data = token.by_orth[orth]
                one = SourceToken.model_validate(data)
                kept.append(one)
                form = SentenceForm.model_construct(
                    text=str(data["surface"]), tokens=[one], reverse=None
                )
                errors = len(scratch.diags.errors)
                tagged = compile_form(scratch, course, unit.doc, ("id",), form, orth, warn=False)
                if tagged is None or len(scratch.diags.errors) != errors:
                    continue
                public = [
                    {k: v for k, v in t.items() if not k.startswith("_")} for t in tagged["tokens"]
                ]
                parts_of(ctx, taught, b.at, public, parts)
                lines = [
                    str(data["surface"]),
                    *(
                        str(a["spelling"])
                        for a in cast(
                            list[dict[str, Any]],
                            token.spellings.get(orth, {}).get("alternatives") or [],
                        )
                        if not a.get("beside")
                    ),
                ]
                if orth in compiled.pointed:
                    lines = [plain_line(ctx.cli, orth, x) for x in lines]
                forms[orth] = {
                    "text": {**tagged, "tokens": public},
                    "accept": _accept(lines),
                    "atoms": sorted(shown[(i, orth)]),
                }
            if not forms:
                continue
            short = "-".join(x.removeprefix(LEXEME) for x in (*b.endings[0], b.host, *b.endings[1]))
            out[ui].append(
                BundleBuild.model_validate(
                    {
                        "id": f"{unit.source.id}.b.{short}",
                        "node": node,
                        "host": b.host,
                        "forms": forms,
                        "parts": parts,
                        "provenance": {"author": AUTHOR, "status": "draft"},
                        "license": course.license,
                    }
                )
            )
    return [
        u.model_copy(update={"builds": out[i]}) if i in out else u
        for i, u in enumerate(compiled.units)
    ]
