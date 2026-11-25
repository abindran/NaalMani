import { entryAt } from "../calendar/entry";

import type { LocaleCode } from "../../i18n/locales";

export function localizedPath(locale: LocaleCode, path: string): string {
  if (!path.startsWith("/")) {
    throw new Error("path must start with /");
  }
  if (locale === "ta") {
    return path;
  }
  if (path === "/") {
    return "/en/";
  }
  return `/en${path}`;
}

export function dayPath(locale: LocaleCode, date: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date);
  if (match === null) {
    throw new Error(`bad date ${date}`);
  }
  return localizedPath(
    locale,
    `/tamil-calendar/${entryAt(match, 1)}/${entryAt(match, 2)}/${entryAt(match, 3)}/`,
  );
}

export function monthPath(
  locale: LocaleCode,
  year: number,
  month: number,
): string {
  return localizedPath(
    locale,
    `/tamil-calendar/${String(year)}/${String(month).padStart(2, "0")}/`,
  );
}

export function yearPath(locale: LocaleCode, year: number): string {
  return localizedPath(locale, `/tamil-calendar/${String(year)}/`);
}

export function clock(iso: string): string {
  const match = /T(\d{2}:\d{2}:\d{2})/.exec(iso);
  if (match === null) {
    throw new Error(`bad instant ${iso}`);
  }
  return entryAt(match, 1);
}

export function clockRange(start: string, end: string): string {
  return `${clock(start)}–${clock(end)}`;
}
