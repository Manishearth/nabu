/**
 * A word told apart from what it is not (ADR 0172 §4, 2): what the card shows, how it is graded, what it says of the
 * rule it asks, and when a session plans one. On the two courses that ask it.
 */
import type { AnswerSubmitted, LearnerEvent } from "@nabu/schema";
import { describe, expect, it } from "vitest";
import { atomEstablished, replay, replayAtoms, wordsToTell } from "../src/learner/index.ts";
import { cardGallery, createGrader, displayedBefore, gradeExercise, makeTellApart, seededRng, type CourseView, type TellApart } from "../src/lesson/index.ts";
import { lexemesOf } from "../src/lesson/lexemes.ts";
import { surfaceOf } from "../src/text/index.ts";
import { eventFactory, loadCourse } from "./learner-fixtures.ts";
import { simulate } from "./simulator.ts";

const COURSES: readonly (readonly [string, string])[] = [
  ["uz", "uz-Latn/standard"],
  ["uz", "uz-Cyrl/standard"],
  ["chg", "chg-Arab/standard"],
];

const contrastsOf = (course: CourseView) => course.units.flatMap((u) => u.contrasts ?? []);
const cardOf = (course: CourseView, id: string): TellApart => {
  const contrast = contrastsOf(course).find((c) => c.id === id);
  const ex = contrast === undefined ? undefined : makeTellApart(course, contrast, seededRng(7));
  if (ex === undefined) throw new Error(`no card for ${id}`);
  return ex;
};

describe.each(COURSES)("a word to tell apart in %s (%s)", (id, orthography) => {
  const course = loadCourse(id, orthography);
  const cards = contrastsOf(course).flatMap((c) => makeTellApart(course, c, seededRng(7)) ?? []);

  it("is made of nearly every contrast its orthography shows, its own word given and an ending named", () => {
    const asked = contrastsOf(course).filter((c) => c.forms[orthography] !== undefined);
    expect(cards.length).toBeGreaterThan(0.9 * asked.length);
    for (const ex of cards) {
      expect(ex.wordParts.filter((p) => p.base === true).length, ex.id).toBe(1);
      expect(ex.wordParts.some((p) => p.text === undefined), ex.id).toBe(true);
    }
    expect(cardGallery(course).find((c) => c.template === "tell-apart")?.exercise).toBeDefined();
  });

  it("offers two to four different ways to write it, no reading shown on any, one right", () => {
    const grader = createGrader(course);
    for (const ex of cards) {
      expect(ex.options.length, ex.id).toBeGreaterThanOrEqual(2);
      expect(ex.options.length, ex.id).toBeLessThanOrEqual(4);
      expect(new Set(ex.options.map((o) => surfaceOf(o))).size, ex.id).toBe(ex.options.length);
      expect(ex.options.every((o) => o.tokens.every((t) => t.ruby === undefined)), ex.id).toBe(true);
      ex.options.forEach((_, index) => expect(gradeExercise(ex, { tag: "choice", index }, grader).verdict, ex.id).toBe(index === ex.answer ? "CORRECT" : "WRONG"));
    }
  });
});

const uz = loadCourse("uz", "uz-Latn/standard");

describe("the words a rule is met on, over a word to tell apart (§4, 1)", () => {
  const cards = contrastsOf(uz).flatMap((c) => makeTellApart(uz, c, seededRng(7)) ?? []);
  const shown = (ex: TellApart | undefined) =>
    ex?.meet && { like: ex.meet.like.map((w) => [surfaceOf(w.base), surfaceOf(w.whole)]), unlike: ex.meet.unlike && [surfaceOf(ex.meet.unlike.base), surfaceOf(ex.meet.unlike.whole)] };

  it("are one or two that take it, and one that does not, each beside its own word", () => {
    const ex = cards.find((c) => surfaceOf(c.options[c.answer] ?? c.options[0]!) === "qishloqqa");
    expect(shown(ex)).toEqual({ like: [["qoshiq", "qoshiqqa"]], unlike: ["bozor", "bozorga"] });
    for (const c of cards) {
      expect(c.meet?.like.length, c.id).toBeGreaterThanOrEqual(1);
      expect(c.meet?.like.length, c.id).toBeLessThanOrEqual(2);
    }
  });

  it("never show the word asked, and count as seen", () => {
    for (const c of cards) {
      const met = [...(c.meet?.like ?? []), ...(c.meet?.unlike === undefined ? [] : [c.meet.unlike])];
      const options = new Set(c.options.map((o) => surfaceOf(o)));
      expect(met.some((w) => options.has(surfaceOf(w.whole))), c.id).toBe(false);
      const seen = new Set(displayedBefore(uz, c).map((d) => d.lexeme));
      for (const w of met) for (const l of w.whole.tokens.flatMap(lexemesOf)) expect(seen.has(l.lexeme), `${c.id} ${l.lexeme}`).toBe(true);
    }
  });
});

