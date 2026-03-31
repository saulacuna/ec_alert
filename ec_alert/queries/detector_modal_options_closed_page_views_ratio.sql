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
-- Target evaluation day and hour
eval_hour AS (
    SELECT
        DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) AS eval_day,
        HOUR(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) AS eval_h
),
-- Current data point
data as (
    SELECT
        DATE(event_hour) AS days,
        HOUR(event_hour) AS hours,
        views
    FROM raw_data, eval_hour
    WHERE DATE(event_hour) = eval_day
      AND HOUR(event_hour) = eval_h
),
-- Historical window: same hour, excluding last day
data_window as(
    SELECT
        DATE(event_hour) AS days,
        HOUR(event_hour) AS hours,
        views
    FROM raw_data, eval_hour
    WHERE HOUR(event_hour) = eval_h
      AND event_hour < DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 1 day
      AND views > 0
),
-- SMA: 14-day simple moving average (same hour of day)
sma AS (
    SELECT AVG(views) AS sma_center
    FROM data_window
    WHERE days >= DATE(current_timestamp - INTERVAL (SELECT delta FROM delta) hour) - INTERVAL 15 day
),
-- MAD: median of |x - median(x)| over full 6-month window
hist_median AS (
    SELECT AVG(views) AS median_val
    FROM (
        SELECT views,
               ROW_NUMBER() OVER (ORDER BY views) AS rn,
               COUNT(*) OVER () AS cnt
        FROM data_window
    ) ranked
    WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
),
mad AS (
    SELECT AVG(abs_dev) AS mad_val
    FROM (
        SELECT abs_dev,
               ROW_NUMBER() OVER (ORDER BY abs_dev) AS rn,
               COUNT(*) OVER () AS cnt
        FROM (
            SELECT ABS(dw.views - hm.median_val) AS abs_dev
            FROM data_window dw
            CROSS JOIN hist_median hm
        ) deviations
    ) ranked_dev
    WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
)
SELECT
    d.days,
    d.hours,
    sma.sma_center                                              AS historical_avg_views,
    d.views / sma.sma_center                                    AS moving_ratio,
    mad.mad_val * 1.4826                                        AS stddev_views,
    (SELECT COUNT(*) FROM data_window)                          AS n_obs,
    SQRT((SELECT COUNT(*) FROM data_window))                    AS sqrt_n,
    GREATEST(sma.sma_center - 2 * mad.mad_val * 1.4826 / SQRT((SELECT COUNT(*) FROM data_window)), 0) AS lower_bound_confidence,
    sma.sma_center + 2 * mad.mad_val * 1.4826 / SQRT((SELECT COUNT(*) FROM data_window))               AS upper_bound_confidence,
    GREATEST(sma.sma_center - 2 * mad.mad_val * 1.4826, 0)     AS lower_bound_deviation,
    sma.sma_center + 2 * mad.mad_val * 1.4826                  AS upper_bound_deviation,
    d.views                                                     AS current_views,
    (d.views - sma.sma_center) / (mad.mad_val * 1.4826)        AS zscore
FROM data d
CROSS JOIN sma
CROSS JOIN mad
ORDER BY d.days DESC, d.hours DESC;
