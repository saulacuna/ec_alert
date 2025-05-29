from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class AdUnitLoadTimeDetector(BaseDetector):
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
    default_query_filename = "detector_ad_unit_load_time.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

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

        alerts = [
            AlertResult.from_row_dict(
                row,
                threshold=self.config.threshold_config.get(row["device_ad_unit"]),
                key_field="device_ad_unit",
                value_field="percentage",
                description_template="⏱️ Slow loads for **{key}**: {value:.1f}% ≥ threshold {threshold}%",
                visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
                channel=self.config.channel
            ).to_dict()
            for row in rows
            if float(row["percentage"]) >= self.config.threshold_config.get(row["device_ad_unit"])
        ]

        if alerts:
            self.triggered = True
            return alerts

        self.triggered = False
        self.kpi_value = None

        return [AlertResult(
            triggered=False,
            description="✅ All ad units are loading below threshold levels.",
            kpi_value=None,
            threshold=self.config.threshold(),
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
