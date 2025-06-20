from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class PaywallViewsBySubscribersDetector(BaseDetector):
    """
    Detector for total PaywallViewsBySubscribers (percentage-based threshold).

    Description:
        Checks the percentage of hourly PaywallViews compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_total_impressions.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly PaywallViews"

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

        percentage = float(result[0].get("percentage") or 0)
        total_impressions = float(result[0].get("total_impressions") or 0)
        self.kpi_value = percentage
        self.kpi_value_absolute = total_impressions
        threshold_value = self.config.threshold()

        self.triggered = percentage <= threshold_value

        return [AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()]
