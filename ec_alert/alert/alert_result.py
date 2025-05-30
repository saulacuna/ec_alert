from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AlertResult:
    triggered: bool
    description: str
    kpi_value: Optional[float] = None
    threshold: Optional[float] = None
    visualization_link: Optional[str] = "N/A"
    channel: Optional[str] = "N/A"

    def to_dict(self) -> dict:
        return asdict(self)

    def to_orm_dict(self, detector_id: int) -> dict:
        return {
            "detector_id": detector_id,
            "description": self.description,
            "kpi_value": self.kpi_value,
            "threshold": self.threshold,
            "visualization_link": self.visualization_link,
            "notify_channel": self.channel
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
