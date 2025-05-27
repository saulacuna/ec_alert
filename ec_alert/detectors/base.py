from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict
import numbers
from pathlib import Path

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

        if not isinstance(self.threshold, (numbers.Real, dict)):
            raise ValueError(f"Threshold must be a real number or dict. Got: {self.threshold}")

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

    @staticmethod
    def get_local_query_path(filename: str) -> str:
        """
        Returns the absolute path to the SQL query file in the local filesystem.
        """
        base = Path(__file__).resolve().parent.parent / "queries"
        return str(base / filename)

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

    def get_default_query_path(self) -> str:
        """
        Should be overridden by each detector to provide a default query path.
        """
        raise NotImplementedError("Subclasses must implement get_default_query_path()")

    def get_default_visualization_link(self) -> str:
        """
        Should be overridden to provide a default visualization link.
        """
        raise NotImplementedError("Subclasses must implement get_default_visualization_link()")

    def get_query_path(self) -> Path:
        """
        Returns the absolute path to the SQL query file.
        Uses the default if not provided in config.
        """
        query_rel_path = self.get_default_query_path()
        base_dir = Path(__file__).resolve().parent.parent
        return (base_dir / query_rel_path).resolve()

    def load_query(self) -> str:
        """
        Loads SQL content from the configured path.
        Raises if the file does not exist.
        """
        path = self.get_query_path()
        if not path.exists():
            raise FileNotFoundError(f"Query file not found: {path}")
        return path.read_text(encoding="utf-8")