from ec_alert.detectors.base_evaluation_detectors import DistributionEvaluationDetector


class ModalOptionsClosedPageviewsRatioDetector(DistributionEvaluationDetector):
    """
    Detector for total ModalOptionsClosedPageviewsRatioDetector (percentage-based threshold).

    Description:
        Checks the percentage of hourly ModalOptionsClosedPageviewsRatioDetector events compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_modal_options_closed_page_views_ratio.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly Modal Options to Closed Page Views Ratio"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly ModalOptionsClosedPageviewsRatio Detector"