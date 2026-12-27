# Next steps

- Date: 2026-12-27
- Status: the plan in force: "Where things stand", "Open streams" and "What needs people". "What is done" and the last
  table are history. The list of work is the GitHub issues: [Nabu's](https://github.com/iwsfutcmd/nabu/issues), and
  [Katantra's](https://github.com/iwsfutcmd/katantra/issues) for a language or the grammar engine.
- Replaces the plan of 2026-11-04 (Phases 11–16). Those phases are kept at the end, with what became of each,
  because ADRs 0067–0074 cite them.

## Where things stand

- **Courses.** Fifteen courses: fa, yue, uz, apc, lzh, es, hbo, tok, grc, chg, sk, bar, mnc, mr and jv, ten to thirty
  units each. Every one but tok also has a closed-first track. Modern Standard Arabic (`arb`) has a lexicon and rules
  but no course.
- **Review.** No sentence, story or scenario has been reviewed by a person: every one is an LLM draft
  (`status: draft`). Few of the clips have been heard by a person.
- **The model.** Every course language merges lexemes (ADR 0158), every token is accounted for by the rules or by a
  stored form, and every course has gate sentences (ADR 0173) and sentences the rules compose (ADR 0171).
  `nabu parity` reports each course's level.
- **Katantra.** The grammar engine and all that is known of a language, its pronunciation included, are in a
  repository of their own, the submodule `packages/katantra` (ADRs 0191–0196). Changing words beside each other and the
  sentence composer are still here ([katantra#19](https://github.com/iwsfutcmd/katantra/issues/19),
  [katantra#20](https://github.com/iwsfutcmd/katantra/issues/20)).
- **Interface.** Only English ships. Five LLM-drafted catalogs (ar, fa, uz, uz-Cyrl, zh-Hant-HK) each have 560
  messages, fewer than half of what English has, and wait for review.
- **Running it.** The demo on GitHub Pages is local-only. `deploy/compose.yaml` runs a full instance, and CI checks
  it end to end; no instance is deployed anywhere. The Android app is mothballed (2026-12-01).
- **Decisions.** The [ADR index](adr/README.md) gives each one's status; what awaits the owner is in
  [#552](https://github.com/iwsfutcmd/nabu/issues/552).

## What is done (history, to 2026-12-15)

### Phases 0–10 and the model (to 2026-12-14)

- Phases 0–10 of the gameplan, and most of Phases 11–13 (the table at the end).
- The lexical model (ADRs 0145–0153), merging lexemes in every course language (ADRs 0158–0159), lexical forms
  and rules for every language with the token check, clitic slots (0166), lexemes made of lexemes (0170).
- Tracks (0162), with closed-first tracks in twelve courses.
- The gate (0173): chg's and jv's gate pools, the core projections, the gate cards and their feedback.
- Composed sentences (0171) in chg and jv, with the `transform` and `compose-gloss` cards.
- Javanese (0174) with its four speech levels (0175) and the `level-change` card; where a word is said, in the
  gloss dialog (0177's first part, bundle format 20).

### The wave of 2026-12-15: issues #4–#28, all closed

Bugs (workplan group 1):

- [#4](https://github.com/iwsfutcmd/nabu/issues/4) A word the accept set makes optional and the learner left out
  gets no produce credit and no debit (`Grade.omitted`).
- [#5](https://github.com/iwsfutcmd/nabu/issues/5) A form the regular rule builds where the word has its own
  (es *decido* for *dicho*) is labelled `regularised`.
- [#6](https://github.com/iwsfutcmd/nabu/issues/6) A whole-parts answer credits each part by the tile picked.
- [#7](https://github.com/iwsfutcmd/nabu/issues/7) One picture, one meaning in a course: the `image.meanings`
  error, and four pictures redrawn or dropped.
- [#8](https://github.com/iwsfutcmd/nabu/issues/8) A sign-off hashes the sentence's tags too.
- [#9](https://github.com/iwsfutcmd/nabu/issues/9) yue 嘅 is one linker, glossed LK.
- [#10](https://github.com/iwsfutcmd/nabu/issues/10) One failed Web Push no longer stops the reminders after it.
- [#11](https://github.com/iwsfutcmd/nabu/issues/11) The account export includes `push_log`, and a test holds export
  and delete to every learner table.
- [#12](https://github.com/iwsfutcmd/nabu/issues/12) deploy/compose.yaml passes the API every setting it reads.
- [#13](https://github.com/iwsfutcmd/nabu/issues/13) core-cli's answers and sync's requests have deadlines.
- [#14](https://github.com/iwsfutcmd/nabu/issues/14) The schema and core accept the same `foldWidth` values.

Tech debt (workplan group 3):

- [#15](https://github.com/iwsfutcmd/nabu/issues/15) One meaning per picture across courses
  (`image.meanings-across`, a warning).
- [#16](https://github.com/iwsfutcmd/nabu/issues/16) Authentic passages carry their `source` and their own licence
  (LicenseRef-PublicDomain for public-domain texts; bundle format 21).
- [#17](https://github.com/iwsfutcmd/nabu/issues/17) Tokens no longer choose values a lexeme should bring
  (`token.chosen-value` covers every lexeme of a token).
- [#18](https://github.com/iwsfutcmd/nabu/issues/18) sk's, bar's and es's phrases are tuples of their words' lexemes.
- [#19](https://github.com/iwsfutcmd/nabu/issues/19) bar's and sk's polite "you" is the addressee's `address`.
- [#20](https://github.com/iwsfutcmd/nabu/issues/20) hbo's maqaf stress loss, pretonic lengthening and pausal
  wayyomer are rules.
- [#21](https://github.com/iwsfutcmd/nabu/issues/21) uz's Cyrillic is checked against uz-Cyrl's own `spell`;
  `enrich.transliteration-mismatch` is an error.
- [#22](https://github.com/iwsfutcmd/nabu/issues/22) Tests that passed when they shouldn't now fail.
- [#23](https://github.com/iwsfutcmd/nabu/issues/23) The licence check covers the speech image's Python packages
  and the shipped fonts; Piper moved to a `tts` group of its own.
- [#24](https://github.com/iwsfutcmd/nabu/issues/24) The API bounds request bodies, Caddy sends a CSP, expired
  sessions are swept.
- [#25](https://github.com/iwsfutcmd/nabu/issues/25) Fonts are built from a pinned manifest, never committed
  (ADR 0151).
- [#26](https://github.com/iwsfutcmd/nabu/issues/26) ADR status lines and index rows say what is built.
- [#27](https://github.com/iwsfutcmd/nabu/issues/27) CLAUDE.md no longer contradicts the code.
- [#28](https://github.com/iwsfutcmd/nabu/issues/28) "KC" wording, tileGroups advice and dead exports removed.
- [#29](https://github.com/iwsfutcmd/nabu/issues/29) This document and the two architecture explainers.

## Open streams

### Filed

- **Parity with chg** (the owner's first goal): every stage of every course is closed. What is left hangs on the epic
  [#30](https://github.com/iwsfutcmd/nabu/issues/30): the lines es's composer still passes over ([#586](https://github.com/iwsfutcmd/nabu/issues/586)).
- ADR 0172's rule lints, a memory per atom and its cards ([#600](https://github.com/iwsfutcmd/nabu/issues/600)); anaphora, reflexives and deixis in composed
  sentences ([#601](https://github.com/iwsfutcmd/nabu/issues/601)); the glossary's other attributes ([#597](https://github.com/iwsfutcmd/nabu/issues/597)).
- mr's -ला on a person as object and its compound tenses ([#603](https://github.com/iwsfutcmd/nabu/issues/603)); yue's closed-first track, too hard ([#641](https://github.com/iwsfutcmd/nabu/issues/641)).

### Not filed

From the [workplan of 2026-12-14](workplan-2026-12-14.md), each with its number there:

- 2.1 Stories that ask a typed or arranged line in jv, mnc and mr.
- 2.2 A visual-matrix cell for every course orthography.
- 2.4 The messages each draft catalog lacks, drafted and stamped.
- 2.9 A grc mark builder, then strict accents.
- 2.10 `consistentReadings` for yue, sk and bar; mr-Deva's `speech` statement; a jv keyboard layout.
- 2.12 Alphabet tracks for fa, hbo, apc-Arab and uz-Cyrl.
- 2.13 Roleplay scenarios for jv and mnc.
- 4.10 `nabu unimorph`, the opt-in cross-check (ADR 0164 §6).
- Not looked at again since 2026-12-15, so check before starting: 2.3, 2.8, 2.11, 2.15, 4.2, 4.4 to 4.9 and 4.11 to 4.13.

## What needs people

These cannot be done in code.

| What | Who | Why it matters |
|---|---|---|
| The owner's questions in issues: [needs owner](https://github.com/iwsfutcmd/nabu/issues?q=is%3Aopen+label%3A%22needs+owner%22) | the owner | Each blocks its issue |
| The other workplan calls: where lexicon notes are shown (4.7), ADR 0150's two choices (4.11) | the owner | Each blocks one item |
| The ADRs still Proposed (0183, 0187, 0196) and the older amendments listed in [#552](https://github.com/iwsfutcmd/nabu/issues/552) | the owner | All are built and running |
| The owner-gated items in the workplan: subject drop by rule beyond chg, jv's composed sentences (the krama inggil words), jv's [ɔ], Tradisional aksara, a redesign of the gloss dialog, device tone scoring | the owner | Each waits on a ruling |
| The REVIEW markers in the languages' and courses' YAML, most of them allomorph conditions, plus every profile's sound statement | the owner, or a linguist per language | Linguistic policy is the owner's to set |
| Native review of the courses, starting with `courses/REVIEW.md`; marks go through the sentence list (ADR 0051) and sign-off (ADR 0072) | native speakers and scholars | Nothing is reviewed, so a release build keeps nothing |
| Listening in the audio check: the clips held back in each course (`nabu audio report`), and every clip of jv, bar, hbo and tok, which no recognizer checks | listeners per language | Few clips have been heard |
| Review of the five UI catalogs, once complete | native speakers | Only English ships |
| Recordings of native Cantonese speakers saying each tone (`evals/tones/README.md`) | Cantonese speakers | Tone scoring stays off without them |
| A model for the judge, then `pnpm --filter @nabu/api evals -- --run` | the owner | No judge gate has ever opened |
| Push credentials, test phones and a Mac with Xcode | the owner | Phone reminders have never been delivered; iOS has never been built |
| Renovate installed, a decision on hosted TTS | the owner | Each is a switch the code already has |
| A real exported log opened in the app | anyone with an old install | `upgrade` (schema 1 → 2) has only met simulated logs; real logs are also the only way to tune the planner |

## Phases 11–16, as planned on 2026-11-04

| Phase | What it asked for | What became of it |
|---|---|---|
| 11 Correct grading, and an instance anyone can run | Meaningful endings (erratum 46); compose deployment; migrations and backups; export, delete, age gate; rate limits; the API on Postgres in CI; a licence check; Renovate | Built (ADRs 0066–0069). This wave added the body limit, the CSP and the session sweep (#24), every API setting in compose (#12), the export of `push_log` (#11), and the speech image and fonts in the licence check (#23). Renovate waits for the app to be installed |
| 12 The interface in the learners' own languages | Catalogs for ar, fa, zh-Hant-HK, uz, uz-Cyrl; a catalog check; native digits, calendars, week starts, name order; native app strings; the visual matrix per locale | The catalog check is built (ADR 0070); the five catalogs are drafts at 560 of 1,220 messages and none ships. Locale calendars, name order and native app strings are not verified as built; the visual matrix runs no locale but `en` and the pseudo-locales |
| 13 Reviewers, and courses that grow | A review workspace; sign-off; release builds; 8–10 unit courses; one stretch course | Built (ADRs 0072–0074). Courses grew to fifteen, ten to thirty units each, with tracks. No unit is reviewed |
| 14 Learning quality and accessibility | Per-learner FSRS parameters; experiments; opt-in observability; a dyslexia font, captions, a screen-reader pass; storage estimates and prefetch | Not started, but for pacing and known words (ADRs 0100–0105). Needs real learner data; the accessibility and offline items are workplan 4.13 |
| 15 Deeper speech and input | On-screen keyboards; per-sound feedback; an on-device recognizer; more tone systems; yue stroke order | Not started; waits on native tone recordings |
| 16 Social | Follows, friend quests, shared streaks | Not started |
