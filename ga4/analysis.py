"""Analysis: DuckDB SQL over the two extracted Parquet files.

Every number in the findings, the memo and the dashboards comes from a function
here, so each one can be traced to one SQL statement.

Definitions (stated once, used everywhere)
------------------------------------------
* Session      = one (user_pseudo_id, ga_session_id). Conversion = purchasing sessions / sessions.
* Open funnel  = sessions with the event at all.
* Closed funnel= sessions that reached the step AND every step before it, in this
                 order: view_item -> add_to_cart -> begin_checkout -> add_payment_info -> purchase.
                 (add_shipping_info is reported but not used as a step: it is sparse in this sample.)
* Channel      = GA4 user-level FIRST-touch traffic source (traffic_source.*), not the
                 session's own source; the public sample has no session-scoped source.
* New user     = a session with ga_session_number = 1.
* Intervals    = Wilson 95% for proportions; two-proportion z-test for differences.
"""

from __future__ import annotations

import math
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STEPS = [("viewed_item", "Viewed a product"), ("added_to_cart", "Added to cart"),
         ("began_checkout", "Began checkout"), ("added_payment", "Entered payment"),
         ("purchased", "Purchased")]
EVENTS = {"2020-11-27": "Black Friday", "2020-11-30": "Cyber Monday", "2020-12-25": "Christmas"}

VIEWS = """
CREATE OR REPLACE VIEW sessions AS
SELECT s.*,
  CAST(session_date AS DATE)                                    AS day,      -- GA4 event_date (store timezone)
  CAST(date_trunc('week', CAST(session_date AS DATE)) AS DATE)  AS week,
  CASE
    WHEN first_medium = 'organic'                               THEN 'Organic search'
    WHEN first_medium IN ('cpc', 'ppc', 'paidsearch')           THEN 'Paid search'
    WHEN first_medium = 'referral'                              THEN 'Referral'
    WHEN first_medium = '(none)'                                THEN 'Direct'
    WHEN first_medium IS NULL OR first_medium IN ('<Other>', '(data deleted)') THEN 'Unknown (obfuscated)'
    ELSE 'Other'
  END                                                           AS channel,
  coalesce(session_number, 0) = 1                               AS new_user,
  viewed_item                                                   AS c1,
  viewed_item * added_to_cart                                   AS c2,
  viewed_item * added_to_cart * began_checkout                  AS c3,
  viewed_item * added_to_cart * began_checkout * added_payment  AS c4,
  viewed_item * added_to_cart * began_checkout * added_payment * purchased AS c5
FROM read_parquet('{sessions}') s;

CREATE OR REPLACE VIEW items AS
SELECT * FROM read_parquet('{items}');
"""


def connect(data_dir: Path = DATA) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute(VIEWS.format(sessions=(data_dir / "sessions.parquet").as_posix(),
                             items=(data_dir / "items.parquet").as_posix()))
    return con


# ------------------------------------------------------------------ statistics

def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def two_prop_test(k1: int, n1: int, k2: int, n2: int) -> dict:
    """Difference p1 - p2 with a 95% CI (unpooled) and a two-sided z-test p-value (pooled)."""
    p1, p2 = k1 / n1, k2 / n2
    pool = (k1 + k2) / (n1 + n2)
    se0 = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se0 if se0 else 0.0
    pval = math.erfc(abs(z) / math.sqrt(2))
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return {"p1": p1, "p2": p2, "diff": p1 - p2, "ci": (p1 - p2 - 1.96 * se, p1 - p2 + 1.96 * se),
            "z": z, "p_value": pval}


# ------------------------------------------------------------------ analyses

def overview(con) -> dict:
    r = con.execute("""
        select count(*), count(distinct user_pseudo_id), sum(purchased), sum(purchase_events),
               sum(revenue_usd), min(day), max(day), avg(engaged), sum(page_views)
        from sessions""").fetchone()
    sessions, users, buying, orders, revenue, first, last, engaged, pv = r
    lo, hi = wilson(int(buying), int(sessions))
    return {"sessions": int(sessions), "users": int(users), "purchasing_sessions": int(buying),
            "purchase_events": int(orders), "revenue_usd": float(revenue or 0),
            "first_day": str(first), "last_day": str(last), "engagement_rate": float(engaged),
            "conversion": buying / sessions, "conversion_ci": (lo, hi),
            "revenue_per_session": float(revenue or 0) / sessions,
            "aov": float(revenue or 0) / buying if buying else 0.0, "page_views": int(pv)}


