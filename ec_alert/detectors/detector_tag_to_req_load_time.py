from ec_alert.detectors.detector_creative_load_time import CreativeLoadTimeDetector


class TagToReqTimeDetector(CreativeLoadTimeDetector):
    """
    Detector for tag to request times > 2 seconds by device category.

    Description:
        Evaluates the percentage of slow loads (>2s) grouped by device category.
        Triggers an alert if any device category exceeds the configured threshold.

    Attributes:
        default_query_filename (str): SQL file used for retrieving data.
        default_visualization_link (str): Grafana panel for monitoring load times.
        default_database_name (str): Target database used for query execution.
    """
    default_query_filename = "detector_tag_to_req_load_time.sql"
    description: str = "Tag to Request Time >2s by Device"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "Tag to Request Time >2s by Device"