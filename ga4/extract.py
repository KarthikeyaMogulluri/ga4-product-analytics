"""Extract: GA4 public e-commerce sample (BigQuery) -> two local Parquet tables.

Source: bigquery-public-data.ga4_obfuscated_sample_ecommerce (Google Merchandise
Store, 1 Nov 2020 - 31 Jan 2021, obfuscated by Google for public use).

Only two queries ever run, each estimated first with a dry run so the bytes
scanned are known before any are billed (the BigQuery sandbox gives 1 TB/month free):

  sessions.parquet  one row per session (user_pseudo_id + ga_session_id): device,
                    country, first-touch channel, landing page, engagement, which
                    funnel steps happened, transactions, revenue
  items.parquet     item-category activity per day: views, add-to-carts, purchases,
                    quantity, revenue

Everything after this point is local DuckDB SQL, so the analysis is repeatable
and free, and the raw events never leave BigQuery.
"""

from __future__ import annotations

from pathlib import Path

DATASET = "bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*"
START, END = "20201101", "20210131"
MAX_BYTES = 20 * 1024**3        # refuse to run anything scanning more than 20 GB

PARAM = ("(SELECT COALESCE(value.string_value, CAST(value.int_value AS STRING)) "
         "FROM UNNEST(event_params) WHERE key = '{k}')")

SESSIONS_SQL = f"""
WITH ev AS (
  SELECT
    user_pseudo_id,
    SAFE_CAST({PARAM.format(k='ga_session_id')} AS INT64)      AS session_id,
    SAFE_CAST({PARAM.format(k='ga_session_number')} AS INT64)  AS session_number,
    {PARAM.format(k='session_engaged')}                        AS session_engaged,
    SAFE_CAST({PARAM.format(k='engagement_time_msec')} AS INT64) AS engagement_ms,
    {PARAM.format(k='page_location')}                          AS page_location,
    event_name, event_timestamp, PARSE_DATE('%Y%m%d', event_date) AS event_day,
    device.category AS device, device.operating_system AS os, device.web_info.browser AS browser,
    geo.country AS country,
    traffic_source.medium AS first_medium, traffic_source.source AS first_source,
    traffic_source.name AS first_campaign,
    ecommerce.purchase_revenue_in_usd AS revenue_usd, ecommerce.transaction_id AS transaction_id
  FROM `{DATASET}`
  WHERE _TABLE_SUFFIX BETWEEN '{START}' AND '{END}'
)
SELECT
  user_pseudo_id, session_id,
  TIMESTAMP_MICROS(MIN(event_timestamp))                    AS session_start,
  MIN(event_day)                                            AS session_date,   -- GA4 property timezone
  MAX(session_number)                                       AS session_number,
  ANY_VALUE(device) AS device, ANY_VALUE(os) AS os, ANY_VALUE(browser) AS browser,
  ANY_VALUE(country) AS country,
  ANY_VALUE(first_medium) AS first_medium, ANY_VALUE(first_source) AS first_source,
  ANY_VALUE(first_campaign) AS first_campaign,
  ARRAY_AGG(page_location IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS landing_page,
  COUNT(*)                                                  AS events,
  COUNTIF(event_name = 'page_view')                         AS page_views,
  MAX(IF(session_engaged = '1', 1, 0))                      AS engaged,
  SUM(COALESCE(engagement_ms, 0))                           AS engagement_ms,
  MAX(IF(event_name = 'view_item', 1, 0))                   AS viewed_item,
  MAX(IF(event_name = 'add_to_cart', 1, 0))                 AS added_to_cart,
  MAX(IF(event_name = 'begin_checkout', 1, 0))              AS began_checkout,
  MAX(IF(event_name = 'add_shipping_info', 1, 0))           AS added_shipping,
  MAX(IF(event_name = 'add_payment_info', 1, 0))            AS added_payment,
  MAX(IF(event_name = 'purchase', 1, 0))                    AS purchased,
  COUNTIF(event_name = 'purchase')                          AS purchase_events,
  SUM(IF(event_name = 'purchase', COALESCE(revenue_usd, 0), 0)) AS revenue_usd
FROM ev
WHERE session_id IS NOT NULL
GROUP BY user_pseudo_id, session_id
"""

ITEMS_SQL = f"""
SELECT
  PARSE_DATE('%Y%m%d', event_date)  AS day,
  event_name,
  i.item_category                   AS item_category,
  COUNT(*)                          AS item_events,
  SUM(COALESCE(i.quantity, 0))      AS quantity,
  SUM(COALESCE(i.item_revenue_in_usd, 0)) AS revenue_usd
FROM `{DATASET}`, UNNEST(items) AS i
WHERE _TABLE_SUFFIX BETWEEN '{START}' AND '{END}'
  AND event_name IN ('view_item', 'add_to_cart', 'begin_checkout', 'purchase')
GROUP BY 1, 2, 3
"""


def estimate(client, sql: str) -> int:
    from google.cloud import bigquery

    job = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    return int(job.total_bytes_processed)


def run(client, out_dir: Path, log=print) -> dict:
    import pyarrow.parquet as pq
    from google.cloud import bigquery

    out_dir.mkdir(parents=True, exist_ok=True)
    stats = {}
    for name, sql in (("sessions", SESSIONS_SQL), ("items", ITEMS_SQL)):
        est = estimate(client, sql)
        log(f"  {name}: dry run says {est / 1024**3:.2f} GB will be scanned")
        if est > MAX_BYTES:
            raise RuntimeError(f"{name} would scan {est} bytes, above the {MAX_BYTES}-byte safety cap")
        cfg = bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES)
        table = client.query(sql, job_config=cfg).to_arrow(create_bqstorage_client=False)
        pq.write_table(table, out_dir / f"{name}.parquet")
        stats[name] = {"rows": table.num_rows, "gb_scanned": round(est / 1024**3, 3)}
        log(f"  {name}: {table.num_rows:,} rows -> {out_dir / (name + '.parquet')}")
    return stats
