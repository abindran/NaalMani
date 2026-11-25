import { describe, expect, it } from "vitest";

import { compactDay } from "./compact";
import {
  chennaiYear,
  dayByDate,
  loadCities,
  loadFestivals,
  loadGowriNeram,
  loadHolidays,
  loadMuhurtham,
  loadNallaNeram,
  loadParigaram,
  loadRasiPalan,
  monthDates,
  neighbours,
  observedDates,
  requireDay,
  routeCount,
  searchDocs,
  sitePathnames,
  weekdayNeram,
} from "./content";

describe("site content", () => {
  it("reads Chennai, the manual files, and the year edges", () => {
    expect(chennaiYear().days).toHaveLength(365);
    expect(chennaiYear().cityId).toBe("chennai");
    expect(dayByDate("2027-01-15").tamil.day).toBe(1);
    expect(() => dayByDate("2026-01-01")).toThrow(/no Chennai/);
    expect(neighbours("2027-01-01")).toEqual({
      next: "2027-01-02",
      previous: null,
    });
    expect(neighbours("2027-12-31")).toEqual({
      next: null,
      previous: "2027-12-30",
    });
    expect(neighbours("2027-01-15").previous).toBe("2027-01-14");
    expect(() => neighbours("2026-01-01")).toThrow(/no Chennai/);
    expect(monthDates(1)).toHaveLength(31);
    expect(loadFestivals().festivals).toHaveLength(40);
    expect(loadHolidays().holidays).toHaveLength(23);
    expect(loadRasiPalan().periods).toHaveLength(2);
    expect(loadMuhurtham().dates.length).toBeGreaterThan(70);
    expect(loadCities()).toHaveLength(16);
    expect(loadNallaNeram().weekdays).toHaveLength(7);
    expect(loadGowriNeram().weekdays).toHaveLength(7);
    expect(loadParigaram().weekdays).toHaveLength(7);
    expect(
      weekdayNeram(
        [
          {
            evening: { end: "17:30", start: "16:30" },
            morning: { end: "08:30", start: "07:30" },
            weekday: "sunday",
          },
        ],
        "sunday",
      ),
    ).toEqual({ evening: "16:30:00–17:30:00", morning: "07:30:00–08:30:00" });
    expect(observedDates("amavasai")).toHaveLength(13);
    expect(routeCount()).toBeLessThan(2000);
    expect(routeCount()).toBe(790);
    expect(sitePathnames()).toContain("/about/");
    expect(sitePathnames()).toContain("/en/about/");
    expect(searchDocs("en").some((item) => item.title === "Thai Pongal")).toBe(
      true,
    );
    expect(
      searchDocs("ta").some(
        (item) => item.href === "/tamil-calendar/2027/01/15/",
      ),
    ).toBe(true);
    expect(requireDay("2027-04-14").tamil.month.name).toBe("chithirai");
    expect(() => requireDay("2026-05-01")).toThrow(/outside/);
    const blank = weekdayNeram(
      [{ evening: null, morning: null, weekday: "thursday" }],
      "thursday",
    );
    expect(blank).toEqual({ evening: null, morning: null });
    expect(() => weekdayNeram([], "sunday")).toThrow(/neram/);
  });

  it("compacts a day for the city picker", () => {
    const day = dayByDate("2027-01-15");
    const compact = compactDay(day);
    expect(compact.sunrise).toBe("06:35:06");
    expect(compact.tamilMonthTa).toBe("தை");
    expect(compact.ekadashiEn).toBe("No");
    const ekadashi = compactDay(dayByDate("2027-01-19"));
    expect(ekadashi.ekadashiTa).toBe("ஆம்");
  });
});
