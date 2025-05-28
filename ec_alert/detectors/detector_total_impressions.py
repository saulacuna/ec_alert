from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from db_connectors import mysql
from sqlalchemy import text
from ec_alert.utils.alert_result import AlertResult


class TotalImpressionsDetector(BaseDetector):
    """
    Detector for total hourly impressions (percentage-based threshold).
    """

    def get_default_query_filename(self) -> str:
        """
        Returns the SQL filename used by this detector.

        Returns:
            str: SQL file name.
        """
        return "detector_total_impressions.sql"

    def get_default_visualization_link(self) -> str:
        """
        Returns the default dashboard link for this detector.

        Returns:
            str: Full URL to the visualization dashboard.
        """
        return "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"

    def evaluate(self) -> List[Dict]:
        """
        Executes the impressions query and evaluates KPI against threshold.

        Returns:
            List[Dict]: A single AlertResult as dictionary.
        """
        self.name = "Hourly Total Impressions Detector"
        self.kpi_value = None
        self.triggered = None

        try:
            with mysql.start(db_name="reporting_sre").connect() as conn:
                query = self.load_query()
                result = conn.execute(text(query)).mappings().fetchone()
        except Exception as e:
            return [AlertResult(
                triggered=True,
                description=f"Query execution failed: {e}",
                threshold=self.config.threshold(),
                channel=self.config.channel,
                visualization_link=self.config.visualization_link or self.get_default_visualization_link()
            ).to_dict()]

        percentage = float(result["percentage"]) if result and "percentage" in result else None
        self.kpi_value = percentage
        threshold_value = self.config.threshold()

        self.triggered = percentage is not None and percentage <= threshold_value
        description = (
            f"**Hourly impressions** percentage = {percentage:.2f}% "
            f"(threshold = {threshold_value}%)"
            if percentage is not None else "No KPI value retrieved."
        )

        return [AlertResult(
            triggered=self.triggered,
            description=description,
            kpi_value=percentage,
            threshold=threshold_value,
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
