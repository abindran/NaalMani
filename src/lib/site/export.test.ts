import { describe, expect, it } from "vitest";

import {
  ICS_STAMP,
  calendarIcs,
  escapeIcs,
  festivalCalendar,
  foldIcsLine,
  icsSlug,
  nextIsoDate,
} from "./export";

describe("calendar export", () => {
  it("builds a stable ICS file for 2027 festivals and holidays", () => {
    expect(icsSlug("Thai Pongal")).toBe("thai-pongal");
    expect(icsSlug("!!!")).toBe("event");
    expect(escapeIcs("a,b;c\\d\ne")).toBe("a\\,b\\;c\\\\d\\ne");
    expect(foldIcsLine("short")).toBe("short");
    expect(foldIcsLine("x".repeat(80)).startsWith("x".repeat(75))).toBe(true);
    expect(nextIsoDate("2027-01-15")).toBe("2027-01-16");
    expect(nextIsoDate("2027-12-31")).toBe("2028-01-01");
    expect(() => nextIsoDate("15-01-2027")).toThrow(/bad date/);
    const first = festivalCalendar();
    const second = festivalCalendar();
    expect(second).toBe(first);
    expect(first).toContain("BEGIN:VCALENDAR");
    expect(first).toContain(`DTSTAMP:${ICS_STAMP}`);
    expect(first).toContain("SUMMARY:Thai Pongal");
    expect(first.endsWith("END:VCALENDAR\r\n")).toBe(true);
    const custom = calendarIcs([
      { date: "2027-02-01", summary: "B", uid: "b@naalmani.uyil.org" },
      { date: "2027-01-01", summary: "A, one", uid: "a@naalmani.uyil.org" },
    ]);
    expect(custom.indexOf("SUMMARY:A\\, one")).toBeLessThan(
      custom.indexOf("SUMMARY:B"),
    );
  });
});
