"""The gate pool's analysis (ADR 0173 §6, §7), for a course with gate sentences: what each tests
(shipped as its `tests`), the cycles (`gate.circular`) and what the pool lacks (`gate.missing`).
The analysis is nabu.gates'; this applies it to a compiled course. And that no gate sentence is
one the learner can have seen (`gate.seen`)."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, cast

from pydantic import BaseModel

from nabu.atoms import SHORT, Cell, Hosts, Report, base_of, by_sound, report, scheme_relations
from nabu.gates import analyse, measure
from nabu.schema.models import BundleAtom, BundleGateTest, BundleUnit

if TYPE_CHECKING:
    from nabu.compiler.build import Compiled, Ctx, Unit
    from nabu.compiler.diagnostics import Loc
    from nabu.schema.models import CourseSource


def gate_units(ctx: Ctx, course: CourseSource, units: list[Unit], compiled: Compiled) -> None:
    """Each gate sentence with what it tests, each lesson sentence with the atoms it takes (the
    gate's standings read them); the lints at the source's gate sentences."""
    if compiled.tokens is None or not any(u.gates for u in compiled.units):
        return
    schemes, answers = scheme_relations()
    r = report(
        course.id,
        compiled.tokens,
        compiled.units,
        compiled.lexicon,
        ctx.cli,
        schemes,
        answers,
    )
    facets = [str(getattr(f, "value", f)) for f in course.facets] if course.facets else None
    needs = measure(r, compiled.lexicon, facets)
    compiled.atoms, compiled.gate_needs = r, needs
    rule_lints(ctx, course, units, r)
    found = analyse(r, needs, compiled.tokens, compiled.units, ctx.cli, schemes)
    compiled.gate_analysis = found
    where: dict[str, Loc] = {}
    first: dict[str, Loc] = {}
    for unit in units:
        for si, s in enumerate(unit.source.sentences):
            if s.gate:
                where[s.id] = unit.doc.loc("sentences", si)
                first.setdefault(unit.track, where[s.id])
        first.setdefault(unit.track, unit.doc.loc("id"))
    for track, target in found.circular:
        gates = [
            g.id
            for g in found.gates
            if g.track == track and any(f.target == target for f in g.tests)
        ]
        ctx.diags.report(
            "gate.circular",
            f"{target} ({track}): every gate of it holds a part whose gates hold it"
            f" ({', '.join(gates)}): those parts may stand at ready",
            where[gates[0]],
        )
    for track, target, have, need in found.missing:
        ctx.diags.report(
            "gate.missing",
            f"{target} ({track}): {have} gate sentence(s) of its own, {need} needed (one a"
            " direction, one that asks production where it is asked; a sentence serves one gate)",
            first[track],
        )
    tests = {
        g.id: [
            BundleGateTest.model_validate(
                {
                    "target": f.target,
                    "kind": f.kind,
                    **({"host": f.host} if f.host else {}),
                    **({"ready": f.ready} if f.ready else {}),
                }
            )
            for f in g.tests
        ]
        for g in found.gates
    }
    # Only what some gate tests: the standings read nothing else (a zero, a letter no gate asks).
    targets = {f.target for g in found.gates for f in g.tests}
    atoms = {
        item: [BundleAtom(atom=atom, host=host) for atom, host in sorted(pairs) if atom in targets]
        for item, pairs in r.by_item.items()
    }
    # A gate sentence's: every gated target it takes, tested or not (each must be learned, §6).
    involved = {
        g.id: [BundleAtom(atom=atom, host=host) for atom, host in sorted(g.pairs)]
        for g in found.gates
    }
    compiled.units = [
        u.model_copy(
            update={
                "sentences": [
                    s.model_copy(update={"atoms": atoms.get(str(s.id)) or None})
                    for s in u.sentences
                ],
                **(
                    {
                        "gates": [
                            s.model_copy(
                                update={
                                    "tests": tests.get(s.id) or None,
                                    "atoms": involved.get(str(s.id)) or None,
                                }
                            )
                            for s in u.gates
                        ]
                    }
                    if u.gates
                    else {}
                ),
            }
        )
        for u in compiled.units
    ]


def rule_lints(ctx: Ctx, course: CourseSource, units: list[Unit], r: Report) -> None:
    """Where the course falls short of its rules (ADR 0172 §1a): a track's atoms its lessons write
    on no word (`rule.unexercised`) or on one (`rule.single-host`), at the node that introduces the
    atom's lexeme or rule, else at the track's first unit; and the alternations stated on several
    lexemes (`rule.repeated-alternation`)."""
    first: dict[str, Loc] = {}
    taught: dict[tuple[str, str], Loc] = {}
    for unit in units:
        first.setdefault(unit.track, unit.doc.loc("id"))
        for ni, node in enumerate(unit.source.nodes):
            for part in node.introduces or []:
                taught.setdefault((unit.track, str(part)), unit.doc.loc("nodes", ni))
    for track in r.tracks:
        if track not in first:
            continue
        for kind, by_atom in r.atoms.items():
            for atom in sorted(by_atom):
                if r.status(kind, atom, track) not in SHORT:
                    continue
                hosts = by_atom[atom].get(track) or Hosts()
                loc = taught.get((track, atom.split("|", 1)[0]), first[track])
                others = sorted(hosts.askable - set(hosts.written))
                could = f"; it could be on {', '.join(others[:4])}" if others else ""
                if hosts.written:
                    ctx.diags.report(
                        "rule.single-host",
                        f"{atom} ({track}): only {next(iter(hosts.written))} has it{could}",
                        loc,
                    )
                else:
                    ctx.diags.report(
                        "rule.unexercised",
                        f"{atom} ({track}): no lesson sentence writes it{could}",
                        loc,
                    )
    for a in r.alternations:
        if by_sound(a) and first:
            ctx.diags.report(
                "rule.repeated-alternation",
                f"{', '.join(a.lexemes)}: chosen alike ({' | '.join(a.conditions)})",
                next(iter(first.values())),
            )


def _said(tokens: list[dict[str, Any]]) -> tuple[object, ...]:
    """What a text says, as the lexemes each word writes (with what is merged into each and the
    values chosen there) and the numbers and symbols it writes: never its letters, case or
    punctuation, so a gate cannot pass by a capital or a comma alone."""
    words: list[object] = []
    for t in tokens:
        kind = t.get("kind")
        if kind in ("punct", "space"):
            continue
        written: list[dict[str, Any]] = t.get("lexemes") or (
            [{"lexeme": t["lexeme"], "feats": t.get("feats")}] if t.get("lexeme") else []
        )
        if kind != "lexical" or not written:
            words.append(t.get("surface"))
            continue
        lexemes: list[object] = []
        for w in written:
            merged: list[str] = w.get("merged") or []
            feats: dict[str, str] = w.get("feats") or {}
            lexemes.append((w.get("lexeme"), tuple(sorted(merged)), tuple(sorted(feats.items()))))
        words.append(tuple(lexemes))
    return tuple(words)


def _texts(node: object) -> list[tuple[str, tuple[object, ...]]]:
    """Every text under a part of a unit, per orthography: (orthography, what it says)."""
    out: list[tuple[str, tuple[object, ...]]] = []
    if isinstance(node, dict):
        d = cast("dict[str, Any]", node)
        if isinstance(d.get("tokens"), list) and d.get("orthography"):
            out.append((str(d["orthography"]), _said(d["tokens"])))
        else:
            for v in d.values():
                out += _texts(v)
    elif isinstance(node, list):
        for v in cast("list[object]", node):
            out += _texts(v)
    return out


def gate_texts(units: Sequence[BundleUnit]) -> set[tuple[str, tuple[object, ...]]]:
    """What the gate sentences of `units` say, per orthography: what no other text of the course
    may say (`gate.seen`; the composer leaves out a sentence that would)."""
    return {said for u in units for g in _dumped(u.gates) for said in _texts(g["forms"])}


def says(text: Mapping[str, Any]) -> tuple[str, tuple[object, ...]] | None:
    """What a compiled text (its orthography and tokens) says, as `gate.seen` compares texts."""
    found = _texts(text)
    return found[0] if found else None


#: A word and the lexemes merged with it, sorted.
Word = tuple[str, tuple[str, ...]]


def cells_of(r: Report) -> dict[Word, Cell]:
    """Each form the rules give, by its word and the lexemes merged with it (zeros too)."""
    return {
        (host, tuple(sorted([*c.before, *c.after]))): c
        for host, cs in r.paradigm.items()
        for c in cs
    }


def word_of(token: Mapping[str, Any]) -> Word | None:
    """A bundle token's word and the lexemes merged with it, as `cells_of` keys them."""
    parts = cast(list[dict[str, Any]], token.get("lexemes") or [])
    base = base_of(parts)
    if base is None:
        return None
    every = [str(x) for p in parts for x in [p["lexeme"], *cast(list[str], p.get("merged") or [])]]
    every.remove(str(base["lexeme"]))
    return str(base["lexeme"]), tuple(sorted(every))


def _words(sentence: Mapping[str, Any]) -> set[Word]:
    """Every word a bundled sentence writes, in any orthography."""
    forms = cast(dict[str, dict[str, Any]], sentence["forms"])
    return {w for f in forms.values() for t in f["text"]["tokens"] if (w := word_of(t)) is not None}


def spare_gates(compiled: Compiled) -> None:
    """Leaves out each composed sentence that would show a rule on a word its track's gates ask it
    on (ADR 0172 §2: a rule is shown on a word never seen with it). No lesson writes such a pair, so
    only the composer could give it away."""
    r, found = compiled.atoms, compiled.gate_analysis
    if r is None or found is None:
        return
    cells = cells_of(r)
    asked: dict[str, set[tuple[str, str]]] = defaultdict(set)
    hosts: dict[str, set[str]] = defaultdict(set)
    for g in found.gates:
        asked[g.track] |= {(f.target, f.host) for f in g.tests if f.host is not None}
        hosts[g.id] |= {f.host for f in g.tests if f.host is not None}
    # And the very words, for one the tables do not have (a copula on a noun in a case).
    words: dict[str, set[Word]] = defaultdict(set)
    written: dict[str, set[Word]] = defaultdict(set)
    for u in compiled.units:
        track = str(u.track or "main")
        for s in _dumped(u.gates):
            words[track] |= {w for w in _words(s) if w[1] and w[0] in hosts[s["id"]]}
        for s in _dumped(u.sentences):
            written[track] |= _words(s)

    def shows(track: str, forms: Mapping[str, Mapping[str, Any]]) -> bool:
        for form in forms.values():
            for i in form["changed"]:
                word = word_of(form["text"]["tokens"][i])
                if word is None or word in written[track]:
                    continue
                cell = cells.get(word)
                atoms = () if cell is None else (*cell.atoms, *cell.before, *cell.after)
                if word in words[track] or any((a, word[0]) in asked[track] for a in atoms):
                    return True
        return False

    compiled.units = [
        u.model_copy(
            update={
                "composed": [
                    c
                    for c, dumped in zip(u.composed, _dumped(u.composed), strict=True)
                    if not shows(str(u.track or "main"), dumped["forms"])
                ]
                or None
            }
        )
        if u.composed
        else u
        for u in compiled.units
    ]


def _dumped(x: Sequence[BaseModel] | None) -> list[dict[str, Any]]:
    """A list of models as JSON, or none."""
    return [m.model_dump(mode="json", by_alias=True, exclude_none=True) for m in x or []]


def seen_gates(ctx: Ctx, units: list[Unit], compiled: Compiled) -> None:
    """`gate.seen`: a gate sentence that says, in some orthography, what a lesson sentence, a story
    line (its options too), a composed sentence or an earlier gate says. Over the whole course,
    every track: a learner may change tracks."""
    if not any(u.gates for u in compiled.units):
        return
    shown: dict[tuple[str, tuple[object, ...]], str] = {}
    for u in compiled.units:
        for s in _dumped(u.sentences) + _dumped(u.composed):
            for said in _texts(s["forms"]):
                shown.setdefault(said, s["id"])
        for story in _dumped(u.stories):
            for said in _texts(story["steps"]):
                shown.setdefault(said, story["id"])
    where = {
        s.id: unit.doc.loc("sentences", si)
        for unit in units
        for si, s in enumerate(unit.source.sentences)
        if s.gate
    }
    for u in compiled.units:
        for g in _dumped(u.gates):
            said = _texts(g["forms"])
            match = next((shown[x] for x in said if x in shown), None)
            if match is not None:
                ctx.diags.report(
                    "gate.seen",
                    f"{g['id']} says what {match} says: a gate is a sentence never seen",
                    where[g["id"]],
                )
            for x in said:
                shown.setdefault(x, g["id"])
