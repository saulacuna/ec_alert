from typing import List, Dict
from ec_alert.detectors.base import BaseDetector
from db_connectors import mysql
from sqlalchemy import text
from ec_alert.utils.alert_result import AlertResult


class RobaImpressionsDetector(BaseDetector):
    """
    Detector for ROBA campaign impressions per site_type_device.
    """

    def get_default_query_filename(self) -> str:
        return "detector_roba_impressions.sql"

    def get_default_visualization_link(self) -> str:
        return "https://elconfidencial.grafana.net/d/bee4ef2mrrdhce/dfp"

    def evaluate(self) -> List[Dict]:
        self.name = "Daily ROBA Impressions Detector"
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

        alerts = self.build_alerts_from_rows(
            result,
            key_field="site_type_device",
            value_field="percentage",
            description_template="Low ROBA impressions for **{key}**: {value:.1f}% < threshold {threshold}%"
        )

        if alerts:
            return alerts

        thresholds = self.config.threshold_config
        non_triggered = [
            float(row["percentage"])
            for row in result
            if float(row["percentage"]) >= thresholds.get(row["site_type_device"])
        ]

        lowest = min(non_triggered, default=None)

        return [AlertResult(
            triggered=False,
            description="All ROBA impressions are above threshold.",
            kpi_value=lowest,
            threshold=thresholds.default,
            visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
            channel=self.config.channel
        ).to_dict()]
