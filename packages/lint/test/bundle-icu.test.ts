import { describe, expect, it } from "vitest";
import { withCommittedDigest } from "../src/bundle-icu.ts";

const [ci, here] = ["a".repeat(64), "b".repeat(64)];
const golden = (digest: string, extra = ""): string => `[{"n": 1, "bundle": "${digest}"${extra}}, {"n": 2, "bundle": "${digest}"}]`;

describe("a golden rewritten off CI's ICU (#673)", () => {
  it("keeps the committed digest everywhere", () => {
    expect(withCommittedDigest(golden(ci), golden(here))).toBe(golden(ci));
  });
  it("keeps every other change", () => {
    expect(withCommittedDigest(golden(ci), golden(here, ', "new": true'))).toBe(golden(ci, ', "new": true'));
  });
  it("leaves a golden that names no digest as rewritten", () => {
    expect(withCommittedDigest('{"n": 1}', '{"n": 2}')).toBe('{"n": 2}');
  });
});
