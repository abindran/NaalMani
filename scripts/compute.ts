import {
  parseComputeArgs,
  COMPUTE_USAGE,
  errorText,
} from "../src/lib/pipeline/args";
import {
  loadComputationInputs,
  selectCities,
  writeCityYear,
} from "../src/lib/pipeline/files";
import {
  buildCityYear,
  openConfiguredEngine,
} from "../src/lib/pipeline/generate";

try {
  const request = parseComputeArgs(process.argv.slice(2), process.cwd());
  if (request.kind === "help") {
    process.stdout.write(COMPUTE_USAGE);
  } else {
    const inputs = loadComputationInputs(process.cwd());
    const engine = await openConfiguredEngine(inputs.astronomy);
    for (const city of selectCities(inputs.cities, request.cityId)) {
      const file = buildCityYear({
        city,
        engine,
        settings: inputs.astronomy,
        thiyajyam: inputs.thiyajyam,
        year: request.year,
      });
      const path = writeCityYear(request.outDirectory, file);
      process.stdout.write(`wrote ${path} days=${String(file.days.length)}\n`);
    }
  }
} catch (error: unknown) {
  process.stderr.write(`${errorText(error)}\n`);
  process.exitCode = 1;
}
