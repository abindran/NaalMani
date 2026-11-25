import { describe, expect, it } from "vitest";

import {
  fixedFromGregorian,
  fixedFromIslamic,
  gregorianFromFixed,
  gregorianToHijri,
  isGregorianLeapYear,
  isTabularIslamicLeapYear,
  islamicFromFixed,
  TABULAR_ISLAMIC_EPOCH_RD,
} from "./hijri";

describe("tabular Islamic calendar", () => {
  it("anchors 1 Muharram 1 AH on 19 July 622 Gregorian", () => {
    expect(gregorianFromFixed(TABULAR_ISLAMIC_EPOCH_RD)).toEqual({
      day: 19,
      month: 7,
      year: 622,
    });
    expect(islamicFromFixed(TABULAR_ISLAMIC_EPOCH_RD)).toEqual({
      day: 1,
      month: 1,
      year: 1,
    });
    expect(fixedFromIslamic({ day: 1, month: 1, year: 1 })).toBe(
      TABULAR_ISLAMIC_EPOCH_RD,
    );
  });

  it("converts 15 January 2027 to 6 Shaban 1448", () => {
    expect(gregorianToHijri({ day: 15, month: 1, year: 2027 })).toEqual({
      day: 6,
      month: 8,
      year: 1448,
    });
  });

  it("round-trips Gregorian and Islamic dates used by the engine", () => {
    const samples = [
      { day: 1, month: 1, year: 1 },
      { day: 29, month: 2, year: 2024 },
      { day: 1, month: 3, year: 1900 },
      { day: 1, month: 3, year: 2000 },
      { day: 31, month: 12, year: 2027 },
      { day: 15, month: 1, year: 2027 },
    ];
    for (const date of samples) {
      expect(gregorianFromFixed(fixedFromGregorian(date))).toEqual(date);
    }
    expect(isGregorianLeapYear(2024)).toBe(true);
    expect(isGregorianLeapYear(2000)).toBe(true);
    expect(isGregorianLeapYear(1900)).toBe(false);
    expect(isGregorianLeapYear(2027)).toBe(false);
    expect(isTabularIslamicLeapYear(2)).toBe(true);
    expect(isTabularIslamicLeapYear(1)).toBe(false);
    expect(isTabularIslamicLeapYear(29)).toBe(true);
    expect(isTabularIslamicLeapYear(30)).toBe(false);
  });

  it("rejects dates outside the supported range", () => {
    expect(() => fixedFromGregorian({ day: 1, month: 0, year: 2027 })).toThrow(
      /month/,
    );
    expect(() => fixedFromGregorian({ day: 1, month: 13, year: 2027 })).toThrow(
      /month/,
    );
    expect(() =>
      fixedFromGregorian({ day: 1, month: 1.5, year: 2027 }),
    ).toThrow(/month/);
    expect(() => gregorianFromFixed(0)).toThrow(/positive integer/);
    expect(() => gregorianFromFixed(1.5)).toThrow(/positive integer/);
    const after = fixedFromGregorian({ day: 31, month: 12, year: 9999 }) + 1;
    expect(() => gregorianFromFixed(after)).toThrow(/after year 9999/);
    expect(() => islamicFromFixed(TABULAR_ISLAMIC_EPOCH_RD - 1)).toThrow(
      /before/,
    );
    expect(() => islamicFromFixed(1.2)).toThrow(/before/);
    expect(() => isTabularIslamicLeapYear(0)).toThrow(/positive integer/);
    expect(() => isTabularIslamicLeapYear(1.5)).toThrow(/positive integer/);
    expect(() => fixedFromIslamic({ day: 1, month: 0, year: 1 })).toThrow(
      /month/,
    );
    expect(() => fixedFromIslamic({ day: 1, month: 13, year: 1 })).toThrow(
      /month/,
    );
    expect(() => fixedFromIslamic({ day: 1, month: 1.5, year: 1 })).toThrow(
      /month/,
    );
    expect(() => fixedFromIslamic({ day: 1, month: 1, year: 0 })).toThrow(
      /year/,
    );
    expect(() => fixedFromIslamic({ day: 1, month: 1, year: 1.5 })).toThrow(
      /year/,
    );
  });
});
