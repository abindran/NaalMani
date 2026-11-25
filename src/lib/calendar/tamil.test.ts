import { describe, expect, it } from "vitest";

import { tamilDate, tamilYearIndex } from "./tamil";
import { civilToUtcMillis } from "./time";

const OFFSET = 330;

function at(year: number, month: number, day: number, hour: number): number {
  return civilToUtcMillis(
    { day, hour, minute: 0, month, second: 0, year },
    OFFSET,
  );
}

function sunrise(date: { day: number; month: number; year: number }): number {
  return at(date.year, date.month, date.day, 6);
}

function sunset(date: { day: number; month: number; year: number }): number {
  return at(date.year, date.month, date.day, 18);
}

describe("Tamil year and month", () => {
  it("anchors Prabhava on the Chithirai that falls in 1987", () => {
    expect(tamilYearIndex(1987)).toBe(0);
    expect(tamilYearIndex(1986)).toBe(59);
    expect(tamilYearIndex(2024)).toBe(37);
    expect(tamilYearIndex(2026)).toBe(39);
    expect(tamilYearIndex(2027)).toBe(40);
  });

  it("starts the month on the sunrise date or the civil date", () => {
    const sankrantis = [
      { atMs: at(2026, 4, 14, 3), rashi: 0 },
      { atMs: at(2027, 1, 14, 10), rashi: 9 },
      { atMs: at(2027, 4, 14, 3), rashi: 0 },
      { atMs: at(2028, 1, 14, 10), rashi: 9 },
    ];
    const january = { day: 15, month: 1, year: 2027 };
    const sunriseRule = tamilDate({
      civil: january,
      offsetMinutes: OFFSET,
      rule: "sunrise",
      sankrantis: [...sankrantis].reverse(),
      sunriseMs: sunrise,
      sunsetMs: sunset,
    });
    const civilRule = tamilDate({
      civil: january,
      offsetMinutes: OFFSET,
      rule: "civil-date",
      sankrantis,
      sunriseMs: () => {
        throw new Error("civil-date does not ask for sunrise");
      },
      sunsetMs: () => {
        throw new Error("civil-date does not ask for sunset");
      },
    });
    const sunsetRule = tamilDate({
      civil: january,
      offsetMinutes: OFFSET,
      rule: "sunset",
      sankrantis,
      sunriseMs: () => {
        throw new Error("sunset rule does not ask for sunrise");
      },
      sunsetMs: sunset,
    });
    expect(sunriseRule).toEqual({ day: 1, monthIndex: 9, yearGregorian: 2026 });
    expect(civilRule).toEqual({ day: 2, monthIndex: 9, yearGregorian: 2026 });
    expect(sunsetRule).toEqual({ day: 2, monthIndex: 9, yearGregorian: 2026 });
    expect(
      tamilDate({
        civil: { day: 14, month: 4, year: 2027 },
        offsetMinutes: OFFSET,
        rule: "sunrise",
        sankrantis,
        sunriseMs: sunrise,
        sunsetMs: sunset,
      }).yearGregorian,
    ).toBe(2027);
  });

  it("throws when the sankranti list cannot cover the date", () => {
    expect(() =>
      tamilDate({
        civil: { day: 1, month: 1, year: 2027 },
        offsetMinutes: OFFSET,
        rule: "civil-date",
        sankrantis: [],
        sunriseMs: sunrise,
        sunsetMs: sunset,
      }),
    ).toThrow(/no sankranti/);
    expect(() =>
      tamilDate({
        civil: { day: 15, month: 1, year: 2027 },
        offsetMinutes: OFFSET,
        rule: "civil-date",
        sankrantis: [{ atMs: at(2027, 1, 14, 10), rashi: 9 }],
        sunriseMs: sunrise,
        sunsetMs: sunset,
      }),
    ).toThrow(/Chithirai/);
  });
});
