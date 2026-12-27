/**
 * core-cli's `write-*` and `enclitic` (Katantra's spec/rules.md, "A sentence written"): a sentence written from its
 * words by its orthography's `writing`: which of its spellings a word takes beside its neighbours, marks, spaces,
 * joins and capitals. `profile` names the orthography (`orthography`, as Katantra's vectors name it, is the same); only
 * Katantra's half of it is read.
 */
import { compileWriting, leaning, type BesideWord, type SentenceWord, type Spelled, type Writer, type WrittenLexeme } from "@nabu/core/lexicon";
import { loadOrthography } from "./load.ts";
import { languageOf } from "./realise.ts";

type Args = Readonly<Record<string, unknown>>;

const writers = new Map<string, Writer>();
const writerOf = (args: Args): Writer => {
  const id = args["profile"] ?? args["orthography"];
  if (typeof id !== "string") throw new Error('"profile" must be a string');
  let writer = writers.get(id);
  if (writer === undefined) {
    const made = compileWriting(loadOrthography(id));
    if (!made.ok) throw new Error(made.error.join("; "));
    writer = made.value;
    writers.set(id, writer);
  }
  return writer;
};
const text = (args: Args, key: string): string => {
  const value = args[key];
  if (typeof value !== "string") throw new Error(`"${key}" must be a string`);
  return value;
};
const optional = (args: Args, key: string): string | undefined => (args[key] === undefined || args[key] === null ? undefined : text(args, key));
const list = <T>(args: Args, key: string): readonly T[] => {
  const value = args[key];
  if (!Array.isArray(value)) throw new Error(`"${key}" must be a list`);
  return value as readonly T[];
};

/** `spelled`: a lexical form as the request's orthography and layer spell it. */
export const writeOps = (spelled: (args: Args, form: string) => Spelled): Readonly<Record<string, (args: Args) => unknown>> => ({
  /** Whether a realised word is enclitic, and the form it is written from. */
  enclitic: (args) => leaning(languageOf(args), list<WrittenLexeme>(args, "lexemes"), { form: text(args, "form"), ...(Array.isArray(args["free"]) && { free: args["free"] as string[] }) }),
  /** The variations a sentence chooses, and whether `writing.beside` says where each of them stands. */
  "write-varies": (args) => writerOf(args).varies(optional(args, "layer")),
  /** Each word as its neighbours call for; a word is given `spelled` (`spell`'s answer) or by its lexical `form`. */
  "write-beside": (args) =>
    writerOf(args).beside(
      list<BesideWord & { readonly form?: string }>(args, "words").map((w) => (w.form === undefined ? w : { ...w, spelled: spelled(args, w.form) })),
      optional(args, "layer"),
    ),
  "write-choose": (args) => writerOf(args).choose(args["spelled"] as Spelled, list<string>(args, "takes"), optional(args, "layer")),
  "write-sentence": (args) => writerOf(args).sentence(list<SentenceWord>(args, "words"), optional(args, "wordMark")),
  "write-never": (args) => writerOf(args).never(text(args, "word"), text(args, "next")),
});
