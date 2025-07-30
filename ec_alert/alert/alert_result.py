from dataclasses import dataclass, asdict
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ec_alert.detectors.base import BaseDetector


@dataclass
class AlertResult:
    """
    Structured representation of a KPI alert result.

    Attributes:
        triggered (bool): Whether the alert condition was met.
        description (str): Text explaining the context or KPI affected.
        kpi_value (Optional[float]): Observed KPI value.
        kpi_value_absolute (Optional[float]): Absolute value of the KPI.
        threshold (Optional[float]): Threshold used in evaluation.
        visualization_link (Optional[str]): URL to monitoring panel.
        channel (Optional[str]): Channel where the alert should be sent.
        periodicity (Optional[str]): Inferred periodicity (e.g., hourly, daily).
        zscore (Optional[float]): Z-score if applicable.
        critical_alert (bool): Whether this is a critical alert requiring @here.
    """
    triggered: bool
    description: str
    kpi_value: Optional[float] = None
    kpi_value_absolute: Optional[float] = None
    threshold: Optional[float] = None
    visualization_link: Optional[str] = "N/A"
    channel: Optional[str] = "N/A"
    periodicity: Optional[str] = None
    evaluation_time: Optional[str] = None
    alert_category: Optional[str] = None
    zscore: Optional[float] = None
    critical_alert: bool = False

    def __post_init__(self):
        if isinstance(self.kpi_value, float):
            self.kpi_value = round(self.kpi_value, 2)
        if isinstance(self.kpi_value_absolute, float):
            self.kpi_value_absolute = round(self.kpi_value_absolute, 2)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_orm_dict(self, detector_id: int) -> dict:
        return {
            "detector_id": detector_id,
            "description": self.description,
            "kpi_value": self.kpi_value,
            "kpi_value_absolute": self.kpi_value_absolute,
            "threshold": self.threshold,
            "visualization_link": self.visualization_link,
            "notify_channel": self.channel,
            "alert_category": self.alert_category,
            "critical_alert": self.critical_alert
        }

    @staticmethod
    def from_row_dict(
        row: dict,
        *,
        threshold: float,
        key_field: str = "key",
        value_field: str = "value",
        description_template: str = "{key}: {value} < {threshold}",
        **kwargs
    ) -> "AlertResult":
        key = row[key_field]
        value = float(row[value_field])
        description = description_template.format(key=key, value=value, threshold=threshold)
        return AlertResult(
            triggered=True,
            description=description,
            kpi_value=value,
            threshold=threshold,
            **kwargs
        )

    @staticmethod
    def build(
            *,
            triggered: bool,
            description: str,
            kpi_value: Optional[float] = None,
            threshold: Optional[float] = None,
            detector: Optional["BaseDetector"] = None
    ) -> "AlertResult":
        """
        Creates an AlertResult using detector defaults if provided.

        Args:
            triggered (bool): Whether alert was triggered.
            description (str): Description or label.
            kpi_value (float, optional): Metric value.
            threshold (float, optional): Threshold applied.
            detector (BaseDetector, optional): Detector for extracting defaults.

        Returns:
            AlertResult: Structured alert data.
        """
        return AlertResult(
            triggered=triggered,
            description=description,
            kpi_value=kpi_value if kpi_value is not None and kpi_value != "" else getattr(detector, "kpi_value", None),
            kpi_value_absolute=getattr(detector, "kpi_value_absolute", None),
            threshold=threshold if threshold is not None and threshold != "" else detector.config.threshold() if detector else None,
            visualization_link=(
                detector.config.visualization_link or detector.get_default_visualization_link()
                if detector else "N/A"
            ),
            channel=detector.config.channel if detector else "N/A",
            periodicity=detector.periodicity if detector else None,
            evaluation_time=detector.evaluation_time if detector else None,
            alert_category=detector.config.alert_category if detector else None,
            critical_alert=getattr(detector, "critical_triggered", False) if detector else False
        )