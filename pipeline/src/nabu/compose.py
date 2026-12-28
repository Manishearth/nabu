"""Sentences composed from a course's own (step 2 of recombination: languages/chg/notes/rules.md,
"Composed sentences"; the owner's rulings of 2026-12-07 and 2026-12-08).

A composed sentence is a course sentence with one word put in another's place, its head made again
by the one merge across words: a subject swapped (män kättim → ular kättilär), or, where the
course lists its part of speech (`lexicalSwaps`), a word's lexeme put for another of another
meaning (man kitābni oqudum → man atni oqudum). The engine writes the whole new sentence, or says
why there is none (core-cli `sentence-swaps`, after `find-heads` for the relations; Katantra's
spec/sentences.md, ADR 0197), given the course's sentences, whose ways of writing a word it
follows. This module picks which words are asked about and which lexemes each tries
(`candidates`), and says what a learner would need to have been taught at the sentence's place.
Its accept set is the sentence and its variants (the subject left out, an ending left unmarked, by
language.yaml's `drop` and `unmarked`), which the compiler also asks of every authored sentence's
`reverse` (`sentence-variants`; `grading.variant-missing`). Nothing here realises, spells, writes
or matches. A composed sentence is
grammatical by the rules; whether it is sensible is not asked (absurd ones are welcome).
"""

from __future__ import annotations

import hashlib
import unicodedata
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal, cast

import regex

from nabu import yamlio
from nabu.corecli import CoreCli
from nabu.forms import Site, TokenReport, language_args
from nabu.heads import FormHeads, find, word_of
from nabu.notation import escape, segments, unbracketed
from nabu.schema import OrthographyProfile
from nabu.schema.models import BundleLexicon, BundleUnit, LexicalSwaps
from nabu.schemes import schemes

#: The kinds of swap (the bundle's `swap.kind`).
type SwapKind = Literal["grammatical", "lexical"]

#: What stands between two words: each run of spaces, and each run of marks.
_BETWEEN = regex.compile(r"\p{White_Space}+|\P{White_Space}+")


@dataclass(frozen=True)
class ComposedToken:
    """A word of a composed sentence that is not the course's: its surface, the lexemes it writes
    (base first marked), and its readings in each scheme whose Latin orthography spells forms."""

    n: int
    surface: str
    lexemes: list[dict[str, Any]]
    readings: dict[str, str] = field(default_factory=lambda: {})
    #: Its lexical form, as the merge makes it (what a vocalization layer spells its marks from).
    form: str | None = None
    #: Its surface without the capital it has for opening its sentence, where core gave it that.
    uncapitalised: str | None = None


@dataclass(frozen=True)
class Composed:
    """A course sentence with word `n`'s base `replaced` by `lexeme`: its text, the words that
    changed, and the lexemes it needs that are not taught at the sentence's place (none: a learner
    there could be asked it)."""

    item: str
    orth: str
    file: str
    line: int
    n: int
    replaced: str
    lexeme: str
    text: str
    changed: list[ComposedToken]
    untaught: list[str]
    #: The course's own sentence with this text, where it has one (no new sentence, then).
    authored: str | None = None
    #: Each changed word the course writes (the same lexemes) as core spells none of its ways:
    #: the course's surface, which it is written as, and core's (a spelling to look at).
    differs: list[tuple[str, list[str]]] = field(default_factory=lambda: [])
    #: Its other texts by the subject rules (`phrase-variants`): with the text, its accept set.
    variants: list[str] = field(default_factory=lambda: [])
    #: Each variant's words put in place of the composed sentence's (None: left out), by number.
    variant_puts: list[dict[int, str | None]] = field(default_factory=lambda: [])
    #: Which swap it is (ADR 0171, Rulings of 2026-12-15): `grammatical`, a word swapped for one
    #: its head merges with (`phrase-swaps`: a subject); `lexical`, another lexeme of another
    #: meaning in a word's place (`phrase-puts`, `lexicalSwaps`). A release keeps them apart.
    kind: SwapKind = "grammatical"
    #: Known to be absurd (ADR 0186): core's swap says the lexeme put in has semantic classes,
    #: none of which its head's frame expects in its slot. Shipped all the same, marked.
    absurd: bool = False
    #: The values the lexeme put in chooses here, where core puts it in once for each (sk on, with
    #: each number: on je, oni sú).
    chosen: dict[str, str] = field(default_factory=lambda: {})


