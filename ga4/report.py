"""findings.md (every number), memo.md (one page for a decision-maker), dashboard.html."""

from __future__ import annotations

import json
from pathlib import Path

pct = lambda x, d=1: f"{100 * x:.{d}f}%"          # noqa: E731
usd = lambda x: f"${x:,.0f}"                       # noqa: E731


def _seg_table(rows, title) -> list[str]:
    L = [f"### {title}", "", "| Segment | Sessions | Conversion (95% CI) | Revenue/session | Cart rate | Checkout→purchase |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['segment']} | {r['sessions']:,} | {pct(r['conversion'], 2)} ({pct(r['ci'][0], 2)}–{pct(r['ci'][1], 2)}) | "
                 f"${r['revenue_per_session']:.2f} | {pct(r['cart_rate'])} | {pct(r['checkout_to_purchase'])} |")
    return L + [""]


def device_sentence(mv: dict, detailed: bool = False) -> str:
    """Direction-aware and size-aware: never sizes a 'gap' that runs the other way."""
    t = mv["test"]
    d_conv, m_conv = t["p1"], t["p2"]
    pts = 100 * abs(t["diff"])
    stats = (f" (difference {pts:.2f} points, 95% CI {100 * t['ci'][0]:.2f} to {100 * t['ci'][1]:.2f}, "
             f"p = {t['p_value']:.2g})") if detailed else f" (p = {t['p_value']:.2g})"
    if pts < 0.25:
        return (f"Mobile ({pct(m_conv, 2)}) and desktop ({pct(d_conv, 2)}) convert at practically the same rate{stats}: "
                f"device is not where buyers are lost.")
    if t["diff"] > 0 and t["p_value"] < 0.05:
        return (f"Mobile converts worse than desktop: {pct(m_conv, 2)} vs {pct(d_conv, 2)}{stats}. If mobile matched desktop, "
                f"about {mv['extra_orders']:,.0f} more purchasing sessions (~{usd(mv['extra_revenue_usd'])}); a sizing, not a causal estimate.")
    if t["diff"] < 0 and t["p_value"] < 0.05:
        return f"Mobile converts better than desktop: {pct(m_conv, 2)} vs {pct(d_conv, 2)}{stats}."
    return f"Mobile ({pct(m_conv, 2)}) and desktop ({pct(d_conv, 2)}) are not reliably different{stats}."


def journeys_md(r: dict) -> list[str]:
    j = r["journeys"]; sv = j["session_vs_user"]; c = sv["cart_to_purchase"]; rc = j["return_curve"]
    back = dict(zip(rc["hours"], rc["share_of_eventual_returners"]))
    L = ["## Follow the person, not the visit", "",
         f"Users whose first add-to-cart was at least {sv['follow_up_days']} days before the data ends "
         f"(so everyone had the same chance to come back): {c['carting_users']:,} carting users.", "",
         "| Step | Per visit (usual) | Per person | Gap |", "|---|---|---|---|",
         f"| Cart → purchase | {pct(c['per_session'])} | {pct(c['per_user'])} | {100 * c['understatement_points']:+.1f} points "
         f"({pct(c['understatement_relative'], 0)} of the true rate) |",
         f"| Product view → cart | {pct(sv['view_to_cart']['per_session'])} | {pct(sv['view_to_cart']['per_user'])} | "
         f"{100 * (sv['view_to_cart']['per_user'] - sv['view_to_cart']['per_session']):+.1f} points |", "",
         f"- {c['bought_later_visit']:,} of {c['buying_users']:,} buyers ({pct(c['bought_later_visit'] / max(1, c['buying_users']), 0)}) "
         f"bought on a later visit than their first add-to-cart.",
         f"- Time from cart to purchase for them: 25% within {rc['delay_hours']['p25']:.0f} h, median {rc['delay_hours']['median']:.0f} h, "
         f"90% within {rc['delay_hours']['p90'] / 24:.0f} days.",
         f"- Of {rc['open_carts']:,} shoppers who left with a cart, {pct(rc['bought_by'][-1])} bought within {rc['hours'][-1] // 24} days. "
         f"Of those who came back, {pct(back[24], 0)} were back within 24 h, {pct(back[48], 0)} within 48 h, {pct(back[72], 0)} within 72 h.",
         "", "| Visit of first purchase (new users) | Buyers | Share |", "|---|---|---|"]
    L += [f"| {d['label']} | {d['buyers']:,} | {pct(d['share'])} |" for d in j["visits_to_purchase"]["distribution"]]
    L += ["", "*user_pseudo_id is a browser cookie: a shopper who carts on a phone and buys on a laptop still looks like "
          "two people, so the per-person numbers are a lower bound.*", ""]
    return L


