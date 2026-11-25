import { classifyDay, type IndexedInterval } from "../calendar/angle";
import {
  eighthWindow,
  inauspiciousParts,
  soolamForWeekday,
  chandrashtamamIndex,
} from "../calendar/day-parts";
import {
  isAmavasai,
  isPournami,
  karanaFromHalf,
  nakshatraIndex,
  padaNumber,
} from "../calendar/elements";
import { entryAt } from "../calendar/entry";
import { gregorianToHijri } from "../calendar/hijri";
import { lagnaTimetable } from "../calendar/lagna";
import { naazhigaiParts, type NaazhigaiParts } from "../calendar/naazhigai";
import {
  directionLabel,
  hijriMonthLabel,
  karanaLabel,
  nakshatraLabel,
  rashiLabel,
  tamilMonthLabel,
  tamilYearLabel,
  thithiLabel,
  weekdayLabel,
  yogaLabel,
  type NumberedLabel,
  type PakshaName,
} from "../calendar/names";
import {
  ekadashiObservance,
  karthigaiObservance,
  pradoshamObservance,
  sashtiObservance,
  thithiObservance,
} from "../calendar/special";
import {
  tamilDate,
  tamilYearIndex,
  type Sankranti,
  type TamilMonthRule,
} from "../calendar/tamil";
import { thiyajyamWindow, type ThiyajyamTable } from "../calendar/thiyajyam";
import {
  formatInstant,
  formatIsoDate,
  utcMillisToCivil,
  weekdayIndex,
  type CivilDate,
} from "../calendar/time";

export interface PhasePoint {
  end: string;
  name: string;
  nameTa: string;
  number: number;
  pada: number | null;
  paksha: PakshaName | null;
}

export interface SkippedPhase extends PhasePoint {
  start: string;
}

export interface Phase {
  atSunrise: PhasePoint;
  repeatsNextDay: boolean;
  skipped: SkippedPhase[];
}

export interface ClockWindow {
  end: string;
  start: string;
}

export interface SpecialDay {
  observed: boolean;
  paksha: PakshaName | null;
  rule: string | null;
}

export interface DayRecord {
  chandrashtamam: NumberedLabel;
  cityId: string;
  date: string;
  hijri: {
    calendar: "tabular-islamic";
    day: number;
    month: number;
    monthName: string;
    monthNameTa: string;
    year: number;
  };
  karana: Phase;
  kuligai: ClockWindow;
  lagna: {
    atSunrise: NumberedLabel;
    irupu: NaazhigaiParts;
    timetable: {
      duration: NaazhigaiParts;
      name: string;
      nameTa: string;
      number: number;
      start: NaazhigaiParts;
    }[];
  };
  nakshatra: Phase;
  nextSunrise: string;
  rahuKalam: ClockWindow;
  soolam: {
    direction: string;
    directionTa: string;
    parigaram: string;
    parigaramTa: string;
  };
  specialDays: {
    amavasai: SpecialDay;
    ekadashi: SpecialDay;
    karthigai: {
      deepam: boolean;
      observed: boolean;
      onPournami: boolean;
      rule: string | null;
    };
    pournami: SpecialDay;
    pradosham: SpecialDay;
    sashti: SpecialDay & { skanda: boolean };
  };
  sunrise: string;
  sunset: string;
  tamil: {
    day: number;
    month: NumberedLabel;
    monthStartRule: TamilMonthRule;
    year: NumberedLabel;
  };
  thithi: Phase;
  thiyajyam: {
    end: string | null;
    nakshatra: string | null;
    start: string | null;
    status: "pending" | "ready";
  };
  weekday: NumberedLabel;
  yamagandam: ClockWindow;
  yoga: Phase;
}

export interface AssembleInput {
  ascendant: (utcMillis: number) => number;
  cityId: string;
  civil: CivilDate;
  moonLongitude: number;
  nextSunriseMs: number;
  offsetMinutes: number;
  sankrantis: readonly Sankranti[];
  sky: {
    karana: readonly IndexedInterval[];
    nakshatra: readonly IndexedInterval[];
    thithi: readonly IndexedInterval[];
    yoga: readonly IndexedInterval[];
  };
  sunriseLookup: (date: CivilDate) => number;
  sunriseMs: number;
  sunsetLookup: (date: CivilDate) => number;
  sunsetMs: number;
  tamilMonthStart: TamilMonthRule;
  thiyajyam: ThiyajyamTable;
}

function point(
  label: NumberedLabel,
  endMs: number,
  offsetMinutes: number,
  pada: number | null,
): PhasePoint {
  return {
    end: formatInstant(endMs, offsetMinutes),
    name: label.name,
    nameTa: label.nameTa,
    number: label.number,
    pada,
    paksha: label.paksha,
  };
}

