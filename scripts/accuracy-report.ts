import { writeFileSync } from "node:fs";

import { buildAccuracyReport } from "../src/lib/reference/report";

const report = buildAccuracyReport(process.cwd());
writeFileSync("docs/accuracy/2027.md", report);
process.stdout.write("wrote docs/accuracy/2027.md\n");
