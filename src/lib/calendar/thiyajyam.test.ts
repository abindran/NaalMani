import { describe, expect, it } from "vitest";

import { NAAZHIGAI_MS } from "./constants";
import { thiyajyamWindow } from "./thiyajyam";

describe("thiyajyamWindow", () => {
  const ready = {
    nakshatras: [{ durationNaazhigai: 2, startNaazhigai: 3 }],
    status: "ready" as const,
  };

  it("stays pending until every offset is numeric", () => {
    expect(
      thiyajyamWindow({ nakshatras: ready.nakshatras, status: "pending" }, 0, 0)
        .status,
    ).toBe("pending");
    expect(thiyajyamWindow(ready, 1, 0).status).toBe("pending");
    expect(
      thiyajyamWindow(
        {
          nakshatras: [{ durationNaazhigai: 2, startNaazhigai: null }],
          status: "ready",
        },
        0,
        0,
      ).status,
    ).toBe("pending");
    expect(
      thiyajyamWindow(
        {
          nakshatras: [{ durationNaazhigai: null, startNaazhigai: 3 }],
          status: "ready",
        },
        0,
        0,
      ).status,
    ).toBe("pending");
  });

  it("measures naazhigai from the nakshatra start", () => {
    expect(thiyajyamWindow(ready, 0, 1_000)).toEqual({
      endMs: 1_000 + 5 * NAAZHIGAI_MS,
      startMs: 1_000 + 3 * NAAZHIGAI_MS,
      status: "ready",
    });
  });
});
