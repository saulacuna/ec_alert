-- Calculates the percentage of impressions in the current hour
-- compared to the rolling average of the last 5 occurrences
-- of the same weekday (e.g., 5 last Mondays at 10:00).
-- Data is sourced from: reporting_sre.impressions_hourly
-- Time resolution: 1-hour granularity
-- Trigger condition: percentage < threshold configured per detector

WITH daily_impressions AS (
  SELECT
    date,
    hour,
    SUM(impressions) AS total_impressions
  FROM
    reporting_sre.impressions_hourly
  GROUP BY
    date,
    hour
),
percentage_per_hour AS (
  SELECT
    date,
    hour,
    100 * total_impressions / (
      AVG(total_impressions) OVER (
        PARTITION BY DAYOFWEEK(date)
        ORDER BY
          date,
          hour ROWS BETWEEN 4 PRECEDING
          AND CURRENT ROW
      )
    ) AS percentage,
      total_impressions
  FROM
    daily_impressions
)
SELECT
  percentage, total_impressions
FROM percentage_per_hour
WHERE date = DATE(NOW() - INTERVAL 4 HOUR)
  AND hour = HOUR(NOW() - INTERVAL 4 HOUR)
ORDER BY date, hour
LIMIT 1
