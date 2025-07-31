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
        WHERE detector_class = 'PaywallViewsHardSubscriberDetector'
    ) AS parsed
    ),
    data_window as(
        select
        date(event_hour) as days,
        hour(event_hour) as hours,
        sum(total) as views
        from reporting_sre.paywall_views_hourly
        WHERE
        init_by in ('paywall_hard')
          and modal_page in ('paywall_options')
          and user_type in ('b2c', 'premium')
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
    and user_type in ('b2c', 'premium')
    and init_by in ('paywall_hard')
    and page in ('editorial')
      GROUP BY days, hours ORDER BY days desc , hours desc
    )
SELECT
    d.days,
    d.hours,
    avg(dw.views)                                           as historical_avg_views,
    d.views/avg(dw.views)                                   as moving_ratio,
    STDDEV(dw.views)                                        as stddev_views,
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
  AND d.days = date(current_timestamp - interval (select delta from delta) hour)
    AND d.hours = hour(current_timestamp - interval (select delta from delta) hour)
group by d.days, d.hours
order by d.days desc , d.hours desc;