def funnel(con, where: str = "true") -> list[dict]:
    n = con.execute(f"select count(*) from sessions where {where}").fetchone()[0]
    out, prev_closed = [], n
    for i, (col, label) in enumerate(STEPS, start=1):
        open_k, closed_k = con.execute(
            f"select sum({col}), sum(c{i}) from sessions where {where}").fetchone()
        open_k, closed_k = int(open_k or 0), int(closed_k or 0)
        out.append({"step": label, "open": open_k, "closed": closed_k,
                    "closed_share_of_sessions": closed_k / n if n else 0.0,
                    "step_conversion": closed_k / prev_closed if prev_closed else 0.0,
                    "drop_off": prev_closed - closed_k})
        prev_closed = closed_k
    return out


def by_segment(con, dim: str, top: int | None = None, min_sessions: int = 500) -> list[dict]:
    rows = con.execute(f"""
        select {dim} as seg, count(*) n, sum(purchased) k, sum(revenue_usd) rev,
               sum(added_to_cart) carts, sum(began_checkout) checkouts,
               sum(began_checkout * purchased) checkout_buys, avg(engaged) engaged
        from sessions group by 1 having count(*) >= {min_sessions}
        order by n desc {f'limit {top}' if top else ''}""").fetchall()
    out = []
    for seg, n, k, rev, carts, checkouts, checkout_buys, engaged in rows:
        lo, hi = wilson(int(k), int(n))
        out.append({"segment": str(seg), "sessions": int(n), "purchasing": int(k),
                    "conversion": k / n, "ci": (lo, hi), "revenue_usd": float(rev or 0),
                    "revenue_per_session": float(rev or 0) / n,
                    "cart_rate": carts / n,
                    # of sessions that began checkout, the share that purchased in that same session
                    "checkout_to_purchase": (checkout_buys / checkouts) if checkouts else 0.0,
                    "engagement_rate": float(engaged)})
    return out


def daily(con) -> list[dict]:
    rows = con.execute("""
        select day, count(*) n, sum(purchased) k, sum(revenue_usd) rev
        from sessions group by 1 order by 1""").fetchall()
    return [{"day": str(d), "sessions": int(n), "purchasing": int(k), "conversion": k / n,
             "revenue_usd": float(rev or 0), "event": EVENTS.get(str(d))} for d, n, k, rev in rows]


def cohorts(con, weeks: int = 8, min_users: int = 200) -> list[dict]:
    """Weekly retention of genuinely new users (first observed session is session #1)."""
    rows = con.execute(f"""
        with firsts as (
            select user_pseudo_id, min(week) as cohort
            from sessions group by 1
            having min(case when new_user then week end) = min(week)
        ),
        activity as (
            select distinct s.user_pseudo_id, f.cohort,
                   cast(datediff('day', f.cohort, s.week) / 7 as int) as k
            from sessions s join firsts f using (user_pseudo_id)
        )
        select cohort, k, count(*) users
        from activity where k between 0 and {weeks}
        group by 1, 2 order by 1, 2""").fetchall()
    first_day = con.execute("select min(day) from sessions").fetchone()[0]
    table: dict = {}
    for cohort, k, users in rows:
        table.setdefault(str(cohort), {})[int(k)] = int(users)
    out = []
    for cohort, ks in sorted(table.items()):
        size = ks.get(0, 0)
        if size < min_users:
            continue
        if first_day is not None and __import__("datetime").date.fromisoformat(cohort) < first_day:
            continue                                   # partial week: data starts mid-week
        out.append({"cohort": cohort, "users": size,
                    "retention": [round(ks.get(k, 0) / size, 4) if k in ks else None for k in range(weeks + 1)]})
    # a week that hasn't fully happened yet for a cohort is None, not 0
    last_week = con.execute("select max(week) from sessions").fetchone()[0]
    for row in out:
        avail = int((last_week - __import__("datetime").date.fromisoformat(row["cohort"])).days / 7)
        row["retention"] = [v if k <= avail else None for k, v in enumerate(row["retention"])]
    return out


