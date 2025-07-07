import json

from mattermost.alert import Alert
from mattermost.attachment import Attachment
from ec_alert.alert import ALERT_CATEGORIES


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
    alert_category_key = alert_data.get("alert_category", "default")
    alert_category = ALERT_CATEGORIES.get(alert_category_key, ALERT_CATEGORIES["default"])

    emoji = alert_category["emoji"]
    color = alert_category["color"]

    banner = alert_category.get("banner")
    if banner:
        banner_text = f"### {banner}\n"
    else:
        banner_text = ""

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

    # text = f"{banner_text}{emoji} {tag}{no_data_tag}**ALERT from `{detector_name}`** >> **`{description}`**"
    text = f"{emoji} {tag}{no_data_tag}**ALERT from `{detector_name}`** >> **`{description}`**"

    alert = Alert(
        text=text,
        channel=channel,
        response_type="in_channel",
        username="ec_alert_bot",
        icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Alert_icon.svg/2048px-Alert_icon.svg.png"
    )

    attachment = Attachment()
    attachment.color = color

    kpi_label = "Desviación sobre media histórica"
    if kpi_abs is not None and isinstance(kpi_abs, (int, float)):
        kpi_abs = f"{int(kpi_abs):,}".replace(",", ".")
        kpi_display = f"**{kpi_value} %** respecto a la media (**{kpi_abs}** observaciones)"
    else:
        kpi_display = f"**{kpi_value} %** respecto a la media"

    attachment.add_field_by_values(
        kpi_label,
        kpi_display,
        short=False
    )

    if lower is not None or upper is not None:
        if lower is not None and upper is not None:
            threshold_label = "Rango de confianza"
            threshold_text = f"Se espera que el valor esté entre **{lower:.2f}** y **{upper:.2f}** (intervalo calculado sobre histórico)."
        elif lower is not None:
            threshold_label = "Umbral inferior de confianza"
            threshold_text = f"Se espera que el valor esté por encima de **{lower:.2f}**."
        else:
            threshold_label = "Umbral superior de confianza"
            threshold_text = f"Se espera que el valor esté por debajo de {upper:.2f}."
    else:
        threshold_label = "Límite de desviación"
        threshold_value = alert_data.get("threshold", "N/A")
        threshold_text = f"Desviación respecto al umbral definido de **{threshold_value}%**."

    attachment.add_field_by_values(
        threshold_label,
        threshold_text,
        short=False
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
