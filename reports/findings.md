# GA4 e-commerce: findings

Google Merchandise Store, 2020-11-01 to 2021-01-31 (GA4 public obfuscated sample).

## Headline

- **360,129 sessions** from 270,154 users; engagement rate 88.9%.
- **Conversion 1.35%** of sessions (95% CI 1.31%–1.38%); 4,848 purchasing sessions.
- **Revenue $362,165**: $75 per purchasing session, $1.01 per session.

## Funnel (all sessions)

Closed funnel: a session counts at a step only if it also reached every earlier step.

| Step | Sessions (closed) | % of all sessions | From previous step | Lost at this step | Sessions with the event (open) |
|---|---|---|---|---|---|
| Viewed a product | 77,020 | 21.39% | 21.4% | 283,109 | 77,020 |
| Added to cart | 15,173 | 4.21% | 19.7% | 61,847 | 15,188 |
| Began checkout | 5,959 | 1.65% | 39.3% | 9,214 | 11,106 |
| Entered payment | 3,858 | 1.07% | 64.7% | 2,101 | 6,815 |
| Purchased | 2,848 | 0.79% | 73.8% | 1,010 | 4,848 |

**2,000 of 4,848 purchases (41%) happen in a session that did not itself go view → cart → checkout**: the shopper built the cart in an earlier visit and came back to pay. A single-session funnel cannot see those journeys, which is why the closed funnel ends at 2,848 while 4,848 sessions purchased.

## Segments

Cart rate = sessions with an add-to-cart. Checkout→purchase = of sessions that began checkout, the share that purchased in that same session.

### Device

| Segment | Sessions | Conversion (95% CI) | Revenue/session | Cart rate | Checkout→purchase |
|---|---|---|---|---|---|
| desktop | 208,942 | 1.32% (1.27%–1.37%) | $1.00 | 4.2% | 43.0% |
| mobile | 143,185 | 1.39% (1.33%–1.46%) | $1.03 | 4.2% | 44.5% |
| tablet | 8,002 | 1.30% (1.07%–1.57%) | $0.82 | 4.0% | 43.3% |

### First-touch channel

| Segment | Sessions | Conversion (95% CI) | Revenue/session | Cart rate | Checkout→purchase |
|---|---|---|---|---|---|
| Organic search | 122,841 | 1.10% (1.04%–1.16%) | $0.85 | 3.9% | 39.5% |
| Direct | 83,459 | 1.29% (1.22%–1.37%) | $0.95 | 4.2% | 42.9% |
| Unknown (obfuscated) | 74,687 | 1.62% (1.54%–1.72%) | $1.15 | 4.6% | 46.9% |
| Referral | 63,524 | 1.66% (1.57%–1.76%) | $1.31 | 4.6% | 47.9% |
| Paid search | 15,618 | 0.98% (0.84%–1.15%) | $0.58 | 3.6% | 39.1% |

### New vs returning

| Segment | Sessions | Conversion (95% CI) | Revenue/session | Cart rate | Checkout→purchase |
|---|---|---|---|---|---|
| New users | 261,238 | 0.68% (0.65%–0.71%) | $0.47 | 3.4% | 29.8% |
| Returning users | 98,891 | 3.10% (3.00%–3.21%) | $2.43 | 6.4% | 59.7% |

### Top countries by sessions

