"""Can each recommendation actually be tested at this store's traffic?

For a two-arm A/B test on a conversion rate (two-sided alpha = 0.05, power = 0.80):

  n per arm = ( z_a * sqrt(2 * pbar * (1 - pbar)) + z_b * sqrt(p1 (1-p1) + p2 (1-p2)) )^2 / (p2 - p1)^2

(Fleiss's formula, the one most sample-size calculators use.) The *minimum detectable
effect* (MDE) for a given test length is the smallest lift whose required n fits in
the traffic available. A recommendation whose expected lift is below the MDE can't
be confirmed or refuted by a test, however good the idea is.
"""

from __future__ import annotations

import math

Z_ALPHA = 1.959964      # two-sided 5%
Z_BETA = 0.841621       # 80% power


def n_per_arm(p1: float, p2: float) -> float:
    if p1 == p2:
        return math.inf
    pbar = (p1 + p2) / 2
    a = Z_ALPHA * math.sqrt(2 * pbar * (1 - pbar))
    b = Z_BETA * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return (a + b) ** 2 / (p2 - p1) ** 2


def mde(p: float, n: float, upward: bool = True) -> float:
    """Smallest absolute change from baseline p detectable with n units per arm (bisection)."""
    lo, hi = 1e-6, (1 - p - 1e-9) if upward else (p - 1e-9)
    if n_per_arm(p, p + hi if upward else p - hi) > n:
        return math.nan                                   # not detectable at any size
    for _ in range(100):
        mid = (lo + hi) / 2
        if n_per_arm(p, p + mid if upward else p - mid) <= n:
            hi = mid
        else:
            lo = mid
    return hi


def weeks_needed(p: float, lift: float, weekly_units: float, arms: int = 2) -> float:
    return n_per_arm(p, p + lift) * arms / weekly_units


def plans(con, journeys: dict, weeks_in_data: float) -> list[dict]:
    """One row per recommendation: baseline, traffic, and what a test could detect."""
    bags = con.execute("""
        select sum(item_events) filter (where event_name = 'view_item'),
               sum(item_events) filter (where event_name = 'add_to_cart')
        from items where item_category = 'Bags'""").fetchone()
    bag_views, bag_carts = (bags[0] or 0), (bags[1] or 0)
    s_views, s_carts = con.execute("select sum(viewed_item), sum(viewed_item * added_to_cart) from sessions").fetchone()
    paid_n, paid_k = con.execute(
        "select count(*), sum(purchased) from sessions where channel = 'Paid search'").fetchone()
    cvu = journeys["session_vs_user"]["cart_to_purchase"]
    open_carts = journeys["return_curve"]["open_carts"]
    follow_weeks = weeks_in_data - journeys["session_vs_user"]["follow_up_days"] / 7
    rows = [
        {"id": "bags", "name": "Bags product pages → add to cart",
         "unit": "Bags product views", "baseline": bag_carts / bag_views if bag_views else 0.0,
         "weekly_units": bag_views / weeks_in_data, "target_lift": 0.01,
         "why_target": "+1 point, the lift the memo's sizing used"},
        {"id": "sitewide", "name": "All product pages → add to cart (site-wide test)",
         "unit": "sessions that view a product", "baseline": s_carts / s_views if s_views else 0.0,
         "weekly_units": s_views / weeks_in_data, "target_lift": 0.01,
         "why_target": "+1 point on every product page"},
        {"id": "reminder", "name": "Cart reminder → purchase (shoppers who leave without buying)",
         "unit": "carting users who left without buying", "baseline": journeys["return_curve"]["bought_by"][-1],
         "weekly_units": open_carts / max(1.0, follow_weeks), "target_lift": 0.02,
         "why_target": "+2 points of carts recovered, a typical cart-email effect size to plan around"},
        {"id": "paid", "name": "Paid search holdout → conversion",
         "unit": "paid-search sessions", "baseline": (paid_k or 0) / paid_n if paid_n else 0.0,
         "weekly_units": paid_n / weeks_in_data, "target_lift": -0.003,
         "why_target": "a 0.3-point drop if paid traffic is switched off (is it really driving sales?)"},
    ]
    for r in rows:
        up = r["target_lift"] >= 0
        r["mde_by_weeks"] = {w: mde(r["baseline"], r["weekly_units"] * w / 2, upward=up) for w in (2, 4, 8, 13, 26)}
        r["weeks_for_target"] = weeks_needed(r["baseline"], r["target_lift"], r["weekly_units"])
        w = r["weeks_for_target"]
        r["verdict"] = ("testable in a month" if w <= 4 else "testable in a quarter" if w <= 13
                        else "testable in half a year" if w <= 26 else "not testable at this traffic")
        r["cart_to_purchase_user"] = cvu["per_user"] if r["id"] == "reminder" else None
    return rows
