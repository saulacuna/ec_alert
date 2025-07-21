from typing import List, Dict
from ec_alert.detectors.base_evaluation_detectors import MovingAverageDetector
from ec_alert.alert.alert_result import AlertResult


class TotalImpressionsInteriorDetector(MovingAverageDetector):
    """
    Detector for total hourly interior impressions (percentage-based threshold).

    Description:
        Checks the percentage of hourly interior impressions compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_total_impressions_interior.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly Impressions Interior"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Total Impressions Interior Detector"
