/**
 * Rewrites everything derived from course and lexicon content that a test or a reviewer pins (#404), so that
 * updating it is a content PR's last step, one command, with the diff read in the PR:
 *
 * - the compiler's lint fixtures, which copy rules and lexemes from the lexicons (make_lint_fixtures.py, #566):
 *   pipeline/tests/fixtures/lints;
 * - core's golden files (UPDATE_GOLDEN=1 over the tests that keep them).
 *
 * Run from the repository root: `pnpm regen`. It lists what moved; read every change before committing it. The vectors and
 * tables written from a language's rules are Katantra's (ADR 0194: `npm run notes <lang>` in its checkout).
 *
 * A golden names the digest of fa's bundle, which only CI's ICU gives (#522): with another, regen keeps the digest as
 * committed and says so; where fa's bundle did change, CI's failing test shows the digest to write (#673).
 *
 * Not here, on purpose: tests/test_courses.py `EXPECTED_WARNINGS`, each entry with the reason it is let through
 * (a new warning is a finding, never a pin to rewrite), and visual baselines (only from the pinned image).
 */
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { CI_ICU_MAJOR, icuMajorOf, withCommittedDigest } from "../../lint/src/bundle-icu.ts";

const CORE = resolve(import.meta.dirname, "..");
const ROOT = resolve(CORE, "../..");

/** Core's tests that keep golden files (`UPDATE_GOLDEN=1` rewrites them). */
const GOLDEN_TESTS = ["test/learner.test.ts"];

console.log("regen: make_lint_fixtures.py");
execFileSync("uv", ["run", "--frozen", "python", "tests/fixtures/make_lint_fixtures.py"], { cwd: resolve(ROOT, "pipeline"), stdio: "inherit" });
console.log(`regen: UPDATE_GOLDEN=1 vitest run ${GOLDEN_TESTS.join(" ")}`);
execFileSync("pnpm", ["exec", "vitest", "run", ...GOLDEN_TESTS], { cwd: CORE, stdio: "inherit", env: { ...process.env, UPDATE_GOLDEN: "1" } });

const icu = icuMajorOf(ROOT);
if (icu !== CI_ICU_MAJOR) {
  const git = (...args: string[]): string => execFileSync("git", args, { cwd: ROOT, encoding: "utf8" });
  const kept = git("diff", "--name-only", "HEAD", "--", "packages/core/test/golden/*.json").split("\n").filter((f) => f !== "").filter((file) => {
    const path = resolve(ROOT, file);
    const rewritten = readFileSync(path, "utf8");
    const golden = withCommittedDigest(git("show", `HEAD:${file}`), rewritten);
    if (golden === rewritten) return false;
    writeFileSync(path, golden);
    return true;
  });
  if (kept.length > 0) console.log(`regen: ICU ${icu} here, CI builds with ICU ${CI_ICU_MAJOR} (#522): kept the committed bundle digest in ${kept.join(", ")}. If CI's test/learner.test.ts fails on it, write the digest its log shows.`);
}

const moved = execFileSync("git", ["status", "--short", "--", "packages/core/test/golden", "pipeline/tests/fixtures/lints"], { cwd: ROOT, encoding: "utf8" });
console.log(moved === "" ? "regen: nothing moved." : `regen: moved (read every change before committing it):\n${moved}`);
