# Fixture courses

Main tracks of ten units from A1 to early A2, but for apc (thirty), es (thirty, to B2), hbo (twenty, to A2), sk
(twenty, to early B1), chg (nineteen, to B1) and jv (fifteen). Every course but tok also has a closed-first track
([ADR 0162](../docs/adr/0162-tracks.md)). Built by `pnpm courses` and kept green by CI (CLAUDE.md).

- **The format** is in [ADR 0027](../docs/adr/0027-course-source-format.md).
- **The choices behind the first four** (fa, yue, uz, apc) are in [ADR 0033](../docs/adr/0033-fixture-courses.md) and
  [ADR 0050](../docs/adr/0050-ten-unit-courses.md); each later course has an ADR of its own (named in the table or in its README).

| Course | Orthographies | Units | What it exercises |
|---|---|---|---|
| [`fa`](fa/) | fa-Arab | 10 | RTL; the plural -hā joined with a ZWNJ (written `\u200c` in YAML); ezafe, with the small hamza after a silent -e; copula endings as lexemes of their own in a token's `lexemes`; the می‌ present, imperative, subjunctive and simple past; an RBNF numbers drill; plural "you" (شما) tagged apart from تو |
| [`yue`](yue/) | yue-Hant-HK | 10 | Pinned Jyutping shown as ruby; sentence-final particles; A-not-A questions; classifiers; 咗 未 過 and 緊; colloquial characters missing from CLDR (`exemplarsExtra`); an RBNF numbers drill; 你 and 你哋 tagged "to one person" / "to several people" |
| [`uz`](uz/) | uz-Latn, uz-Cyrl | 10 | Every sentence pinned in both scripts; ʻ (U+02BB) in oʻ; person, possessive, case and tense suffixes as lexemes in a token's `lexemes` (`lexeme:dat`, `lexeme:past`); a Latin→Cyrillic script-convert node; plural *sizlar* tagged apart from *sen* |
| [`apc`](apc/) | apc-Arab, apc-Latn (Arabizi) | 30 | Learner-selectable script; Arabizi spelling variants in accept sets; possessive endings as lexemes in a token's `lexemes`, verb persons and tenses as lexemes too; the b- present, subjunctive and past; vocalized stories; an Arabic→Arabizi script-convert node teaching 7, 3 and 2; a man or a woman speaking, and "you" to a man, a woman or several people ([ADR 0075](../docs/adr/0075-persons-coverage.md)) |
| [`lzh`](lzh/) | lzh-Hant | 10 | Classical Chinese, read and written only (`facets: [recognize, produce, read-script]`, no audio, ADR 0071); every unit ends in an authentic passage (Analects, Laozi, Zhuangzi, Mencius, Han Feizi, Tang poems); readings pinned by lexeme in three layers shown on request: Pinyin, Jyutping, Baxter's Middle Chinese |
| [`es`](es/) | es-Latn/standard | 30 | Cuban Spanish for heritage speakers (ADR 0076): Cuban answers canonical, pan-Hispanic accepted; verb tenses as lexemes (`lexeme:pret`); accent marks required; typed adaptive placement (ADR 0077); two Cuban voices cloned from openly licensed recordings |
| [`hbo`](hbo/) | hbo-Hebr (Tiberian pointing) | 20 | Biblical Hebrew, not Modern (ADR 0082; checked against Khan, Joüon–Muraoka and Holladay, ADR 0084): text pointed as the Masoretic text is, points shown by default and hidden on request; every unit reads a passage of the Hebrew Bible (WLC); every word pins its Tiberian reading, and the audio says it as Tiberian vowels with Arabic-bent consonants through Piper's Arabic voice (ADR 0089), never Modern Hebrew, once a card is answered (no listening exercises: its facets leave out listen); verb forms as lexemes; Eve, Rebekah and the women of the stories speaking and spoken to |
| [`tok`](tok/) | tok-Latn (sitelen Lasina), tok-Qaap (sitelen pona) | 10 | Toki Pona in two scripts, every sentence pinned in both ([ADR 0086](../docs/adr/0086-toki-pona-and-sitelen-pona.md)): sitelen pona as UCSUR logographs under a private-use script subtag, words run together, names in cartouches, each logograph's word as ruby on request; Latin typed into sitelen pona graded as logographs; the 120 words of pu (but unpa) and kin; no person, gender or number marked, so English accept sets give I/we, she/he/they/it and the tenses; voices saying the Latin as eSpeak NG phonemes |
| [`grc`](grc/) | grc-Grek (polytonic) | 10 | Attic Greek ([ADR 0087](../docs/adr/0087-attic-greek.md)): polytonic text, missing accents and breathings noted unless they make another word; every unit reads a public-domain Attic passage (Plato, Xenophon, Lysias, Aristophanes); an alphabet track beside the units (ADR 0088: letters, diphthongs, breathings, each drilling course words); every word pins its vowel lengths, and the audio says reconstructed Attic (CGCG) as IPA through a Piper voice, never Modern Greek text; no listening exercises |
| [`chg`](chg/) | chg-Arab (Nastaliq) | 19 | Chaghatay, the literary Turki of Central Asia ([ADR 0128](../docs/adr/0128-chaghatay.md), [0129](../docs/adr/0129-chaghatay-arabic-with-word-ruby.md)), read and written only (no audio): the Arabic script, with Schluessel's transliteration of every word as ruby on request; an Arabic alphabet track beside the units, its Latin spellings the course's own transliteration; suffixes as lexemes in a token's `lexemes` (case, person, tense); every unit reads a public-domain passage (Babur, the Tadhkira of Jalāl ud-Dīn Katakī, Abu 'l-Ghazi, Navai, Qasim Beg, the Stories of the Prophets, a blacksmiths' manual) in its source's spellings; sän, siz and sizlär tagged and accepted as they fit |
| [`sk`](sk/) | sk-Latn/standard | 20 | Standard Slovak for English speakers ([ADR 0155](../docs/adr/0155-slovak.md); forms from Mistrík, the order from Krížom-krážom and Naughton): six cases brought in one at a time, animacy, aspect partners as two lexemes, the past that agrees with who speaks, clitics second, the conditional and the passive participle as lexemes (`lexeme:cnd`, `lexeme:pass`); acutes and carons required, and the right sound with the wrong letter (i/y, soft d t n l, ä, voicing) an orthographic miss; unit 17 reads Dobšinský's *Ako šlo vajce na vandrovku* (1881); a woman and a man speaking, and *vy* to one person politely |
| [`bar`](bar/) | bar-Latn/moser | 10 | South Tyrolean, the dialect South Tyroleans speak every day ([ADR 0156](../docs/adr/0156-south-tyrolean.md); spelling and words from Moser's *Wörterbuch der Südtiroler Mundarten*, 2015): a language with no norm, one spelling written and the everyday variants (-n/-en, ia/ie, ß/ss, -sch/-scht, å for o) accepted as free spellings; the central forms canonical; the 2nd person's -sch and the plural's es/enk with -ts; the perfect as the past and wor; tat + infinitive (`rule:tian-would`); fused forms (geat's, gip's, afn, mitn) as tokens writing two lexemes; voices cloned from two speakers of the VinKo Corpus (Bozen, Meran), rated good by the owner |
| [`mnc`](mnc/) | mnc-Mong, mnc-Latn (Möllendorff) | 10 | Written Manchu ([ADR 0168](../docs/adr/0168-manchu.md)), read and written, never heard (no audio), in columns; an alphabet track; vowel harmony; case words apart |
| [`mr`](mr/) | mr-Deva | 10 | Standard Marathi ([ADR 0169](../docs/adr/0169-marathi.md)): Devanagari with an ISO 15919 transcription as ruby, and an alphabet track; postpositions as clitics on the oblique; the past agreeing with its object |
| [`jv`](jv/) | jv-Java, jv-Latn | 15 | Javanese in every speech level ([ADR 0174](../docs/adr/0174-javanese.md), [0175](../docs/adr/0175-speech-levels.md)), in aksara Jawa and in Latin letters, with an aksara track |

Every unit ends in a story. Roleplay scenarios: six in fa, uz, yue and grc; seven in lzh; nine in hbo and bar; ten in es,
tok, sk and mr; sixteen in apc; nineteen in chg; none yet in mnc and jv.

## Review status

Every taught sentence was drafted by an LLM. Its provenance is `llm:claude@<prompt-hash>` with
`status: draft`, and it is licensed CC-BY-SA-4.0. Generated drill sentences are
`generated:cldr-rbnf@icu<version>` (Unicode-3.0).

Before any of this is published, a native speaker should check the following. The points the
drafts were least sure of are listed course by course in [REVIEW.md](REVIEW.md).

- the sentences;
- the translations and accept sets;
- the glosses;
- the yue readings;
- the lzh readings (Pinyin, literary Jyutping, Baxter's Middle Chinese), chosen by lexeme;
- the tok sentences in both scripts, and the cartouche spellings of the names;
- the chg sentences and their transliteration, and the passages against their manuscripts.

Promote reviewed items with `status: reviewed` (or `published`, which requires `reviewedBy` and
`reviewedAt`).

## Building

```sh
pnpm courses                                        # all courses, lint only
cd pipeline && uv run nabu build ../courses/fa      # one course → dist/fa/
```

The warnings each course is expected to give, with their reasons, are `EXPECTED_WARNINGS` in
pipeline/tests/test_courses.py; any other fails the tests.
