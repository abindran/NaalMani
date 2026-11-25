import { normalizeDegrees, segmentIndex } from "./angle";

export function thithiIndex(
  sunLongitude: number,
  moonLongitude: number,
): number {
  return segmentIndex(normalizeDegrees(moonLongitude - sunLongitude), 30);
}

export function nakshatraIndex(moonLongitude: number): number {
  return segmentIndex(moonLongitude, 27);
}

export function yogaIndex(sunLongitude: number, moonLongitude: number): number {
  return segmentIndex(normalizeDegrees(sunLongitude + moonLongitude), 27);
}

export function padaNumber(moonLongitude: number): number {
  const span = 360 / 27;
  const index = nakshatraIndex(moonLongitude);
  const into = normalizeDegrees(moonLongitude) - index * span;
  return Math.min(4, Math.max(1, Math.floor(into / (span / 4)) + 1));
}

export function movableKarana(slot: number): string {
  switch (slot) {
    case 0:
      return "bava";
    case 1:
      return "balava";
    case 2:
      return "kaulava";
    case 3:
      return "thaithulam";
    case 4:
      return "karasai";
    case 5:
      return "vanisai";
    case 6:
      return "vishti";
    default:
      throw new Error("karana slot must be an integer from 0 to 6");
  }
}

export function karanaFromHalf(halfIndex: number): {
  half: number;
  name: string;
} {
  if (!Number.isInteger(halfIndex) || halfIndex < 0 || halfIndex > 59) {
    throw new Error("karana half index must be an integer from 0 to 59");
  }
  const half = halfIndex + 1;
  if (halfIndex === 0) {
    return { half, name: "kimstughnam" };
  }
  if (halfIndex === 57) {
    return { half, name: "shakuni" };
  }
  if (halfIndex === 58) {
    return { half, name: "chatushpadam" };
  }
  if (halfIndex === 59) {
    return { half, name: "nagavam" };
  }
  return { half, name: movableKarana((halfIndex - 1) % 7) };
}

export function karanaIndex(
  sunLongitude: number,
  moonLongitude: number,
): number {
  return segmentIndex(normalizeDegrees(moonLongitude - sunLongitude), 60);
}

export function isAmavasai(index: number): boolean {
  return index === 29;
}

export function isPournami(index: number): boolean {
  return index === 14;
}

export function isEkadashi(index: number): boolean {
  return index === 10 || index === 25;
}

export function isSashti(index: number): boolean {
  return index === 5 || index === 20;
}

export function isTrayodashi(index: number): boolean {
  return index === 12 || index === 27;
}

export function isKarthigaiNakshatra(index: number): boolean {
  return index === 2;
}