def categories(con, top: int = 12) -> list[dict]:
    rows = con.execute(f"""
        select coalesce(nullif(item_category, ''), '(not set)') cat,
               sum(item_events) filter (where event_name = 'view_item') views,
               sum(item_events) filter (where event_name = 'add_to_cart') carts,
               sum(quantity) filter (where event_name = 'purchase') units,
               sum(revenue_usd) filter (where event_name = 'purchase') revenue
        from items group by 1 order by revenue desc nulls last limit {top}""").fetchall()
    return [{"category": c, "views": int(v or 0), "add_to_carts": int(a or 0), "units": int(u or 0),
             "revenue_usd": float(r or 0), "cart_per_view": (a or 0) / v if v else None}
            for c, v, a, u, r in rows]


def mobile_vs_desktop(con) -> dict:
    seg = {r["segment"]: r for r in by_segment(con, "device", min_sessions=1)}
    if "mobile" not in seg or "desktop" not in seg:
        return {}
    m, d = seg["mobile"], seg["desktop"]
    test = two_prop_test(d["purchasing"], d["sessions"], m["purchasing"], m["sessions"])
    extra = max(0.0, (d["conversion"] - m["conversion"]) * m["sessions"])   # only meaningful if mobile lags
    lo, hi = max(0.0, test["ci"][0] * m["sessions"]), max(0.0, test["ci"][1] * m["sessions"])
    aov_m = m["revenue_usd"] / m["purchasing"] if m["purchasing"] else 0.0
    return {"mobile": m, "desktop": d, "test": test, "extra_orders": extra, "extra_orders_ci": (lo, hi),
            "extra_revenue_usd": extra * aov_m, "mobile_aov": aov_m}


def data_quality(con) -> dict:
    r = con.execute("""
        select count(*),
               sum(purchased),
               sum(purchased * (1 - began_checkout)),
               sum(purchased * (1 - added_to_cart)),
               avg(case when channel = 'Unknown (obfuscated)' then 1 else 0 end),
               avg(case when country is null or country in ('(not set)', '') then 1 else 0 end),
               sum(case when purchased = 1 and revenue_usd = 0 then 1 else 0 end),
               sum(purchase_events - purchased)
        from sessions""").fetchone()
    n, buyers, no_checkout, no_cart, unknown_channel, no_country, zero_rev, extra_purchase_events = r
    no_view = con.execute("select sum(purchased * (1 - viewed_item)) from sessions").fetchone()[0]
    mismatch = con.execute("""
        with c as (select item_category,
                     sum(item_events) filter (where event_name = 'view_item') v,
                     sum(revenue_usd) filter (where event_name = 'purchase') r
                   from items group by 1)
        select coalesce(sum(r) filter (where coalesce(v, 0) < 100), 0) / nullif(sum(r), 0) from c""").fetchone()[0]
    return {"sessions": int(n),
            "purchases_without_begin_checkout": int(no_checkout or 0),
            "purchases_without_add_to_cart": int(no_cart or 0),
            "share_purchases_skipping_checkout": (no_checkout or 0) / buyers if buyers else 0.0,
            "unknown_channel_share": float(unknown_channel or 0),
            "unknown_country_share": float(no_country or 0),
            "purchases_with_zero_revenue": int(zero_rev or 0),
            "sessions_with_repeat_purchase_events": int(extra_purchase_events or 0),
            "purchases_without_add_to_cart_share": (no_cart or 0) / buyers if buyers else 0.0,
            "purchases_without_view_share": (no_view or 0) / buyers if buyers else 0.0,
            "revenue_in_categories_never_viewed_share": float(mismatch or 0.0)}


def everything(data_dir: Path = DATA) -> dict:
    con = connect(data_dir)
    try:
        return {"overview": overview(con), "funnel": funnel(con),
                "funnel_by_device": {d: funnel(con, f"device = '{d}'") for d in ("desktop", "mobile", "tablet")},
                "device": by_segment(con, "device", min_sessions=1),
                "channel": by_segment(con, "channel", min_sessions=1),
                "new_vs_returning": by_segment(con, "case when new_user then 'New users' else 'Returning users' end", min_sessions=1),
                "country": by_segment(con, "country", top=10),
                "daily": daily(con), "cohorts": cohorts(con), "categories": categories(con),
                "mobile_vs_desktop": mobile_vs_desktop(con), "quality": data_quality(con),
                **_journeys_and_tests(con)}
    finally:
        con.close()


def _journeys_and_tests(con) -> dict:
    from . import experiments, journeys

    j = journeys.everything(con)
    weeks = con.execute("select (max(day) - min(day) + 1) / 7.0 from sessions").fetchone()[0]
    return {"journeys": j, "experiments": experiments.plans(con, j, float(weeks)), "weeks_in_data": float(weeks)}
