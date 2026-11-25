import { describe, expect, it } from "vitest";

import { CANONICAL_TIME_ZONE } from "./time-zone";

describe("canonical time zone", () => {
  it("is Asia/Kolkata", () => {
    expect(CANONICAL_TIME_ZONE).toBe("Asia/Kolkata");
  });
});