function skippedPoint(
  label: NumberedLabel,
  interval: IndexedInterval,
  offsetMinutes: number,
  pada: number | null,
): SkippedPhase {
  return {
    ...point(label, interval.endMs, offsetMinutes, pada),
    start: formatInstant(interval.startMs, offsetMinutes),
  };
}

function thithiPhase(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
  offsetMinutes: number,
): Phase {
  const classified = classifyDay(intervals, sunriseMs, nextSunriseMs);
  return {
    atSunrise: point(
      thithiLabel(classified.atSunrise.index),
      classified.atSunrise.endMs,
      offsetMinutes,
      null,
    ),
    repeatsNextDay: classified.repeatsNextDay,
    skipped: classified.skipped.map((interval) =>
      skippedPoint(thithiLabel(interval.index), interval, offsetMinutes, null),
    ),
  };
}

function nakshatraPhase(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
  offsetMinutes: number,
  moonLongitude: number,
): Phase {
  const classified = classifyDay(intervals, sunriseMs, nextSunriseMs);
  if (nakshatraIndex(moonLongitude) !== classified.atSunrise.index) {
    throw new Error("moon longitude is not in the sunrise nakshatra");
  }
  return {
    atSunrise: point(
      nakshatraLabel(classified.atSunrise.index),
      classified.atSunrise.endMs,
      offsetMinutes,
      padaNumber(moonLongitude),
    ),
    repeatsNextDay: classified.repeatsNextDay,
    skipped: classified.skipped.map((interval) =>
      skippedPoint(
        nakshatraLabel(interval.index),
        interval,
        offsetMinutes,
        null,
      ),
    ),
  };
}

function yogaPhase(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
  offsetMinutes: number,
): Phase {
  const classified = classifyDay(intervals, sunriseMs, nextSunriseMs);
  return {
    atSunrise: point(
      yogaLabel(classified.atSunrise.index),
      classified.atSunrise.endMs,
      offsetMinutes,
      null,
    ),
    repeatsNextDay: classified.repeatsNextDay,
    skipped: classified.skipped.map((interval) =>
      skippedPoint(yogaLabel(interval.index), interval, offsetMinutes, null),
    ),
  };
}

function karanaPhase(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
  offsetMinutes: number,
): Phase {
  const classified = classifyDay(intervals, sunriseMs, nextSunriseMs);
  const labelFor = (index: number): NumberedLabel => {
    const karana = karanaFromHalf(index);
    const label = karanaLabel(karana.name);
    return {
      name: label.name,
      nameTa: label.nameTa,
      number: karana.half,
      paksha: null,
    };
  };
  return {
    atSunrise: point(
      labelFor(classified.atSunrise.index),
      classified.atSunrise.endMs,
      offsetMinutes,
      null,
    ),
    repeatsNextDay: classified.repeatsNextDay,
    skipped: classified.skipped.map((interval) =>
      skippedPoint(labelFor(interval.index), interval, offsetMinutes, null),
    ),
  };
}

function windowText(
  startMs: number,
  endMs: number,
  offsetMinutes: number,
): ClockWindow {
  return {
    end: formatInstant(endMs, offsetMinutes),
    start: formatInstant(startMs, offsetMinutes),
  };
}

