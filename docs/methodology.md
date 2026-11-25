# Panchangam calculation

Phase 2 computes the 2027 daily record for 16 cities. It does not draw the site, and it does not read the reference calendars. The rules below are the ones the program actually uses. Several of them are switches, because the Tamil month boundary and a few observance rules still have to be checked against those calendars in Phase 3.

## Time

Tamil Nadu cities use India Standard Time, UTC+5:30 (`Asia/Kolkata`). Singapore, Colombo, Kuala Lumpur, Jaffna, and Dubai are printed in their own civil time:

| Zone                | Offset |
| ------------------- | ------ |
| `Asia/Kolkata`      | +05:30 |
| `Asia/Colombo`      | +05:30 |
| `Asia/Singapore`    | +08:00 |
| `Asia/Kuala_Lumpur` | +08:00 |
| `Asia/Dubai`        | +04:00 |

None of these zones observes daylight-saving time. A test walks every day of 2027 at 00:00, 06:00, 12:00, and 18:00 UTC and checks that the IANA offset stays on the table. Jaffna uses `Asia/Colombo`.

Instants are stored as integer UTC milliseconds. The host clock is never read. A published time is an ISO-8601 local time with a numeric offset and whole seconds, for example `2027-01-15T06:35:06+05:30`.

The event search keeps a bracket until it is at most one second wide, then publishes the midpoint rounded to the nearest second. A tie at half a second rounds toward positive infinity (`Math.round`). The published instant is within one second of the crossing.

Julian day is the usual civil conversion from UTC:

```text
JD = UTC milliseconds / 86_400_000 + 2_440_587.5
```

Worked example: 15 January 2027, 06:30:00 IST is 01:00:00 UTC, and that instant is JD 2461420.5416666665. The same formula gives JD 2451545.0 for 1 January 2000, 12:00:00 UTC. Round-trip through this conversion and back to civil time is exact at whole seconds.

## Astronomy settings

`data/astronomy.json` is checked by a Zod schema. The committed defaults are:

| Setting           | Default             | Also implemented                   |
| ----------------- | ------------------- | ---------------------------------- |
| Ayanamsa          | True Chitra         | Lahiri, Krishnamurti               |
| Lunar node        | mean                | true                               |
| Sunrise           | apparent            | Hindu, disc centre with refraction |
| Positions         | geocentric apparent | no other mode in this phase        |
| Tamil month start | `sunset`            | `sunrise`, `civil-date`            |
| Year              | 2027 only           | the command rejects any other year |

Positions come from Swiss Ephemeris 2.10.03 through the WebAssembly package `@kuntay/swisseph` 0.2.2. The planetary file `ephe/sepl_18.se1` and the lunar file `ephe/semo_18.se1` are the 1800–2399 DE441 files. Their SHA-256 sums are in `ephe/checksums.sha256`, and a test checks them. If a calculation does not actually use those files, it throws instead of silently falling back to the Moshier theory.

Apparent sunrise is the standard astronomical sunrise: upper limb on the horizon, refraction at 1013.25 hPa and 15 °C, and the city's elevation for the dip of the horizon. Against `astronomy-engine` 2.1.19 this agrees to better than 10 seconds for every supported city on 15 January, 21 March, 21 June, and 21 December 2027. The acceptance gate is one minute.

Hindu sunrise is the Swiss Ephemeris Hindu-rising flag: disc centre, no refraction, ecliptic latitude ignored. On these cities it falls about 3.5 to 4 minutes earlier than apparent sunrise. Disc-centre with refraction sits between the two. Phase 3 should pick the definition that matches the reference sites. The default remains apparent because that is the sunrise a civil clock is compared with.

Sidereal longitude is tropical longitude minus the selected ayanamsa. At 1 January 2000 12:00 UTC the Swiss files give tropical Sun 280.368919° and tropical Moon 223.323751°. Lahiri ayanamsa there is 23.853222°. The same instants agree with astronomy-engine to better than 5 arcseconds for the Sun and 10 arcseconds for the Moon. That check is also run at 12 April 1992 00:00 UTC and 15 January 2027 00:00 UTC.

The lunar node is computed and tested, but it is not a column of the day record. Rahu Kalam does not use it.

## Naazhigai

One naazhigai is 24 minutes. One vinazhigai is 24 seconds. Sixty vinazhigai make one naazhigai. The published count is the whole units inside the interval, plus the leftover seconds, so the three numbers reconstruct the duration exactly after it has been truncated to a second.

