from ec_alert.detectors.base_evaluation_detectors import DistributionEvaluationDetector


class CheckoutSubscribedSuccessNativeAppDetector(DistributionEvaluationDetector):
    """
    Detector for total Subscribed Success (deviation-based threshold).

    Description:
        Checks the percentage of hourly Subscribed Success compared to the historical average.
        If the value is below the defined threshold, it triggers an alert.

    Attributes:
        default_query_filename (str): SQL file to be executed.
        default_visualization_link (str): Grafana panel URL for visual reference.
        default_database_name (str): Target database for query execution.
    """
    default_query_filename = "detector_checkout_subscribed_success_native_app.sql"
    default_visualization_link = "https://datos.elconfi.net/d/bee4ef2mrrdhce/sre-admanager-kpis"
    default_database_name = "reporting_sre"
    description: str = "Hourly Checkout Subscribed Success"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Hourly Checkout Subscribed Success Detector"