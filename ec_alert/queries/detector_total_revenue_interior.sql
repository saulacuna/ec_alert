WITH 
base_data AS (
  SELECT
    date,
    hour,
    SUM(revenue) AS total_revenue
  FROM
    reporting_sre.impressions_hourly
  WHERE grouped_ad_unit IN ('interior')
  GROUP BY
    date, hour
),
historical_matches AS (
  SELECT
    *
  FROM
    base_data
  WHERE
    (date = CURDATE() - INTERVAL 7 DAY OR
     date = CURDATE() - INTERVAL 14 DAY OR
     date = CURDATE() - INTERVAL 21 DAY OR
     date = CURDATE() - INTERVAL 28 DAY)
    AND hour = hour(now()- INTERVAL 4 HOUR)
),
current_match AS (
  SELECT
    *
  FROM
    base_data
  WHERE
    date = date(now()- INTERVAL 4 HOUR)
    AND hour = hour(now()- INTERVAL 4 HOUR)
)
SELECT
  c.total_revenue AS total,
  AVG(h.total_revenue) AS historical_avg,
  100 * c.total_revenue / AVG(h.total_revenue) AS percentage
FROM
  current_match c
JOIN
  historical_matches h ON h.hour = c.hour;