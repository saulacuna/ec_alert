WITH
    delta AS (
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
            WHERE detector_class = 'PaymentMethodDetector'
        ) AS parsed
    ),
    data_window as(
        SELECT
            DATE(event_hour) AS days,
            HOUR(event_hour) AS hours,
            SUM(total) AS views
        FROM reporting_sre.paywall_views_hourly
        WHERE modal_page IN ('check_payment_method')
        AND event_hour BETWEEN DATE(current_timestamp - interval (SELECT delta FROM delta) hour) - interval 6 month
        AND DATE(current_timestamp - interval (SELECT delta FROM delta) hour) - interval 1 day
        GROUP BY days, hours
        ORDER BY days DESC, hours DESC
    ),
    data as (
        SELECT
            DATE(event_hour) AS days,
            hour(event_hour) AS hours,
            sum(total) AS views
        FROM reporting_sre.paywall_views_hourly
        WHERE DATE(event_hour) >= DATE(current_timestamp - interval (SELECT delta FROM delta) hour)
        and  modal_page IN ('check_payment_method')
        GROUP BY days, hours 
        ORDER BY days DESC, hours DESC
    )
SELECT
    d.days,
    d.hours,
    avg(dw.views)                                           AS historical_avg_views,
    d.views/avg(dw.views)                                   AS moving_ratio,
    STDDEV(dw.views)                                        AS stddev_views,
    COUNT(*)                                                AS n_obs,
    SQRT(COUNT(*))                                          AS sqrt_n,
    AVG(dw.views) - 2.5 * STDDEV(dw.views) / SQRT(COUNT(*)) AS lower_bound,
    AVG(dw.views) + 2.5 * STDDEV(dw.views) / SQRT(COUNT(*)) AS upper_bound,
    d.views                                                 AS current_views
FROM data_window dw
JOIN data d ON dw.hours = d.hours
WHERE dw.views > 0
AND d.days = DATE(current_timestamp - interval (SELECT delta FROM delta) hour)
AND d.hours = hour(current_timestamp - interval (SELECT delta FROM delta) hour)
GROUP BY d.days, d.hours
ORDER BY d.days DESC, d.hours DESC;

