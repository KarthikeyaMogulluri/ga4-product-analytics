"""Follow the person, not the visit.

The common way to build a funnel from the GA4 BigQuery export is per session: a
cart counts as converted only if the purchase happens in the same visit. Shoppers
don't behave like that. This module follows each user_pseudo_id across visits and
measures what the per-session view misses.

Censoring
---------
A shopper who adds to cart on 30 January can't be seen coming back in February:
the data stops. Curves and user-level rates therefore use a *follow-up cohort*:
users whose first cart is at least FOLLOW_UP_DAYS before the last day in the data,
so every one of them had the same chance to return.

Known blind spot
----------------
user_pseudo_id is a browser/device cookie. A shopper who carts on a phone and buys
on a laptop is two "users", so even the user-level numbers here are a lower bound.
"""

from __future__ import annotations

FOLLOW_UP_DAYS = 21
CURVE_HOURS = [1, 3, 6, 12, 24, 48, 72, 120, 168, 240, 336, 504]

COHORT = f"""
with u as (
    select user_pseudo_id,
           min(session_start) filter (where added_to_cart = 1) as first_cart,
           min(session_start) filter (where purchased = 1)     as first_buy,
           min(session_start) filter (where viewed_item = 1)   as first_view,
           min(session_start)                                  as first_seen,
           bool_or(new_user)                                   as seen_as_new
    from sessions group by 1
),
bounds as (select max(session_start) as last_ts from sessions)
select u.*,
       first_cart is not null
         and first_cart <= (select last_ts from bounds) - interval {FOLLOW_UP_DAYS} days as followable
from u
"""


def session_vs_user(con) -> dict:
    """The same step, measured per visit and per person (follow-up cohort)."""
    s_cart, s_cart_buy = con.execute(
        "select sum(added_to_cart), sum(added_to_cart * purchased) from sessions").fetchone()
    s_view, s_view_cart = con.execute(
        "select sum(viewed_item), sum(viewed_item * added_to_cart) from sessions").fetchone()
    r = con.execute(f"""
        with c as ({COHORT})
        select
          count(*) filter (where followable)                                              as carters,
          count(*) filter (where followable and first_buy >= first_cart)                  as buyers,
          count(*) filter (where followable and first_buy = first_cart)                   as same_visit,
          count(*) filter (where followable and first_buy > first_cart)                   as later_visit,
          count(*) filter (where first_view is not null
                             and first_view <= (select max(session_start) from sessions) - interval {FOLLOW_UP_DAYS} days) as viewers,
          count(*) filter (where first_view is not null and first_cart >= first_view
                             and first_view <= (select max(session_start) from sessions) - interval {FOLLOW_UP_DAYS} days) as view_then_cart
        from c""").fetchone()
    carters, buyers, same_visit, later_visit, viewers, view_then_cart = (int(x or 0) for x in r)
    sess = s_cart_buy / s_cart if s_cart else 0.0
    user = buyers / carters if carters else 0.0
    return {
        "follow_up_days": FOLLOW_UP_DAYS,
        "cart_to_purchase": {"per_session": sess, "per_user": user,
                             "understatement_points": user - sess,
                             "understatement_relative": (user - sess) / user if user else 0.0,
                             "carting_users": carters, "buying_users": buyers,
                             "bought_same_visit": same_visit, "bought_later_visit": later_visit},
        "view_to_cart": {"per_session": s_view_cart / s_view if s_view else 0.0,
                         "per_user": view_then_cart / viewers if viewers else 0.0,
                         "viewing_users": viewers},
    }


def return_curve(con) -> dict:
    """Of carters who did NOT buy on the cart visit, the share who have bought t hours later."""
    rows = con.execute(f"""
        with c as ({COHORT}),
        open_carts as (
            select first_cart, first_buy from c
            where followable and (first_buy is null or first_buy > first_cart)
        )
        select count(*),
               {", ".join(f"count(*) filter (where first_buy <= first_cart + interval {h} hours)" for h in CURVE_HOURS)}
        from open_carts""").fetchone()
    n = int(rows[0])
    shares = [int(v) / n if n else 0.0 for v in rows[1:]]
    delays = con.execute(f"""
        with c as ({COHORT})
        select quantile_cont(epoch(first_buy) - epoch(first_cart), 0.25) / 3600,
               quantile_cont(epoch(first_buy) - epoch(first_cart), 0.50) / 3600,
               quantile_cont(epoch(first_buy) - epoch(first_cart), 0.90) / 3600,
               count(*)
        from c where followable and first_buy > first_cart""").fetchone()
    eventual = shares[-1]
    return {"open_carts": n, "hours": CURVE_HOURS, "bought_by": shares,
            # of the shoppers who will come back within the follow-up window, how many are back by t
            "share_of_eventual_returners": [s / eventual if eventual else 0.0 for s in shares],
            "delay_hours": {"p25": float(delays[0] or 0), "median": float(delays[1] or 0), "p90": float(delays[2] or 0)},
            "later_buyers": int(delays[3] or 0)}


def visits_to_purchase(con, cap: int = 6) -> dict:
    """For new users who bought: on which visit did they first buy? (1 = first ever visit)."""
    rows = con.execute(f"""
        with buyers as (
            select user_pseudo_id, min(session_start) as first_buy
            from sessions where purchased = 1 group by 1
        ),
        new_users as (
            select user_pseudo_id from sessions group by 1
            having min(case when new_user then session_start end) = min(session_start)
        ),
        n as (
            select b.user_pseudo_id, count(*) as visit_no
            from buyers b join new_users using (user_pseudo_id)
            join sessions s on s.user_pseudo_id = b.user_pseudo_id and s.session_start <= b.first_buy
            group by 1
        )
        select least(visit_no, {cap}) as v, count(*) from n group by 1 order by 1""").fetchall()
    total = sum(c for _, c in rows)
    return {"buyers": total, "cap": cap,
            "distribution": [{"visit": int(v), "label": f"{v}+" if v == cap else str(v), "buyers": int(c),
                              "share": c / total if total else 0.0} for v, c in rows]}


def everything(con) -> dict:
    return {"session_vs_user": session_vs_user(con), "return_curve": return_curve(con),
            "visits_to_purchase": visits_to_purchase(con)}
