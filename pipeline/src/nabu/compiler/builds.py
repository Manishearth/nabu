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

And the words a card has told apart (§4, 2; a unit's `contrasts`): for each of the same rules, a few
words the track's lessons do write, each beside what it would be with the rule come out otherwise.
Core makes those (`realise-token`'s `rivals`): *eshikga* beside *eshikka*. With it stand words to
meet the rule on (§4, 1): others the lessons write that take it, and one with the same endings that
does not (*parkka*, *kitobga*); it is asked no earlier than the first that takes it is met.

And the composed sentences that use a rule on a new word (§4, 4): each says which (`atoms`), so that
a session can ask one for a rule the learner has yet to show.
"""

from __future__ import annotations

import copy
import dataclasses
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, cast

from nabu.atoms import Cell, Hosts, Report, base_of
from nabu.compiler import tokens as tk
from nabu.compiler.composed import _accept, _wrote  # pyright: ignore[reportPrivateUsage]
from nabu.compiler.diagnostics import Diagnostics
from nabu.compiler.gates import cells_of, word_of
from nabu.compose import lexeme_key, plain_line
from nabu.gate_builder import Course, Token, Word, Words
from nabu.lexicon import LEXEME, Language
from nabu.paradigms import is_zero
from nabu.schema.models import (
    BundleAtom,
    BundleBuild,
    BundleComposed,
    BundleContrast,
    BundleUnit,
    SentenceForm,
    SourceToken,
)

if TYPE_CHECKING:
    from nabu.compiler.build import Compiled, Ctx, Taught, Unit

#: Who made it: the generator and its version (Provenance's `generated:` kind).
AUTHOR = "generated:build@1"
#: Words shipped for one atom on one track: two establish it (ADR 0172, ruling 3), and a word whose
#: answer was shown is new no more, so as many again. REVIEW.
WORDS = 4
#: Words that take the rule, set beside one to tell apart.
LIKE = 2

#: The endings a word writes: those before it, those after.
Endings = tuple[tuple[str, ...], tuple[str, ...]]


@dataclass
class _Build:
    """A word with its endings: one to build, or one to tell apart."""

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


def _written(
    ctx: Ctx, compiled: Compiled, taught: Taught
) -> dict[str, tuple[list[_Build], list[_Build]]]:
    """Each track's words to tell apart, in the path's order, each for one atom: words its lessons
    write, those of the fewest endings first and then the earliest. And every word they write with
    endings, to set beside them, in the same order."""
    r, needs = compiled.atoms, compiled.gate_needs
    if r is None or needs is None or compiled.tokens is None:
        return {}
    lang = ctx.lang
    zero = {str(e.id) for e in lang.lexicon.lexemes if is_zero(e)}
    met = _met(ctx, compiled, taught, zero)
    out: dict[str, tuple[list[_Build], list[_Build]]] = {}
    for t in needs.tracks:
        on = taught.on.get(t.track, {})
        asked = {x.atom for x in t.rules}
        best: dict[str, dict[str, _Build]] = defaultdict(dict)
        every: list[_Build] = []
        for host, cells in r.paradigm.items():
            seen = r.seen_forms.get((t.track, host), ())
            for cell in cells:
                atoms = asked & {*cell.atoms}
                if not cell.given or " " in cell.form or cell.form not in seen:
                    continue
                endings = _endings(cell, zero)
                needed = [host, *endings[0], *endings[1]]
                at = met.get((t.track, endings, _kind(lang, host)), {}).get(host)
                if at is None or len(needed) == 1 or any(m not in on for m in needed):
                    continue
                place = max(at, *(on[m] for m in needed))
                every.append(_Build(host, cell, endings, place, sorted(atoms)))
                for atom in atoms:
                    b = _Build(host, cell, endings, place, [atom])
                    if host not in best[atom] or _rank(b) < _rank(best[atom][host]):
                        best[atom][host] = b
        chosen = [
            b
            for _, hosts in sorted(best.items())
            for b in sorted(hosts.values(), key=lambda b: (*_rank(b), b.host))[:WORDS]
        ]
        out[t.track] = (
            sorted(chosen, key=lambda b: (b.at, b.host, b.endings, b.atoms)),
            sorted(every, key=lambda b: (*_rank(b), b.host)),
        )
    return out


def _unlike(ctx: Ctx, b: _Build, every: Iterable[_Build], met: set[str]) -> _Build | None:
    """A word met by then that does not take the word's atom, to set beside it: none of those
    there already, of its part of speech, with the same endings, else with the ending the atom is
    of."""
    (atom,) = b.atoms
    ending = atom.split("|", 1)[0]
    pos = _kind(ctx.lang, b.host)[0]
    others = [
        x
        for x in every
        if x.at <= b.at
        and x.host not in met
        and atom not in x.cell.atoms
        and _kind(ctx.lang, x.host)[0] == pos
    ]
    same = next((x for x in others if x.endings == b.endings), None)
    return same or next((x for x in others if ending in (*x.endings[0], *x.endings[1])), None)


def _endings(cell: Cell, zero: set[str]) -> Endings:
    return (
        tuple(m for m in cell.before if m not in zero),
        tuple(m for m in cell.after if m not in zero),
    )


def _lexemes(b: _Build) -> list[dict[str, Any]]:
    """Every lexeme of the word, zeros too, as core takes them."""
    return [
        *({"lexeme": m} for m in b.cell.before),
        {"lexeme": b.host, "base": True},
        *({"lexeme": m} for m in b.cell.after),
    ]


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
    endings = _endings(cell, zero)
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


#: Orthography → atom → what the orthography writes with the atom come out otherwise.
Rivals = dict[str, dict[str, list[str]]]
_Made = tuple[_Build, Token, Rivals]


def _rivals(
    ctx: Ctx, words: Words, built: Sequence[tuple[_Build, Token]], orthographies: Sequence[str]
) -> list[Rivals]:
    """Each word's rivals (core's `rivals`), spelled, but for the word's own spellings."""
    got = ctx.cli.batch(
        [
            {
                "op": "realise-token",
                **words.args,
                "lexemes": cast(Any, token.made)[0],
                "spellings": False,
                "rivals": True,
            }
            for _, token in built
        ]
    )
    out: list[Rivals] = []
    for (_, token), g in zip(built, cast(list[dict[str, Any]], got), strict=True):
        value = cast(dict[str, Any], g.get("value") or {})
        found: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
        for rival in cast(list[dict[str, str]], value.get("rivals") or []):
            for orth in orthographies:
                if orth not in token.spelled:
                    continue
                spelled = words.spell(orth, rival["form"], words.marks_written(orth))
                theirs = found[orth][rival["atom"]]
                own = {token.spelled[orth], *_free(token, orth)}
                if spelled and spelled not in {*own, *theirs}:
                    theirs.append(spelled)
        out.append(found)
    return out


def _free(token: Token, orth: str) -> list[str]:
    """The word's other spellings an orthography takes whatever stands beside it."""
    others = cast(list[dict[str, Any]], token.spellings.get(orth, {}).get("alternatives") or [])
    return [str(a["spelling"]) for a in others if not a.get("beside")]


def _shown(b: _Build, token: Token, orth: str, rivals: Rivals) -> list[str]:
    """A word's atoms that an orthography shows: an ending of one form, where it writes letters;
    any other, where it would be written otherwise come out otherwise."""
    said = _pieces(token.by_orth[orth])
    theirs = rivals.get(orth, {})
    return [
        a for a in b.atoms if (theirs.get(a) if a.startswith("rule:") or "|" in a else said.get(a))
    ]


def build_into(ctx: Ctx, units: list[Unit], compiled: Compiled, taught: Taught) -> list[BundleUnit]:
    """The bundle's units, each with the words its nodes let a card ask to be built."""
    from nabu.compiler.build import compile_form, fold_token, parts_of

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
    scratch = dataclasses.replace(
        ctx, diags=Diagnostics(), observed=copy.deepcopy(ctx.observed), merged=dict(ctx.merged)
    )
    kept: list[SourceToken] = []  # Folded tokens are known by id(): none may be freed meanwhile.

    def made(of: Sequence[_Build]) -> list[_Made]:
        """The words core makes of these, each with its rivals."""
        built: list[tuple[_Build, Token]] = []
        for b in of:
            token, problems = words.word(Word(_lexemes(b)))
            if token is not None and not problems:
                built.append((b, token))
        rivals = _rivals(ctx, words, built, orthographies)
        return [(b, token, r) for (b, token), r in zip(built, rivals, strict=True)]

    def text_of(b: _Build, token: Token, orth: str, parts: list[str]) -> dict[str, Any] | None:
        """The word as the bundle writes it, its parts added to `parts`."""
        unit = doc_of[str(compiled.units[unit_of[node_at[b.at]]].id)]
        data = token.by_orth[orth]
        one = SourceToken.model_validate(data)
        kept.append(one)
        folded = fold_token(scratch, one)
        if folded is not None:
            kept.append(folded)
            one = folded
        else:
            # A word the course writes comes folded, as its token is: what it merges is the cell's.
            scratch.merged[id(one)] = _lexemes(b)
        form = SentenceForm.model_construct(text=str(data["surface"]), tokens=[one], reverse=None)
        errors = len(scratch.diags.errors)
        tagged = compile_form(scratch, course, unit.doc, ("id",), form, orth, warn=False)
        if tagged is None or len(scratch.diags.errors) != errors:
            return None
        public = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tagged["tokens"]]
        parts_of(ctx, taught, b.at, public, parts)
        return {**tagged, "tokens": public}

    def entry(b: _Build, kind: str, forms: Mapping[str, Any], parts: list[str]) -> dict[str, Any]:
        """What a word to build and one to tell apart have in common."""
        unit = compiled.units[unit_of[node_at[b.at]]]
        short = "-".join(x.removeprefix(LEXEME) for x in (*b.endings[0], b.host, *b.endings[1]))
        return {
            "id": f"{unit.id}.{kind}.{short}",
            "node": node_at[b.at],
            "host": b.host,
            "forms": forms,
            "parts": parts,
            "provenance": {"author": AUTHOR, "status": "draft"},
            "license": course.license,
        }

    builds: dict[int, list[BundleBuild]] = defaultdict(list)
    for of in candidates(ctx, compiled, taught).values():
        for b, token, rivals in made(of):
            parts: list[str] = []
            forms: dict[str, dict[str, Any]] = {}
            for orth in orthographies:
                shown = _shown(b, token, orth, rivals)
                text = text_of(b, token, orth, parts) if shown else None
                if text is None:
                    continue
                lines = [str(token.by_orth[orth]["surface"]), *_free(token, orth)]
                if orth in compiled.pointed:
                    lines = [plain_line(ctx.cli, orth, x) for x in lines]
                forms[orth] = {"text": text, "accept": _accept(lines), "atoms": sorted(shown)}
            if forms:
                one = BundleBuild.model_validate(entry(b, "b", forms, parts))
                builds[unit_of[node_at[b.at]]].append(one)
    contrasts: dict[int, list[BundleContrast]] = defaultdict(list)
    for of, every in _written(ctx, compiled, taught).values():
        words_of: dict[str, list[tuple[_Build, Token, dict[str, list[str]]]]] = defaultdict(list)
        for b, token, rivals in made(of):
            (atom,) = b.atoms
            others = {
                orth: x
                for orth in orthographies
                # Where the course writes the word otherwise than the rules do, more would differ.
                if token.by_orth[orth]["surface"] == token.spelled[orth]
                # Never one the orthography cannot write: a rule's vowel no rule settled.
                and (
                    x := [
                        o for o in rivals.get(orth, {}).get(atom, []) if not words.outside(orth, o)
                    ]
                )
            }
            if others:
                words_of[atom].append((b, token, others))
        for atom, takers in words_of.items():
            for b, token, others in takers:
                # The rule is met on other words that take it before it is asked of this one.
                likes = sorted(
                    (x for x in takers if x[0].host != b.host),
                    key=lambda x: (x[0].endings != b.endings, x[0].at),
                )
                first = min((x[0].at for x in likes), default=b.at)
                asked = dataclasses.replace(b, at=max(b.at, first))
                met = [x for x in likes if x[0].at <= asked.at][:LIKE]
                against = (
                    _unlike(ctx, asked, every, {b.host, *(x[0].host for x in met)}) if met else None
                )
                other = next(iter(made([against])), None) if against is not None else None
                parts = []
                beside: list[str] = []
                forms = {}
                for orth, not_it in others.items():
                    text = text_of(asked, token, orth, parts)
                    if text is None:
                        continue
                    like = [
                        t
                        for x, tok, shown in met
                        if orth in shown and (t := text_of(x, tok, orth, beside)) is not None
                    ]
                    unlike = text_of(other[0], other[1], orth, beside) if other and like else None
                    forms[orth] = {
                        "text": text,
                        "others": [
                            {**text, "tokens": [{"surface": x, "kind": "lexical"}]} for x in not_it
                        ],
                        **({"like": like} if like else {}),
                        **({"unlike": unlike} if unlike is not None else {}),
                    }
                if forms:
                    data = entry(asked, "c", forms, parts) | {"atom": atom}
                    data["id"] += f".{atom.split(':', 1)[-1]}"
                    one = BundleContrast.model_validate(data)
                    contrasts[unit_of[node_at[asked.at]]].append(one)
    shown = _uses(ctx, compiled, taught, made)
    return [
        u.model_copy(
            update={
                "builds": builds.get(i),
                "contrasts": contrasts.get(i),
                "composed": [_labelled(c, shown) for c in u.composed] if u.composed else u.composed,
            }
        )
        for i, u in enumerate(compiled.units)
    ]