def _taught(units: Sequence[BundleUnit]) -> dict[str, tuple[str, set[str]]]:
    """Each sentence's node, and what its track has introduced up to and including that node."""
    out: dict[str, tuple[str, set[str]]] = {}
    seen: dict[str, set[str]] = {}
    for unit in units:
        track = str(unit.track or "main")
        taught = seen.setdefault(track, set())
        for node in unit.nodes:
            taught.update(str(i) for i in node.introduces or [])
            for sid in node.sentences or []:
                out[str(sid)] = (str(node.id), set(taught))
    return out


def _texts(
    units: Sequence[BundleUnit],
    orth: str,
    written: Mapping[tuple[str, str], Sequence[str]] | None = None,
) -> dict[str, str]:
    """Each sentence's text in `orth`, a word as the source writes it where the bundle added vowel
    marks (`written`, ADR 0053: fa, apc), so the sentence is composed from the source and compiled
    with its marks as an authored one is."""
    out: dict[str, str] = {}
    for unit in units:
        for s in unit.sentences:
            if orth not in s.forms:
                continue
            tokens = [str(t.surface) for t in s.forms[orth].text.tokens]
            plain = (written or {}).get((str(s.id), orth))
            out[str(s.id)] = "".join(
                plain if plain is not None and len(plain) == len(tokens) else tokens
            )
    return out


def _latin(
    orth_sites: Iterable[Site], profiles: Mapping[str, OrthographyProfile]
) -> dict[str, str]:
    """The schemes whose readings the form spells (their `latin` orthography states `spell`), by
    that orthography: chg's Schluessel."""
    used = {latin for site in orth_sites for latin, _ in site.readings}
    out: dict[str, str] = {}
    for sid, scheme in schemes().items():
        latin = None if scheme.latin is None else str(scheme.latin)
        profile = None if latin is None else profiles.get(latin)
        if latin in used and profile is not None and profile.spell is not None:
            out[latin] = sid
    return out


def lexeme_key(lexemes: Iterable[Mapping[str, Any]]) -> tuple[str, ...]:
    """A word's lexemes, whatever their order, with the values each chooses."""
    out: list[str] = []
    for w in lexemes:
        feats = cast(Mapping[str, str], w.get("feats") or {})
        out.append(f"{w['lexeme']}{sorted(feats.items())}")
    return tuple(sorted(out))


def phrase_words(f: FormHeads) -> list[dict[str, Any]]:
    """A form's words as core-cli's phrase words, with the relations found."""
    joined = {r.n: r for r in f.found}
    return [
        {
            **word_of(n, s),
            **({"head": joined[n].head, "rel": joined[n].rel} if n in joined else {}),
        }
        for n, s in enumerate(f.sites, 1)
    ]


def notation_of(report: TokenReport) -> dict[str, Any]:
    """The language's notation, as core-cli's `spell` takes it."""
    declared = report.lang.declared.notation
    return (
        {"sets": {}}
        if declared is None
        else declared.model_dump(mode="json", by_alias=True, exclude_none=True)
    )


@dataclass(frozen=True)
class Body:
    """The course's sentences in one orthography as core-cli's `sentence-…` operations take them
    (Katantra's spec/sentences.md): the arguments every request shares, and each item's place."""

    args: dict[str, Any]
    at: dict[str, int]


