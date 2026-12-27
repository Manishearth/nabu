/**
 * A memory for each atom of a rule (ADR 0172 §2, step 5): two words never seen with it establish it, on two dates; a
 * word already seen only keeps it; a miss is pinned on the ending it misses. On chg's own gates, which ask an ending
 * on a word the lessons never write it on.
 */
import type { AnswerSubmitted, LearnerEvent } from "@nabu/schema";
import { describe, expect, it } from "vitest";
import { atomEstablished, atomKnown, recallOf, replayAtoms } from "../src/learner/index.ts";
import { gateSentences, makeGate, targetLexeme, type GateProduce } from "../src/lesson/index.ts";
import { eventFactory, loadCourse } from "./learner-fixtures.ts";

const chg = loadCourse("chg", "chg-Arab/standard");

/** An allomorph with production gates on two words, and those gates' cards. */
const found = (() => {
  const byTarget = new Map<string, Map<string, GateProduce>>();
  for (const { sentence } of gateSentences(chg))
    for (const test of sentence.tests ?? []) {
      if (test.kind !== "allomorph" || test.host === undefined) continue;
      const lexeme = targetLexeme(test.target);
      const alike = (sentence.atoms ?? []).filter((a) => targetLexeme(a.atom) === lexeme && a.atom.includes("|"));
      const card = makeGate(chg, sentence, test, "production");
      if (alike.length !== 1 || card?.template !== "gate-produce") continue;
      const hosts = byTarget.get(test.target) ?? new Map<string, GateProduce>();
      byTarget.set(test.target, hosts.set(test.host, card));
    }
  const [target, hosts] = [...byTarget].find(([, h]) => h.size >= 2) ?? [];
  if (target === undefined || hosts === undefined) throw new Error("no allomorph with two production gates");
  return { target, cards: [...hosts] };
})();
const [[hostA, a], [hostB, b]] = found.cards as [[string, GateProduce], [string, GateProduce]];

/** Each card on its own day, right or wrong, as the player logs it. */
const log = (steps: readonly (readonly [string, GateProduce, boolean, Partial<AnswerSubmitted>?])[]): LearnerEvent[] => {
  const make = eventFactory(chg, "test");
  return steps.flatMap(([day, card, right, over]) => {
    make.at(`${day}T09:00:00.000Z`);
    make.session();
    const presented = make.presented(card);
    make.at(`${day}T09:01:00.000Z`);
    return [presented, { ...make.answer(card, right, 1), ...over } as LearnerEvent];
  });
};
const memoryOf = (events: readonly LearnerEvent[]) => replayAtoms(chg, events).get(found.target);

describe("a rule's atom", () => {
  it("is shown by one new word and established by two, on two dates", () => {
    const one = memoryOf(log([["2026-01-01", a, true]]));
    expect(Object.keys(one?.shown ?? {})).toEqual([hostA]);
    expect(atomEstablished(one)).toBe(false);
    const two = memoryOf(log([["2026-01-01", a, true], ["2026-01-02", b, true]]));
    expect(two?.shown).toEqual({ [hostA]: "2026-01-01", [hostB]: "2026-01-02" });
    expect(atomEstablished(two)).toBe(true);
    expect(atomKnown(two, "2026-01-02T10:00:00.000Z")).toBe(true);
    expect(atomKnown(two, "2028-01-02T10:00:00.000Z")).toBe(false);
  });

  it("is not established by two words on one date", () => {
    expect(atomEstablished(memoryOf(log([["2026-01-01", a, true], ["2026-01-01", b, true]])))).toBe(false);
  });

  it("is not shown by a word seen with it, which reviews it once it is established", () => {
    const again = memoryOf(log([["2026-01-01", a, true], ["2026-01-02", a, true]]));
    expect(again?.shown).toEqual({ [hostA]: "2026-01-01" });
    expect(again?.card).toEqual(memoryOf(log([["2026-01-01", a, true]]))?.card);
    const established = log([["2026-01-01", a, true], ["2026-01-02", b, true]]);
    const kept = memoryOf(log([["2026-01-01", a, true], ["2026-01-02", b, true], ["2026-01-09", a, true]]));
    expect(kept?.card?.reps).toBe((memoryOf(established)?.card?.reps ?? 0) + 1);
  });

  it("is not shown by a hinted answer, a retry or a pair from a log that names no displays", () => {
    const day = (over: Partial<AnswerSubmitted>) => Object.keys(memoryOf(log([["2026-01-01", a, true, over]]))?.shown ?? {});
    expect(day({ input: { method: "text", latencyMs: 4000, hinted: true } })).toEqual([]);
    expect(day({ attempt: 2 })).toEqual([]);
    const old = log([["2026-01-01", a, true]]).map((e) => (e.type === "exercise_presented" ? (({ displayed: _, ...rest }) => rest)(e) : e)) as LearnerEvent[];
    expect(memoryOf(old)?.shown).toEqual({});
  });

  it("was not met by its word shown without it, and was where both were shown", () => {
    // An agglutinating word's own form says nothing of its endings: they are lexemes logged beside it.
    const read = (...lexemes: readonly string[]): LearnerEvent => {
      const answered = log([["2026-01-01", a, true]]).at(-1) as AnswerSubmitted;
      return { ...answered, id: "00000000-0000-7000-8000-000000000000", type: "story_line_read", story: "st.test", line: "1", clientTime: "2025-12-31T09:00:00.000Z", localDate: "2025-12-31", displayed: lexemes.map((lexeme) => ({ lexeme })) } as unknown as LearnerEvent;
    };
    const events = log([["2026-01-01", a, true]]);
    expect(Object.keys(memoryOf([read(hostA), ...events])?.shown ?? {})).toEqual([hostA]);
    expect(memoryOf([read(hostA, targetLexeme(found.target) as string), ...events])?.shown).toEqual({});
  });

  it("fades by a miss of its ending, and a miss with nothing to forget says nothing", () => {
    expect(memoryOf(log([["2026-01-01", a, false]]))?.card).toBeUndefined();
    const events = log([["2026-01-01", a, true], ["2026-01-02", b, true], ["2026-01-09", a, false]]);
    const after = memoryOf(events);
    expect(after?.card?.lapses).toBeGreaterThan(0);
    const before = memoryOf(events.slice(0, 4));
    const later = "2026-01-20T09:00:00.000Z";
    if (after?.card === undefined || before?.card === undefined) throw new Error("no card");
    expect(recallOf(after.card, later)).toBeLessThan(recallOf(before.card, later));
  });

  it("starts over with the course", () => {
    const events = log([["2026-01-01", a, true]]);
    const last = events.at(-1) as AnswerSubmitted;
    const reset = { ...last, id: "ffffffff-ffff-7fff-bfff-ffffffffffff", type: "progress_reset", clientTime: "2026-01-02T09:00:00.000Z", localDate: "2026-01-02" } as unknown as LearnerEvent;
    expect(replayAtoms(chg, [...events, reset]).size).toBe(0);
  });

  it("is the same whatever the log's order and repeats", () => {
    const events = log([["2026-01-01", a, true], ["2026-01-02", b, true], ["2026-01-09", a, false]]);
    expect(replayAtoms(chg, [...events].reverse().concat(events))).toEqual(replayAtoms(chg, events));
  });
});
