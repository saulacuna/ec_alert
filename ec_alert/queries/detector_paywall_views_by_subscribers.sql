WITH base_data AS (
  SELECT
    DATE(event_hour) AS date,
    HOUR(event_hour) AS hour,
    SUM(total) AS total_views
  FROM
    reporting_sre.paywall_views_hourly
  WHERE
    init_by = 'paywall_dynamic'
    AND event_hour >= CURDATE() - INTERVAL 30 DAY
  GROUP BY
    DATE(event_hour), HOUR(event_hour)
),
today_data AS (
  SELECT *
  FROM base_data
  WHERE date = CURDATE()
),
historical_data AS (
  SELECT *
  FROM base_data
  WHERE date IN (
    CURDATE() - INTERVAL 7 DAY,
    CURDATE() - INTERVAL 14 DAY,
    CURDATE() - INTERVAL 21 DAY,
    CURDATE() - INTERVAL 28 DAY
  )
)
SELECT
  t.date AS event_date,
  t.hour AS event_hour,
  t.total_views AS current_total,
  AVG(h.total_views) AS historical_avg,
  100 * t.total_views / NULLIF(AVG(h.total_views), 0) AS percentage_diff
FROM
  today_data t
LEFT JOIN
  historical_data h
ON
  t.hour = h.hour
GROUP BY
  t.date, t.hour, t.total_views
ORDER BY
  t.hour;