def body_of(
    report: TokenReport,
    orth: str,
    texts: Mapping[str, str],
    forms: Iterable[FormHeads],
    *,
    layer: str | None = None,
    schemes: Collection[str] = (),
    latin: Mapping[str, str] | None = None,
) -> Body:
    """The sentences `texts` in `orth`, each cut into its words (its `forms`' tokens, with the
    heads found) and what stands between them. `layer`: the marks the course writes in its text;
    `schemes`: the readings a new word is given, some read off a Latin orthography (`latin`, the
    scheme by that orthography: `_latin`). Story lines are no part of it: they keep their source's
    spellings."""
    made = {id(c.site): c.form for c in report.checks}
    sentences: list[list[dict[str, Any]]] = []
    at: dict[str, int] = {}
    for f in forms:
        if f.orth != orth or f.item not in texts:
            continue
        tokens = _tokens(texts[f.item], f, made, latin or {})
        if tokens is not None:
            at[f.item] = len(sentences)
            sentences.append(tokens)
    args = {
        **language_args(report.lang),
        "profile": orth,
        "notation": notation_of(report),
        **({"layer": layer} if layer else {}),
        "schemes": sorted(schemes),
        "sentences": sentences,
    }
    return Body(args, at)


def _tokens(
    text: str, f: FormHeads, made: Mapping[int, str | None], latin: Mapping[str, str]
) -> list[dict[str, Any]] | None:
    """A sentence's text as core's sentence tokens: its words found in order, and what stands
    between them, spaces apart from marks. None where a word is not found."""
    out: list[dict[str, Any]] = []
    end = 0
    for word, site in zip(phrase_words(f), f.sites, strict=True):
        i = text.find(site.surface, end)
        if i < 0:
            return None
        out.extend({"text": x} for x in _BETWEEN.findall(text[end:i]))
        end = i + len(site.surface)
        form = made.get(id(site))
        readings = {latin[x]: r for x, r in site.readings if x in latin}
        out.append(
            {
                "text": site.surface,
                **{k: v for k, v in word.items() if k != "n"},
                **({"form": form} if form is not None else {}),
                **({"contexts": list(site.context)} if site.context else {}),
                **({"readings": readings} if readings else {}),
            }
        )
    out.extend({"text": x} for x in _BETWEEN.findall(text[end:]))
    return out


def _variants(
    given: Sequence[Mapping[str, Any]], words: Mapping[int, str]
) -> list[tuple[str, dict[int, str | None]]]:
    """A sentence's variants as core gives them: each text, and the words it writes otherwise by
    number (None: left out). A word that now opens the sentence goes without the capital core gave
    it, as an accept set's lines write it (si brat, beside Ty si brat), and is none of those where
    the sentence's `words` write it so already: the author's alternatives for it stay."""
    return [
        (
            str(v.get("uncapitalised", v["text"])),
            {
                int(w["n"]): w.get("uncapitalised", w["text"])
                for w in v["words"]
                if "uncapitalised" not in w or w["uncapitalised"] != words.get(int(w["n"]))
            },
        )
        for v in given
    ]


def _words(sentence: Iterable[Mapping[str, Any]]) -> dict[int, str]:
    """A sentence's words as core counts them: its tokens that write lexemes, from 1."""
    return {n: str(t["text"]) for n, t in enumerate((t for t in sentence if "lexemes" in t), 1)}


def variants(
    cli: CoreCli, body: Body, items: Sequence[str], said: Mapping[str, tuple[str, str]]
) -> list[list[tuple[str, dict[int, str | None]]]]:
    """Each sentence's other texts by its words' hosts (core-cli `sentence-variants`), each with
    the words it writes otherwise, for `reverse_lines`; none of one core refuses. `said` gives, by
    sentence, the language and text of its prompt, which decides what else it could be asking
    for (a demonstrative of another distance)."""
    asked = [x for x in items if x in body.at]
    prompts = [{"lang": said[x][0], "text": said[x][1]} if x in said else None for x in asked]
    of = [body.at[x] for x in asked]
    got = iter(cli.result("sentence-variants", **body.args, of=of, said=prompts) if of else [])
    out: list[list[tuple[str, dict[int, str | None]]]] = []
    for item in items:
        r: dict[str, Any] = next(got) if item in body.at else {"ok": False}
        own = _words(body.args["sentences"][body.at[item]]) if item in body.at else {}
        out.append(_variants(r["value"], own) if r["ok"] else [])
    return out


