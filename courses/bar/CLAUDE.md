# South Tyrolean (courses/bar)

Notes for this language only; the root CLAUDE.md applies too. Its lexicon is packages/katantra/languages/bar, its rules in notes/ there (docs/rules/bar-closed.md: the closed-first track).

## The course (see docs/adr/0156)
- courses/bar is the South Tyrolean dialect (bar-Latn-IT), never Standard German, for English speakers, A1 to early A2
  in ten units; the brief is courses/bar/README.md. Spelling and the words Standard German lacks from Moser's
  *Wörterbuch der Südtiroler Mundarten* (2015; notes in `nabu/notes/bar/`); Weiß (1998) is Central Bavarian: only
  rules he states for Bavarian as a whole. Every form Moser does not attest is Claude's (REVIEW).
- No norm: one spelling per word, Moser's without his stress marks; long a and the dark short a both o (Tog, Wosser:
  the voice reads å as o, ADR 0156); å typed is read as o (normalize). The everyday variants are free correspondences
  in packages/katantra/languages/bar/orthographies/bar-Latn.moser.yaml (-n/-en, ia/ie, ß/ss, -sch/-scht), never accept-set alternatives; oa/ua is left out (it would
  take Boa for Bua). A new free variant needs vectors and a check that no two course words newly compare alike.
- Central forms canonical (koan, isch, kemmen, gian, nit); other valleys' are notes. Standard German answers are wrong.
- Nouns store gender (no defaults); a token's case and number (lexemes since bar merges), a noun's case its phrase's. Predicative adjectives
  carry no features. Fused forms are one token writing two lexemes: geat's, gip's (verb + 's), afn, mitn (preposition +
  the article written as n). The past is the perfect; wor is sein's past; tat + infinitive is `rule:tian-would`.
- Voices: OmniVoice cloning two VinKo Corpus speakers (CC BY-NC-SA 4.0: U0430 Bozen, U1810 Meran), `language: de`;
  clips CC-BY-NC-SA-4.0, good (the owner's rating, 2026-11-24, over ADR 0091's iffy for a borrowed model). Generate
  with `--no-check` (Whisper writes Standard German and fails every dialect clip).
- The units and lexicon were first written by a generator (library: `nabu/notes/bar/generator`); edit the YAML now.

## Merging
- bar merges (packages/katantra/languages/bar/notes/rules.md): its endings are affixes' allomorphs; it has no realisation rules. A verb's tense or mood
  is a zero (`pres`; `past` and `sub` only after their classes' verbs) and the person an ending (`1sg` … `3pl`; 3sg ∅
  in the modals; `3sg.past` ∅ after a past); the command is `imp.sg`/`imp.pl`; `ptcp` is a circumfix (g- … -t, an allomorph's
  `prefix`). A noun takes `sg`/`pl` (by class), then a case zero (`nom`, `acc`, `dat`: the noun marks none); an
  adjective or article one ending for gender, number and case (ADR 0167, katantra#9: `ms.nom`, `ms.obl`, `fs.dir`, `fs.dat`,
  `ns.dir`, `ns.dat`; `.dir` is nominative and accusative, `.obl` accusative and dative), or `pl`, then the case; a pronoun
  the case. After der, di, 's an adjective takes the weak endings (`ms.nom.def`, `ms.obl.def`, `fn.dir.def`, `fn.dat.def`,
  `pl.def`): Weiß (1998, p. 73, ex. 102) has all but the neuter dative, which no sentence writes (#763).
  The possessives mei, dei, sei take their n back before an ending's vowel (`rule:bar-poss-n`: meine, meiner; #252),
  and the feminine dative after koan and the possessives is -er (koaner, meiner; REVIEW, Moser lists none).
  The participle's g- is not written before b, d, g, k, p, t, z (`rule:bar-ge|plosive`; REVIEW, #222). Moser (2015,
  entry ge-) says the g- fuses with such a sound only in some dialects, varying by region; the course writes those
  dialects (kemmen, brocht, kaft, so betn's participle is betet). His gebeitet [beitn, to lend] is from a dialect that
  keeps it, not an exception, and he names no valley for it. Weiß (1998) is a syntax and says nothing on it; the
  Tiroler Sprachatlas, which maps it, is not in the library.
  Leit's singular and olle's (class `plural-det`) are `none`. The clitic 's in a fused token (geat's) is `es.it` + `nom`,
  the article's n (afn, mitn) `der` + `ms.obl`; PRON requires a case (wos, nix `acc`). A new bar token lists its lexemes, never `feats` on its base.

