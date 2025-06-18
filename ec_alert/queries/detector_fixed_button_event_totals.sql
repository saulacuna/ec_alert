SELECT
  date_hour,
  event_totals
FROM 
  reporting_sre.clicks_subscribe_hourly
WHERE 
  date_hour >= curdate()
  AND date_hour < curdate() + interval 1 day;