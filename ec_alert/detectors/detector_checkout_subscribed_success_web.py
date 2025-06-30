from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class CheckoutSubscribedSuccessWebDetector(BaseDetector):
    """
    Detector for total Subscribed Success (deviation-based threshold).

    Description:
        Checks the deviation of hourly Subscribed Success compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_checkout_subscribed_success_web.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly Checkout Subscribed Success"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Checkout Subscribed Success Detector"

    def evaluate(self) -> List[Dict]:
        """
        Executes the Checkout Subscribed Success query and evaluates KPI against a dynamic deviation-based threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="one")

        if not result:
            return []

        current = float(result[0].get("current_views") or 0)
        avg = float(result[0].get("historical_avg_views") or 0)
        stddev = float(result[0].get("stddev_views") or 0)
        sqrt_n = float(result[0].get("sqrt_n") or 0)
        threshold_factor = self.config.threshold()

        self.kpi_value = (current / avg) * 100 if avg else 0
        self.kpi_value_absolute = current

        lower = max(avg - threshold_factor * stddev / sqrt_n,0)
        upper = avg + threshold_factor * stddev / sqrt_n

        self.triggered = current < lower or current > upper

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["lower_bound"] = lower
        alert_dict["upper_bound"] = upper

        return [alert_dict]