WITH
delta AS (
    SELECT
        CASE unit
             WHEN 'days'    THEN delta_value * 24
             WHEN 'hours'   THEN delta_value
             WHEN 'minutes' THEN delta_value / 60
             WHEN 'seconds' THEN delta_value / 3600
             WHEN 'weeks'   THEN delta_value * 24 * 7
        END AS delta,
        threshold
    FROM (
        SELECT
            JSON_UNQUOTE(JSON_EXTRACT(config,'$.query_timedelta.unit')) AS unit,
            CAST(JSON_UNQUOTE(JSON_EXTRACT(config,'$.query_timedelta.delta')) AS DECIMAL(10,2)) AS delta_value,
            CAST(JSON_UNQUOTE(
                    COALESCE(JSON_EXTRACT(config,'$.threshold.default'),
                             JSON_EXTRACT(config,'$.threshold'))
                 ) AS DECIMAL(10,2)) AS threshold
        FROM alerts.detector
        WHERE detector_class = 'ModalOptionsClosedPageviewsRatioDetector'
        LIMIT 1
    ) AS parsed
),
historic_data AS (
    SELECT
        MIN(p.event_hour) AS event_hour,
        DATE(p.event_hour) AS days,
        HOUR(p.event_hour) AS hours,
        CASE
            WHEN c.totals > 0 THEN SUM(p.total) / SUM(c.totals) * 100
            ELSE NULL
        END AS totals
    FROM (
        SELECT
            event_hour,
            sum(total) as total
        FROM reporting_sre.paywall_views_hourly
        WHERE modal_page = 'paywall_options'
        AND page = 'editorial'
        AND init_by = 'paywall_hard'
        AND event_app = 'web'
        AND user_type IN ('regular', '')
        AND DATE(event_hour) >= DATE($__timeFrom() - INTERVAL (SELECT delta FROM delta) HOUR) - INTERVAL $delta_window MONTH
        GROUP BY event_hour
    ) p
    LEFT JOIN (
        SELECT *
        FROM reporting_sre.closed_pv_hourly
        WHERE DATE(event_hour) >= DATE($__timeFrom() - INTERVAL (SELECT delta FROM delta) HOUR) - INTERVAL $delta_window MONTH
    ) c
    ON DATE(c.event_hour) = DATE(p.event_hour)
    AND HOUR(c.event_hour) = HOUR(p.event_hour)
    group by days, hours
),
current_data AS (
    SELECT *
    FROM historic_data
    WHERE $__timeFilter(event_hour)
)
SELECT
    CONVERT_TZ(cd.event_hour,'Europe/Madrid','UTC') AS time,

    -- Centro: SMA 14 dias (misma hora)
    ROUND(ws.sma_center, 2) AS historical_avg_views,
    ROUND(cd.totals / ws.sma_center, 3) AS moving_ratio,

    -- Dispersion: MAD de ventana larga (convertido a equiv. stddev)
    ROUND(ws.mad_stddev, 2) AS stddev_views,
    ROUND(SQRT(ws.mad_n), 2) AS sqrt_n,

    -- Bounds: SMA ± threshold × MAD_stddev / sqrt(n)
    ROUND(GREATEST(ws.sma_center - d.threshold * ws.mad_stddev / SQRT(ws.mad_n), 0), 2) AS lower_bound,
    ROUND(ws.sma_center + d.threshold * ws.mad_stddev / SQRT(ws.mad_n), 2) AS upper_bound,

    -- Zscore relativo al SMA
    ROUND((cd.totals - ws.sma_center) / ws.mad_stddev, 2) AS z_score,

    100 AS umbral_media_movil,

    -- Bounds de desviacion: SMA ± threshold × MAD_stddev (lo que dispara la alerta)
    ROUND(GREATEST(ws.sma_center - d.threshold * ws.mad_stddev, 0), 2) AS umbral_inferior_desviación,
    ROUND(ws.sma_center + d.threshold * ws.mad_stddev, 2) AS umbral_superior_desviación,

    ROUND((cd.totals / ws.sma_center) * 100, 2) AS porcentaje_vs_media_movil,
    cd.totals AS ratio

FROM current_data cd
CROSS JOIN delta d
JOIN LATERAL (
    -- SMA: media de ultimos 14 dias, misma hora
    SELECT sma.sma_center, mad.mad_stddev, mad.mad_n
    FROM (
        SELECT AVG(hd.totals) AS sma_center
        FROM historic_data hd
        WHERE hd.hours = HOUR(cd.event_hour)
          AND hd.totals IS NOT NULL
          AND hd.event_hour <  DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR) - INTERVAL 1 DAY
          AND hd.event_hour >= DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR) - INTERVAL 15 DAY
    ) sma
    CROSS JOIN (
        -- MAD: sobre ventana larga ($delta_window meses)
        SELECT mad_val.mad_val * 1.4826 AS mad_stddev, mad_val.n_obs AS mad_n
        FROM (
            SELECT AVG(abs_dev) AS mad_val, cnt AS n_obs
            FROM (
                SELECT
                    abs_dev,
                    ROW_NUMBER() OVER (ORDER BY abs_dev) AS rn,
                    COUNT(*) OVER () AS cnt
                FROM (
                    SELECT ABS(hd.totals - med.median_val) AS abs_dev
                    FROM historic_data hd
                    CROSS JOIN (
                        SELECT AVG(totals) AS median_val
                        FROM (
                            SELECT
                                totals,
                                ROW_NUMBER() OVER (ORDER BY totals) AS rn,
                                COUNT(*) OVER () AS cnt
                            FROM historic_data hd3
                            WHERE hd3.hours = HOUR(cd.event_hour)
                              AND hd3.totals IS NOT NULL
                              AND hd3.event_hour <  DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR) - INTERVAL 1 DAY
                              AND hd3.event_hour >= DATE_SUB(
                                                        DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR),
                                                        INTERVAL $delta_window MONTH
                                                    )
                        ) r
                        WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
                    ) med
                    WHERE hd.hours = HOUR(cd.event_hour)
                      AND hd.totals IS NOT NULL
                      AND hd.event_hour <  DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR) - INTERVAL 1 DAY
                      AND hd.event_hour >= DATE_SUB(
                                                DATE_SUB(cd.event_hour, INTERVAL d.delta HOUR),
                                                INTERVAL $delta_window MONTH
                                            )
                ) deviations
            ) ranked_dev
            WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))
        ) mad_val
    ) mad
) ws ON TRUE
ORDER BY cd.event_hour;