#: The verdicts that accept an answer.
_ACCEPTED = ("CORRECT", "CORRECT_ALT")


def plain_line(cli: CoreCli, orth: str, text: str) -> str:
    """A sentence of a course whose text carries its orthography's marks (hbo's points) as its
    reverse sets write it: its words as core folds them (`fold-units`: the marks the profile
    ignores left off, punctuation and a maqaf's join gone), a space apart."""
    return " ".join(str(u) for u in cli.result("fold-units", profile=orth, text=text))


def reverse_lines(
    cli: CoreCli,
    orth: str,
    asks: Sequence[tuple[str, Sequence[str], Mapping[int, str | None]]],
    *,
    plain: bool = False,
) -> list[list[str]]:
    """For each (reverse set, the sentence's words, the words put in): the set's lines that write
    the sentence's words in order, one word of the line a word of the sentence
    (`notation.segments`, each accepting its word: core `grade`), with each word put in written in
    its place (left out where None). So the alternatives the authored set gives the other words
    stay (ADR 0085: hbo's (אנכי|אנוכי) beside a verb made again, es [Yo] beside a changed
    ending), and a line keeps the set's spelling: a word put in is written as a reverse set
    writes it (`plain`: without the marks a pointed course's text carries, `plain_line`). Each
    ask's lines distinct, in the set's order; none where no line writes the words one by one."""
    cut: list[list[list[str]]] = []
    pairs: dict[tuple[str, str], int] = {}
    for reverse, surfaces, _put in asks:
        each = [segments(line) for line in reverse.split("\n")]
        fit = [ws for ws in each if ws is not None and len(ws) == len(surfaces)]
        cut.append(fit)
        for ws in fit:
            for w, surface in zip(ws, surfaces, strict=True):
                pairs.setdefault((w, surface), len(pairs))
    asked = list(pairs)
    # Each word of a line asked alone (an optional word as its inside); one that is no accept set
    # alone (core refuses it) takes nothing.
    graded = cli.result(
        "batch",
        requests=[
            {
                "op": "grade",
                "profile": orth,
                "accept": escape(u, True) if u.startswith("#") else u,
                "answer": surface,
            }
            for w, surface in asked
            for u in [unbracketed(w)]
        ],
    )
    takes = {
        pair: bool(g["ok"]) and g["result"].get("verdict") in _ACCEPTED
        for pair, g in zip(asked, graded, strict=True)
    }
    words = sorted({w for _, _, put in asks for w in put.values() if w is not None})
    folded = (
        dict(zip(words, (plain_line(cli, orth, w) for w in words), strict=True)) if plain else {}
    )
    out: list[list[str]] = []
    for (_reverse, surfaces, put), fit in zip(asks, cut, strict=True):
        lines: list[str] = []
        for ws in fit:
            if not all(takes[(w, surface)] for w, surface in zip(ws, surfaces, strict=True)):
                continue
            made = [
                ws[k - 1]
                if k not in put
                else (
                    None if put[k] is None else escape(folded.get(str(put[k]), str(put[k])), False)
                )
                for k in range(1, len(ws) + 1)
            ]
            line = " ".join(w for w in made if w)
            if line.startswith("#"):
                line = "\\" + line
            if line and line not in lines:
                lines.append(line)
        out.append(lines)
    return out


def _id(lexeme: str) -> str:
    """A lexeme's id with its `lexeme:` prefix, as a token may write it without."""
    return lexeme if lexeme.startswith("lexeme:") else f"lexeme:{lexeme}"


