SELECT
  DATE_FORMAT(DATE(date), '%Y-%m-%d') AS day,
  CONCAT(device_category, "_", ad_unit_1, "_", ad_unit_2) AS device_ad_unit,
  creative_load_time_2_4 + creative_load_time_4_8 + creative_load_time_gt_8 AS percentage
FROM
  dfp.load_times_device_category_ad_unit
WHERE
  ad_unit_3 IS NULL
  AND ad_unit_4 IS NULL
  AND device_category IS NOT NULL
  AND ad_unit_1 IS NOT NULL
  AND DATE(date) = CURDATE() - INTERVAL 1 DAY
  AND CONCAT(device_category, "_", ad_unit_1) NOT IN (
    SELECT CONCAT(device_category, "_", ad_unit_1)
    FROM reporting_sre.load_times_device_category_ad_unit_exclusions
  )
GROUP BY
  DATE(date),
  CONCAT(device_category, "_", ad_unit_1, "_", ad_unit_2)
HAVING
  device_ad_unit IS NOT NULL and
  device_ad_unit not like 'Feature phone%' and
  device_ad_unit not like 'Connected TV%'
ORDER BY
  day DESC,
  percentage DESC,
  device_ad_unit;

