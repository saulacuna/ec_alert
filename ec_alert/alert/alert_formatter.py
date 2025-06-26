import json

from mattermost.alert import Alert
from mattermost.attachment import Attachment
from datetime import datetime


def build_alert_payload(alert_data: dict) -> Alert:
    """
    Constructs a Mattermost Alert object from a dictionary of alert data.
    Ensures robust formatting with defaults and emojis for clarity.

    Expected alert_data keys:
        - detector_class (str)
        - description (str)
        - kpi_value (float or str)
        - threshold (float or str)
        - visualization_link (str)
        - channel (str)
    """
    channel = alert_data.get("channel", "general")
    detector_name = alert_data.get("detector_class", "UnknownDetector")
    payload_description = json.loads(alert_data.get("description"))
    lower = payload_description.get("lower_bound")
    upper = payload_description.get("upper_bound")
    periodicity = payload_description["periodicity"].upper()
    evaluation_time = payload_description["evaluation_time"]
    description = payload_description.get("message", "No description available.")
    tag = f"`{periodicity}` " if periodicity else ""
    kpi_value = alert_data.get("kpi_value", "N/A")
    kpi_abs = alert_data.get("kpi_value_absolute", "N/A")
    no_data_tag = ""
    try:
        if float(kpi_value) == 0:
            no_data_tag = "`[NO-DATA]` "
    except (ValueError, TypeError):
        pass

    text=f":ec_alert: {tag} {no_data_tag}**ALERT from `{detector_name}`** >> **`{description}`** "

    alert = Alert(
        text=text,
        channel=channel,
        response_type="in_channel",
        username="ec_alert_bot",
        icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Alert_icon.svg/2048px-Alert_icon.svg.png"
    )

    attachment = Attachment()

    if isinstance(kpi_abs, (int, float)):
        kpi_abs = f"{int(kpi_abs):,}".replace(",", ".")

    attachment.add_field_by_values(
        "KPI Value",
        f"{kpi_value} % ({kpi_abs})",
        short=True
    )

    threshold_display = str(alert_data.get("threshold", "N/A"))
    if lower is not None and upper is not None:
        threshold_display += f" → [{lower:.2f}, {upper:.2f}]"
    elif lower is not None:
        threshold_display += f" → > {lower:.2f}"
    elif upper is not None:
        threshold_display += f" → < {upper:.2f}"

    attachment.add_field_by_values(
        "Threshold", threshold_display, short=True
    )
    attachment.add_field_by_values(
        "Evaluation Time",
        evaluation_time,
        short=True
    )

    if alert_data.get("visualization_link"):
        attachment.add_field_by_values("Visualization", alert_data["visualization_link"], short=False)
        attachment.titleLink = alert_data["visualization_link"]

    alert.add_attachment(attachment)
    return alert
