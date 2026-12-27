# Who a pronoun means: a page to rule on (#601)

2026-12-27. For the owner. [ADR 0183](adr/0183-binding-guard-first-person.md) waits on this page, and no code changes until
it is ruled on. It covers reflexives, overlapping reference (*we* … *me*), third persons, possessives and deixis, in the
sixteen courses.

The lines quoted are Nabu's own. Grammars are cited by author, year and printed page. What has no citation is Claude's
own knowledge, and for Spanish and Toki Pona that is all there is: the library has no grammar of Spanish, and Toki
Pona's sources were not read for this.

## The rulings asked for

| # | Question | Recommended |
|---|---|---|
| 1 | *We … me*, *I … us* | Keep the ruling on #307: refused, in either number |
| 2 | *You … you*, both singular | **Change it:** refuse when both are singular; keep it when either is plural |
| 3 | *She … her* | Never refuse, and change no card |
| 4 | Slovak *Vidím moju knihu* | Replace the 21 course lines and teach *svoj* later |
| 5 | Swaps that make the subject the owner | Refuse where the language has a possessive for the subject's own |
| 6 | The same subject on both sides of a contrast (*we are men, we are women*) | Refuse |
| 7 | *This*, *that*, *he*, where the language has more or fewer distances | Accept every form the English fits; let a tag narrow it |
| 8 | How far to look | The clause, as built; state `clause` for another language only when a good line is lost |

Answers like "1 to 8 as recommended, but keep 2" are enough.

## What the languages do

**The same person as subject and object.** "Plain" is the ordinary object pronoun.

| Course | 1st and 2nd person | 3rd person | Source |
|---|---|---|---|
| apc | حال with an ending | the same | Kline 2022, p. 167 (one example) |
| bar | plain: no separate form | *si*, *sich* | Weiß 1998, pp. 80, 107 (Bavarian, not South Tyrolean) |
| chg | *öz* with an ending | the same | Eckmann 1966, pp. 115–116 |
| es | plain (*me*, *te*) | *se*, *sí* | not checked |
| fa | خود with an ending | the same | Yousef 2018, pp. 67–68 |
| grc | reflexive as a rule; plain is possible | reflexive | van Emde Boas et al. 2019, pp. 345–348 |
| hbo | the verb's stem, or a plain suffix | the same | Waltke & O'Connor 1990, §16.4g |
| jv | *awakku dhéwé*, *awakmu dhéwé* | *dhèwèké dhéwé* | Robson 1992, p. 42 |
| lzh | 自 before the verb, or 己 | the same | Pulleyblank 1995, pp. 83, 136 |
| mnc | *beye* "body" after a genitive | the same | Gorelova 2002, pp. 225–227 |
| mr | स्वतः, आपण | the same | Berntsen & Nimbkar 1975, pp. 51–52 |
| sk | *sa*, *si*, *seba* | the same | Mistrík 1988, pp. 56–57 |
| tok | plain | plain | not checked |
| uz | *oʻz* with an ending | the same | Sjoberg 1997, p. 86 |
| yue | 自己 | the same | Matthews & Yip 2011, pp. 98–102 |

Two facts decide most of what follows:

- *I* and *you* already say who is meant. Only a third person can be the same person or another, which is why several
  languages keep reflexives for the third person alone (Bhat 2004, pp. 78–84).
- Most of the sixteen still want a reflexive in every person. A swap that gives *you … you* there writes something the
  language says another way.

**The subject's own thing.**

| | Courses |
|---|---|
| A possessive of its own, expected for every person | sk *svoj* (Mistrík 1988, p. 58); mr आपला (Berntsen & Nimbkar 1975, pp. 51–52) |
| Expected in the third person only | grc: ἑαυτοῦ for the subject's, αὐτοῦ for another's (van Emde Boas et al. 2019, p. 350) |
| Can be said, for "own" | chg *öz*, uz *oʻz* (Sjoberg 1997, p. 87), fa خود, mnc *beyei*, lzh 己, yue 自己, jv *dhéwé*, es *propio* |
| The ordinary possessive only | apc, bar, hbo, tok |

