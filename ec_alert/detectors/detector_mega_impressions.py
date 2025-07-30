from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class MegaImpressionsDetector(BaseDetector):
    """
    Detector for daily mega impressions per section (percentage-based threshold).

    Description:
        Evaluates the proportion of mega ad impressions in daily aggregates,
        checking if they fall below configured thresholds per section.

    Attributes:
        default_query_filename (str): SQL file to load and execute.
        default_visualization_link (str): Grafana panel for visualizing KPIs.
        default_database_name (str): Target database for the SQL query.
    """

    default_query_filename = "detector_mega_impressions.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    desciption: str = "Mega Impressions by Section"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Mega Impressions by Section"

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
            alert_dict["critical_alert"] = self.critical_alert

        if not alerts:
            self.kpi_value = None
            alerts = [AlertResult.build(
                triggered=False,
                description="✅ All combinations are above threshold.",
                detector=self
            ).to_dict()]

        return alerts