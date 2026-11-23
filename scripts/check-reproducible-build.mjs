import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

const dist = join(process.cwd(), "dist");

function compareText(left, right) {
  if (left < right) {
    return -1;
  }
  if (left > right) {
    return 1;
  }
  return 0;
}

function treeRows() {
  const files = [];

  function walk(directory) {
    const entries = readdirSync(directory).sort(compareText);
    for (const entry of entries) {
      const full = join(directory, entry);
      if (statSync(full).isDirectory()) {
        walk(full);
      } else {
        files.push(full);
      }
    }
  }

  walk(dist);
  const rows = files.map((file) => {
    const rel = relative(dist, file).split(sep).join("/");
    const digest = createHash("sha256")
      .update(readFileSync(file))
      .digest("hex");
    return `${digest}  ${rel}`;
  });
  rows.sort(compareText);
  return rows;
}

function digestOf(rows) {
  return createHash("sha256").update(rows.join("\n")).digest("hex");
}

function build() {
  rmSync(dist, { force: true, recursive: true });
  execFileSync("pnpm", ["build"], {
    env: {
      ...process.env,
      ASTRO_TELEMETRY_DISABLED: "1",
      SOURCE_DATE_EPOCH: "1732320000",
      TZ: "Asia/Kolkata",
    },
    stdio: "inherit",
  });
}

function snapshot() {
  const rows = treeRows();
  if (rows.length === 0) {
    process.stderr.write("dist is empty\n");
    return null;
  }
  return { digest: digestOf(rows), rows };
}

function writeDifference(first, second) {
  process.stderr.write(
    `dist bytes differ first=${first.digest} files=${String(first.rows.length)} second=${second.digest} files=${String(second.rows.length)}\n`,
  );
  const secondRows = new Set(second.rows);
  for (const row of first.rows) {
    if (!secondRows.has(row)) {
      process.stderr.write(`only first: ${row}\n`);
    }
  }
  const firstRows = new Set(first.rows);
  for (const row of second.rows) {
    if (!firstRows.has(row)) {
      process.stderr.write(`only second: ${row}\n`);
    }
  }
}

build();
const first = snapshot();
if (first === null) {
  process.exitCode = 1;
} else {
  build();
  const second = snapshot();
  if (second === null || first.digest !== second.digest) {
    if (second !== null) {
      writeDifference(first, second);
    }
    process.exitCode = 1;
  } else {
    process.stdout.write(
      `reproducible sha256=${first.digest} files=${String(first.rows.length)}\n`,
    );
  }
}
