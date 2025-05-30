SELECT
  device_category,
  creative_load_time_2_4 + creative_load_time_4_8 + creative_load_time_gt_8 AS percentage
FROM
  dfp.load_times_device_category
WHERE
  date = DATE_FORMAT(DATE(NOW()),'%Y-%m-%d') - interval 1 day and
  device_category not like 'Feature phone%' and
  device_category not like 'Connected TV%'
GROUP BY
  device_category
ORDER BY percentage desc;


