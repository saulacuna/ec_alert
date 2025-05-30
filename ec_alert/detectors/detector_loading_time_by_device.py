from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class LoadingTimeByDeviceDetector(BaseDetector):
    """
    Detector for ad loading times > 2 seconds by device category.

    Description:
        Evaluates the percentage of slow ad loads (>2s) grouped by device category.
        Triggers an alert if any device category exceeds the configured threshold.

    Attributes:
        default_query_filename (str): SQL file used for retrieving data.
        default_visualization_link (str): Grafana panel for monitoring load times.
        default_database_name (str): Target database used for query execution.
    """
    default_query_filename = "detector_loading_time_by_device.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

    def __init__(self, **kwargs):
        """
        Initializes the LoadingTimeByDeviceDetector with config and name.
        """
        super().__init__(**kwargs)
        self.name = "Loading Time >2s by Device"

    def evaluate(self) -> List[Dict]:
        """
        Executes the loading time query and builds alerts per device category.

        Returns:
            List[Dict]: List of AlertResult dicts for slow load cases,
                        or one OK if all are within acceptable limits.
        """
        rows = self.fetch_query_results()
        if not rows or not isinstance(rows[0], dict):
            return rows

        alerts = [
            AlertResult.from_row_dict(
                row,
                threshold=self.config.threshold_config.get(row["device_category"]),
                key_field="device_category",
                value_field="percentage",
                description_template="⏱️ Device **{key}** has {value:.1f}% loads >2s (threshold = {threshold}%)",
                visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
                channel=self.config.channel
            ).to_dict()
            for row in rows
            if float(row["percentage"]) >= self.config.threshold_config.get(row["device_category"])
        ]

        self.triggered = bool(alerts)
        self.kpi_value = None

        return alerts if alerts else [AlertResult(
            triggered=False,
            description="✅ All devices are loading within acceptable limits.",
            kpi_value=None,
            threshold=self.config.threshold(),
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
