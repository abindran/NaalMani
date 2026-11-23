export function stableSortByKey<T>(
  items: readonly T[],
  keyOf: (item: T) => string,
): T[] {
  const decorated = items.map((item, index) => ({
    index,
    item,
    key: keyOf(item),
  }));

  decorated.sort((left, right) => {
    if (left.key < right.key) {
      return -1;
    }
    if (left.key > right.key) {
      return 1;
    }
    return left.index - right.index;
  });

  return decorated.map((entry) => entry.item);
}
