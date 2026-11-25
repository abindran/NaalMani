import {
  containedIntervals,
  intervalAt,
  overlappingIntervals,
  type IndexedInterval,
} from "./angle";
import {
  ARUNODAYA_BEFORE_SUNRISE_MS,
  PRADOSHA_BEFORE_SUNSET_MS,
} from "./constants";
import {
  isEkadashi,
  isKarthigaiNakshatra,
  isSashti,
  isTrayodashi,
} from "./elements";

import type { PakshaName } from "./names";

export interface SpecialFlag {
  observed: boolean;
  paksha: PakshaName | null;
  rule: string | null;
}

export interface KarthigaiFlag {
  deepam: boolean;
  observed: boolean;
  onPournami: boolean;
  rule: string | null;
}

function pakshaOf(index: number): PakshaName {
  return index < 15 ? "shukla" : "krishna";
}

export function thithiObservance(
  atSunrise: IndexedInterval,
  skipped: readonly IndexedInterval[],
  matches: (index: number) => boolean,
): SpecialFlag {
  if (matches(atSunrise.index)) {
    return {
      observed: true,
      paksha: pakshaOf(atSunrise.index),
      rule: "sunrise",
    };
  }
  const contained = skipped.find((item) => matches(item.index));
  if (contained !== undefined) {
    return {
      observed: true,
      paksha: pakshaOf(contained.index),
      rule: "contained",
    };
  }
  return { observed: false, paksha: null, rule: null };
}

export function sashtiObservance(
  atSunrise: IndexedInterval,
  skipped: readonly IndexedInterval[],
): SpecialFlag & { skanda: boolean } {
  const flag = thithiObservance(atSunrise, skipped, isSashti);
  return { ...flag, skanda: flag.observed && flag.paksha === "shukla" };
}

export function ekadashiObservance(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
): SpecialFlag {
  const arunodaya = sunriseMs - ARUNODAYA_BEFORE_SUNRISE_MS;
  const nextArunodaya = nextSunriseMs - ARUNODAYA_BEFORE_SUNRISE_MS;
  const current = intervalAt(intervals, arunodaya);
  if (isEkadashi(current.index)) {
    return {
      observed: true,
      paksha: pakshaOf(current.index),
      rule: "arunodaya",
    };
  }
  const contained = containedIntervals(
    intervals,
    arunodaya,
    nextArunodaya,
  ).find((item) => isEkadashi(item.index));
  if (contained !== undefined) {
    return {
      observed: true,
      paksha: pakshaOf(contained.index),
      rule: "contained",
    };
  }
  return { observed: false, paksha: null, rule: null };
}

export function pradoshamObservance(
  intervals: readonly IndexedInterval[],
  sunsetMs: number,
): SpecialFlag {
  const hits = overlappingIntervals(
    intervals,
    sunsetMs - PRADOSHA_BEFORE_SUNSET_MS,
    sunsetMs,
  ).filter((item) => isTrayodashi(item.index));
  const first = hits[0];
  if (first === undefined) {
    return { observed: false, paksha: null, rule: null };
  }
  return {
    observed: true,
    paksha: pakshaOf(first.index),
    rule: "pradosha-kala",
  };
}

export function karthigaiObservance(
  atSunrise: IndexedInterval,
  skipped: readonly IndexedInterval[],
  pournamiObserved: boolean,
  tamilMonthNumber: number,
): KarthigaiFlag {
  let rule: string | null = null;
  if (isKarthigaiNakshatra(atSunrise.index)) {
    rule = "sunrise";
  } else if (skipped.some((item) => isKarthigaiNakshatra(item.index))) {
    rule = "contained";
  }
  if (rule === null) {
    return { deepam: false, observed: false, onPournami: false, rule: null };
  }
  return {
    deepam: pournamiObserved && tamilMonthNumber === 8,
    observed: true,
    onPournami: pournamiObserved,
    rule,
  };
}
