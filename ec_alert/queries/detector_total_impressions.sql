-- Calculates the percentage of impressions in the current hour
-- compared to the rolling average of the last 5 occurrences
-- of the same weekday (e.g., 5 last Mondays at 10:00).
-- Data is sourced from: reporting_sre.impressions_hourly
-- Time resolution: 1-hour granularity
-- Trigger condition: percentage < threshold configured per detector

WITH
class as (
select 'TotalImpressionsDetector' as class
),
delta as (
SELECT
CASE unit
    WHEN 'days' THEN delta_value * 24
    WHEN 'hours' THEN delta_value
    WHEN 'minutes' THEN delta_value / 60
    WHEN 'seconds' THEN delta_value / 3600
    WHEN 'weeks' THEN delta_value * 24 * 7
    ELSE NULL
END AS delta
FROM (
SELECT
    JSON_UNQUOTE(JSON_EXTRACT(config, '$.query_timedelta.unit')) AS unit,
    CAST(JSON_UNQUOTE(JSON_EXTRACT(config, '$.query_timedelta.delta')) AS DECIMAL(10,2)) AS delta_value
FROM alerts.detector, class
WHERE detector_class = class
) AS parsed
),
base_data AS (
  SELECT
    date,
    hour,
    SUM(impressions) AS total_impressions
  FROM
    reporting_sre.impressions_hourly
  GROUP BY
    date, hour
),
historical_matches AS (
  SELECT
    *
  FROM
    base_data, delta
  WHERE
    (date = CURDATE() - INTERVAL 7 DAY OR
     date = CURDATE() - INTERVAL 14 DAY OR
     date = CURDATE() - INTERVAL 21 DAY OR
     date = CURDATE() - INTERVAL 28 DAY)
    AND hour = hour(now()- INTERVAL delta HOUR)
),
current_match AS (
  SELECT
    *
  FROM
    base_data, delta
  WHERE
    date = date(now()- INTERVAL delta HOUR)
    AND hour = hour(now()- INTERVAL delta HOUR)
)
SELECT
    c.date, c.hour,
    c.total_impressions AS total,
    AVG(h.total_impressions) AS historical_avg,
    STDDEV(h.total_impressions) AS historical_stddev,
    100 * c.total_impressions / AVG(h.total_impressions) AS percentage,
    (c.total_impressions - AVG(h.total_impressions)) / STDDEV(h.total_impressions) AS zscore
FROM
  current_match c
JOIN
  historical_matches h ON h.hour = c.hour;