def experiments_md(r: dict) -> list[str]:
    L = ["## Can each recommendation be tested? (A/B power, alpha 0.05, power 0.8)", "",
         "| Test | Baseline | Traffic per week | Target change | Weeks needed | Smallest detectable change in 4 / 13 weeks | Verdict |",
         "|---|---|---|---|---|---|---|"]
    for e in r["experiments"]:
        m4, m13 = e["mde_by_weeks"][4], e["mde_by_weeks"][13]
        f = lambda v: "—" if v != v else f"{100 * v:.1f} pts"   # noqa: E731  (nan -> not detectable)
        L.append(f"| {e['name']} | {pct(e['baseline'], 2)} | {e['weekly_units']:,.0f} {e['unit']} | {100 * e['target_lift']:+.1f} pts | "
                 f"{e['weeks_for_target']:.1f} | {f(m4)} / {f(m13)} | **{e['verdict']}** |")
    return L + [""]


def findings(r: dict) -> str:
    o, q, mv = r["overview"], r["quality"], r["mobile_vs_desktop"]
    L = ["# GA4 e-commerce: findings", "",
         f"Google Merchandise Store, {o['first_day']} to {o['last_day']} (GA4 public obfuscated sample).", "",
         "## Headline", "",
         f"- **{o['sessions']:,} sessions** from {o['users']:,} users; engagement rate {pct(o['engagement_rate'])}.",
         f"- **Conversion {pct(o['conversion'], 2)}** of sessions (95% CI {pct(o['conversion_ci'][0], 2)}–{pct(o['conversion_ci'][1], 2)}); "
         f"{o['purchasing_sessions']:,} purchasing sessions.",
         f"- **Revenue {usd(o['revenue_usd'])}**: {usd(o['aov'])} per purchasing session, ${o['revenue_per_session']:.2f} per session.", "",
         "## Funnel (all sessions)", "",
         "Closed funnel: a session counts at a step only if it also reached every earlier step.", "",
         "| Step | Sessions (closed) | % of all sessions | From previous step | Lost at this step | Sessions with the event (open) |",
         "|---|---|---|---|---|---|"]
    for s in r["funnel"]:
        L.append(f"| {s['step']} | {s['closed']:,} | {pct(s['closed_share_of_sessions'], 2)} | {pct(s['step_conversion'])} | "
                 f"{s['drop_off']:,} | {s['open']:,} |")
    later = r["funnel"][-1]["open"] - r["funnel"][-1]["closed"]
    L += ["", f"**{later:,} of {r['funnel'][-1]['open']:,} purchases ({pct(later / max(1, r['funnel'][-1]['open']), 0)}) happen in a session "
          f"that did not itself go view → cart → checkout**: the shopper built the cart in an earlier visit and came back to pay. "
          f"A single-session funnel cannot see those journeys, which is why the closed funnel ends at "
          f"{r['funnel'][-1]['closed']:,} while {r['funnel'][-1]['open']:,} sessions purchased.", "",
          "## Segments", "",
          "Cart rate = sessions with an add-to-cart. Checkout→purchase = of sessions that began checkout, "
          "the share that purchased in that same session.", ""]
    L += _seg_table(r["device"], "Device")
    L += _seg_table(r["channel"], "First-touch channel")
    L += _seg_table(r["new_vs_returning"], "New vs returning")
    L += _seg_table(r["country"], "Top countries by sessions")
    if mv:
        t = mv["test"]
        L += ["## Mobile vs desktop", "", device_sentence(mv, detailed=True), ""]
    L += ["## Daily pattern", "", "| Day | Sessions | Conversion | Revenue | Note |", "|---|---|---|---|---|"]
    top = sorted(r["daily"], key=lambda d: -d["revenue_usd"])[:5]
    for d in sorted(top + [d for d in r["daily"] if d["event"] and d not in top], key=lambda d: d["day"]):
        L.append(f"| {d['day']} | {d['sessions']:,} | {pct(d['conversion'], 2)} | {usd(d['revenue_usd'])} | {d['event'] or 'top-5 revenue day'} |")
    L += ["", "## Weekly retention of new users", "",
          "| Cohort (week of) | New users | " + " | ".join(f"W{k}" for k in range(9)) + " |",
          "|---|---|" + "---|" * 9]
    for c in r["cohorts"]:
        L.append(f"| {c['cohort']} | {c['users']:,} | " + " | ".join("" if v is None else pct(v) for v in c["retention"]) + " |")
    L += ["", "## Product categories (by purchase revenue)", "",
          "| Category | Views | Add-to-carts | Cart per view | Units sold | Revenue |", "|---|---|---|---|---|---|"]
    for c in r["categories"]:
        L.append(f"| {c['category']} | {c['views']:,} | {c['add_to_carts']:,} | "
                 f"{'' if c['cart_per_view'] is None else pct(c['cart_per_view'])} | {c['units']:,} | {usd(c['revenue_usd'])} |")
    if r.get("journeys"):
        L += [""] + journeys_md(r) + experiments_md(r)
    L += ["", f"Category labels differ between event types in this sample (e.g. a product viewed under one category is "
          f"purchased under another): {pct(q['revenue_in_categories_never_viewed_share'], 0)} of purchase revenue sits in categories "
          f"with fewer than 100 recorded views, so *cart per view* is only meaningful for categories with real view counts.", "",
          "## Data quality (what the sample can and can't say)", "",
          f"- {pct(q['purchases_without_add_to_cart_share'], 0)} of purchasing sessions have no add-to-cart and "
          f"{pct(q['purchases_without_view_share'], 0)} have no product view in that same session: cross-session journeys, "
          f"so per-session funnels understate the last steps (see Funnel).",
          f"- {q['purchases_without_begin_checkout']:,} purchasing sessions have no begin_checkout event "
          f"({pct(q['share_purchases_skipping_checkout'])} of purchases): genuine tracking gaps are rare.",
          f"- {pct(q['unknown_channel_share'])} of sessions have an obfuscated first-touch channel (`<Other>` / `(data deleted)`).",
          f"- {pct(q['unknown_country_share'])} of sessions have no country.",
          f"- {q['purchases_with_zero_revenue']:,} purchasing sessions carry zero revenue.",
          "- Channel is the user's first-touch source (GA4 export field `traffic_source`), not the session's own source.", ""]
    return "\n".join(L)


