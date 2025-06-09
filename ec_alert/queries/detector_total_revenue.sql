-- Calculates the percentage of revenue in the current hour
-- compared to the rolling average of the last 5 occurrences
-- of the same weekday (e.g., 5 last Mondays at 10:00).
-- Data is sourced from: reporting_sre.impressions_hourly
-- Time resolution: 1-hour granularity
-- Trigger condition: percentage < threshold configured per detector

WITH daily_revenue AS (
  SELECT
    date,
    hour,
    SUM(revenue) AS total_revenue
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
    100 * total_revenue / (
      AVG(total_revenue) OVER (
        PARTITION BY DAYOFWEEK(date)
        ORDER BY
          date,
          hour ROWS BETWEEN 4 PRECEDING
          AND CURRENT ROW
      )
    ) AS percentage,
      total_revenue
  FROM
    daily_revenue
)
SELECT
  percentage
     , total_revenue
FROM percentage_per_hour
WHERE date = DATE(NOW() - INTERVAL 4 HOUR)
  AND hour = HOUR(NOW() - INTERVAL 4 HOUR)
ORDER BY date, hour
LIMIT 1
