import { describe, expect, it } from "vitest";

import { entryAt } from "./entry";
import {
  AMAVASAI,
  DIRECTIONS,
  HIJRI_MONTHS,
  KARANAS,
  NAKSHATRAS,
  POURNAMI,
  RASHIS,
  TAMIL_MONTHS,
  TAMIL_YEARS,
  THITHI_BASE,
  WEEKDAYS,
  YOGAS,
  directionLabel,
  hijriMonthLabel,
  karanaLabel,
  nakshatraLabel,
  rashiLabel,
  tamilMonthLabel,
  tamilYearLabel,
  thithiLabel,
  weekdayLabel,
  yogaLabel,
} from "./names";

function unique(names: readonly { name: string }[]): boolean {
  return new Set(names.map((item) => item.name)).size === names.length;
}

describe("name tables", () => {
  it("has the traditional counts and unique ids", () => {
    expect(THITHI_BASE).toHaveLength(14);
    expect(NAKSHATRAS).toHaveLength(27);
    expect(YOGAS).toHaveLength(27);
    expect(KARANAS).toHaveLength(11);
    expect(RASHIS).toHaveLength(12);
    expect(TAMIL_MONTHS).toHaveLength(12);
    expect(TAMIL_YEARS).toHaveLength(60);
    expect(WEEKDAYS).toHaveLength(7);
    expect(HIJRI_MONTHS).toHaveLength(12);
    expect(unique(NAKSHATRAS)).toBe(true);
    expect(unique(TAMIL_YEARS)).toBe(true);
    expect(entryAt(TAMIL_YEARS, 37).name).toBe("krodhi");
    expect(entryAt(TAMIL_YEARS, 39).name).toBe("parabhava");
    expect(entryAt(TAMIL_YEARS, 40).name).toBe("plavanga");
    expect(entryAt(NAKSHATRAS, 2).name).toBe("karthigai");
    expect(entryAt(TAMIL_MONTHS, 7).name).toBe("karthigai");
  });

  it("numbers thithi, nakshatra, and the year cycle", () => {
    expect(thithiLabel(0)).toMatchObject({
      name: "pratamai",
      number: 1,
      paksha: "shukla",
    });
    expect(thithiLabel(14)).toMatchObject({
      ...POURNAMI,
      number: 15,
      paksha: "shukla",
    });
    expect(thithiLabel(15)).toMatchObject({
      name: "pratamai",
      number: 1,
      paksha: "krishna",
    });
    expect(thithiLabel(29)).toMatchObject({
      ...AMAVASAI,
      number: 15,
      paksha: "krishna",
    });
    expect(nakshatraLabel(0).number).toBe(1);
    expect(nakshatraLabel(26).name).toBe("revathi");
    expect(yogaLabel(0).number).toBe(1);
    expect(rashiLabel(0).name).toBe("mesham");
    expect(tamilMonthLabel(9).name).toBe("thai");
    expect(tamilYearLabel(0).name).toBe("prabhava");
    expect(tamilYearLabel(59).name).toBe("akshaya");
    expect(weekdayLabel(5)).toMatchObject({ name: "friday", number: 5 });
    expect(hijriMonthLabel(8).name).toBe("shaban");
    expect(karanaLabel("vishti").nameTa).toBe("விஷ்டி");
    expect(directionLabel("east")).toBe(DIRECTIONS.east);
    expect(directionLabel("west")).toBe(DIRECTIONS.west);
    expect(directionLabel("north")).toBe(DIRECTIONS.north);
    expect(directionLabel("south")).toBe(DIRECTIONS.south);
  });

  it("rejects indexes outside a table", () => {
    expect(() => thithiLabel(-1)).toThrow(/0 to 29/);
    expect(() => thithiLabel(30)).toThrow(/0 to 29/);
    expect(() => thithiLabel(1.5)).toThrow(/0 to 29/);
    expect(() => nakshatraLabel(-1)).toThrow(/0 to 26/);
    expect(() => nakshatraLabel(27)).toThrow(/0 to 26/);
    expect(() => nakshatraLabel(1.2)).toThrow(/0 to 26/);
    expect(() => yogaLabel(-1)).toThrow(/0 to 26/);
    expect(() => yogaLabel(27)).toThrow(/0 to 26/);
    expect(() => yogaLabel(0.5)).toThrow(/0 to 26/);
    expect(() => rashiLabel(-1)).toThrow(/0 to 11/);
    expect(() => rashiLabel(12)).toThrow(/0 to 11/);
    expect(() => rashiLabel(1.5)).toThrow(/0 to 11/);
    expect(() => tamilMonthLabel(-1)).toThrow(/0 to 11/);
    expect(() => tamilMonthLabel(12)).toThrow(/0 to 11/);
    expect(() => tamilMonthLabel(1.5)).toThrow(/0 to 11/);
    expect(() => tamilYearLabel(-1)).toThrow(/0 to 59/);
    expect(() => tamilYearLabel(60)).toThrow(/0 to 59/);
    expect(() => tamilYearLabel(1.5)).toThrow(/0 to 59/);
    expect(() => weekdayLabel(-1)).toThrow(/0 to 6/);
    expect(() => weekdayLabel(7)).toThrow(/0 to 6/);
    expect(() => weekdayLabel(1.5)).toThrow(/0 to 6/);
    expect(() => hijriMonthLabel(0)).toThrow(/1 to 12/);
    expect(() => hijriMonthLabel(13)).toThrow(/1 to 12/);
    expect(() => hijriMonthLabel(1.5)).toThrow(/1 to 12/);
    expect(() => karanaLabel("missing")).toThrow(/unknown karana/);
  });
});
