import { sitePathnames } from "../lib/site/content";
import { sitemapXml } from "../lib/site/seo";

import type { APIRoute } from "astro";

export const GET: APIRoute = ({ site }) => {
  if (site === undefined) {
    throw new Error("Set site in astro.config.ts.");
  }
  return new Response(sitemapXml(site.origin, sitePathnames()), {
    headers: { "Content-Type": "application/xml; charset=utf-8" },
  });
};
