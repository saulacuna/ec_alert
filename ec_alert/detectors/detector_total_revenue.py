from typing import List, Dict
from ec_alert.detectors.base_evaluation_detectors import MovingAverageDetector
from ec_alert.alert.alert_result import AlertResult


class TotalRevenueDetector(MovingAverageDetector):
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
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly revenue"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Total Revenue Detector"

    def _additional_verification(self, zscore, zscore_threshold: float, **context) -> bool:
        """
        Enhanced verification for TotalRevenueDetector:
        Handles both low and high revenue anomalies with different logic.
        """
        percentage = context.get("percentage")
        if percentage is None:
            return True

        try:
            percentage = float(percentage)
            threshold_value = float(self.config.threshold())
        except (ValueError, TypeError):
            return True

        if percentage <= threshold_value:
            confidence_penalty = (threshold_value - percentage) / threshold_value
            adjusted_threshold = zscore_threshold * (1 + confidence_penalty * 0.5)
            return abs(zscore) >= adjusted_threshold

        elif percentage > (threshold_value + 250):
            high_revenue_threshold = zscore_threshold * 0.8
            return abs(zscore) >= high_revenue_threshold

        else:
            return abs(zscore) >= zscore_threshold

    def evaluate(self) -> List[Dict]:
        """
        Executes the revenue query and evaluates KPI against threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="one")

        if not result or not isinstance(result[0], dict) or "percentage" not in result[0]:
            return result

        percentage = float(result[0].get("percentage") or 0)
        total = float(result[0].get("total") or 0)
        zscore = float(result[0].get("zscore") or 0)
        self.kpi_value = percentage
        self.kpi_value_absolute = total
        self.zscore = zscore
        threshold_value = self.config.threshold()

        self.triggered = percentage <= threshold_value or percentage > (threshold_value + 250)

        self.critical_evaluate(zscore, percentage=percentage, total=total)

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["zscore"] = zscore
        alert_dict["critical_alert"] = self.critical_alert

        return [alert_dict]
