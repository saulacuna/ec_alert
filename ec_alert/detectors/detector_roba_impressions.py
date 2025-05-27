from ec_alert.detectors.base import BaseDetector
from db_connectors import mysql
from sqlalchemy import text
import logging

from ec_alert.detectors.threshold_config import ThresholdConfig


class RobaImpressionsDetector(BaseDetector):
    """
    Detector for evaluating daily Roba campaign impressions percentage.

    This detector compares the total impressions of each (site_name + site_type + device_type)
    group for the previous day against a moving average from the past 4 weeks for the same
    day of the week.

    If the percentage is below the configured threshold (default: 80), an alert is triggered.

    Returns:
        dict: standardized output with:
            - triggered (bool): if any KPI value is below threshold
            - description (str): explanation and list of failing segments
            - kpi_value (float): lowest percentage found
            - threshold (float): alert threshold
            - visualization_link (str): optional link to Grafana or dashboard
    """
    def get_default_visualization_link(self):
        return "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"

    def get_default_query_path(self):
        file_name= "detector_Roba_impressions.sql"
        try:
            from importlib_resources import files
            return files("queries").joinpath(file_name)
        except (ImportError, ModuleNotFoundError):
            return self.get_local_query_path(file_name)

    def evaluate(self):
        self.name = "Daily ROBA Impressions Detector"
        self.description = self.config.get(
            "query_description",
            "Detects drops in ROBA impressions by site_type_device."
        )
        self.notify_channel = self.config.get("channel")

        thresholds = ThresholdConfig(self.config.get("threshold", 70))

        try:
            with mysql.start("reporting_sre").connect() as conn:
                sql_path = self.config.get("query_path") or self.get_default_query_path()
                with open(sql_path) as file:
                    sql = file.read()
                result = conn.execute(text(sql)).mappings().fetchall()
        except Exception as e:
            logging.warning(f"Error executing query: {e}")
            return [{
                "triggered": True,
                "description": f"Query execution failed: {e}",
                "kpi_value": None,
                "threshold": thresholds.default,
                "visualization_link": None,
                "channel": self.notify_channel
            }]

        alerts = []

        for row in result:
            key = row["site_type_device"]
            percentage = float(row["percentage"])
            threshold = thresholds.get(key)

            if percentage < threshold:
                alerts.append({
                    "triggered": True,
                    "description": f"Low ROBA impressions for {key}: {percentage:.1f}% < threshold {threshold}%",
                    "kpi_value": percentage,
                    "threshold": threshold,
                    "visualization_link": self.get_default_visualization_link(),
                    "channel": self.notify_channel
                })

        if alerts:
            return alerts

        max_threshold = thresholds.default
        lowest = min([float(r["percentage"]) for r in result], default=None)

        return [{
            "triggered": False,
            "description": "All ROBA impressions are above threshold.",
            "kpi_value": lowest,
            "threshold": max_threshold,
            "visualization_link": self.get_default_visualization_link(),
            "channel": self.notify_channel
        }]