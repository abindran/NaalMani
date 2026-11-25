import { describe, expect, it } from "vitest";

import {
  CHART_CELLS,
  chartHouses,
  emptyMarks,
  placeMark,
  signIndex,
} from "./chart";
import {
  clock,
  clockRange,
  dayPath,
  localizedPath,
  monthPath,
  yearPath,
} from "./paths";

describe("site paths and chart", () => {
  it("builds Tamil and English paths", () => {
    expect(localizedPath("ta", "/")).toBe("/");
    expect(localizedPath("en", "/")).toBe("/en/");
    expect(dayPath("ta", "2027-01-15")).toBe("/tamil-calendar/2027/01/15/");
    expect(dayPath("en", "2027-01-15")).toBe("/en/tamil-calendar/2027/01/15/");
    expect(monthPath("en", 2027, 1)).toBe("/en/tamil-calendar/2027/01/");
    expect(yearPath("ta", 2027)).toBe("/tamil-calendar/2027/");
    expect(() => localizedPath("ta", "tamil")).toThrow(/path/);
    expect(() => dayPath("ta", "15-01-2027")).toThrow(/bad date/);
    expect(clock("2027-01-15T06:35:06+05:30")).toBe("06:35:06");
    expect(
      clockRange("2027-01-15T10:52:26+05:30", "2027-01-15T12:18:13+05:30"),
    ).toBe("10:52:26–12:18:13");
    expect(() => clock("noon")).toThrow(/instant/);
  });

  it("lays the south-Indian chart out with each sign once", () => {
    const signs = CHART_CELLS.filter((sign) => sign !== null);
    expect(signs).toHaveLength(12);
    expect(new Set(signs).size).toBe(12);
    expect(signIndex(0)).toBe(0);
    expect(signIndex(30)).toBe(1);
    const marks = emptyMarks();
    placeMark(marks, 9, { en: "Su", id: "sun", ta: "சூ" });
    const houses = chartHouses(marks);
    expect(houses).toHaveLength(16);
    expect(houses[8]).toEqual([{ en: "Su", id: "sun", ta: "சூ" }]);
    expect(houses[5]).toEqual([]);
    expect(() => chartHouses([])).toThrow(/12 signs/);
  });
});
