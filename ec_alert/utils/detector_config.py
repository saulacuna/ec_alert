import re
from typing import Optional, Dict, Any

from ec_alert.detectors.threshold_config import ThresholdConfig


class DetectorConfig:
    """
    Value object for encapsulating detector runtime configuration.

    This object prioritizes config values from the database. If some fields are
    missing, fallback logic must be handled by the detector itself.

    Attributes:
        channel (str): Notification channel (default: 'alerts').
        query_path (str): SQL path from config or derived from class name.
        visualization_link (Optional[str]): Dashboard link if defined in config.
        threshold_config (ThresholdConfig): Encapsulated threshold logic.

    Args:
        raw_config (dict): Raw configuration from the DB (alerts.detector.config).
        detector_class (str): Class name of the detector (used to derive query path).
        default_threshold (float): Used if threshold not present in config.

    Example:
        config = DetectorConfig(config_dict, detector_class="TotalRevenueDetector")
        threshold = config.threshold("some_key")
    """

    def __init__(self, raw_config: Dict[str, Any], detector_class: str, default_threshold: float = 100.0) -> None:
        if not isinstance(raw_config, dict):
            raise ValueError("DetectorConfig expects a dictionary as input configuration.")

        self._raw: Dict[str, Any] = raw_config
        self._class_name: str = detector_class

        self.channel: str = raw_config.get("channel")
        self.query_path: Optional[str] = raw_config.get("query_path")
        self.visualization_link: Optional[str] = raw_config.get("visualization_link")
        self.threshold_config: ThresholdConfig = ThresholdConfig(raw_config.get("threshold", default_threshold))

    def threshold(self, key: Optional[str] = None) -> float:
        """
        Get the threshold for a specific key, or fallback to default.

        Args:
            key (str, optional): Key like 'device_type' or 'site_type_device'.

        Returns:
            float: Threshold value.
        """
        return self.threshold_config.get(key)

    def get(self, key: str, default: Optional[Any] = None) -> Any:
        """
        Generic access to raw config values.

        Args:
            key (str): Key name in config.
            default (Any): Fallback value.

        Returns:
            Any: Value from config or default.
        """
        return self._raw.get(key, default)

    def __getitem__(self, key: str) -> Any:
        """Enable dictionary-style access for IDE autocompletion."""
        return self._raw.get(key)

    def __repr__(self) -> str:
        return f"<DetectorConfig class={self._class_name} config={self._raw}>"
