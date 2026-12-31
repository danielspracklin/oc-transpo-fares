# OC Transpo fares, 1996 to 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25837231.svg)](https://doi.org/10.5281/zenodo.25837231)

This repo gathers OC Transpo fares since 1996, including cash, tickets, Presto, monthly passes, and annual passes. It covers the following user groups: adults, students, youth, seniors, low-income riders, and U-Pass.

Every fare is explicitly sourced, nearly always to an OC Transpo page archived by the Internet Archive. I independently reviewed the fares and dates against these sources. In some cases I made assumptions based on contextual information, like when the school year starts, or whether an OC Transpo page might have been updated after the fact. Where I could find one, I also link an official City of Ottawa document that corroborates the fare, and I independently reviewed a sample of these documents for accuracy.

The repo is on GitLab at https://gitlab.com/danielspracklin/oc-transpo-fares. A copy is mirrored at https://github.com/danielspracklin/oc-transpo-fares. Please open issues on GitLab.

This is an independent project and isn't affiliated with OC Transpo or the City of Ottawa.

## Overview

- **`data/fares.csv`** contains one row each time an adult fare changed.
- **`data/monthly.csv`** contains the adult fare as of the first day of each month.
- **`data/fares_reduced.csv`** and **`data/monthly_reduced.csv`** provide the same information for student, youth, senior, Community, EquiPass, and U-Pass fares. These have changed substantially in name and eligibility over the years, so use the results carefully.

The other files in `data/` are supporting tables, and you likely won't need them unless you want to replicate the pipeline.

## Limitations

### General

- DayPass, child, rural express, Access pass and single express fares are not yet included.
- Prices exclude temporary changes, such as [free transit in December 2021](https://hunt-club.ca/meetings/2021-12-06_councillors_report.pdf) and the [discounts after the 2008-09 transit strike](https://hunt-club.ca/minutes/reports/mcm0903.html).
- Free transfers do not count as an extra ride for break-even calculation purposes.
- Since August 1, 2025, the cost of a month of single rides on a Presto card is capped at the monthly pass price. From then on, `breakeven_trips_prepaid` is the approximate number of rides after which further rides that month are free.
- Seniors ride free on some days, which isn't reflected in the prices.
- Annual pass prices are for a full year, although there was a pro-rata discount for individuals who purchased later in the year.
- I assume that if a fare is the same in two archived pages, it did not change in between, unless the pages are more than three years apart. I didn't read _every_ archived page, so I could have missed a short-lived change. Further, if a fare changed on a known date, I assume the old fare lasted until then, as long as I last saw it no more than 400 days earlier. Otherwise, the months in between are blank in `monthly.csv` and `monthly_reduced.csv`.

### Data gaps

- There are some gaps in 2000 that I haven't yet been able to fill.
- Internet Archive snapshots of the main fare pages from May 2016 to 2018 don't include prices. For that period, I mostly used the archived data feed and the City of Ottawa's 2018 draft transit budget instead. I could confirm the 2018 prices using a May 2019 OC Transpo snapshot.
- 101 prices don't yet have an official City of Ottawa document as a second source.

### U-Pass

- OC Transpo's website appears to contain incorrect U-Pass prices for two school years. In 2020-21, it kept showing $218.03 after the price was cut to $212.71 partway through the year. In 2025-26, it showed $240.52, which matches a proposed price increase that was apparently never charged (universities and the City's budget give a lower price, $234.80). For September 2026, I used the universities' $240.67 rather than OC Transpo's $240.68.
- U-Pass prices don't include Carleton University's administrative fee of about $4 to $6 per fall and winter period.
- There was no summer U-Pass before 2016, or in 2020, so `upass` is blank in `monthly_reduced.csv` for May to August of those years.

## Rebuilding

```
python3 scripts/build.py           # fares.csv
python3 scripts/build.py reduced   # fares_reduced.csv
python3 scripts/panel.py           # monthly.csv and monthly_reduced.csv
python3 scripts/annual.py          # annual.csv
```

## How to cite

Spracklin, D. (2026). *OC Transpo fares, 1996–2026* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25837231

