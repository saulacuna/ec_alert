-- Detects if ROBA impressions for the previous day dropped below threshold compared
-- to a historical moving average grouped by site_name, site_type, and device_type.
-- This query is designed to be used in an alerting system to monitor ROBA campaign performance.

WITH daily_impressions AS (
  SELECT
    DATE(date) AS day,
    CONCAT(site_name, "_", site_type, "_", device_type) as site_type_device,
    SUM(impressions) AS total_impressions
  FROM
    reporting_sre.impressions_pv_ratio_mega_roba
  WHERE
    campaign_type = 'roba' and
    CONCAT(site_name, "_", site_type, "_", device_type) NOT IN (
      SELECT CONCAT(site_name, "_", site_type, "_", device_type) FROM reporting_sre.impressions_pv_ratio_mega_roba_exclusions WHERE campaign_type= 'roba')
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
    100 * total_impressions / (AVG(total_impressions) OVER (
      PARTITION BY DAYOFWEEK(day), site_type_device
      ORDER BY
        day,
        site_type_device ROWS BETWEEN 4 PRECEDING
        AND 1 PRECEDING
    )) as percentage,
   total_impressions
  FROM
    daily_impressions
GROUP BY
  time,
  site_type_device
ORDER BY
  time asc)
    select * from pre_filter where time = curdate() - interval 1 day;