export function entryAt<T>(items: readonly T[], index: number): T {
  const item = items[index];
  if (item === undefined) {
    throw new Error("index is outside the table");
  }
  return item;
}
