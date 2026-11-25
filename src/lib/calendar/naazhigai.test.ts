import { describe, expect, it } from "vitest";

import { naazhigaiParts } from "./naazhigai";

describe("naazhigaiParts", () => {
  it("converts the worked examples", () => {
    expect(naazhigaiParts(0)).toEqual({
      naazhigai: 0,
      remainderSeconds: 0,
      vinazhigai: 0,
    });
    expect(naazhigaiParts(24 * 60 * 1000)).toEqual({
      naazhigai: 1,
      remainderSeconds: 0,
      vinazhigai: 0,
    });
    expect(naazhigaiParts(60 * 60 * 1000)).toEqual({
      naazhigai: 2,
      remainderSeconds: 0,
      vinazhigai: 30,
    });
    expect(naazhigaiParts(24 * 1000)).toEqual({
      naazhigai: 0,
      remainderSeconds: 0,
      vinazhigai: 1,
    });
    expect(naazhigaiParts(25 * 1000)).toEqual({
      naazhigai: 0,
      remainderSeconds: 1,
      vinazhigai: 1,
    });
    expect(naazhigaiParts(80 * 60 * 1000)).toEqual({
      naazhigai: 3,
      remainderSeconds: 0,
      vinazhigai: 20,
    });
  });

  it("rejects a negative or non-finite duration", () => {
    expect(() => naazhigaiParts(-1)).toThrow(/non-negative/);
    expect(() => naazhigaiParts(Number.NaN)).toThrow(/non-negative/);
    expect(() => naazhigaiParts(Number.POSITIVE_INFINITY)).toThrow(
      /non-negative/,
    );
  });
});
