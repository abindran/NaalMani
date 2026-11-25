import { entryAt } from "../calendar/entry";

const GAP_START_MS = 3_000;
const GAP_SPAN_MS = 2_001;
const GAP_STEP = 487;

export const COLLECTOR_USER_AGENT =
  "NaalmaniCollector/1.0 (https://naalmani.uyil.org; accuracy check; contact: owner@uyil.org)";

export function gapMilliseconds(index: number): number {
  if (!Number.isInteger(index) || index < 0) {
    throw new Error("request index must be a non-negative integer");
  }
  return GAP_START_MS + ((index * GAP_STEP) % GAP_SPAN_MS);
}

export function mustStop(status: number): boolean {
  return status === 403 || status === 429;
}

function escapeRegex(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function ruleMatches(rule: string, path: string): boolean {
  const anchored = rule.endsWith("$");
  const source = anchored ? rule.slice(0, -1) : rule;
  const pattern = source.split("*").map(escapeRegex).join(".*");
  return new RegExp(`^${pattern}${anchored ? "$" : ""}`).test(path);
}

export function robotsAllows(body: string, path: string): boolean {
  if (!path.startsWith("/")) {
    throw new Error("robots path must start with /");
  }
  let applies = false;
  const disallows: string[] = [];
  for (const raw of body.split(/\r?\n/)) {
    const line = entryAt(raw.split("#"), 0).trim();
    if (line.length === 0) {
      continue;
    }
    const separator = line.indexOf(":");
    if (separator < 0) {
      continue;
    }
    const key = line.slice(0, separator).trim().toLowerCase();
    const value = line.slice(separator + 1).trim();
    if (key === "user-agent") {
      applies = value === "*";
    } else if (applies && key === "disallow" && value.length > 0) {
      disallows.push(value);
    }
  }
  return !disallows.some((rule) => ruleMatches(rule, path));
}
