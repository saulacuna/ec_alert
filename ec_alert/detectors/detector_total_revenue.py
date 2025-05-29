from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class TotalRevenueDetector(BaseDetector):
    """
    Detector for total hourly revenue (percentage-based threshold).

    Description:
        Checks the percentage of hourly revenue compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """

    default_query_filename = "detector_total_revenue.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Total Revenue Detector"

    def evaluate(self) -> List[Dict]:
        """
        Executes the revenue query and evaluates KPI against threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="one")

        if not result or not isinstance(result[0], dict) or "percentage" not in result[0]:
            return result  # Already wrapped AlertResult on failure

        percentage = float(result[0]["percentage"])
        self.kpi_value = percentage
        threshold_value = self.config.threshold()

        self.triggered = percentage <= threshold_value
        description = (
            f"**Hourly revenue** percentage = {percentage:.2f}% "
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
