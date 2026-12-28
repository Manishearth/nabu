/**
 * The cards that ask a rule rather than a word (ADR 0172 §4), and which of them a session may take. Pure: the atoms'
 * memories are given (`replayAtoms`).
 *
 * Which words may be told apart from what they are not (§4, 2): words the lessons behind the learner write, known by
 * sight with their endings, for a rule neither told apart nor shown yet. A rule is so met by sight before it is built.
 *
 * Which words may be built that the course never writes (§4, 3): those that would be new
 * evidence of a rule. A word is one where its own word is recognized and each ending was read right (as a word is
 * built from its parts only then, ADR 0152), its lesson is behind the learner, and one of its atoms is not
 * established and was never met on it.
 */
import type { BundleBuild } from "@nabu/schema";
import type { CourseView } from "../lesson/course.ts";
import type { TellApart, WordBuild, WordPart } from "../lesson/exercise.ts";
import type { Rng } from "../lesson/rng.ts";
import { formsOf, makeTellApart, makeWordBuild } from "../lesson/templates.ts";
import { atomEstablished, type AtomMemories, type AtomMemory } from "./atoms.ts";
import { cardKey, readingSkill, type LearnerState } from "./state.ts";

/** How many a plan chooses among: each for another atom, so that the choice is between rules, not between words. REVIEW. */
const OFFERED = 6;

/** The atoms a word would be new evidence of: not established, never met on it, and shown by no word today already. */
const newOn = (build: BundleBuild, orthography: string, atoms: AtomMemories, today: string): readonly string[] =>
  (build.forms[orthography]?.atoms ?? []).filter((atom) => {
    const memory = atoms.get(atom);
    if (atomEstablished(memory)) return false;
    if (memory === undefined) return true;
    const last = Object.values(memory.shown).at(-1);
    return memory.seen[build.host] === undefined && (last === undefined || last < today);
  });

/** Whether the learner has recognized a word, or an ending. */
const recognizer =
  (course: CourseView, state: LearnerState) =>
  (part: string): boolean =>
    state.shown[cardKey(part, readingSkill(part), course.orthography)] !== undefined;

/** The endings a card about a word names, of those taught. */
const endingsOf = (ex: { readonly wordParts: readonly WordPart[]; readonly parts: readonly string[] }): readonly string[] => formsOf(ex.wordParts, new Set(ex.parts));

/** The words to tell apart now, one an atom, in the path's order. */
export const wordsToTell = (course: CourseView, state: LearnerState, atoms: AtomMemories, rng: Rng): readonly TellApart[] => {
  const done = new Set(state.completedNodes);
  const recognized = recognizer(course, state);
  const out: TellApart[] = [];
  const taken = new Set<string>();
  for (const contrast of course.units.flatMap((u) => u.contrasts ?? [])) {
    if (out.length >= OFFERED) break;
    const memory = atoms.get(contrast.atom);
    if (taken.has(contrast.atom) || !done.has(contrast.node) || !recognized(contrast.host)) continue;
    if (memory !== undefined && (toldApart(memory) || Object.keys(memory.shown).length > 0)) continue;
    const ex = makeTellApart(course, contrast, rng);
    if (ex === undefined || !endingsOf(ex).every(recognized)) continue;
    taken.add(contrast.atom);
    out.push(ex);
  }
  return out;
};

const toldApart = (memory: AtomMemory | undefined): boolean => memory !== undefined && Object.keys(memory.told).length > 0;

/** The words to build now, the atoms with the fewest words shown first (§6), of those the ones told apart, then in the path's order. */
export const wordsToBuild = (course: CourseView, state: LearnerState, atoms: AtomMemories, today: string): readonly WordBuild[] => {
  const done = new Set(state.completedNodes);
  const recognized = recognizer(course, state);
  const open = course.units
    .flatMap((u) => u.builds ?? [])
    .filter((b) => done.has(b.node) && recognized(b.host))
    .flatMap((build) => {
      const wanted = newOn(build, course.orthography, atoms, today);
      const shown = Math.min(...wanted.map((atom) => Object.keys(atoms.get(atom)?.shown ?? {}).length));
      const unseen = wanted.some((atom) => toldApart(atoms.get(atom))) ? 0 : 1;
      return wanted.length === 0 ? [] : [{ build, wanted, shown, unseen }];
    })
    .sort((a, b) => a.shown - b.shown || a.unseen - b.unseen);
  const out: WordBuild[] = [];
  const taken = new Set<string>();
  for (const { build, wanted } of open) {
    if (out.length >= OFFERED) break;
    if (wanted.every((atom) => taken.has(atom))) continue;
    const ex = makeWordBuild(course, build);
    if (ex === undefined || !endingsOf(ex).every(recognized)) continue;
    for (const atom of wanted) taken.add(atom);
    out.push(ex);
  }
  return out;
};
