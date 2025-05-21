from detectors.base import BaseDetector
from db_connectors import mysql
from detectors.threshold_config import ThresholdConfig


class TotalImpressionsDetector(BaseDetector):
    """
    Detector for evaluating the hourly total impressions percentage.

    Reads a predefined SQL query from file and checks whether
    the current percentage of impressions is below or equal to the threshold.

    Returns:
        dict: standardized output with:
            - triggered (bool): if the KPI value is under threshold
            - description (str): human-readable explanation
            - kpi_value (float): actual KPI from DB
            - threshold (float): configured threshold
            - visualization_link (str): optional link to Grafana or similar
    """

    def evaluate(self):
        engine = mysql.start(db_name="reporting_sre")
        query_path = self.config.get("query_path", "queries/detector_total_impressions.sql")

        try:
            with open(query_path) as f:
                query = f.read()
        except FileNotFoundError:
            self.description = f"Query file not found: {query_path}"
            self.triggered = False
            return self.to_result()

        with engine.connect() as conn:
            result = conn.execute(query).fetchone()

        percentage = result["percentage"] if result and "percentage" in result else None
        self.kpi_value = float(percentage) if percentage is not None else None

        thresholds = ThresholdConfig(self.config.get("threshold", 100))
        threshold_value = thresholds.get()

        self.threshold = threshold_value
        self.triggered = self.kpi_value is not None and self.kpi_value <= self.threshold

        if self.kpi_value is not None:
            self.description = (
                f"Hourly impressions percentage = {self.kpi_value:.2f}% "
                f"(threshold = {self.threshold}%)"
            )
        else:
            self.description = "No KPI value retrieved."

        self.visualization_link = "https://grafana/alert-detail"

        return self.to_result()
