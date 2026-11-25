import { describe, expect, it } from "vitest";

import {
  isAmavasai,
  isEkadashi,
  isKarthigaiNakshatra,
  isPournami,
  isSashti,
  isTrayodashi,
  karanaFromHalf,
  karanaIndex,
  movableKarana,
  nakshatraIndex,
  padaNumber,
  thithiIndex,
  yogaIndex,
} from "./elements";

describe("longitude elements", () => {
  it("slices elongation, moon, and sun plus moon", () => {
    expect(thithiIndex(0, 0)).toBe(0);
    expect(thithiIndex(0, 12)).toBe(1);
    expect(thithiIndex(10, 9)).toBe(29);
    expect(nakshatraIndex(0)).toBe(0);
    expect(nakshatraIndex(360 / 27 + 0.01)).toBe(1);
    expect(yogaIndex(10, 20)).toBe(nakshatraIndex(30));
    expect(padaNumber(0)).toBe(1);
    expect(padaNumber(3.4)).toBe(2);
    expect(padaNumber(13.2)).toBe(4);
    expect(karanaIndex(0, 0)).toBe(0);
    expect(karanaIndex(0, 6)).toBe(1);
  });

  it("names every karana half and rejects a bad slot", () => {
    expect(karanaFromHalf(0)).toEqual({ half: 1, name: "kimstughnam" });
    expect(karanaFromHalf(1)).toEqual({ half: 2, name: "bava" });
    expect(karanaFromHalf(7)).toEqual({ half: 8, name: "vishti" });
    expect(karanaFromHalf(8)).toEqual({ half: 9, name: "bava" });
    expect(karanaFromHalf(57)).toEqual({ half: 58, name: "shakuni" });
    expect(karanaFromHalf(58)).toEqual({ half: 59, name: "chatushpadam" });
    expect(karanaFromHalf(59)).toEqual({ half: 60, name: "nagavam" });
    for (let half = 0; half < 60; half += 1) {
      expect(karanaFromHalf(half).half).toBe(half + 1);
    }
    expect(() => karanaFromHalf(-1)).toThrow(/0 to 59/);
    expect(() => karanaFromHalf(60)).toThrow(/0 to 59/);
    expect(() => karanaFromHalf(1.5)).toThrow(/0 to 59/);
    expect(() => movableKarana(7)).toThrow(/0 to 6/);
    expect(() => movableKarana(-1)).toThrow(/0 to 6/);
    expect(movableKarana(3)).toBe("thaithulam");
  });

  it("recognises the special indexes", () => {
    expect(isAmavasai(29)).toBe(true);
    expect(isAmavasai(28)).toBe(false);
    expect(isPournami(14)).toBe(true);
    expect(isPournami(15)).toBe(false);
    expect(isEkadashi(10)).toBe(true);
    expect(isEkadashi(25)).toBe(true);
    expect(isEkadashi(11)).toBe(false);
    expect(isSashti(5)).toBe(true);
    expect(isSashti(20)).toBe(true);
    expect(isSashti(6)).toBe(false);
    expect(isTrayodashi(12)).toBe(true);
    expect(isTrayodashi(27)).toBe(true);
    expect(isTrayodashi(13)).toBe(false);
    expect(isKarthigaiNakshatra(2)).toBe(true);
    expect(isKarthigaiNakshatra(3)).toBe(false);
  });
});
