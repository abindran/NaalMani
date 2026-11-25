import { segmentIndex } from "../calendar/angle";
import { entryAt } from "../calendar/entry";
import { RASHIS } from "../calendar/names";

export const CHART_CELLS: readonly (number | null)[] = [
  11,
  0,
  1,
  2,
  10,
  null,
  null,
  3,
  9,
  null,
  null,
  4,
  8,
  7,
  6,
  5,
];

export const PLANET_MARKS = [
  { id: "sun", en: "Su", ta: "சூ" },
  { id: "moon", en: "Mo", ta: "சந்" },
  { id: "mercury", en: "Me", ta: "பு" },
  { id: "venus", en: "Ve", ta: "சு" },
  { id: "mars", en: "Ma", ta: "செ" },
  { id: "jupiter", en: "Ju", ta: "கு" },
  { id: "saturn", en: "Sa", ta: "சனி" },
  { id: "rahu", en: "Ra", ta: "ரா" },
  { id: "ketu", en: "Ke", ta: "கே" },
  { id: "lagna", en: "La", ta: "ல" },
] as const;

export interface ChartMark {
  en: string;
  id: string;
  ta: string;
}

export function signIndex(longitude: number): number {
  return segmentIndex(longitude, 12);
}

export function chartHouses(
  marks: readonly (readonly ChartMark[])[],
): ChartMark[][] {
  if (marks.length !== 12) {
    throw new Error("chart needs 12 signs");
  }
  return CHART_CELLS.map((sign) =>
    sign === null ? [] : [...entryAt(marks, sign)],
  );
}

export function emptyMarks(): ChartMark[][] {
  return RASHIS.map(() => []);
}

export function placeMark(
  marks: ChartMark[][],
  sign: number,
  mark: ChartMark,
): void {
  entryAt(marks, sign).push(mark);
}
