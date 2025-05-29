from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class RobaImpressionsDetector(BaseDetector):
    """
    Detector for daily 'roba' impressions per section (percentage-based threshold).

    Description:
        Checks the daily percentage of 'roba' ad impressions per editorial section,
        and alerts when values fall below the threshold.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana visualization panel URL.
        default_database_name (str): Database used for querying.
    """

    default_query_filename = "detector_roba_impressions.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Roba Impressions by Section"

    def evaluate(self) -> List[Dict]:
        """
        Executes the roba impressions query and evaluates thresholds.

        Returns:
            List[Dict]: One alert per section violating the threshold.
        """
        rows = self.fetch_query_results()
        if not rows or not isinstance(rows[0], dict):
            return rows

        alerts = self.build_alerts_from_rows(
            rows,
            key_field="site_type_device",
            value_field="percentage",
            description_template="**{key}** has percentage = {value:.2f}% (threshold = {threshold}%)"
        )

        if alerts:
            self.triggered = True
            return alerts

        self.triggered = False
        self.kpi_value = None

        return [AlertResult(
            triggered=False,
            description="✅ All device-site combinations are above threshold.",
            kpi_value=None,
            threshold=self.config.threshold(),
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
