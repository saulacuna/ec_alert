SELECT
  DATE_FORMAT(DATE(date), '%Y-%m-%d') AS day,
  CONCAT(device_category, "_", ad_unit_1, "_", ad_unit_2) AS device_nav_to_req,
  nav_to_req_2_4 + nav_to_req_4_8 + nav_to_req_gt_8 AS percentage
FROM
  dfp.load_times_device_category_ad_unit
WHERE
  ad_unit_3 IS NULL
  AND ad_unit_4 IS NULL
  AND device_category IS NOT NULL
  AND ad_unit_1 IS NOT NULL
  AND DATE(date) = CURDATE() - INTERVAL 1 DAY
GROUP BY
  DATE(date),
  CONCAT(device_category, "_", ad_unit_1, "_", ad_unit_2)
HAVING
  device_nav_to_req IS NOT NULL
  AND (device_nav_to_req LIKE '%home%'
  OR device_nav_to_req LIKE '%amp%')
ORDER BY
  day DESC,
  percentage DESC,
  device_nav_to_req;