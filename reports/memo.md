# Memo: this store measures its funnel one visit at a time, and that hides its buyers

**Data:** 360,129 sessions, 2020-11-01 to 2021-01-31 (GA4 public sample). **Conversion:** 1.35% of sessions buy; revenue $362,165.

**The headline:** the usual funnel, built per visit, says 18.8% of carts become purchases. Following each shopper across visits says **22.0%**. 32% of buyers come back to finish on a later visit (median 40 hours later), and a per-visit funnel counts every one of them as a lost cart. Any decision priced on the per-visit number undervalues the cart by about 15%.

## What the data says

1. **The biggest leak is between "viewed a product" and "added to cart".** Only 19.7% of sessions that reached the first go on to the second: 61,847 sessions lost there.
   Only 21.4% of sessions ever view a product, and 4.2% reach the cart.
2. **Mobile (1.39%) and desktop (1.32%) convert at practically the same rate (p = 0.05).** Device is not where buyers are lost.
3. **Channels differ in value per visit**: Referral earns $1.31 per session, Paid search $0.58.
4. **Returning visitors convert 4.6× as often as new ones** (3.10% vs 0.68%).

## Recommendations

**1. Send a cart reminder about 24 hours after a shopper leaves, and measure it as a test.** 8,302 shoppers left with items in their cart, and only 7.4% came back to buy within three weeks. Of those who did come back, 48% returned within 24 hours and 62% within 48 hours. So by 24 hours about half of the natural returners have already come back on their own, and the reminder won't take credit for purchases that were going to happen anyway. Meanwhile the other half of the returners, plus everyone who would never have come back, can still be reached. *Testable:* with 819 such shoppers a week, a reminder that recovers 2 more points (7.4% → 9.4%) can be confirmed in about **7 weeks** against a no-reminder group. Measure it per shopper over 21 days, not per visit; a per-visit report would miss the very purchases the reminder is meant to create.

**2. Improve the product page → cart step site-wide, using Bags only to decide *what* to change.** 80% of sessions that view a product never add to cart. Bags pages are the clearest weak spot: 9.9% of views become add-to-carts, against 38.5% for Campus Collection and 27.2% for Drinkware. **But a Bags-only A/B test cannot work at this traffic:** with about 413 Bags views a week, detecting even a 1-point lift would take **71 weeks**, and a full quarter can only detect a 2.4-point jump. So learn from the Bags pages (what Campus Collection pages do that Bags pages don't), then ship the change to every product page, where 5,860 product-viewing sessions a week make a 1-point lift detectable in about **9 weeks**. *Rough sizing:* +1 point site-wide is about 770 more cart sessions a quarter. If they convert like carting shoppers do (22.0% per person), that's about 169 buyers, roughly $12,600 at the $74.70 average order.

**3. Treat paid search as a budget judgment, not a quick test.** Visitors who first arrived through paid search convert at 0.98% and bring $0.58 per session, the weakest of any channel (referral: $1.31). A holdout that switches it off would need about **24 weeks** to detect a 0.3-point change, because paid traffic is only about 1,190 sessions a week. Either run a long geographic holdout, or decide on cost per acquisition directly. Don't read a two-week pause as proof either way. Channel here is the shopper's *first* touch, and 21% of sessions have an obfuscated channel, so the attribution is incomplete.

*Measure it differently from now on:* report cart conversion **per shopper with a 21-day follow-up**, not per visit. The per-visit number (18.8%) understates the real one (22.0%) by 15%, and every test above depends on measuring the right thing.

*Timing:* the five highest-revenue days were Cyber Monday (2.75% conversion, twice the quarter's 1.35% average) and 9, 10, 15 and 16 December, probably the last safe shipping days before Christmas. Finish the 7–9 week tests before that window, so they don't run through it.

## Caveats

- Public sample with Google's obfuscation: some channels and countries are hidden, and some purchases lack checkout events (see findings.md, Data quality).
- Differences between segments are observational, not experiments. Each recommendation above states whether this store has enough traffic to test it (findings.md, A/B power table).
- Per-person figures use a browser cookie, so cross-device journeys are still invisible; the true gap is larger.
