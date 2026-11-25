import { join } from "node:path";

import { entryAt } from "../calendar/entry";

import { assertSupportedYear } from "./generate";

export const COMPUTE_USAGE = `pnpm compute --year 2027 --city chennai
pnpm compute --year 2027 --city all
`;

export interface ComputeRun {
  cityId: string;
  kind: "run";
  outDirectory: string;
  year: number;
}

export type ComputeRequest = ComputeRun | { kind: "help" };

function readToken(
  argv: readonly string[],
  index: number,
  flag: string,
): string {
  const value = argv[index + 1];
  if (value === undefined || value.startsWith("--")) {
    throw new Error(`${flag} needs a value`);
  }
  return value;
}

export function parseComputeArgs(
  argv: readonly string[],
  cwd: string,
): ComputeRequest {
  if (argv.length === 1 && argv[0] === "--help") {
    return { kind: "help" };
  }
  let year: number | undefined;
  let cityId: string | undefined;
  let outDirectory = join(cwd, "data", "2027");
  for (let index = 0; index < argv.length; index += 1) {
    const token = entryAt(argv, index);
    if (token === "--year") {
      const text = readToken(argv, index, "--year");
      if (!/^\d+$/.test(text)) {
        throw new Error("--year needs an integer");
      }
      year = Number(text);
      index += 1;
    } else if (token === "--city") {
      cityId = readToken(argv, index, "--city");
      index += 1;
    } else if (token === "--out") {
      outDirectory = readToken(argv, index, "--out");
      index += 1;
    } else {
      throw new Error(`unknown argument ${token}`);
    }
  }
  if (year === undefined) {
    throw new Error("pass --year 2027");
  }
  assertSupportedYear(year);
  if (cityId === undefined || cityId.length === 0) {
    throw new Error("pass --city <id> or --city all");
  }
  return { cityId, kind: "run", outDirectory, year };
}

export function errorText(error: unknown): string {
  if (error instanceof Error) {
    return error.message;
  }
  return "compute failed";
}
