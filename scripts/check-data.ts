import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import {
  loadComputationInputs,
  selectCities,
  writeCityYear,
} from "../src/lib/pipeline/files";
import {
  buildCityYear,
  openConfiguredEngine,
} from "../src/lib/pipeline/generate";

function compareText(left: string, right: string): number {
  if (left < right) {
    return -1;
  }
  if (left > right) {
    return 1;
  }
  return 0;
}

const root = process.cwd();
const committed = join(root, "data", "2027");
const generated = join(tmpdir(), "naalmani-data-check");
rmSync(generated, { force: true, recursive: true });

const inputs = loadComputationInputs(root);
const engine = await openConfiguredEngine(inputs.astronomy);
for (const city of selectCities(inputs.cities, "all")) {
  writeCityYear(
    generated,
    buildCityYear({
      city,
      engine,
      settings: inputs.astronomy,
      thiyajyam: inputs.thiyajyam,
      year: 2027,
    }),
  );
}

const committedNames = readdirSync(committed).sort(compareText);
const generatedNames = readdirSync(generated).sort(compareText);
let failed = false;
if (committedNames.join("\n") !== generatedNames.join("\n")) {
  process.stderr.write("data/2027 file list differs from a fresh compute\n");
  failed = true;
}
for (const name of committedNames) {
  const rightPath = join(generated, name);
  if (
    !existsSync(rightPath) ||
    !readFileSync(join(committed, name)).equals(readFileSync(rightPath))
  ) {
    process.stderr.write(`differs ${name}\n`);
    failed = true;
  }
}

const rows = committedNames.map((name) => {
  const digest = createHash("sha256")
    .update(readFileSync(join(committed, name)))
    .digest("hex");
  return `${digest}  ${name}`;
});
rows.sort(compareText);
const digest = createHash("sha256").update(rows.join("\n")).digest("hex");
if (failed) {
  process.exitCode = 1;
} else {
  process.stdout.write(
    `data/2027 sha256=${digest} files=${String(rows.length)}\n`,
  );
}
