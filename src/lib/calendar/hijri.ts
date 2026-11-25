import { entryAt } from "./entry";

import type { CivilDate } from "./time";

export const TABULAR_ISLAMIC_EPOCH_RD = 227015;

export interface HijriDate {
  day: number;
  month: number;
  year: number;
}

const GREGORIAN_MONTH_DAYS = [
  31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
] as const;

export function isGregorianLeapYear(year: number): boolean {
  return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

function gregorianNewYear(year: number): number {
  return (
    365 * (year - 1) +
    Math.floor((year - 1) / 4) -
    Math.floor((year - 1) / 100) +
    Math.floor((year - 1) / 400) +
    1
  );
}

function dayOfYear(date: CivilDate): number {
  let count = date.day;
  for (let index = 0; index < date.month - 1; index += 1) {
    count += entryAt(GREGORIAN_MONTH_DAYS, index);
    if (index === 1 && isGregorianLeapYear(date.year)) {
      count += 1;
    }
  }
  return count;
}

export function fixedFromGregorian(date: CivilDate): number {
  if (!Number.isInteger(date.month) || date.month < 1 || date.month > 12) {
    throw new Error("month is outside 1 to 12");
  }
  return gregorianNewYear(date.year) + dayOfYear(date) - 1;
}

export function gregorianFromFixed(date: number): CivilDate {
  if (!Number.isInteger(date) || date < 1) {
    throw new Error("fixed date must be a positive integer");
  }
  let low = 1;
  let high = 9999;
  if (fixedFromGregorian({ day: 31, month: 12, year: high }) < date) {
    throw new Error("fixed date is after year 9999");
  }
  while (low < high) {
    const mid = Math.floor((low + high + 1) / 2);
    if (fixedFromGregorian({ day: 1, month: 1, year: mid }) <= date) {
      low = mid;
    } else {
      high = mid - 1;
    }
  }
  const year = low;
  let month = 1;
  while (
    month < 12 &&
    fixedFromGregorian({ day: 1, month: month + 1, year }) <= date
  ) {
    month += 1;
  }
  return {
    day: date - fixedFromGregorian({ day: 1, month, year }) + 1,
    month,
    year,
  };
}

export function isTabularIslamicLeapYear(year: number): boolean {
  if (!Number.isInteger(year) || year < 1) {
    throw new Error("Islamic year must be a positive integer");
  }
  return (11 * year + 14) % 30 < 11;
}

export function fixedFromIslamic(date: HijriDate): number {
  if (!Number.isInteger(date.month) || date.month < 1 || date.month > 12) {
    throw new Error("Islamic month is outside 1 to 12");
  }
  if (!Number.isInteger(date.year) || date.year < 1) {
    throw new Error("Islamic year must be a positive integer");
  }
  return (
    date.day +
    29 * (date.month - 1) +
    Math.floor(date.month / 2) +
    354 * (date.year - 1) +
    Math.floor((3 + 11 * date.year) / 30) +
    TABULAR_ISLAMIC_EPOCH_RD -
    1
  );
}

export function islamicFromFixed(date: number): HijriDate {
  if (!Number.isInteger(date) || date < TABULAR_ISLAMIC_EPOCH_RD) {
    throw new Error("fixed date is before the tabular Islamic epoch");
  }
  const year = Math.floor(
    (30 * (date - TABULAR_ISLAMIC_EPOCH_RD) + 10646) / 10631,
  );
  const month = Math.min(
    12,
    Math.floor(
      (11 * (date - fixedFromIslamic({ day: 1, month: 1, year })) + 330) / 325,
    ),
  );
  const day = date - fixedFromIslamic({ day: 1, month, year }) + 1;
  return { day, month, year };
}

export function gregorianToHijri(date: CivilDate): HijriDate {
  return islamicFromFixed(fixedFromGregorian(date));
}
