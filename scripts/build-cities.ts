import { mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

import { canonicalJson } from "../src/lib/pipeline/json";
import { parseCityYear } from "../src/lib/schema/records";
import { compactDay } from "../src/lib/site/compact";

const source = "data/2027";
const target = "public/cities/2027";
mkdirSync(target, { recursive: true });
for (const name of readdirSync(source).sort()) {
  if (!name.endsWith(".json")) {
    continue;
  }
  const year = parseCityYear(
    JSON.parse(readFileSync(join(source, name), "utf8")) as unknown,
  );
  writeFileSync(
    join(target, name),
    canonicalJson({
      cityId: year.cityId,
      days: year.days.map((day) => compactDay(day)),
    }),
  );
  process.stdout.write(`wrote ${name}\n`);
}
