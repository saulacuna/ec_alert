from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class TotalImpressionsDetector(BaseDetector):
    """
    Detector for total hourly impressions (percentage-based threshold).

    Description:
        Checks the percentage of hourly impressions compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_total_impressions.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Total Impressions Detector"

    def evaluate(self) -> List[Dict]:
        """
        Executes the impressions query and evaluates KPI against threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="one")

        if not result or not isinstance(result[0], dict) or "percentage" not in result[0]:
            return result
        percentage = float(result[0]["percentage"])
        self.kpi_value = percentage
        threshold_value = self.config.threshold()

        self.triggered = percentage <= threshold_value
        description = (
            f"**Hourly impressions** percentage = {percentage:.2f}% "
            f"(threshold = {threshold_value}%)"
        )

        return [AlertResult(
            triggered=self.triggered,
            description=description,
            kpi_value=percentage,
            threshold=threshold_value,
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
