import operator
from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class AdUnitCreativeLoadTimeDetector(BaseDetector):
    """
    Detector for ad unit load times exceeding 2 seconds per device + ad_unit combination.

    Description:
        Evaluates the percentage of slow ad loads (≥2s) grouped by device category and ad unit hierarchy.
        Triggers an alert if any combination is below the configured threshold.

    Attributes:
        default_query_filename (str): SQL file used for retrieving data.
        default_visualization_link (str): Grafana panel for monitoring load times per ad unit.
        default_database_name (str): Target database used for query execution.
    """
    default_query_filename = "detector_ad_unit_creative_load_time.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Ad Unit Load Time ≥2s"

    def __init__(self, **kwargs):
        """
        Initializes the AdunitLoadTimeDetector with custom name and config.
        """
        super().__init__(**kwargs)
        self.name = "Ad Unit Load Time ≥2s"

    def evaluate(self) -> List[Dict]:
        """
        Executes the load time query and evaluates each device-adunit pair against the threshold.

        Returns:
            List[Dict]: List of AlertResult dicts for combinations violating the threshold,
                        or one non-triggered result if all are within acceptable limits.
        """
        rows = self.fetch_query_results()
        if not rows or not isinstance(rows[0], dict):
            return rows

        alerts = self.build_alerts_from_rows(
            rows,
            key_field="device_ad_unit",
            value_field="percentage",
            description_template="{key}",
            comparator=operator.ge
        )

        for alert_dict in alerts:
            key = alert_dict.get("description", "").split(" ")[0]
            viz = alert_dict.get("visualization_link")
            if viz and "{item}" in viz:
                alert_dict["visualization_link"] = viz.replace("{item}", key)

        self.triggered = bool(alerts)

        if not alerts:
            self.kpi_value = None
            alerts = [AlertResult.build(
                triggered=False,
                description="✅ All ad units are within expected thresholds.",
                detector=self
            ).to_dict()]

        return alerts