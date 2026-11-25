import type { DirectionName } from "./names";

export interface InstantWindow {
  endMs: number;
  startMs: number;
}

export function eighthWindow(
  sunriseMs: number,
  sunsetMs: number,
  part: number,
): InstantWindow {
  if (!Number.isInteger(part) || part < 1 || part > 8) {
    throw new Error("day part must be an integer from 1 to 8");
  }
  if (!(sunsetMs > sunriseMs)) {
    throw new Error("sunset must be after sunrise");
  }
  const duration = (sunsetMs - sunriseMs) / 8;
  const startMs = sunriseMs + (part - 1) * duration;
  return { endMs: startMs + duration, startMs };
}

export function inauspiciousParts(weekday: number): {
  kuligai: number;
  rahu: number;
  yamagandam: number;
} {
  switch (weekday) {
    case 0:
      return { kuligai: 7, rahu: 8, yamagandam: 5 };
    case 1:
      return { kuligai: 6, rahu: 2, yamagandam: 4 };
    case 2:
      return { kuligai: 5, rahu: 7, yamagandam: 3 };
    case 3:
      return { kuligai: 4, rahu: 5, yamagandam: 2 };
    case 4:
      return { kuligai: 3, rahu: 6, yamagandam: 1 };
    case 5:
      return { kuligai: 2, rahu: 4, yamagandam: 7 };
    case 6:
      return { kuligai: 1, rahu: 3, yamagandam: 6 };
    default:
      throw new Error("weekday must be an integer from 0 to 6");
  }
}

export function soolamForWeekday(weekday: number): {
  direction: DirectionName;
  parigaram: DirectionName;
} {
  switch (weekday) {
    case 0:
      return { direction: "west", parigaram: "east" };
    case 1:
      return { direction: "east", parigaram: "west" };
    case 2:
      return { direction: "north", parigaram: "south" };
    case 3:
      return { direction: "north", parigaram: "south" };
    case 4:
      return { direction: "south", parigaram: "north" };
    case 5:
      return { direction: "west", parigaram: "east" };
    case 6:
      return { direction: "east", parigaram: "west" };
    default:
      throw new Error("weekday must be an integer from 0 to 6");
  }
}

export function chandrashtamamIndex(nakshatra: number): number {
  if (!Number.isInteger(nakshatra) || nakshatra < 0 || nakshatra > 26) {
    throw new Error("nakshatra index must be an integer from 0 to 26");
  }
  return (nakshatra + 7) % 27;
}