**Distances in *this* and *that*.**

| | Courses |
|---|---|
| One neutral form | tok *ni*; sk *ten*, beside *tento* (near) and *tamten* (far); lzh 是, beside 此 (near) and 彼 (far) (Pulleyblank 1995, p. 85) |
| Two | apc (Kline 2022, p. 43), chg (Eckmann 1966, p. 113), fa (Yousef 2018, p. 69), hbo, mnc (Gorelova 2002, p. 217), mr, yue |
| Three, by distance | uz *bu*, *shu*, *u* (Sjoberg 1997, pp. 90–92); es *este*, *ese*, *aquel* |
| Three, by person | jv: with me, with you, away from both (Robson 1992, p. 36) |
| Three, by reach | grc ὅδε, οὗτος, ἐκεῖνος (van Emde Boas et al. 2019, pp. 352–353) |

In chg, mnc, mr and uz the far demonstrative also serves as *he* or *she*, and in mr so does the near one (Berntsen &
Nimbkar 1975, pp. 44–46).

## What the courses ship today

Counted over the bundles built at 9f497f5c. "New subject twice" counts pronoun swaps whose new subject stands in the
line a second time, as an object or as another clause's subject. It counts the same lexeme only, so *you* (plural) beside
*you* (singular) is not in it.

| Course | Composed lines | New subject twice | Example |
|---|---:|---:|---|
| es | 4,474 | 21 | *Tú quieres que tú vengas.* |
| chg | 2,421 | 20 | سن سنکا المه بیراسن |
| uz | 1,094 | 18 | *Сен сени тушундинг.* |
| fa | 1,431 | 9 | تو با تو هستی |
| bar | 1,223 | 6 | *Du siachsch di.* |
| mr | 818 | 5 | तू तुला उद्या सांगशील. |
| grc | 378 | 3 | σὺ μὲν ἄνω εἶ, σὺ δὲ κάτω. |
| hbo | 279 | 1 | a relative clause; fine |
| sk | 653 | 1 | *Ona je tu, ale ona nie.* |
| apc, jv, lzh, mnc, tok, yue | 4,286 | 0 | |

So this is about 84 lines in some 17,000. Any ruling costs little, and the simplest rule is worth more than the last few
lines.

## The questions

### 1. *We … me*

ADR 0183 refuses a first-person subject beside a first-person object, in either number, because *we* always includes
*me*. Nothing in the grammars speaks against it. **Keep it.**

One line gets past it: apc نِحْنا مْنْشيلْنا "we carry us", whose object is an ending on the verb. That is a fault under
the ruling as it stands, filed as iwsfutcmd/katantra#25.

### 2. *You … you*

You ruled that a second person is never refused, since a speaker can point at two people. That is true of speech. A card
has no pointing: *Сен сени тушундинг* is read as "you understood yourself", which Uzbek says with *oʻz*. The learner sees
a wrong reflexive, not two people.

