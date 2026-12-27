/**
 * core-cli's `rewrite` (Katantra's spec/rules.md, "A text rewritten"): a reading made into what its scheme states
 * (`scheme`, `to`: ipa, latin, spelling, citation), a written word into its reading (`to`: reading), or a text by rules
 * given whole (`statement`: a voice's symbols, pipeline/src/nabu/audio/phonemes.yaml). `take`: ids of alternatives.
 */
import { compileRewrite, compileSchemeRewrite, type Rewrite, type Rewriter, type RewriteTo } from "@nabu/core/lexicon";
import { loadScheme } from "./load.ts";

type Args = Readonly<Record<string, unknown>>;

const compiled = new Map<string, Rewriter>();

const rewriterOf = (args: Args): Rewriter => {
  const { scheme, to, statement } = args;
  const given = statement !== undefined;
  if (!given && (typeof scheme !== "string" || typeof to !== "string")) throw new Error('"scheme" and "to" must be strings, or "statement" given');
  const key = given ? JSON.stringify(statement) : `${String(scheme)}\u0000${String(to)}`;
  let rewriter = compiled.get(key);
  if (rewriter === undefined) {
    const made = given ? compileRewrite(statement as Rewrite, "the statement") : compileSchemeRewrite(loadScheme(String(scheme)), to as RewriteTo);
    if (!made.ok) throw new Error(made.error.join("; "));
    rewriter = made.value;
    compiled.set(key, rewriter);
  }
  return rewriter;
};

export const REWRITE_OPS: Readonly<Record<string, (args: Args) => unknown>> = {
  rewrite: (args) => {
    const { text, take = [] } = args;
    if (typeof text !== "string") throw new Error('"text" must be a string');
    if (!Array.isArray(take)) throw new Error('"take" must be a list of ids');
    const done = rewriterOf(args).rewrite(text, take.map(String));
    if (!done.ok) throw new Error(done.error);
    return done.value;
  },
};
