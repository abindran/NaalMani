import fc from "fast-check";
import { describe, expect, it } from "vitest";

import { stableSortByKey } from "./stable-sort";

interface Sample {
  label: string;
  tag: string;
}

function sameMembers(
  left: readonly Sample[],
  right: readonly Sample[],
): boolean {
  const remaining = [...left];
  for (const item of right) {
    const index = remaining.indexOf(item);
    if (index < 0) {
      return false;
    }
    remaining.splice(index, 1);
  }
  return remaining.length === 0;
}

function isNonDecreasing(items: readonly Sample[]): boolean {
  for (let index = 1; index < items.length; index += 1) {
    const previous = items[index - 1];
    const current = items[index];
    if (previous === undefined || current === undefined) {
      return false;
    }
    if (previous.tag > current.tag) {
      return false;
    }
  }
  return true;
}

function keepsTiedOrder(
  input: readonly Sample[],
  sorted: readonly Sample[],
): boolean {
  const tags = new Set(input.map((item) => item.tag));
  for (const tag of tags) {
    const expected = input.filter((item) => item.tag === tag);
    const actual = sorted.filter((item) => item.tag === tag);
    if (expected.length !== actual.length) {
      return false;
    }
    for (let index = 0; index < expected.length; index += 1) {
      if (expected[index] !== actual[index]) {
        return false;
      }
    }
  }
  return true;
}

describe("stableSortByKey", () => {
  it("orders by key and keeps earlier items ahead when keys tie", () => {
    const items = [
      { label: "first", tag: "b" },
      { label: "second", tag: "a" },
      { label: "third", tag: "b" },
    ];
    expect(stableSortByKey(items, (item) => item.tag)).toEqual([
      { label: "second", tag: "a" },
      { label: "first", tag: "b" },
      { label: "third", tag: "b" },
    ]);
    expect(items.map((item) => item.label)).toEqual([
      "first",
      "second",
      "third",
    ]);
  });

  it("is sorted, stable, idempotent, and does not mutate the input", () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            label: fc.string(),
            tag: fc.string(),
          }),
          { maxLength: 20 },
        ),
        (items) => {
          const snapshot = items.map((item) => ({ ...item }));
          const once = stableSortByKey(items, (item) => item.tag);
          const twice = stableSortByKey(once, (item) => item.tag);
          expect(items).toEqual(snapshot);
          expect(sameMembers(items, once)).toBe(true);
          expect(isNonDecreasing(once)).toBe(true);
          expect(keepsTiedOrder(items, once)).toBe(true);
          expect(twice).toEqual(once);
        },
      ),
      { numRuns: 100, seed: 20261123 },
    );
  });
});
