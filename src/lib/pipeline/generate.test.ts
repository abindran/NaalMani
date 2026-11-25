import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { loadComputationInputs } from "./files";
import { buildCityYear, openConfiguredEngine } from "./generate";
import { canonicalJson } from "./json";

const root = fileURLToPath(new URL("../../../", import.meta.url));

describe("2027 Chennai", () => {
  it("generates a full year that stays inside the schema", async () => {
    const inputs = loadComputationInputs(root);
    const chennai = inputs.cities.find((city) => city.id === "chennai");
    expect(chennai).toBeDefined();
    if (chennai === undefined) {
      return;
    }
    const engine = await openConfiguredEngine(inputs.astronomy);
    const year = buildCityYear({
      city: chennai,
      engine,
      settings: inputs.astronomy,
      thiyajyam: inputs.thiyajyam,
      year: 2027,
    });
    expect(year.days).toHaveLength(365);
    expect(year.days[0]?.date).toBe("2027-01-01");
    expect(year.days[364]?.date).toBe("2027-12-31");
    expect(year.ephemerisVersion).toBe("2.10.03");
    expect(year.thiyajyamStatus).toBe("pending");
    expect(canonicalJson(year)).toBe(
      canonicalJson(JSON.parse(canonicalJson(year))),
    );
    const january = year.days[14];
    expect(january?.weekday.name).toBe("friday");
    expect(january?.hijri).toMatchObject({
      day: 6,
      monthName: "shaban",
      year: 1448,
    });
    expect(january?.tamil.month.name).toBe("thai");
    expect(january?.tamil.day).toBe(1);
    expect(january?.tamil.year.name).toBe("parabhava");
    expect(year.astronomy.ayanamsa).toBe("true-chitra");
    expect(year.astronomy.tamilMonthStart).toBe("sunset");
    const chithirai = year.days.find((day) => day.date === "2027-04-14");
    expect(chithirai?.tamil.day).toBe(1);
    expect(chithirai?.tamil.month.name).toBe("chithirai");
    expect(chithirai?.tamil.year.name).toBe("plavanga");
    expect(january?.thiyajyam.status).toBe("pending");
    const june = year.days.find((day) => day.date === "2027-06-15");
    expect(june?.tamil.year.name).toBe("plavanga");
    let ekadashi = 0;
    let amavasai = 0;
    for (let index = 0; index < year.days.length; index += 1) {
      const day = year.days[index];
      const previous = year.days[index - 1];
      expect(day).toBeDefined();
      if (day === undefined) {
        continue;
      }
      expect(day.sunrise < day.sunset).toBe(true);
      expect(day.thiyajyam.status).toBe("pending");
      if (day.specialDays.ekadashi.observed) {
        ekadashi += 1;
      }
      if (day.specialDays.amavasai.observed) {
        amavasai += 1;
      }
      if (
        previous !== undefined &&
        day.tamil.month.number !== previous.tamil.month.number
      ) {
        expect(day.tamil.day).toBe(1);
        if (day.tamil.month.number === 1) {
          expect(day.tamil.year.name).not.toBe(previous.tamil.year.name);
        }
      }
    }
    expect(ekadashi).toBeGreaterThan(20);
    expect(ekadashi).toBeLessThan(30);
    expect(amavasai).toBeGreaterThan(10);
    expect(amavasai).toBeLessThan(15);
  }, 180_000);
});
