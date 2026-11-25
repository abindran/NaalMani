import { TAMIL_YEAR_ANCHOR } from "./constants";
import {
  addCivilDays,
  civilToUtcMillis,
  daysBetween,
  utcMillisToCivil,
  type CivilDate,
} from "./time";

export interface Sankranti {
  atMs: number;
  rashi: number;
}

export type TamilMonthRule = "civil-date" | "sunrise" | "sunset";

export function tamilYearIndex(chithiraiGregorianYear: number): number {
  const delta = chithiraiGregorianYear - TAMIL_YEAR_ANCHOR;
  return ((delta % 60) + 60) % 60;
}

function monthStart(
  sankranti: Sankranti,
  rule: TamilMonthRule,
  offsetMinutes: number,
  sunriseMs: (date: CivilDate) => number,
  sunsetMs: (date: CivilDate) => number,
): CivilDate {
  const instant = utcMillisToCivil(sankranti.atMs, offsetMinutes);
  const date = { day: instant.day, month: instant.month, year: instant.year };
  if (rule === "civil-date") {
    return date;
  }
  const boundary = rule === "sunrise" ? sunriseMs(date) : sunsetMs(date);
  if (sankranti.atMs <= boundary) {
    return date;
  }
  return addCivilDays(date, 1);
}

export function tamilDate(input: {
  civil: CivilDate;
  offsetMinutes: number;
  rule: TamilMonthRule;
  sankrantis: readonly Sankranti[];
  sunriseMs: (date: CivilDate) => number;
  sunsetMs: (date: CivilDate) => number;
}): { day: number; monthIndex: number; yearGregorian: number } {
  const nextMidnight = civilToUtcMillis(
    { ...addCivilDays(input.civil, 1), hour: 0, minute: 0, second: 0 },
    input.offsetMinutes,
  );
  const ordered = [...input.sankrantis]
    .filter((item) => item.atMs < nextMidnight)
    .sort((left, right) => left.atMs - right.atMs);
  const starts = ordered.map((item) => ({
    monthIndex: item.rashi,
    start: monthStart(
      item,
      input.rule,
      input.offsetMinutes,
      input.sunriseMs,
      input.sunsetMs,
    ),
  }));
  const eligible = starts.filter(
    (item) => daysBetween(item.start, input.civil) >= 0,
  );
  const current = eligible[eligible.length - 1];
  if (current === undefined) {
    throw new Error("no sankranti starts this Tamil month");
  }
  const chithirai = [...eligible]
    .reverse()
    .find((item) => item.monthIndex === 0);
  if (chithirai === undefined) {
    throw new Error("no Chithirai sankranti covers this date");
  }
  return {
    day: daysBetween(current.start, input.civil) + 1,
    monthIndex: current.monthIndex,
    yearGregorian: chithirai.start.year,
  };
}
