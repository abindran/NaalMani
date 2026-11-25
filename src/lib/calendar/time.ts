import { MILLISECONDS_PER_DAY, UNIX_EPOCH_JULIAN_DAY } from "./constants";

export interface CivilDate {
  day: number;
  month: number;
  year: number;
}

export interface CivilTime extends CivilDate {
  hour: number;
  minute: number;
  second: number;
}

export type SupportedZone =
  | "Asia/Colombo"
  | "Asia/Dubai"
  | "Asia/Kolkata"
  | "Asia/Kuala_Lumpur"
  | "Asia/Singapore";

export function offsetMinutes(zone: SupportedZone): number {
  switch (zone) {
    case "Asia/Kolkata":
    case "Asia/Colombo":
      return 330;
    case "Asia/Singapore":
    case "Asia/Kuala_Lumpur":
      return 480;
    case "Asia/Dubai":
      return 240;
  }
}

export function formatOffset(offset: number): string {
  if (!Number.isInteger(offset)) {
    throw new Error("offset must be a whole number of minutes");
  }
  const sign = offset < 0 ? "-" : "+";
  const absolute = Math.abs(offset);
  const hours = Math.floor(absolute / 60);
  const minutes = absolute % 60;
  return `${sign}${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
}

function pad(value: number, width: number): string {
  return String(value).padStart(width, "0");
}

export function civilToUtcMillis(time: CivilTime, offset: number): number {
  return (
    Date.UTC(
      time.year,
      time.month - 1,
      time.day,
      time.hour,
      time.minute,
      time.second,
    ) -
    offset * 60_000
  );
}

export function utcMillisToCivil(utcMillis: number, offset: number): CivilTime {
  if (!Number.isFinite(utcMillis) || !Number.isFinite(offset)) {
    throw new Error("instant is not finite");
  }
  const shifted = new Date(utcMillis + offset * 60_000);
  const year = shifted.getUTCFullYear();
  if (!Number.isFinite(year)) {
    throw new Error("instant is not a civil time");
  }
  return {
    day: shifted.getUTCDate(),
    hour: shifted.getUTCHours(),
    minute: shifted.getUTCMinutes(),
    month: shifted.getUTCMonth() + 1,
    second: shifted.getUTCSeconds(),
    year,
  };
}

export function utcMillisToJulianDay(utcMillis: number): number {
  return utcMillis / MILLISECONDS_PER_DAY + UNIX_EPOCH_JULIAN_DAY;
}

export function julianDayToUtcMillis(julianDay: number): number {
  return (julianDay - UNIX_EPOCH_JULIAN_DAY) * MILLISECONDS_PER_DAY;
}

export function formatIsoDate(date: CivilDate): string {
  return `${pad(date.year, 4)}-${pad(date.month, 2)}-${pad(date.day, 2)}`;
}

export function formatInstant(utcMillis: number, offset: number): string {
  const civil = utcMillisToCivil(Math.round(utcMillis / 1000) * 1000, offset);
  return `${formatIsoDate(civil)}T${pad(civil.hour, 2)}:${pad(civil.minute, 2)}:${pad(civil.second, 2)}${formatOffset(offset)}`;
}

export function formatDegrees(value: number): string {
  if (!Number.isFinite(value)) {
    throw new Error("coordinate is not finite");
  }
  return (Math.round(value * 10_000) / 10_000).toFixed(4);
}

export function addCivilDays(date: CivilDate, days: number): CivilDate {
  if (!Number.isInteger(days)) {
    throw new Error("day count must be an integer");
  }
  const shifted = new Date(
    Date.UTC(date.year, date.month - 1, date.day) + days * MILLISECONDS_PER_DAY,
  );
  return {
    day: shifted.getUTCDate(),
    month: shifted.getUTCMonth() + 1,
    year: shifted.getUTCFullYear(),
  };
}

export function daysBetween(start: CivilDate, end: CivilDate): number {
  const startUtc = Date.UTC(start.year, start.month - 1, start.day);
  const endUtc = Date.UTC(end.year, end.month - 1, end.day);
  return Math.round((endUtc - startUtc) / MILLISECONDS_PER_DAY);
}

export function weekdayIndex(date: CivilDate): number {
  return new Date(Date.UTC(date.year, date.month - 1, date.day)).getUTCDay();
}

export function civilDaysFromUntil(
  start: CivilDate,
  endExclusive: CivilDate,
): CivilDate[] {
  const days: CivilDate[] = [];
  let cursor = start;
  while (daysBetween(cursor, endExclusive) > 0) {
    days.push(cursor);
    cursor = addCivilDays(cursor, 1);
  }
  return days;
}
