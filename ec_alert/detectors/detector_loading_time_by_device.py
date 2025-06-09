import operator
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
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Loading Time >2s by Device"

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

        alerts = self.build_alerts_from_rows(
            rows,
            key_field="device_category",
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
                description="✅ All devices have acceptable load times.",
                detector=self
            ).to_dict()]

        return alerts
