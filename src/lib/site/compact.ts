import { clock, clockRange } from "./paths";

export interface CompactDay {
  date: string;
  ekadashiEn: string;
  ekadashiTa: string;
  irupu: string;
  kuligai: string;
  lagnaEn: string;
  lagnaTa: string;
  rahu: string;
  sunrise: string;
  sunset: string;
  tamilDay: string;
  tamilMonthEn: string;
  tamilMonthTa: string;
  yamagandam: string;
}

export function compactDay(day: {
  date: string;
  kuligai: { end: string; start: string };
  lagna: {
    atSunrise: { name: string; nameTa: string };
    irupu: { naazhigai: number; remainderSeconds: number; vinazhigai: number };
  };
  rahuKalam: { end: string; start: string };
  specialDays: { ekadashi: { observed: boolean } };
  sunrise: string;
  sunset: string;
  tamil: { day: number; month: { name: string; nameTa: string } };
  yamagandam: { end: string; start: string };
}): CompactDay {
  const irupu = day.lagna.irupu;
  return {
    date: day.date,
    ekadashiEn: day.specialDays.ekadashi.observed ? "Yes" : "No",
    ekadashiTa: day.specialDays.ekadashi.observed ? "ஆம்" : "இல்லை",
    irupu: `${String(irupu.naazhigai)}-${String(irupu.vinazhigai)}-${String(irupu.remainderSeconds)}`,
    kuligai: clockRange(day.kuligai.start, day.kuligai.end),
    lagnaEn: day.lagna.atSunrise.name,
    lagnaTa: day.lagna.atSunrise.nameTa,
    rahu: clockRange(day.rahuKalam.start, day.rahuKalam.end),
    sunrise: clock(day.sunrise),
    sunset: clock(day.sunset),
    tamilDay: String(day.tamil.day),
    tamilMonthEn: day.tamil.month.name,
    tamilMonthTa: day.tamil.month.nameTa,
    yamagandam: clockRange(day.yamagandam.start, day.yamagandam.end),
  };
}
