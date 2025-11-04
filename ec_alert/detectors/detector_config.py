from typing import Optional, Dict, Any, Union

from ec_alert.alert.alert_categories import ALERT_CATEGORIES
from ec_alert.detectors.threshold_config import ThresholdConfig


class InvalidDetectorConfig(Exception):
    """Raised when the detector config is invalid."""


class DetectorConfig:
    VALID_ALERT_CATEGORIES = set(ALERT_CATEGORIES.keys())
    """
    Value object that encapsulates and validates detector runtime configuration.

    Attributes:
        channel (str): Notification channel.
        query_path (Optional[str]): SQL file path override.
        visualization_link (Optional[str]): Link to dashboard panel.
        threshold_config (ThresholdConfig): Per-key or default thresholds.
        alert_category (str): Category for the alert.
        critical_alert (bool): Whether to notify @all on critical alerts.
        critical_zscore_threshold (float): Minimum |z-score| for a critical alert.
        raw (Dict): Original config payload.
    """

    def __init__(self, raw_config: Dict[str, Any], detector_class: str, default_threshold: float = 100.0):
        if not isinstance(raw_config, dict):
            raise InvalidDetectorConfig("Config must be a dictionary.")

        self._raw: Dict[str, Any] = raw_config
        self._class_name: str = detector_class

        self._required_fields= ["channel", "query_timedelta"]
        missing = [f for f in self._required_fields if f not in raw_config or not raw_config[f]]
        if missing:
            raise InvalidDetectorConfig(f"Missing required config fields for {detector_class}: {', '.join(missing)}")

        self.channel: Optional[str] = raw_config.get("channel")
        self.query_path: Optional[str] = raw_config.get("query_path")
        self.visualization_link: Optional[str] = raw_config.get("visualization_link")
        self.query_timedelta: Optional[Dict[str, Union[int, str]]] = raw_config.get("query_timedelta")

        self.alert_category: Optional[str] = raw_config.get("alert_category", "default")
        if self.alert_category not in self.VALID_ALERT_CATEGORIES:
            raise InvalidDetectorConfig(
                f"Invalid alert_category '{self.alert_category}' for {detector_class}. "
                f"Allowed: {', '.join(self.VALID_ALERT_CATEGORIES)}"
            )
        self.critical_alert = raw_config.get("critical_alert", False)
        critical_zscore_threshold = raw_config.get("critical_zscore_threshold")
        try:
            self.critical_zscore_threshold: float = (
                float(critical_zscore_threshold) if critical_zscore_threshold is not None else 5.0
            )
        except (TypeError, ValueError):
            raise InvalidDetectorConfig(
                f"Invalid critical_zscore_threshold '{critical_zscore_threshold}' for {detector_class}. "
                "It must be a numeric value."
            )
        self.threshold_config: ThresholdConfig = ThresholdConfig(
            raw_config.get("threshold", default_threshold)
        )

    def threshold(self, key: Optional[str] = None) -> float:
        """
        Retrieves threshold for a specific key, or the default.
        """
        return self.threshold_config.get(key)

    def get_timedelta(self) -> Optional[Dict[str, Union[int, str]]]:
        """
        Returns timedelta configuration if defined.

        Returns:
            Dict with keys 'unit' and 'delta' or None.
        """
        return self.query_timedelta

    def get(self, key: str, default: Optional[Any] = None) -> Any:
        """
        Generic getter for raw config dictionary.
        """
        return self._raw.get(key, default)

    def __repr__(self) -> str:
        return f"<DetectorConfig {self._class_name}: {self._raw}>"
