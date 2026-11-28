"""Analysis logic on hand-built sessions where every right answer is known in advance."""

from datetime import datetime, timedelta, timezone

import pyarrow as pa
import pyarrow.parquet as pq
import math

import pytest

from ga4 import analysis

T0 = datetime(2020, 11, 2, 10, tzinfo=timezone.utc)    # a Monday


def session(uid, sid, day=0, device="desktop", medium="organic", country="India", number=1,
            steps=(), revenue=0.0, purchase_events=None, engaged=1):
    s = set(steps)
    bought = int("purchased" in s)
    return {"user_pseudo_id": uid, "session_id": sid, "session_start": T0 + timedelta(days=day),
            "session_date": (T0 + timedelta(days=day)).date(),
            "session_number": number, "device": device, "os": "x", "browser": "x", "country": country,
            "first_medium": medium, "first_source": "x", "first_campaign": "x", "landing_page": "x",
            "events": 5, "page_views": 3, "engaged": engaged, "engagement_ms": 1000,
            "viewed_item": int("viewed_item" in s), "added_to_cart": int("added_to_cart" in s),
            "began_checkout": int("began_checkout" in s), "added_shipping": 0,
            "added_payment": int("added_payment" in s), "purchased": bought,
            "purchase_events": bought if purchase_events is None else purchase_events,
            "revenue_usd": revenue}


FULL = ("viewed_item", "added_to_cart", "began_checkout", "added_payment", "purchased")


@pytest.fixture()
def con(tmp_path):
    rows = (
        [session(f"d{i}", i, steps=FULL, revenue=100.0) for i in range(10)]                     # 10 desktop buyers
        + [session(f"dv{i}", 100 + i, steps=("viewed_item",)) for i in range(30)]               # 30 desktop viewers
        + [session(f"m{i}", 200 + i, device="mobile", medium="cpc", steps=FULL, revenue=50.0) for i in range(5)]
        + [session(f"mc{i}", 300 + i, device="mobile", medium="cpc", steps=("viewed_item", "added_to_cart")) for i in range(15)]
        + [session(f"mx{i}", 400 + i, device="mobile", medium="(none)") for i in range(40)]
        # purchase recorded without begin_checkout (a tracking gap the quality check must find)
        + [session("gap", 500, medium="<Other>", steps=("viewed_item", "added_to_cart", "purchased"), revenue=20.0)]
        # returning visits by two of the desktop buyers, one and two weeks later
        + [session("d0", 600, day=7, number=2), session("d1", 601, day=14, number=2)]
    )
    pq.write_table(pa.Table.from_pylist(rows), tmp_path / "sessions.parquet")
    items = [{"day": T0.date(), "event_name": e, "item_category": c, "item_events": n, "quantity": q, "revenue_usd": r}
             for e, c, n, q, r in [("view_item", "Apparel", 100, 0, 0.0), ("add_to_cart", "Apparel", 20, 0, 0.0),
                                   ("purchase", "Apparel", 5, 7, 210.0), ("view_item", "Bags", 50, 0, 0.0),
                                   ("purchase", "Bags", 1, 1, 30.0)]]
    pq.write_table(pa.Table.from_pylist(items), tmp_path / "items.parquet")
    c = analysis.connect(tmp_path)
    yield c
    c.close()


def test_wilson_matches_the_textbook_value():
    lo, hi = analysis.wilson(10, 100)
    assert round(lo, 4) == 0.0552 and round(hi, 4) == 0.1744
    assert analysis.wilson(0, 0) == (0.0, 0.0)


def test_two_proportion_test():
    t = analysis.two_prop_test(60, 1000, 40, 1000)
    assert round(t["diff"], 3) == 0.02 and t["p_value"] < 0.05
    assert t["ci"][0] < 0.02 < t["ci"][1]
    assert analysis.two_prop_test(50, 1000, 50, 1000)["p_value"] == pytest.approx(1.0)


def test_overview(con):
    o = analysis.overview(con)
    assert o["sessions"] == 103 and o["purchasing_sessions"] == 16
    assert o["revenue_usd"] == pytest.approx(10 * 100 + 5 * 50 + 20)
    assert o["aov"] == pytest.approx(1270 / 16)


def test_closed_funnel_never_grows_and_open_counts_the_gap(con):
    f = analysis.funnel(con)
    closed = [s["closed"] for s in f]
    assert closed == [61, 31, 15, 15, 15]
    assert all(a >= b for a, b in zip(closed, closed[1:]))
    assert f[-1]["open"] == 16                      # the gap session purchased without checkout
    assert f[1]["step_conversion"] == pytest.approx(31 / 61)


def test_channels_and_devices(con):
    ch = {r["segment"]: r for r in analysis.by_segment(con, "channel", min_sessions=1)}
    assert set(ch) == {"Organic search", "Paid search", "Direct", "Unknown (obfuscated)"}
    assert ch["Paid search"]["conversion"] == pytest.approx(5 / 20)
    dev = {r["segment"]: r for r in analysis.by_segment(con, "device", min_sessions=1)}
    assert dev["mobile"]["sessions"] == 60 and dev["mobile"]["purchasing"] == 5


def test_mobile_vs_desktop_sizing(con):
    m = analysis.mobile_vs_desktop(con)
    d_conv = 11 / 43            # 10 buyers + gap session, out of 43 desktop sessions
    assert m["desktop"]["conversion"] == pytest.approx(d_conv)
    assert m["extra_orders"] == pytest.approx((d_conv - 5 / 60) * 60)
    assert m["mobile_aov"] == pytest.approx(50.0)


