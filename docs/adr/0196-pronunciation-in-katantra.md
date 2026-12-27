# 0196. How a reading is said is Katantra's

- Status: Accepted (the owner, 2026-12-27, by merging [#677](https://github.com/iwsfutcmd/nabu/pull/677), told that this accepts it)
- Date: 2026-12-27
- Amended by [0197](0197-composing-in-katantra.md) (Accepted): the composer is no longer Nabu's
- Amends: [0192](0192-languages-in-katantra.md) and [0193](0193-profiles-in-two-halves.md) (what a scheme holds);
  [0109](0109-names-and-schemes-are-data.md) (a scheme's plug-ins); [0082](0082-biblical-hebrew.md),
  [0086](0086-toki-pona-and-sitelen-pona.md), [0087](0087-attic-greek.md) and [0088](0088-script-tracks.md) (where their
  conversions are)

## Context

The owner, 2026-12-26: all that is known about a language lives in Katantra, and apps use it; 2026-12-27: "Pronunciation
definitely belongs in Katantra". What was left here was Python: how Khan's Tiberian Hebrew, classical Attic, Cantonese and Toki
Pona sound, how a pointed Hebrew word reads, how Greek is romanized, each script's full stop, the logographs of sitelen pona.
No other project could use it, and Nabu's rule is that core works out language and Python asks.

## Decision

1. **A scheme says how its readings are said**: `rewrites` in `packages/katantra/schemes/<id>.yaml`, rules in the language a
   `spell` is written in, run by the engine (Katantra's spec/rules.md). `ipa`, `latin`, `spelling` and `citation` rewrite a
   reading; `reading` drafts one from a written word. A text the scheme does not take is refused, saying where: a vowel whose
   length is unmarked, a letter it does not have. Katantra's `vectors/rewrite.json` pins them.
2. **A voice's signs stay here, as data**: `pipeline/src/nabu/audio/phonemes.yaml` makes eSpeak NG's mnemonics, a Piper voice's
   symbols and the aligner's phones out of the IPA, by the same kind of rules. The Arabic consonants of hbo's voice (ADR 0089)
   are there: they are the owner's choice for a voice, not Khan's Hebrew.
3. **Python asks** (`nabu.rewriting`, core-cli's `rewrite`). `nabu.schemes.plugins` offers what the scheme and phonemes.yaml
   state. Two things stay code there: whether a spelling settles a Cantonese reading, and PyCantonese's reading of a transcript.
4. **No device gets the rules**: `pnpm codegen` leaves `rewrites` out of `@nabu/schema/schemes`.
5. **Read from Katantra too**: full stops (`characters/full-stops.json`), sitelen pona's logographs and cartouche (its
   orthography), and the characters written for another Cantonese word (yue-Hant-HK's `variants`). No profile here takes that
   variant up, so grading is as it was.
6. **eSpeak NG's mnemonics for Attic and Tiberian are dropped.** Both courses speak through Piper. A recording of either is
   aligned by the phones of its Piper input. `nabu attic` prints that input in their place, and `nabu tiberian` no longer says
   where a stress came from.

## Consequences

- What the voices are given is the same for every reading tried, but for one spelling no word has (û- with an acute): 73,920
  Tiberian, 5,296 Attic, 7,090 Jyutping, 126 Toki Pona. Of 231,078 pointed words three read otherwise, all גַּנֵּי, whose stress
  the old rules put wrong (*gannê*).
- A sound rule is mended in Katantra, with its source and a vector. A voice's sign is mended here.
- Readings written in Pinyin, Baxter's notation, Möllendorff's and the other schemes still do not say how they sound
  (iwsfutcmd/katantra#21). Changing words beside each other (#19 there) and the composer (#20) are still Nabu's.