export function assembleDay(input: AssembleInput): DayRecord {
  const rise = utcMillisToCivil(input.sunriseMs, input.offsetMinutes);
  if (
    rise.year !== input.civil.year ||
    rise.month !== input.civil.month ||
    rise.day !== input.civil.day
  ) {
    throw new Error("sunrise is not on the civil date");
  }
  if (!(input.sunsetMs > input.sunriseMs)) {
    throw new Error("sunset must be after sunrise");
  }
  if (!(input.nextSunriseMs > input.sunsetMs)) {
    throw new Error("next sunrise must be after sunset");
  }
  const tamil = tamilDate({
    civil: input.civil,
    offsetMinutes: input.offsetMinutes,
    rule: input.tamilMonthStart,
    sankrantis: input.sankrantis,
    sunriseMs: input.sunriseLookup,
    sunsetMs: input.sunsetLookup,
  });
  const weekday = weekdayIndex(input.civil);
  const parts = inauspiciousParts(weekday);
  const soolam = soolamForWeekday(weekday);
  const direction = directionLabel(soolam.direction);
  const remedy = directionLabel(soolam.parigaram);
  const classifiedThithi = classifyDay(
    input.sky.thithi,
    input.sunriseMs,
    input.nextSunriseMs,
  );
  const classifiedNakshatra = classifyDay(
    input.sky.nakshatra,
    input.sunriseMs,
    input.nextSunriseMs,
  );
  const thithi = thithiPhase(
    input.sky.thithi,
    input.sunriseMs,
    input.nextSunriseMs,
    input.offsetMinutes,
  );
  const nakshatra = nakshatraPhase(
    input.sky.nakshatra,
    input.sunriseMs,
    input.nextSunriseMs,
    input.offsetMinutes,
    input.moonLongitude,
  );
  const amavasai = thithiObservance(
    classifiedThithi.atSunrise,
    classifiedThithi.skipped,
    isAmavasai,
  );
  const pournami = thithiObservance(
    classifiedThithi.atSunrise,
    classifiedThithi.skipped,
    isPournami,
  );
  const hijri = gregorianToHijri(input.civil);
  const hijriMonth = hijriMonthLabel(hijri.month);
  const lagna = lagnaTimetable(input.ascendant, input.sunriseMs);
  const first = entryAt(lagna.spans, 0);
  const thiyajyam = thiyajyamWindow(
    input.thiyajyam,
    classifiedNakshatra.atSunrise.index,
    classifiedNakshatra.atSunrise.startMs,
  );
  const rahu = eighthWindow(input.sunriseMs, input.sunsetMs, parts.rahu);
  const yama = eighthWindow(input.sunriseMs, input.sunsetMs, parts.yamagandam);
  const kuligai = eighthWindow(input.sunriseMs, input.sunsetMs, parts.kuligai);
  return {
    chandrashtamam: nakshatraLabel(
      chandrashtamamIndex(classifiedNakshatra.atSunrise.index),
    ),
    cityId: input.cityId,
    date: formatIsoDate(input.civil),
    hijri: {
      calendar: "tabular-islamic",
      day: hijri.day,
      month: hijri.month,
      monthName: hijriMonth.name,
      monthNameTa: hijriMonth.nameTa,
      year: hijri.year,
    },
    karana: karanaPhase(
      input.sky.karana,
      input.sunriseMs,
      input.nextSunriseMs,
      input.offsetMinutes,
    ),
    kuligai: windowText(kuligai.startMs, kuligai.endMs, input.offsetMinutes),
    lagna: {
      atSunrise: rashiLabel(lagna.atSunrise),
      irupu: naazhigaiParts(first.endMs - first.startMs),
      timetable: lagna.spans.map((span) => {
        const label = rashiLabel(span.index);
        return {
          duration: naazhigaiParts(span.endMs - span.startMs),
          name: label.name,
          nameTa: label.nameTa,
          number: label.number,
          start: naazhigaiParts(span.startMs - input.sunriseMs),
        };
      }),
    },
    nakshatra,
    nextSunrise: formatInstant(input.nextSunriseMs, input.offsetMinutes),
    rahuKalam: windowText(rahu.startMs, rahu.endMs, input.offsetMinutes),
    soolam: {
      direction: direction.name,
      directionTa: direction.nameTa,
      parigaram: remedy.name,
      parigaramTa: remedy.nameTa,
    },
    specialDays: {
      amavasai,
      ekadashi: ekadashiObservance(
        input.sky.thithi,
        input.sunriseMs,
        input.nextSunriseMs,
      ),
      karthigai: karthigaiObservance(
        classifiedNakshatra.atSunrise,
        classifiedNakshatra.skipped,
        pournami.observed,
        tamil.monthIndex + 1,
      ),
      pournami,
      pradosham: pradoshamObservance(input.sky.thithi, input.sunsetMs),
      sashti: sashtiObservance(
        classifiedThithi.atSunrise,
        classifiedThithi.skipped,
      ),
    },
    sunrise: formatInstant(input.sunriseMs, input.offsetMinutes),
    sunset: formatInstant(input.sunsetMs, input.offsetMinutes),
    tamil: {
      day: tamil.day,
      month: tamilMonthLabel(tamil.monthIndex),
      monthStartRule: input.tamilMonthStart,
      year: tamilYearLabel(tamilYearIndex(tamil.yearGregorian)),
    },
    thithi,
    thiyajyam:
      thiyajyam.status === "pending"
        ? { end: null, nakshatra: null, start: null, status: "pending" }
        : {
            end: formatInstant(thiyajyam.endMs, input.offsetMinutes),
            nakshatra: nakshatraLabel(classifiedNakshatra.atSunrise.index).name,
            start: formatInstant(thiyajyam.startMs, input.offsetMinutes),
            status: "ready",
          },
    weekday: weekdayLabel(weekday),
    yamagandam: windowText(yama.startMs, yama.endMs, input.offsetMinutes),
    yoga: yogaPhase(
      input.sky.yoga,
      input.sunriseMs,
      input.nextSunriseMs,
      input.offsetMinutes,
    ),
  };
}