def test_cohort_retention_maths(con):
    assert analysis.cohorts(con, weeks=3) == []          # 101 new users < the 200-user floor
    rows = analysis.cohorts(con, weeks=3, min_users=1)
    assert len(rows) == 1 and rows[0]["users"] == 101
    r = rows[0]["retention"]
    assert r[0] == 1.0                                   # week 0 is everyone, by definition
    assert r[1] == pytest.approx(1 / 101, abs=1e-4) and r[2] == pytest.approx(1 / 101, abs=1e-4)   # stored to 4 dp
    assert r[3] is None                                  # week 3 hasn't happened in the data: None, not 0


def test_categories(con):
    cats = {c["category"]: c for c in analysis.categories(con)}
    assert cats["Apparel"]["revenue_usd"] == 210.0 and cats["Apparel"]["cart_per_view"] == 0.2
    assert cats["Bags"]["add_to_carts"] == 0


def test_data_quality_finds_the_tracking_gap(con):
    q = analysis.data_quality(con)
    assert q["purchases_without_begin_checkout"] == 1
    assert q["purchases_without_add_to_cart"] == 0
    assert q["unknown_channel_share"] == pytest.approx(1 / 103)


def test_checkout_to_purchase_is_a_true_rate(con):
    for dim in ("device", "channel", "case when new_user then 'New' else 'Returning' end"):
        for r in analysis.by_segment(con, dim, min_sessions=1):
            assert 0.0 <= r["checkout_to_purchase"] <= 1.0, (dim, r["segment"], r["checkout_to_purchase"])


def test_device_sentence_never_sizes_a_gap_that_runs_the_other_way():
    from ga4.report import device_sentence

    def mv(k_d, n_d, k_m, n_m):
        t = analysis.two_prop_test(k_d, n_d, k_m, n_m)
        return {"test": t, "extra_orders": max(0.0, t["diff"] * n_m), "extra_revenue_usd": 0.0}

    same = device_sentence(mv(1320, 100000, 1390, 100000))          # mobile slightly better, tiny gap
    assert "practically the same" in same and "-" not in same.split("(")[0]
    worse = device_sentence(mv(2000, 50000, 1000, 50000))           # mobile clearly worse
    assert "worse" in worse and "more purchasing sessions" in worse
    better = device_sentence(mv(1000, 50000, 2000, 50000))          # mobile clearly better
    assert "better" in better and "more purchasing" not in better


# ---------------------------------------------------------------- journeys & experiments

def test_sample_size_matches_the_standard_formula():
    from ga4 import experiments
    assert round(experiments.n_per_arm(0.10, 0.12)) == 3841          # Fleiss, alpha .05, power .8
    n = experiments.n_per_arm(0.20, 0.21)
    assert experiments.mde(0.20, n) == pytest.approx(0.01, abs=1e-4)  # MDE inverts n_per_arm
    tiny = experiments.mde(0.05, 10)
    assert math.isnan(tiny) or tiny > 0.2                             # 10 per arm: huge or impossible


@pytest.fixture()
def journey_con(tmp_path):
    rows = []
    # u1: carts day 0, buys on a later visit (day 2): per-session says "not converted", per-user says converted
    rows += [session("u1", 1, day=0, steps=("viewed_item", "added_to_cart")),
             session("u1", 2, day=2, number=2, steps=("viewed_item", "added_to_cart", "began_checkout", "added_payment", "purchased"), revenue=40.0)]
    # u2: carts and buys in the same visit
    rows += [session("u2", 3, day=1, steps=FULL, revenue=30.0)]
    # u3: carts, never buys
    rows += [session("u3", 4, day=1, steps=("viewed_item", "added_to_cart"))]
    # u4: carts on the last day of data -> cannot be followed up, must be excluded
    rows += [session("u4", 5, day=40, steps=("viewed_item", "added_to_cart"))]
    pq.write_table(pa.Table.from_pylist(rows), tmp_path / "sessions.parquet")
    pq.write_table(pa.Table.from_pylist([{"day": T0.date(), "event_name": "view_item", "item_category": "Bags",
                                           "item_events": 10, "quantity": 0, "revenue_usd": 0.0}]), tmp_path / "items.parquet")
    c = analysis.connect(tmp_path)
    yield c
    c.close()


def test_following_the_person_finds_buyers_the_visit_funnel_misses(journey_con):
    from ga4 import journeys
    j = journeys.session_vs_user(journey_con)["cart_to_purchase"]
    assert j["per_session"] == pytest.approx(2 / 5)       # 5 carting sessions, 2 bought in-session
    assert j["carting_users"] == 3                         # u4 is censored out
    assert j["per_user"] == pytest.approx(2 / 3)           # u1 (later) + u2 (same visit) of u1,u2,u3
    assert (j["bought_same_visit"], j["bought_later_visit"]) == (1, 1)


def test_return_curve_counts_only_carts_left_open(journey_con):
    from ga4 import journeys
    rc = journeys.return_curve(journey_con)
    assert rc["open_carts"] == 2                           # u1 and u3 left without buying; u2 bought on the spot
    by = dict(zip(rc["hours"], rc["bought_by"]))
    assert by[24] == 0 and by[48] == pytest.approx(0.5)    # u1 came back after 2 days
    assert rc["share_of_eventual_returners"][-1] == pytest.approx(1.0)


def test_visits_to_purchase(journey_con):
    from ga4 import journeys
    v = {d["visit"]: d["buyers"] for d in journeys.visits_to_purchase(journey_con)["distribution"]}
    assert v == {1: 1, 2: 1}                               # u2 on visit 1, u1 on visit 2