describe("what a word told apart says of a rule", () => {
  const contrast = contrastsOf(uz).find((c) => c.forms[uz.orthography] !== undefined);
  if (contrast === undefined) throw new Error("uz ships contrasts");
  const card = cardOf(uz, contrast.id);
  const memory = (steps: readonly (readonly [string, boolean])[]) => {
    const make = eventFactory(uz, "test");
    const events = steps.flatMap(([day, right]): LearnerEvent[] => {
      make.at(`${day}T09:00:00.000Z`);
      make.session();
      const presented = make.presented(card);
      make.at(`${day}T09:01:00.000Z`);
      return [presented, make.answer(card, right, 1)];
    });
    return { atom: replayAtoms(uz, events).get(contrast.atom), events };
  };

  it("chosen right, it is known by sight: told apart, never shown", () => {
    const { atom } = memory([["2026-01-01", true]]);
    expect(atom?.told).toEqual({ [contrast.host]: "2026-01-01" });
    expect(atom?.shown).toEqual({});
    expect(atomEstablished(atom)).toBe(false);
  });

  it("chosen wrong, it tells nothing until it is right", () => {
    expect(memory([["2026-01-01", false]]).atom?.told).toEqual({});
    expect(memory([["2026-01-01", false], ["2026-01-02", true]]).atom?.told).toEqual({ [contrast.host]: "2026-01-02" });
  });

  it("credits no word, for every option is the same words", () => {
    for (const e of memory([["2026-01-01", true]]).events) if (e.type === "answer_submitted") expect(e.outcome.parts.every((c) => c.status === "given")).toBe(true);
  });
});

describe("a session with words to tell apart", () => {
  const events: LearnerEvent[] = [];
  simulate("uz", "uz-Latn/standard", 41, 1.3, (e) => events.push(e), { days: 14, gates: true });
  const answers = events.filter((e): e is AnswerSubmitted => e.type === "answer_submitted" && e.attempt === 1);

  it("asks at most one, and no rule again once it was told apart", () => {
    const told = answers.filter((e) => e.exercise.template === "tell-apart");
    // Few: a rule shown on a word built or used in a sentence is told apart no more.
    expect(told.length).toBeGreaterThan(1);
    const bySession = new Map<string, number>();
    for (const e of told) bySession.set(e.session, (bySession.get(e.session) ?? 0) + 1);
    expect(Math.max(...bySession.values())).toBe(1);
    const atomOf = new Map(contrastsOf(uz).map((c) => [c.id, c.atom]));
    const right = told.filter((e) => e.outcome.kind === "CORRECT" && e.input.hinted !== true).map((e) => atomOf.get(e.exercise.item));
    expect(new Set(right).size).toBe(right.length);
  });

  it("offers only words of a lesson done, for a rule neither told apart nor shown", () => {
    // At several places of the log: at some of them no rule is left to meet.
    const byId = new Map(contrastsOf(uz).map((c) => [c.id, c]));
    let seen = 0;
    for (let k = 1; k <= 10; k++) {
      const log = events.slice(0, Math.floor((events.length * k) / 10));
      const state = replay(log);
      const atoms = replayAtoms(uz, log);
      for (const ex of wordsToTell(uz, state, atoms, seededRng(3))) {
        seen++;
        const c = byId.get(ex.item);
        if (c === undefined) throw new Error(ex.item);
        expect(state.completedNodes).toContain(c.node);
        const memory = atoms.get(c.atom);
        expect(Object.keys({ ...memory?.told, ...memory?.shown }), ex.id).toEqual([]);
      }
    }
    expect(seen).toBeGreaterThan(0);
  });
});
