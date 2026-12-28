/**
 * Which words a session may have built that the course never writes (ADR 0172 §4, 3): those that would be new
 * evidence of a rule. A word is one where its own word is recognized and each ending was read right (as a word is
 * built from its parts only then, ADR 0152), its lesson is behind the learner, and one of its atoms is not
 * established and was never met on it. Pure: the atoms' memories are given (`replayAtoms`).
 */
import type { BundleBuild } from "@nabu/schema";
import type { CourseView } from "../lesson/course.ts";
import type { WordBuild } from "../lesson/exercise.ts";
import { makeWordBuild } from "../lesson/templates.ts";
import { atomEstablished, type AtomMemories } from "./atoms.ts";
import { askedParts } from "./credit.ts";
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

/** The words to build now, the atoms with the fewest words shown first (§6), then in the path's order. */
export const wordsToBuild = (course: CourseView, state: LearnerState, atoms: AtomMemories, today: string): readonly WordBuild[] => {
  const done = new Set(state.completedNodes);
  const recognized = (part: string): boolean => state.shown[cardKey(part, readingSkill(part), course.orthography)] !== undefined;
  const open = course.units
    .flatMap((u) => u.builds ?? [])
    .filter((b) => done.has(b.node) && recognized(b.host))
    .flatMap((build) => {
      const wanted = newOn(build, course.orthography, atoms, today);
      const shown = Math.min(...wanted.map((atom) => Object.keys(atoms.get(atom)?.shown ?? {}).length));
      return wanted.length === 0 ? [] : [{ build, wanted, shown }];
    })
    .sort((a, b) => a.shown - b.shown);
  const out: WordBuild[] = [];
  const taken = new Set<string>();
  for (const { build, wanted } of open) {
    if (out.length >= OFFERED) break;
    if (wanted.every((atom) => taken.has(atom))) continue;
    const ex = makeWordBuild(course, build);
    if (ex === undefined || !(askedParts(ex) ?? []).every(recognized)) continue;
    for (const atom of wanted) taken.add(atom);
    out.push(ex);
  }
  return out;
};
