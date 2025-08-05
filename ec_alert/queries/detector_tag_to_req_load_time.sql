SELECT
  device_category,
  tag_to_req_2_4 + tag_to_req_4_8 + tag_to_req_gt_8 AS percentage
FROM
  dfp.load_times_device_category
WHERE
  date = DATE_FORMAT(DATE(NOW()),'%Y-%m-%d') - interval 1 day
GROUP BY
  device_category
ORDER BY percentage desc;