| Duration   | Naazhigai | Vinazhigai | Remainder |
| ---------- | --------- | ---------- | --------- |
| 0          | 0         | 0          | 0         |
| 24 seconds | 0         | 1          | 0         |
| 25 seconds | 0         | 1          | 1 second  |
| 24 minutes | 1         | 0          | 0         |
| 60 minutes | 2         | 30         | 0         |
| 80 minutes | 3         | 20         | 0         |

Naazhigai are counted from that morning's sunrise. Lagna irupu is the time from sunrise until the sidereal ascendant leaves the sign that is rising at sunrise. The timetable then lists the next sign boundaries until that same sign begins again. On a uniform sky that starts at 10° of Mesham, the first row is the 80-minute example above. Real ascendants are not uniform; Chennai on 15 January 2027 has only 5 vinazhigai and 3 seconds of Dhanusu left at sunrise.

## Day record

`pnpm compute --year 2027 --city chennai` writes `data/2027/chennai.json`. `--city all` writes all 16 cities. Each file is canonical JSON: keys sorted by UTF-16 code unit, integers only (coordinates are fixed four-decimal strings), LF endings, and a trailing newline.

A civil date runs from its sunrise to the next sunrise. The thithi, nakshatra, yogam, or karanam at sunrise is the one that rules the date. `repeatsNextDay` is true when that interval is still running at the next sunrise. `skipped` lists intervals that begin and end strictly inside the sunrise-to-sunrise window, so no sunrise falls in them. On 19 January 2027 in Chennai, Shukla Ekadashi rules at sunrise and Shukla Dvadashi is skipped: it runs from 07:50 to 04:42 the next morning, before the next sunrise.

Thithi is each 12° of sidereal Moon minus Sun, from Shukla Pratamai through Amavasai. Nakshatra is each 13°20' of sidereal Moon, with four padas. Yogam is each 13°20' of Sun plus Moon. Karanam is each 6° of elongation: Kimstughnam, then Bava through Vishti eight times, then Shakuni, Chatushpadam, and Nagavam.

Rahu Kalam, Yamagandam, and Kuligai split the time from sunrise to sunset into eight equal parts. The part numbers, Sunday through Saturday, are:

|            | Sun | Mon | Tue | Wed | Thu | Fri | Sat |
| ---------- | --- | --- | --- | --- | --- | --- | --- |
| Rahu       | 8   | 2   | 7   | 5   | 6   | 4   | 3   |
| Yamagandam | 5   | 4   | 3   | 2   | 1   | 7   | 6   |
| Kuligai    | 7   | 6   | 5   | 4   | 3   | 2   | 1   |

The three parts of one weekday are distinct. Before rounding, each window is exactly one eighth of daylight. After rounding to a second, the published length is within one second of that.

Soolam and its parigaram:

| Weekday            | Soolam | Parigaram |
| ------------------ | ------ | --------- |
| Sunday, Friday     | west   | east      |
| Monday, Saturday   | east   | west      |
| Tuesday, Wednesday | north  | south     |
| Thursday           | south  | north     |

Chandrashtamam is the nakshatra eight places on from the Moon's nakshatra, counting the current one as the first. Ashwini therefore gives Poosam. Revathi gives Punarpoosam.

## Tamil month and year

The Tamil month changes when the sidereal Sun enters the next rashi. Chithirai is Mesham, and the months follow in order through Panguni.

`tamilMonthStart` decides which civil date is day 1:

- `sunrise`. Day 1 is the first civil date whose sunrise is at or after the sankranti. If the Sun enters the rashi before sunrise, that date is day 1. If it enters after sunrise, the next date is day 1.
- `civil-date`. Day 1 is the local civil date of the sankranti instant, whether or not sunrise has passed.
- `sunset`, the committed choice. Day 1 is the first civil date whose sunset is at or after the sankranti. A sankranti after sunset belongs to the next date.

Phase 3 compared these with the Tamil day numbers on the muhurtham pages. Sunrise matches Thai and misses the later months. Civil date matches those later months and makes 14 January Thai 1, while the pages make 15 January Thai 1. Sunset matches every month the pages actually cross, once the ayanamsa is True Chitra. Under that pair, Chennai's Thai 1 is 15 January 2027 and Chithirai 1 is 14 April 2027. The 60-year name changes on Chithirai 1. The cycle is anchored so that the Chithirai which falls in Gregorian 1987 is Prabhava. 2024 is Krodhi, 2026–27 is Parabhava, and 2027–28 is Plavanga. January through 13 April 2027 is therefore Parabhava; from 14 April it is Plavanga.

