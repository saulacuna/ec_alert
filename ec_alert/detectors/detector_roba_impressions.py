from typing import List, Dict
from ec_alert.detectors.base_evaluation_detectors import MovingAverageDetector
from ec_alert.alert.alert_result import AlertResult


class RobaImpressionsDetector(MovingAverageDetector):
    """
    Detector for daily 'roba' impressions per section (percentage-based threshold).

    Description:
        Checks the daily percentage of 'roba' ad impressions per editorial section,
        and alerts when values fall below the threshold.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana visualization panel URL.
        default_database_name (str): Database used for querying.
    """

    default_query_filename = "detector_roba_impressions.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Roba Impressions by Section"

    def __init__(self, **kwargs):
        # Use a lower z-score requirement for critical alerts unless overridden per configuration.
        kwargs.setdefault("critical_zscore_threshold", 2.0)
        super().__init__(**kwargs)
        self.name = "Roba Impressions by Section"

    def evaluate(self) -> List[Dict]:
        """
        Evaluates rows grouped by key_field against thresholds.

        Returns:
            List[Dict]: AlertResult dicts for threshold violations or a single OK result.
        """
        rows = self.fetch_query_results()
        if not rows or not isinstance(rows[0], dict):
            return rows

        alerts = self.build_alerts_from_rows(
            rows,
            key_field="site_type_device",
            value_field="percentage",
            description_template="{key}"
        )
        self.triggered = bool(alerts)
        self.critical_evaluate_from_rows(rows)
        for alert_dict in alerts:
            key = alert_dict.get("description", "").split(" ")[0]
            match = next(
                (r for r in rows if r["site_type_device"] in alert_dict["description"].split(" ")),
                None
            )
            if match:
                alert_dict["kpi_value_absolute"] = float(match.get("total_impressions", 0))
                alert_dict["zscore"] = float(match.get("zscore", 0))

            viz = alert_dict.get("visualization_link")
            if viz and "{item}" in viz:
                alert_dict["visualization_link"] = viz.replace("{item}", key)
            # Note: critical_alert already set by build_alerts_from_rows with individual evaluation

        if not alerts:
            self.kpi_value = None
            alerts = [AlertResult.build(
                triggered=False,
                description="✅ All combinations are above threshold.",
                detector=self
            ).to_dict()]

        return alerts
