# ga4-product-analytics

**The usual way of analysing this store's funnel undercounts its buyers. This project measures how much, shows what it changes (when to send a cart reminder), and checks which of its own recommendations this store has enough traffic to test.**

Data: Google's public GA4 e-commerce sample (`bigquery-public-data.ga4_obfuscated_sample_ecommerce`), the Google Merchandise Store, 1 Nov 2020 – 31 Jan 2021: 360,129 sessions of real traffic that Google partly obfuscated for public use.

## The finding

A funnel built from this export is usually computed **per visit**: a cart only "converts" if the purchase happens in the same session. Following each shopper across visits instead, with a 21-day follow-up so late carts aren't unfairly counted as lost:

| | Per visit (usual) | Per shopper | |
|---|---|---|---|
| Cart → purchase | 18.8% | **22.0%** | the usual number understates it by **15%** |
| Buyers who finished on a **later** visit | invisible | **688 of 2,180 (32%)** | median **40 hours** after the cart; 1 in 10 after 22+ days |
| Shoppers who left a cart and came back by 24 h | n/a | **48%** of eventual returners | the basis for reminder timing |
| New buyers who bought on their **first** visit | n/a | 50% (20% on the 2nd, 18% on the 4th or later) | |

## …and what it changes

| Recommendation | Can this store test it? (alpha 0.05, power 0.8) |
|---|---|
| Cart reminder about 24 h after a shopper leaves (+2 points recovered) | **Yes, in ~7 weeks** (819 open carts a week) |
| Fix the product-page → cart step | **Not on Bags pages alone** (413 views a week: a +1-point lift needs **71 weeks**). **Site-wide, yes: ~9 weeks** |
| Paid-search holdout (detect a 0.3-point drop) | Only with a long, ~24-week geographic holdout |

The one-page memo (**[reports/memo.md](reports/memo.md)**) explains each recommendation and sizes it. How to present the project in 60 seconds, with likely interview questions: **[docs/pitch.md](docs/pitch.md)**. Every number traces to **[reports/findings.md](reports/findings.md)**. The interactive version is `reports/dashboard.html` (download it and open it in a browser): drag the reminder slider and the test-length slider to see the trade-offs live.

The standard analysis is all there too: conversion 1.35% (95% CI 1.31–1.38%), the biggest leak at product page → cart (80% never add), returning visitors converting 4.6× as often as new ones, device not mattering (mobile 1.39% vs desktop 1.32%), and referral earning $1.31 per session against paid search's $0.58.

**What makes it trustworthy:** the per-shopper numbers use a censoring-safe cohort, and my first quick estimate (23%) was corrected to 22.0% once late carts were excluded. Power BI's DAX reproduces the Python numbers exactly. Session revenue and item revenue agree within $55. And 15 tests pin each definition, including a later-visit buyer counting per shopper but not per visit, and the sample-size formula matching the textbook value.

## How it works

```mermaid
flowchart LR
    BQ[(BigQuery<br/>GA4 public sample<br/>~4M events)] -->|2 queries, dry-run costed first<br/>1.96 GB scanned| P[data/*.parquet<br/>360k sessions, 10k category-days]
    P --> D[DuckDB SQL<br/>ga4/analysis.py]
    D --> F[findings.md]
    D --> M[memo.md<br/>+ recommendations]
    D --> J[journeys.py<br/>per-shopper + censoring]
    D --> E[experiments.py<br/>A/B power]
    D --> H[dashboard.html]
    P --> PB[Power BI project<br/>same metrics in DAX]
```

- **Extract once, analyse locally.** Two BigQuery queries turn about 4 million raw events into one row per session (device, country, first-touch channel, landing page, engagement, every funnel step, revenue) and one row per category per day. Each query is **dry-run first** to show bytes scanned, with a hard cap of 20 GB; the real run scanned 1.96 GB, under 0.2% of BigQuery's free monthly allowance. Everything after that is local DuckDB SQL: free, fast and repeatable.
- **Two funnels, on purpose.** *Closed*: a session counts at a step only if it passed every earlier step. *Open*: any session with the event. The gap between them (2,848 vs 4,848 purchases) is the cross-visit behaviour the memo builds a recommendation on.
- **Honest statistics.** Wilson 95% intervals on every conversion rate, and a two-proportion z-test for mobile vs desktop. The memo's wording follows the test: it won't call a gap real when it isn't, and it won't "size" a gap that runs the other way. Tests guard both rules.
- **A cross-check inside the data.** Session-level purchase revenue ($362,165) and item-level revenue ($362,110) come from different parts of the GA4 export and agree within $55.

## Power BI

`powerbi/GA4Funnel.pbip` is a Power BI Project (text-based, Git-friendly): a semantic model in TMDL (sessions, items, a date table, funnel steps) with DAX measures (conversion with Wilson confidence bounds, revenue per session, average order, the closed-funnel steps), and a report page with headline cards, the funnel, revenue per session by channel, sessions per day, and a device slicer.

**It reproduces the Python numbers exactly**: 360,129 sessions, 1.35% conversion, $74.70 average order, funnel 360,129 → 77,020 → 15,173 → 5,959 → 3,858 → 2,848, and identical revenue per session for every channel. Two independent engines, DuckDB SQL and Power BI's DAX, agree.

To open it: run the extract first, open `GA4Funnel.pbip` in Power BI Desktop, set the `DataFolder` parameter to your `data\` folder (Transform data → Edit parameters) if it differs, then click **Refresh**. Power BI projects don't store data, so the first open is always empty until refreshed.

## What the sample can't tell you (and the report says so)

- 21% of sessions have a channel Google obfuscated (`<Other>`, `(data deleted)`); channel is the visitor's *first* touch, not each visit's.
- Category names differ between "viewed" and "purchased" events for some products (17% of revenue sits in categories with almost no recorded views), so cart-per-view is only reported where views are real.
- Segment differences are observational. Recommendation 1 is written as an A/B test, not a promise.

## Run it

```bash
python -m venv .venv
.venv/Scripts/activate                  # Windows;  source .venv/bin/activate elsewhere
pip install -e ".[bigquery,dev]"

python -m ga4 login --project <your-gcp-project>   # browser sign-in once; credentials stay in .secrets/ (gitignored)
python -m ga4 all                                  # extract (cost-checked) -> findings, memo, dashboard
pytest -q                                          # 15 tests, offline
```

Or double-click **`run.bat`** on Windows. Any Google account works with a free BigQuery sandbox project; no billing is needed for this dataset.

## Tests

15 tests run offline on hand-built sessions where every right answer is known in advance: following the shopper finds the later-visit buyer the visit funnel misses, a cart on the last day is excluded (censoring), the return curve counts only carts left open, the sample size matches Fleiss's formula (3,841 per arm for 10% → 12%), Wilson interval against the textbook value, the two-proportion test, closed vs open funnel counts, channel mapping, the mobile-vs-desktop sizing, cohort retention maths (week 0 = 100%; unseen weeks are blank, not 0), "checkout → purchase is a true rate", "the device sentence never sizes a gap that runs the other way", and the cross-visit data-quality check.

---

Built by Karthikeya Mogulluri. Data © Google, from the public BigQuery dataset `ga4_obfuscated_sample_ecommerce`.