def candidates(
    item: str,
    n: int,
    base: str,
    pos: Collection[str],
    lexicon: BundleLexicon,
    known: Collection[str],
    hosts: Collection[Collection[str]] = (),
) -> list[str]:
    """The lexemes word `n` of sentence `item` tries in its base's place (a lexical swap): those of
    `pos` its sentence's place has taught (`known`), neither closed-class nor zero nor the base,
    and in each of `hosts` (the lexemes the course writes with a bound lexeme the word carries
    whose hosts the rules cannot yet tell apart: `lexicalSwaps.attested`), in an order fixed by the
    sentence, the word and the lexeme (a hash: the same in every build and orthography, and no
    lexeme favoured everywhere). Core decides which of them the word takes."""
    out = [
        str(x.id)
        for x in lexicon.lexemes
        if str(x.pos) in pos
        and str(x.id) != base
        and str(x.id) in known
        and not x.closed
        and not x.zero
        and all(_id(str(x.id)) in h for h in hosts)
    ]
    return sorted(out, key=lambda x: hashlib.sha256(f"{item}|{n}|{x}".encode()).hexdigest())


def compose(
    report: TokenReport,
    units: Sequence[BundleUnit],
    lexicon: BundleLexicon,
    orth: str,
    profiles: Mapping[str, OrthographyProfile],
    cli: CoreCli,
    forms: Sequence[FormHeads] | None = None,
    lexical: LexicalSwaps | None = None,
    written: Mapping[tuple[str, str], Sequence[str]] | None = None,
    pointed: Mapping[str, str] | None = None,
) -> list[Composed]:
    """Every sentence of the course in `orth` with each found dependent swapped for its grammar,
    and each word of a part of speech `lexical` lists given other lexemes (at most `lexical.each`
    a word), written by core (`sentence-swaps`). Story lines are left as they are. Where the course
    writes an orthography's marks in its text (`pointed`: the vocalization layer by orthography,
    hbo's points), a changed word is written with them, as the text is."""
    heads = list(find(report, orth, cli) if forms is None else forms)
    texts = _texts(units, orth, written)
    by_text = {text: sid for sid, text in texts.items()}
    taught = _taught(units)
    zeros = {str(x.id) for x in lexicon.lexemes if x.zero}
    here = {_id(str(x.id)) for x in lexicon.lexemes}
    latin = _latin((s for f in heads for s in f.sites), profiles)
    spelling = {
        sid
        for sid, scheme in schemes().items()
        if scheme.spell is not None and str(scheme.language) == report.lang.code
    }
    body = body_of(
        report,
        orth,
        texts,
        heads,
        layer=(pointed or {}).get(orth),
        schemes={*latin.values(), *spelling},
        latin=latin,
    )
    asks: list[tuple[FormHeads, str, dict[str, Any]]] = []
    for f, n, base, ask in _asks(report, lexicon, heads, body, taught, lexical):
        asks.append((f, base, {"sentence": body.at[f.item], "n": n, **ask}))
    if not asks:
        return []
    out: list[Composed] = []
    answers: list[dict[str, Any]] = cli.result(
        "sentence-swaps", **body.args, swaps=[a for _, _, a in asks]
    )
    for (f, base, ask), answer in zip(asks, answers, strict=True):
        _node, known = taught.get(f.item, ("", set()))
        swapped = cast(list[dict[str, Any]], answer["value"]["made"] if answer["ok"] else [])
        for made in swapped:
            lexeme = str(made["lexeme"])
            if _id(lexeme) not in here:
                continue
            text = str(made["text"])
            now = {int(w["n"]): str(w["text"]) for w in made["words"]}
            others = _variants(
                made["variants"], {**_words(body.args["sentences"][body.at[f.item]]), **now}
            )
            needed = {lexeme, *(str(a) for a in made["added"])}
            out.append(
                Composed(
                    f.item,
                    f.orth,
                    f.file,
                    f.line,
                    int(ask["n"]),
                    base,
                    lexeme,
                    text,
                    [
                        ComposedToken(
                            int(w["n"]),
                            w["text"],
                            w["lexemes"],
                            dict(w["readings"]),
                            w["form"],
                            w.get("uncapitalised"),
                        )
                        for w in made["words"]
                    ],
                    sorted(x for x in needed if x not in known and x not in zeros),
                    by_text.get(text),
                    [(str(d["text"]), list(d["spelled"])) for d in made["differs"]],
                    [text for text, _ in others],
                    [put for _, put in others],
                    kind=ask["kind"],
                    absurd=made.get("absurd") is True,
                    chosen=cast(dict[str, str], made.get("chosen") or {}),
                )
            )
    return out


