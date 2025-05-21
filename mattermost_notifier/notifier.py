import logging
from mattermost.alert import Alert
from mattermost.attachment import Attachment
import os
import yaml
from dotenv import load_dotenv

ENV_PATH = os.getenv("ECPY_CRED_PATH", "./config/config.yml")
load_dotenv()

class MattermostNotifier:
    """
    Handles the delivery of alert messages to a Mattermost channel using ec_mattermost wrapper.
    """

    def __init__(self):
        with open(ENV_PATH) as f:
            raw_config = yaml.load(f, Loader=yaml.FullLoader)
        self.webhook = raw_config["mattermost"]["webhook"]
        logging.info("📡 MattermostNotifier initialized (webhook loaded)")

    def send_alert(self, alert_data):
        """
        Sends a formatted alert message to Mattermost.

        Args:
            alert_data (dict): Dictionary with alert fields including description, threshold, etc.
                Must contain:
                    - description (str)
                    - kpi_value (float)
                    - threshold (float)
                    - visualization_link (str)
                    - channel (str)
        """
        channel = alert_data.get("channel")
        if not channel:
            raise ValueError("No channel specified in alert data.")

        alert = Alert(
            text="🔔 **ALERT DETECTED**",
            channel=channel,
            response_type="in_channel",
            username="ec_alert_bot",
            icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Alert_icon.svg/2048px-Alert_icon.svg.png"
        )

        alert.webhook = self.webhook

        attachment = Attachment(title=alert_data.get("description", "No description"))
        attachment.add_field_by_values("KPI Value", str(alert_data.get("kpi_value", "N/A")), short=True)
        attachment.add_field_by_values("Threshold", str(alert_data.get("threshold", "N/A")), short=True)

        if alert_data.get("visualization_link"):
            attachment.add_field_by_values("Visualization", alert_data["visualization_link"], short=False)
            attachment.titleLink = alert_data["visualization_link"]

        alert.add_attachment(attachment)
        alert.send()

        logging.info(f"📨 Alert sent to Mattermost channel '{channel}'")