Mithuna sankranti in 2027 falls a few seconds before Chennai sunset and after sunset in Colombo, Jaffna, Singapore, and Kuala Lumpur. Aani 1 is 15 June in Chennai and 16 June in those four cities. That is the same rule, not a per-day patch.

## Special days

Amavasai, Pournami, and Sashti use the sunrise rule above. If that thithi contains no sunrise, the civil date that fully contains it is still marked, with rule `contained`. Sashti sets `skanda` only for Shukla Sashti.

Ekadashi is city-dependent. Arunodaya is four naazhigai (96 minutes) before local sunrise. The date is Ekadashi when the thithi at arunodaya is Shukla or Krishna Ekadashi (`rule: "arunodaya"`). If an Ekadashi interval sits entirely between one arunodaya and the next, that date is marked `contained`. In 2027 this already moves a date between cities: Chennai observes 30 July, Dubai observes 29 July. Singapore and Kuala Lumpur differ from Chennai on 3 March, 25/26 October, and, for Singapore, 9/10 December as well.

Pradosham is the evening when Trayodashi overlaps the two muhurtas before sunset. A muhurta here is two naazhigai, so the window is the 96 minutes ending at sunset.

Karthigai is the date whose sunrise falls in Karthigai nakshatra, or the date that fully contains that nakshatra if no sunrise does. `deepam` is set when that observance is also Pournami and the Tamil month is Karthigai.

## Hijri

The Hijri date is the tabular (arithmetical) Islamic calendar from _Calendrical Calculations_: epoch RD 227015, which is 19 July 622 Gregorian, and leap years where `(11 * year + 14) mod 30 < 11`. That is the set 2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29 of each 30-year cycle. Months alternate 30 and 29 days, and a leap year gives Dhu al-Hijjah 30 days.

Worked result: 15 January 2027 is 6 Shaban 1448.

Umm al-Qura is Plan B. It is a published Saudi table, not a closed formula, and it can differ by a day from the tabular calendar. Phase 2 does not embed that table and does not fetch it. If the reference sites follow Umm al-Qura, a later change can add the table as data.

## Thiyajyam

`data/manual/thiyajyam-offsets.json` has one row per nakshatra. The status is `pending`, and every start and duration is `null`. The schema rejects a pending row that contains a number, and it rejects a `ready` table that still has a null.

The function that will use the table measures naazhigai from the start of the nakshatra: the window begins `startNaazhigai` after that instant and lasts `durationNaazhigai`. No offsets were invented. Until the file is `ready`, every day record has:

```json
"thiyajyam": { "end": null, "nakshatra": null, "start": null, "status": "pending" }
```

## Choices locked in Phase 3

The comparison is [docs/accuracy/2027.md](accuracy/2027.md). The records are in [docs/decisions](decisions).

- Ayanamsa is True Chitra. Lahiri nakshatra ends sit about two minutes later. True Chitra is what puts the Mithuna sankranti just before Chennai sunset, which is the month start the muhurtham pages use.
- Sunrise stays apparent. On 15 January the sheet prints 06:34 and the engine prints 06:35:06.
- Tamil month start is `sunset`, as above.
- The node is still unused in the day record. It stays mean.
- Ekadashi stays arunodaya. Pradosham stays 96 minutes before sunset. The month table matches 23 of 25 Ekadashi dates and all 25 Pradosham dates. The two Ekadashi differences are 18 January versus 19 January, and 29 July versus 30 July. The 19 January sheet is labelled Vaishnava Ekadashi, which is the date the engine marks.
- Hijri stays tabular. The collected pages do not print a Hijri day, so there is no site column to switch to Umm al-Qura.
- Positions stay geocentric. A topocentric Moon was not required to match the month starts.
- Thiyajyam stays pending. The 15 January sheet prints `தியாஜ் 03.00` and does not print a start and an end. Filling 27 offsets from that one figure would be an invention.
- City coordinates are unchanged. Kanyakumari uses Nagercoil, 8.1833 N, 77.4119 E, elevation 40 m.

The daily-sheet clock for Saptami on 15 January is 09:43. The engine, and the published Lahiri panchangs that were read the same day, say 14:13. Thithi does not depend on ayanamsa. That clock was not patched.

## Regenerate

From the repository root:

```bash
pnpm compute --year 2027 --city chennai
pnpm compute --year 2027 --city all
pnpm check:data
```

`pnpm check:data` computes all 16 cities again and fails if any byte in `data/2027` differs.
