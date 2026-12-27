/**
 * CI builds bundles on ubuntu-24.04, whose libicu-dev is ICU 74 (.github/actions/bundles). PyICU's RBNF output enters
 * fa's number drills, so a bundle built against another ICU (Homebrew's on macOS, a newer cloud container's) has another
 * digest, and core's goldens, which pin fa's, can only fail there (#522) and must not be rewritten from there (#673).
 */
import { execFileSync } from "node:child_process";
import { join } from "node:path";

export const CI_ICU_MAJOR = "74";

/** The major version of the ICU the pipeline builds bundles with here, "none" where PyICU is not installed. */
export const icuMajorOf = (root: string): string => {
  try {
    return execFileSync("uv", ["run", "--frozen", "python", "-c", "import icu; print(icu.ICU_VERSION.split('.')[0])"], { cwd: join(root, "pipeline"), encoding: "utf8" }).trim();
  } catch {
    return "none";
  }
};

const DIGEST = /("bundle": ")[0-9a-f]{64}(")/gu;

/** A golden file as rewritten here, naming the bundle digest the committed one names: only CI's ICU can give a new one. */
export const withCommittedDigest = (committed: string, rewritten: string): string => {
  const digest = /"bundle": "([0-9a-f]{64})"/u.exec(committed)?.[1];
  return digest === undefined ? rewritten : rewritten.replace(DIGEST, `$1${digest}$2`);
};