## Credits

- Archived pages: [Internet Archive Wayback Machine](https://web.archive.org/)
- Inflation: adapted from Statistics Canada, [Table 18-10-0004-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401),
  vectors v41692882 and v41690973, December 2026. This does not constitute an endorsement by Statistics Canada of this product.
- LABcrabs and Zesty-pizza's [chart of OC Transpo fares, 1996–2018](https://commons.wikimedia.org/wiki/File:OC_Transpo_price_history.png) on Wikimedia Commons

## Licence

- **Data** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); please credit
  "Daniel Spracklin, OC Transpo fares, 1996–2026". The full text is in `data/LICENSE`
- **Inflation data** (`data/cpi.csv`): from Statistics Canada, under the
  [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence)
- **Code** (`scripts/`): MIT. The full text is in `LICENSE`

## Data dictionary

All prices are in Canadian dollars. Dates are `YYYY-MM-DD` and months are `YYYY-MM`.

### `data/fares.csv`

| Column | Meaning |
|---|---|
| `product` | See the next table |
| `price` | Fare, in dollars; blank if `status` is `discontinued` |
| `status` | `active` if the row has a price, including a past price. `discontinued` means the row is the end of the product's availability. Depending on the product, `effective_date` is either the first day it was no longer sold, or the day after the final pass expired |
| `effective_date` | When the fare took effect. Nearly all rows are populated; blank rows mean I could not find an explicit effective date, but could usually narrow down a range (see `changed_after` and `changed_by`) |
| `changed_after`, `changed_by` | If `effective_date` is blank, I was able to identify that the change happened between these two days; either may be blank |
| `first_seen`, `last_seen` | Dates of the first and last records showing this fare. `first_seen` can be earlier than `effective_date` if the fare was announced in advance |
| `n_sightings` | Number of records showing this fare |
| `source_url` | The webpage the fare comes from |
| `source_type` | `wayback_page` (archived page), `wayback_json` (archived fare data feed) or `city_document` (City of Ottawa budget) |
| `note` | Claude-generated caveats and supporting links |
| `city_source_url` | A City of Ottawa document that gives the same price, other than the one in `source_url`. Blank if I didn't find one |
| `city_source_type` | `approved` (Council approved the price, or the Transit Commission did, for the 2000 fares), `recommended` (the Transit Commission recommended the price, but I didn't find Council's approval) or `listed` (a City document gives it as an existing price) |
| `city_approval_url` | For `approved` prices, the minutes that record the vote. These often don't print the price itself. Blank for the 2012 U-Pass, because those minutes are missing and a later staff report describes the approval |
| `city_source_note` | Claude-generated description of what the City document shows. For seven prices without a document, it gives the average increase that Council approved |

| Product | Meaning |
|---|---|
| `cash` | One ride on a regular route, paid in cash. Express routes cost more until January 2017, when the express premium was eliminated |
| `tickets` | One ride paid with paper tickets (usually two tickets; price reflects cost of ride, not of ticket) |
| `presto` | One ride paid with a Presto card, from 2012 onward |
| `pass` | Monthly pass for regular routes, or for all routes from January 2017 onward |
| `pass_express` | Monthly pass for regular and express routes. Rural express routes could cost extra. Ended January 1, 2017 |
| `pass_annual`, `pass_annual_express` | Annual versions of passes, sold from 2006 to 2011 |

### `data/monthly.csv`

One row per month. A blank fare means the product wasn't sold or I couldn't identify its price.

| Column | Meaning |
|---|---|
| `month` | Fares as of the first day of this month |
| `cash`, `tickets`, `presto`, `pass`, `pass_express` | Price of each product, as defined above |
| `prepaid_single` | The Presto fare when it exists, and the ticket fare beforehand |
| `breakeven_trips_prepaid` | `pass` divided by `prepaid_single`. This gives you the number of rides per month at which the pass costs the same as paying per ride |
| `breakeven_trips_cash` | `pass` divided by `cash` |

### `data/fares_reduced.csv`

