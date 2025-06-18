from typing import List, Dict, Any
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class FixedButtonDetector(BaseDetector):
    """
    Detector for total hourly clicks in subscribe button (absolute threshold).

    Description:
        If any value is above the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_fixed_button_event_totals.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly Clicks"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Clicks in Subscribe Button Detector"

    def evaluate(self) -> List[Dict[str,Any]]:
        """
        Executes the click subscribe query and evaluates the total events for each hours against threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        result = self.fetch_query_results(fetch="all")

        if not result:
            return result

        event_totals = [item.get('event_totals',0) for item in result]
        threshold_value = self.config.threshold()
        self.triggered = any(value > threshold_value for value in event_totals)

        return [AlertResult.build(
            triggered=self.triggered,
            description=self.description,
            detector=self
        ).to_dict()]
