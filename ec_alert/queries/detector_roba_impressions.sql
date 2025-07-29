-- Detects if ROBA impressions for the previous day dropped below threshold compared
-- to a historical moving average grouped by site_name, site_type, and device_type.
-- This query is designed to be used in an alerting system to monitor ROBA campaign performance.

WITH
class as (
select 'RobaImpressionsDetector' as class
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
daily_impressions AS (
  SELECT
    DATE(date) AS day,
    CONCAT(site_name, "_", site_type, "_", device_type) as site_type_device,
    SUM(impressions) AS total_impressions
  FROM
    reporting_sre.impressions_pv_ratio_mega_roba
  WHERE
    campaign_type = 'roba' and
    CONCAT(site_name, "_", site_type, "_", device_type) NOT IN (
      SELECT CONCAT(site_name, "_", site_type, "_", device_type)
      FROM reporting_sre.impressions_pv_ratio_mega_roba_exclusions WHERE campaign_type= 'roba')
  GROUP BY
    DATE(date),
    CONCAT(site_name, "_", site_type, "_", device_type)
  ORDER BY
    day,
    site_type_device
),
pre_filter as (SELECT
    day as time,
    site_type_device,
    (AVG(total_impressions) OVER (
      PARTITION BY DAYOFWEEK(day), site_type_device
      ORDER BY
        day,
        site_type_device ROWS BETWEEN 4 PRECEDING
        AND 1 PRECEDING
    )) as historical_avg,
    (stddev(total_impressions) OVER (
      PARTITION BY DAYOFWEEK(day), site_type_device
      ORDER BY
        day,
        site_type_device ROWS BETWEEN 4 PRECEDING
        AND 1 PRECEDING
    )) as stddev,
   total_impressions
  FROM
    daily_impressions
GROUP BY
  time,
  site_type_device
ORDER BY
  time asc)
select time,
       site_type_device,
       total_impressions,
       historical_avg,
       stddev,
       (total_impressions - historical_avg) / stddev as z_score,
       100 * total_impressions / historical_avg as percentage
from pre_filter, delta where time = curdate() - interval delta hour;