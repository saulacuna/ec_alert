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
        zscore = float(result[0].get("zscore") or 0)
        threshold_factor = self.config.threshold()

        self.kpi_value = (current / avg) * 100 if avg else 0
        self.kpi_value_absolute = current

        lower = max(avg - threshold_factor * stddev,0)
        upper = avg + threshold_factor * stddev

        self.triggered = current < lower or current > upper
        self.critical_evaluate(zscore)
        self.zscore = zscore

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["lower_bound"] = lower
        alert_dict["upper_bound"] = upper
        alert_dict["zscore"] = zscore
        alert_dict["critical_alert"] = self.critical_alert

        return [alert_dict]
    

class MovingAverageDetector(BaseDetector):
    """
    Base class for moving average detectors.
    This class is intended
    """
    def evaluate(self) -> List[Dict]:
        """
        Executes the query and evaluates KPI against threshold.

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
        threshold_value = self.config.threshold()
        self.zscore = zscore

        self.triggered = percentage <= threshold_value
        self.critical_evaluate(zscore)

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["zscore"] = zscore
        alert_dict["critical_alert"] = self.critical_alert

        return alert_dict
