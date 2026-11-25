import { entryAt } from "../calendar/entry";

export function htmlCells(row: string): string[] {
  return [...row.matchAll(/<td\b[^>]*>[\s\S]*?<\/td>/gi)].map((match) =>
    entryAt(match, 0),
  );
}

export function htmlRows(table: string): string[] {
  return [...table.matchAll(/<tr\b[^>]*>[\s\S]*?<\/tr>/gi)].map((match) =>
    entryAt(match, 0),
  );
}

export function cellLines(cell: string): string[] {
  const withBreaks = cell.replace(/<br\s*\/?>/gi, "\n");
  const text = withBreaks
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/gi, " ")
    .replace(/&amp;/gi, "&");
  return text
    .split("\n")
    .map((line) => line.replace(/\s+/g, " ").trim())
    .filter((line) => line.length > 0);
}
