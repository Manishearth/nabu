/**
 * A rule used in a sentence the course never writes (ADR 0172 §4, 4): a composed sentence that puts its atom on a word
 * the lessons never do. What it says of the rule, and when a session plans one. On the two courses that ask it.
 */
import type { AnswerSubmitted, LearnerEvent } from "@nabu/schema";
import { describe, expect, it } from "vitest";
import { atomEstablished, plan, replay, replayAtoms, sentencesToUse } from "../src/learner/index.ts";
import { onTrack, transformInto, type CourseView, type Transform } from "../src/lesson/index.ts";
import { eventFactory, loadCourse } from "./learner-fixtures.ts";
import { simulate } from "./simulator.ts";

const COURSES: readonly (readonly [string, string])[] = [
  ["uz", "uz-Latn/standard"],
  ["uz", "uz-Cyrl/standard"],
  ["chg", "chg-Arab/standard"],
];

const usesOf = (course: CourseView) =>
  course.units.flatMap((u) =>
    (u.composed ?? []).flatMap((c) => {
      const atoms = c.forms[course.orthography]?.atoms ?? [];
      const s = u.sentences.find((x) => x.id === c.from);
      const ex = s === undefined || atoms.length === 0 ? undefined : transformInto(course, s, c);
      return ex === undefined ? [] : [{ c, ex, atoms }];
    }),
  );

describe.each(COURSES)("a rule used in a sentence in %s (%s)", (id, orthography) => {
  const course = loadCourse(id, orthography);
  const uses = usesOf(course);

  it("two of them on two words, on two dates, establish it; one missed and shown says nothing new", () => {
    const by = new Map<string, { readonly ex: Transform; readonly host: string }[]>();
    for (const { ex, atoms } of uses)
      for (const { atom, host } of atoms) if (by.get(atom)?.some((x) => x.host === host) !== true) by.set(atom, [...(by.get(atom) ?? []), { ex, host }]);
    const memory = (atom: string, steps: readonly (readonly [string, Transform, boolean])[]) => {
      const make = eventFactory(course, "test");
      const log = steps.flatMap(([day, card, right]): LearnerEvent[] => {
        make.at(`${day}T09:00:00.000Z`);
        make.session();
        const presented = make.presented(card);
        make.at(`${day}T09:01:00.000Z`);
        return [presented, make.answer(card, right, 1)];
      });
      return replayAtoms(course, log).get(atom);
    };
    const pairs = [...by].filter(([, xs]) => xs.length >= 2);
    expect(pairs.length).toBeGreaterThan(10);
    for (const [atom, [a, b]] of pairs) {
      if (a === undefined || b === undefined) continue;
      expect(memory(atom, [["2026-01-01", a.ex, true]])?.shown, atom).toEqual({ [a.host]: "2026-01-01" });
      expect(atomEstablished(memory(atom, [["2026-01-01", a.ex, true], ["2026-01-02", b.ex, true]])), atom).toBe(true);
      expect(memory(atom, [["2026-01-01", a.ex, false], ["2026-01-02", a.ex, true]])?.shown, atom).toEqual({});
    }
  });
});

describe("a session with rules to use", () => {
  const uz = loadCourse("uz", "uz-Latn/standard");
  const events: LearnerEvent[] = [];
  simulate("uz", "uz-Latn/standard", 41, 1.3, (e) => events.push(e), { days: 14, gates: true });
  const byId = new Map(usesOf(uz).map((x) => [x.c.id, x]));

  it("asks some", () => {
    const answers = events.filter((e): e is AnswerSubmitted => e.type === "answer_submitted" && e.attempt === 1);
    expect(answers.filter((e) => e.exercise.template === "transform" && byId.has(e.exercise.composed ?? "")).length).toBeGreaterThan(0);
  });

  it("offers only those of a lesson done, that would be new evidence, each for another rule", () => {
    const state = replay(events);
    const atoms = replayAtoms(uz, events);
    const today = "2026-01-20";
    const offered = sentencesToUse(uz, state, atoms, today);
    expect(offered.length).toBeGreaterThan(0);
    for (const ex of offered) {
      const use = byId.get(ex.composed);
      if (use === undefined) throw new Error(ex.composed);
      expect(state.completedNodes).toContain(use.c.node);
      expect(use.atoms.some(({ atom, host }) => !atomEstablished(atoms.get(atom)) && atoms.get(atom)?.seen[host] === undefined), ex.id).toBe(true);
    }
    expect(new Set(offered.map((ex) => ex.id)).size).toBe(offered.length);
    const planned = plan(onTrack(uz, "main"), state, { mode: "review" }, { now: `${today}T09:00:00.000Z`, today, seed: 3, atoms });
    expect(new Set(planned.exercises.map((ex) => ex.id)).size).toBe(planned.exercises.length);
  });
});
