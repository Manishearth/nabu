/**
 * core-cli's `sentence-swaps` and `sentence-variants` (Katantra's spec/sentences.md): sentences made from a body of
 * sentences, written whole. `profile` names the orthography (`orthography`, as Katantra's vectors name it, is the
 * same); a new word is given its reading in each of `schemes`.
 */
import { compileWriting, openBody, spell, type Body, type Said, type Scribe, type Sentence, type Speller, type SwapAsk } from "@nabu/core/lexicon";
import { loadOrthography, loadScheme } from "./load.ts";
import { languageOf } from "./realise.ts";

type Args = Readonly<Record<string, unknown>>;

const list = <T>(args: Args, key: string): readonly T[] => {
  const value = args[key];
  if (!Array.isArray(value)) throw new Error(`"${key}" must be a list`);
  return value as readonly T[];
};

/** `spellerOf`: what spells in the arguments' orthography and layer, or scheme. */
export const sentenceOps = (spellerOf: (args: Args) => Speller): Readonly<Record<string, (args: Args) => unknown>> => {
  const body = (args: Args): Body => {
    const id = args["profile"] ?? args["orthography"];
    if (typeof id !== "string") throw new Error('"profile" must be a string');
    const layer = args["layer"] ?? undefined;
    if (layer !== undefined && typeof layer !== "string") throw new Error('"layer" must be a string');
    const orthography = loadOrthography(id);
    const writer = compileWriting(orthography);
    if (!writer.ok) throw new Error(writer.error.join("; "));
    const notation = args["notation"] === undefined ? {} : { notation: args["notation"] };
    const readings: NonNullable<Scribe["readings"]> = Object.fromEntries(
      list<string>({ schemes: [], ...args }, "schemes").map((name) => {
        const scheme = loadScheme(name);
        const by = spellerOf(scheme.spell === undefined ? { profile: scheme.latin, ...notation } : { scheme: name, ...notation });
        return [name, { spell: (form: string) => spell(by, form), beside: scheme.spell !== undefined }];
      }),
    );
    const by = orthography.spell === undefined ? undefined : spellerOf({ profile: id, layer, ...notation });
    return openBody(
      {
        language: languageOf(args),
        writer: writer.value,
        ...(by !== undefined && { spell: (form: string) => spell(by, form) }),
        ...(layer !== undefined && { layer }),
        ...(typeof orthography.case === "object" && { locale: orthography.case.locale }),
        readings,
      },
      list<Sentence>(args, "sentences"),
    );
  };
  return {
    /** Each of `swaps` ({ sentence, n, kind, lexemes?, tries?, most? }): the sentences made by putting other words in word n's place, and those refused, with why. */
    "sentence-swaps": (args) => {
      const made = body(args);
      return list<SwapAsk & { readonly sentence: number }>(args, "swaps").map((s) => made.swap(s.sentence, s));
    },
    /** The other ways each sentence (or each of `of`) may be said; `open`: with each value its words leave open. */
    "sentence-variants": (args) => {
      const made = body(args);
      const open = args["open"] === true ? { open: true } : {};
      // What each sentence asked for was asked by (`null`: nothing given).
      const said = args["said"] === undefined ? [] : list<Said | null>(args, "said");
      return (args["of"] === undefined ? list<Sentence>(args, "sentences").map((_, i) => i) : list<number>(args, "of")).map((i, k) => made.variants(i, { ...open, ...(said[k] != null && { said: said[k] }) }));
    },
  };
};
