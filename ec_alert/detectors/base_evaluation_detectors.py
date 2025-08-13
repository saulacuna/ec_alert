import logging
from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class DistributionEvaluationDetector(BaseDetector):
    """
    Base class for distribution evaluation detectors with enhanced critical evaluation.
    """
    
    def _additional_verification(self, zscore, zscore_threshold: float, **context) -> bool:
        """
        Enhanced verification for DistributionEvaluationDetector:
        Combines zscore with statistical robustness measures.
        
        Uses multiple statistical indicators to ensure the anomaly is both
        statistically significant and robust.
        """
        current_views = context.get("current_views")
        historical_avg_views = context.get("historical_avg_views")
        stddev_views = context.get("stddev_views")
        
        if any(val is None for val in [current_views, historical_avg_views, stddev_views]):
            return True
            
        current = float(current_views)
        avg = float(historical_avg_views)
        stddev = float(stddev_views)
        
        if stddev == 0:
            return True
        normalized_distance = abs(current - avg) / stddev
        statistical_robustness = normalized_distance >= 2.0
        consistency_factor = min(normalized_distance / 3.0, 1.0)
        adjusted_threshold = zscore_threshold * (1 - consistency_factor * 0.3)
        zscore_condition = abs(zscore) >= adjusted_threshold
        
        return zscore_condition and statistical_robustness
        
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

        self.critical_evaluate(
            zscore, 
            current_views=current,
            historical_avg_views=avg,
            stddev_views=stddev
        )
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
    

class LowerDistributionEvaluationDetector(DistributionEvaluationDetector):
    """
    Base class for distribution evaluation detectors with enhanced critical evaluation.

    This class specifically evaluates lower bounds of distribution anomalies.
    """
        
    def evaluate(self) -> List[Dict]:
        """
        Executes the impressions query and evaluates KPI against a dynamic deviation-based threshold.

        This method focuses on lower bounds of distribution anomalies.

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

        self.triggered = current < lower

        self.critical_evaluate(
            zscore, 
            current_views=current,
            historical_avg_views=avg,
            stddev_views=stddev
        )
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
    Base class for moving average detectors with enhanced critical evaluation.
    """
    
    def _additional_verification(self, zscore, zscore_threshold: float, **context) -> bool:
        """
        Enhanced verification for MovingAverageDetector:
        Adjusts zscore threshold based on proximity to threshold value.
        
        The closer the percentage is to the threshold, the more strict we become
        with the zscore requirement to avoid borderline false positives.
        """
        percentage = context.get("percentage")
        if percentage is None:
            percentage = context.get("kpi_value")

        if percentage is None:
            return True

        try:
            percentage = float(percentage)
            threshold_value = float(self.config.threshold())
        except (ValueError, TypeError) as e:
            logging.ERROR(f"  ⚠️ Error converting to float: {e}")
            return True

        if percentage <= threshold_value:
            confidence_penalty = (threshold_value - percentage) / threshold_value
        else:
            confidence_penalty = 0
        adjusted_threshold = zscore_threshold * (1 + confidence_penalty * 0.5)
        result = abs(zscore) >= adjusted_threshold
        return result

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

        self.critical_evaluate(zscore, percentage=percentage, total=total)

        alert_dict = AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()

        alert_dict["zscore"] = zscore
        alert_dict["critical_alert"] = self.critical_alert

        return alert_dict
