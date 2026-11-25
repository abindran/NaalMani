import { describe, expect, it } from "vitest";

import {
  addCivilDays,
  civilDaysFromUntil,
  civilToUtcMillis,
  daysBetween,
  formatDegrees,
  formatInstant,
  formatIsoDate,
  formatOffset,
  julianDayToUtcMillis,
  offsetMinutes,
  utcMillisToCivil,
  utcMillisToJulianDay,
  weekdayIndex,
} from "./time";

describe("zone offsets", () => {
  it("uses the fixed offsets of the five supported zones", () => {
    expect(offsetMinutes("Asia/Kolkata")).toBe(330);
    expect(offsetMinutes("Asia/Colombo")).toBe(330);
    expect(offsetMinutes("Asia/Singapore")).toBe(480);
    expect(offsetMinutes("Asia/Kuala_Lumpur")).toBe(480);
    expect(offsetMinutes("Asia/Dubai")).toBe(240);
  });
});

describe("civil time and Julian day", () => {
  it("round-trips 2027-01-15 06:30 IST through UTC and Julian day", () => {
    const utc = civilToUtcMillis(
      { day: 15, hour: 6, minute: 30, month: 1, second: 0, year: 2027 },
      330,
    );
    expect(utc).toBe(Date.UTC(2027, 0, 15, 1, 0, 0));
    expect(utcMillisToCivil(utc, 330)).toEqual({
      day: 15,
      hour: 6,
      minute: 30,
      month: 1,
      second: 0,
      year: 2027,
    });
    expect(utcMillisToJulianDay(utc)).toBeCloseTo(2461420.5416666665, 8);
    expect(
      Math.abs(julianDayToUtcMillis(utcMillisToJulianDay(utc)) - utc),
    ).toBeLessThan(0.5);
    expect(utcMillisToJulianDay(Date.UTC(2000, 0, 1, 12, 0, 0))).toBe(2451545);
  });

  it("formats instants and coordinates without a host locale", () => {
    const utc = Date.UTC(2027, 0, 15, 1, 0, 0);
    expect(formatInstant(utc, 330)).toBe("2027-01-15T06:30:00+05:30");
    expect(formatInstant(utc + 400, 330)).toBe("2027-01-15T06:30:00+05:30");
    expect(formatInstant(utc, -90)).toBe("2027-01-14T23:30:00-01:30");
    expect(formatOffset(480)).toBe("+08:00");
    expect(formatIsoDate({ day: 5, month: 4, year: 999 })).toBe("0999-04-05");
    expect(formatDegrees(13.0827)).toBe("13.0827");
    expect(formatDegrees(78.146)).toBe("78.1460");
  });

  it("rejects bad offsets, coordinates, and instants", () => {
    expect(() => formatOffset(5.5)).toThrow(/whole number/);
    expect(() => formatDegrees(Number.NaN)).toThrow(/not finite/);
    expect(() => utcMillisToCivil(Number.NaN, 0)).toThrow(/not finite/);
    expect(() => utcMillisToCivil(0, Number.POSITIVE_INFINITY)).toThrow(
      /not finite/,
    );
    expect(() => utcMillisToCivil(1e20, 0)).toThrow(/not a civil time/);
  });
});

describe("civil dates", () => {
  it("steps across months and a leap day", () => {
    expect(addCivilDays({ day: 31, month: 1, year: 2027 }, 1)).toEqual({
      day: 1,
      month: 2,
      year: 2027,
    });
    expect(addCivilDays({ day: 28, month: 2, year: 2024 }, 1)).toEqual({
      day: 29,
      month: 2,
      year: 2024,
    });
    expect(
      daysBetween(
        { day: 15, month: 1, year: 2027 },
        { day: 16, month: 1, year: 2027 },
      ),
    ).toBe(1);
    expect(() => addCivilDays({ day: 1, month: 1, year: 2027 }, 1.5)).toThrow(
      /integer/,
    );
  });

  it("lists a half-open range and the weekday of 15 January 2027", () => {
    const days = civilDaysFromUntil(
      { day: 30, month: 12, year: 2026 },
      { day: 2, month: 1, year: 2027 },
    );
    expect(days).toEqual([
      { day: 30, month: 12, year: 2026 },
      { day: 31, month: 12, year: 2026 },
      { day: 1, month: 1, year: 2027 },
    ]);
    expect(
      civilDaysFromUntil(
        { day: 2, month: 1, year: 2027 },
        { day: 2, month: 1, year: 2027 },
      ),
    ).toEqual([]);
    expect(weekdayIndex({ day: 1, month: 1, year: 2027 })).toBe(5);
    expect(weekdayIndex({ day: 15, month: 1, year: 2027 })).toBe(5);
  });

  it("keeps a fixed offset through 2027 in every supported zone", () => {
    const zones = [
      ["Asia/Kolkata", 330],
      ["Asia/Colombo", 330],
      ["Asia/Singapore", 480],
      ["Asia/Kuala_Lumpur", 480],
      ["Asia/Dubai", 240],
    ] as const;
    const days = civilDaysFromUntil(
      { day: 1, month: 1, year: 2027 },
      { day: 1, month: 1, year: 2028 },
    );
    for (const [zone, expected] of zones) {
      for (const date of days) {
        for (const hour of [0, 6, 12, 18]) {
          const utc = Date.UTC(date.year, date.month - 1, date.day, hour, 0, 0);
          const parts = new Intl.DateTimeFormat("en-US", {
            hour: "2-digit",
            hourCycle: "h23",
            timeZone: zone,
            timeZoneName: "longOffset",
          }).formatToParts(new Date(utc));
          const text = parts.find(
            (part) => part.type === "timeZoneName",
          )?.value;
          expect(text).toBeDefined();
          const match = /^GMT([+-])(\d{2}):(\d{2})$/.exec(text ?? "");
          expect(match).not.toBeNull();
          const sign = match?.[1] === "-" ? -1 : 1;
          const hours = Number(match?.[2]);
          const minutes = Number(match?.[3]);
          expect(sign * (hours * 60 + minutes)).toBe(expected);
          expect(offsetMinutes(zone)).toBe(expected);
        }
      }
    }
  });
});
