import { robotsTxt } from "../lib/site/seo";

import type { APIRoute } from "astro";

export const GET: APIRoute = ({ site }) => {
  if (site === undefined) {
    throw new Error("Set site in astro.config.ts.");
  }
  return new Response(robotsTxt(site.origin), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
};