The columns are the same as in `fares.csv`. `source_type` can also be `university_page` (a university's U-Pass page).

| Product | Meaning |
|---|---|
| `student_pass`, `student_pass_express` | Monthly pass for full-time students, for regular routes, or for regular and express routes. Open to students of any age until June 2012, then only to those aged 13 to 19. Ended January 1, 2017 |
| `student_semester`, `student_semester_express` | Four-month pass for post-secondary students, sold from 2005 to 2012. Includes an additional "pass protection" cost from September 2006 |
| `student_annual`, `student_annual_express` | Student pass for the school year, September to August. The last such pass was for the 2011-12 school year |
| `youth_pass` | Monthly pass for everyone 19 and under. This replaced the student pass on January 1, 2017, and ended September 1, 2025 |
| `senior_pass`, `senior_annual` | Monthly and annual passes for people 65 and older. I was only able to identify annual prices from 2008 to 2011 |
| `senior_presto` | Discounted single ride for people 65 and older, paid with a Presto card. Introduced in July 2012; before that, seniors paid the adult fare |
| `senior_cash` | The same, paid in cash. Introduced in July 2012 and ended January 1, 2025; since then, there is no senior discount for cash |
| `community_pass`, `community_single` | Monthly pass (from March 2006) and single ride (from 2019) for people who receive [Ontario Disability Support Program](https://www.ontario.ca/page/ontario-disability-support-program) (ODSP) benefits. Until the end of 2016, Para Transpo customers could also buy the pass, whether or not they received ODSP; in January 2017, those not on ODSP were given a separate Access pass at the same price |
| `equipass`, `equipass_single` | Monthly pass (from April 2017) and single ride (from 2018) for people whose family income is below the federal low-income threshold. OC Transpo recommends that ODSP recipients use the cheaper Community pass instead |
| `upass` | U-Pass price per four-month semester, from September 2010. Paid through tuition by full-time students at participating universities and colleges (University of Ottawa and Carleton University from 2010 onward; Saint Paul University from 2013; Algonquin College from September 2015) |

### `data/monthly_reduced.csv`

One row per month. A blank price means the product wasn't sold or I couldn't identify its price. Student semester passes, annual passes and express passes are excluded.

| Column | Meaning |
|---|---|
| `month` | Fares as of the first day of this month |
| `student_pass`, `youth_pass`, `senior_pass`, `community_pass`, `equipass`, `upass`, `senior_presto`, `senior_cash`, `community_single`, `equipass_single` | Price of each product, as defined above. `upass` is per semester |
| `adult_pass` | `pass` from `monthly.csv` |
| `student_pass_discount`, `youth_pass_discount`, `senior_pass_discount`, `community_pass_discount`, `equipass_discount`, `upass_discount` | Discount from the adult pass, as a fraction (so 0.25 is 25% off). The U-Pass price is divided by four first, since its full price covers a postsecondary semester |

### `data/pass_protection.csv`

Loss and theft coverage for semester and annual passes. It was optional at first, then built into semester passes. Optional coverage is not included in any other file.

| Column | Meaning |
|---|---|
| `pass` | Which product it applied to |
| `price` | Price of the coverage, in dollars |
| `type` | `optional` or `included` (already part of the pass price) |
| `first_seen` | First record showing this price |
| `source_url`, `note` | As in `fares.csv` |

### `data/annual.csv`

The cost of the annual pass versus twelve monthly passes, for 2006 to 2011. One row per year and type of pass.

| Column | Meaning |
|---|---|
| `year` | Calendar year (since the annual pass ran from January to December) |
| `type` | `regular` (`pass_annual` versus `pass`) or `express` (`pass_annual_express` versus `pass_express`) |
| `annual_price` | Full-year price of the annual pass, as sold in January. People who bought an annual pass later in the year received a pro-rata discount for at least some of the years in question. I used the price on January 25, as OC Transpo explicitly indicated that it was the last day to pay full price in 2011 |
| `per_month` | `annual_price` divided by 12 |
| `twelve_monthly_passes` | Total price of that year's twelve monthly passes |
| `saving` | `twelve_monthly_passes` minus `annual_price` |
| `saving_pct` | `saving` as a percentage of `twelve_monthly_passes` |
| `breakeven_annual_prepaid`, `breakeven_annual_cash` | Rides per month at which the annual pass costs the same as paying per ride, with prepaid or cash fares. Blank for express, since single express fares aren't included |
| `breakeven_monthly_prepaid`, `breakeven_monthly_cash` | The same for twelve monthly passes |

### `data/one_time_costs.csv`

Photo ID and Presto card prices. These are not included in the break-even figures. A Presto card is needed for the Presto fare and Presto passes, and photo ID was needed for the old paper monthly passes.

| Column | Meaning |
|---|---|
| `item` | `photo_id` or `presto_card` |
| `price` | Price of the card, in dollars |
| `effective_date`, `changed_after`, `changed_by` | As in `fares.csv` |
| `first_seen`, `last_seen` | First and last dates of the records showing this price |
| `ended` | Last day the item was needed, if it no longer is |
| `source_url`, `note` | As in `fares.csv` |

### `data/cpi.csv`

| Column | Meaning |
|---|---|
| `month` | Month |
| `cpi_ottawa`, `cpi_canada` | Consumer Price Index for Ottawa–Gatineau (Ontario part) and Canada, all items, not seasonally adjusted (2002 = 100) |

### `data/inputs/observations.csv`

This contains the parser's output from each archived page. Blank rows mean that the parser did not identify anything on the page.

| Column | Meaning |
|---|---|
| `page` | Address of the page, simplified so that captures of the same page match |
| `timestamp` | When the Wayback Machine captured it (`YYYYMMDDhhmmss`) |
| `original` | Exact address captured. The archived copy is at `https://web.archive.org/web/<timestamp>/<original>` |
| `effective_text` | Effective date as written on the page |
| `pass`, `pass_express`, `cash`, `presto`, `pass_annual`, `pass_annual_express` | Price of each product, as defined above |
| `ticket_unit` | Price of one paper ticket |
| `tickets_per_ride` | Tickets needed for one ride. Multiplied by `ticket_unit`, this gives `tickets` in `fares.csv` |

### `data/inputs/manual.csv`

Prices entered by hand, from sources the parser can't read.

| Column | Meaning |
|---|---|
| `product`, `price` | As in `fares.csv`. A blank price means the product was discontinued |
| `effective_date` | When the fare took effect, if the source says so |
| `observed` | Date of the source |
| `source_url`, `source_type`, `note` | As in `fares.csv` |

### `data/inputs/notes.csv`

Caveats and corrections applied to `fares.csv`.

| Column | Meaning |
|---|---|
| `product`, `price` | The row of `fares.csv` to change |
| `clear_effective` | If filled in, removes the effective date and gives a range instead. Not currently used |
| `set_effective` | If filled in, replaces the effective date |
| `source_url` | If filled in, replaces the source with a clearer one |
| `note` | Text added to `note` in `fares.csv` |

### `data/inputs/city_sources.csv`

The City documents added to `fares.csv` and `fares_reduced.csv`.

| Column | Meaning |
|---|---|
| `product`, `price` | The row to add the document to |
| `date` | That row's `effective_date`, or `changed_by` if `effective_date` is blank |
| `city_source_url`, `city_source_type`, `city_approval_url`, `city_source_note` | As in `fares.csv` |

### `data/inputs/*_reduced.csv`

Interpret `observations_reduced.csv`, `manual_reduced.csv` and `notes_reduced.csv` as above, with the following differences:

- `observations_reduced.csv` has one price column for each reduced-fare product. Pages with no reduced fares are left out.
- `notes_reduced.csv` has an extra column, `set_changed_by`, which replaces `changed_by`. I use it for student annual passes, which I assume were available by September, even if OC Transpo's webpage did not explicitly say so.

`captures_reduced.csv` lists the archived pages I read in addition to those in `observations.csv`. Its columns have the same definitions as `observations.csv`.

### `data/inputs/excluded.csv`

| Column | Meaning |
|---|---|
| `timestamp` | Capture in `observations.csv` that is left out of `fares.csv` and `fares_reduced.csv` |
| `reason` | Reason for exclusion |
