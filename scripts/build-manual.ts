import { mkdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";

import { buildManual } from "../src/lib/manual/build";

const files = buildManual(process.cwd());
for (const [path, body] of Object.entries(files)) {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, body);
  process.stdout.write(`wrote ${path}\n`);
}
