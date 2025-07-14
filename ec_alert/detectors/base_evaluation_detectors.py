from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class DistributionEvaluationDetector(BaseDetector):
    """
    Base class for distribution evaluation detectors.
    This class is intended
    """
    def evaluate(self) -> List[Dict]:
        """
        Executes the impressions query and evaluates KPI against a dynamic deviation-based threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="one")

        if not result:
            return []

        current = float(result[0].get("current_views") or 0)
        avg = float(result[0].get("historical_avg_views") or 0)
        stddev = float(result[0].get("stddev_views") or 0)
        threshold_factor = self.config.threshold()

        self.kpi_value = (current / avg) * 100 if avg else 0
        self.kpi_value_absolute = current

        lower = max(avg - threshold_factor * stddev,0)
        upper = avg + threshold_factor * stddev

        self.triggered = current < lower or current > upper

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["lower_bound"] = lower
        alert_dict["upper_bound"] = upper

        return [alert_dict]