# 0197. A composed sentence is written by Katantra

- Status: Accepted (the owner, 2026-12-27, by merging [#689](https://github.com/iwsfutcmd/nabu/pull/689), told that this accepts it)
- Date: 2026-12-27
- Amends: [0171](0171-composed-sentences.md) (what the pipeline does and what core does);
  [0196](0196-pronunciation-in-katantra.md) (its last consequence)

## Context

The composer (ADR 0171) was Python that asked core for the words of a new sentence and then wrote the sentence itself: which spelling
a changed word takes, its capital, the preposition before it, what stands beside it. That is knowledge of writing, not of
teaching; no other project could use it, and it was a second place where a sentence was put together (iwsfutcmd/katantra#20). The owner,
2026-12-27, asked whether Katantra should take a sentence and a swap and return the whole new sentence or the reason there is
none, and Nabu choose the swaps, know what has been taught and decide how many ship: "yep, start on the composer".

## Decision

1. **The engine writes the whole sentence** (`sentence-swaps`, Katantra's spec/sentences.md): the merge, then each changed word
   as the body of sentences writes it, else as it is spelled, in the case of the word it replaces and as its neighbours call
   for; its readings; and its variants. Where it cannot, it says why: `context`, `spelling`, `case`, `beside`, `before`, `never`.
2. **The ways to say an authored sentence** (`grading.variant-missing`) come from the same code (`sentence-variants`).
3. **`nabu.compose` asks**: which words of which sentences (the relations found, never one two verbs share), which lexemes a word tries (what is
   taught, in a fixed order, a host the course attests), how many. It says what a sentence needs that is untaught, and writes
   accept sets. Shipping stays in `nabu.compiler.composed`.
4. **A new word always has its reading** in a scheme that spells. It had one only where a neighbour had changed its spelling, and a sentence without was dropped.

## Consequences

- Fourteen of the fifteen courses' bundles are the same to the byte. grc composes 41 more sentences (419, were 378), by point 4.
- compose.py is about half as long. How a composed sentence is written is mended in Katantra, with a vector
  (`vectors/sentence.json`).
- Still worked out in Python: which words two verbs share (`nabu.heads`), and speech levels.
