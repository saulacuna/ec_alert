from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from ec_alert.alert.alert_result import AlertResult


class MegaImpressionsDetector(BaseDetector):
    """
    Detector for daily mega impressions per section (percentage-based threshold).

    Description:
        Evaluates the proportion of mega ad impressions in daily aggregates,
        checking if they fall below configured thresholds per section.

    Attributes:
        default_query_filename (str): SQL file to load and execute.
        default_visualization_link (str): Grafana panel for visualizing KPIs.
        default_database_name (str): Target database for the SQL query.
    """

    default_query_filename = "detector_mega_impressions.sql"
    default_visualization_link = "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"
    default_database_name = "reporting_sre"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Mega Impressions by Section"

    def evaluate(self) -> List[Dict]:
        """
        Executes the mega impressions query and compares against thresholds.

        Returns:
            List[Dict]: Alert results for sections that violate the threshold.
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
