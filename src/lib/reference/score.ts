export interface DateScore {
  both: number;
  computed: number;
  onlyComputed: string[];
  onlyReference: string[];
  reference: number;
}

export function scoreDates(
  reference: readonly string[],
  computed: readonly string[],
): DateScore {
  const left = new Set(reference);
  const right = new Set(computed);
  const onlyReference = [...left].filter((date) => !right.has(date)).sort();
  const onlyComputed = [...right].filter((date) => !left.has(date)).sort();
  let both = 0;
  for (const date of left) {
    if (right.has(date)) {
      both += 1;
    }
  }
  return {
    both,
    computed: right.size,
    onlyComputed,
    onlyReference,
    reference: left.size,
  };
}

export function clockMinutes(hour: number, minute: number): number {
  return hour * 60 + minute;
}

export function minutesApart(left: string, right: string): number {
  const pattern = /T(\d{2}):(\d{2})/;
  const leftMatch = pattern.exec(left);
  const rightMatch = pattern.exec(right);
  if (
    leftMatch?.[1] === undefined ||
    leftMatch[2] === undefined ||
    rightMatch?.[1] === undefined ||
    rightMatch[2] === undefined
  ) {
    throw new Error("clock comparison needs ISO times");
  }
  return Math.abs(
    clockMinutes(Number(leftMatch[1]), Number(leftMatch[2])) -
      clockMinutes(Number(rightMatch[1]), Number(rightMatch[2])),
  );
}
