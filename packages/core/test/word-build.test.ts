/**
 * A word built that the course never writes (ADR 0172 §4, 3): what the card shows, how it is graded, what it says of
 * the rules it asks, and when a session plans one. On the two courses that ask it.
 */
import type { AnswerSubmitted, LearnerEvent } from "@nabu/schema";
import { describe, expect, it } from "vitest";
import { atomEstablished, plan, replayAtoms, wordsToBuild, replay, type AtomMemories } from "../src/learner/index.ts";
import { cardGallery, createGrader, displayedBefore, gradeExercise, makeWordBuild, onTrack, targetLexeme, type CourseView, type WordBuild } from "../src/lesson/index.ts";
import { surfaceOf } from "../src/text/index.ts";
import { eventFactory, loadCourse } from "./learner-fixtures.ts";
import { simulate } from "./simulator.ts";

const COURSES: readonly (readonly [string, string])[] = [
  ["uz", "uz-Latn/standard"],
  ["uz", "uz-Cyrl/standard"],
  ["chg", "chg-Arab/standard"],
];

const cardsOf = (course: CourseView): readonly WordBuild[] => course.units.flatMap((u) => u.builds ?? []).flatMap((b) => makeWordBuild(course, b) ?? []);

describe.each(COURSES)("a word to build in %s (%s)", (id, orthography) => {
  const course = loadCourse(id, orthography);
  const cards = cardsOf(course);

  it("is made of nearly every word its orthography asks, its own word given and an ending named", () => {
    const asked = course.units.flatMap((u) => u.builds ?? []).filter((b) => b.forms[orthography] !== undefined);
    expect(cards.length).toBeGreaterThan(0.9 * asked.length);
    for (const ex of cards) {
      expect(ex.wordParts.filter((p) => p.base === true).length, ex.id).toBe(1);
      expect(ex.wordParts.some((p) => p.text === undefined), ex.id).toBe(true);
    }
    expect(cardGallery(course).find((c) => c.template === "word-build")?.exercise).toBeDefined();
  });

  it("takes the word, and never a word the card shows", () => {
    const grader = createGrader(course);
    for (const ex of cards) {
      expect(gradeExercise(ex, { tag: "text", text: surfaceOf(ex.whole) }, grader).verdict, ex.id).toBe("CORRECT");
      for (const p of ex.wordParts) if (p.text !== undefined) expect(gradeExercise(ex, { tag: "text", text: surfaceOf(p.text) }, grader).verdict, ex.id).toMatch(/^WRONG/u);
    }
  });

  it("never shows its endings before it is answered", () => {
    for (const ex of cards) {
      const before = new Set(displayedBefore(course, ex).map((d) => d.lexeme));
      for (const p of ex.wordParts) if (p.text === undefined) for (const part of p.parts) expect(before.has(part as never), `${ex.id}: ${part}`).toBe(false);
    }
  });
});

const uz = loadCourse("uz", "uz-Latn/standard");

/** Each card on its own day, as the player logs it. */
const log = (steps: readonly (readonly [string, WordBuild, boolean])[]): LearnerEvent[] => {
  const make = eventFactory(uz, "test");
  return steps.flatMap(([day, card, right]) => {
    make.at(`${day}T09:00:00.000Z`);
    make.session();
    const presented = make.presented(card);
    make.at(`${day}T09:01:00.000Z`);
    return [presented, make.answer(card, right, 1)];
  });
};

/** Two words to build that ask one atom, of those `where` admits. */
const pairFor = (where: (atom: string) => boolean): readonly [string, WordBuild, WordBuild] => {
  const by = new Map<string, WordBuild[]>();
  const hosts = new Map<string, Set<string>>();
  for (const u of uz.units)
    for (const b of u.builds ?? []) {
      const ex = makeWordBuild(uz, b);
      if (ex === undefined) continue;
      for (const atom of b.forms[uz.orthography]?.atoms ?? []) {
        if (!where(atom) || hosts.get(atom)?.has(b.host) === true) continue;
        hosts.set(atom, (hosts.get(atom) ?? new Set()).add(b.host));
        by.set(atom, [...(by.get(atom) ?? []), ex]);
      }
    }
  const [atom, found] = [...by].find(([, xs]) => xs.length >= 2) ?? [];
  if (atom === undefined || found === undefined) throw new Error("no atom with two words to build");
  return [atom, found[0] as WordBuild, found[1] as WordBuild];
};

describe("what a built word shows of a rule", () => {
  it.each([
    ["an ending", (atom: string) => targetLexeme(atom) !== undefined],
    ["a sound change, which no lexeme of the answer stands for", (atom: string) => atom.startsWith("rule:")],
  ])("two of them, on two dates, establish %s", (_, where) => {
    const [atom, a, b] = pairFor(where);
    const memory = (steps: Parameters<typeof log>[0]) => replayAtoms(uz, log(steps)).get(atom);
    expect(atomEstablished(memory([["2026-01-01", a, true], ["2026-01-02", b, true]]))).toBe(true);
    expect(atomEstablished(memory([["2026-01-01", a, true], ["2026-01-02", a, true]]))).toBe(false);
    // Missed, the word was shown: built right the next day, it says nothing new.
    expect(memory([["2026-01-01", a, false], ["2026-01-02", a, true]])?.shown).toEqual({});
  });
});

describe("a session with words to build", () => {
  const events: LearnerEvent[] = [];
  simulate("uz", "uz-Latn/standard", 41, 1.3, (e) => events.push(e), { days: 14, gates: true });
  const answers = events.filter((e): e is AnswerSubmitted => e.type === "answer_submitted" && e.attempt === 1);

  it("asks at most one, each a word whose endings were met before", () => {
    const built = answers.filter((e) => e.exercise.template === "word-build");
    expect(built.length).toBeGreaterThan(5);
    const bySession = new Map<string, number>();
    for (const e of built) bySession.set(e.session, (bySession.get(e.session) ?? 0) + 1);
    expect(Math.max(...bySession.values())).toBe(1);
    expect(new Set(built.map((e) => e.exercise.item)).size).toBe(built.length);
  });

  it("offers only words that would be new evidence, and none where the atoms are not given", () => {
    const state = replay(events);
    const atoms: AtomMemories = replayAtoms(uz, events);
    const today = "2026-01-20";
    const offered = wordsToBuild(uz, state, atoms, today);
    expect(offered.length).toBeGreaterThan(0);
    const byId = new Map(uz.units.flatMap((u) => u.builds ?? []).map((b) => [b.id, b]));
    for (const ex of offered) {
      const b = byId.get(ex.item);
      if (b === undefined) throw new Error(ex.item);
      expect(state.completedNodes).toContain(b.node);
      expect((b.forms[uz.orthography]?.atoms ?? []).some((a) => !atomEstablished(atoms.get(a)) && atoms.get(a)?.seen[b.host] === undefined), ex.id).toBe(true);
    }
    const without = plan(onTrack(uz, "main"), state, { mode: "review" }, { now: `${today}T09:00:00.000Z`, today, seed: 3 });
    expect(without.exercises.some((ex) => ex.template === "word-build")).toBe(false);
  });
});
