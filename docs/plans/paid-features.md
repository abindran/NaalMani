# Paid and account features

These are not built. The site in this repository has no accounts, no database, no ads, and no payments. This note is the boundary so a later change does not smuggle one of them into the static build.

## Accounts

An account would mean a sign-in, a password or a hosted login, and a record of who the visitor is. Naalmani does not have that. The browser may remember the theme and the city in `localStorage`. That stays on the device.

A later account system would be a separate service. It would not be a secret in this repository, and it would not run inside `pnpm build`. The static pages would keep working when that service is down.

## Cloudflare D1

D1 is a database. It would only matter if the site stored something per person: a saved city list, a note, or a purchase. That storage needs an account to know whose row it is, and a Worker to read and write it. The current output is `static`. Do not add `@astrojs/cloudflare` to turn the calendar into a Worker.

If D1 is ever used:

- The calendar pages stay files. The database is not the source of the panchangam.
- The schema, the queries, and the backups are designed before any table is created.
- No database URL is committed.
- A visitor can still open a day page with the database unavailable.

## AdSense

AdSense loads a third-party script and reads the page for an ad. That script is not in the content security policy as an ad host, and it is not in the repository. Turning it on also changes the privacy page, because a new company would receive the visit.

Do not add the script, a publisher id, or a placeholder slot that still requests ads. A later decision has to name the publisher id's home (an environment variable, not git), the pages that would show an ad, and the privacy text. Until that decision, the pages stay free of ad requests.

## Razorpay

Razorpay takes a payment. It needs a business account, a key id, a key secret, and a server that checks the payment. The secret must never be in the pages or in git. A button in the static HTML cannot safely confirm that a payment succeeded.

There is no price, no checkout, and no webhook in this repository. A later paid feature would be specified with the amount, what the person receives, the refund rule, and the server that verifies the signature. The calendar pages would remain readable without paying.
