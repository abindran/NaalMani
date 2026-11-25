import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

function files(dir) {
  const found = [];
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) {
      found.push(...files(path));
    } else if (name.endsWith(".html")) {
      found.push(path);
    }
  }
  return found;
}

const pages = files("dist");
let missing = 0;
for (const name of [
  "sitemap.xml",
  "robots.txt",
  "og.svg",
  "sw.js",
  "manifest.webmanifest",
  "naalmani-2027.ics",
]) {
  try {
    statSync(join("dist", name));
  } catch {
    process.stderr.write(`missing dist/${name}\n`);
    missing += 1;
  }
}
let robots;
let sitemap;
try {
  robots = readFileSync("dist/robots.txt", "utf8");
  sitemap = readFileSync("dist/sitemap.xml", "utf8");
} catch {
  robots = "";
  sitemap = "";
}
let headers;
let redirects;
try {
  headers = readFileSync("dist/_headers", "utf8");
  redirects = readFileSync("dist/_redirects", "utf8");
} catch {
  headers = "";
  redirects = "";
}
if (
  !headers.includes("X-Content-Type-Options: nosniff") ||
  headers.includes("unsafe-eval")
) {
  process.stderr.write("dist/_headers is missing the launch policy\n");
  missing += 1;
}
let ics;
try {
  ics = readFileSync("dist/naalmani-2027.ics", "utf8");
} catch {
  ics = "";
}
if (
  !ics.includes("BEGIN:VCALENDAR") ||
  !ics.includes("DTSTAMP:20241123T000000Z")
) {
  process.stderr.write("calendar file is missing a fixed stamp\n");
  missing += 1;
}
if (!redirects.includes("/tamil-calendar /tamil-calendar/2027/ 301")) {
  process.stderr.write("dist/_redirects is missing the year redirect\n");
  missing += 1;
}
if (!robots.includes("Sitemap: https://naalmani.uyil.org/sitemap.xml")) {
  process.stderr.write("robots.txt has no sitemap\n");
  missing += 1;
}
for (const page of pages) {
  const html = readFileSync(page, "utf8");
  const title = /<title>([^<]*)<\/title>/.exec(html)?.[1] ?? "";
  const description =
    /<meta name="description" content="([^"]*)"/.exec(html)?.[1] ?? "";
  if (
    html.includes("Sample") ||
    html.includes("later phase") ||
    html.includes("cloudflareinsights")
  ) {
    process.stderr.write(`unexpected text in ${page}\n`);
    missing += 1;
  }
  if (!html.includes("<main") || !html.includes('lang="')) {
    process.stderr.write(`missing main or lang in ${page}\n`);
    missing += 1;
  }
  if (
    !title.includes("Tamil Daily Calendar") ||
    title.length > 60 ||
    description.length === 0 ||
    description.length > 160 ||
    !html.includes('property="og:title"') ||
    !html.includes("application/ld+json")
  ) {
    process.stderr.write(
      `meta ${page} title=${String(title.length)} description=${String(description.length)}\n`,
    );
    missing += 1;
  }
  const relative = `/${page.slice("dist/".length).replace(/index\.html$/, "")}`;
  const loc =
    relative === "/"
      ? "https://naalmani.uyil.org/"
      : `https://naalmani.uyil.org${relative}`;
  if (!sitemap.includes(`<loc>${loc}</loc>`)) {
    process.stderr.write(`sitemap missing ${loc}\n`);
    missing += 1;
  }
  for (const match of html.matchAll(/href="(\/[^"#?]*)"/g)) {
    const href = match[1];
    if (
      href === undefined ||
      href.startsWith("/cities/") ||
      href.startsWith("/favicon")
    ) {
      continue;
    }
    const target = href.endsWith("/")
      ? join("dist", href, "index.html")
      : join("dist", href);
    try {
      statSync(target);
    } catch {
      process.stderr.write(`missing ${href} from ${page}\n`);
      missing += 1;
    }
  }
}
if (missing > 0) {
  process.stderr.write(`${String(missing)} link problems\n`);
  process.exitCode = 1;
} else {
  process.stdout.write(`links ok pages=${String(pages.length)}\n`);
}
