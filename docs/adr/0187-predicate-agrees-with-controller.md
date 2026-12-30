# 0187. A predicate agrees with its head's subject (`controller`)

- Status: Accepted (the owner, 2026-12-30, [#552](https://github.com/iwsfutcmd/nabu/issues/552#issuecomment-8234331402): "Accept: … 0187: Polite and plural “you” as two words").
  Rewritten 2026-12-28 as the owner asked (2026-12-22, #552: "I think we should actually separate these
  (and other things like it) into two lexemes. They're (sychronically) semantically distinct enough, and they also
  demonstrate a difference in grammar, which implies they should actually be considered basically homophones"): *vy* to
  several people and *vy* to one person politely are two lexemes, where the first version had one that chose `Polite`
  (iwsfutcmd/katantra#10). The `controller` key is as it was, and ADR 0188 (accepted) reads it too
- Date: 2026-12-21
- Amends: [0158](0158-morphology-is-merging-lexemes.md) as carried to phrases (a word's `agrees`, `has`, `lacks` and `needs` are read
  off its host's phrase, the word it merges onto)
- Issue: #319 (sk *vy ste brat*: a polite vy, one person, takes a singular predicate)

## Context

Merging across words reads every condition of a dependent off its head's phrase. sk states a noun said of the subject
after byť as an `xcomp` of the copula agreeing in number (#86, #453: *ja som brat*, *my sme bratia*), so the noun's
number is read off byť, which marks its subject's person and number. That is the subject's number wherever the verb's
ending says it, and wrong where it does not: a vy addressing one person politely takes a plural verb but a singular
predicate (*Vy ste brat?*, *Vy ste študentka?*; Naughton 2012 pp. 7, 133, 150, dialogues addressing one person as vy;
the -l form stays plural, *ste boli*, "you (formal sg.)", pp. 90–91; Mistrík 1988 p. 114: Vy in respect, in the plural
as in the singular). The verb cannot tell the two vy apart: no ending of byť says Polite. Composed lines (ADR 0171) made
*Vy ste bratia* from *Ty si brat* and could never make the polite *Vy ste brat*.

Two ways out were set out on #319 (2026-12-20): (a) a phrase key letting a value pass from the subject to its head with
no lexeme realising it there (byť would carry the subject's Polite for the predicate to read); (b) the predicate's
agreement read off the subject itself. (a) puts on the verb a value no Slovak form of it has, and the predicate would
still read it second-hand. (b) states what grammars say: a predicate nominal agrees with what it is said of. UD says the
same of `xcomp`: its subject is controlled, for a copular or raising head its head's `nsubj`.

## Decision

A phrase role's `on` (or one of its `or` alternatives) may name a **`controller`**: a UD relation. Where the word's
head has another dependent by that relation, the word's `has`, `lacks` and `needs` and its `agrees` are read off that
dependent's phrase instead of the head's; its `pos`, `at`, `semantic` and the rest still read the head. Where the head
has none (the subject left out by `drop`, *Som brat*), they are read off the head as before, which marks the left-out
subject's values: an unstated subject is the verb's ending, nothing more.

sk (REVIEW, Claude's call for sk by the owner's instruction of 2026-12-08):

- *vy* is two lexemes, said and written alike: `vy` (to several people) and `vy.formal` (to one person politely,
  `Polite: Form`), as bar has `sie.pl` and `sie.formal`. A token names one; none chooses the value.
- The predicate noun's `xcomp` alternatives read the subject (`controller: nsubj`): agreeing in number where the subject
  lacks Polite (*vy ste bratia*, *my sme bratia*), singular where it is Polite=Form (*vy ste brat*, never *vy ste bratia*:
  one person), a group noun keeping its own (`semantic: group`).
- Composed sentences (ADR 0171): a swap may put in a lexeme that differs from the one it replaces in what a role with a
  `controller` reads (`has`, `lacks`), as it may in what one agrees in, so *Ty si brat* gives *Vy ste brat* and *Vy ste
  bratia*. Where the two write the same line (*Vy píšete*), the composer makes it once.
- What a learner sees: two entries in the word list, *you (several people)* and *you (one person, politely)*; a line with
  either tells which by its `persons` tag. An answer in Slovak is the same word, so no accept set changes. The plural keeps
  the id `lexeme:vy`, so nothing learned is lost.

## Consequences

- One key, read by core alone (`realisePhrase`, `phraseVariants`, `swapsAt`, `findHeads` through them); vectors in
  packages/katantra/vectors/realise-sk-phrases.json pin it in both harnesses.
- A subject left out by `drop` still takes part in the merge (it is only not written), so *Ste brat?* is a variant of
  *Vy ste brat?* as *Ste bratia?* is of *Vy ste bratia?*. A predicate whose head has no subject at all reads the head
  (*ste bratia*, and *ste brat* refused): byť's values do not say Polite.
- A controller that leaves a value open (sk on, its number its token's to choose) is stood in for by the head, which
  marks it: *on je brat* swapped from *ja som brat*.
- The polite agreement of adjectives and passive participles (*vy ste boli unavený*) is the same mechanism, once sk
  states an adjective predicate (none today).
- Other languages with polite plural pronouns and singular predicates (cs, ru, fr *vous êtes content*) state it the
  same way.
