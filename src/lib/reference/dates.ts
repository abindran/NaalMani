export interface ReferenceDate {
  date: string;
  reason: string;
}

const HARD_CASES: readonly ReferenceDate[] = [
  { date: "2027-01-07", reason: "Amavasai" },
  { date: "2027-01-09", reason: "thithi still running at the next sunrise" },
  { date: "2027-01-14", reason: "Makara sankranti after sunset, not Thai 1" },
  { date: "2027-01-15", reason: "Thai 1 and the sample day" },
  { date: "2027-01-19", reason: "Ekadashi at sunrise and a skipped Dvadashi" },
  { date: "2027-01-22", reason: "Pournami" },
  {
    date: "2027-03-03",
    reason: "Ekadashi listed by the engine and not by the month table",
  },
  { date: "2027-03-14", reason: "Karthigai one day after the month table" },
  { date: "2027-04-14", reason: "Chithirai 1 and Plavanga" },
  {
    date: "2027-06-15",
    reason: "Aani 1, sankranti a few seconds before Chennai sunset",
  },
  { date: "2027-06-19", reason: "Pournami still running at the next sunrise" },
  { date: "2027-07-29", reason: "Ekadashi in Dubai, not in Chennai" },
  { date: "2027-07-30", reason: "Ekadashi in Chennai" },
  {
    date: "2027-10-13",
    reason: "Pradosham in the engine and not in the month table",
  },
  { date: "2027-12-31", reason: "last civil day of 2027" },
];

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

export function referenceDates(): ReferenceDate[] {
  const dates = new Map<string, string>();
  for (let month = 1; month <= 12; month += 1) {
    dates.set(`2027-${pad(month)}-01`, "first civil day of the month");
    dates.set(`2027-${pad(month)}-15`, "middle of the month");
  }
  for (const item of HARD_CASES) {
    const existing = dates.get(item.date);
    dates.set(
      item.date,
      existing === undefined ? item.reason : `${existing}; ${item.reason}`,
    );
  }
  return [...dates.entries()]
    .sort(([left], [right]) => (left < right ? -1 : 1))
    .map(([date, reason]) => ({ date, reason }));
}
