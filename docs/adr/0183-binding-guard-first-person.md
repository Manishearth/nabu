# 0183. Whom a swapped subject may be

- Status: Accepted (the owner, 2026-12-30, [#552](https://github.com/iwsfutcmd/nabu/issues/552#issuecomment-8234331402): "Accept: … 0183: Whom a swapped subject may be").
  Rewritten 2026-12-27 with the owner's rulings of that day on the reference page
  ([docs/review-2026-12-27-reference.md](../review-2026-12-27-reference.md), [#601](https://github.com/iwsfutcmd/nabu/issues/601)), asked
  for before accepting it (2026-12-22, #552)
- Date: 2026-12-20, rewritten 2026-12-27
- Amends: [0171](0171-composed-sentences.md) (the fix of issue #104, and its amendment of 2026-12-17, issue #118)
- Issues: #307, #601, iwsfutcmd/katantra#25, iwsfutcmd/katantra#26
- The owner, 2026-12-27, in the session that wrote the page: "we shouldn't be suggesting doubtful sentences. So both 1 [*we … me*] and
  2 [*you … you*] should be refused. 2 only works if the referent of 'you' switches mid-sentence." This takes back the
  ruling of 2026-12-20 on #307 that a second person is never refused. The possessives were left to Claude's judgment.

## Context

A subject swap can make the subject the same person as something else in the sentence. ADR 0171 refused this by person
and number; #307 narrowed it to the first person. The deep dive read Büring (2005), Janic, Puddu & Haspelmath (2023) and
each language's grammars. The same person twice wants a reflexive in most of the sixteen languages; overlap (*we … me*) is
doubtful rather than ungrammatical, since speakers and languages differ (Büring 2005, pp. 191–200); a third person can
always be someone else.

## Decision

Katantra's `swapsAt` does not put in a subject that would be

1. **a first or second person beside a personal pronoun of that person** in its clause that is no subject: an object or an
   adposition's complement, a word of its own or joined to its host (apc نِحْنا مْنْشيلْنا). By person alone, in either number. The
   page had proposed to keep *you* (several) … *you* (one); it is overlap as *we … me* is, so it goes by the same principle;
2. **the owner of a thing in its clause**, for a first or second person of the same number, where the lexicon has a
   possessive for the subject's own (Poss=Yes, Reflex=Yes: sk *svoj*, mr आपला). Nothing else states it;
3. **the subject another clause has already** (*we are men, we are women*);
4. **a reflexive** (fa خود).

A third person is refused only by 3. What the sentence's author wrote so already stays (a swap from *I* to *we* beside
*me*). The clause is the language's `clause` where it states `binding`, else the whole sentence.

**A language whose reflexive looks like the plain pronoun** (bar *mi*, *di*; the owner's analysis) has two lexemes written alike.
The rules are the same for it: the plain *di* is refused beside *du*, and *Du siachsch di* is written with the reflexive once the course
teaches it.

## Consequences

Measured on every course's bundle before and after (the same commit of Katantra but for this change), 99 composed sentences go
and none comes: chg 23, es 17, uz 16, fa 14, bar 12, mr 8, grc 6, apc, hbo and sk 1 each; jv, lzh, mnc, tok and yue none.

- Most are *you … you* and one subject said twice (*Yo sé que yo vivo aquí*).
- fa loses the eight whose subject was خود, apc نِحْنا مْنْشيلْنا.
- A few good ones go too, by 3: a second clause of the same subject, said again on purpose, can be right (uz *У келди, аммо у йўқ эди*).
  Losing them costs a little practice; shipping the others teaches what nobody says.
- Another verb's pronoun is no object of this one: apc نور كَتْبِتْلي إِنُّه أَنا فِرْحانِة stays.
- Slovak's own lines that say *môj* or *náš* of the subject's own thing (16) are the course's, mended apart.
