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
        WHERE detector_class = 'ModalOptionsClosedPageViewsRatioDetector'
    ) AS parsed
),
raw_data as(
    SELECT
        p.event_hour as event_hour,
        CASE
            WHEN c.totals > 0 THEN SUM(p.total) / SUM(c.totals) * 100
            ELSE 0
        END AS views
    FROM (
        SELECT 
            event_hour, 
            SUM(total) as total
        FROM reporting_sre.paywall_views_hourly
        WHERE modal_page = 'paywall_options'
        AND page = 'editorial'
        AND init_by = 'paywall_hard'
        AND event_app = 'web'
        AND user_type IN ('regular', '')
        AND event_hour >= DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 6 month
        GROUP BY event_hour
    ) p
    LEFT JOIN reporting_sre.closed_pv_hourly c
    ON DATE(c.event_hour) = DATE(p.event_hour)
    AND HOUR(c.event_hour) = HOUR(p.event_hour)
    GROUP BY p.event_hour
),
data_window as(
    SELECT
        DATE(event_hour) AS days,
        HOUR(event_hour) AS hours,
        views
    FROM raw_data
    WHERE event_hour < DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 1 day
),
data as (
    SELECT
        DATE(event_hour) AS days,
        HOUR(event_hour) AS hours,
        views
    FROM raw_data
    WHERE event_hour >= DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 1 day
)
SELECT
    d.days,
    d.hours,
    avg(dw.views)                                           AS historical_avg_views,
    d.views/avg(dw.views)                                   AS moving_ratio,
    STDDEV(dw.views)                                        AS stddev_views,
    COUNT(*)                                                AS n_obs,
    SQRT(COUNT(*))                                          AS sqrt_n,
    avg(dw.views) - 2 * STDDEV(dw.views) / SQRT(COUNT(*))   AS lower_bound_confidence,
    avg(dw.views) + 2 * STDDEV(dw.views) / SQRT(COUNT(*))   AS upper_bound_confidence,
    GREATEST(avg(dw.views) - 2 * STDDEV(dw.views), 0)       AS lower_bound_deviation,
    avg(dw.views) + 2 * STDDEV(dw.views)                    AS upper_bound_deviation,
    d.views                                                 AS current_views,
    (d.views - avg(dw.views)) /    STDDEV(dw.views)           AS zscore
FROM data_window dw
JOIN data d ON dw.hours = d.hours
WHERE dw.views > 0
  AND d.days = DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour)
  AND d.hours = hour(current_timestamp - INTERVAL (SELECT delta FROM delta) hour)
GROUP BY d.days, d.hours
ORDER BY d.days DESC, d.hours DESC;