def _asks(
    report: TokenReport,
    lexicon: BundleLexicon,
    heads: Sequence[FormHeads],
    body: Body,
    taught: Mapping[str, tuple[str, set[str]]],
    lexical: LexicalSwaps | None,
) -> Iterator[tuple[FormHeads, int, str, dict[str, Any]]]:
    """The swaps to ask for: each sentence, the word (its number and its base) and the kind."""
    pos_of = {str(x.id): str(x.pos) for x in lexicon.lexemes if x.pos is not None}
    swap_pos: set[str] = {str(p) for p in lexical.pos} if lexical is not None else set()
    each = (lexical.each or 1) if lexical is not None else 0
    # The lexemes the course writes with each bound lexeme whose hosts must be attested.
    attested: set[str] = (
        {_id(str(x)) for x in (lexical.attested or [])} if lexical is not None else set()
    )
    hosts_of: dict[str, set[str]] = {a: set() for a in attested}
    for check in report.checks:
        on = {_id(str(x["lexeme"])) for x in check.site.written}
        base_of = next((str(x["lexeme"]) for x in check.site.written if x.get("base")), None)
        for a in attested & on:
            if base_of is not None:
                hosts_of[a].add(_id(base_of))
    bare_pos = {
        str(getattr(p, "value", p))
        for p, role in (report.lang.declared.phrase or {}).items()
        if role.bare is not None
    }
    # Tried per word: enough that `each` survive what the merge refuses.
    tried = 4 * each
    for f in heads:
        if f.error is not None or f.item not in body.at:
            continue
        words = phrase_words(f)
        bases = {int(w["n"]): _base(w["lexemes"]) for w in words}
        for r in f.found:
            if r.n not in f.shared:
                base = bases[r.n] or str(words[r.n - 1]["lexemes"][0]["lexeme"])
                yield f, r.n, base, {"kind": "grammatical"}
        if not swap_pos:
            continue
        _node, known = taught.get(f.item, ("", set()))
        for w in words:
            n = int(w["n"])
            base = bases[n]
            pos = None if base is None else pos_of.get(base)
            if base is None or pos is None or pos not in swap_pos:
                continue
            carried = [
                hosts_of[_id(str(x["lexeme"]))]
                for x in w["lexemes"]
                if _id(str(x["lexeme"])) in hosts_of
            ]
            # A word of a part of speech that states which of its words stand bare may take one of
            # another (es Abuela, Marisol), and only core knows whether it is bare: every candidate
            # is offered, and core tries the first `tried` that may stand there.
            tries = candidates(
                f.item, n, base, swap_pos if pos in bare_pos else {pos}, lexicon, known, carried
            )
            if pos not in bare_pos:
                tries = tries[:tried]
            if tries:
                yield (
                    f,
                    n,
                    base,
                    {"kind": "lexical", "lexemes": tries, "tries": tried, "most": each},
                )


def _base(lexemes: Sequence[Mapping[str, Any]]) -> str | None:
    """A word's base: the lexeme marked so, or its only one."""
    base = next((str(x["lexeme"]) for x in lexemes if x.get("base")), None)
    return str(lexemes[0]["lexeme"]) if base is None and len(lexemes) == 1 else base


