import json

from mattermost.alert import Alert
from mattermost.attachment import Attachment
from ec_alert.alert import ALERT_CATEGORIES


def build_alert_payload(alert_data: dict) -> Alert:
    """
    Constructs a Mattermost Alert object from a dictionary of alert data.
    Ensures robust formatting with defaults and emojis for clarity.
    Uses critical_alert field from database to determine @all usage.

    Expected alert_data keys:
        - detector_class (str)
        - description (str)
        - kpi_value (float or str)
        - threshold (float or str)
        - visualization_link (str)
        - channel (str)
        - alert_category (str, optional)
        - critical_alert (bool, optional)
    """
    alert_category_key = alert_data.get("alert_category", "default")
    alert_category = ALERT_CATEGORIES.get(alert_category_key, ALERT_CATEGORIES["default"])

    emoji = alert_category["emoji"]
    color = alert_category["color"]

    banner = alert_category.get("banner")
    if banner:
        banner_text = f"{banner}"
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
    critical_alert = alert_data.get("critical_alert", False)
    no_data_tag = ""
    try:
        if float(kpi_value) == 0:
            no_data_tag = "`[NO-DATA]` "
    except (ValueError, TypeError):
        pass
    critical_prefix = "@all :fire: " if critical_alert else ""
    text = f"{critical_prefix}{emoji} {tag}{no_data_tag}**{banner_text} ALERT from `{detector_name}`** >> **`{description}`**"

    alert = Alert(
        text=text,
        channel=channel,
        response_type="in_channel",
        username="ec_alert_bot",
        icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Alert_icon.svg/2048px-Alert_icon.svg.png"
    )

    attachment = Attachment()
    attachment.color = color

    if lower is not None and upper is not None:
        avg = (lower + upper) / 2
        try:
            abs_value = float(kpi_abs) if kpi_abs not in (None, "N/A") else None
        except (ValueError, TypeError):
            abs_value = None
        try:
            pct_value = float(kpi_value)
        except (ValueError, TypeError):
            pct_value = None

        if abs_value is not None:
            attachment.add_field_by_values(
                "Valor actual",
                f"**{abs_value:.0f}** ({pct_value:.1f}% de la media)" if pct_value else f"**{abs_value:.0f}**",
                short=True
            )
        else:
            attachment.add_field_by_values("Valor actual", f"**{pct_value:.1f}%**", short=True)

        attachment.add_field_by_values("Media histórica", f"**{avg:.0f}**", short=True)
        attachment.add_field_by_values(
            "Rango de confianza",
            f"**{lower:.0f}** — **{upper:.0f}**",
            short=False
        )
    else:
        kpi_label = "Desviación sobre media móvil"
        if kpi_abs is not None and isinstance(kpi_abs, (int, float)):
            kpi_abs_fmt = f"{int(kpi_abs):,}".replace(",", ".")
            kpi_display = f"**{kpi_value}%** (**{kpi_abs_fmt}** observaciones)"
        else:
            kpi_display = f"**{kpi_value}%**"

        attachment.add_field_by_values(kpi_label, kpi_display, short=False)

        threshold_label = "Umbral"
        threshold_value = alert_data.get("threshold", "N/A")
        attachment.add_field_by_values(threshold_label, f"**{threshold_value}%**", short=False)

    attachment.add_field_by_values(
        "Hora evaluada",
        evaluation_time,
        short=True
    )

    if alert_data.get("visualization_link"):
        attachment.add_field_by_values("Visualización", alert_data["visualization_link"], short=False)
        attachment.titleLink = alert_data["visualization_link"]

    alert.add_attachment(attachment)
    return alert
