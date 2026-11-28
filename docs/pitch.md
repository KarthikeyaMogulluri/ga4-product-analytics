# How to present this project

## The 60-second version

> "I analysed three months of the Google Merchandise Store's real Google Analytics 4 data, 360,000 sessions from BigQuery.
>
> The usual way to build a funnel from this data is per visit: a cart only counts as converted if the purchase happens in the same visit. I followed each shopper across visits instead, and that changes the answer. Cart conversion is **22%**, not the 18.8% the per-visit funnel reports, and **a third of buyers** come back to finish on a later visit, a median of 40 hours later. The standard view counts all of them as abandoned carts.
>
> That changes the recommendations. Half of the shoppers who come back do it within 24 hours, so I'd send a cart reminder at about 24 hours. Then I checked whether each recommendation can actually be tested at this store's traffic. A Bags-page fix, which looked like the obvious win, would need **71 weeks** to show a 1-point lift. So I recommend testing the change site-wide, where it takes about 9 weeks. The reminder test takes about 7."

Then open `reports/dashboard.html` and drag the two sliders: reminder timing, and test length per recommendation.

## Questions you'll likely get, and honest answers

**"Why not just use GA4's own funnel report?"**
GA4's funnel exploration can count users rather than sessions. But when you build a funnel yourself from the raw BigQuery export, the natural unit is the session, so it's easy to measure per visit without deciding to. That's the comparison here. The point isn't that GA4 is wrong; it's that the unit of analysis changes the answer, and you have to choose it deliberately.

**"Isn't 'user' just a cookie?"**
Yes: `user_pseudo_id` is per browser. Someone who carts on a phone and buys on a laptop still looks like two people, so 22.0% is a lower bound. The real gap is bigger, not smaller.

**"How did you make sure late carts didn't bias it?"**
Censoring. A cart made on 30 January can't be seen converting in February, so the per-shopper numbers only use carts with at least 21 days of follow-up. My first quick estimate without that rule was 23%; with it, 22.0%.

**"How do you know the numbers are right?"**
Three independent checks. Power BI's DAX reproduces the Python numbers exactly. Session-level and item-level revenue agree within $55. And 15 tests pin each definition on hand-built data where the right answer is known in advance.

**"What's the minimum detectable effect?"**
The smallest change a test can reliably detect, given traffic and test length (here alpha 0.05, power 0.8, Fleiss's formula). If the change you hope for is smaller than that, a "no difference" result means nothing. That's why the Bags-only test is a waste of time and the site-wide test isn't.

**"What would you do with more time?"**
Validate the reminder timing with an actual A/B test. Model time-to-purchase as a survival curve, segmented by device and channel. Look for cross-device journeys, which this data can't show.

## Three things to stress

1. **The unit of analysis is a decision.** Per visit vs per shopper changes the headline number by 15%.
2. **Recommendations come with a test plan.** Each one says whether this store's traffic can confirm it.
3. **Self-correction is part of the method.** The censoring fix, the first estimate that was revised, and a recommendation (Bags) that was downgraded after the power check.
