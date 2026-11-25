import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { parseNeramFile } from "../schema/manual";

import {
  buildManual,
  countTextDifferences,
  flagText,
  sameTamilDay,
} from "./build";
import { festivalLabel, holidayLabel } from "./labels";
import {
  parseFestivalNames,
  parseHolidayNames,
  parseMuhurthamEntries,
  parseRasiText,
  rasiId,
} from "./parse";

const root = fileURLToPath(new URL("../../../", import.meta.url));

describe("manual data", () => {
  it("matches the committed files", () => {
    const built = buildManual(root);
    for (const [path, body] of Object.entries(built)) {
      expect(readFileSync(`${root}${path}`, "utf8")).toBe(body);
    }
    expect(built["docs/manual/coverage-2027.md"]).toContain(
      "Tamil day numbers that differ from Chennai: 0",
    );
    expect(built["data/manual/nalla-neram.json"]).toContain('"evening": null');
  });

  it("rejects pages that do not contain the expected rows", () => {
    expect(() => parseFestivalNames("<table></table>")).toThrow(/no dated/);
    expect(
      parseFestivalNames(
        "<tr><td></td></tr><tr><td>14 Jan 2027</td></tr><tr><td>Note<br/>ignored</td></tr><tr><td>15 Jan 2027<br/>தைப் பொங்கல்</td><td>extra</td></tr><tr><td>16 January 2027<br/>மாட்டுப் பொங்கல்</td></tr>",
      ),
    ).toEqual([{ date: "2027-01-16", name: "மாட்டுப் பொங்கல்" }]);
    expect(() => parseHolidayNames("<p>none</p>")).toThrow(/not found/);
    expect(() =>
      parseHolidayNames(
        '<table id="tablepress-jan_holiday"><tr><td>Soon</td><td>Friday</td><td>Something</td></tr></table>',
      ),
    ).toThrow(/not readable/);
    expect(() => parseNeramFile({})).toThrow(/neram/);
    expect(() =>
      parseHolidayNames(
        '<table id="tablepress-jan_holiday"><tr><td>January 1</td><td>Friday</td><td>No Holiday</td></tr></table>',
      ),
    ).toThrow(/no dates/);
    expect(() => parseMuhurthamEntries("<table></table>")).toThrow(/no dated/);
    expect(() =>
      parseMuhurthamEntries(
        "<tr><td>15<br/>1</td><td>NotAMonth<br/>தை</td><td>2027</td><td>Fri</td><td>Valarpirai</td></tr>",
      ),
    ).toThrow(/unknown month/);
    expect(
      parseMuhurthamEntries(
        "<tr><td>x</td></tr><tr><td></td><td>January<br/>தை</td><td>2027</td><td>Fri</td><td>Valarpirai</td></tr><tr><td>15<br/>xx</td><td>January<br/>தை</td><td>2027</td><td>Fri</td><td>Valarpirai</td></tr><tr><td>15<br/>1</td><td>January<br/>இல்லை</td><td>2027</td><td>Fri</td><td>Valarpirai</td></tr><tr><td>15<br/>1</td><td>January<br/>தை</td><td>2027</td><td>Fri</td><td>Theipirai</td></tr>",
      ),
    ).toEqual([
      {
        date: "2027-01-15",
        paksha: "krishna",
        tamilDay: 1,
        tamilMonth: "thai",
      },
    ]);
    expect(() =>
      parseMuhurthamEntries(
        "<tr><td>15<br/>1</td><td>January<br/>தை</td><td>2027</td><td>Fri</td><td>Other</td></tr>",
      ),
    ).toThrow(/pirai/);
    expect(() => parseRasiText("<div>none</div>")).toThrow(/not found/);
    expect(() =>
      parseRasiText(
        '<div class="col-sm-12"><strong>General Predictions</strong> only</div>',
      ),
    ).toThrow(/too short/);
    expect(() => rasiId("unknown")).toThrow(/unknown rasi/);
    expect(rasiId("katakam")).toBe("kadagam");
    expect(() => festivalLabel("இல்லை")).toThrow(/English label/);
    expect(() => holidayLabel("Unknown")).toThrow(/Tamil label/);
    expect(
      sameTamilDay(
        { tamilDay: 1, tamilMonth: "thai" },
        { day: 1, month: "thai" },
      ),
    ).toBe(true);
    expect(
      sameTamilDay(
        { tamilDay: 2, tamilMonth: "thai" },
        { day: 1, month: "thai" },
      ),
    ).toBe(false);
    expect(
      sameTamilDay(
        { tamilDay: 1, tamilMonth: "maasi" },
        { day: 1, month: "thai" },
      ),
    ).toBe(false);
    expect(countTextDifferences(["a", "b"], ["a", "c"])).toBe(1);
    expect(countTextDifferences(["a"], ["a"])).toBe(0);
    expect(flagText(true, false, "amavasai")).toBe("amavasai");
    expect(flagText(false, false, "amavasai")).toBe("not-observed");
    expect(flagText(false, true, "pournami")).toBe("pournami");
    expect(flagText(false, false, "pournami")).toBe("not-observed");
    expect(flagText(true, true, "other")).toBe("not-observed");
  });
});
