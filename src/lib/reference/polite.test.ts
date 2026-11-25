import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { gapMilliseconds, mustStop, robotsAllows } from "./polite";

const snapshots = fileURLToPath(
  new URL("../../../data/reference/snapshots/", import.meta.url),
);

describe("polite collection", () => {
  it("spaces requests by 3 to 5 seconds without a random source", () => {
    expect(() => gapMilliseconds(-1)).toThrow(/non-negative/);
    expect(() => gapMilliseconds(1.5)).toThrow(/non-negative/);
    const gaps = Array.from({ length: 40 }, (_unused, index) =>
      gapMilliseconds(index),
    );
    for (const gap of gaps) {
      expect(gap).toBeGreaterThanOrEqual(3_000);
      expect(gap).toBeLessThanOrEqual(5_000);
    }
    expect(new Set(gaps).size).toBeGreaterThan(1);
    expect(gapMilliseconds(0)).toBe(gapMilliseconds(0));
  });

  it("stops on 403 and 429 and allows the saved robots files", () => {
    expect(mustStop(403)).toBe(true);
    expect(mustStop(429)).toBe(true);
    expect(mustStop(200)).toBe(false);
    const primary = readFileSync(
      `${snapshots}tamildailycalendar-robots.txt`,
      "utf8",
    );
    const second = readFileSync(
      `${snapshots}dailycalendartamil-robots.txt`,
      "utf8",
    );
    expect(robotsAllows(primary, "/tamil_daily_calendar.php")).toBe(true);
    expect(robotsAllows(second, "/tamil-calendar-2027/")).toBe(true);
    expect(robotsAllows(second, "/photos//1000")).toBe(false);
    expect(robotsAllows("User-agent: Other\nDisallow: /\n", "/a")).toBe(true);
    expect(robotsAllows("not a rule\n", "/a")).toBe(true);
    expect(() => robotsAllows("User-agent: *\n", "relative")).toThrow(/path/);
  });
});
