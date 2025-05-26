from typing import Union, Dict, Optional


class ThresholdConfig:
    """
    Encapsulates threshold evaluation logic for detectors.

    Supported configurations:

    1. Global threshold:
        80

    2. Per-key thresholds:
        {
            "vanitatis_www_tablet": 40,
            "elconfidencial_www_mobile": 95
        }

    3. Per-key thresholds with default fallback:
        {
            "default": 80,
            "vanitatis_www_tablet": 40,
            "elconfidencial_www_mobile": 95
        }

    Usage:
        thresholds = ThresholdConfig(config.get("thresholds", 80))
        value = thresholds.get("vanitatis_www_tablet")
    """

    def __init__(self, raw: Union[float, int, Dict]):
        if isinstance(raw, (int, float)):
            self.default = float(raw)
            self.per_key = {}
        elif isinstance(raw, dict):
            self.default = float(raw.get("default", 0.0))
            self.per_key = {
                str(k): float(v)
                for k, v in raw.items()
                if k != "default"
            }
        else:
            raise ValueError("Invalid threshold configuration. Must be float or dict.")

    def get(self, key: Optional[str] = None) -> Optional[float]:
        """
        Get threshold for a given key, or fallback to default.

        Args:
            key (str): Dimension key like 'device_type', etc.

        Returns:
            float: Threshold for the key or default if missing
        """
        if key and key in self.per_key:
            return self.per_key[key]
        return self.default

    def keys(self):
        return self.per_key.keys()

    def __repr__(self):
        return f"<ThresholdConfig default={self.default} per_key={self.per_key}>"
