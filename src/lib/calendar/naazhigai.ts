import { NAAZHIGAI_MS, VINAZHIGAI_MS } from "./constants";

export interface NaazhigaiParts {
  naazhigai: number;
  remainderSeconds: number;
  vinazhigai: number;
}

export function naazhigaiParts(durationMs: number): NaazhigaiParts {
  if (!Number.isFinite(durationMs) || durationMs < 0) {
    throw new Error("duration must be a non-negative finite number");
  }
  const wholeSeconds = Math.floor(durationMs / 1000);
  const vinazhigaiTotal = Math.floor(wholeSeconds / (VINAZHIGAI_MS / 1000));
  return {
    naazhigai: Math.floor(vinazhigaiTotal / (NAAZHIGAI_MS / VINAZHIGAI_MS)),
    remainderSeconds: wholeSeconds % (VINAZHIGAI_MS / 1000),
    vinazhigai: vinazhigaiTotal % (NAAZHIGAI_MS / VINAZHIGAI_MS),
  };
}
