from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from db_connectors import mysql
from sqlalchemy import text
from ec_alert.utils.alert_result import AlertResult


class AdUnitLoadTimeDetector(BaseDetector):
    """
    Detector for ad unit load times exceeding 2 seconds per device + ad_unit combination.
    """

    def get_default_query_filename(self) -> str:
        return "detector_ad_unit_load_time.sql"

    def get_default_visualization_link(self) -> str:
        return "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"

    def evaluate(self) -> List[Dict]:
        self.name = "Ad Unit Load Time ≥2s"
        self.kpi_value = None
        self.triggered = None

        try:
            with mysql.start("reporting_sre").connect() as conn:
                query = self.load_query()
                result = conn.execute(text(query)).mappings().fetchall()
        except Exception as e:
            return [AlertResult(
                triggered=True,
                description=f"Query execution failed: {e}",
                threshold=self.config.threshold(),
                channel=self.config.channel,
                visualization_link=self.config.visualization_link or self.get_default_visualization_link()
            ).to_dict()]

        thresholds = self.config.threshold_config

        alerts = [
            AlertResult.from_row_dict(
                row,
                threshold=thresholds.get(row["device_ad_unit"]),
                key_field="device_ad_unit",
                value_field="percentage",
                description_template="Slow loads for **{key}**: {value:.1f}% ≥ threshold {threshold}%",
                visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
                channel=self.config.channel
            ).to_dict()
            for row in result
            if float(row["percentage"]) >= thresholds.get(row["device_ad_unit"])
        ]
        if alerts:
            return alerts

        thresholds = self.config.threshold_config
        non_triggered = [
            float(row["percentage"])
            for row in result
            if float(row["percentage"]) >= thresholds.get(row["device_ad_unit"])
        ]

        lowest = min(non_triggered, default=None)

        return [AlertResult(
            triggered=False,
            description="All ad units are loading below threshold levels.",
            kpi_value=lowest,
            threshold=thresholds.default,
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