#: (composed sentence, orthography) → the atoms it shows on a new word, each with the word.
Uses = dict[tuple[str, str], list[BundleAtom]]


def _uses(
    ctx: Ctx, compiled: Compiled, taught: Taught, made: Callable[[Sequence[_Build]], list[_Made]]
) -> Uses:
    """The rules each composed sentence uses on a word its track's lessons never write with them
    (§4, 4), where rules alone give the word and the orthography shows the rule."""
    r, needs = compiled.atoms, compiled.gate_needs
    if r is None or needs is None:
        return {}
    zero = {str(e.id) for e in ctx.lang.lexicon.lexemes if is_zero(e)}
    asked = {t.track: {x.atom for x in t.rules} for t in needs.tracks}
    cells = cells_of(r)
    # Each such word once a track, with the sentences that write it.
    words: dict[tuple[str, str, str], tuple[_Build, set[tuple[str, str]]]] = {}
    for u in compiled.units:
        track = str(u.track or "main")
        for c in u.composed or []:
            for orth, form in c.forms.items():
                for i in form.changed:
                    token = form.text.tokens[i].model_dump(mode="json", exclude_none=True)
                    word = word_of(token)
                    cell = None if word is None else cells.get(word)
                    if word is None or cell is None or not cell.given or " " in cell.form:
                        continue
                    host = word[0]
                    atoms = [
                        a for a in _new_atoms(r, track, host, cell) if a in asked.get(track, set())
                    ]
                    if atoms:
                        at = taught.node_pos[str(c.node)]
                        b = _Build(host, cell, _endings(cell, zero), at, atoms)
                        words.setdefault((track, host, cell.form), (b, set()))[1].add(
                            (str(c.id), str(orth))
                        )
    where = {id(b): sites for b, sites in words.values()}
    out: Uses = defaultdict(list)
    for b, token, rivals in made([b for b, _ in words.values()]):
        for item, orth in sorted(where[id(b)]):
            out[item, orth] += [
                BundleAtom(atom=a, host=b.host) for a in _shown(b, token, orth, rivals)
            ]
    return out


def _labelled(c: BundleComposed, shown: Uses) -> BundleComposed:
    forms = {
        orth: f.model_copy(update={"atoms": shown.get((str(c.id), str(orth))) or None})
        for orth, f in c.forms.items()
    }
    return c.model_copy(update={"forms": forms})