def memo(r: dict) -> str:
    """One page. Numbers are filled from the analysis; the reasoning is in plain words."""
    o, mv = r["overview"], r["mobile_vs_desktop"]
    f = {s["step"]: s for s in r["funnel"]}
    steps = r["funnel"]
    wi = max(range(1, len(steps)), key=lambda i: steps[i]["drop_off"] / max(1, steps[i]["drop_off"] + steps[i]["closed"]))
    worst, before = steps[wi], steps[wi - 1]
    ch = sorted([c for c in r["channel"] if not c["segment"].startswith("Unknown")], key=lambda c: -c["revenue_per_session"])
    best_ch, worst_ch = (ch[0], ch[-1]) if ch else (None, None)
    nr = {x["segment"]: x for x in r["new_vs_returning"]}
    L = ["# Memo: this store measures its funnel one visit at a time, and that hides its buyers", "",
         f"**Data:** {o['sessions']:,} sessions, {o['first_day']} to {o['last_day']} (GA4 public sample). "
         f"**Conversion:** {pct(o['conversion'], 2)} of sessions buy; revenue {usd(o['revenue_usd'])}.", ""]
    if r.get("journeys"):
        c = r["journeys"]["session_vs_user"]["cart_to_purchase"]; rc = r["journeys"]["return_curve"]
        L += [f"**The headline:** the usual funnel, built per visit, says {pct(c['per_session'])} of carts become purchases. "
              f"Following each shopper across visits says **{pct(c['per_user'])}**. {pct(c['bought_later_visit'] / max(1, c['buying_users']), 0)} "
              f"of buyers come back to finish on a later visit (median {rc['delay_hours']['median']:.0f} hours later), and a per-visit "
              f"funnel counts every one of them as a lost cart. Any decision priced on the per-visit number undervalues the cart "
              f"by about {pct(c['understatement_relative'], 0)}.", ""]
    L += ["## What the data says", "",
         f"1. **The biggest leak is between \"{before['step'].lower()}\" and \"{worst['step'].lower()}\".** Only "
         f"{pct(worst['step_conversion'])} of sessions that reached the first go on to the second: {worst['drop_off']:,} sessions lost there.",
         f"   Only {pct(f['Viewed a product']['closed_share_of_sessions'])} of sessions ever view a product, and "
         f"{pct(f['Added to cart']['closed_share_of_sessions'])} reach the cart."]
    if mv:
        L.append("2. **" + device_sentence(mv).replace(": device", ".** Device", 1) if ": device" in device_sentence(mv)
                 else "2. " + device_sentence(mv))
    if best_ch and worst_ch:
        L.append(f"3. **Channels differ in value per visit**: {best_ch['segment']} earns ${best_ch['revenue_per_session']:.2f} per session, "
                 f"{worst_ch['segment']} ${worst_ch['revenue_per_session']:.2f}.")
    if "New users" in nr and "Returning users" in nr:
        ret, new = nr["Returning users"], nr["New users"]
        ratio = ret["conversion"] / max(1e-9, new["conversion"])
        overlap = not (ret["ci"][0] > new["ci"][1] or new["ci"][0] > ret["ci"][1])
        if overlap:
            L.append(f"4. **New and returning visitors convert at similar rates** ({pct(ret['conversion'], 2)} vs "
                     f"{pct(new['conversion'], 2)}; the confidence intervals overlap).")
        elif ratio >= 1:
            L.append(f"4. **Returning visitors convert {ratio:.1f}× as often as new ones** "
                     f"({pct(ret['conversion'], 2)} vs {pct(new['conversion'], 2)}).")
        else:
            L.append(f"4. **New visitors convert {1 / ratio:.1f}× as often as returning ones** "
                     f"({pct(new['conversion'], 2)} vs {pct(ret['conversion'], 2)}).")
    L += ["", "## Recommendations", "",
          "__RECOMMENDATIONS__", "",
          "## Caveats", "",
          "- Public sample with Google's obfuscation: some channels and countries are hidden, and some purchases lack "
          "checkout events (see findings.md, Data quality).",
          "- Differences between segments are observational, not experiments. Each recommendation above states whether "
          "this store has enough traffic to test it (findings.md, A/B power table).",
          "- Per-person figures use a browser cookie, so cross-device journeys are still invisible; the true gap is larger.", ""]
    return "\n".join(L)


def build(r: dict, out_dir: Path, recommendations: str | None = None) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    f1 = out_dir / "findings.md"
    f1.write_text(findings(r), encoding="utf-8")
    rec_file = Path(__file__).resolve().parent.parent / "reports" / "recommendations.md"
    recs = recommendations or (rec_file.read_text(encoding="utf-8").strip() if rec_file.exists()
                               else "_(written after reviewing the numbers: see reports/recommendations.md)_")
    f2 = out_dir / "memo.md"
    f2.write_text(memo(r).replace("__RECOMMENDATIONS__", recs), encoding="utf-8")
    f3 = out_dir / "dashboard.html"
    from .dashboard import TEMPLATE
    data = dict(r, device_sentence=device_sentence(r["mobile_vs_desktop"]) if r.get("mobile_vs_desktop") else "")
    payload = json.dumps(data, default=str, separators=(",", ":")).replace("</", "<" + chr(92) + "/")
    f3.write_text(TEMPLATE.replace("__DATA__", payload), encoding="utf-8")
    (out_dir / "results.json").write_text(json.dumps(r, default=str, indent=1), encoding="utf-8")
    return [f1, f2, f3]