| Segment | Sessions | Conversion (95% CI) | Revenue/session | Cart rate | Checkout→purchase |
|---|---|---|---|---|---|
| United States | 158,155 | 1.34% (1.28%–1.40%) | $1.02 | 4.3% | 43.2% |
| India | 33,769 | 1.33% (1.21%–1.46%) | $1.04 | 4.1% | 44.8% |
| Canada | 26,824 | 1.45% (1.32%–1.60%) | $1.22 | 4.4% | 45.2% |
| United Kingdom | 11,327 | 1.33% (1.14%–1.56%) | $1.01 | 4.1% | 45.2% |
| France | 7,162 | 1.42% (1.17%–1.73%) | $0.93 | 4.1% | 48.1% |
| Spain | 6,667 | 1.48% (1.22%–1.80%) | $1.15 | 4.2% | 43.0% |
| Germany | 6,393 | 1.27% (1.02%–1.57%) | $0.83 | 3.7% | 43.3% |
| China | 6,258 | 1.28% (1.03%–1.59%) | $1.06 | 4.5% | 43.5% |
| Taiwan | 6,057 | 1.32% (1.06%–1.64%) | $0.70 | 4.3% | 43.7% |
| Italy | 4,998 | 1.10% (0.85%–1.43%) | $0.99 | 4.2% | 38.5% |

## Mobile vs desktop

Mobile (1.39%) and desktop (1.32%) convert at practically the same rate (difference 0.08 points, 95% CI -0.16 to 0.00, p = 0.05): device is not where buyers are lost.

## Daily pattern

| Day | Sessions | Conversion | Revenue | Note |
|---|---|---|---|---|
| 2020-11-27 | 3,977 | 2.24% | $6,439 | Black Friday |
| 2020-11-30 | 4,583 | 2.75% | $11,944 | Cyber Monday |
| 2020-12-09 | 6,282 | 2.12% | $10,997 | top-5 revenue day |
| 2020-12-10 | 5,993 | 2.17% | $10,893 | top-5 revenue day |
| 2020-12-15 | 5,741 | 2.07% | $10,280 | top-5 revenue day |
| 2020-12-16 | 5,528 | 2.08% | $10,877 | top-5 revenue day |
| 2020-12-25 | 2,645 | 0.64% | $552 | Christmas |

## Weekly retention of new users

| Cohort (week of) | New users | W0 | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2020-11-02 | 16,729 | 100.0% | 4.2% | 2.0% | 1.4% | 1.2% | 1.1% | 0.7% | 0.2% | 0.2% |
| 2020-11-09 | 14,811 | 100.0% | 5.7% | 2.4% | 1.7% | 1.8% | 0.9% | 0.5% | 0.2% | 0.4% |
| 2020-11-16 | 17,100 | 100.0% | 5.2% | 2.8% | 2.0% | 1.5% | 0.5% | 0.3% | 0.3% | 0.3% |
| 2020-11-23 | 19,295 | 100.0% | 4.7% | 2.2% | 1.3% | 0.6% | 0.4% | 0.4% | 0.4% | 0.3% |
| 2020-11-30 | 21,434 | 100.0% | 5.0% | 2.1% | 0.8% | 0.5% | 0.6% | 0.4% | 0.3% | 0.3% |
| 2020-12-07 | 27,970 | 100.0% | 3.1% | 0.9% | 0.6% | 1.0% | 0.5% | 0.4% | 0.3% |  |
| 2020-12-14 | 24,476 | 100.0% | 2.8% | 0.9% | 1.2% | 0.9% | 0.5% | 0.4% |  |  |
| 2020-12-21 | 17,215 | 100.0% | 2.5% | 1.1% | 0.9% | 0.6% | 0.4% |  |  |  |
| 2020-12-28 | 16,463 | 100.0% | 2.4% | 0.9% | 0.6% | 0.4% |  |  |  |  |
| 2021-01-04 | 22,681 | 100.0% | 3.1% | 1.2% | 0.8% |  |  |  |  |  |
| 2021-01-11 | 21,260 | 100.0% | 3.6% | 1.4% |  |  |  |  |  |  |
| 2021-01-18 | 20,472 | 100.0% | 4.0% |  |  |  |  |  |  |  |
| 2021-01-25 | 19,258 | 100.0% |  |  |  |  |  |  |  |  |

## Product categories (by purchase revenue)