## The closed-first track (#41, docs/rules/bar-closed.md)
- `tracks: [closed-first]`: cf01-cf08 (the closed phase) and cv01-cv09 (`phase: vocabulary`), every sentence new.
  language.yaml `closed` names the closed classes (103 lexemes; bissl is `except`, taught as a bissl).
- Written by the generator in the library (`nabu/notes/bar/closed-first`: gen.py, one spec a unit); the specs are the
  source: edit a spec, rerun gen.py over every spec in order (it tracks what each unit introduces; it keeps each
  unit's gate sentences, and a spec's `added:` holds the lesson sentences #188 wrote with their own ids), then
  `nabu variants ../courses/bar --write` (the dropped du and es) and build. A rerun gives the units back but their
  `reverse` sets, which variants restores (#253).
- Reflexives (#698): `mi`, `di`, `ins`, `enk`, `si` are lexemes of their own beside the plain pronouns (*du siachsch di*
  is never `du` twice), stated `expl:pv` of their verb on the token's base; a swap of the subject changes them. Taught in
  bar.cf04.own (sechn), bar.u05.huckn (Huck di her!) and bar.u05.own. These lines, and the reflexives of s.cv04.14 and
  s.cv08.15, are in the YAML only: put them in the library's specs before rerunning gen.py.
- So are the endings of 2026-12-30 (ADR 0167) in every token, here and in the gates, and s.cf05.37 and s.cf05.38, which teach
  the neuter dative in the closed phase: the specs still write `ms` + `nom`.
- So are the weak endings' lines (`llm:claude@bar-weak-763`, both tracks), and the gates of the same author, 14 of which wrote
  a strong ending after der, di, 's (*'s kloans Haus*) or named one: the library's gate specs still do. The lessons write
  the endings on groaß and guat (main: groaß, olt, nui, schian), which leaves liab, jung, kloan, fein, hoaß to the gates.
  Never write singular *Apfl* in a lesson: main's gates of `sg` ask it.

## Gates (#45, ADR 0173)
- Main's gate pool (`gate: true` in u01-u10) is written from specs in the library (`nabu/notes/bar/gates`:
  gen.py → bar.txt, atoms.py → atoms.txt over dump.py's needs, extra.txt by hand, trim.py keeping three a target);
  the specs are the source. Build through the library's build.py, which writes new words whole and base first
  (#190). Every line is REVIEW.
- Every target is gated on both tracks. Twelve had no host the lessons leave to a gate until #188 gave them one
  (packages/katantra/languages/bar/notes/rules.md, "Gate hosts"): plural classes on Buach, Gortn, Stube; new verbs betn, segnen, schwimmen (and
  wischn, lossn on closed-first); Meis and nimp left to closed-first's gates as on main; main's lessons write Briader
  and Stubn (two of three words), its ua gates ask Biacher. Their gates are the library's
  `gates/hosts.txt`. A lesson writing a host's gated form (Biacher, er betet, du wisch …) takes its gates' host away.
- sterbm and huastn (#30, `llm:claude@bar-second-words-30`, gates `llm:claude@bar-gates-30`) are taught in the
  infinitive alone: the gates ask *stirp*, *gstorbm* and *huaschtet*, the second words of gip, gholfn and koschtet. No
  lesson line may write those forms. Their clips are #654.
