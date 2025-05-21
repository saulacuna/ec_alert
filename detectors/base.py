from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict
import numbers

@dataclass
class BaseDetector(ABC):
    """
    Abstract detector class with structured attributes and validation logic.

    Configuration expected in the "config" dictionary:
        - threshold: float, value to compare KPI against
        - query_path: str, path to SQL file
        - query_description: str, optional explanation
        - channel: str, optional name of Mattermost channel for alerts
    """

    name: str = ""
    description: str = ""
    threshold: float = 0.0
    kpi_value: Optional[float] = None
    visualization_link: Optional[str] = None
    triggered: Optional[bool] = None
    notify_channel: Optional[str] = None
    config: Dict = field(default_factory=dict)

    def __init__(self, **kwargs):
        self.config = kwargs

        self.name = kwargs.get("name", "")
        self.description = kwargs.get("description", "")
        self.threshold = kwargs.get("threshold", 0.0)
        self.kpi_value = None
        self.visualization_link = None
        self.triggered = None
        self.notify_channel = kwargs.get("channel")

        if not isinstance(self.threshold, numbers.Real):
            raise ValueError(f"Threshold must be a real number. Got: {self.threshold}")

    @abstractmethod
    def evaluate(self) -> Dict:
        """
        Executes the detector logic and updates the attributes:
            - self.kpi_value
            - self.triggered
            - self.description
            - self.visualization_link

        Returns:
            Dict with the following keys:
                - triggered (bool)
                - description (str)
                - kpi_value (float)
                - threshold (float)
                - visualization_link (str)
                - channel (str, optional)
        """
        pass

    def to_result(self) -> Dict:
        """
        Returns the result in standard format.

        Returns:
            Dict containing all the detector fields.
        """
        return {
            "triggered": self.triggered,
            "description": self.description,
            "kpi_value": self.kpi_value,
            "threshold": self.threshold,
            "visualization_link": self.visualization_link,
            "channel": self.notify_channel
        }
