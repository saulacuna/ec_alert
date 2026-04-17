-- PaywallViewsDynamicTotalDetector — SMA (28d) + MAD (6m) robust bounds
-- Center adapts to regime changes in ~4 weeks
-- Dispersion is outlier-resistant (MAD instead of stddev)
with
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
        WHERE detector_class = 'PaywallViewsDynamicTotalDetector'
    ) AS parsed
    ),
    historic_data as(
        select
        min(event_hour) as event_hour,
        date(event_hour) as days,
        hour(event_hour) as hours,
        coalesce(sum(total), 0) as views
        from reporting_sre.paywall_views_hourly
        WHERE
        init_by in ('paywall_dynamic')
          and modal_page in ('paywall_options')
          and page in ('editorial')
        and event_hour between date(current_timestamp - interval (select delta from delta) hour) - interval 6 month
            and date(current_timestamp - interval (select delta from delta) hour) - interval 1 day
        group by days, hours
        ORDER BY days desc , hours desc
    ),
    data as (
    SELECT
        DATE(event_hour) AS days,
        hour(event_hour) AS hours,
        sum(total) AS views
    FROM reporting_sre.paywall_views_hourly
        WHERE DATE(event_hour) >= date(current_timestamp - interval (select delta from delta) hour)
            and  modal_page in ('paywall_options')
    and init_by in ('paywall_dynamic')
    and page in ('editorial')
      GROUP BY days, hours ORDER BY days desc , hours desc
    )
SELECT
    d.days,
    d.hours,
    sma.sma_center                                          as historical_avg_views,
    d.views / sma.sma_center                                as moving_ratio,
    mad.mad_stddev                                          as stddev_views,
    mad.mad_n                                               AS n_obs,
    SQRT(mad.mad_n)                                         AS sqrt_n,
    GREATEST(sma.sma_center - 1.28 * mad.mad_stddev / SQRT(mad.mad_n), 0) AS lower_bound,
    sma.sma_center + 1.28 * mad.mad_stddev / SQRT(mad.mad_n) AS upper_bound,
    d.views                                                 AS current_views,
    (d.views - sma.sma_center) / mad.mad_stddev             AS zscore
FROM data d
-- SMA: 14-day average, same hour of day
CROSS JOIN LATERAL (
    SELECT AVG(dw.views) AS sma_center
    FROM historic_data dw
    WHERE dw.hours = d.hours
      AND dw.views IS NOT NULL
      AND dw.days < date(current_timestamp - interval (select delta from delta) hour)
      AND dw.days >= date(current_timestamp - interval (select delta from delta) hour) - interval 29 day
) sma
-- MAD: median absolute deviation over full 6-month window, converted to stddev equivalent
CROSS JOIN LATERAL (
    SELECT mad_calc.mad_val * 1.4826 AS mad_stddev, mad_calc.n_obs AS mad_n
    FROM (
        SELECT AVG(abs_dev) AS mad_val, cnt AS n_obs
        FROM (
            SELECT
                abs_dev,
                ROW_NUMBER() OVER (ORDER BY abs_dev) AS rn,
                COUNT(*) OVER () AS cnt
            FROM (
                SELECT ABS(dw.views - med.median_val) AS abs_dev
                FROM historic_data dw
                CROSS JOIN (
                    -- Median of historic views for this hour
                    SELECT AVG(views) AS median_val
                    FROM (
                        SELECT
                            views,
                            ROW_NUMBER() OVER (ORDER BY views) AS rn,
                            COUNT(*) OVER () AS cnt
                        FROM historic_data dw3
                        WHERE dw3.hours = d.hours
                          AND dw3.views IS NOT NULL
                    ) r
                    WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
                ) med
                WHERE dw.hours = d.hours
                  AND dw.views IS NOT NULL
            ) deviations
        ) ranked_dev
        WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
    ) mad_calc
) mad
WHERE d.views > 0
  AND d.days = date(current_timestamp - interval (select delta from delta) hour)
  AND d.hours = hour(current_timestamp - interval (select delta from delta) hour)
  AND sma.sma_center IS NOT NULL
  AND mad.mad_stddev > 0
order by d.days desc, d.hours desc;
