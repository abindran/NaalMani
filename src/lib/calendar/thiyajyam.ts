import { NAAZHIGAI_MS } from "./constants";

export interface ThiyajyamRow {
  durationNaazhigai: number | null;
  startNaazhigai: number | null;
}

export interface ThiyajyamTable {
  nakshatras: readonly ThiyajyamRow[];
  status: "pending" | "ready";
}

export type ThiyajyamWindow =
  { status: "pending" } | { endMs: number; startMs: number; status: "ready" };

export function thiyajyamWindow(
  table: ThiyajyamTable,
  nakshatraIndex: number,
  nakshatraStartMs: number,
): ThiyajyamWindow {
  if (table.status !== "ready") {
    return { status: "pending" };
  }
  const row = table.nakshatras[nakshatraIndex];
  if (row === undefined) {
    return { status: "pending" };
  }
  if (row.startNaazhigai === null) {
    return { status: "pending" };
  }
  if (row.durationNaazhigai === null) {
    return { status: "pending" };
  }
  const startMs = nakshatraStartMs + row.startNaazhigai * NAAZHIGAI_MS;
  return {
    endMs: startMs + row.durationNaazhigai * NAAZHIGAI_MS,
    startMs,
    status: "ready",
  };
}