def format_report(composed: Sequence[Composed]) -> list[str]:
    """Counts, then each composed sentence as file:line, the item, the swap and its text; those a
    learner at the sentence's place could not yet be asked marked with what they lack."""
    new = [c for c in composed if c.authored is None]
    ready = [c for c in new if not c.untaught]
    items = {c.item for c in composed}
    texts = {c.text for c in ready}
    differs = sum(1 for c in composed if c.differs)
    lines = [
        f"{len(composed)} sentences composed from {len(items)}: {len(new)} not the course's own, "
        f"{len(ready)} of them taught at their place ({len(texts)} distinct); "
        f"{differs} with a word the course writes otherwise; "
        f"{sum(len(c.variants) for c in composed)} variants by the subject rules"
    ]
    for c in composed:
        short = c.lexeme.removeprefix("lexeme:")
        was = c.replaced.removeprefix("lexeme:")
        lack = (
            ""
            if not c.untaught
            else f"  (untaught: {', '.join(u.removeprefix('lexeme:') for u in c.untaught)})"
        )
        for here, there in c.differs:
            lack += f"  (the course writes {here}, core {' or '.join(there)})"
        if c.authored is not None:
            lack += f"  (the course's {c.authored})"
        readings = " ".join(r for t in c.changed for r in t.readings.values())
        lines.append(f"{c.file}:{c.line}: {c.item} {was} → {short}: {c.text} {readings}{lack}")
        lines.extend(f"    also {v}" for v in c.variants)
    return lines


def refusals(report: TokenReport, forms: Sequence[FormHeads], cli: CoreCli) -> list[str]:
    """How many of the course's sentences core refuses to realise as they are written, and why:
    nothing is swapped in one (#560). By reason (core's error, the relation or feature it names,
    and the word's part of speech), the most frequent first, each with where one stands."""
    pos = {str(x.id): str(x.pos) for x in report.lang.lexicon.lexemes if x.pos is not None}
    whole = [f for f in forms if f.error is None]
    made = cli.batch(
        [
            {
                "op": "realise-phrase",
                **language_args(report.lang),
                "words": phrase_words(f),
                "spellings": False,
            }
            for f in whole
        ]
    )
    found: dict[str, list[FormHeads]] = {}
    for f in forms:
        if f.error is not None:
            found.setdefault(f"heads: {f.error}", []).append(f)
    for f, result in zip(whole, made, strict=True):
        if result["ok"]:
            continue
        error = result["error"]
        inner = error.get("error", error)
        lexeme = inner.get("lexeme")
        names = [
            str(inner["kind"]),
            str(inner.get("rel") or inner.get("feature") or " ".join(inner.get("missing") or [])),
            pos.get(_id(str(lexeme)), "") if lexeme is not None else "",
        ]
        found.setdefault(" ".join(x for x in names if x), []).append(f)
    refused = sum(len(v) for v in found.values())
    lines = [f"{refused} of {len(forms)} sentences and story lines passed over: core refuses them"]
    for why, where in sorted(found.items(), key=lambda x: (-len(x[1]), x[0])):
        one = where[0]
        said = " ".join(one.surfaces)
        lines.append(f"  {len(where)} {why}: {one.file}:{one.line}: {one.item} {said}")
    return lines


def add_to_reverse(text: str, line: int, lines: Sequence[str]) -> str:
    """A unit file's `text` with `lines` added to the reverse set whose key stands on `line`
    (1-based), each without the sentence's final punctuation where the set's first line has none,
    the set written again with nabu.yamlio. The rest of the file is left as it is."""
    rows = text.splitlines(keepends=True)
    i = line - 1
    head = rows[i]
    indent = len(head) - len(head.lstrip())
    if not head.lstrip().startswith("reverse:"):
        raise ValueError(f"line {line} is no reverse set: {head.strip()!r}")
    j = i + 1
    while j < len(rows) and (not rows[j].strip() or len(rows[j]) - len(rows[j].lstrip()) > indent):
        j += 1
    while j - 1 > i and not rows[j - 1].strip():
        j -= 1
    old = str(yamlio.load("".join(r[indent:] for r in rows[i:j]))["reverse"])
    first = old.split("\n", 1)[0]
    added: list[str] = []
    for got in lines:
        while got and unicodedata.category(got[-1]).startswith("P") and not first.endswith(got[-1]):
            got = got[:-1].rstrip()
        if got and got not in added and got not in old.split("\n"):
            added.append(got)
    if not added:
        return text
    dumped = yamlio.dump({"reverse": "\n".join([old, *added])}).rstrip("\n").split("\n")
    rows[i:j] = [" " * indent + dumped[0] + "\n"] + [
        (" " * indent + r if r.strip() else r) + "\n" for r in dumped[1:]
    ]
    return "".join(rows)