You have since had the narrower rule built for relatives (iwsfutcmd/katantra#17): *¿tú eres tu mami?* is refused and
*ustedes son tus primos* is kept.

**Recommended:** use that rule here too. Refuse a singular *you* beside another singular *you*; keep the line when either
is plural. Polite and familiar singulars together (*¿Usted ha tomado tu pastilla hoy?*) are refused as well: they address
one person in two ways. A possessive in the same form (*Tú conoces a tu abuela*) stays.

**The other choice:** leave it unguarded and have the prompt say "(to two people)". That needs a tag on each such line.

### 3. *She … her*

*Ella busca un regalo para ella* and او از او پرسید are read as two people, and so is the English, *She's looking for a
gift for her*. The two languages leave the same thing open, so the accept sets are right as they are.

Where a plain form can also mean the subject (Hebrew's suffixes, Spanish *para ella*), the English still fits the
ordinary reading.
**Never refuse; change no card.** An authored line that means *herself* says so in its English.

### 4. Slovak's *own*

Slovak uses *svoj* for what belongs to the subject, whatever the person (Mistrík 1988, p. 58). The course has **21 lines**
that use *môj* or *náš* there: 18 gates (*Vidím moju knihu*, *Vidím naše auto*) and 3 lesson lines (*Idem k mojim
bratom*, *Ideme k mojim bratom*, *Ďakujem mojim kamarátom*). One composed line follows from them. The course
meant to avoid the subject's own thing until *svoj* is taught ([its closed-first rules](rules/sk-closed.md)), so these
slipped through.

Slovaks do say *môj* here in speech, but a course should not teach it as the pattern, least of all in gates.

**Recommended:**
- Change the owner in the 21 lines (*Vidím tvoju knihu*).
- Teach *svoj* later, as a piece of work of its own.
- Ask the native reviewer about both.

Marathi has the same rule, and no line of its course breaks it within one clause.

### 5. Swaps that make the subject the owner

Putting *ja* into *Vidíš môjho brata* would make the same fault by swapping. Where a language states a possessive for the
subject's own, a swap should not make the subject the owner. Today that would be sk and mr, and grc for the third person.
Elsewhere the ordinary possessive is right and nothing is refused.

**Recommended**, stated in the language's data and never by name in code.

### 6. The same subject on both sides of a contrast

A swap can turn *we are men, you are women* into *we are men, we are women* (fa), or *he is here but she isn't* into
*Ona je tu, ale ona nie* (sk). These are grammatical, and contradict themselves. They are not marked absurd, because that
mark comes from what a verb expects of its nouns.

**Recommended:** where two clauses have different subjects, a swap never makes them the same. This also takes out *Tú
quieres que tú vengas*, where Spanish would use an infinitive. Lines written with one subject twice stay as
they are (jv *aku kesel nanging aku kudu sinau*, "I'm tired but I have to study").

### 7. *This*, *that*, *he*

The composer does nothing wrong here: a swap changes no distance. The question is what a card accepts.
[ADR 0085](adr/0085-permissive-answers.md) already gives the answer: what the prompt does not decide, the learner may
choose. So:

- English *that* takes both jv *kuwi* and *kaé*, unless the prompt says "(near you)" or "(over there)".
- English *this* takes both grc ὅδε and οὗτος. English *this* and *that* both take lzh 是 and sk *to*.
- English *he* takes both mr हा and तो. The course is uneven now: *He is my friend* is listed as a translation of
  हा माझा मित्र आहे, but the तो lines do not take हा.

To check this by machine, each demonstrative needs its distance stated (UD `Deixis`, and `DeixisRef` for jv). Only mr's हा
and तो have it today.

**Recommended:** state it in Katantra for every course language, then have a lint list the accept sets that miss a form.

### 8. How far to look

The guard looks at the clause where a language says what ends one (chg, es, hbo, sk), and at the whole sentence
elsewhere, which only refuses more. Some reflexives do reach past their clause: lzh 己 (Pulleyblank 1995, p. 83), yue 自己
(Matthews & Yip 2011, pp. 98–102) and mr आपण (Berntsen & Nimbkar 1975, pp. 51–52). A line with a reflexive is never
swapped at all, apart from a verb's own (*me levanto*), so none of these can go wrong.

**Recommended:** leave it.

## Who has to know what

| | |
|---|---|
| The composer | 1, 2, 5, 6: four refusals, all general, none naming a language |
| The language's data | which possessive is the subject's own (sk, mr, grc); `Deixis` on demonstratives; `Reflex` on fa خود |
| The prompt | "(near you)", "(over there)", and "(to two people)" only if 2 stays unguarded |
| Nothing | third persons (3), and reflexives across clauses (8) |

## If you agree

1. Katantra: refusals 2, 5 and 6 beside the first person's, with vectors, together with iwsfutcmd/katantra#25 and
   iwsfutcmd/katantra#26 (fa خود put in as a plain subject, 8 lines).
2. The courses' composed lines rebuilt; ADR 0183 rewritten to say what was ruled.
3. Slovak: the 21 lines, then *svoj*.
4. `Deixis` stated, the lint, and the accept sets it lists.

Each is its own pull request.
