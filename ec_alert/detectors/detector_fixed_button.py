from ec_alert.detectors.base_evaluation_detectors import LowerDistributionEvaluationDetector


class FixedButtonDetector(LowerDistributionEvaluationDetector):
    """
    Detector for total hourly clicks in subscribe button (distribution threshold).

    Description:
        If any value is above the limits defined by the tails of the distribution, it triggers an alert.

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