| Category | Views | Add-to-carts | Cart per view | Units sold | Revenue |
|---|---|---|---|---|---|
| Apparel | 7,426 | 1,711 | 23.0% | 5,447 | $171,727 |
| New | 2,448 | 513 | 21.0% | 2,132 | $25,813 |
| Bags | 5,433 | 540 | 9.9% | 1,053 | $23,860 |
| Campus Collection | 3,685 | 1,418 | 38.5% | 2,184 | $20,061 |
| Accessories | 57 | 0 | 0.0% | 2,006 | $17,815 |
| Uncategorized Items | 0 | 0 |  | 810 | $17,394 |
| Shop by Brand | 1,160 | 357 | 30.8% | 1,198 | $16,960 |
| Drinkware | 7,809 | 2,125 | 27.2% | 1,104 | $15,807 |
| Lifestyle | 5,559 | 1,011 | 18.2% | 816 | $13,423 |
| Clearance | 0 | 0 |  | 906 | $11,476 |
| Office | 54 | 12 | 22.2% | 2,075 | $9,078 |
| (not set) | 8,603 | 1,969 | 22.9% | 594 | $7,319 |

## Follow the person, not the visit

Users whose first add-to-cart was at least 21 days before the data ends (so everyone had the same chance to come back): 9,921 carting users.

| Step | Per visit (usual) | Per person | Gap |
|---|---|---|---|
| Cart → purchase | 18.8% | 22.0% | +3.2 points (15% of the true rate) |
| Product view → cart | 19.7% | 21.3% | +1.6 points |

- 688 of 2,180 buyers (32%) bought on a later visit than their first add-to-cart.
- Time from cart to purchase for them: 25% within 5 h, median 40 h, 90% within 22 days.
- Of 8,302 shoppers who left with a cart, 7.4% bought within 21 days. Of those who came back, 48% were back within 24 h, 62% within 48 h, 67% within 72 h.

| Visit of first purchase (new users) | Buyers | Share |
|---|---|---|
| 1 | 1,776 | 49.7% |
| 2 | 730 | 20.4% |
| 3 | 441 | 12.3% |
| 4 | 265 | 7.4% |
| 5 | 152 | 4.3% |
| 6+ | 212 | 5.9% |

*user_pseudo_id is a browser cookie: a shopper who carts on a phone and buys on a laptop still looks like two people, so the per-person numbers are a lower bound.*

## Can each recommendation be tested? (A/B power, alpha 0.05, power 0.8)

| Test | Baseline | Traffic per week | Target change | Weeks needed | Smallest detectable change in 4 / 13 weeks | Verdict |
|---|---|---|---|---|---|---|
| Bags product pages → add to cart | 9.94% | 413 Bags product views | +1.0 pts | 71.0 | 4.5 pts / 2.4 pts | **not testable at this traffic** |
| All product pages → add to cart (site-wide test) | 19.70% | 5,860 sessions that view a product | +1.0 pts | 8.6 | 1.5 pts / 0.8 pts | **testable in a quarter** |
| Cart reminder → purchase (shoppers who leave without buying) | 7.37% | 819 carting users who left without buying | +2.0 pts | 7.4 | 2.8 pts / 1.5 pts | **testable in a quarter** |
| Paid search holdout → conversion | 0.98% | 1,188 paid-search sessions | -0.3 pts | 24.2 | 0.7 pts / 0.4 pts | **testable in half a year** |


Category labels differ between event types in this sample (e.g. a product viewed under one category is purchased under another): 17% of purchase revenue sits in categories with fewer than 100 recorded views, so *cart per view* is only meaningful for categories with real view counts.

## Data quality (what the sample can and can't say)

- 41% of purchasing sessions have no add-to-cart and 3% have no product view in that same session: cross-session journeys, so per-session funnels understate the last steps (see Funnel).
- 3 purchasing sessions have no begin_checkout event (0.1% of purchases): genuine tracking gaps are rare.
- 20.7% of sessions have an obfuscated first-touch channel (`<Other>` / `(data deleted)`).
- 0.8% of sessions have no country.
- 402 purchasing sessions carry zero revenue.
- Channel is the user's first-touch source (GA4 export field `traffic_source`), not the session's own source.
