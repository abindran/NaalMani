# Handover

Naalmani is a static site. Tamil is `/`. English is `/en/`. The public name is `https://naalmani.uyil.org`. The year in this repository is 2027.

## Build

```bash
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install
pnpm verify
pnpm check:data
pnpm check:repro
```

The build writes `dist/`. It does not fetch reference pages and it does not read the host clock. `pnpm collect` is separate and is not part of deploy.

## What is already in git

- Calculated days for 16 cities in `data/2027`.
- Festivals, holidays, muhurtham, and the yearly Rasi Palan text in `data/manual`.
- Small city files in `public/cities/2027` for the city menu.
- Pages, the sitemap, `robots.txt`, and the social image.
- `public/_headers` and `public/_redirects` for Cloudflare Pages.

## What the owner still does

These are not done from the repository. The steps are in the README.

1. Branch protection on `main`, with the required check `verify`.
2. The Cloudflare zone for `uyil.org` and the hostname `naalmani.uyil.org`.
3. A Pages project: production branch `main`, build `pnpm build`, output `dist`.
4. `PUBLIC_CF_BEACON_TOKEN` only if analytics is wanted. Leave it unset to ship the repository build. Do not commit the token.
5. Search Console and Bing, after the hostname answers. Submit `https://naalmani.uyil.org/sitemap.xml`.
6. The Tamil Nadu government holiday order for 2027, when it is published. The 23 holidays in the site are from dailycalendartamil.com. They are not that order.

## Known gaps

Thiyajyam times are empty. Daily and weekly Rasi Palan text is not published. Do not invent either.

2028 is a new year of data. It is not a setting in this repository.
