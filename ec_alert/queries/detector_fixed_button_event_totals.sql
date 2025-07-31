WITH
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
        FROM alerts.detector
        WHERE detector_class = 'FixedButtonDetector'
    ) AS parsed
  ),
  data_window as(
    SELECT
      DATE(date_hour) as days,
      HOUR(date_hour) as hours,
      event_totals as views
    FROM reporting_sre.clicks_subscribe_hourly
    WHERE
      date_hour BETWEEN DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 6 MONTH
      AND DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 1 DAY
      GROUP BY days, hours
      ORDER BY days desc, hours desc
  ),
  data as (
  SELECT
      DATE(date_hour) AS days,
      HOUR(date_hour) AS hours,
      event_totals as views
  FROM reporting_sre.clicks_subscribe_hourly
  WHERE DATE(date_hour) >= date(current_timestamp - INTERVAL (SELECT delta FROM delta) hour)
  GROUP BY days, hours 
  ORDER BY days desc, hours desc
  )
SELECT
    d.days,
    d.hours,
    avg(dw.views)                                           as historical_avg_views,
    d.views/avg(dw.views)                                   as moving_ratio,
    STDDEV(dw.views)                                        as stddev_views,
    COUNT(*)                                                AS n_obs,
    SQRT(COUNT(*))                                          AS sqrt_n,
    avg(dw.views) - 2.5 * STDDEV(dw.views) / SQRT(COUNT(*)) AS lower_bound,
    avg(dw.views) + 2.5 * STDDEV(dw.views) / SQRT(COUNT(*)) AS upper_bound,
    d.views                                                 AS current_views,
    (d.views - avg(dw.views)) /    STDDEV(dw.views)           AS zscore
FROM data_window dw
JOIN data d ON dw.hours = d.hours
WHERE dw.views > 0
AND d.days = date(current_timestamp - INTERVAL (SELECT delta FROM delta) hour)
AND d.hours = hour(current_timestamp - INTERVAL (SELECT delta FROM delta) hour)
group by d.days, d.hours
order by d.days desc, d.hours desc;