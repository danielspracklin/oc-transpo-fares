# OC Transpo adult fares, 1996 to 2026

This repo gathers OC Transpo fares for adults since 1996. It covers cash, tickets, Presto and both monthly and annual passes. Every fare is explicitly sourced, usually to the Internet Archive.

I have not included student, youth, senior, Community Pass, EquiPass, DayPass, or single express fares.

This is an independent project and isn't affiliated with OC Transpo or the City of Ottawa.

## Overview

- **`data/fares.csv`** contains one row each time a fare changed.
- **`data/monthly.csv`** contains the fare as of the first day of each month.

```r
library(readr)
fares   <- read_csv("data/fares.csv")
monthly <- read_csv("data/monthly.csv")
```

## Data dictionary

| Column | Meaning |
|---|---|
| `product` | See the next table |
| `price` | Fare, in dollars. Blank means the product was discontinued |
| `effective_date` | When the fare took effect. Nearly all rows are populated; blank rows mean I could not find an explicit effective date, but could usually narrow down a range |
| `changed_after`, `changed_by` | The change happened between these two days, if `effective_date` is blank |
| `first_seen`, `last_seen` | First and last times this fare was mentioned. Fare change announcements are always equal to `first_seen` |
| `n_sightings` | Number of records showing this fare |
| `source_url` | The page the fare comes from |
| `source_type` | `wayback_page` (archived page), `wayback_json` (archived fare data feed) or `city_document` (City budget) |
| `note` | Claude-generated caveats and supporting links |

| Product | Meaning |
|---|---|
| `cash` | One ride on a regular route, paid in cash. The meaning of "regular" changes when express routes are discontinued in January 2017 |
| `tickets` | One ride paid with paper tickets (usually two tickets; price reflects cost of ride, not of ticket) |
| `presto` | One ride paid with a Presto card, from 2012 onward |
| `pass` | Monthly pass for regular routes, or for all routes from 2017 onward |
| `pass_express` | Monthly pass for all routes, including express. Ended January 1, 2017 |
| `pass_annual`, `pass_annual_express` | Annual versions of the two passes, sold from 2006 to 2011 |

## Other files

- `monthly.csv`: `prepaid_single` is the Presto fare when it exists, and the ticket fare beforehand.
  The `breakeven_trips` columns are the monthly pass price divided by the price of one ride.
- `annual.csv`: the cost of the annual pass versus twelve monthly passes.
- `one_time_costs.csv`: photo ID and Presto card prices. These are not included in the break-even figures. A Presto card is needed for the Presto fare and Presto passes, and photo ID was needed for the old paper monthly passes.
- `cpi.csv`: Consumer Price Index, all items, not seasonally adjusted (2002 = 100) for Ottawa and Canada.
- `observations.csv`: what the parser read from each archived page.
- `manual.csv`, `notes.csv`, `excluded.csv`: hand-entered prices, caveats, and pages left out and why.

## Limitations

- I am missing some observations between December 1999 and January 2001, resulting in some blank rows in `monthly.csv`.
- Internet Archive data from 2016 to 2018 don't explicitly list fares. I used the archived data feed and the City of Ottawa's 2018 draft transit budget instead. A May 2019 snapshot of OC Transpo's website confirmed the 2018 prices.
- Since August 1, 2025, the cost of a month of single rides on a Presto card is capped at the monthly pass price.
- I assume in `monthly.csv` that if a fare is constant between two archives, then it did not change in between.

## Rebuilding

```
python3 scripts/build.py    # fares.csv
python3 scripts/panel.py    # monthly.csv
python3 scripts/annual.py   # annual.csv
```

## Credits

- Archived pages: [Internet Archive Wayback Machine](https://web.archive.org/)
- Inflation: adapted from Statistics Canada, [Table 18-10-0004-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401),
  vectors v41692882 and v41690973, December 2026. This does not constitute an endorsement by Statistics Canada of this product.
- LABcrabs and Zesty-pizza's [chart of OC Transpo fares, 1996–2018](https://commons.wikimedia.org/wiki/File:OC_Transpo_price_history.png) on Wikimedia Commons

## Licence

- **Data** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); please credit
  "Daniel Spracklin, OC Transpo adult fares, 1996–2026". The full text is in `data/LICENSE`
- **Inflation data** (`data/cpi.csv`): from Statistics Canada, under the
  [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence)
- **Code** (`scripts/`): MIT. The full text is in `LICENSE`
